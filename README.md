# 🎬 TVCF Motion Skill

> **"글자 1px도 안 삐져나오고, 공중파 광고처럼 터지는"**  
> Claude Code · OpenAI Codex · Grok · Antigravity 공용 **모션그래픽 제작 스킬**

> **처음이신가요?** 설치부터 복붙 프롬프트, FAQ까지 단계별로 정리된 **[GUIDE.md (초보자 친절 사용법)](./GUIDE.md)** 부터 읽어보세요!

기존 AI 영상 스킬들은 **폰트 크기를 눈대중으로 찍어서** 한글이 박스 밖으로 넘치거나, 어절이 뚝 끊기거나, 밋밋한 파워포인트 슬라이드처럼 나오기 일쑤였습니다.

**TVCF Motion Skill**은 그 문제를 4가지 엔지니어링 장치로 끝냈습니다.

## ✨ 핵심 특이점 4가지

1. **실측 기반 한글 Auto-Fit 엔진** (`templates/tvcf_stage.html`)
   - 웹폰트가 완전히 로딩된 뒤 실제 브라우저 픽셀 폭·높이를 측정해 **이진 탐색**으로 딱 맞는 최대 폰트 크기를 자동 계산합니다.
   - `word-break: keep-all` 기본 내장으로 한글 단어가 중간에 어색하게 끊기지 않습니다.
2. **수학적 Zero-Overflow 감사관** (`scripts/1_layout_guard.py`)
   - `OVERFLOW`(넘침), `COLLISION`(겹침), `SAFE_ZONE`(쇼츠/릴스 UI 침범), `CONTRAST`(명암 대비)를 숫자로 검사합니다.
   - **하나라도 `FAIL`이면 최종 MP4 렌더링을 자동 차단**합니다!
3. **형식별 V2 사운드 스튜디오** (`scripts/2_sfx_studio.py`)
   - 외부 API 비용 **0원**, 순수 파이썬으로 형식별 맞춤 사운드(브람, 신스 스탭, 클랩, 리버스 심벌, 마림바, 로즈 코드, 스테레오 휩 우쉬) 자동 합성
   - FFmpeg `loudnorm`으로 유튜브·릴스·X 표준 **48kHz / -14 LUFS** 음량 정규화
4. **AI 아트 디렉터용 컨택트 시트 검수** (`scripts/4_preview_sheet.py`)
   - 완성된 MP4의 씬별 핵심 장면을 한 장의 PNG로 모아 시각 검수를 마칩니다.

---

## 🎨 9가지 모션그래픽 형식 (`presets/`)

형식마다 **고유 배경 DNA + 카드/UI 레이아웃 + 효과음 팔레트**가 전부 다르게 설계되어 있습니다.

| # | 형식 | 프리셋 파일 | 고유 배경 & 레이아웃 & 사운드 |
| --- | --- | --- | --- |
| 1 | **비교형식** | `presets/1_compare.json` | 대각선 스플릿 + VS 듀얼 + A/B 투표 게이지 + 좌/우 스테레오 타격 |
| 2 | **홍보형식** | `presets/2_promo.json` | 스피드라인 + 흐르는 마퀴 리본 + 128 BPM 신스 스탭·리버스 심벌 |
| 3 | **자료형식** | `presets/3_data.json` | 블루프린트 도트 모눈 + SVG 도넛 차트 + 막대 차트 + 소나 핑 |
| 4 | **번호형 소개** | `presets/4_numbered.json` | 네오-브루탈 하드 섀도우 + 기울어진 스티커 + 마림바·클랩 팝 |
| 5 | **감각적 디자인** | `presets/5_editorial.json` | 뮤지엄 아치 프레임 + 세리프 인용구 카드 + 로즈 Maj9·종이 질감 |
| 6 | **영상퀄리티형** | `presets/6_cinema.json` | 틸&오렌지 그레이딩 + 35mm 필름 퍼포레이션 + 2.39:1 레터박스 + 브람 |
| 7 | **SaaS/핀테크 UI 런칭** | `presets/7_product_ui.json` | 라이브 커서 결제 모달(`+`→스피너→완료) + 동심원 도트 카운터 |
| 8 | **다크 글래스 마이크로 UI** | `presets/8_micro_ui.json` | 아이콘 그리드 스포트라이트 + 포물선 컬러 혜성 + 글래스 필 독 |
| 9 | **친근한 앱 채팅 데모** | `presets/9_friendly_demo.json` | 스카이 블루 그라데이션 + iOS 채팅 버블 + 파란 커서 타이핑·컨페티 |

---

## 📁 초보자도 한눈에 보는 폴더 구조

```text
tvcf-motion-skill/
├── GUIDE.md                  # ⭐ 초보자 친절 사용법 (복붙 프롬프트 포함!)
├── SKILL.md                  # AI가 읽는 설명서 (핵심!)
├── references/
│   ├── formats-catalog.md    # 6가지 모션그래픽 형식 가이드
│   ├── tvcf-formula.md       # 공중파 15초 광고 4단 공식
│   ├── typography-rules.md   # 한글 Auto-Fit & 안전영역 규칙
│   └── mood-presets.md       # 트렌디 광고 룩북 4종
├── presets/                  # 6가지 형식별 바로 쓰는 JSON 프리셋
│   ├── 1_compare.json
│   ├── 2_promo.json
│   ├── 3_data.json
│   ├── 4_numbered.json
│   ├── 5_editorial.json
│   └── 6_cinema.json
├── templates/
│   └── tvcf_stage.html       # 6종 전용 무대 & Auto-Fit 실측 엔진
├── scripts/
│   ├── 1_layout_guard.py     # ① 넘침·겹침·대비 감사관
│   ├── 2_sfx_studio.py       # ② 128 BPM 효과음 생성기
│   ├── 3_render_tvcf.py      # ③ 방송급 MP4 렌더러 (--fast 지원)
│   └── 4_preview_sheet.py    # ④ 검수용 컨택트 시트 생성기
├── examples/
│   ├── demo_tvcf_9x16.json   # 15초 세로형(쇼츠/릴스) 데모 광고
│   └── demo_tvcf_16x9.json   # 15초 가로형(유튜브/TVCF) 데모 광고
├── install.sh                # macOS / Linux / WSL 설치·업데이트 스크립트
└── install.ps1               # Windows 설치·업데이트 스크립트
```

---

## 🚀 30초 빠른 시작

### 1) 준비물
- **Python 3.9 이상** (권장: 3.12)
- **`ffmpeg`**
  - Windows: `winget install Gyan.FFmpeg` / `winget install Python.Python.3.12`
  - macOS: `brew install ffmpeg python`
  - Ubuntu / Linux / WSL: `sudo apt install ffmpeg python3 python3-pip`
- **`playwright` + Chromium**
  ```bash
  pip install playwright
  playwright install chromium
  ```

### 2) 스킬 설치 (원클릭)
- **macOS / Linux / WSL:**
  ```bash
  bash install.sh           # Claude Code + Codex + Antigravity 동시 설치
  # 또는 개별 설치: claude | codex | antigravity | local
  bash install.sh claude
  bash install.sh local     # 현재 프로젝트에만 설치
  ```
- **Windows (PowerShell):**
  ```powershell
  powershell -ExecutionPolicy Bypass -File .\install.ps1
  # 또는 개별 설치: -Target claude | codex | antigravity | local
  powershell -ExecutionPolicy Bypass -File .\install.ps1 -Target claude
  powershell -ExecutionPolicy Bypass -File .\install.ps1 -Target local
  ```

> **Grok / 기타 에이전트**에서는 `SKILL.md`와 `scripts/` 폴더를 그대로 첨부/제공하면 똑같이 작동합니다.

### 3) 업데이트 방법
설치 스크립트는 기존 폴더를 통째로 지우지 않고 **날짜가 붙은 백업(`.bak-YYYYMMDD-HHMMSS`)**을 만든 뒤 스킬 파일만 덮어쓰므로, 직접 추가한 파일은 안전하게 보존됩니다.
```bash
git pull
bash install.sh             # macOS / Linux / WSL
# Windows PowerShell:
# powershell -ExecutionPolicy Bypass -File .\install.ps1
```

### 4) 직접 데모 영상 뽑아보기
```bash
# 1. 실측 감사 (PASS 떠야 다음 단계 통과!)
python3 scripts/1_layout_guard.py --storyboard examples/demo_tvcf_9x16.json --out work/audit.json

# 2. 128 BPM 효과음 & 비트 생성
python3 scripts/2_sfx_studio.py --storyboard examples/demo_tvcf_9x16.json --out work/audio.wav

# 3. 최종 MP4 렌더링 (필름 그레인 + 48kHz / -14 LUFS 음량 정규화)
#    --fast 옵션을 붙이면 초안 확인용으로 2~3배 빠르게 렌더링됩니다!
python3 scripts/3_render_tvcf.py \
  --storyboard examples/demo_tvcf_9x16.json \
  --audio work/audio.wav \
  --audit work/audit.json \
  --out work/demo_tvcf_9x16.mp4

# 4. 검수용 컨택트 시트 PNG 생성
python3 scripts/4_preview_sheet.py \
  --video work/demo_tvcf_9x16.mp4 \
  --storyboard examples/demo_tvcf_9x16.json \
  --out work/preview_sheet.png
```

---

## ✏️ 문구·색상 바꾸는 법 (코드 몰라도 OK!)

`examples/demo_tvcf_9x16.json`을 복사해서 텍스트와 `theme`만 바꿔보세요!

- `editorial-light` : 토스·애플 감성 오프화이트
- `broadcast-dark` : 갤럭시·리니어 감성 옵시디언 블랙
- `alert-punch` : 강렬한 버밀리온 스냅 컷
- `alert-punch-dark` : 긴장감 있는 다크 크림슨
- `electric-blue` : 임팩트 코발트 블루 + 애시드 라임

## 📄 라이선스
- 코드: [MIT License](./LICENSE) — 자유롭게 수정·배포·GitHub 공개 가능합니다.
- 내장 폰트: `templates/fonts/PretendardVariable.woff2` ([SIL OFL 1.1](./templates/fonts/OFL-Pretendard.txt)), `templates/fonts/NotoSerifKR-Bold-{ko,en}.woff2` ([SIL OFL 1.1](./templates/fonts/OFL-NotoSerifKR.txt)) — 어느 OS/기기에서도 고딕·명조 모두 동일한 타이포그래피로 렌더링됩니다.
