# Final submission set v3.1 — 18th–21st Presidential Election Data Analysis Competition

**Entry:** K Is Not a Number Without a Unit — a verified recomputation of Korean presidential election data,
2012–2025, now with what every result means
**Theme 1:** ballot-sorter operation and K-value analysis · **Elections covered:** 18th (2012), 19th (2017),
20th (2022), 21st (2025)
**Author:** Junseong Park · B.B.A. in Digital Management, Korea University (Class of 2026) · @junseongparkk
**Contact:** 2022390635@korea.ac.kr · github.com/junseongparkk · linkedin.com/in/junseong-park-970b592b3
**Prepared:** 2026-12-18 (KST) · individual entry · no external funding

This folder is the set that goes to the entry form. It is self-contained: the report, the appendix, the
video, the data behind them and the check that re-derives every number.

## 1. What is in it

| Path | What it is | What it establishes |
|---|---|---|
| `01-report/Election_Data_Analysis_v31_EN.pdf` | 6-page English technical report, figures A–D, **six "So what" boxes** | the K result for 2012/2017, the self-audit, the 18th–21st summary — and what each result means |
| `02-appendix/Appendix_18-21_Election_Structure_v31_EN.pdf` | 9-page English appendix, figures 1–4, tables 1–5, **seven "So what" boxes** | turnout and early-voting structure 2012–2025, why 2022/2025 have no K, and the meaning of each table |
| `02-appendix/Appendix_18-21_Turnout_Structure_KR.pdf` | the same appendix as produced in Korean (7 pp.) | Korean-language copy of the same analysis |
| `03-video/demo_520_v31_female.mp4` | 2 min 46 s demo — **1920×1080 at 60 fps**, eased motion, re-recorded English narration that says what each number means, a **"So what" line on every slide**, English/Korean dual subtitles in a translucent glass band, ducked instrumental score | the whole argument in under three minutes, produced from the same files |
| `03-video/narration_script_v31_female.md` | narration, cue timings, both subtitle lines, motion and audio specs | what the video says, word for word |
| `03-video/bgm/bgm_keynote_695.mp3` | the instrumental score (2:47, no vocals) | the bed the voice is mixed over |
| `03-video/audio_female/mix.m4a` · `mix_report.json` | final mix and its measured levels | narration + score at −14.0 LUFS, score −27 dBFS under the voice |
| `02-appendix/data/results_653_appendix.json` | every computed appendix value | the single source of the appendix numbers |
| `02-appendix/tables/*.csv` | t10–t16 | the tables of the appendix as data |
| `02-appendix/figs/*.png` | figures 1–4 at 300 dpi | the appendix figures |
| `01-report/figs/*.png` | figures A–D at 300 dpi | the report figures |
| `scripts/` | report builder, appendix builder, figure builder, video builder, mixer | reproduces every file above from the primary sources |
| `04-evidence/verify_702.py` | this package's self-check | `PASS`/`FAIL` on every claim above |
| `05-submission/참가신청_입력값_v31.md` | the exact values for the entry form | what is submitted, field by field |

The evidence that the numbers are not typed by hand: `02-appendix/data/results_653_appendix.json` is produced
by `analyze_653_appendix.py` from the four NEC count files and four MOIS population files, and the appendix,
the figures and this check all read that one file. `verify_702.py` re-derives the figure values, asserts each
of them in the rendered PDF text, and re-derives the arithmetic inside the interpretation itself.

## 2. What changed in v3.1 (this set) against the v3 set of 695

**No number changed.** Every figure is the one the audited v3 set carries. What changed is that each result is
now followed by what it means — the point the entry was asked to make:

1. **The report** keeps its six pages and gains six shaded **So what** boxes, one after each result: what zero
   mismatches does to the tampering argument; why the published 1.5 and the recomputed 1.394 are not rival
   measurements; why 88.3% weighting makes two published values compatible; why a K built from a handful of
   unclassified ballots cannot be a verdict on one machine; why 2025's record turnout was not carried by early
   voting; why averaging +37.1 pp and −14.4 pp describes neither electorate. It also states one new piece of
   arithmetic from the same files: in 2022 the 307,542 ballots set aside were 60,465 more than the 247,077-vote
   margin between first and second place.
2. **The appendix** gains seven **So what** boxes, one after the ten numbers and one after each results
   section — including the 31.2-point spread of early-voting rates inside 2025, which means "the early
   electorate" is seventeen local habits rather than one behaviour.
3. **The video** was rebuilt from a **rewritten narration**: every cue now says what its number means, the
   anchor re-recorded all 22 cues (`speech`, voice `Kore`), each slide carries a **SO WHAT** line on screen,
   and the cut is 2 min 46 s at 1080p60 with the same translucent glass subtitles and ducked score
   (−14.0 LUFS / −1.9 dBTP).
4. **One affiliation form everywhere**, now with the author's email and LinkedIn on the report cover, the
   appendix cover, the video cover and closing card, the video metadata and this README — in English only, so
   no document mixes two spellings of the same institution.

## 3. Self-check

```bash
cd 09-해석보강-702
python3 04-evidence/verify_702.py       # → PASS/FAIL summary, exit code 0 only without a FAIL
```

`verify_702.py` checks six groups: (A) each deliverable exists with the expected shape (page counts,
1920×1080/60 fps, video length equal to the timed narration, 22 subtitle cues), (B) the English report and
appendix contain no Hangul at all, (C) the affiliation, email and LinkedIn are the English/approved form in
every file and the Korean university name appears nowhere in it, (D) every headline figure of the appendix —
and the K numbers it links back to — is present in the rendered PDF and consistent with the JSON, (E) the
video's poster frames re-render byte for byte from the script, the glass/easing/ducking specs hold, and the
delivered file's loudness and true peak are re-measured, and **(F) the interpretation layer**: that every
result in the report and the appendix carries a "So what" line, that every bullet slide carries one on screen,
that at least eight narration cues interpret rather than report, and that the invalid-ballot-versus-margin
arithmetic re-derives from the JSON.

Result of the run recorded with this set: **73 PASS / 0 FAIL** (`04-evidence/verify_702.log`).

## 4. Reproducing this set

```bash
python3 scripts/make_figs_en_702.py        # → 02-appendix/figs (300 dpi)
python3 scripts/build_appendix_en_702.py   # → English appendix PDF + Markdown
python3 scripts/build_report_en_702.py     # → 6-page English report with the So what boxes
python3 scripts/build_video_702.py --tts   # → 22 narration cues, voice Kore (media-generation speech)
python3 scripts/build_video_702.py --stills                 # → 22 poster frames
python3 scripts/build_video_702.py --segments 0-6           # → 60 fps motion segments
python3 scripts/mix_audio_702.py           # → mix.m4a (narration + ducked score, −14.0 LUFS)
python3 scripts/build_video_702.py --finalize               # → demo video + narration script
python3 04-evidence/verify_702.py          # → the check above
```

Inputs: `../07-완전체-653/` (the v3 working package: primary results JSON, Korean appendix, figures) and
`../05-업그레이드-651/01-원문재확인/` (the NEC and MOIS primary files, kept with SHA-256). Both are read only;
nothing in this folder rewrites them. The 695 set under `../08-영문완전체-695/` is the version this one builds
on and is left untouched.

## 5. Limits carried over

No K for 2022 and 2025 (no candidate-level unclassified column; not estimated). The early-voting results are
province-level associations among 17 units, not individual behaviour and not causal. Absolute gaps are
magnitudes; only the signed channel margins carry direction. The invalid-ballot rise is recorded, and one
comparison is stated (2022 invalid ballots exceeded the 1st–2nd margin), but its cause is not asserted.
