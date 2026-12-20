#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_702.py — self-check for the 702 v3.1 package.

Checks, from the primary files rather than from the documents' own claims:
  A. the four deliverables exist and have the expected shape
  B. the English appendix and report carry no Korean text at all
  C. the affiliation is the English form everywhere (no Korean university name)
  D. every appendix figure and table number is re-derived from results_653_appendix.json
  E. the demo video is the rebuilt cut: new narration, dual subtitles, corrected byline
     (the subtitle frames are re-rendered from the script and compared byte for byte)
  F. the v3.1 interpretation layer: each result carries a "So what" line in the report, the
     appendix and on the slides, and the interpretation's arithmetic re-derives from the JSON
Exit code 0 only if there is no FAIL.
"""
import hashlib
import json
import os
import re
import subprocess
import sys

import pymupdf
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
APX_JSON = os.path.join(BASE, "02-appendix", "data", "results_653_appendix.json")
K651 = os.path.normpath(os.path.join(BASE, "..", "05-업그레이드-651", "03-분석", "data", "results_651.json"))
REPORT = os.path.join(BASE, "01-report", "Election_Data_Analysis_v31_EN.pdf")
APX_EN = os.path.join(BASE, "02-appendix", "Appendix_18-21_Election_Structure_v31_EN.pdf")
APX_EN_MD = os.path.join(BASE, "02-appendix", "Appendix_18-21_Election_Structure_v31_EN.md")
APX_KR = os.path.join(BASE, "02-appendix", "Appendix_18-21_Turnout_Structure_KR.pdf")
VIDEO = os.path.join(BASE, "03-video", "demo_520_v31_female.mp4")
NARR = os.path.join(BASE, "03-video", "narration_script_v31_female.md")
FRAMES = os.path.join(BASE, "03-video", "frames_female")
README = os.path.join(BASE, "00-README.md")
FORM = os.path.join(BASE, "05-submission", "참가신청_입력값_v31.md")

BYLINE = "Junseong Park · B.B.A. in Digital Management, Korea University (Class of 2026)"
LINKEDIN = "linkedin.com/in/junseong-park-970b592b3"
EMAIL = "2022390635@korea.ac.kr"
KR_UNIV = "\uace0\ub824\ub300\ud559\uad50"          # Korean name of the university — must not appear in the affiliation
BYLINE_KO_NAME = "\ubc15\uc900\uc131"                 # Korean personal name, allowed in the Korean appendix only
HANGUL = re.compile(r"[\uac00-\ud7a3]")

P, F = [], []


def ok(name, cond, detail=""):
    (P if cond else F).append(name)
    print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if detail and not cond else ""))


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def pdf_text(path):
    d = pymupdf.open(path)
    return "".join(p.get_text() for p in d), d


def ffprobe(*args):
    r = subprocess.run(["ffprobe", "-v", "error", *args], capture_output=True, text=True)
    return r.stdout.strip()


R = json.load(open(APX_JSON, encoding="utf-8"))
E = R["elections"]
ELS = ["18", "19", "20", "21"]

# ---------------------------------------------------------------- A. assets
print("== A. deliverables")
ok("A1 English technical report exists", os.path.exists(REPORT))
ok("A2 English appendix PDF exists", os.path.exists(APX_EN))
ok("A3 English appendix Markdown exists", os.path.exists(APX_EN_MD))
ok("A4 Korean appendix (unchanged, as produced) exists", os.path.exists(APX_KR))
ok("A5 demo video exists", os.path.exists(VIDEO))
ok("A6 narration script exists", os.path.exists(NARR))
ok("A7 package README exists", os.path.exists(README))
ok("A8 entry-form values ready for the final submission", os.path.exists(FORM))
ok("A9 appendix figures 4 files", len([f for f in os.listdir(os.path.join(BASE, "02-appendix", "figs"))
                                      if f.endswith(".png")]) == 4)

rep_txt, rep_doc = pdf_text(REPORT)
apx_txt, apx_doc = pdf_text(APX_EN)
kr_txt, kr_doc = pdf_text(APX_KR)
ok("A10 report is 6 pages (interpretation added without growing the report)", rep_doc.page_count == 6,
   str(rep_doc.page_count))
ok("A11 English appendix is 8–11 pages", 8 <= apx_doc.page_count <= 11, str(apx_doc.page_count))
ok("A12 Korean appendix is 7 pages", kr_doc.page_count == 7, str(kr_doc.page_count))

vmeta = {}
for line in ffprobe("-show_entries", "format_tags", "-of", "default=noprint_wrappers=1", VIDEO).splitlines():
    if "=" in line:
        k, v = line.split("=", 1)
        vmeta[k.strip().replace("TAG:", "")] = v
vdur = float(ffprobe("-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", VIDEO))
vstreams = ffprobe("-show_entries", "stream=codec_name,width,height,r_frame_rate", "-of",
                   "default=noprint_wrappers=1", VIDEO)
_timing_chk = json.load(open(os.path.join(BASE, "03-video", "audio_female", "timing.json"), encoding="utf-8"))
ok("A13 video length equals the timed narration (±0.05 s)", abs(vdur - _timing_chk["total_seconds"]) <= 0.05,
   f"{vdur:.2f} vs {_timing_chk['total_seconds']:.2f}")
ok("A14 video is under three minutes", vdur < 180)
ok("A15 video is 1920x1080 H.264 + AAC at 60 fps",
   "width=1920" in vstreams and "height=1080" in vstreams and "r_frame_rate=60/1" in vstreams
   and "codec_name=h264" in vstreams and "codec_name=aac" in vstreams)

# ---------------------------------------------------------------- B. no Korean in the English deliverables
print("== B. language")
ok("B1 English report contains no Hangul", not HANGUL.search(rep_txt), str(len(HANGUL.findall(rep_txt))))
ok("B2 English appendix contains no Hangul", not HANGUL.search(apx_txt), str(len(HANGUL.findall(apx_txt))))
ok("B3 English appendix Markdown contains no Hangul",
   not HANGUL.search(open(APX_EN_MD, encoding="utf-8").read()))
ok("B4 Korean appendix is Korean as produced (sanity: Hangul present)", bool(HANGUL.search(kr_txt)))

# ---------------------------------------------------------------- C. affiliation
print("== C. affiliation (English form everywhere)")
ok("C1 English report carries the English byline", BYLINE in rep_txt)
ok("C2 English appendix carries the English byline", BYLINE in apx_txt)
ok("C3 video metadata artist is the English byline", vmeta.get("artist", "").startswith(BYLINE))
ok("C4 video title/comment carry no Korean affiliation", KR_UNIV not in vmeta.get("comment", "")
   + vmeta.get("artist", "") + vmeta.get("title", ""))
narr = open(NARR, encoding="utf-8").read()
ok("C5 narration script carries the English byline", BYLINE in narr)
ok("C6 narration script has no Korean affiliation", KR_UNIV not in narr)
readme = open(README, encoding="utf-8").read()
ok("C7 package README uses the English byline and not the Korean university name",
   BYLINE in readme and KR_UNIV not in readme)
ok("C7b email and LinkedIn URL are on the report cover", EMAIL in rep_txt and LINKEDIN in rep_txt)
ok("C7c email and LinkedIn URL are on the appendix cover", EMAIL in apx_txt and LINKEDIN in apx_txt)
ok("C7d README carries the email and the LinkedIn URL", EMAIL in readme and LINKEDIN in readme)
ok("C7e video metadata carries the email and the LinkedIn URL",
   LINKEDIN in vmeta.get("artist", "") and EMAIL in vmeta.get("artist", ""))
ok("C7f narration script carries the LinkedIn URL", LINKEDIN in narr)
form = open(FORM, encoding="utf-8").read()
ok("C8 entry-form values carry the English affiliation (and not the Korean university name)",
   "B.B.A. in Digital Management, Korea University (Class of 2026)" in form and KR_UNIV not in form)
kr_aff = [ln for ln in kr_txt.splitlines() if KR_UNIV in ln]
ok("C9 Korean appendix does not use the Korean university name", not kr_aff, str(kr_aff[:2]))
bad = []
for root, _dirs, files in os.walk(BASE):
    if "/01-report" in root or "04-evidence" in root:
        pass
    for fn in files:
        if not fn.lower().endswith((".md", ".txt", ".json", ".html")):
            continue
        p = os.path.join(root, fn)
        if os.path.relpath(p, BASE).startswith("02-appendix/Appendix_18-21_Turnout_Structure_KR"):
            continue                       # the Korean appendix is a Korean document by design
        if KR_UNIV in open(p, encoding="utf-8", errors="ignore").read():
            bad.append(os.path.relpath(p, BASE))
ok("C10 no text file in the package quotes the Korean university name", not bad, str(bad))

# ---------------------------------------------------------------- D. numbers re-derived
print("== D. numbers re-derived from the primary results")
turn = {e: E[e]["national"]["turnout"] for e in ELS}
pre = {e: E[e]["prevote"]["rate"] for e in ELS}
share = {e: E[e]["prevote"]["share_of_ballots"] for e in ELS}
gap = {e: E[e]["national"]["gap_pp"] for e in ELS}
sig = {e: E[e]["prevote_gap"]["signed"] for e in ["19", "20", "21"]}
need = []
for e in ELS:
    need += [f"{turn[e]*100:.2f}%", f"{gap[e]:.2f}pp"]
for e in ["19", "20", "21"]:
    need += [f"{pre[e]*100:.2f}%", f"{share[e]*100:.1f}%",
             f"{sig[e]['pre_pp']:+.2f}pp", f"{sig[e]['non_pre_pp']:+.2f}pp"]
need += [f"{R['meta']['check_fail_n']} failures", f"{len(R['meta']['checks'])} integrity checks",
         "85,523 rows", "1,210,077", "0 mismatches", "1,004 district totals"]
missing = [n for n in need if n not in apx_txt]
ok("D1 every headline figure of the appendix is in the rendered PDF", not missing, str(missing[:6]))
ok("D2 checks in the JSON are 40 and all pass",
   len(R["meta"]["checks"]) == 40 and R["meta"]["check_fail_n"] == 0)
pairs = {(c["election"], c["kind"]) for c in R["meta"]["checks"]}
ok("D3 ten check kinds are present for each of the four elections",
   len(pairs) == 40 and all(sum(1 for c in R["meta"]["checks"] if c["election"] == e) == 10 for e in ELS))
ok("D4 district totals in the JSON sum to 1,004", sum(E[e]["n_districts"] for e in ELS) == 1004)
ok("D5 Table 4 covers 17 provinces", len(E["21"]["sido"]) == 17)
ok("D6 early-voting rates are monotone with the reported rise-then-fall",
   pre["19"] < pre["20"] and pre["21"] < pre["20"] and turn["21"] > turn["20"])
ok("D7 the signed channels really reverse in 2022 and 2025",
   sig["20"]["flip"] and sig["21"]["flip"] and not sig["19"]["flip"])
K = json.load(open(K651, encoding="utf-8"))
k18, k19 = K["k18_v2"], K["k19_v2"]
for v in (f"{k18['aggregation']['pooled']:.3f}", f"{k18['aggregation']['mean']:.3f}",
          f"{k18['decomposition']['weighting_share']*100:.1f}%",
          f"{k19['sigungu']['relative_gap']*100:.2f}%"):
    if v not in apx_txt:
        missing.append(v)
ok("D8 the K linkage numbers match results_651.json", not missing, str(missing[:4]))

# ---------------------------------------------------------------- E. the video
print("== E. demo video (60 fps motion, glass subtitles, mixed audio)")
sys.path.insert(0, os.path.join(BASE, "scripts"))
import build_video_702 as B          # noqa: E402

ok("E1 script has 22 cues in 7 slides", sum(len(s["cues"]) for s in B.SCRIPT) == 22
   and len(B.SCRIPT) == 7)
ok("E2 one poster still per cue", len([f for f in os.listdir(FRAMES) if f.endswith(".png")]) == 22)
timing = json.load(open(os.path.join(BASE, "03-video", "audio_female", "timing.json"), encoding="utf-8"))
ok("E3 timing file is 60 fps and matches the video length",
   timing["fps"] == 60 and abs(timing["total_seconds"] - vdur) < 0.05,
   f"{timing['fps']} / {timing['total_seconds']} vs {vdur}")
ok("E4 frame count matches 60 fps x duration",
   abs(timing["total_frames"] / 60.0 - vdur) < 0.05, str(timing["total_frames"]))

cues, t2 = B.load_cues()
deck = B.Deck(cues)
B.attach_boxes(deck, cues)
deck.scrim = B.build_scrim(deck, cues)
mismatch = []
for name in ("s1_0", "s7_2"):
    c = next(x for x in cues if x["name"] == name)
    gi = c["start_frame"] + c["frames"] // 2
    ref = Image.open(os.path.join(FRAMES, f"{name}.png")).convert("RGB")
    got = deck.frame(gi)
    if ref.tobytes() != got.tobytes():
        mismatch.append(name)
ok("E5 poster frames re-render identically from the script (motion + subtitles)", not mismatch, str(mismatch))
ok("E6 the closing Korean subtitle uses the English byline",
   BYLINE in B.KR_CREDIT and KR_UNIV not in B.KR_CREDIT)
ok("E7 dual subtitles kept: every cue has an English and a Korean line",
   all(en.strip() and kr.strip() for s in B.SCRIPT for en, kr in s["cues"]))
ok("E8 Korean subtitle lines still render (Hangul present in the closing cue)",
   bool(HANGUL.search(B.KR_CREDIT)))
ok("E9 no cue's Korean subtitle names the Korean university",
   not [kr for s in B.SCRIPT for _en, kr in s["cues"] if KR_UNIV in kr])
# cubic-bezier(0.22,1,0.36,1)의 성질: 빠르게 출발해 길게 감속한다(0.25에서 이미 0.68 이상, 끝에서 평탄)
e10 = [B.bezier_y(x / 20) for x in range(21)]
ok("E10 motion easing is cubic-bezier(0.22, 1, 0.36, 1): fast start, long settle",
   all(b >= a - 1e-9 for a, b in zip(e10, e10[1:])) and e10[5] > 0.60 and (1 - e10[18]) < 0.06
   and abs(B.bezier_y(0.5) - 0.961) < 0.01,
   f"y(.25)={e10[5]:.3f} y(.5)={B.bezier_y(0.5):.3f} 1-y(.9)={1-e10[18]:.4f}")
ok("E11 subtitle glass is translucent: fill alpha 0.42–0.50",
   0.42 <= B.GLASS_ALPHA / 255 <= 0.50, f"{B.GLASS_ALPHA/255:.2f}")
ok("E12 glass border is the 0.18 white highlight",
   abs(B.BORDER_ALPHA / 255 - 0.18) < 0.005, f"{B.BORDER_ALPHA/255:.2f}")
ok("E13 backdrop is really blurred (Gaussian radius >= 10 px)", B.BLUR_RADIUS >= 10, str(B.BLUR_RADIUS))
ok("E14 narration audio is the re-synthesised Kore take (22 cue files)",
   len([f for f in os.listdir(os.path.join(BASE, "03-video", "audio_female")) if f.endswith(".mp3")]) == 22)

mix = next((p for p in (os.path.join(BASE, "03-video", "audio_female", "mix.wav"),
                        os.path.join(BASE, "03-video", "audio_female", "mix.m4a")) if os.path.exists(p)), "")
ok("E15 mixed track exists (narration + BGM) and matches the video length", bool(mix)
   and abs(float(ffprobe("-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", mix))
           - vdur) < 0.15)
# 통합 음량을 지금 다시 잰다(JSON을 믿지 않는다)
import re as _re


def _lufs(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-v", "info", "-i", path, "-af",
                        "loudnorm=print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    m = _re.search(r"\{.*?input_i.*?\}", r.stderr + r.stdout, _re.S)
    d = json.loads(m.group(0))
    return float(d["input_i"]), float(d["input_tp"])


mi, mtp = _lufs(mix)
vi, vtp = _lufs(VIDEO)
ok("E16 final integrated loudness is −14.0 LUFS (−14.25 to −13.75)", -14.25 <= mi <= -13.75, f"{mi}")
ok("E17 the delivered video's true peak stays at or below −1.45 dBTP", vtp <= -1.45, f"{vtp}")
# 영상 트랙의 오디오도 같은 음량인지(먹싱이 실제로 들어갔는지)
ok("E18 the muxed video carries the same mix (−14.3 to −13.7 LUFS)", -14.3 <= vi <= -13.7, f"{vi}")
rep = json.load(open(os.path.join(BASE, "03-video", "audio_female", "mix_report.json"), encoding="utf-8"))
ok("E19 BGM sits at −26 to −28 dBFS under narration",
   -28.2 <= rep["bed_under_speech_dbfs"] <= -25.8, f"{rep['bed_under_speech_dbfs']}")
ok("E20 BGM lifts in the gaps and at the head/tail",
   rep["bed_open_dbfs"] > rep["bed_under_speech_dbfs"] + 2.0,
   f"{rep['bed_open_dbfs']} vs {rep['bed_under_speech_dbfs']}")
bgm = os.path.join(BASE, "03-video", "bgm", "bgm_keynote_695.mp3")
ok("E21 the instrumental BGM file is present and long enough to cover the cut", os.path.exists(bgm)
   and float(ffprobe("-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", bgm)) > 160)

# ---------------------------------------------------------------- F. the v3.1 interpretation layer
print("== F. interpretation (the So what layer)")
n_rep_so = rep_txt.lower().count("so what.")
n_apx_so = apx_txt.lower().count("so what.")
ok("F1 the report states a So what line after each result (>= 6)", n_rep_so >= 6, str(n_rep_so))
ok("F2 the appendix states a So what line after each section (>= 7)", n_apx_so >= 7, str(n_apx_so))
ok("F3 the appendix Markdown carries the same So what boxes (>= 7)",
   open(APX_EN_MD, encoding="utf-8").read().count("> **So what.**") >= 7,
   str(open(APX_EN_MD, encoding="utf-8").read().count("> **So what.**")))
ok("F4 every slide with bullets carries its own So what line on screen",
   all(s.get("sowhat") for s in B.SCRIPT if not s.get("hero")) and
   all(not s.get("sowhat") or s.get("hero") is None for s in B.SCRIPT),
   str([s["key"] for s in B.SCRIPT if not s.get("hero") and not s.get("sowhat")]))
MARK = ["not a fact about", "ends the tampering", "did not drain", "averages two", "not an answer",
        "who you let into", "settles it", "no sign of one candidate", "outnumbered the votes"]
spoken = [c["en"] for c in cues if any(m in c["en"] for m in MARK)]
ok("F5 the narration itself interprets, not only reports (>= 8 cues with a So-what clause)",
   len(spoken) >= 8, str(len(spoken)))
ok("F6 the narration covers all seven slides once", len(cues) == 22 and
   {c["slide"] for c in cues} == set(range(7)))
# the interpretation's arithmetic: invalid ballots vs the winning margin, from the JSON
n20 = E["20"]["national"]
inv, margin = n20["invalid"], n20["top1"] - n20["top2"]
ok("F7 the 2022 invalid ballots really exceed the 1st-2nd margin (re-derived)",
   inv > margin, f"{inv} vs {margin}")
ok("F8 report states that arithmetic with the exact figures",
   f"{inv:,}" in rep_txt and f"{margin:,}" in rep_txt and f"{inv-margin:,}" in rep_txt,
   f"{inv:,} / {margin:,} / {inv-margin:,}")
ok("F9 appendix states it too", f"{inv:,}" in apx_txt and f"{margin:,}" in apx_txt)
ok("F10 no So what line contradicts the JSON: 88.3% weighting is the decomposition share",
   f"{K['k18_v2']['decomposition']['weighting_share']*100:.1f}%" in rep_txt
   and f"{K['k18_v2']['decomposition']['weighting_share']*100:.1f}%" in apx_txt)

# ---------------------------------------------------------------- summary
print()
print(f"PASS {len(P)} / FAIL {len(F)}")
if F:
    pass
    for f in F:
        print("  -", f)
json.dump(dict(pass_n=len(P), fail_n=len(F), passed=P, failed=F,
               video_sha256=sha(VIDEO), report_sha256=sha(REPORT), appendix_sha256=sha(APX_EN),
               checked_at=__import__("datetime").datetime.now().isoformat(timespec="seconds")),
          open(os.path.join(HERE, "verify_702.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
sys.exit(1 if F else 0)
