#!/usr/bin/env python3
"""
1_layout_guard.py — Zero-Overflow & 한글 타이포 실측 감사관

실제 Chrome 브라우저에서 웹폰트 로딩 후 모든 씬을 렌더링하여:
  1) OVERFLOW       : 글자나 자식이 박스 밖으로 1px이라도 넘쳤는지 검사
  2) COLLISION      : 서로 다른 텍스트/카드 박스가 겹치는지 검사
  3) SAFE_ZONE      : 플랫폼 UI/방송 안전영역을 침범하는지 검사
  4) CONTRAST       : 글자와 배경의 명암 대비가 충분한지 검사
  5) AUTO_FIT_FLOOR : 글자가 너무 작아질 정도로 박스가 좁은지 검사

전부 PASS가 떠야 3_render_tvcf.py가 최종 MP4 렌더링을 허용합니다.
"""

import argparse
import json
import os
import shutil
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

SKILL_DIR = Path(__file__).resolve().parent.parent
DEFAULT_TEMPLATE = SKILL_DIR / "templates" / "tvcf_stage.html"


def find_chrome_executable() -> str | None:
    """시스템에 설치된 Chrome/Chromium 경로를 자동으로 찾습니다."""
    for candidate in ["google-chrome", "chromium", "chromium-browser"]:
        found = shutil.which(candidate)
        if found:
            return found
    return None


def sample_times_for_scene(scene: dict) -> list[tuple[str, float]]:
    """각 씬의 정착(settle) 시점과 유지(hold) 시점을 반환합니다."""
    start = float(scene["start"])
    dur = float(scene["duration"])
    settle = start + min(0.92, dur * 0.62)
    hold = start + max(0.3, dur * 0.88)
    if abs(hold - settle) < 0.15:
        return [("settle", settle)]
    return [("settle", settle), ("hold", hold)]


def run_audit(storyboard_path: Path, template_path: Path, out_path: Path) -> int:
    storyboard = json.loads(storyboard_path.read_text(encoding="utf-8"))
    width = int(storyboard.get("width", 1080))
    height = int(storyboard.get("height", 1920))

    chrome = find_chrome_executable()
    launch_kwargs = {"headless": True, "args": ["--no-sandbox", "--disable-dev-shm-usage"]}
    if chrome:
        launch_kwargs["executable_path"] = chrome

    report = {
        "storyboard": str(storyboard_path),
        "resolution": f"{width}x{height}",
        "overall": "PASS",
        "total_issues": 0,
        "scenes": [],
        "autofit_summary": [],
    }

    with sync_playwright() as p:
        browser = p.chromium.launch(**launch_kwargs)
        page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1)
        page.goto(template_path.resolve().as_uri(), wait_until="load")
        page.evaluate("(sb) => window.__loadStoryboard(sb)", storyboard)
        page.evaluate("() => document.fonts ? document.fonts.ready : Promise.resolve()")
        page.wait_for_timeout(120)

        for idx, scene in enumerate(storyboard["scenes"]):
            scene_id = scene.get("id", f"scene-{idx+1}")
            scene_issues = []
            fitted_records = []

            for label, t in sample_times_for_scene(scene):
                page.evaluate("(timeSec) => window.__seek(timeSec)", t)
                result = page.evaluate("() => window.__auditScene()")
                for issue in result["issues"]:
                    issue["checkpoint"] = label
                    issue["time"] = round(t, 3)
                    scene_issues.append(issue)
                if label == "settle":
                    fitted_records = result["fitted"]

            status = "PASS" if len(scene_issues) == 0 else "FAIL"
            if status == "FAIL":
                report["overall"] = "FAIL"
            report["total_issues"] += len(scene_issues)

            report["scenes"].append({
                "id": scene_id,
                "role": scene.get("role", ""),
                "start": scene["start"],
                "duration": scene["duration"],
                "status": status,
                "issue_count": len(scene_issues),
                "issues": scene_issues,
            })
            report["autofit_summary"].append({
                "scene_id": scene_id,
                "elements": fitted_records,
            })

            mark = "PASS" if status == "PASS" else "FAIL"
            print(f"[{mark}] {scene_id} ({scene['start']:.1f}s~{scene['start']+scene['duration']:.1f}s) — 이슈 {len(scene_issues)}건")
            for f in fitted_records:
                txt = (f["text"][:22] + "...") if len(f["text"]) > 22 else f["text"]
                print(f"       ↳ AutoFit '{txt}': {f['fittedPx']}px (제한 {f['minPx']}~{f['maxPx']}px)")
            for issue in scene_issues:
                print(f"       ! {issue['code']} [{issue['checkpoint']}] {issue['target']}: {issue['message']}")

        browser.close()

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    print("-" * 56)
    print(f"최종 결과: {report['overall']} (총 이슈 {report['total_issues']}건) → {out_path}")
    return 0 if report["overall"] == "PASS" else 2


def main() -> int:
    parser = argparse.ArgumentParser(description="실제 Chrome DOM 실측 기반 레이아웃 감사관")
    parser.add_argument("--storyboard", required=True, help="스토리보드 JSON 파일 경로")
    parser.add_argument("--template", default=str(DEFAULT_TEMPLATE), help="렌더링 무대 HTML 경로")
    parser.add_argument("--out", default="work/audit.json", help="감사 리포트 JSON 출력 경로")
    args = parser.parse_args()
    return run_audit(Path(args.storyboard), Path(args.template), Path(args.out))


if __name__ == "__main__":
    sys.exit(main())
