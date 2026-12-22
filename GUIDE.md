# 📖 처음 쓰는 분을 위한 사용법

코딩을 몰라도 설치 한 번이면 말로 영상을 만들 수 있습니다.

## 1. 설치
### 1) 준비물
- **Python 3.9 이상**
- **ffmpeg**
  - 윈도우: `winget install Python.Python.3.12` 그리고 `winget install Gyan.FFmpeg`
  - 맥: `brew install ffmpeg python`
  - 리눅스 / WSL: `sudo apt install ffmpeg python3 python3-pip`
- **Playwright와 Chromium**
  ```bash
  pip install playwright numpy scipy pillow
  playwright install chromium
  ```

### 2) 설치
```bash
git clone https://github.com/gilbaksa-studio/tvcf-motion-skill
cd tvcf-motion-skill
bash install.sh            # 맥 / 리눅스 / WSL
```
```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1   # 윈도우
```
Claude Code, Codex, Antigravity에 한 번에 설치됩니다. 하나만 설치하려면 `bash install.sh claude` 또는 `-Target claude`처럼 고르세요(`claude`, `codex`, `antigravity`, `local`).

### 3) 업데이트
`git pull` 하고 설치 스크립트를 다시 실행하세요. 기존 폴더는 날짜가 붙은 백업(`.bak-날짜`)으로 통째로 복사해 둔 뒤 업데이트합니다.

## 2. 이렇게 말하세요
형식 이름은 몰라도 됩니다. 평소 말하듯 부탁하면 알아서 고릅니다.

- 「헬스장이랑 홈트 1년 비용 비교하는 쇼츠 만들어줘」 → 1 비교
- 「우리 가게 신메뉴 광고 만들어줘」 → 2 홍보
- 「설문 결과 5명 중 3명이 그렇다고 했어, 영상으로 만들어줘」 → 3 자료
- 「운동 미루는 핑계 TOP 3」 → 4 번호
- 「하루를 비우는 글귀 영상」 → 5 감성
- 「내 웹소설 예고편, 가로로」 → 6 시네마
- 「설정 세 개 끄면 돈이 줄어드는 화면」 → 7 화면 조작
- 「어두운 앱 분위기로 짧게」 → 8 작은 화면
- 「사기 문자 예시를 대화로 보여줘」 → 9 채팅
- 「퇴직금 계산을 차분하게 정리해줘」 → 10 깔끔

콕 집어 「4번으로 만들어줘」라고 해도 됩니다.

## 3. 고치고 싶을 때
- 「색을 초록으로 바꿔줘」
- 「음악을 피아노로 바꿔줘」
- 「두 번째 장면 문구를 이렇게 바꿔줘: …」
- 「음악 빼고 효과음만 넣어줘」

## 4. 자주 묻는 질문
- **경고가 나와요.** 글씨가 화면 밖이나 쇼츠 버튼 자리에 걸린 것입니다. 경고를 AI에게 그대로 보여주고 고쳐 달라고 하세요.
- **느려요.** 초안은 `--fps 30`으로 뽑고 마지막에만 60fps로 뽑으세요.
- **브라우저가 없다고 나와요.** `python -m playwright install chromium`을 실행하세요.
- **음악을 써도 되나요?** 전부 코드로 합성한 소리입니다.
- **일본어나 중국어도 되나요?** 내장 글꼴은 한글과 영문용입니다.
