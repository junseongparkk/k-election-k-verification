# Final submission set — 18th–21st Presidential Election Data Analysis Competition

**Entry:** K Is Not a Number Without a Unit — a verified recomputation of Korean presidential election data,
2012–2025
**Theme 1:** ballot-sorter operation and K-value analysis · **Elections covered:** 18th (2012), 19th (2017),
20th (2022), 21st (2025)
**Author:** Junseong Park · B.B.A. in Digital Management, Korea University (Class of 2026) · @junseongparkk
**Prepared:** 2026-12-18 (KST) · individual entry · no external funding

This folder is the set that goes to the entry form. It is self-contained: the report, the appendix, the
video, the data behind them and the check that re-derives every number.

## 1. What is in it

| Path | What it is | What it establishes |
|---|---|---|
| `01-report/Election_Data_Analysis_v3_EN.pdf` | 6-page English technical report, figures A–D | the K result for 2012/2017, the self-audit, the 18th–21st summary |
| `02-appendix/Appendix_18-21_Election_Structure_EN.pdf` | 8-page English appendix, figures 1–4, tables 1–5 | turnout and early-voting structure 2012–2025, and why 2022/2025 have no K |
| `02-appendix/Appendix_18-21_Turnout_Structure_KR.pdf` | the same appendix as produced in Korean (7 pp.) | Korean-language copy of the same analysis |
| `03-video/demo_520_v3_female.mp4` | 2 min 47 s demo — **1920×1080 at 60 fps**, eased motion, English narration, English/Korean dual subtitles in a translucent glass band, ducked instrumental score | the whole result in three minutes, produced from the same files |
| `03-video/narration_script_female.md` | narration, cue timings, both subtitle lines, motion and audio specs | what the video says, word for word |
| `03-video/bgm/bgm_keynote_695.mp3` | the instrumental score (2:47, no vocals) | the bed the voice is mixed over |
| `03-video/audio_female/mix.m4a` · `mix_report.json` | final mix and its measured levels | narration + score at −14.0 LUFS, score −27 dBFS under the voice |
| `02-appendix/data/results_653_appendix.json` | every computed appendix value | the single source of the appendix numbers |
| `02-appendix/tables/*.csv` | t10–t16 | the tables of the appendix as data |
| `02-appendix/figs/*.png` | figures 1–4 at 300 dpi | the appendix figures |
| `01-report/figs/*.png` | figures A–D at 300 dpi | the report figures |
| `scripts/` | appendix builder, figure builder, video builder | reproduces every file above from the primary sources |
| `04-evidence/verify_695.py` | this package's self-check | `PASS`/`FAIL` on every claim above |
| `05-submission/참가신청_입력값_v3.md` | the exact values for the entry form | what is submitted, field by field |

The evidence that the numbers are not typed by hand: `02-appendix/data/results_653_appendix.json` is produced
by `analyze_653_appendix.py` from the four NEC count files and four MOIS population files, and the appendix,
the figures and this check all read that one file. `verify_695.py` re-derives the figure values and asserts
each of them in the rendered PDF text.

## 2. What changed in v3 (this set) against the v2 entry

1. **A 6-page English technical report** written for the organisers, not translated from Korean: the K result,
   the audit of the earlier draft, and the 18th–21st summary in one place.
2. **An English appendix for the 18th–21st elections** (the v3 package had it in Korean only): turnout, early
   voting, provincial structure and the signed channel margins, with four English figures and 40 checks.
3. **A demo video** — female-anchor narration, English on top and Korean below, now rendered at **60 fps** with
   eased zoom/pan (`cubic-bezier(0.22, 1, 0.36, 1)`), a 0.5 s cross-dissolve between slides, a **translucent
dark-glass subtitle band** (fill alpha 0.45, real backdrop blur, 1 px white highlight) and a **minimal tech
   instrumental** side-chain ducked to −27 dBFS under the voice, mixed to −14.0 LUFS / −1.5 dBTP. The
   affiliation appears in English only: `Junseong Park · B.B.A. in Digital Management, Korea University
   (Class of 2026)`.
4. **One affiliation form everywhere** — report, appendix, video cover, closing card, subtitles, metadata,
   README — in English, so no document mixes two spellings of the same institution.

Numbers are unchanged from the audited v2 result; nothing was recomputed differently for this set.

## 3. Self-check

```bash
cd 08-영문완전체-695
python3 04-evidence/verify_695.py        # → PASS/FAIL summary, exit code 0 only without a FAIL
```

`verify_695.py` checks four groups: (A) each deliverable exists with the expected shape (page counts,
1920×1080/25 fps/167.52 s, 20 subtitle frames), (B) the English report and appendix contain no Hangul at all,
(C) the affiliation is the English form in every file and the Korean university name appears nowhere in it,
(D) every headline figure of the appendix — and the K numbers it links back to — is present in the rendered
PDF and consistent with the JSON, and (E) the video's cover and closing frames are re-rendered from the script
and compared byte for byte, so the corrected byline is verified in the picture, not just in the text.

Result of the run recorded with this set: **58 PASS / 0 FAIL** (`04-evidence/verify_695.log`). The video checks
re-measure the delivered file's integrated loudness and true peak, compare the score level under the voice with
the mix report, and re-render two poster frames from the script byte for byte.

## 4. Reproducing this set

```bash
python3 scripts/make_figs_en_695.py        # → 02-appendix/figs (300 dpi)
python3 scripts/build_appendix_en_695.py   # → English appendix PDF + Markdown
python3 scripts/mix_audio_695.py           # → mix.m4a (narration + ducked score, −14 LUFS)
python3 scripts/build_video_695.py --stills                 # → 20 poster frames
python3 scripts/build_video_695.py --segments 0-6           # → 60 fps motion segments
python3 scripts/build_video_695.py --finalize               # → demo video + narration script
python3 04-evidence/verify_695.py          # → the check above
```

Inputs: `../07-완전체-653/` (the v3 working package: English report, Korean appendix, anchor audio) and
`../05-업그레이드-651/01-원문재확인/` (the NEC and MOIS primary files, kept with SHA-256). Both are read only;
nothing in this folder rewrites them.

## 5. Limits carried over

No K for 2022 and 2025 (no candidate-level unclassified column; not estimated). The early-voting results are
province-level associations among 17 units, not individual behaviour and not causal. Absolute gaps are
magnitudes; only the signed channel margins carry direction. See §5 of the appendix and the limitations
section of the report.
