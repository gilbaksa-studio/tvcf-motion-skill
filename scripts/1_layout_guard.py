#!/usr/bin/env python3
"""
1_layout_guard.py — Zero-Overflow & 한글 타이포 실측 감사관

실제 Chrome 브라우저에서 웹폰트 로딩 후 모든 씬을 렌더링하여:
  1) OVERFLOW       : 글자나 자식이 박스 밖으로 1px이라도 넘쳤는지 검사
  2) COLLISION      : 서로 다른 텍스트/카드 박스가 겹치는지 검사
  3) SAFE_ZONE      : 플랫폼 UI/방송 안전영역을 침범하는지 검사
  4) CONTRAST       : 글자와 배경의 명암 대비가 충분한지 검사
  5) AUTO_FIT_FLOOR : 글자가 너무 작아질 정도로 박스가 좁은지 검사
  6) MISSING_COPY   : 장면 종류별 필수 문구가 비어 있는지 검사
  7) LEFTOVER_COPY  : 프리셋/예제 문구가 수정 없이 그대로 남았는지 검사 (저장소 presets/examples 제외)

전부 PASS가 떠야 3_render_tvcf.py가 최종 MP4 렌더링을 허용합니다.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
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

NON_COPY_KEYS = {
    "id", "role", "type", "theme", "format", "start", "duration", "sfx",
    "width", "height", "fps", "bpm", "palette", "flareColor", "lang",
    "val", "num", "stepNum", "bgIndex", "unitPrice", "unitPrice2",
    "ringPct", "countTarget", "value", "pct", "display", "marquee",
}

REQUIRED_COPY_BY_TYPE: dict[str, list[str]] = {
    "hero": ["headline"],
    "snap": ["headline"],
    "autofit_demo": ["headline", "beforeText", "afterText"],
    "bento": ["headline"],
    "endcard": ["headline"],
    "split_duel": ["top.title", "top.desc", "bot.title", "bot.desc"],
    "choice_poll": ["headline"],
    "compare_vs": ["headline", "left.title", "right.title"],
    "data_ring": ["headline", "ringLabel"],
    "data_chart": ["headline", "kpiValue", "kpiLabel"],
    "neo_step": ["headline", "desc"],
    "editorial_poster": ["displayTop", "displayAccent"],
    "quote_card": ["quote"],
    "cinema_shot": ["headline"],
    "cursor_ui": ["brandTag", "eventTitle", "eventMeta", "ctaLabel"],
    "dot_counter": ["countLabel"],
    "glass_dock": ["headline"],
    "chat_demo": ["appName", "incoming", "reply"],
    "caret_type": ["prefix", "accent"],
}

REQUIRED_LIST_ITEMS: dict[str, tuple[str, list[str]]] = {
    "bento": ("cards", ["title", "desc"]),
    "choice_poll": ("options", ["label"]),
    "data_chart": ("bars", ["label"]),
}


def find_chrome_executable() -> str | None:
    """시스템에 설치된 Chrome/Chromium 경로를 자동으로 찾습니다."""
    for candidate in ["google-chrome", "chromium", "chromium-browser"]:
        found = shutil.which(candidate)
        if found:
            return found
    return None


def _norm_text(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def _is_inside_builtin_dirs(path: Path) -> bool:
    resolved = path.resolve()
    for d in (SKILL_DIR / "presets", SKILL_DIR / "examples"):
        try:
            resolved.relative_to(d.resolve())
            return True
        except ValueError:
            pass
    return False


def _collect_copy_strings(obj, prefix: str = "") -> list[tuple[str, str]]:
    """문구 필드만 재귀적으로 (필드경로, 정규화텍스트) 리스트로 수집합니다."""
    out: list[tuple[str, str]] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in NON_COPY_KEYS:
                continue
            path = f"{prefix}.{k}" if prefix else k
            out.extend(_collect_copy_strings(v, path))
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            out.extend(_collect_copy_strings(item, f"{prefix}[{i}]"))
    elif isinstance(obj, str):
        norm = _norm_text(obj)
        if norm:
            out.append((prefix, norm))
    return out


def load_builtin_copy_bank() -> set[str]:
    """저장소 내 presets/*.json 및 examples/*.json의 고유 문구를 모아 반환합니다."""
    bank: set[str] = set()
    for folder in (SKILL_DIR / "presets", SKILL_DIR / "examples"):
        if not folder.exists():
            continue
        for jf in folder.glob("*.json"):
            try:
                data = json.loads(jf.read_text(encoding="utf-8"))
            except Exception:
                continue
            for _, text in _collect_copy_strings(data):
                # 짧은 공용 단어/파일경로/숫자 배지 오탐 방지
                if len(text) < 6:
                    continue
                if text.startswith("presets/") or text.startswith("examples/"):
                    continue
                if re.fullmatch(r"[\d\s.,:%+\-₩$€¥×·/]+", text):
                    continue
                bank.add(text)
    return bank


def _get_nested(scene: dict, dotted: str):
    cur = scene
    for part in dotted.split("."):
        if not isinstance(cur, dict):
            return None
        cur = cur.get(part)
    return cur


def check_copy_rules(scene: dict, scene_id: str, check_leftover: bool, builtin_bank: set[str]) -> list[dict]:
    issues: list[dict] = []
    s_type = str(scene.get("type", "")).strip()

    # 1) MISSING_COPY 검사
    for field in REQUIRED_COPY_BY_TYPE.get(s_type, []):
        val = _get_nested(scene, field)
        if not isinstance(val, str) or not val.strip():
            issues.append({
                "code": "MISSING_COPY",
                "target": f"{scene_id}.{field}",
                "message": f"'{s_type}' 장면의 필수 문구 '{field}'가 비어 있습니다.",
            })

    if s_type in REQUIRED_LIST_ITEMS:
        list_key, item_fields = REQUIRED_LIST_ITEMS[s_type]
        arr = scene.get(list_key)
        if not isinstance(arr, list) or len(arr) == 0:
            issues.append({
                "code": "MISSING_COPY",
                "target": f"{scene_id}.{list_key}",
                "message": f"'{s_type}' 장면의 '{list_key}' 항목이 비어 있습니다.",
            })
        else:
            for idx, item in enumerate(arr):
                for fld in item_fields:
                    val = item.get(fld) if isinstance(item, dict) else None
                    if not isinstance(val, str) or not val.strip():
                        issues.append({
                            "code": "MISSING_COPY",
                            "target": f"{scene_id}.{list_key}[{idx}].{fld}",
                            "message": f"'{list_key}[{idx}].{fld}' 문구가 비어 있습니다.",
                        })

    # 2) LEFTOVER_COPY 검사 (저장소 presets/examples 외부 스토리보드에만 적용)
    if check_leftover:
        for path, text in _collect_copy_strings(scene):
            if text in builtin_bank:
                snippet = (text[:32] + "...") if len(text) > 32 else text
                issues.append({
                    "code": "LEFTOVER_COPY",
                    "target": f"{scene_id}.{path}",
                    "message": f"프리셋/예제 문구가 그대로 남아 있습니다: \"{snippet}\"",
                })

    return issues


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

    check_leftover = not _is_inside_builtin_dirs(storyboard_path)
    builtin_bank = load_builtin_copy_bank() if check_leftover else set()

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

            # 문구 누락 / 예제 문구 잔존 검사
            for c_issue in check_copy_rules(scene, scene_id, check_leftover, builtin_bank):
                c_issue["checkpoint"] = "copy"
                c_issue["time"] = round(float(scene["start"]), 3)
                scene_issues.append(c_issue)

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
