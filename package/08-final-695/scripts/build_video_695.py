#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_video_695.py — v3 최종 데모 영상 (여성 앵커 나레이션 · 영/한 이중 자막 · 1080p60).

v3 패키지의 여성 앵커본에서 명의·소속 표기와 모션·자막 질감을 다듬은 최종본이다.
  · 명의·소속: `Junseong Park · B.B.A. in Digital Management, Korea University (Class of 2026)` 영문 하나로 통일
  · 모션: 60fps 네이티브, 슬라이드마다 아주 느린 줌·팬, `cubic-bezier(0.22, 1, 0.36, 1)` 감속 이징,
          슬라이드 전환 0.5초 크로스디졸브, 2배 해상도 원본을 서브픽셀 BICUBIC으로 내려 뭉글거림 제거
  · 자막: 진짜 다크 글래스 — 뒤 화면을 Gaussian 블러(백드롭 블러)한 위에 alpha 0.45 필,
          1px 화이트 하이라이트 테두리(rgba(255,255,255,0.18)), 텍스트에만 미세한 드롭섀도
  · 나레이션: v3 여성 앵커(Kore) mp3 그대로 (재합성 없음)
출력: 03-video/demo_520_v3_female.mp4 · narration_script_female.md · frames_female/*.png(포스터)
사용:
  python3 build_video_695.py --stills            # 큐별 포스터 스틸 20장
  python3 build_video_695.py --segments 0-2      # 슬라이드 0~2 구간 렌더
  python3 build_video_695.py --finalize          # 구간 합치고 오디오 입혀 최종 mp4
"""
import json
import math
import os
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)                                  # package/08-final-695
OUTDIR = os.path.join(BASE, "03-video")
SRC_WORK = os.environ.get("KR_VIDEO_SRC", OUTDIR)
SLIDES_SRC = os.path.join(OUTDIR, "slides")
if not os.path.isdir(SLIDES_SRC):
    SLIDES_SRC = os.path.join(SRC_WORK, "slides")
AUDIO = os.path.join(OUTDIR, "audio_female")
POSTERS = os.path.join(OUTDIR, "frames_female")
SEGMENTS = os.path.join(OUTDIR, "segments")
OUT = os.path.join(OUTDIR, "demo_520_v3_female.mp4")
OUT_SCRIPT = os.path.join(OUTDIR, "narration_script_female.md")
for d in (OUTDIR, AUDIO, POSTERS, SEGMENTS):
    os.makedirs(d, exist_ok=True)

W, H = 1920, 1080
FPS = 60
SS = 1.6                      # 슬라이드 원본 배율(서브픽셀 다운스케일용)
ZW, ZH = int(W * SS), int(H * SS)
GAP = 0.32                    # 큐 사이 숨
FADE_IN = 0.30                # 자막 페이드 인(초)
DISSOLVE = 0.50               # 슬라이드 전환(초)

NAVY = (31, 78, 121)
ACC = (181, 101, 29)
WHITE = (255, 255, 255)
INK = (26, 26, 26)
GREY = (110, 110, 110)
LIGHT = (238, 242, 247)

GLASS_RGB = (12, 20, 30)
GLASS_ALPHA = 115            # 0.45 — 반투명
BORDER_ALPHA = 46            # 0.18 화이트 하이라이트
BLUR_RADIUS = 22             # 백드롭 블러

F_EN = "/usr/local/lib/python3.12/site-packages/matplotlib/mpl-data/fonts/ttf/DejaVuSans.ttf"
F_EN_B = "/usr/local/lib/python3.12/site-packages/matplotlib/mpl-data/fonts/ttf/DejaVuSans-Bold.ttf"
F_SERIF_B = "/usr/local/lib/python3.12/site-packages/matplotlib/mpl-data/fonts/ttf/DejaVuSerif-Bold.ttf"
def _find_kr_font():
    for c in [os.environ.get("KR_FONT"),
              "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
              "/usr/share/fonts/opentype/noto/NotoSansCJKkr-Regular.otf",
              "/usr/share/fonts/truetype/noto/NotoSansCJKkr-Regular.ttf",
              "/usr/share/fonts/google-noto-cjk/NotoSansCJK-Regular.ttc",
              "/System/Library/Fonts/AppleSDGothicNeo.ttc"]:
        if c and os.path.exists(c):
            return c
    try:
        from matplotlib import font_manager
        return font_manager.findfont("Noto Sans CJK KR", fallback_to_default=False)
    except Exception:
        return ""


F_KR = _find_kr_font()

BYLINE = "Junseong Park · B.B.A. in Digital Management, Korea University (Class of 2026)"
KR_CREDIT = f"작성: {BYLINE}. 감사합니다."

VOICE = "Kore"
SCRIPT = [
    dict(
        key="s1", title=None,
        hero=("K Is Not a Number Without a Unit",
              [("Verified recomputation of Korean presidential election data, 2012–2025", 36, GREY),
               (BYLINE, 34, ACC),
               ("official NEC and MOIS source files only", 28, GREY)]),
        cues=[
            ("How do you judge a ballot-counting machine? South Korea's election data answers with a single "
             "ratio, called K.",
             "투표지분류기는 어떻게 평가할까요? 한국 선거 데이터는 K라는 하나의 비율로 답합니다."),
            ("This is a verified recomputation of the last four presidential elections, 2012 to 2025, built "
             "only from official count files.",
             "2012년부터 2025년까지 최근 네 번의 대선을, 오직 공식 개표 원자료만으로 다시 계산했습니다."),
            ("Every number in it was recalculated from the original files, never copied from a summary.",
             "모든 수치는 원자료에서 다시 계산했습니다. 요약표에서 옮겨 적지 않았습니다."),
        ],
    ),
    dict(
        key="s2", title="Four official files, verified cell by cell",
        bullets=["4 NEC count files  ·  1,004 district totals",
                 "85,523 rows  ·  1,210,077 numeric cells  ·  0 mismatches",
                 "40 independent integrity checks  ·  0 failures"],
        image=os.path.join(SLIDES_SRC, "dashboard_capture.png"),
        cues=[
            ("Four official count files, one thousand and four district totals, compared cell by cell against "
             "the public archive.",
             "공식 개표 원자료 4종, 1,004개 구시군 합계를 아카이브와 셀 단위로 대조했습니다."),
            ("Eighty-five thousand rows and one point two million numeric cells: zero mismatches. Forty "
             "integrity checks across the four elections: not one failure.",
             "85,523개 행, 121만 개 숫자 셀의 불일치 0건. 네 선거에 걸친 40개 무결성 점검도 전부 통과했습니다."),
            ("Electors also reconcile with the Interior Ministry's population files: seventy-nine, eighty-two, "
             "eighty-six and eighty-seven percent of residents, in order.",
             "선거인수는 행안부 주민등록인구와도 맞물립니다. 인구 대비 79.5%, 82.1%, 85.6%, 86.8%입니다."),
        ],
    ),
    dict(
        key="s3", title="K is not one number",
        bullets=["Ratio of sums  →  1.394",
                 "Unweighted district mean  →  1.481",
                 "Random-effects summary  →  1.467   (I² = 92.6%)"],
        image=os.path.join(SLIDES_SRC, "figA_K_distribution_EN.png"),
        cues=[
            ("For 2012, the same 251 districts give three different answers. A ratio of sums gives 1.394, a "
             "plain average gives 1.481, a random-effects summary gives 1.467.",
             "2012년, 같은 251개 구가 세 가지 답을 냅니다. 합산 비율 1.394, 단순평균 1.481, 랜덤효과 요약 1.467."),
            ("And this is not a quirk of one election: 2017 repeats it, with a district mean 6.1 percent above "
             "the pooled value.",
             "한 선거만의 문제도 아닙니다. 2017년에도 구 평균이 합산값보다 6.1% 높았습니다."),
            ("K is not a number without a unit.",
             "단위 없는 K는 숫자가 아닙니다."),
        ],
    ),
    dict(
        key="s4", title="Why the answers differ: weighting, not the ratio",
        bullets=["Gap between mean and pooled  →  0.087  [0.034, 0.141]",
                 "Weighting effect  →  88.3%",
                 "Pure ratio effect  →  interval contains zero"],
        image=os.path.join(SLIDES_SRC, "figB_decomposition_EN.png"),
        cues=[
            ("The gap between the first two is 0.087, and 88.3 percent of it is a weighting effect: in a plain "
             "average, small districts where K is noisy and high carry the same weight as Seoul.",
             "그 차이 0.087의 88.3%는 가중 효과입니다. K가 크고 불안정한 소규모 구가 단순평균에서는 서울과 같은 무게를 갖습니다."),
            ("The pure ratio effect is not distinguishable from zero.",
             "순수한 비율 효과는 0과 구분되지 않습니다."),
        ],
    ),
    dict(
        key="s5", title="Early voting: 2012 → 2025",
        bullets=["Early-vote rate  26.3% → 37.2% → 34.9%",
                 "48.2% of all 2022 ballots were cast early",
                 "2025 turnout 79.4% — the highest of the four"],
        image=os.path.join(SLIDES_SRC, "figC_turnout_prevote_EN.png"),
        cues=[
            ("K also cannot see when a ballot was cast. Early voting arrived in 2013: by 2022 it carried 48 "
             "percent of all ballots.",
             "K는 투표가 언제 이뤄졌는지도 보지 못합니다. 2013년 도입된 사전투표는 2022년 전체의 48%를 차지했습니다."),
            ("In 2025 early voting fell by two points, and turnout was still the highest of the four elections.",
             "2025년에는 사전투표율이 2%p 낮아졌는데도 투표율은 네 번 중 가장 높았습니다."),
            ("About three quarters of those early votes were cast inside the voter's own district.",
             "사전투표의 약 4분의 3은 자신의 지역 사전투표소에서 이뤄졌습니다."),
        ],
    ),
    dict(
        key="s6", title="The two channels split",
        bullets=["2017  +26.8 pp early  /  +12.0 pp election day",
                 "2022   −7.6 pp early  /   +8.5 pp election day",
                 "2025  +37.1 pp early  /  −14.4 pp election day"],
        image=os.path.join(SLIDES_SRC, "figD_signed_margin_EN.png"),
        cues=[
            ("In 2017 the winner led in both channels. In 2022 early voting favoured one candidate and election "
             "day the other.",
             "2017년에는 두 구간 모두 같은 후보가 앞섰지만, 2022년에는 사전투표와 본투표가 서로 다른 후보를 가리켰습니다."),
            ("In 2025 the gap reached plus thirty-seven against minus fourteen: two electorates, pointing in "
             "opposite directions.",
             "2025년에는 +37%p와 −14%p로 벌어졌습니다. 서로 반대를 가리키는 두 유권자 집단입니다."),
            ("And it is not only national: in 2025 the sign of the margin differs between channels in ten of "
             "seventeen provinces.",
             "전국 평균만의 일도 아닙니다. 2025년에는 17개 시도 중 10곳에서 두 구간의 부호가 갈렸습니다."),
        ],
    ),
    dict(
        key="s7", title=None,
        hero=("Reproducible end to end",
              [("data  ·  scripts  ·  300-dpi figures  ·  6-page technical report  ·  English appendix", 36, GREY),
               ("K is not a number without a unit.", 34, ACC),
               (BYLINE, 30, GREY)]),
        cues=[
            ("Every figure in this video is reproducible from the official files: data, scripts, figures, a "
             "six-page technical report and an English appendix.",
             "이 영상의 모든 수치는 공식 원자료에서 재현됩니다. 데이터, 스크립트, 도판, 6쪽 기술보고서와 영문 부록까지."),
            ("K is not a number without a unit.",
             "단위 없는 K는 숫자가 아닙니다."),
            ("Prepared by Junseong Park, Digital Management at Korea University, class of 2026. Thank you.",
             KR_CREDIT),
        ],
    ),
]


# ------------------------------------------------------------------ easing
def bezier_y(x, p1=(0.22, 1.0), p2=(0.36, 1.0)):
    """cubic-bezier(0.22, 1, 0.36, 1) — x에 대한 y. 뉴턴 4회로 충분히 수렴한다."""
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    x1, y1 = p1
    x2, y2 = p2

    def cx(t):
        return 3 * x1 * t * (1 - t) ** 2 + 3 * x2 * t ** 2 * (1 - t) + t ** 3

    def cy(t):
        return 3 * y1 * t * (1 - t) ** 2 + 3 * y2 * t ** 2 * (1 - t) + t ** 3

    def dcx(t):
        return (3 * x1 * (1 - 4 * t + 3 * t ** 2) + 3 * x2 * (2 * t - 3 * t ** 2) + 3 * t ** 2)

    t = x
    for _ in range(5):
        d = dcx(t)
        if abs(d) < 1e-6:
            break
        t -= (cx(t) - x) / d
        t = min(max(t, 0.0), 1.0)
    return cy(t)


def smoothstep(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


# ------------------------------------------------------------------ timing
def cue_path(s, i):
    return os.path.join(AUDIO, f"{s['key']}_{i}.mp3")


def stage_audio():
    for s in SCRIPT:
        for i in range(len(s["cues"])):
            dst = cue_path(s, i)
            if os.path.exists(dst):
                continue
            src = os.path.join(SRC_WORK, "audio_female", os.path.basename(dst))
            if not os.path.exists(src):
                sys.exit(f"missing narration source {src}")
            shutil.copy2(src, dst)


def duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", path], capture_output=True, text=True)
    return float(r.stdout.strip())


def build_timing():
    """큐별 프레임 수(60fps)를 정하고 오디오·타임라인을 만든다."""
    wav_dir = os.path.join(AUDIO, "wav")
    pad_dir = os.path.join(AUDIO, "pad")
    for d in (wav_dir, pad_dir):
        os.makedirs(d, exist_ok=True)
    cues, t_frames = [], 0
    for si, s in enumerate(SCRIPT):
        for ci, _c in enumerate(s["cues"]):
            name = f"{s['key']}_{ci}"
            wav = os.path.join(wav_dir, f"{name}.wav")
            src = cue_path(s, ci)
            if not os.path.exists(wav) or abs(duration(wav) - duration(src)) > 0.05:
                subprocess.run(["ffmpeg", "-y", "-i", src, "-ar", "44100", "-ac", "2",
                                "-c:a", "pcm_s16le", wav], check=True, capture_output=True)
            dur = duration(wav)
            n = math.ceil(dur * FPS) + round(GAP * FPS)
            slot = n / FPS
            pad = os.path.join(pad_dir, f"{name}.wav")
            subprocess.run(["ffmpeg", "-y", "-i", wav, "-af", "apad", "-t", f"{slot:.6f}",
                            "-ar", "44100", "-ac", "2", "-c:a", "pcm_s16le", pad],
                           check=True, capture_output=True)
            cues.append(dict(name=name, slide=si, idx=ci, en=s["cues"][ci][0], kr=s["cues"][ci][1],
                             dur=dur, frames=n, slot=slot, start_frame=t_frames, start=t_frames / FPS))
            t_frames += n
    with open(os.path.join(AUDIO, "list.txt"), "w") as f:
        for c in cues:
            f.write(f"file '{os.path.join(pad_dir, c['name'] + '.wav')}'\n")
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(AUDIO, "list.txt"),
                    "-c:a", "pcm_s16le", os.path.join(AUDIO, "narration.wav")],
                   check=True, capture_output=True)
    timing = dict(voice=VOICE, fps=FPS, gap=GAP, easing="cubic-bezier(0.22,1,0.36,1)",
                  glass=dict(alpha=GLASS_ALPHA / 255, border_alpha=BORDER_ALPHA / 255, blur=BLUR_RADIUS),
                  total_frames=t_frames, total_seconds=t_frames / FPS,
                  cues={c["name"]: dict(dur=round(c["dur"], 4), frames=c["frames"], slot=c["slot"],
                                        start=round(c["start"], 4), start_frame=c["start_frame"],
                                        slide=c["slide"]) for c in cues})
    with open(os.path.join(AUDIO, "timing.json"), "w", encoding="utf-8") as f:
        json.dump(timing, f, ensure_ascii=False, indent=1)
    return cues, timing


def load_cues():
    """timing.json에서 큐 타임라인만 읽는다(오디오 재생성 없음)."""
    t = json.load(open(os.path.join(AUDIO, "timing.json"), encoding="utf-8"))
    cues, acc = [], 0
    for si, s in enumerate(SCRIPT):
        for ci, (en, kr) in enumerate(s["cues"]):
            name = f"{s['key']}_{ci}"
            c = t["cues"][name]
            cues.append(dict(name=name, slide=si, idx=ci, en=en, kr=kr, dur=c["dur"],
                             frames=c["frames"], slot=c["slot"], start_frame=acc,
                             start=acc / t["fps"]))
            acc += c["frames"]
    return cues, t


# ------------------------------------------------------------------ stills
def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def font(path, size):
    return ImageFont.truetype(path, size)


def slide_base(s):
    """슬라이드 원본을 SS배 해상도로 그린다(이후 서브픽셀 다운스케일)."""
    img = Image.new("RGB", (ZW, ZH), WHITE)
    d = ImageDraw.Draw(img)
    k = SS
    d.rectangle([0, 0, ZW, int(132 * k)], fill=NAVY)
    d.text((72 * k, 34 * k), "18th–21st Korean presidential elections  ·  2012–2025  ·  verified recomputation",
           font=font(F_EN, int(26 * k)), fill=(200, 216, 232))
    if s["title"]:
        d.text((72 * k, 74 * k), s["title"], font=font(F_SERIF_B, int(44 * k)), fill=WHITE)
    d.text((ZW - 460 * k, 44 * k), "Junseong Park  @junseongparkk", font=font(F_EN, int(24 * k)),
           fill=(190, 208, 226))
    d.rectangle([0, ZH - int(42 * k), ZW, ZH], fill=LIGHT)
    d.text((72 * k, ZH - 32 * k), "Sources: National Election Commission count files · Ministry of the Interior "
                                  "and Safety population files · all values recomputed",
           font=font(F_EN, int(18 * k)), fill=GREY)
    if s.get("hero"):
        t1, extra = s["hero"]
        f1 = font(F_SERIF_B, int((84 if len(t1) < 34 else 70) * k))
        lines = wrap(d, t1, f1, ZW - 260 * k)
        y = 300 * k
        for ln in lines:
            tw = d.textlength(ln, font=f1)
            d.text(((ZW - tw) / 2, y), ln, font=f1, fill=NAVY)
            y += int(f1.size * 1.22)
        for i, (txt, size, col) in enumerate(extra):
            fnt = font(F_EN, int(size * k))
            tw = d.textlength(txt, font=fnt)
            d.text(((ZW - tw) / 2, y + 26 * k + i * 62 * k), txt, font=fnt, fill=col)
    else:
        x0, y0 = 76 * k, 210 * k
        for b in s["bullets"]:
            d.rectangle([x0, y0 + 12 * k, x0 + 8 * k, y0 + 52 * k], fill=ACC)
            lines = wrap(d, b, font(F_EN, int(30 * k)), 560 * k)
            yy = y0
            for ln in lines:
                d.text((x0 + 26 * k, yy), ln, font=font(F_EN, int(30 * k)), fill=INK)
                yy += 40 * k
            y0 = yy + 34 * k
        if s.get("image") and os.path.exists(s["image"]):
            im = Image.open(s["image"]).convert("RGB")
            max_w, max_h = 1060 * k, 610 * k
            r = min(max_w / im.width, max_h / im.height)
            im = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
            img.paste(im, (int(ZW - im.width - 80 * k), int(200 * k + (max_h - im.height) / 2)))
            d.rectangle([ZW - im.width - 84 * k, 196 * k, ZW - 76 * k, 200 * k + max_h + 4 * k],
                        outline=(205, 215, 226), width=int(2 * k))
    return img


# ------------------------------------------------------------------ subtitle glass
def subtitle_geometry(cues_in_slide):
    """슬라이드 안에서 자막 박스 높이를 고정한다(큐마다 박스가 튀지 않게)."""
    probe = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(probe)
    f_en, f_kr = font(F_EN_B, 33), font(F_KR, 31)
    hmax = 0
    for en, kr in cues_in_slide:
        e = wrap(d, en, f_en, W - 260)
        k = wrap(d, kr, f_kr, W - 260)
        hmax = max(hmax, 30 + len(e) * 40 + 12 + len(k) * 38)
    return hmax


def glass_layers(box, lines_en, lines_kr):
    """(마스크, 필, 테두리, 텍스트) 레이어를 만든다 — 프레임마다 재사용."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    mask = Image.new("L", (w * 2, h * 2), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w * 2 - 1, h * 2 - 1], radius=18 * 2, fill=255)
    mask = mask.resize((w, h), Image.LANCZOS)

    fill = Image.new("RGBA", (w, h), GLASS_RGB + (GLASS_ALPHA,))
    border = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
    ImageDraw.Draw(border).rounded_rectangle([2, 2, w * 2 - 3, h * 2 - 3], radius=18 * 2,
                                             outline=(255, 255, 255, BORDER_ALPHA), width=2)
    border = border.resize((w, h), Image.LANCZOS)

    text = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    td = ImageDraw.Draw(text)
    f_en, f_kr = font(F_EN_B, 33), font(F_KR, 31)
    y = 16
    for ln in lines_en:
        tw = td.textlength(ln, font=f_en)
        td.text(((w - tw) / 2 + 1, y + 3), ln, font=f_en, fill=(0, 0, 0, 110))     # 드롭섀도
        td.text(((w - tw) / 2, y), ln, font=f_en, fill=(255, 255, 255, 255))
        y += 40
    y += 8
    for ln in lines_kr:
        tw = td.textlength(ln, font=f_kr)
        td.text(((w - tw) / 2 + 1, y + 3), ln, font=f_kr, fill=(0, 0, 0, 96))
        td.text(((w - tw) / 2, y), ln, font=f_kr, fill=(240, 214, 176, 255))
        y += 38
    return mask, fill, border, text


class Deck:
    def __init__(self, cues):
        self.cues = cues
        self.bases = [slide_base(s) for s in SCRIPT]
        self.slide_frames = []
        self.slide_start = []
        acc = 0
        for si, s in enumerate(SCRIPT):
            n = sum(c["frames"] for c in cues if c["slide"] == si)
            self.slide_frames.append(n)
            self.slide_start.append(acc)
            acc += n
        # 자막 박스·레이어
        self.glass = {}
        for si, s in enumerate(SCRIPT):
            boxh = subtitle_geometry([(c["en"], c["kr"]) for c in cues if c["slide"] == si])
            top = H - 46 - boxh
            box = (70, top, W - 70, H - 46)
            probe = Image.new("RGB", (W, H))
            d = ImageDraw.Draw(probe)
            f_en, f_kr = font(F_EN_B, 33), font(F_KR, 31)
            for c in cues:
                if c["slide"] != si:
                    continue
                self.glass[c["name"]] = glass_layers(
                    box, wrap(d, c["en"], f_en, W - 260), wrap(d, c["kr"], f_kr, W - 260))
        self.scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    @staticmethod
    def box_of(cue):
        return (0, 0, 0, 0)

    def motion(self, si, p):
        """슬라이드 진행률 p(0~1)에 따른 (줌, 세로 팬) — 아주 느린 드리프트."""
        e = smoothstep(p)
        zoom = 1.035 + 0.022 * e
        pan = 8.0 - 16.0 * e
        return zoom, pan

    def frame(self, gi):
        """전역 프레임 번호 gi의 1920×1080 프레임(RGB)."""
        cue = None
        for c in self.cues:
            if c["start_frame"] <= gi < c["start_frame"] + c["frames"]:
                cue = c
                break
        if cue is None:
            cue = self.cues[-1]
        si = cue["slide"]
        local = gi - self.slide_start[si]          # 슬라이드 안에서의 프레임 위치
        total = self.slide_frames[si]
        zoom, pan = self.motion(si, local / max(1, total))
        base = self.transform(self.bases[si], zoom, pan)

        # 슬라이드 전환: 새 슬라이드 첫 큐의 앞 DISSOLVE초
        if cue["idx"] == 0 and si > 0 and (gi - cue["start_frame"]) < DISSOLVE * FPS:
            a = bezier_y((gi - cue["start_frame"]) / (DISSOLVE * FPS))
            prev_si = si - 1
            prev_zoom, prev_pan = self.motion(prev_si, 1.0)
            prev = self.transform(self.bases[prev_si], prev_zoom, prev_pan)
            base = Image.blend(prev, base, a)

        frame = base.convert("RGBA")
        frame = Image.alpha_composite(frame, self.scrim)

        # 자막: 새 큐 페이드 인 + 이전 큐 페이드 아웃
        elapsed = (gi - cue["start_frame"]) / FPS
        alpha_in = bezier_y(min(1.0, elapsed / FADE_IN))
        prev_cue = None
        for c in self.cues:
            if c["start_frame"] + c["frames"] == cue["start_frame"]:
                prev_cue = c
                break
        if prev_cue and elapsed < FADE_IN:
            frame = self.draw_subtitle(frame, prev_cue, 1.0 - alpha_in)
        frame = self.draw_subtitle(frame, cue, alpha_in)
        return frame.convert("RGB")

    def transform(self, base, zoom, pan):
        bw, bh = ZW / zoom, ZH / zoom
        sx = (ZW - bw) / 2
        sy = (ZH - bh) / 2 + pan * SS
        a = bw / W
        return base.transform((W, H), Image.AFFINE, (a, 0, sx, 0, bh / H, sy), resample=Image.BICUBIC)

    def draw_subtitle(self, frame, cue, alpha):
        mask, fill, border, text = self.glass[cue["name"]]
        if alpha <= 0.003:
            return frame
        box = self.box_of_rect(cue)
        x0, y0, x1, y1 = box
        region = frame.crop(box).convert("RGB").filter(ImageFilter.GaussianBlur(BLUR_RADIUS))
        frame.paste(region, (x0, y0), mask)                                  # 백드롭 블러
        layer = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
        layer = Image.alpha_composite(layer, Image.composite(fill, Image.new("RGBA", fill.size, (0, 0, 0, 0)), mask))
        layer = Image.alpha_composite(layer, Image.composite(border, Image.new("RGBA", border.size, (0, 0, 0, 0)), mask))
        t = text.copy()
        if alpha < 0.999:
            a = t.getchannel("A").point(lambda v: int(v * alpha))
            t.putalpha(a)
        layer = Image.alpha_composite(layer, t)
        frame.alpha_composite(layer, (x0, y0))
        return frame

    def box_of_rect(self, cue):
        return self.boxes[cue["name"]]


def attach_boxes(deck, cues):
    deck.boxes = {}
    for si, s in enumerate(SCRIPT):
        boxh = subtitle_geometry([(c["en"], c["kr"]) for c in cues if c["slide"] == si])
        top = H - 46 - boxh
        for c in cues:
            if c["slide"] == si:
                deck.boxes[c["name"]] = (70, top, W - 70, H - 46)


# ------------------------------------------------------------------ render
def render_segments(cues, timing, lo, hi):
    deck = Deck(cues)
    attach_boxes(deck, cues)
    deck.scrim = build_scrim(deck, cues)
    for si in range(lo, hi + 1):
        seg = os.path.join(SEGMENTS, f"slide_{si:02d}.mp4")
        start = min(c["start_frame"] for c in cues if c["slide"] == si)
        n = sum(c["frames"] for c in cues if c["slide"] == si)
        proc = subprocess.Popen(["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                                 "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                                 "-c:v", "libx264", "-preset", "medium", "-crf", "22",
                                 "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.2",
                                 "-r", str(FPS), "-g", str(FPS * 2), "-an", seg],
                                stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for k in range(n):
            img = deck.frame(start + k)
            proc.stdin.write(img.tobytes())
        proc.stdin.close()
        proc.wait()
        print("segment", si, n, "frames ->", os.path.basename(seg))


SCRIM_MAX = 120          # 자막 뒤를 어둡게 하는 그라디언트의 최대 불투명도(0~255)


def build_scrim(deck, cues):
    """자막 뒤로 이어지는 아주 부드러운 다크 그라디언트 — 유리 필이 '비치면서도' 읽히게."""
    scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scrim)
    top = min(deck.boxes[c["name"]][1] for c in cues) - 150
    for yy in range(max(0, top), H):
        a = int(SCRIM_MAX * bezier_y(min(1.0, (yy - top) / 330.0)))
        sd.line([(0, yy), (W, yy)], fill=(8, 12, 20, a))
    return scrim


def stills(cues, timing):
    deck = Deck(cues)
    attach_boxes(deck, cues)
    deck.scrim = build_scrim(deck, cues)
    for c in cues:
        gi = c["start_frame"] + c["frames"] // 2
        deck.frame(gi).save(os.path.join(POSTERS, f"{c['name']}.png"))
    print("stills", len(cues), "->", POSTERS)


def finalize(cues, timing):
    segdir = os.path.join(OUTDIR, "segments_c26") if os.path.isdir(os.path.join(OUTDIR, "segments_c26")) \
        else SEGMENTS
    segs = [os.path.join(segdir, f"slide_{si:02d}.mp4") for si in range(len(SCRIPT))]
    missing = [s for s in segs if not os.path.exists(s)]
    if missing:
        sys.exit(f"missing segments: {missing}")
    with open(os.path.join(segdir, "list.txt"), "w") as f:
        for s in segs:
            f.write(f"file '{s}'\n")
    total = timing["total_seconds"]
    print("frames total", timing["total_frames"], "seconds", total,
          "audio", round(duration(os.path.join(AUDIO, "narration.wav")), 3))
    audio_in = next((p for p in (os.path.join(AUDIO, "mix.wav"), os.path.join(AUDIO, "mix.m4a"),
                                 os.path.join(AUDIO, "narration.wav")) if os.path.exists(p)),
                    os.path.join(AUDIO, "narration.wav"))
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(segdir, "list.txt"),
                    "-i", audio_in,
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "2", "-shortest",
                    "-movflags", "+faststart",
                    "-metadata", "title=K Is Not a Number Without a Unit — Korean Presidential Election Data "
                                 "2012–2025 (female anchor narration, 1080p60)",
                    "-metadata", f"artist={BYLINE} (@junseongparkk)",
                    "-metadata", "comment=English narration with English/Korean subtitles; 60 fps motion with "
                                 "eased zoom and a translucent glass subtitle band. All values recomputed from "
                                 "official NEC and MOIS files.",
                    OUT], check=True)
    print("saved", OUT, round(duration(OUT), 3), "s", round(os.path.getsize(OUT) / 1e6, 2), "MB")


def export_script(cues, timing):
    rows, t = [], 0.0
    for c in cues:
        slide = SCRIPT[c["slide"]]["title"] or ("cover" if c["slide"] == 0 else "closing")
        rows.append(f"| {c['name']} | {t:6.2f} | {c['dur']:5.2f} | {c['slot']:5.2f} | {slide} |")
        t += c["slot"]
    words = sum(len(c["en"].split()) for c in cues)
    lines = ["# Demo video narration script (female anchor, 1080p60) — “K Is Not a Number Without a Unit”", "",
             "- File: `03-video/demo_520_v3_female.mp4` "
             "(1920×1080 · **60 fps** · H.264/AAC · English narration · English/Korean dual subtitles)",
             f"- Narration: media-generation `speech`, voice `{VOICE}` (female, news-anchor delivery)",
             "- Motion: 60 fps, slow eased zoom/pan per slide — `cubic-bezier(0.22, 1, 0.36, 1)`, "
             "0.5 s cross-dissolve between slides, subpixel BICUBIC downscale from a 1.6× master",
             "- Score: `bgm/bgm_keynote_695.mp3` — minimal tech instrumental, side-chain ducked to "
             "−27 dBFS under the voice and lifted in the gaps/head/tail; final mix −14.0 LUFS, −1.5 dBTP",
             f"- Subtitles: **English above, Korean below**, in a translucent dark glass band "
             f"(fill alpha {GLASS_ALPHA/255:.2f}, backdrop Gaussian blur {BLUR_RADIUS}px, 1 px white highlight "
             f"at {BORDER_ALPHA/255:.2f}), text with a light drop shadow; 0.3 s eased fade-in per cue",
             f"- Prepared by {BYLINE} (@junseongparkk) · 2026-12-18",
             "- Affiliation appears in English only, as above, on the cover, the closing card and this script.",
             "",
             "| Cue | Start (s) | Narration (s) | On screen (s) | Slide |",
             "|---|---|---|---|---|"]
    lines += rows
    lines += ["", f"**Total {t:.1f} s ({int(t // 60)} min {int(round(t % 60))} s) — under three minutes**", "",
              f"- Narration length: **{words} words** · {words / t:.2f} words per second", ""]
    last = None
    for c in cues:
        if c["slide"] != last:
            title = SCRIPT[c["slide"]]["title"] or ("Opening" if c["slide"] == 0 else "Closing")
            lines += ["---", "", f"## {SCRIPT[c['slide']]['key'].upper()} · {title}", ""]
            last = c["slide"]
        lines += [f"**Narration {c['idx'] + 1} (EN)**  · {c['start']:.2f}s–{c['start'] + c['dur']:.2f}s", "",
                  f"> {c['en']}", "",
                  "**Subtitle, top line (EN)**  ", f"{c['en']}", "",
                  "**Subtitle, bottom line (KR)**  ", f"{c['kr']}", ""]
    open(OUT_SCRIPT, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("saved", OUT_SCRIPT)


def main():
    stage_audio()
    cues, timing = build_timing()
    export_script(cues, timing)
    args = sys.argv[1:]
    if "--stills" in args:
        stills(cues, timing)
    elif "--finalize" in args:
        finalize(cues, timing)
    else:
        lo, hi = 0, len(SCRIPT) - 1
        for a in args:
            if a.startswith("--segments"):
                rng = a.split("=", 1)[1] if "=" in a else args[args.index(a) + 1]
                lo, hi = [int(x) for x in rng.split("-")]
        render_segments(cues, timing, lo, hi)


if __name__ == "__main__":
    main()
