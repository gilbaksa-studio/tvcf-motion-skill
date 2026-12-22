#!/usr/bin/env python3
"""
3_render_tvcf.py — 프레임 단위 결정론적 TVCF 병렬 렌더러 + 방송 표준 음량 정규화(-14 LUFS)

특징:
  - 1_layout_guard.py 감사 리포트가 PASS인지 먼저 확인 (FAIL이면 렌더링 거부!)
  - CPU 수만큼 프레임 구간을 나눠 병렬 캡처 후, ffmpeg concat(-c:v copy)으로 재인코딩 없이 결합
  - Playwright virtual-time 캡처로 드랍 프레임 0
  - 고화질 H.264(yuv420p, -tune animation) + AAC 192kbps
  - FFmpeg loudnorm (-14 LUFS)으로 공중파/유튜브/X 업로드 표준 볼륨 자동 맞춤
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

if sys.version_info < (3, 9):
    print(f"[ERROR] Python 3.9 이상이 필요합니다. 현재 버전: {sys.version.split()[0]}")
    sys.exit(1)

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
        print("          넘침/겹침/안전영역/문구 이슈를 해결한 뒤 다시 렌더링하세요.")
        return False
    print(f"[OK] 감사 리포트 PASS 확인 ({audit_path})")
    return True


def _render_shard(args: tuple) -> tuple[int, str, float, int]:
    """단일 프레임 구간 [start_f, end_f)를 무음 MP4 샤드로 렌더링합니다."""
    (
        shard_idx, start_f, end_f, shard_path, sb_json,
        template_uri, width, height, fps, fast_mode, add_grain,
    ) = args
    sb = json.loads(sb_json)
    vf = "noise=alls=2:allf=t+u,format=yuv420p" if add_grain else "format=yuv420p"
    vcodec = "mjpeg" if fast_mode else "png"
    preset = "medium" if fast_mode else "slow"
    crf = "18" if fast_mode else "15"

    cmd = [
        "ffmpeg", "-y",
        "-f", "image2pipe",
        "-vcodec", vcodec,
        "-r", str(fps),
        "-i", "-",
        "-vf", vf,
        "-c:v", "libx264",
        "-preset", preset,
        "-tune", "animation",
        "-crf", crf,
        "-profile:v", "high",
        "-level", "4.1",
        "-r", str(fps),
        "-video_track_timescale", str(fps * 1000),
        "-an",
        shard_path,
    ]

    chrome = find_chrome_executable()
    launch_kwargs = {"headless": True, "args": ["--no-sandbox", "--disable-dev-shm-usage"]}
    if chrome:
        launch_kwargs["executable_path"] = chrome

    t0 = time.time()
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    with sync_playwright() as p:
        browser = p.chromium.launch(**launch_kwargs)
        page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1)
        page.goto(template_uri, wait_until="load")
        page.evaluate("(d) => window.__loadStoryboard(d)", sb)
        page.evaluate("() => document.fonts ? document.fonts.ready : Promise.resolve()")
        page.wait_for_timeout(120)

        for i in range(start_f, end_f):
            page.evaluate("(t) => window.__seek(t)", i / fps)
            if fast_mode:
                frame_bytes = page.screenshot(type="jpeg", quality=96, animations="allow")
            else:
                frame_bytes = page.screenshot(type="png", animations="allow")
            proc.stdin.write(frame_bytes)

        browser.close()

    proc.stdin.close()
    stderr_out = proc.stderr.read().decode("utf-8", errors="ignore")
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"Shard {shard_idx} FFmpeg failed:\n{stderr_out[-1200:]}")
    return shard_idx, shard_path, time.time() - t0, end_f - start_f


def render(
    storyboard_path: Path,
    template_path: Path,
    audio_path: Path | None,
    audit_path: Path,
    out_path: Path,
    fps_override: int | None,
    fast_mode: bool = False,
    add_grain: bool = False,
    workers: int = 0,
) -> int:
    if not verify_audit(audit_path):
        return 2

    sb_text = storyboard_path.read_text(encoding="utf-8")
    sb = json.loads(sb_text)
    width = int(sb.get("width", 1080))
    height = int(sb.get("height", 1920))
    duration = float(sb["duration"])
    fps = int(fps_override or sb.get("fps", 30))
    total_frames = int(round(duration * fps))

    cpu_count = os.cpu_count() or 1
    num_workers = workers if workers > 0 else min(cpu_count, 4)
    num_workers = max(1, min(num_workers, max(1, total_frames // 24)))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    template_uri = template_path.resolve().as_uri()
    mode_label = "FAST 초안(JPEG)" if fast_mode else "MASTER 고화질(PNG)"
    print(f"[RENDER] {mode_label} | {width}x{height} @ {fps}fps, {duration:.1f}s ({total_frames} frames) | {num_workers} 워커 병렬 시작...")
    t0 = time.time()

    with tempfile.TemporaryDirectory(prefix="tvcf_shards_") as tmp_dir:
        tmp = Path(tmp_dir)
        base = total_frames // num_workers
        rem = total_frames % num_workers
        tasks = []
        cursor = 0
        for idx in range(num_workers):
            count = base + (1 if idx < rem else 0)
            start_f = cursor
            end_f = cursor + count
            cursor = end_f
            shard_path = str(tmp / f"shard_{idx:02d}.mp4")
            tasks.append((
                idx, start_f, end_f, shard_path, sb_text,
                template_uri, width, height, fps, fast_mode, add_grain,
            ))

        if num_workers == 1:
            results = [_render_shard(tasks[0])]
        else:
            results = []
            with concurrent.futures.ProcessPoolExecutor(max_workers=num_workers) as pool:
                futs = [pool.submit(_render_shard, t) for t in tasks]
                for fut in concurrent.futures.as_completed(futs):
                    res = fut.result()
                    results.append(res)
                    print(f"  [SHARD {res[0]+1}/{num_workers}] {res[3]}프레임 완료 ({res[2]:.1f}s)", flush=True)
            results.sort(key=lambda r: r[0])

        concat_list = tmp / "concat.txt"
        concat_list.write_text(
            "\n".join(f"file '{r[1]}'" for r in results) + "\n",
            encoding="utf-8",
        )

        # 비디오 재인코딩 없이(-c:v copy) 샤드를 이어 붙이고 오디오만 정규화 믹스
        cmd_concat = [
            "ffmpeg", "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", str(concat_list),
        ]
        if audio_path and audio_path.exists():
            cmd_concat += [
                "-i", str(audio_path),
                "-c:v", "copy",
                "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                "-ar", "48000",
                "-c:a", "aac",
                "-b:a", "192k",
                "-shortest",
                "-movflags", "+faststart",
                str(out_path),
            ]
        else:
            cmd_concat += [
                "-c:v", "copy",
                "-an",
                "-movflags", "+faststart",
                str(out_path),
            ]

        r_cat = subprocess.run(cmd_concat, capture_output=True, text=True)
        if r_cat.returncode != 0:
            print("[ERROR] FFmpeg concat 실패:")
            print(r_cat.stderr[-1500:])
            return 1

    size_mb = out_path.stat().st_size / (1024 * 1024)
    elapsed = time.time() - t0
    print(f"[DONE] 최종 영상 저장 완료 → {out_path} ({size_mb:.2f} MB, 총 {elapsed:.1f}s)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="공중파 TVCF 품질 프레임 단위 병렬 렌더러")
    parser.add_argument("--storyboard", required=True, help="스토리보드 JSON 파일 경로")
    parser.add_argument("--template", default=str(DEFAULT_TEMPLATE), help="렌더링 무대 HTML 경로")
    parser.add_argument("--audio", default="", help="합성할 WAV 오디오 경로")
    parser.add_argument("--audit", default="work/audit.json", help="사전 통과 필수 감사 리포트 경로")
    parser.add_argument("--out", default="work/final_tvcf.mp4", help="최종 MP4 출력 경로")
    parser.add_argument("--fps", type=int, default=0, help="FPS 덮어쓰기 (기본: 스토리보드 설정값)")
    parser.add_argument("--workers", type=int, default=0, help="병렬 워커 수 (기본: CPU 코어 수 자동)")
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
        workers=args.workers,
    )


if __name__ == "__main__":
    sys.exit(main())
