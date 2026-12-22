#!/usr/bin/env python3
"""
3_render_tvcf.py — 프레임 단위 결정론적 TVCF 렌더러 + 방송 표준 음량 정규화(-14 LUFS)

특징:
  - 1_layout_guard.py 감사 리포트가 PASS인지 먼저 확인 (FAIL이면 렌더링 거부!)
  - Playwright virtual-time 캡처로 드랍 프레임 0
  - 미세 필름 그레인 + 고화질 H.264(yuv420p) + AAC 192kbps
  - FFmpeg loudnorm (-14 LUFS)으로 공중파/유튜브/X 업로드 표준 볼륨 자동 맞춤
"""

import argparse
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

SKILL_DIR = Path(__file__).resolve().parent.parent
DEFAULT_TEMPLATE = SKILL_DIR / "templates" / "tvcf_stage.html"


def find_chrome_executable() -> str | None:
    for candidate in ["google-chrome", "chromium", "chromium-browser"]:
        found = shutil.which(candidate)
        if found:
            return found
    return None


def verify_audit(audit_path: Path) -> bool:
    if not audit_path.exists():
        print(f"[BLOCKED] 감사 리포트({audit_path})가 없습니다.")
        print("          먼저 실행하세요: python3 scripts/1_layout_guard.py --storyboard ... --out " + str(audit_path))
        return False
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    if audit.get("overall") != "PASS":
        print(f"[BLOCKED] 감사 결과가 FAIL 입니다 (이슈 {audit.get('total_issues')}건).")
        print("          넘침/겹침/안전영역 이슈를 해결한 뒤 다시 렌더링하세요.")
        return False
    print(f"[OK] 감사 리포트 PASS 확인 ({audit_path})")
    return True


def render(
    storyboard_path: Path,
    template_path: Path,
    audio_path: Path | None,
    audit_path: Path,
    out_path: Path,
    fps_override: int | None,
    fast_mode: bool = False,
    add_grain: bool = False,
) -> int:
    if not verify_audit(audit_path):
        return 2

    sb = json.loads(storyboard_path.read_text(encoding="utf-8"))
    width = int(sb.get("width", 1080))
    height = int(sb.get("height", 1920))
    duration = float(sb["duration"])
    fps = int(fps_override or sb.get("fps", 30))
    total_frames = int(round(duration * fps))

    out_path.parent.mkdir(parents=True, exist_ok=True)

    # 깔끔한 벡터 타이포·UI 선명도 보존: 기본 노이즈 제거 (--grain 지정 시에만 미세 그레인 추가)
    vf = "noise=alls=2:allf=t+u,format=yuv420p" if add_grain else "format=yuv420p"

    # --fast 모드: 초안 검수용으로 JPEG(q=96) 캡처 + medium 프리셋 사용
    vcodec = "mjpeg" if fast_mode else "png"
    preset = "medium" if fast_mode else "slow"
    crf = "18" if fast_mode else "15"

    cmd = [
        "ffmpeg", "-y",
        "-f", "image2pipe",
        "-vcodec", vcodec,
        "-r", str(fps),
        "-i", "-",
    ]
    if audio_path and audio_path.exists():
        cmd += ["-i", str(audio_path)]

    cmd += [
        "-vf", vf,
        "-c:v", "libx264",
        "-preset", preset,
        "-tune", "animation",
        "-crf", crf,
        "-profile:v", "high",
        "-level", "4.1",
        "-movflags", "+faststart",
    ]
    if audio_path and audio_path.exists():
        cmd += [
            "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
            "-ar", "48000",
            "-c:a", "aac",
            "-b:a", "192k",
            "-shortest",
        ]
    else:
        cmd += ["-an"]

    cmd += [str(out_path)]

    chrome = find_chrome_executable()
    launch_kwargs = {"headless": True, "args": ["--no-sandbox", "--disable-dev-shm-usage"]}
    if chrome:
        launch_kwargs["executable_path"] = chrome

    mode_label = "FAST 초안(JPEG)" if fast_mode else "MASTER 고화질(PNG)"
    print(f"[RENDER] {mode_label} | {width}x{height} @ {fps}fps, {duration:.1f}s ({total_frames} frames) 시작...")
    t0 = time.time()
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)

    with sync_playwright() as p:
        browser = p.chromium.launch(**launch_kwargs)
        page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1)
        page.goto(template_path.resolve().as_uri(), wait_until="load")
        page.evaluate("(sb) => window.__loadStoryboard(sb)", sb)
        page.evaluate("() => document.fonts ? document.fonts.ready : Promise.resolve()")
        page.wait_for_timeout(120)

        for i in range(total_frames):
            sec = i / fps
            page.evaluate("(t) => window.__seek(t)", sec)
            if fast_mode:
                frame_bytes = page.screenshot(type="jpeg", quality=96, animations="allow")
            else:
                frame_bytes = page.screenshot(type="png", animations="allow")
            proc.stdin.write(frame_bytes)
            if (i + 1) % max(1, fps) == 0 or i == total_frames - 1:
                elapsed = time.time() - t0
                pct = (i + 1) / total_frames * 100
                print(f"  진행률 {pct:5.1f}% ({i+1}/{total_frames} 프레임, {elapsed:.1f}s 경과)", flush=True)

        browser.close()

    proc.stdin.close()
    stderr_out = proc.stderr.read().decode("utf-8", errors="ignore")
    rc = proc.wait()
    if rc != 0:
        print("[ERROR] FFmpeg 인코딩 실패:")
        print(stderr_out[-1500:])
        return 1

    size_mb = out_path.stat().st_size / (1024 * 1024)
    print(f"[DONE] 최종 영상 저장 완료 → {out_path} ({size_mb:.2f} MB, 총 {time.time()-t0:.1f}s)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="공중파 TVCF 품질 프레임 단위 렌더러")
    parser.add_argument("--storyboard", required=True, help="스토리보드 JSON 파일 경로")
    parser.add_argument("--template", default=str(DEFAULT_TEMPLATE), help="렌더링 무대 HTML 경로")
    parser.add_argument("--audio", default="", help="합성할 WAV 오디오 경로")
    parser.add_argument("--audit", default="work/audit.json", help="사전 통과 필수 감사 리포트 경로")
    parser.add_argument("--out", default="work/final_tvcf.mp4", help="최종 MP4 출력 경로")
    parser.add_argument("--fps", type=int, default=0, help="FPS 덮어쓰기 (기본: 스토리보드 설정값)")
    parser.add_argument("--fast", action="store_true", help="빠른 초안 확인용 JPEG(q=96) + medium 렌더 모드")
    parser.add_argument("--grain", action="store_true", help="선택적 미세 필름 그레인 추가 (기본: 깔끔한 벡터 선명도 유지)")
    args = parser.parse_args()
    audio_path = Path(args.audio) if args.audio else None
    fps_override = args.fps if args.fps > 0 else None
    return render(
        Path(args.storyboard),
        Path(args.template),
        audio_path,
        Path(args.audit),
        Path(args.out),
        fps_override,
        fast_mode=args.fast,
        add_grain=args.grain,
    )


if __name__ == "__main__":
    sys.exit(main())
