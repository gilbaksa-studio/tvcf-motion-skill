---
name: tvcf-motion-skill
description: 공중파 TVCF·카드뉴스·제품 데모·모션그래픽 영상을 자동 제작하는 스킬. 사용자가 형식을 직접 지정하지 않아도 요청 의도(비교/VS/투표, 홍보/광고/런칭, 통계/차트/리포트, TOP3/꿀팁/번호형, 매거진/인용/감성, 영화/예고편/시네마, SaaS/결제 UI/커서 클릭, 글래스 독/마이크로 UI 루프, 채팅 데모/타이핑)를 해석해 9가지 프리셋 중 최적 형식을 자동 선택·조합합니다. 한글/영문 Zero-Overflow 실측 감사, 형식별 효과음 합성(API 0원), 48kHz/-14 LUFS 마스터링 포함.
---

# TVCF Motion Skill (공중파급 Zero-Overflow 모션그래픽)

추상적인 "예쁘게 만들어라" 지시가 아니라, **실제 브라우저 실측(Auto-Fit) + 수학적 레이아웃 감사(PASS/FAIL) + 방송급 리듬/사운드 파이프라인**으로 영상을 만드는 스킬입니다.

## 핵심 철칙 (절대 어기지 말 것)

1. **Zero-Overflow 원칙**: `1_layout_guard.py`가 **전 씬 PASS**를 반환하기 전에는 절대 최종 MP4를 렌더링하거나 완료라고 말하지 마세요.
2. **한글 타이포 보호**: 모든 한글 텍스트는 `word-break: keep-all`, `overflow-wrap: break-word`, `text-wrap: balance`를 기본 적용하고, 폰트 크기를 눈대중으로 찍지 말고 `templates/tvcf_stage.html`의 `autoFitAll()` 실측 엔진에 맡기세요.
3. **공중파 광고(TVCF) 리듬 준수**: 밋밋한 페이드인/등속(`linear`) 슬라이드쇼 금지. 반드시 `references/tvcf-formula.md`의 **4단 구조(Hook → Tension → Drop/Hero → End Card)**와 스프링 탄성·카메라 에너지·사운드 싱크를 사용하세요.
4. **시각 검수 완료 후 종료**: `4_preview_sheet.py`로 뽑은 컨택트 시트 PNG를 반드시 직접 확인하여 글자 겹침·가독성·구도 균형을 점검하세요.

## 실행 순서 (딱 4단계!)

초보자도 흐름이 한눈에 보이도록 번호 순서대로 실행합니다.

### 1단계. 사용자 말 자동 해석 → 형식 선택 & 스토리보드 설계 (`storyboard.json`)

**사용자에게 형식 번호나 파일명을 입력하라고 요구하지 마세요.** 아래 표를 기준으로 사용자의 자연어 요청을 해석해 가장 알맞은 프리셋을 **자동 선택**합니다. (선택한 형식과 이유만 사용자에게 한 줄로 짧게 안내하고 바로 진행하세요.)

| 사용자의 말(의도·키워드) | 자동 선택 프리셋 | 핵심 씬 조합 |
| --- | --- | --- |
| "비교", "A vs B", "장단점", "전후", "투표", "뭐가 나을까" | `presets/1_compare.json` | `split_duel`, `choice_poll`, `compare_vs` |
| "홍보", "광고", "출시", "런칭 티저", "TVCF", "쇼츠 홍보" | `presets/2_promo.json` | 공중파 15초 4단 공식 + 마퀴 리본 |
| "통계", "수치", "결과 보고", "리포트", "차트", "퍼센트" | `presets/3_data.json` | `data_ring` 도넛 + `data_chart` 막대 |
| "3가지", "TOP 3", "꿀팁", "방법", "정리", "카드뉴스" | `presets/4_numbered.json` | `neo_step` 네오-브루탈 스티커 카드 |
| "감성", "브랜드 무드", "명언/인용", "전시", "매거진" | `presets/5_editorial.json` | `editorial_poster`, `quote_card` |
| "영화 같은", "예고편", "웅장한", "시네마", "브랜드 필름" | `presets/6_cinema.json` | `cinema_shot`, 2.39:1 레터박스 |
| "SaaS", "웹서비스 소개", "결제/구독 데모", "마우스 클릭" | `presets/7_product_ui.json` | `cursor_ui` 클릭 + `dot_counter` |
| "앱 UI", "글래스", "다크모드 루프", "인터랙션", "아이콘" | `presets/8_micro_ui.json` | `glass_dock` 혜성·스포트라이트 |
| "채팅", "대화", "친근한 앱", "안심/보안", "타이핑 효과" | `presets/9_friendly_demo.json` | `chat_demo` + `caret_type` 컨페티 |

- **혼합 규칙**: 요청이 복합적이면(예: *"비교도 하고 마지막엔 수치 차트도 보여줘"*) 가장 중심이 되는 `format` 하나를 고른 뒤, 다른 형식의 씬 타입(`data_chart`, `choice_poll`, `quote_card` 등)을 `scenes` 배열에 자유롭게 섞어도 됩니다.
- **비율 자동 판단**: "쇼츠/릴스/틱톡/세로" → `1080x1920` (`9:16`), "인스타 피드/정사각" → `1080x1350` (`4:5`), "유튜브/가로/TVCF/웹" → `1920x1080` (`16:9`). 언급 없으면 각 프리셋 기본값을 사용합니다.
- **다국어(i18n) 자동 대응**: 사용자 언어가 한국어가 아니면 최상단에 `"lang": "en" | "ja" | "zh" | "ar" ...`를 설정하고(`ja`/`zh`는 줄바꿈 자동 전환, `ar`/`he`는 RTL 전환), `autofit_demo`(`beforeLabel`, `beforeBadge`, `afterLabel`, `afterBadge`), `cursor_ui`(`brandTag`, `qtyLabel`, `totalLabel`, `ctaLabel`, `ctaDoneLabel`), `chat_demo`(`statusBadge`) 등의 카드 라벨도 해당 언어로 함께 번역하세요.
- **애매할 때만 질문**: 주제가 전혀 없거나 완전히 상반된 의도일 때만 짧게 되물으세요. 기본값은 `2_promo.json` (홍보형식)입니다.
- 권장 길이: **6~15초** · 참고 가이드: `references/formats-catalog.md`, `references/tvcf-formula.md`, `references/mood-presets.md`

### 2단계. 레이아웃 실측 & Zero-Overflow 감사 (`scripts/1_layout_guard.py`)
```bash
python3 scripts/1_layout_guard.py --storyboard examples/demo_tvcf_9x16.json --out work/audit.json
```
이 스크립트가 **실제 Chrome에서 모든 씬의 핵심 시점(등장 직후, 정점, 종료 직전)**을 렌더링하여 다음 5가지를 숫자로 검사합니다:
- `OVERFLOW`: 글자나 자식이 부모 박스 밖으로 1px이라도 넘쳤는가?
- `COLLISION`: 서로 다른 텍스트/카드 박스가 겹쳤는가?
- `SAFE_ZONE`: 플랫폼 UI/방송 타이틀 안전영역을 침범했는가?
- `CONTRAST`: 배경과 글자 명암 대비가 기준(4.5:1 / 큰 제목 3.0:1) 미만인가?
- `AUTO_FIT_FLOOR`: 글자가 너무 많이 줄어들어 읽기 어려워졌는가?

> **FAIL이 하나라도 뜨면**: `work/audit.json`에 적힌 정확한 px 오차와 씬/요소 ID를 보고 문구를 다듬거나 레이아웃 패딩·비율을 수정한 뒤, **PASS가 뜰 때까지 다시 실행**하세요.

### 3단계. BPM 기반 광고 효과음 + 비트 트랙 생성 (`scripts/2_sfx_studio.py`)
```bash
python3 scripts/2_sfx_studio.py --storyboard examples/demo_tvcf_9x16.json --out work/audio.wav
```
유료 API 없이 파이썬만으로 128 BPM 리듬 비트, 씬 전환 `whoosh`, 훅 `sub-impact`, 카드 팝 `pop`, 드롭 직전 `riser`, 엔드카드 `chime`을 정확한 전환 타이밍에 맞춰 합성합니다.

### 4단계. 방송급 렌더링 & 컨택트 시트 검수
```bash
# 초안 검수 시에는 --fast 추가 (JPEG + veryfast로 2~3배 빠름)
python3 scripts/3_render_tvcf.py \
  --storyboard examples/demo_tvcf_9x16.json \
  --audio work/audio.wav \
  --out work/final_tvcf.mp4

python3 scripts/4_preview_sheet.py \
  --video work/final_tvcf.mp4 \
  --storyboard examples/demo_tvcf_9x16.json \
  --out work/preview_sheet.png
```
`3_render_tvcf.py`는 다음을 자동 적용합니다:
- Playwright 프레임 단위 결정론적 캡처 (드랍 프레임 0, `--fast` 초안 모드 지원)
- `audit.json`이 없거나 PASS가 아니면 렌더링 자동 중단 (`--skip-audit` 금지 원칙)
- 미세 필름 그레인 + `loudnorm` **-14 LUFS / 48kHz** 방송/플랫폼 표준 음량 정규화
- 최종 MP4 코덱: `H.264 (yuv420p) + AAC 192kbps` (X, 유튜브, 인스타, 카톡 어디서나 바로 재생)

## 폴더 구성

- `references/tvcf-formula.md`: 공중파 15초 광고 4단 공식 & 카메라/리듬 규칙
- `references/typography-rules.md`: 한글 Auto-Fit & Zero-Overflow 규칙
- `references/mood-presets.md`: 트렌디 광고 룩북 프리셋 3종
- `templates/tvcf_stage.html`: 실제 렌더링 & Auto-Fit 실측을 담당하는 무대 파일 (9:16 & 16:9 자동 전환 · 세로 하단 안전영역 `330px`)
- `templates/fonts/`: 내장 글꼴 (`PretendardVariable.woff2` + `NotoSerifKR-Bold-{ko,en}.woff2`, 모두 `SIL OFL 1.1`)
- `scripts/1_layout_guard.py`: 넘침·겹침·안전영역·대비·`MISSING_COPY`·`LEFTOVER_COPY` 감사관
- `scripts/2_sfx_studio.py`: 로컬 효과음/비트 스튜디오 (BGM 중심 믹스 기본값 `bgm=1.00 / sfx=0.40`)
- `scripts/3_render_tvcf.py`: CPU 병렬 캡처 + `ffmpeg concat -c:v copy` MP4 렌더러 (`--workers`, `--fast`, `-14 LUFS` 정규화)
- `scripts/4_preview_sheet.py`: 시각 검수용 컨택트 시트 생성기
- `examples/demo_tvcf_9x16.json`: 세로형(9:16) 15초 데모 광고
- `examples/demo_tvcf_16x9.json`: 가로형(16:9) 15초 데모 광고

### 홍보형(`promo`) 띠 문구 커스터마이징
- 스토리보드 루트 또는 개별 씬에 `marqueeTop`, `marqueeBottom` 문자열을 넣으면 위/아래 흐르는 띠 문구를 자유롭게 변경할 수 있습니다.
- 생략하면 `brand`만 반복 표시하며, `brand`도 없거나 `marquee: false`(또는 빈 문자열 `""`)를 넣으면 띠를 숨깁니다.

## 사용자에게 보고할 때
- 생성된 **MP4 경로**, **컨택트 시트 PNG 경로**, 그리고 **`1_layout_guard.py`의 PASS 결과(넘침 0건 등)**를 함께 안내하세요.
- 사용자가 문구·색감·속도 수정을 원하면 복잡하게 설명하지 말고 `storyboard.json`에서 해당 항목만 바꿔 재렌더링하세요.
