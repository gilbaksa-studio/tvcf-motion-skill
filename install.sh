#!/usr/bin/env bash
# install.sh — Claude Code / Codex / Antigravity / Grok 공용 원클릭 설치·업데이트 스크립트
set -euo pipefail

SKILL_NAME="tvcf-motion-skill"
SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKUP_STAMP="$(date +%Y%m%d-%H%M%S)"

SKILL_ITEMS=(
  "SKILL.md"
  "README.md"
  "README_EN.md"
  "GUIDE.md"
  "LICENSE"
  "install.sh"
  "install.ps1"
  "render.py"
  "sound.py"
  "music.py"
  "engine"
  "fonts"
  "presets"
)

echo "========================================="
echo "  TVCF Motion Skill 설치를 시작합니다"
echo "========================================="

install_to() {
  local dest="$1"
  local label="$2"
  local target_dir="$dest/$SKILL_NAME"

  mkdir -p "$dest"

  # 기존 설치 폴더가 있으면 지우지 않고 날짜 붙은 백업 생성
  if [ -d "$target_dir" ]; then
    local backup_dir="${target_dir}.bak-${BACKUP_STAMP}"
    local suffix=1
    while [ -e "$backup_dir" ]; do
      backup_dir="${target_dir}.bak-${BACKUP_STAMP}-${suffix}"
      suffix=$((suffix + 1))
    done
    cp -a "$target_dir" "$backup_dir"
    echo "[BACKUP] 기존 폴더 백업 완료 → $backup_dir"
    # 이전 버전에서 쓰던 폴더 정리 (위 백업에 그대로 남아 있음)
    rm -rf "$target_dir/references" "$target_dir/scripts" "$target_dir/templates" "$target_dir/examples"
    rm -f "$target_dir/presets/9_friendly_demo.json"
  else
    mkdir -p "$target_dir"
  fi

  # 사용자가 추가한 파일은 보존하고 스킬 파일만 덮어쓰기
  for item in "${SKILL_ITEMS[@]}"; do
    if [ -e "$SRC_DIR/$item" ]; then
      cp -R "$SRC_DIR/$item" "$target_dir/"
    fi
  done

  if [ -f "$target_dir/install.sh" ]; then
    chmod +x "$target_dir/install.sh"
  fi
  echo "[OK] $label 설치 완료 → $target_dir"
}

TARGET="${1:-all}"

case "$TARGET" in
  claude)
    install_to "$HOME/.claude/skills" "Claude Code"
    ;;
  codex)
    install_to "$HOME/.codex/skills" "OpenAI Codex"
    ;;
  antigravity)
    install_to "$HOME/.gemini/antigravity/skills" "Antigravity"
    ;;
  local)
    install_to "./.claude/skills" "현재 프로젝트 (.claude/skills)"
    ;;
  all)
    install_to "$HOME/.claude/skills" "Claude Code"
    install_to "$HOME/.codex/skills" "OpenAI Codex"
    install_to "$HOME/.gemini/antigravity/skills" "Antigravity"
    ;;
  *)
    echo "사용법: bash install.sh [all|claude|codex|antigravity|local]"
    exit 1
    ;;
esac

echo ""
echo "환경 체크:"

if command -v python3 >/dev/null 2>&1; then
  PY_BIN="python3"
elif command -v python >/dev/null 2>&1; then
  PY_BIN="python"
else
  PY_BIN=""
fi

if [ -z "$PY_BIN" ]; then
  echo "  [!] Python 3.9+ 미설치 (Ubuntu: sudo apt install python3 python3-pip / macOS: brew install python)"
else
  if "$PY_BIN" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)'; then
    PY_VER="$("$PY_BIN" -c 'import sys; print(sys.version.split()[0])')"
    echo "  [OK] Python $PY_VER 설치됨 (3.9+ 기준 충족)"
  else
    PY_VER="$("$PY_BIN" -c 'import sys; print(sys.version.split()[0])')"
    echo "  [!] Python $PY_VER 감지됨 — Python 3.9 이상으로 업그레이드해 주세요"
  fi
fi

if command -v ffmpeg >/dev/null 2>&1; then
  echo "  [OK] ffmpeg 설치됨"
else
  echo "  [!] ffmpeg 미설치 (Ubuntu: sudo apt install ffmpeg / macOS: brew install ffmpeg)"
fi

if [ -n "$PY_BIN" ]; then
  if ! "$PY_BIN" -c "import playwright" >/dev/null 2>&1; then
    echo "  [!] playwright 패키지 미설치 → pip install playwright && playwright install chromium"
  else
    echo "  [OK] playwright 패키지 설치됨"
    if "$PY_BIN" -c '
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    b.close()
' >/dev/null 2>&1; then
      echo "  [OK] Playwright Chromium 실행 확인됨"
    else
      echo "  [!] Playwright Chromium 실행 실패 → playwright install chromium"
    fi
  fi
fi

echo ""
echo "설치 완료! 이제 에이전트에게 이렇게 말해 보세요:"
echo "  \"안 쓰는 구독 정리하자는 쇼츠 만들어줘\""
