# K Is Not a Number Without a Unit

### Recomputing, reconciling and auditing the 18th–19th presidential election ballot-sorter archives

**Entry for the 18th–21st Presidential Election Data Analysis Competition** (Electoral Insights Hub / OhMyCode LLC, 2026)
**Topic 1**: ballot-sorter operation and K-value analysis · **Elections covered:** 18th (2012), 19th (2017); the 20th and 21st archives were checked for whether the metric exists at all
**Author:** Junseong Park (박준성), individual entry · junseongparkcom@gmail.com · github.com/junseongparkk · linkedin.com/in/junseong-park-970b592b3 · Korean title: 「K는 단위 없이는 숫자가 아니다 — 18·19대 대선 투표지분류기 아카이브 재계산, 공식 원자료 대조와 통계 감사」

![The same ballots under different aggregation rules](package/05-업그레이드-651/03-분석/figs/f5_집계방식.png)

---

## Final submission set (v3.1, 17 December 2026)

The submission is made from one self-contained folder, [`package/09-final-702/`](package/09-final-702/). It
keeps every number of the audited v3 set and adds **what each number means** (the interpretation layer asked
for in review) in the report, the appendix and the video:

| Deliverable | Link | What it adds |
|---|---|---|
| English technical report (6 pp.) | [PDF](package/09-final-702/01-report/Election_Data_Analysis_v31_EN.pdf) | six "So what" boxes: zero mismatches ends the tampering argument, 1.394 vs 1.481 is a choice of unit, 88.3% weighting makes both compatible, unit-level K cannot judge a machine, 2025's turnout was not carried by early voting, averaging +37.1/−14.4 describes neither electorate |
| English appendix, 18th–21st elections (9 pp.) | [PDF](package/09-final-702/02-appendix/Appendix_18-21_Election_Structure_v31_EN.pdf) · [Markdown](package/09-final-702/02-appendix/Appendix_18-21_Election_Structure_v31_EN.md) | seven "So what" boxes after the ten numbers and each results section, incl. the 31.2-point provincial spread that makes "the early electorate" seventeen local habits |
| Demo video (2 min 46 s, 1080p60) | [MP4](https://junseongparkk.github.io/k-election-k-verification/video/demo_520_v31_female.mp4) · [script](package/09-final-702/03-video/narration_script_v31_female.md) | narration rewritten so every cue says what its number means (22 cues re-recorded, voice Kore), a **SO WHAT** line on every slide, same glass subtitles and ducked score at −14.0 LUFS |
| Submission set guide | [README](package/09-final-702/00-README.md) | what each file establishes, and how to rebuild it |
| Self-check | [verify_702.py](package/09-final-702/04-evidence/verify_702.py) | **73 PASS / 0 FAIL**: the v3 checks plus a check that the interpretation is present everywhere and that its arithmetic re-derives from the JSON |

One number new to this version, from the same four files: in 2022 the count set aside **307,542 ballots,
60,465 more than the 247,077-vote margin** between first and second place.

```bash
cd package/09-final-702
python3 scripts/build_report_en_702.py && python3 scripts/build_appendix_en_702.py
python3 scripts/build_video_702.py --tts && python3 scripts/mix_audio_702.py
python3 scripts/build_video_702.py --segments 0-6 && python3 scripts/build_video_702.py --finalize
python3 04-evidence/verify_702.py
```

## Previous set (v3, 17 December 2026)

The v3 set is kept as delivered, in [`package/08-final-695/`](package/08-final-695/); it adds three things to
the audited v2 package below and changes no number in it:

| Deliverable | Link | What it adds |
|---|---|---|
| English technical report (6 pp.) | [PDF](package/08-final-695/01-report/Election_Data_Analysis_v3_EN.pdf) | the K result, the self-audit and the 18th–21st summary in one English document |
| English appendix, 18th–21st elections (8 pp.) | [PDF](package/08-final-695/02-appendix/Appendix_18-21_Election_Structure_EN.pdf) · [Markdown](package/08-final-695/02-appendix/Appendix_18-21_Election_Structure_EN.md) | turnout, early voting, provincial structure and the signed channel margins 2012–2025 |
| Korean appendix (7 pp.) | [PDF](package/08-final-695/02-appendix/Appendix_18-21_Turnout_Structure_KR.pdf) | the same analysis as produced in Korean |
| Demo video (2 min 47 s, 1080p60) | [MP4](https://junseongparkk.github.io/k-election-k-verification/video/demo_520_v3_female.mp4) · [script](package/08-final-695/03-video/narration_script_female.md) | 60 fps with eased zoom/cross-dissolve, English subtitles above Korean in a translucent glass band, a ducked instrumental score mixed to −14.0 LUFS, one affiliation form |
| Submission set guide | [README](package/08-final-695/00-README.md) | what each file establishes, and how to rebuild it |
| Self-check | [verify_695.py](package/08-final-695/04-evidence/verify_695.py) | **58 PASS / 0 FAIL**: re-derives the appendix figures, re-renders video frames, re-measures the delivered loudness/true peak and asserts the affiliation |

Reproducing the appendix and the video from the primary files:

```bash
cd package/08-final-695
python3 scripts/make_figs_en_695.py && python3 scripts/build_appendix_en_695.py
python3 scripts/mix_audio_695.py
python3 scripts/build_video_695.py --segments 0-6 && python3 scripts/build_video_695.py --finalize
python3 04-evidence/verify_695.py
```

---

## What this entry does

The 2017 Project Boo explainer reports the 18th-election K value as **1.5**, and the number has since been quoted as a single value. This entry does not repeat that reading. It rebuilds K from the four raw counts in the published archives, checks the arithmetic against the National Election Commission's own open-portal result files, and asks the question the headline number hides:

> **Which K?** The same ballots give **1.394** if you pool them, **1.481** if you average the 251 districts, and **1.467** if you take the median (random-effects summary 1.467 [1.441–1.493]). The 0.087 gap has a paired-bootstrap 95% interval of [0.034, 0.141], which excludes zero. **88.3% of that gap is weighting** (−0.0768 [0.0565, 0.0977]), because K is higher in districts with fewer unclassified Moon ballots, and the rest is ratio-of-sums (−0.0102, interval includes zero).

Seven findings, each traceable to a published record:

| # | Finding | Where it comes from |
|---|---|---|
| 1 | Every published district K **reproduces** from its four component counts (max abs. difference **2.2e-16**, 251/251). The archive's result files are **row-for-row identical to NEC's official open-portal XLSX files** for all four elections: 85,523 rows, 1,210,077 numeric cells, **0 mismatches**. | archive `data.csv`/`results.csv`, NEC XLSX ×4 |
| 2 | K is **aggregation-dependent**: pooled **1.394** [1.334–1.455] vs. district mean **1.481** [1.456–1.507]; median 1.467; random-effects 1.467 [1.441–1.493], 95% prediction interval [1.129, 1.905]. | same, 5,000 bootstrap resamples (seed 20261217) |
| 3 | **The 19th election repeats the aggregation gap**: district mean − pooled = **+6.08%** (250 districts) vs. the 18th's **+6.24%**; at valid counting-unit level +13.7%. | `k19_data.csv` |
| 4 | **Direction, stated precisely**: under the same numerator convention (conservative/liberal), log-K rises with the conservative candidate's district share in both elections: 18th **+0.295**, 19th **+0.238**, difference p = 0.36. This is a **between-province** association (r = 0.676, p = 0.003); **within** provinces the slope is −0.036 (p = 0.86) in the 18th and −0.725 (p < 1e-8) in the 19th. It is not a within-district rule and not a cause. | `k18_data.csv`, `k19_data.csv` |
| 5 | At counting-unit scale K is mostly **noise**: 82% of the 13,949 units in the 19th election have fewer than 30 unclassified Moon ballots (median 17). Corrected dispersion ratio (observed SD ÷ √mean predicted variance): 19th smallest deciles 0.99, 1.13, 1.04 — indistinguishable from Poisson; 18th districts 1.41–4.14× (I² = 92.6%). | `k19_data.csv`, `k18_data.csv` |
| 6 | The series **stops at the 19th election**. The 20th and 21st archives publish per-candidate classified / re-check / final columns but **no per-candidate unclassified column** (0 / 0), so K cannot be computed for them. | `k20`/`k21` digitization CSVs |
| 7 | **The electorate denominator checks out too**: official electors are 79.54% → 82.13% → 85.61% → 86.76% of the Ministry of the Interior's resident-registration population across the four elections; in **501/501 matched districts** electors < population, and district elector sums equal the official counts exactly. | MOIS resident population ×4 |

The definitional trap, stated plainly: K = (unclassified A / unclassified B) ÷ (classified A / classified B). The official guide puts the **winner** in the numerator: 18th Park/Moon → **1.394** pooled; 19th Moon/Hong → **0.627** pooled, which is **1.595** with Hong in the numerator (a factor of 2.54). No cross-election comparison is meaningful unless the convention is written down.

## What changed in this version (v1 → v2 audit)

This repository holds the second version. The first-pass v1 package was audited before v2; its data, code and results are unchanged, while internal working notes were edited for this public copy. v2 adds the official-source cross-checks and corrects five v1 statements, qualifies three more and documents one.

| # | v1 statement | v2 finding | Type |
|---|---|---|---|
| 1 | 19th unit K<1 = 86.7% (11,562 / 13,333) | the numerator included 76 zero-K excluded units. Valid basis: **11,486/13,333 = 86.15%**; all 13,949 units: 11,562 = **82.88%** | corrected |
| 2 | "616 units with a zero cell" | 616 = **588 zero-cell + 28 missing** | corrected |
| 3 | dispersion ratio used the *median* predicted SE | expected variance is the mean σ²: √mean(σ²). 19th small deciles 1.15/1.20/1.15 → **0.99/1.13/1.04**; 18th 1.50–4.92 → **1.41–4.14** | corrected |
| 4 | inverse-variance fixed effect 1.4287 quoted as a summary | with I² = 92.6% a fixed effect is not a summary: **random effects 1.4667 [1.441, 1.493]**, prediction interval [1.129, 1.905] | corrected |
| 5 | 19th pooled 0.6270 vs. mean 0.7059 | pooled was all 13,949 units, mean was the 13,333 valid units. Same-sample pooled = **0.6209**, gap 0.0850 [0.0772, 0.0927] | corrected |
| 6 | "K rises with the conservative share" | true as a cross-district association, but it is **between-province**; within-province slopes −0.036 / −0.725 | qualified |
| 7 | 19th slope −0.238 | that is with Moon in the numerator; aligned to the 18th convention it is **+0.238** (p = 3.3e-6) | qualified |
| 8 | "1.5 is close to the district-level summary" | 1.5 is the 56.6th percentile: inside the mean CI, outside the median and pooled CIs | qualified |

All other v1 numbers reproduce exactly from the raw CSVs (v1's own `verify_520.py` re-run: 75 PASS / 0 FAIL).

## Verification method

1. **Every figure from four counts.** K is never taken from the `K` column; it is computed from `미분류_박근혜`, `미분류_문재인`, `분류_박근혜`, `분류_문재인`, then compared with the published column.
2. **Against the NEC's own files, row by row.** The archive result CSVs are compared field by field with NEC's official open-portal XLSX for all four elections: **85,523 rows, 1,210,077 numeric cells, 0 mismatches** (21st: merged province/district cells filled forward).
3. **Against a second official source.** MOIS monthly resident-registration population (2012-11, 2017-04, 2022-02, 2025-05): 18th districts 251/251 and 19th 250/250 matched; electors < population everywhere; elector sums equal the official counts.
4. **Identities first.** Seven arithmetic identities (sorter = classified + unclassified; total = sorter + hand count; unclassified = candidates + invalid; …) checked per district; zero failures.
5. **Hierarchy, not sums.** The 19th-election file is reassembled by row type before any total is quoted: a naive sum gives 227,512,699 ballots (6.99× the national figure); rebuilt, district totals plus Sejong equal the national row exactly, and the 2,159-ballot residual between the top-down and bottom-up hierarchies is localised to Bonghwa-gun.
6. **Absences reported as absences.** 616 units (588 zero-cell + 28 missing) are excluded and counted, not imputed; a Haldane +0.5 sensitivity moves the pooled K by +0.008; the 0.80% of 19th-election ballots missing from the archive's national row is stated, not filled.
7. **Self-check.** `verify_651_upgrade.py` re-reads the raw CSVs and official XLSX files and recomputes the v1 core numbers, the v2 statistics, the figures' DPI and the report's numbers: **88 PASS / 0 FAIL** on this public copy.

## Repository layout

```
README.md                                  this file
package/                                   the complete audited package (source of truth)
  00-README.md                             package guide (Korean)
  00-문서/                                  one-page summary
  01-검증/                                  eligibility, rules and duplicate checks; official page captures (R1–R8)
  02-기획/                                  analysis strategy, fact table, honest limitations
  03-분석/                                  v1 analysis
    raw/                                    the eight published archive files (CSV), fetch manifest
    data/  tables/  figs/  scripts/         derived panels, tables t1–t8, figures f1–f6, code
  03-출품/                                  v1 submission assets: the repository tree and the dashboard
    repo/                                   v1 repository layout (README, analysis/, data/, figures/, tables/, dashboard/, entry/)
    dashboard/index.html                    v1 interactive dashboard (GitHub Pages ready)
  04-제출/                                  pre-submission checklist and submission record
  05-업그레이드-651/                        **v2 (the version submitted)**
    01-원문재확인/                           live guide/competition captures; NEC official XLSX ×4; MOIS XLSX ×4; SHA-256 manifest
    02-감사/                                v1 snapshot (110 files, SHA-256), v1 audit result and correction table
    03-분석/                                v2 analysis
      scripts/analyze_651.py                official-source cross-check + new statistics → results_651.json, tables t1–t9
      scripts/make_figs_651.py              nine figures at 300 dpi
      scripts/build_report_651.py           the Korean report PDF (14 pp.)
      data/results_651.json                 the single source of every v2 number
      tables/  figs/                        t1–t9, f1–f9
    04-보고서/651_분석보고서.pdf              the report
    05-출품/                                README_v2, entry-form values (Korean + English), scoring-criteria crosswalk
    06-증빙/                                verify_651_upgrade.py, its JSON/log output, SHA-256 sums, verification summary
  06-증빙/                                  v1 verification output
  08-final-695/                             **the v3 set** — English report, English and Korean appendix,
                                            demo video, data, scripts and verify_695.py
  09-final-702/                             **the final set (v3.1)**: English report with interpretation boxes, English and
                                            Korean appendix, demo video, data, scripts and verify_702.py
```

Machine-readable starting points: `package/05-업그레이드-651/03-분석/data/results_651.json` (all v2 numbers), `package/05-업그레이드-651/03-분석/tables/` (t1–t9), `package/05-업그레이드-651/04-보고서/651_분석보고서.pdf` (report), `package/03-출품/dashboard/index.html` (dashboard).

## Reproduce

```bash
python3 -m pip install pandas numpy scipy matplotlib openpyxl reportlab pillow pymupdf
cd package/05-업그레이드-651
python3 03-분석/scripts/analyze_651.py        # → 03-분석/data/results_651.json, 03-분석/tables/*.csv
python3 03-분석/scripts/make_figs_651.py      # → 03-분석/figs/f1–f9.png (300 dpi)
python3 03-분석/scripts/build_report_651.py   # → 04-보고서/651_분석보고서.pdf
python3 06-증빙/verify_651_upgrade.py         # → verify output; exits 0 only if everything reconciles
```

The archive CSVs are the competition's published files (`03-분석/raw/manifest_fetch.json`); the NEC and MOIS official XLSX files are stored with their SHA-256 in `01-원문재확인/교차검증-원문-매니페스트.json`, so the whole chain can be re-run without network access. The output is deterministic; the only random step (bootstrap) is seeded (20261217).

### About this public copy

`package/` is the submitted package as it stood on 17 December 2026, with internal working notes, agent references and personal contact details removed for publication. The data, analysis code, figures and official source captures are unchanged. The author's contact e-mail is listed at the top of this README and was supplied through the entry form.

The v1 audit snapshot (`package/05-업그레이드-651/02-감사/v1_SHA256SUMS.txt`) keeps the original hashes. `verify_651_upgrade.py` re-checks every v1 file except the working notes and scripts that were edited for this public copy, and reports **88 PASS / 0 FAIL** (`package/05-업그레이드-651/06-증빙/verify_651_upgrade.log`). Checks that depend on private working records are not part of the public package. The v1 self-check reports **75 PASS / 0 FAIL** on this copy.

## AI use

AI tools were used for coding, computation and drafting, as the rules allow (rule 3.7). No figure in this repository was produced by an AI: every number is computed by `analyze_651.py` from the CSV/XLSX files listed in the manifests, and `verify_651_upgrade.py` recomputes them from the same files. The archive's own data-exploration agent was not used, because its output is not a source under rule 3.7.

## Limitations

* Poisson standard errors ignore design effects and clustering; they describe the *scale* of noise at small denominators and serve as weights for the random-effects model, not as a full sampling model.
* Bootstrap resamples districts/units as exchangeable units (no stratification); 18th 5,000 reps, 19th districts 5,000, 19th units 2,000; seed 20261217.
* The between/within comparison rests on 17 provinces; some have ~5 districts. Within-province slopes are descriptive (a Simpson-type reversal), not causal.
* The 18th-election K universe is 95.97% of ballots; 1,237,337 hand-counted ballots are outside K, and their unclassified direction is unknown.
* The 19th archive's national row is 99.20% of NEC's official count (262,874 ballots, 0.80%, absent); the reason is not identified. Its unit panel covers election-day precincts only (65.78% of the national vote); the district panel has 250 districts.
* The 2017 Project Boo post could not be reached on 2026-12-17; the "1.5" reading is quoted from the official competition page and the post's own procedure was not re-checked.
* The MOIS comparison is against total resident-registration population (all ages), not the 19+ electorate; the ratio is descriptive.
* Column semantics for the 20th/21st files rely on the provider's report; they are not used to compute K.
* No comparison with the original tally-sheet scans was made; the objects of verification are the tabular archives and the NEC/MOIS official files.

## License

MIT — see [`LICENSE`](LICENSE). The license covers the author's analysis code, figures and written text in this repository. Official source captures and raw data files from NEC, MOIS and the published archives are public records of their original publishers and are included as source evidence, not relicensed here.

## Sources

* 18th archive: https://storage.googleapis.com/k18-archive/index.html (`data.csv`, `results/results.csv`)
* 19th archive: https://storage.googleapis.com/k19-archive/index.html (`data.csv`, `results/results.csv`)
* 20th archive: https://storage.googleapis.com/k20-tally-archive/index.html (`results/digitization.csv`, `results/results.csv`)
* 21st archive: https://storage.googleapis.com/k21-tally-archive/index.html (`results/digitization.csv`, `results/results.csv`)
* NEC official election results (XLSX, 18th–21st): http://data.nec.go.kr/open-data/file.do?dataId=8
* MOIS resident-registration population (monthly, by district): https://jumin.mois.go.kr/statMonth.do
* Participant guide (official rules, approved 2026-11-03): https://app.ohmycodellc.com/en/competition/guide
* Competition page: https://app.ohmycodellc.com/kr/competition

---

## 한국어 요약

2017년 글은 18대 K를 "1.5"라고 적었고, 그 뒤로 이 값은 하나의 숫자처럼 인용돼 왔다. 이 출품은 그 해석을 옮기지 않고, 공개 아카이브의 네 카운트에서 K를 다시 계산해 **같은 표가 여러 개의 K를 낸다**는 것을 보인다 — 전국 합산 **1.394**, 251개 구 평균 **1.481**, 중앙값 **1.467**, 랜덤효과 요약 **1.467 [1.441–1.493]**. 평균과 합산의 차 0.087의 짝지은 부트스트랩 95% 구간은 [0.034, 0.141]로 0을 포함하지 않고, 그 차의 **88.3%는 가중**에서 온다: 미분류 문재인 표가 적은(작은) 구에서 K가 크고(ρ = −0.479), 표 수로 가중하면 그 비중이 줄어든다. 같은 집계 의존성은 19대 구·시군에서도 **+6.08%**(18대 +6.24%)로 반복된다.

방향은 더 좁게 쓴다. 두 대선을 같은 분자 규칙(보수/진보)으로 맞추면 log K의 기울기는 18대 +0.295, 19대 +0.238로 같지만(차이 p = 0.36), 이는 **시도 간** 상관(r = 0.676, p = 0.003)이고 시도 안에서는 18대 −0.036(p = 0.86)·19대 −0.725(p < 1e-8)로 사라지거나 뒤집힌다. 인과나 개별 구의 규칙으로 읽지 않는다.

19대 개표단위 13,949개의 82%는 미분류 문재인 표가 30표 미만이어서 단위 K는 사실상 포아송 잡음이다(보정 분산비 0.99·1.13·1.04). 18대 구 K는 포아송 기대의 1.41–4.14배로 실제 이질성이 있다(I² = 92.6%). 20·21대 판독값에는 후보별 미분류 열이 없어 K를 만들 수 없다.

검증은 다섯 겹이다. ① K를 구성요소에서 재계산(공개 K열과 최대 2.2e-16) ② 아카이브 결과 CSV를 **선관위 공식 개표 XLSX 4종**과 행·필드 전수 대조 — **85,523행, 1,210,077 숫자 셀, 불일치 0** ③ 18대 구 합계를 선관위 공식 파일과 5개 필드 대조(251/251) ④ **행정안전부 주민등록인구** 4개월·501개 구 대조(선거인수<인구 501/501, 선거인수 합계 공식값과 정확히 일치) ⑤ 19대 CSV를 행구분으로 재조립해 잔차 2,159표를 봉화군으로 특정. 모든 수치는 `results_651.json` 하나에서 나오고, `verify_651_upgrade.py`가 원자료에서 다시 계산해 대조한다.

**v1에서 고친 것**: ① 19대 단위 K<1 86.7% → 유효 13,333 기준 **86.15%** ② 제외 616 = 0셀 588 + 결측 28 ③ 분산비 분모를 중앙 SE → √기대분산 ④ 고정효과 1.4287 → 랜덤효과 1.4667 ⑤ 19대 합산의 분모 혼용(유효 기준 0.6209). 보완: 방향의 시도 간/내 층위, 19대 기울기 부호 정렬(+0.238), 1.5의 위치(56.6백분위), K<1 분모 명시.

**AI 사용**: 분석·코딩·문장 초안에 AI를 사용했다(가이드 3.7 허용). 제출물의 어떤 수치도 AI가 산출한 것이 아니며, 전부 원자료 CSV·공식 XLSX에서 `analyze_651.py`로 계산하고 `verify_651_upgrade.py`가 같은 원자료에서 다시 계산해 대조한다.
