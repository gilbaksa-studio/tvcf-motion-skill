#!/usr/bin/env python3
"""
4_preview_sheet.py — AI 아트 디렉터 시각 검수용 컨택트 시트(PNG) 생성기

완성된 MP4의 각 씬 핵심 정착 프레임을 추출해 한 장의 이미지(격자)로 모읍니다.
순수 FFmpeg만 사용하므로 Pillow 같은 추가 파이썬 패키지가 필요 없습니다.
"""

from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

if sys.version_info < (3, 9):
    print(f"[ERROR] Python 3.9 이상이 필요합니다. 현재 버전: {sys.version.split()[0]}")
    sys.exit(1)


def make_sheet(video_path: Path, storyboard_path: Path, out_path: Path) -> int:
    sb = json.loads(storyboard_path.read_text(encoding="utf-8"))
    scenes = sb["scenes"]
    width = int(sb.get("width", 1080))
    height = int(sb.get("height", 1920))

    # 세로형은 가로 4칸, 가로형은 가로 3칸이 한눈에 보기 좋음
    cols = 4 if height > width else 3
    rows = math.ceil(len(scenes) / cols)
    thumb_w = 360 if height > width else 480

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        frame_files = []
        for idx, s in enumerate(scenes):
            t = float(s["start"]) + min(0.95, float(s["duration"]) * 0.65)
            sid = s.get("id", f"scene-{idx+1}")
            f_out = tmp_dir / f"f_{idx:02d}.png"
            # 라벨 텍스트는 FFmpeg drawtext가 폰트 없이도 깨지지 않도록 영문/숫자 기준
            label = f"{idx+1:02d} {sid} ({t:.1f}s)"
            vf = f"scale={thumb_w}:-1,pad=iw+16:ih+52:8:8:color=#111318,drawtext=text='{label}':x=16:y=h-34:fontsize=20:fontcolor=white"
            cmd = [
                "ffmpeg", "-y", "-ss", f"{t:.3f}", "-i", str(video_path),
                "-frames:v", "1", "-vf", vf, str(f_out)
            ]
            res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if res.returncode != 0:
                # drawtext가 지원 안 되는 환경을 위한 안전한 폴백
                subprocess.run([
                    "ffmpeg", "-y", "-ss", f"{t:.3f}", "-i", str(video_path),
                    "-frames:v", "1", "-vf", f"scale={thumb_w}:-1,pad=iw+16:ih+16:8:8:color=#111318",
                    str(f_out)
                ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            frame_files.append(f_out)

        # 빈 칸 채우기 없이 FFmpeg tile로 합치기
        inputs = []
        for f in frame_files:
            inputs += ["-i", str(f)]

        filter_complex = f"concat=n={len(frame_files)}:v=1:a=0,tile={cols}x{rows}:padding=12:color=#080A0F"
        cmd = ["ffmpeg", "-y"] + inputs + ["-filter_complex", filter_complex, "-frames:v", "1", str(out_path)]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    print(f"[OK] 검수용 컨택트 시트 생성 완료 → {out_path} ({cols}x{rows}, 총 {len(scenes)}씬)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="TVCF 씬별 핵심 프레임 컨택트 시트 생성기")
    parser.add_argument("--video", required=True, help="렌더링된 MP4 경로")
    parser.add_argument("--storyboard", required=True, help="스토리보드 JSON 경로")
    parser.add_argument("--out", default="work/preview_sheet.png", help="출력 PNG 경로")
    args = parser.parse_args()
    return make_sheet(Path(args.video), Path(args.storyboard), Path(args.out))


if __name__ == "__main__":
    sys.exit(main())
