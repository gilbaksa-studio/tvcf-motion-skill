# 🎬 TVCF Motion Skill

> **Zero-Overflow, Broadcast-Grade Motion Graphics Skill**  
> Works across **Claude Code · OpenAI Codex · Grok · Antigravity**

Most AI motion-graphics skills guess font sizes blindly — causing clipped headlines, awkward wraps, overlapping cards, and flat PowerPoint-style slides.

**TVCF Motion Skill** fixes that with **real browser DOM measurement + strict PASS/FAIL auditing + 9 distinct visual & sound worlds**.

*(한국어 문서는 [README.md](./README.md) · 초보자 가이드는 [GUIDE.md](./GUIDE.md)를 확인하세요.)*

## ✨ What Makes It Different

1. **Binary-Search Auto-Fit Typography** (`templates/tvcf_stage.html`) — Waits for `document.fonts.ready`, measures real pixel bounds, and fits text to the largest readable size with zero overflow.
2. **Zero-Blind-Spot Layout Guard** (`scripts/1_layout_guard.py`) — Blocks rendering if ANY scene fails `OVERFLOW`, `STATIC_OVERFLOW`, `PARENT_ESCAPE`, `COLLISION`, `CHROME_COLLISION`, `SAFE_ZONE`, or `CONTRAST`.
3. **9 Distinct Formats + Per-Scene DNA Morphing** (`presets/1_~9_*.json`) — Just speak naturally; your agent automatically routes your prompt to the best format (or blends multiple formats inside one showreel).
4. **Zero-API Local Sound Studio** (`scripts/2_sfx_studio.py`) — Pure Python stdlib synthesizer generating per-format audio (electro stabs, claps, reverse cymbals, stereo whip whooshes, braam, marimba, Rhodes Maj9), mastered to **48kHz / -14 LUFS**.
5. **Multilingual / i18n Ready** — Set `"lang": "en" | "ko" | "ja" | "zh" | "ar" ...` for automatic CJK/Latin wrapping, RTL direction, and customizable UI card labels.

## 🎨 9 Built-In Formats

| # | Format | Preset | Visual DNA & Signature Scenes |
| --- | --- | --- | --- |
| 1 | Compare | `presets/1_compare.json` | Diagonal VS split, `split_duel`, `choice_poll` |
| 2 | Broadcast Promo | `presets/2_promo.json` | Speedlines, scrolling marquee, 4-beat TVCF formula |
| 3 | Data Brief | `presets/3_data.json` | Blueprint dot matrix, SVG `data_ring`, `data_chart` |
| 4 | Numbered List | `presets/4_numbered.json` | Neo-Brutal hard shadows, tilted stickers (`neo_step`) |
| 5 | Editorial Design | `presets/5_editorial.json` | Museum arch cutout, serif/sans poster, `quote_card` |
| 6 | Cinema Film | `presets/6_cinema.json` | Teal & Orange, 35mm perforations, 2.39:1 letterbox, BRAAM |
| 7 | SaaS / Product UI | `presets/7_product_ui.json` | Live mouse cursor checkout (`cursor_ui`) + radial `dot_counter` |
| 8 | Dark Glass Micro UI | `presets/8_micro_ui.json` | Spotlight icon matrix + parabolic comet `glass_dock` |
| 9 | Friendly App Demo | `presets/9_friendly_demo.json` | Sky-blue gradient, iOS `chat_demo`, blinking `caret_type` + confetti |

## 🚀 Quick Start

### Prerequisites
- **Python 3.9+** (3.12 recommended)
- **`ffmpeg`**
  - Windows: `winget install Gyan.FFmpeg` & `winget install Python.Python.3.12`
  - macOS: `brew install ffmpeg python`
  - Ubuntu / Linux / WSL: `sudo apt install ffmpeg python3 python3-pip`
- **`playwright` + Chromium:** `pip install playwright && playwright install chromium`

### Install
```bash
# macOS / Linux / WSL (options: all | claude | codex | antigravity | local)
bash install.sh
```
```powershell
# Windows PowerShell (options: -Target all | claude | codex | antigravity | local)
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

### Update
Re-running the installer creates a timestamped backup (`tvcf-motion-skill.bak-YYYYMMDD-HHMMSS`) and overwrites only skill files, keeping any custom files you added:
```bash
git pull
bash install.sh # or: powershell -ExecutionPolicy Bypass -File .\install.ps1
```

### Run the 4-Step Pipeline
```bash
python3 scripts/1_layout_guard.py --storyboard examples/showreel_9in1_9x16.json --out work/audit.json
python3 scripts/2_sfx_studio.py --storyboard examples/showreel_9in1_9x16.json --out work/audio.wav
python3 scripts/3_render_tvcf.py --storyboard examples/showreel_9in1_9x16.json --audio work/audio.wav --audit work/audit.json --out work/showreel.mp4 --fast
python3 scripts/4_preview_sheet.py --video work/showreel.mp4 --storyboard examples/showreel_9in1_9x16.json --out work/preview.png
```

## License
- Code: [MIT License](./LICENSE)
- Bundled fonts: `templates/fonts/PretendardVariable.woff2` ([SIL OFL 1.1](./templates/fonts/OFL-Pretendard.txt)), `templates/fonts/NotoSerifKR-Bold-{ko,en}.woff2` ([SIL OFL 1.1](./templates/fonts/OFL-NotoSerifKR.txt)) — consistent sans & serif rendering across every machine.

