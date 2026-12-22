# 🎬 TVCF Motion Skill

> **Give it one topic, get a motion graphics video with its own music.**
> Works with Claude Code, OpenAI Codex and Antigravity. [한국어](./README.md)

![Preview of all 10 formats](./docs/preview.jpg)

All ten videos above were made from a single topic: subscriptions you no longer use.

## Highlights
- **10 formats, picked for you**: describe the video and the agent chooses the format.
- **Original music per format**, synthesised in code. No paid API.
- **Motion that explains**: coins fall through a hole, toggles cut the total, bars stack up by month.
- **Measured type**: text is sized from real measurements, with a warning if it enters the Shorts button area.
- **60 fps** in 9:16, 16:9 and 4:5.

## Formats

| # | Format | What it looks like |
|---|---|---|
| 1 | Compare | Two sides head to head while one number runs away |
| 2 | Promo | Hard cuts and huge type for short ads |
| 3 | Data | One number, proven large |
| 4 | Numbered | Top 3 lists and steps, one at a time |
| 5 | Editorial | Words surface one by one, over slow piano |
| 6 | Cinema | Widescreen trailer titles with a heartbeat |
| 7 | Product UI | A cursor clicks and the total drops |
| 8 | Micro UI | One dark dial, 4:5 |
| 9 | Chat | A conversation that lands a punchline |
| 10 | Clean | Calm explainers, sums and deadlines |

The bundled fonts cover Korean and Latin text. Labels and units inside scenes can be set to any language.

## Quick start: paste this into your AI

Use an agent that can run commands, such as Claude Code, Codex or Antigravity, and change the topic.

```text
https://github.com/gilbaksa-studio/tvcf-motion-skill
Clone this repo, read AGENTS.md and SKILL.md, tell me briefly what it can do, then follow them to make a video.
Pick the format yourself, install whatever is missing, and give me the finished mp4.
Topic: cancelling subscriptions I no longer use
```

Only Python 3.9+ is required. Packages, ffmpeg and Chromium install themselves on the first run.

## Install as a skill

```bash
git clone https://github.com/gilbaksa-studio/tvcf-motion-skill && cd tvcf-motion-skill
bash install.sh        # options: all | claude | codex | antigravity | local
```
```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1   # Windows
```

Then ask your agent for a video, or render a preset yourself:

```bash
python3 render.py presets/1_compare.json --check
python3 render.py presets/1_compare.json out.mp4
```

To update, run `git pull` and the installer again. Your existing folder is backed up first.

The earlier broadcast-style version is kept at [this commit](https://github.com/gilbaksa-studio/tvcf-motion-skill/tree/b43807f).

## License
Code: [MIT](./LICENSE). Fonts (Pretendard, Noto Serif KR): SIL OFL 1.1.
