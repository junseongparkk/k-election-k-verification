#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""mix_audio_695.py — 나레이션 + 스마트 BGM 더킹 믹스 (최종 −14.0 LUFS).

  · BGM: 03-video/bgm/bgm_keynote_695.mp3 (미니멀 테크 인스트루멘탈, 보컬 없음)
  · 나레이션: 03-video/audio_female/narration.wav (여성 앵커 Kore, 큐별 합성)
  · 사이드체인 더킹: 나레이션이 있는 동안 BGM을 약 −26~−28 dBFS로 내리고(어택 20ms·릴리스 380ms),
    말이 없는 구간(도입·전환·아웃트로)에서는 −15~−17 dBFS로 올린다.
  · 최종 통합 음량 −14.0 LUFS, 트루피크 −1.5 dBTP (loudnorm 2패스)
출력: 03-video/audio_female/mix.wav · 03-video/audio_female/mix_report.json
"""
import json
import os
import re
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
AUD = os.path.join(BASE, "03-video", "audio_female")
NARR = os.path.join(AUD, "narration.wav")
BGM = os.path.join(BASE, "03-video", "bgm", "bgm_keynote_695.mp3")
OUT = os.path.join(AUD, "mix.wav")
REPORT = os.path.join(AUD, "mix_report.json")
SR = 44100
BED_DB = -27.0          # 나레이션 구간 BGM 목표(사용자 요청 −26~−28 dB)
OPEN_DB = -15.5         # 말이 없는 구간(도입·아웃트로) BGM
ATTACK, RELEASE = 0.020, 0.380


def decode(path, seconds=None):
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    if seconds:
        cmd = cmd[:3] + ["-t", f"{seconds:.3f}"] + cmd[3:]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2)


def loudness(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-v", "info", "-i", path, "-af",
                        "loudnorm=print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    m = re.search(r"\{.*?input_i.*?\}", r.stderr + r.stdout, re.S)
    d = json.loads(m.group(0)) if m else {}
    return dict(I=float(d.get("input_i", "nan")), TP=float(d.get("input_tp", "nan")),
                LRA=float(d.get("input_lra", "nan")))


def main():
    n = decode(NARR)
    dur = len(n) / SR
    print("narration", round(dur, 2), "s", loudness(NARR))
    b = decode(BGM)
    if len(b) < len(n):                       # 짧으면 이어 붙인다
        reps = int(np.ceil(len(n) / len(b)))
        b = np.tile(b, (reps, 1))
    b = b[:len(n)]

    # 나레이션 엔벨로프(20ms 프레임) → 목표 게인 곡선
    hop = int(0.020 * SR)
    frames = len(n) // hop
    mono = n.mean(axis=1)[:frames * hop].reshape(frames, hop)
    rms = np.sqrt((mono ** 2).mean(axis=1) + 1e-12)
    env_db = 20 * np.log10(rms)

    # 말이 있는 프레임(< -38 dBFS면 무음으로 본다)
    speech = env_db > -38
    # 목표 게인(dB): 말이 있으면 BED_DB, 없으면 OPEN_DB. 프레임별로 부드럽게 이동
    target = np.where(speech, BED_DB, OPEN_DB)
    # 어택/릴리스: 내려갈 때(attack) 빠르게, 올라갈 때(release) 천천히
    g = np.empty_like(target)
    cur = target[0]
    a = 1 - np.exp(-hop / SR / ATTACK)
    r = 1 - np.exp(-hop / SR / RELEASE)
    for i, t in enumerate(target):
        k = a if t < cur else r
        cur += (t - cur) * k
        g[i] = cur
    # 프레임 → 샘플(선형 보간)
    gx = np.interp(np.arange(len(n)) / hop, np.arange(len(g)), g)
    # 도입 0.9s·아웃트로 마지막 2.0s는 OPEN_DB 쪽으로 살짝 띄운다
    t = np.arange(len(n)) / SR
    head = np.clip(1 - t / 0.9, 0, 1) ** 2
    tail = np.clip((t - (dur - 2.6)) / 1.4, 0, 1) ** 2
    lift = np.maximum(head, tail) * (OPEN_DB - BED_DB) * 0.65
    gx = gx + lift

    bgm = b * (10 ** (gx[:, None] / 20))
    # 끝 1.2초 페이드아웃
    fade = np.clip((dur - t) / 1.2, 0, 1)[:, None]
    bgm = bgm * fade

    # BGM 절대 음량을 '나레이션 구간 −27 dBFS RMS'에 정확히 맞춘다(무음 구간은 자동으로 −15.5 dBFS).
    mask = np.repeat(speech, hop)[:len(n)]
    if len(mask) < len(n):                    # 마지막 20ms 프레임이 덜 채워진 경우
        mask = np.concatenate([mask, np.full(len(n) - len(mask), bool(mask[-1]))])
    ref = 20 * np.log10(np.sqrt((bgm[mask] ** 2).mean()) + 1e-12) if mask.sum() > SR else -20.0
    bgm = bgm * (10 ** ((BED_DB - ref) / 20))

    # 나레이션 구간에서 BGM 실효 음량 측정(검증용)
    bed_db = 20 * np.log10(np.sqrt((bgm[mask] ** 2).mean()) + 1e-12)
    open_mask = ~mask
    open_db = (20 * np.log10(np.sqrt((bgm[open_mask] ** 2).mean()) + 1e-12)
               if open_mask.sum() > SR else float("nan"))

    mix = n + bgm
    mixf = os.path.join(AUD, ".mix_f32.wav")
    raw = mix.astype(np.float32).tobytes()
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                    "-c:a", "pcm_f32le", mixf], input=raw, check=True)
    pi = loudness(mixf)
    gain = -14.0 - pi["I"]
    for it in range(3):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mixf, "-af",
                        f"volume={gain:.2f}dB,alimiter=limit=0.72:attack=5:release=60:level=false",
                        "-c:a", "pcm_s16le", "-ar", str(SR), "-ac", "2", OUT], check=True)
        fin = loudness(OUT)
        if abs(fin["I"] + 14.0) <= 0.10 and fin["TP"] <= -1.45:
            break
        gain += (-14.0 - fin["I"])
    os.remove(mixf)
    fin = loudness(OUT)
    rep = dict(narration_lufs=loudness(NARR)["I"], bed_under_speech_dbfs=round(float(bed_db), 2),
               bed_open_dbfs=round(float(open_db), 2), bed_target_db=BED_DB, open_target_db=OPEN_DB,
               attack_s=ATTACK, release_s=RELEASE, pre_mix_lufs=pi["I"], gain_applied_db=round(float(gain), 2),
               final_lufs=fin["I"], final_true_peak=fin["TP"], final_lra=fin["LRA"], seconds=round(dur, 3),
               bgm="bgm_keynote_695.mp3", bgm_source_seconds=float(
                   subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                   "-of", "csv=p=0", BGM], capture_output=True, text=True).stdout.strip()))
    json.dump(rep, open(REPORT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(rep, ensure_ascii=False, indent=1))


def write(path, arr):
    data = np.clip(arr, -1, 1).astype(np.float32).tobytes()
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                    "-c:a", "pcm_s16le", path], input=data, check=True)


if __name__ == "__main__":
    main()
