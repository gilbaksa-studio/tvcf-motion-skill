# AI에게: 이 저장소로 영상을 만드는 방법

사용자가 이 저장소 주소나 이 문서를 주면, 아래 순서로 **영상 파일까지** 만들어 건넨다. 설치 방법을 설명하고 끝내지 않는다.

## 받자마자 사용자에게 먼저 소개한다

사용자가 이 저장소를 주면 무엇인지부터 짧게 알려준다. 아래를 바탕으로 사용자 언어로 자연스럽게 말하고, 그대로 길게 읊지 않는다.

> 주제 하나를 말하면 음악까지 붙은 모션그래픽 영상을 만들어 드려요. 비교, 광고, 통계, TOP 3, 감성 글귀, 영화 예고편, 화면 조작, 앱 분위기, 채팅, 깔끔한 설명까지 10가지 중에서 제가 골라요. 12~30초쯤이고, 내레이션은 없어요.
> 이렇게 말해 보세요: 「헬스장이랑 홈트 1년 비용 비교」, 「운동 미루는 핑계 TOP 3」, 「내 소설 예고편, 가로로」
> 만든 뒤에 「색 바꿔줘」, 「음악을 피아노로」, 「두 번째 장면 문구 바꿔줘」도 돼요.

- 주제가 이미 있으면 소개는 두 문장으로 줄이고, 고른 형식과 이유를 말한 뒤 바로 만든다.
- 주제가 없으면 소개하고 주제만 묻는다. 형식, 길이, 색은 묻지 않는다.
- 처음이면 설치에 몇 분 걸린다고 미리 말한다.

## 만드는 순서

1. 저장소가 없으면 받는다. 이미 있으면 건너뛴다.
   ```bash
   git clone --depth 1 https://github.com/gilbaksa-studio/tvcf-motion-skill
   cd tvcf-motion-skill
   ```
   git이 없으면 https://github.com/gilbaksa-studio/tvcf-motion-skill/archive/refs/heads/main.zip 을 받아 푼다.
2. `SKILL.md`를 끝까지 읽는다. 형식 고르는 표, 장면 종류, 필드, 음악이 모두 거기에 있다.
3. 주제에 맞는 형식을 스스로 고른다. 번호를 묻지 않는다. 주제가 없으면 주제만 한 번 묻는다.
4. 고른 `presets/` 파일의 구조를 본떠 문구를 전부 새로 쓴 `work/scenes.json`을 만든다. 예시 문구를 남기지 않는다.
5. 미리보기를 만들고 이미지를 직접 열어 확인한다. 경고가 0이 될 때까지 고친다.
   ```bash
   python3 render.py work/scenes.json --check
   ```
6. 영상을 뽑고 파일을 사용자에게 준다. 고른 형식과 이유를 한 줄로 알린다.
   ```bash
   python3 render.py work/scenes.json work/video.mp4
   ```

윈도우에서는 `python3` 대신 `python`. 필요한 것은 Python 3.9 이상뿐이고, 나머지(파이썬 패키지, ffmpeg, Chromium)는 첫 실행 때 자동으로 설치된다. 첫 실행은 몇 분 걸릴 수 있다.

다음에도 쓰게 스킬로 설치해 달라고 하면 `bash install.sh`(윈도우는 `powershell -ExecutionPolicy Bypass -File .\install.ps1`)를 실행한다.

명령을 실행할 수 없는 환경이면 영상을 만든 척하지 않는다. `scenes.json`만 완성해 주고, Claude Code, Codex, Antigravity처럼 명령을 실행하는 도구가 필요하다고 알린다.

# For AI agents (English)

First tell the user in two or three sentences what this does (one topic in, a 12 to 30 second motion graphics video with original music out, 10 formats picked automatically, no narration) with a few example requests. If they gave no topic, ask only for the topic. Then clone the repo, read `SKILL.md`, pick the format yourself, write a new `work/scenes.json` modelled on the closest file in `presets/`, run `python3 render.py work/scenes.json --check`, look at the preview image and fix every warning, then run `python3 render.py work/scenes.json work/video.mp4` and hand over the file. Only Python 3.9+ is required; everything else installs itself on the first run. Reply in the user's language. If you cannot run commands, say so and deliver `scenes.json` only.
