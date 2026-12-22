# 📖 TVCF Motion Skill 초보자 친절 사용법 (`GUIDE.md`)

코딩을 잘 몰라도 **설치 1번 + 말 한마디**로 바로 쓸 수 있게 정리한 실전 가이드입니다.

---

## 1단계. 처음 한 번만 설치하기

### 필요한 프로그램 3가지
1. **Python 3.9 이상** (권장: 3.12)
   - Windows: `winget install Python.Python.3.12`
   - macOS: `brew install python`
   - Ubuntu / Linux / WSL: `sudo apt install python3 python3-pip`
2. **FFmpeg** (영상·소리 합치는 무료 도구)
   - Windows: `winget install Gyan.FFmpeg`
   - macOS: `brew install ffmpeg`
   - Ubuntu / Linux / WSL: `sudo apt install ffmpeg`
3. **Python Playwright + Chromium** (화면을 정교하게 찍는 브라우저 도구)
   ```bash
   pip install playwright
   playwright install chromium
   ```

### 스킬 설치 (한 줄로 끝!)
`tvcf-motion-skill` 폴더 안에서 운영체제에 맞는 명령어를 실행하세요.

- **macOS / Linux / WSL:**
  ```bash
  bash install.sh
  ```
- **Windows (PowerShell):**
  ```powershell
  powershell -ExecutionPolicy Bypass -File .\install.ps1
  ```

실행하면 **Claude Code · OpenAI Codex · Antigravity** 스킬 폴더에 자동으로 설치됩니다.
- 특정 도구에만 넣고 싶다면:
  - `bash install.sh claude` / `.\install.ps1 -Target claude` (Claude Code만)
  - `bash install.sh codex` / `.\install.ps1 -Target codex` (Codex만)
  - `bash install.sh antigravity` / `.\install.ps1 -Target antigravity` (Antigravity만)
  - `bash install.sh local` / `.\install.ps1 -Target local` (현재 작업 중인 프로젝트 폴더에만)
- **Grok / ChatGPT / 기타 AI 봇에서 쓸 때**:  
  별도 설치 없이 `SKILL.md` 내용과 `presets/`, `scripts/`, `templates/` 폴더를 그대로 첨부하고 *"이 스킬 규칙대로 만들어줘"*라고 말하면 됩니다!

### 업데이트 방법 (기존 사용자)
`git pull` 후 설치 스크립트를 다시 실행하면, 기존 폴더는 **날짜 붙은 백업(`.bak-YYYYMMDD-HHMMSS`)**으로 안전하게 복사되고 내가 추가한 파일은 지워지지 않습니다.
```bash
git pull
bash install.sh              # macOS / Linux / WSL
# Windows: powershell -ExecutionPolicy Bypass -File .\install.ps1
```

---

## 2단계. AI에게 시키는 법 (형식 이름 몰라도 OK!)

**굳이 형식 번호나 파일 이름을 외워서 입력할 필요 없습니다!**  
AI에게 평소 말하듯 편하게 이야기하면, `SKILL.md`의 자동 선택 규칙을 보고 **9가지 형식 중 가장 어울리는 형식을 알아서 골라(필요하면 섞어서)** 만들어 줍니다.

- *"아이폰이랑 갤럭시 비교하는 쇼츠 만들어줘"* → 자동으로 **비교형식(`1_compare`)** 선택!
- *"우리 가게 신메뉴 출시 광고 15초짜리로 뽑아줘"* → 자동으로 **홍보형식(`2_promo`)** 선택!
- *"이번 분기 매출 42% 성장한 리포트 영상 만들어줘"* → 자동으로 **자료형식(`3_data`)** 선택!
- *"초보자 운동 꿀팁 3가지 카드뉴스로 만들어줘"* → 자동으로 **번호형 소개(`4_numbered`)** 선택!

직접 원하는 느낌을 딱 집어 지정하고 싶을 때만 아래 문장을 복사해서 쓰세요!

### 1) 비교형식 (`presets/1_compare.json`)
> `tvcf-motion-skill`의 **비교형식**으로 `[무료 AI vs 유료 AI]` 비교 영상 만들어줘.  
> 세로형(9:16), 10초 내외, A/B 투표 카드뉴스 포함해서 렌더링 전에 꼭 감사(`1_layout_guard.py`) 통과시켜줘.

### 2) 홍보형식 (`presets/2_promo.json`)
> `tvcf-motion-skill`의 **홍보형식**으로 `[내 앱/서비스 이름]` 공중파 15초 광고 영상 만들어줘.  
> 핵심 장점은 `[장점 1]`, `[장점 2]`, `[장점 3]`이고, 128 BPM V2 사운드랑 마퀴 리본 넣어줘.

### 3) 자료형식 (`presets/3_data.json`)
> `tvcf-motion-skill`의 **자료형식**으로 이번 달 성과 리포트 영상 만들어줘.  
> 도넛 게이지 `[92%]`랑 막대 차트 `[A: 24%, B: 51%, C: 88%]` 넣고 도트 모눈 배경으로 뽑아줘.

### 4) 번호형 소개 (`presets/4_numbered.json`)
> `tvcf-motion-skill`의 **번호형 소개**로 `[초보자가 꼭 알아야 할 영상 팁 3가지]` 카드뉴스 영상 만들어줘.  
> 네오-브루탈 스티커 카드 스타일로 경쾌한 팝 효과음 입혀줘.

### 5) 감각적 디자인 (`presets/5_editorial.json`)
> `tvcf-motion-skill`의 **감각적 디자인**으로 `[내 브랜드/전시/포트폴리오]` 인트로 영상 만들어줘.  
> 매거진 포스터랑 대형 따옴표 인용 카드 넣고 잔잔한 로즈 코드 효과음 써줘.

### 6) 영상퀄리티형 (`presets/6_cinema.json`)
> `tvcf-motion-skill`의 **영상퀄리티형**으로 가로형(16:9) `[내 채널/브랜드명]` 시네마틱 티저 만들어줘.  
> 2.39:1 레터박스랑 틸&오렌지 색감, 묵직한 브람(BRAAM) 사운드로 마감해줘.

### 7) SaaS/핀테크 UI 런칭 (`presets/7_product_ui.json`)
> `tvcf-motion-skill`의 **7번 product_ui**로 가로형(16:9) `[내 서비스/패스 이름]` 런칭 영상 만들어줘.  
> 마우스 커서가 `+` 수량·결제 버튼을 누르고 동심원 도트 매트릭스 카운터로 터지게 해줘.

### 8) 다크 글래스 마이크로 UI (`presets/8_micro_ui.json`)
> `tvcf-motion-skill`의 **8번 micro_ui**로 4:5 글래스모픽 독 루프 영상 만들어줘.  
> 아이콘 그리드 위를 5색 네온 파스텔 혜성 점이 뛰는 느낌으로 뽑아줘.

### 9) 친근한 앱 채팅 데모 (`presets/9_friendly_demo.json`)
> `tvcf-motion-skill`의 **9번 friendly_demo**로 세로형(9:16) `[내 앱 이름]` 데모 영상 만들어줘.  
> 채팅 말풍선 대화 → 파란 커서 타이핑 → 컨페티 엔딩 순서로 부드러운 벨 효과음 넣어줘.

---

## 3단계. 코드 몰라도 문구·색감만 직접 바꾸기

`presets/` 안의 JSON 파일을 메모장이나 VS Code로 열어 **따옴표 안의 한글과 숫자만** 바꾸면 끝입니다!

| 항목 | 쉬운 뜻 | 바꿀 수 있는 예시 |
| --- | --- | --- |
| `"format"` | 배경 DNA & 효과음 분위기 | `"compare"`, `"promo"`, `"data"`, `"numbered"`, `"editorial"`, `"cinema"` |
| `"width"` / `"height"` | 화면 비율 | 세로형 `1080`×`1920` / 가로형 `1920`×`1080` |
| `"bpm"` | 비트 속도 | 느리고 묵직 `96` / 일반 `118` / 신나는 광고 `128` |
| `"theme"` | 씬별 색감 반전 | `"editorial-light"`, `"broadcast-dark"`, `"alert-punch"`, `"alert-punch-dark"`, `"electric-blue"` |
| `"headline"` | 큰 제목 (`\n`으로 줄바꿈) | `"이제, 광고처럼\n터집니다."` |
| `"start"` / `"duration"` | 시작 시간 / 지속 시간(초) | `0.0` / `2.4` |

> 💡 **꿀팁:** 글자를 조금 길게 써도 걱정하지 마세요! `Auto-Fit` 엔진이 박스 안에 딱 맞게 폰트 크기를 자동으로 조절해 줍니다.

---

## 4단계. 터미널에서 직접 4줄로 돌려보기

AI 없이 내가 직접 확인하고 싶을 때는 아래 **4줄을 위에서 아래로** 복사해서 붙여넣으면 됩니다.  
*(예시는 `presets/1_compare.json` 기준 — 다른 형식으로 이름만 바꾸세요!)*

```bash
# ① 글자 넘침·겹침·안전영역·대비 검사 (PASS 떠야 다음 단계 통과!)
python3 scripts/1_layout_guard.py --storyboard presets/1_compare.json --out work/audit.json

# ② 형식별 V2 효과음 & 비트 자동 생성 (외부 API 비용 0원)
python3 scripts/2_sfx_studio.py --storyboard presets/1_compare.json --out work/audio.wav

# ③ MP4 렌더링 (--fast 빼면 고화질 마스터 PNG 모드!)
python3 scripts/3_render_tvcf.py \
  --storyboard presets/1_compare.json \
  --audio work/audio.wav \
  --audit work/audit.json \
  --out work/output.mp4 \
  --fast

# ④ 씬별 검수용 한 장짜리 이미지(PNG) 생성
python3 scripts/4_preview_sheet.py \
  --video work/output.mp4 \
  --storyboard presets/1_compare.json \
  --out work/preview.png
```

완성된 파일은 모두 `work/` 폴더 안에 생깁니다!
- `work/output.mp4` → 바로 X·유튜브·인스타·카톡에 올릴 수 있는 최종 영상
- `work/preview.png` → 전체 장면을 한눈에 검수하는 사진판

---

## 5단계. 자주 묻는 질문 & 문제 해결 (FAQ)

- **Q. `1_layout_guard.py`에서 `FAIL`이 떠서 영상이 안 만들어져요!**  
  A. 정상입니다! 글자가 넘치거나 겹친 채로 영상이 망가지는 걸 막아준 거예요. 터미널에 뜬 문구(`OVERFLOW`, `SAFE_ZONE`, `COLLISION`)를 AI에게 그대로 붙여넣고 *"이 이슈 고쳐서 다시 PASS 시켜줘"*라고 하면 됩니다.
- **Q. 렌더링이 생각보다 오래 걸려요!**  
  A. 초안 확인할 때는 꼭 **`--fast`** 옵션을 붙이세요. 내용·타이밍이 다 마음에 들면 마지막에만 `--fast`를 빼고 고화질 마스터로 뽑으면 시간을 크게 아낄 수 있습니다.
- **Q. 한글이 네모(`□□□`)로 깨져 나와요!**  
  A. 한글 고딕(Pretendard)·명조(Noto Serif KR)는 `templates/fonts/`에 내장되어 있어 별도 설치가 필요 없습니다. 일본어·중국어를 쓸 때만 `sudo apt install fonts-noto-cjk`를 설치하면 됩니다.
- **Q. 내가 원하는 효과음이 더 강하거나 약했으면 좋겠어요!**  
  A. `presets/*.json`에서 `"format"`을 `"promo"`(신남) / `"cinema"`(웅장) / `"editorial"`(잔잔)로 바꾸거나, `"bpm"` 숫자를 조절해 보세요.

---

## 6단계. 내 GitHub에 올려서 공유하기

```bash
cd tvcf-motion-skill
git add .
git commit -m "Initial release: TVCF Motion Skill V2 (6 formats + Zero-Overflow)"
git remote add origin https://github.com/<내아이디>/<레포이름>.git
git push -u origin main
```

올릴 때 `work/` 폴더는 `.gitignore`에 이미 제외되어 있어, 불필요한 임시 영상 없이 깔끔하게 소스코드와 프리셋만 올라갑니다!
