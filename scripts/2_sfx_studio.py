#!/usr/bin/env python3
"""
2_sfx_studio.py (V2) — 형식별 맞춤 사운드 디자인 & BPM 비트 스튜디오 (순수 파이썬, API 0원)

V1의 단순한 사인파/팝에서 업그레이드하여, 6가지 모션그래픽 형식마다
완전히 다른 사운드 팔레트(악기 질감·스테레오 패닝·그루브)를 합성합니다.

지원 형식 팔레트 (`format`):
  - promo     : 128 BPM 일렉트로 TVCF (브래스 신스 스탭, 펀치 킥, 클랩, 리버스 심벌, 서브 드롭)
  - compare   : 좌/우 스테레오 패닝 VS 듀얼 타격, 메탈릭 스위치, 텐션 히트
  - data      : 클린 퓨처리스틱 소나 핑, 텔레메트리 고속 틱, 따뜻한 신스 패드
  - numbered  : 네오-브루탈 팝 그루브 (마림바 플럭, 크리습 핑거 클랩, 장난스러운 FM 팝)
  - editorial : 로파이/매거진 감성 (따뜻한 Rhodes Maj7 코드, 브러쉬 셰이커, 종이 넘김 질감)
  - cinema    : 영화 예고편급 다크 시네마 (디튠 브람 BRAAM, 깊은 서브 펄스, 긴 리버브 테일)
"""

import argparse
import json
import math
import random
import struct
import wave
from pathlib import Path

SR = 44100


def clamp(x: float, lo: float = -1.0, hi: float = 1.0) -> float:
    return lo if x < lo else (hi if x > hi else x)


def saw(phase: float) -> float:
    """안티에일리어싱 없는 부드러운 폴리포닉 톱니파 근사."""
    return 2.0 * ((phase / (2.0 * math.pi)) % 1.0) - 1.0


class StereoStudio:
    def __init__(self, duration_sec: float):
        self.n = int(duration_sec * SR) + SR
        self.left = [0.0] * self.n
        self.right = [0.0] * self.n

    def add(self, start_sec: float, val_l: float, val_r: float | None = None, offset: int = 0):
        idx = int(start_sec * SR) + offset
        if 0 <= idx < self.n:
            self.left[idx] += val_l
            self.right[idx] += val_l if val_r is None else val_r

    def add_panned(self, start_sec: float, val: float, pan: float, offset: int = 0):
        """pan: -1.0(완전 왼쪽) ~ 0.0(중앙) ~ +1.0(완전 오른쪽)."""
        angle = (clamp(pan) + 1.0) * (math.pi / 4.0)
        self.add(start_sec, val * math.cos(angle), val * math.sin(angle), offset)

    # ── 1. 임팩트 & 브람 ──
    def add_sub_drop(self, t: float, gain: float = 0.78, dur: float = 0.95):
        steps = int(dur * SR)
        ph = 0.0
        for i in range(steps):
            u = i / SR
            f = 155.0 * math.exp(-u * 7.2) + 36.0
            ph += 2.0 * math.pi * f / SR
            env = math.exp(-u * 3.2) * min(1.0, u / 0.003)
            punch = math.exp(-u * 75.0) * math.sin(2.0 * math.pi * 1200.0 * u) * 0.35
            sig = math.tanh((math.sin(ph) * 2.1 + punch) * env) * gain
            self.add(t, sig, sig, i)

    def add_braam(self, t: float, freq: float = 55.0, gain: float = 0.42, dur: float = 2.4):
        """Hans Zimmer / 예고편급 디튠 브람 사운드."""
        steps = int(dur * SR)
        detunes = [-0.012, -0.004, 0.0, 0.004, 0.012]
        phases = [0.0] * len(detunes)
        lp = 0.0
        for i in range(steps):
            u = i / SR
            p = i / steps
            env = min(1.0, u / 0.04) * math.exp(-u * 0.95)
            raw = 0.0
            for k, d in enumerate(detunes):
                phases[k] += 2.0 * math.pi * (freq * (1.0 + d)) / SR
                raw += saw(phases[k]) + 0.5 * saw(phases[k] * 2.0)
            raw /= len(detunes)
            cutoff = 0.04 + 0.24 * math.exp(-u * 1.4) + 0.06 * math.sin(p * math.pi)
            lp += cutoff * (raw - lp)
            sig = math.tanh(lp * 2.4) * env * gain
            self.add(t, sig * 1.0, sig * 0.94, i)

    # ── 2. 전환 사운드 (좌우 스테레오!) ──
    def add_whip_whoosh(self, t: float, gain: float = 0.36, dur: float = 0.32, direction: int = 1, rng: random.Random | None = None):
        rng = rng or random.Random(11)
        steps = int(dur * SR)
        lp1 = lp2 = 0.0
        for i in range(steps):
            p = i / steps
            env = math.sin(math.pi * p) ** 1.4
            cut = 0.04 + 0.44 * (math.sin(math.pi * p) ** 1.5)
            n = rng.uniform(-1.0, 1.0)
            lp1 += cut * (n - lp1)
            lp2 += (cut * 0.45) * (lp1 - lp2)
            band = (lp1 - lp2) * 2.6
            # 빠른 스테레오 패닝 (-0.85 -> +0.85)
            pan = (-0.85 + 1.7 * p) * direction
            self.add_panned(t, math.tanh(band * 1.4) * env * gain, pan, i)

    def add_reverse_cymbal(self, hit_t: float, dur: float = 0.72, gain: float = 0.28, rng: random.Random | None = None):
        """드롭 직전에 확 빨아들이는 리버스 심벌!"""
        rng = rng or random.Random(31)
        start_t = max(0.0, hit_t - dur)
        steps = int(dur * SR)
        prev = 0.0
        for i in range(steps):
            p = i / steps
            env = (p ** 3.2) * (1.0 if p < 0.98 else 0.0)
            n = rng.uniform(-1.0, 1.0)
            hp = n - prev * 0.85
            prev = n
            shimmer = 0.7 + 0.3 * math.sin(2.0 * math.pi * (4200 + 3000 * p) * (i / SR))
            sig = hp * shimmer * env * gain
            self.add_panned(start_t, sig, math.sin(p * math.pi * 2.0) * 0.55, i)

    # ── 3. 타격 & UI 클릭 ──
    def add_clap(self, t: float, gain: float = 0.28, rng: random.Random | None = None):
        """트렌디한 멀티 버스트 핸드 클랩."""
        rng = rng or random.Random(19)
        bursts = [0.0, 0.009, 0.018, 0.027]
        for bi, b in enumerate(bursts):
            dur = 0.14 if bi == len(bursts) - 1 else 0.025
            steps = int(dur * SR)
            lp = 0.0
            for i in range(steps):
                u = i / SR
                env = math.exp(-u * (28.0 if bi == len(bursts) - 1 else 140.0))
                n = rng.uniform(-1.0, 1.0)
                lp += 0.32 * (n - lp)
                hp = n - lp * 0.65
                self.add_panned(t + b, hp * env * gain * 0.55, (bi - 1.5) * 0.18, i)

    def add_kick(self, t: float, gain: float = 0.44, punchy: bool = True):
        dur = 0.24
        steps = int(dur * SR)
        ph = 0.0
        for i in range(steps):
            u = i / SR
            f = (165.0 if punchy else 120.0) * math.exp(-u * 25.0) + 46.0
            ph += 2.0 * math.pi * f / SR
            env = math.exp(-u * 11.5) * min(1.0, u / 0.0018)
            click = math.exp(-u * 140.0) * (0.45 if punchy else 0.15)
            sig = math.tanh((math.sin(ph) * 1.65 + click) * env) * gain
            self.add(t, sig, sig, i)

    def add_hat(self, t: float, gain: float = 0.08, open_hat: bool = False, rng: random.Random | None = None):
        rng = rng or random.Random(23)
        dur = 0.14 if open_hat else 0.045
        steps = int(dur * SR)
        prev = 0.0
        for i in range(steps):
            u = i / SR
            n = rng.uniform(-1.0, 1.0)
            hp = n - prev * 0.9
            prev = n
            env = math.exp(-u * (22.0 if open_hat else 88.0))
            self.add_panned(t, hp * env * gain, 0.22 if open_hat else -0.18, i)

    def add_fm_click(self, t: float, freq: float = 1100.0, gain: float = 0.24, pan: float = 0.0):
        dur = 0.075
        steps = int(dur * SR)
        for i in range(steps):
            u = i / SR
            mod = math.sin(2.0 * math.pi * freq * 2.4 * u) * math.exp(-u * 90.0) * 3.0
            sig = math.sin(2.0 * math.pi * freq * u + mod) * math.exp(-u * 55.0) * gain
            self.add_panned(t, sig, pan, i)

    def add_sonar_ping(self, t: float, freq: float = 880.0, gain: float = 0.20, pan: float = 0.0):
        dur = 0.65
        steps = int(dur * SR)
        for i in range(steps):
            u = i / SR
            env = min(1.0, u / 0.005) * math.exp(-u * 5.2)
            sig = (math.sin(2.0 * math.pi * freq * u) + 0.22 * math.sin(2.0 * math.pi * freq * 2.0 * u)) * env * gain
            self.add_panned(t, sig, pan, i)

    def add_marimba(self, t: float, freq: float = 523.25, gain: float = 0.28, pan: float = 0.0):
        dur = 0.28
        steps = int(dur * SR)
        for i in range(steps):
            u = i / SR
            env = min(1.0, u / 0.003) * math.exp(-u * 14.0)
            sig = (math.sin(2.0 * math.pi * freq * u) + 0.35 * math.sin(2.0 * math.pi * freq * 4.0 * u) * math.exp(-u * 40.0)) * env * gain
            self.add_panned(t, sig, pan, i)

    def add_paper_flip(self, t: float, gain: float = 0.20, rng: random.Random | None = None):
        """매거진/에디토리얼 카드 넘기는 바스락 질감."""
        rng = rng or random.Random(77)
        dur = 0.16
        steps = int(dur * SR)
        lp = 0.0
        for i in range(steps):
            p = i / steps
            env = math.sin(math.pi * p) ** 1.2 * (0.65 + 0.35 * math.sin(p * 30))
            n = rng.uniform(-1.0, 1.0)
            lp += (0.18 + 0.28 * p) * (n - lp)
            self.add_panned(t, (n - lp * 0.4) * env * gain, -0.3 + 0.6 * p, i)

    # ── 4. 코드 / 신스 스탭 ──
    def add_synth_stab(self, t: float, freqs: list[float], dur: float = 0.28, gain: float = 0.24):
        """광고 느낌을 확 살리는 브래시 일렉트로 코드 스탭!"""
        steps = int(dur * SR)
        lp = 0.0
        phases = [0.0] * len(freqs)
        for i in range(steps):
            u = i / SR
            env = min(1.0, u / 0.005) * math.exp(-u * 9.5)
            raw = 0.0
            for k, f in enumerate(freqs):
                phases[k] += 2.0 * math.pi * f / SR
                raw += (saw(phases[k]) + saw(phases[k] * 1.005)) * 0.5
            raw /= max(1, len(freqs))
            cut = 0.06 + 0.38 * math.exp(-u * 12.0)
            lp += cut * (raw - lp)
            sig = math.tanh(lp * 2.1) * env * gain
            self.add_panned(t, sig, 0.0, i)

    def add_rhodes_chord(self, t: float, freqs: list[float], dur: float = 2.4, gain: float = 0.24):
        """따뜻한 매거진/엔드카드용 Maj9 전자피아노 코드."""
        steps = int(dur * SR)
        for k, f in enumerate(freqs):
            delay = int(k * 0.04 * SR)
            pan = -0.45 + 0.9 * (k / max(1, len(freqs) - 1))
            for i in range(steps - delay):
                u = i / SR
                trem = 0.88 + 0.12 * math.sin(2.0 * math.pi * 4.5 * u)
                env = min(1.0, u / 0.012) * math.exp(-u * (1.35 + k * 0.12))
                bell = math.sin(2.0 * math.pi * f * 3.0 * u) * math.exp(-u * 12.0) * 0.15
                sig = (math.sin(2.0 * math.pi * f * u) + 0.2 * math.sin(4.0 * math.pi * f * u) + bell) * env * trem * gain / len(freqs) * 2.2
                self.add_panned(t, sig, pan, delay + i)

    def add_bass(self, t: float, dur: float, freq: float, gain: float = 0.19):
        steps = int(dur * SR)
        ph = 0.0
        lp = 0.0
        for i in range(steps):
            u = i / SR
            p = i / steps
            ph += 2.0 * math.pi * freq / SR
            raw = saw(ph) * 0.7 + math.sin(ph) * 0.8
            lp += (0.06 + 0.18 * math.exp(-u * 10.0)) * (raw - lp)
            env = min(1.0, u / 0.008) * (1.0 - p * 0.45)
            sig = math.tanh(lp * 1.5) * env * gain
            self.add(t, sig, sig, i)

    def write_wav(self, out_path: Path, total_duration: float):
        out_path.parent.mkdir(parents=True, exist_ok=True)
        total_samples = int(total_duration * SR)
        with wave.open(str(out_path), "wb") as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(SR)
            buf = bytearray()
            for i in range(total_samples):
                l = clamp(math.tanh(self.left[i] * 1.18))
                r = clamp(math.tanh(self.right[i] * 1.18))
                buf.extend(struct.pack("<hh", int(l * 32767), int(r * 32767)))
            wf.writeframes(buf)


def build_audio(storyboard_path: Path, out_path: Path) -> None:
    sb = json.loads(storyboard_path.read_text(encoding="utf-8"))
    duration = float(sb["duration"])
    bpm = float(sb.get("bpm", 128))
    fmt = sb.get("format", "promo")
    beat = 60.0 / bpm
    rng = random.Random(202612)

    studio = StereoStudio(duration + 0.6)
    scenes = sb["scenes"]

    # 형식별 코드 팔레트
    minor_stab = [261.63, 311.13, 392.00, 466.16]  # Cm7
    lift_stab = [311.13, 392.00, 466.16, 587.33]   # EbMaj7
    warm_chord = [261.63, 329.63, 392.00, 493.88, 587.33]  # Cmaj9

    for idx, scene in enumerate(scenes):
        start = float(scene["start"])
        dur = float(scene["duration"])
        role = scene.get("role", "content")
        sfx_list = scene.get("sfx", [])
        s_fmt = scene.get("format", fmt)

        # 씬 전환 효과음 (형식마다 다른 질감!)
        if idx > 0:
            if s_fmt == "editorial":
                studio.add_paper_flip(max(0.0, start - 0.06), gain=0.28, rng=rng)
            elif s_fmt == "data":
                studio.add_sonar_ping(start, freq=660.0 + idx * 110.0, gain=0.18, pan=-0.35 if idx % 2 else 0.35)
            elif s_fmt == "micro_ui":
                studio.add_fm_click(start, freq=980.0 + idx * 140.0, gain=0.20, pan=-0.4 + (idx % 3) * 0.4)
            elif s_fmt == "friendly_demo":
                studio.add_marimba(start, freq=587.33 + idx * 60.0, gain=0.22, pan=0.0)
            elif s_fmt == "product_ui":
                studio.add_whip_whoosh(max(0.0, start - 0.12), gain=0.26, dur=0.22, direction=1 if idx % 2 else -1, rng=rng)
                studio.add_fm_click(start, freq=1280.0, gain=0.20, pan=0.0)
            elif s_fmt == "cinema":
                studio.add_whip_whoosh(max(0.0, start - 0.18), gain=0.38, dur=0.48, direction=1 if idx % 2 else -1, rng=rng)
            else:
                studio.add_whip_whoosh(max(0.0, start - 0.14), gain=0.32, dur=0.28, direction=1 if idx % 2 else -1, rng=rng)

        # 드롭 직전 리버스 심벌!
        if "riser_before" in sfx_list or role == "drop":
            studio.add_reverse_cymbal(start, dur=0.75, gain=0.30, rng=rng)

        # 메인 히트
        if "impact" in sfx_list or role in ("hook", "drop"):
            if s_fmt == "cinema":
                studio.add_braam(start, freq=55.0 if idx == 0 else 48.99, gain=0.48, dur=min(2.6, dur))
                studio.add_sub_drop(start, gain=0.72, dur=1.1)
            elif s_fmt == "editorial":
                studio.add_rhodes_chord(start, warm_chord if idx % 2 == 0 else lift_stab, dur=min(2.4, dur), gain=0.28)
            elif s_fmt == "friendly_demo":
                studio.add_rhodes_chord(start, warm_chord, dur=min(1.6, dur), gain=0.22)
            elif s_fmt == "micro_ui":
                studio.add_sonar_ping(start, freq=523.25 + idx * 110, gain=0.18, pan=0.0)
            elif s_fmt == "product_ui":
                studio.add_sub_drop(start, gain=0.58, dur=0.6)
                studio.add_synth_stab(start, lift_stab, dur=0.24, gain=0.24)
            elif s_fmt == "promo":
                studio.add_sub_drop(start, gain=0.78 if role == "drop" else 0.60)
                studio.add_synth_stab(start, lift_stab if role == "drop" else minor_stab, dur=0.34, gain=0.28)
            else:
                studio.add_sub_drop(start, gain=0.62)

        # V3 전용: 커서 UI 클릭·타이핑·글래스 도크 탭 소리!
        if scene.get("type") == "cursor_ui":
            studio.add_fm_click(start + 1.15, freq=1420, gain=0.30, pan=-0.2)  # '+' 수량 클릭
            studio.add_fm_click(start + 2.05, freq=1080, gain=0.34, pan=0.25)  # 'Pay' 버튼 클릭
            studio.add_sonar_ping(start + 2.85, freq=1046.5, gain=0.26, pan=0.0)  # 결제 완료 체크마크
        elif scene.get("type") == "dot_counter":
            for k in range(10):
                studio.add_fm_click(start + 0.3 + k * 0.14, freq=880 + k * 110, gain=0.14, pan=-0.6 + (k / 9) * 1.2)
            studio.add_rhodes_chord(start + 1.75, lift_stab, dur=1.4, gain=0.26)
        elif scene.get("type") == "glass_dock":
            notes = [523.25, 587.33, 659.25, 783.99, 987.77]
            for k, f in enumerate(notes):
                ht = start + 0.25 + k * ((dur - 0.5) / 5.0)
                studio.add_marimba(ht, freq=f, gain=0.28, pan=-0.7 + k * 0.35)
                studio.add_fm_click(ht, freq=f * 2.0, gain=0.14, pan=-0.7 + k * 0.35)
        elif scene.get("type") == "chat_demo":
            studio.add_marimba(start + 0.55, freq=659.25, gain=0.22, pan=-0.4)
            studio.add_marimba(start + 1.45, freq=880.0, gain=0.24, pan=0.4)
        elif scene.get("type") == "caret_type":
            for k in range(12):
                studio.add_fm_click(start + 0.25 + k * 0.11, freq=1900 + (k % 3) * 180, gain=0.11, pan=-0.15 + (k % 2) * 0.3)

        # 스냅 컷 / 비교 좌우 타격
        if "snap" in sfx_list or role == "tension":
            if s_fmt == "compare":
                studio.add_fm_click(start + 0.04, freq=900, gain=0.28, pan=-0.7)
                studio.add_fm_click(start + 0.22, freq=1320, gain=0.30, pan=0.7)
            elif s_fmt == "numbered":
                studio.add_marimba(start + 0.02, freq=392.0 * (1.12 ** idx), gain=0.34, pan=-0.2 + idx * 0.2)
                studio.add_clap(start + 0.04, gain=0.24, rng=rng)
            else:
                studio.add_clap(start + 0.02, gain=0.32, rng=rng)
                studio.add_kick(start, gain=0.40, punchy=True)

        # 카드 순차 등장 팝 / 틱
        if "pops" in sfx_list or scene.get("type") in ("bento", "autofit_demo", "compare_vs", "data_chart", "choice_poll"):
            for k in range(3):
                pt = start + 0.18 + k * 0.16
                if s_fmt == "data":
                    studio.add_fm_click(pt, freq=1400 + k * 240, gain=0.18, pan=-0.4 + k * 0.4)
                elif s_fmt == "compare":
                    studio.add_marimba(pt, freq=330 + k * 165, gain=0.28, pan=-0.65 if k == 0 else 0.65)
                elif s_fmt == "numbered":
                    studio.add_marimba(pt, freq=523.25 * (1.12 ** k), gain=0.30, pan=-0.35 + k * 0.35)
                else:
                    studio.add_synth_stab(pt, [minor_stab[k % len(minor_stab)], minor_stab[(k + 1) % len(minor_stab)]], dur=0.14, gain=0.16)
                    studio.add_fm_click(pt, freq=950 + k * 180, gain=0.16, pan=-0.3 + k * 0.3)

        # 엔드카드 마무리
        if "chime" in sfx_list or role == "endcard":
            studio.add_rhodes_chord(start + 0.08, warm_chord, dur=min(2.8, dur), gain=0.32)

    # 형식별 BPM 리듬 트랙 (더 이상 밋밋하지 않은 진짜 광고 그루브!)
    for s in scenes:
        role = s.get("role", "")
        if role not in ("tension", "drop", "hero", "showcase"):
            continue
        s_fmt = s.get("format", fmt)
        s0 = float(s["start"])
        s1 = s0 + float(s["duration"])
        t = s0
        step = 0
        bass_seq = [65.41, 65.41, 77.78, 58.27]  # C2, C2, Eb2, Bb1

        while t < s1 - 0.04:
            if s_fmt in ("promo", "product_ui"):
                # 공중파/핀테크 런칭 하우스 일렉트로 그루브!
                studio.add_kick(t, gain=0.40 if role != "tension" else 0.28, punchy=True)
                if step % 2 == 1:
                    studio.add_clap(t, gain=0.22, rng=rng)
                if t + beat * 0.5 < s1:
                    studio.add_hat(t + beat * 0.5, gain=0.09, open_hat=(step % 4 == 3), rng=rng)
                if step % 2 == 0 and role in ("drop", "hero", "showcase"):
                    studio.add_bass(t, beat * 1.6, bass_seq[(step // 2) % len(bass_seq)], gain=0.18)
                if step % 4 == 0 and role in ("drop", "showcase"):
                    studio.add_synth_stab(t, lift_stab if step % 8 == 0 else minor_stab, dur=0.22, gain=0.14)
            elif s_fmt == "micro_ui":
                studio.add_hat(t, gain=0.04, rng=rng)
            elif s_fmt == "friendly_demo":
                if step % 2 == 0:
                    studio.add_kick(t, gain=0.18, punchy=False)
                if t + beat * 0.5 < s1:
                    studio.add_hat(t + beat * 0.5, gain=0.045, rng=rng)
            elif s_fmt == "numbered":
                # 경쾌한 팝 그루브
                if step % 2 == 0:
                    studio.add_kick(t, gain=0.32, punchy=True)
                else:
                    studio.add_clap(t, gain=0.20, rng=rng)
                if t + beat * 0.5 < s1:
                    studio.add_hat(t + beat * 0.5, gain=0.06, rng=rng)
            elif s_fmt == "data":
                # 세련된 텔레메트리 펄스
                studio.add_fm_click(t, freq=1800 if step % 4 == 0 else 1200, gain=0.075, pan=-0.25 if step % 2 else 0.25)
                if step % 2 == 0:
                    studio.add_kick(t, gain=0.18, punchy=False)
            elif s_fmt == "compare":
                # 좌우 번갈아 치는 VS 텐션 펄스
                studio.add_kick(t, gain=0.28, punchy=True)
                studio.add_hat(t + beat * 0.5, gain=0.07, rng=rng) if t + beat * 0.5 < s1 else None
            elif s_fmt == "editorial":
                # 부드러운 매거진 로파이 셰이커
                studio.add_hat(t, gain=0.045, rng=rng)
                if step % 4 == 0:
                    studio.add_kick(t, gain=0.16, punchy=False)
            elif s_fmt == "cinema":
                # 묵직한 심장박동 서브 펄스
                if step % 2 == 0:
                    studio.add_kick(t, gain=0.36, punchy=False)

            t += beat
            step += 1

    studio.write_wav(out_path, duration)
    print(f"[OK] V2 사운드 스튜디오 [{fmt}] · {bpm:.0f} BPM 트랙 생성 완료 → {out_path} ({duration:.1f}s)")


def main():
    parser = argparse.ArgumentParser(description="형식별 맞춤 공중파 광고 효과음 + 비트 생성기 (V2)")
    parser.add_argument("--storyboard", required=True, help="스토리보드 JSON 파일 경로")
    parser.add_argument("--out", default="work/audio.wav", help="출력 WAV 파일 경로")
    args = parser.parse_args()
    build_audio(Path(args.storyboard), Path(args.out))


if __name__ == "__main__":
    main()
