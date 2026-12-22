#!/usr/bin/env bash
# install.sh — Claude Code / Codex / Antigravity / Grok 공용 원클릭 설치 스크립트
set -euo pipefail

SKILL_NAME="tvcf-motion-skill"
SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "========================================="
echo "  TVCF Motion Skill 설치를 시작합니다"
echo "========================================="

install_to() {
  local dest="$1"
  local label="$2"
  mkdir -p "$dest"
  rm -rf "$dest/$SKILL_NAME"
  mkdir -p "$dest/$SKILL_NAME"
  cp -R "$SRC_DIR/SKILL.md" "$SRC_DIR/README.md" "$SRC_DIR/GUIDE.md" "$SRC_DIR/LICENSE" "$SRC_DIR/references" "$SRC_DIR/presets" "$SRC_DIR/scripts" "$SRC_DIR/templates" "$SRC_DIR/examples" "$dest/$SKILL_NAME/"
  chmod +x "$dest/$SKILL_NAME/scripts/"*.py
  echo "[OK] $label 설치 완료 → $dest/$SKILL_NAME"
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
command -v ffmpeg >/dev/null 2>&1 && echo "  [OK] ffmpeg 설치됨" || echo "  [!] ffmpeg 미설치 (Ubuntu: sudo apt install ffmpeg / macOS: brew install ffmpeg)"
python3 -c "import playwright" >/dev/null 2>&1 && echo "  [OK] playwright 설치됨" || echo "  [!] playwright 미설치 (pip install playwright && playwright install chromium)"
echo ""
echo "설치 완료! 이제 에이전트에게 이렇게 말해 보세요:"
echo "  \"tvcf-motion-skill로 15초짜리 공중파 광고 느낌의 9:16 모션그래픽 만들어줘\""
