# 🎬 TVCF Motion Skill

> **주제 하나만 말하면, 음악까지 붙은 모션그래픽 영상이 나옵니다.**
> Claude Code · OpenAI Codex · Antigravity 공용 스킬 · [English](./README_EN.md) · [처음이신가요? 사용법](./GUIDE.md)

![10가지 형식 미리보기](./docs/preview.jpg)

위 영상 10개는 모두 「안 쓰는 구독」이라는 주제 하나로 만들었습니다.

## 바로 쓰기: 이 문장을 AI에 복사하세요

Claude Code, Codex, Antigravity처럼 **명령을 실행할 수 있는 AI**에 붙여넣고 마지막 줄의 주제만 바꾸면 됩니다.

```text
https://github.com/gilbaksa-studio/tvcf-motion-skill
이 저장소를 받아서 AGENTS.md와 SKILL.md를 읽고, 뭘 할 수 있는지 짧게 알려준 뒤 그대로 따라서 영상을 만들어줘.
형식은 네가 골라주고, 설치가 필요한 건 알아서 설치해줘. 완성된 mp4 파일을 나에게 줘.
주제: 안 쓰는 구독 정리하기
```

컴퓨터에 Python 3.9 이상만 있으면 나머지는 처음 실행할 때 자동으로 설치됩니다.

## 특징
- **형식 10가지, 고르는 건 AI가**: 번호를 몰라도 말한 내용에 맞는 형식을 알아서 고릅니다.
- **형식마다 전용 음악**: 하우스, 피아노, 우쿨렐레, 심장 소리까지 코드로 작곡합니다. 외부 API 비용 0원.
- **내용을 설명하는 움직임**: 돈이 구멍으로 빠지고, 스위치를 끄면 금액이 줄고, 막대가 달마다 쌓입니다.
- **글자 넘침 방지**: 글씨 크기를 실제로 재서 맞추고, 쇼츠 버튼 자리를 침범하면 경고합니다.
- **60fps, 세로·가로·4:5**: 20초 영상이 CPU 2개에서 약 25초면 나옵니다.

## 형식 10가지

| # | 형식 | 어떤 영상 | 이럴 때 |
|---|---|---|---|
| 1 | **비교** | 둘 중 뭐가 나은지 한 줄씩 맞붙이는 비교 영상 | 「A vs B」, 「뭐가 나아?」, 장단점, 전후 |
| 2 | **홍보** | 강한 컷과 큰 글씨로 밀어붙이는 짧은 광고 | 홍보, 광고, 출시, 이벤트, 채널 소개. 형식이 애매한 짧은 광고도 이것 |
| 3 | **자료** | 숫자 하나를 크게 증명하는 통계 영상 | 통계, 조사 결과, 퍼센트, 차트, 리포트 |
| 4 | **번호** | 순위와 단계를 하나씩 넘기는 영상 | TOP 3, 꿀팁, 단계, 방법, 순서, 카드뉴스 |
| 5 | **감성** | 단어가 하나씩 떠오르는 글귀 영상 | 감성, 글귀, 명언, 인용, 브랜드 분위기, 전시 |
| 6 | **시네마** | 영화 예고편 같은 가로 자막 영상 | 예고편, 영화 같은, 웅장한, 웹소설이나 단편 티저 |
| 7 | **화면 조작** | 커서가 직접 눌러 결과가 바뀌는 서비스 영상 | 서비스 소개, 설정, 결제, 구독, 클릭 시연 |
| 8 | **작은 화면** | 어두운 배경에 부품 하나만 놓는 앱 분위기 영상 | 앱 분위기, 다크 모드, 아이콘, 다이얼, 짧은 분위기 영상 |
| 9 | **채팅** | 말풍선이 오가며 웃기거나 찌르는 대화 영상 | 채팅, 문자, 카톡 같은 대화, 사기 문자 예시, 타이핑 효과 |
| 10 | **깔끔** | 계산과 정리를 차분히 풀어내는 영상 | 계산, 정보 정리, 마감 안내, 발표 자료 |

## 스킬로 설치해 두기
매번 주소를 붙이기 싫다면 한 번 설치해 두세요. 그다음부터는 「안 쓰는 구독 정리하자는 쇼츠 만들어줘」라고만 하면 됩니다.

```bash
git clone https://github.com/gilbaksa-studio/tvcf-motion-skill
cd tvcf-motion-skill
bash install.sh            # 맥 / 리눅스 / WSL
```
```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1   # 윈도우
```
Claude Code, Codex, Antigravity에 한 번에 설치됩니다. 하나만 설치하려면 `bash install.sh claude` 또는 `-Target claude`처럼 고르세요(`claude`, `codex`, `antigravity`, `local`).

**업데이트**: `git pull` 하고 설치 스크립트를 다시 실행하세요. 기존 폴더는 날짜가 붙은 백업(`.bak-날짜`)으로 복사해 둔 뒤 업데이트합니다.

### 직접 돌려보기
```bash
python3 render.py presets/1_compare.json --check     # 미리보기 이미지와 경고
python3 render.py presets/1_compare.json out.mp4     # 완성 영상
```

## 폴더
```text
AGENTS.md     AI가 처음 읽는 작업 순서
SKILL.md      형식, 장면, 음악 전체 설명서
render.py     미리보기와 영상 만들기
sound.py      효과음
music.py      형식별 음악
engine/       화면을 그리는 엔진과 장면
presets/      형식 10가지 예시
fonts/        내장 글꼴
```

## 이전 버전
예전 방송 광고 스타일(프리셋 9종)은 이 [이전 커밋](https://github.com/gilbaksa-studio/tvcf-motion-skill/tree/b43807f)에 남아 있습니다.

## 라이선스
코드는 [MIT](./LICENSE), 내장 글꼴 Pretendard와 Noto Serif KR은 SIL OFL 1.1입니다. 음악과 효과음은 전부 코드로 합성합니다.
