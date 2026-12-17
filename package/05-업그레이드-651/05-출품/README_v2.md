# K Is Not a Number Without a Unit — v2
### Recomputing, reconciling and auditing the 18th–19th presidential election ballot-sorter archives

**Entry for the 18th–21st Presidential Election Data Analysis Competition** (Electoral Insights Hub / OhMyCode LLC)
Topic 1 — ballot-sorter operation and K-value analysis · Elections covered: 18th (2012), 19th (2017); 20th and 21st checked for whether the metric exists at all

> **v2 (2026-12-17).** This version keeps v1 (520호) intact and adds: a row-level cross-check against the National Election Commission's own official result files for all four elections (85,523 rows, 1,210,077 numeric cells, **0 mismatches**); a second official-source check against the Ministry of the Interior's resident-registration population (4 months, 501 districts); a random-effects summary and prediction interval; an exact decomposition of the aggregation gap; a between-province vs within-province test; the 19th-election replication of the aggregation gap; and corrections to five v1 statements (see "What changed in v2").

---

## What this entry does

The 2017 Project Boo explainer reports the 18th-election K value as **1.5**. This entry does not repeat that reading — it rebuilds K from the four raw counts in the published archives, checks the arithmetic against the National Election Commission's official records, and asks the question the headline number hides:

> **Which K?** The same ballots give **1.394** if you pool them, **1.481** if you average the 251 districts, and **1.467** if you take the median (or a random-effects summary: 1.467 [1.441–1.493]). The 0.087 gap has a paired-bootstrap 95% interval of [0.034, 0.141], which excludes zero. **88% of that gap is weighting** (−0.0768 [0.0565, 0.0977]) — small districts have higher K — and the rest is ratio-of-sums (0.0102 [−0.039, 0.061], includes zero).

Seven findings, each traceable to a published record:

| # | Finding | Where it comes from |
|---|---|---|
| 1 | Every published district K **reproduces** from its four component counts (max abs. difference **2.2e-16**, 251/251). The archive's result files are **row-for-row identical to NEC's official open-portal XLSX files** for all four elections: 85,523 rows, 1,210,077 numeric cells, 0 mismatches. | `data.csv`, NEC official XLSX ×4 |
| 2 | K is **aggregation-dependent**: pooled **1.394** [1.334–1.455] vs. district mean **1.481** [1.456–1.507]; median 1.467 [1.443–1.497]; random-effects 1.467 [1.441–1.493], 95% prediction interval [1.129, 1.905]. A decomposition puts **88.3%** of the 0.087 gap on weighting (K is higher in districts with fewer unclassified Moon ballots, ρ = −0.479) and 11.7% on ratio-of-sums. | same, 5,000 bootstrap resamples |
| 3 | **The 19th election repeats the aggregation gap**: district mean − pooled = **+6.08%** [0.021, 0.056] (250 districts) vs. the 18th's **+6.24%**; at valid counting-unit level it is +13.7%. | `k19_data.csv` |
| 4 | **Direction, stated precisely**: with the same numerator convention (conservative/liberal), log-K rises with the conservative candidate's district share in both elections — 18th **+0.295**, 19th **+0.238**, difference p = 0.36. But this is a **between-province** association (r = 0.676, p = 0.003); **within** provinces the slope is −0.036 (p = 0.86) in the 18th and −0.725 (p < 1e-8) in the 19th. It is not a within-district rule and not a cause. | `k18_data.csv`, `k19_data.csv` |
| 5 | At counting-unit scale K is mostly **noise**: 82% of the 13,949 units in the 19th election have fewer than 30 unclassified Moon ballots (median 17). Corrected dispersion ratio (observed SD ÷ √mean predicted variance): 19th smallest deciles 0.99, 1.13, 1.04 — **indistinguishable from Poisson**; 18th districts 1.41–4.14× (all deciles p ≤ 0.002), i.e. real heterogeneity beyond noise (I² = 92.6%). | `k19_data.csv`, `k18_data.csv` |
| 6 | The series **stops at the 19th election**. The 20th and 21st archives publish per-candidate classified / re-check / final columns but **no per-candidate unclassified column** (0 / 0), so K cannot be computed for them. | `k20/k21 digitization.csv` |
| 7 | **The electorate denominator checks out too**: official electors are 79.54% → 82.13% → 85.61% → 86.76% of the Ministry of the Interior's resident-registration population across the four elections; in **501/501 matched districts** (18th 251, 19th 250) electors < population and elector sums equal the official counts exactly. | MOIS resident population ×4 |

Definitional trap, stated plainly: K = (unclassified A / unclassified B) ÷ (classified A / classified B). The official guide puts the **winner** in the numerator: 18th Park/Moon → **1.394** pooled; 19th Moon/Hong → **0.627** pooled, which is **1.595** with Hong in the numerator (a factor of 2.54). No cross-election comparison is meaningful unless the convention is written down.

Two reconciliation results that make the numbers usable:

* **251/251 districts** of the 18th archive match the NEC result file on electors, turnout, Park, Moon and invalid ballots, with **zero** mismatches and identical national totals (30,721,459). The K universe is 95.97% of those ballots (29,484,122 through the sorter; 1,237,337 hand-counted).
* The 19th CSV is **not summable as-is**: row types overlap and summary rows repeat, so a naive sum gives **227,512,699** ballots — 6.99× the national figure. Rebuilt as a hierarchy, district totals plus Sejong equal the national row exactly (32,545,034), while the bottom-up sum is **2,159 ballots higher**, entirely in Bonghwa-gun. That national row is 99.20% of NEC's official 32,807,908 (262,874 ballots, 0.80%, absent). Excluded units: 616 = 588 with a zero cell + 28 with a missing count; a Haldane +0.5 sensitivity changes the pooled K by only +0.008 (0.6286).

## What changed in v2 (v1 → v2 audit)

| # | v1 statement | v2 finding | Type |
|---|---|---|---|
| 1 | 19th unit K<1 = 86.7% (11,562 / 13,333) | numerator included 76 zero-K excluded units. Valid basis: **11,486/13,333 = 86.15%** (K=1 8, K>1 1,839); all 13,949 basis: 11,562 = **82.88%** | corrected |
| 2 | "616 units with a zero cell" | 616 = **588 zero-cell + 28 missing** (zero u_hong 512, u_moon 81, c_hong 15 with overlaps) | corrected |
| 3 | dispersion ratio used the *median* predicted SE | expected variance is the mean σ²: use √mean(σ²). 19th small deciles 1.15/1.20/1.15 → **0.99/1.13/1.04**; 18th 1.50–4.92 → **1.41–4.14**. Conclusion strengthened | corrected |
| 4 | inverse-variance fixed effect 1.4287 quoted as a summary | with I² = 92.6% a fixed effect is not a summary: **random effects 1.4667 [1.441, 1.493]**, prediction interval [1.129, 1.905] | corrected |
| 5 | 19th pooled 0.6270 vs mean 0.7059 | pooled was all 13,949 units, mean was the 13,333 valid units. Same-sample pooled = **0.6209**, gap 0.0850 [0.0772, 0.0927] (+13.7%); all-unit basis +12.6% | corrected |
| 6 | "K rises with the conservative share" | true as a cross-district association, but it is **between-province** (r = 0.676); within-province slope −0.036 (p = 0.86) / 19th −0.725 (p < 1e-8) | qualified |
| 7 | 19th slope −0.238 | that is with Moon in the numerator. Aligned to the 18th convention (Hong/Moon): **+0.238** (p = 3.3e-6); difference from 18th p = 0.36 | qualified |
| 8 | "1.5 is close to the district-level summary" | 1.5 is the 56.6th percentile; inside the mean CI [1.456, 1.507] but outside the median CI [1.443, 1.497] and pooled CI [1.334, 1.455] | qualified |

All other v1 numbers reproduce exactly from the raw CSVs (v1's own `verify_520.py` re-run: 77 PASS / 0 FAIL).

## Why this matters (without evaluating anyone)

K is quoted as a single number and compared across elections. The archives show that the number is a function of (a) the unit you compute it on, (b) the weights you pool with, and (c) which candidate you put in the numerator — and that after the 19th election the underlying column no longer exists. The 18th's gap between mean and pooled is mostly a weighting effect (small districts have higher K); the relationship with vote share is real across provinces but not within them. None of this requires a claim about any candidate or party; it is arithmetic the original records already contain and the headline figure hides.

## Repository layout (v2)

```
analysis/analyze_520.py            v1 statistics → data/results_520.json (kept unchanged)
analysis/analyze_651.py            v2 audit + official-source cross-check + new tests → data/results_651.json
analysis/make_figs_651.py          nine figures (300 dpi)
analysis/build_report_651.py       the v2 report PDF (Korean, 14 pp.)
analysis/verify_520.py             v1 self-check (77 PASS / 0 FAIL)
analysis/verify_651_upgrade.py     v2 self-check (FAIL 0; re-derives numbers from raw files)
data/manifest_fetch.json           URL, bytes, SHA-256, fetch time for the 8 archive files
data/official_sources_manifest.json  NEC XLSX ×4, MOIS XLSX ×4, live guide/competition HTML, SHA-256
data/results_520.json              v1 single source of numbers
data/results_651.json              v2 single source of numbers
data/k18_panel.csv, k19_panel.csv, k19_sigungu.csv   derived panels (v1)
data/k18_panel_v2.csv …            (same definitions; rebuilt inside analyze_651.py)
tables/*.csv                       t1–t9 v2 tables (NEC, MOIS, aggregation, decomposition, regressions, dispersion)
figures/*.png                      f1–f9, 300 dpi
report/651_report.pdf              v2 report (Korean; tables + figures)
dashboard/index.html               v1 interactive dashboard (unchanged)
entry/SUBMISSION.md                entry-form values (Korean + English)
```

## Reproduce

```bash
python3 -m pip install pandas numpy scipy matplotlib openpyxl reportlab pillow
python3 analysis/analyze_651.py        # → data/results_651.json, tables/*.csv
python3 analysis/make_figs_651.py      # → figures/f1–f9.png (300 dpi)
python3 analysis/build_report_651.py   # → report/651_report.pdf
python3 analysis/verify_651_upgrade.py # exits 0 only if everything reconciles
```

The archive CSVs are the competition's published files (`data/manifest_fetch.json`); the NEC and MOIS official XLSX files are stored with SHA-256 in `data/official_sources_manifest.json`. `analysis` output is deterministic; the only random step (bootstrap) is seeded (20261217).

## Verification method (in the competition's sense)

1. **Every figure from four counts.** K is never taken from the `K` column; it is computed from `미분류_박근혜`, `미분류_문재인`, `분류_박근혜`, `분류_문재인`. The published column is then compared; the difference is 2.2e-16.
2. **Against the NEC's own files, row by row.** The archive's result CSVs are compared field by field with NEC's official open-portal XLSX for all four elections: **85,523 rows, 1,210,077 numeric cells, 0 mismatches** (21st: 22,685 precinct rows + 1 non-precinct row; merged province/district cells filled forward).
3. **Against a second official source.** MOIS monthly resident-registration population (2012-11, 2017-04, 2022-02, 2025-05): 18th and 19th districts match 251/251 and 250/250; electors < population in every district; elector sums equal the official elector counts exactly.
4. **Identities first.** Seven arithmetic identities (sorter = classified + unclassified; total = sorter + hand count; unclassified = candidates + invalid; …) are checked per district; zero failures.
5. **Hierarchy, not sums.** The 19th election file is reassembled by row type before any total is quoted, and the residual is localised to a named district rather than left as an unexplained difference.
6. **Absences are reported as absences.** Units with a zero cell or a missing count (616 = 588 + 28) are excluded and counted, not imputed; a Haldane +0.5 sensitivity is reported; the 0.80% of 19th-election ballots missing from the archive's national row is stated, not filled.
7. **Self-check.** `analysis/verify_651_upgrade.py` re-reads the raw CSVs and official XLSX files and recomputes the v1 core numbers, the v2 statistics, the figures' DPI, the report's numbers and the ledger entry — **FAIL 0**.

## AI use

AI tools were used for coding, computation and drafting, as the rules allow (rule 3.7). No figure in this repository was produced by an AI: every number is computed by `analysis/analyze_651.py` from the CSV/XLSX files listed in the manifests, and `analysis/verify_651_upgrade.py` recomputes them from the same files. The archive's own data-exploration agent was not used, because its output is not a source under rule 3.7.

## Limitations

* Poisson standard errors ignore design effects and clustering; they are used to describe the *scale* of noise at small denominators and as weights for the random-effects model, not as a full sampling model.
* Bootstrap resamples districts/units as exchangeable units (no stratification); 18th 5,000 reps, 19th districts 5,000, 19th units 2,000; seed 20261217.
* The between/within comparison rests on only 17 provinces; some provinces have ~5 districts. The within-province slopes are descriptive (Simpson-type reversal), not causal.
* The 18th-election K universe is 95.97% of ballots (1,237,337 hand-counted ballots are outside K); their unclassified direction is unknown.
* The 19th archive's national row is 99.20% of NEC's official count (262,874 ballots, 0.80%, absent); the reason is not identified. Its unit panel covers election-day precincts only (21,407,312 = 65.78% of the national vote); the district panel has 250 districts.
* The 2017 Project Boo post could not be reached on 2026-12-17; the "1.5" reading is quoted from the official competition page, and the post's calculation procedure was not re-checked.
* The MOIS comparison is against total resident-registration population (all ages), not the 19+ electorate; the ratio is descriptive.
* The 20th/21st column semantics (`g_cl`, `g_rc`, `g_fn`) rely on the provider report; they are not used to compute K.
* No comparison with the original tally-sheet scans was made; the tabular archives and NEC/MOIS official files are the objects of verification.
* The projection of the 2017 "1.5" onto an aggregation rule is not asserted; the post's own procedure remains unverified.

## Sources

* 18th: https://storage.googleapis.com/k18-archive/index.html (`data.csv`, `results/results.csv`)
* 19th: https://storage.googleapis.com/k19-archive/index.html (`data.csv`, `results/results.csv`)
* 20th: https://storage.googleapis.com/k20-tally-archive/index.html (`results/digitization.csv`, `results/results.csv`)
* 21st: https://storage.googleapis.com/k21-tally-archive/index.html (`results/digitization.csv`, `results/results.csv`)
* NEC official election results (XLSX, 18th–21st): http://data.nec.go.kr/open-data/file.do?dataId=8
* MOIS resident-registration population (monthly, 시군구): https://jumin.mois.go.kr/statMonth.do
* Participant guide (official rules, approved 2026-11-03): https://app.ohmycodellc.com/en/competition/guide
* Competition page: https://app.ohmycodellc.com/kr/competition

---

## 한국어 요약 (v2)

2017년 글은 18대 K를 "1.5"라고 적었다. 이 출품은 그 해석을 옮기지 않고, 공개 아카이브의 네 카운트에서 K를 다시 계산해 **같은 표가 세 가지 K를 낸다**는 것을 보인다 — 전국 합산 **1.394**, 251개 구 평균 **1.481**, 중앙값 **1.467**. 차 0.087의 짝지은 부트스트랩 95% 구간은 [0.034, 0.141]로 0을 포함하지 않는다. v2의 분해는 이 차의 **88.3%가 가중** 때문임을 보인다: 미분류 문재인 표가 적은(작은) 구에서 K가 크고(ρ=−0.479), 표 수로 가중하면 그 비중이 줄어든다. 랜덤효과 요약은 **1.467 [1.441–1.493]**, 95% 예측구간은 [1.129, 1.905]다. 같은 집계 의존성은 19대 구·시군에서도 **+6.08%**(18대 +6.24%)로 반복된다.

방향은 더 정확히 쓴다. 두 대선을 같은 분자 규칙(보수/진보)으로 맞추면 log K의 기울기는 18대 +0.295, 19대 +0.238로 같지만, 이는 **시도 간** 상관(r=0.676, p=0.003)이고 시도 안에서는 18대 −0.036(p=0.86)·19대 −0.725(p<1e-8)로 사라지거나 뒤집힌다. 인과나 개별 구의 규칙으로 읽지 않는다.

19대 개표단위 13,949개의 82%는 미분류 문재인 표가 30표 미만이어서 단위 K는 사실상 포아송 잡음이다(보정 분산비 0.99·1.13·1.04). 18대 구 K는 포아송 기대의 1.41–4.14배로 진짜 이질성이 있다(I²=92.6%). 20·21대 판독값에는 후보별 미분류 열이 없어 K를 만들 수 없다.

검증은 다섯 겹이다. ① K를 구성요소에서 재계산(공개 K열과 최대 2.2e-16) ② 아카이브 결과 CSV를 **NEC 공식 개표 XLSX 4종**과 행·필드 전수 대조 — **85,523행, 1,210,077 숫자 셀, 불일치 0** ③ 18대 구 합계를 NEC 공식 파일과 5개 필드 대조(251/251) ④ **행안부 주민등록인구** 4개월·501개 구 대조(선거인수<인구 501/501, 선거인수 합계 공식값과 정확히 일치) ⑤ 19대 CSV를 행구분으로 재조립해 잔차 2,159표를 봉화군으로 특정. 모든 수치는 `results_651.json` 하나에서 나오고, `verify_651_upgrade.py`가 원자료에서 다시 계산해 대조한다.

**v1에서 고친 것**: ① 19대 단위 K<1 86.7% → 유효 13,333 기준 **86.15%**(11,486/13,333; 전체 13,949 기준 82.88%) ② 제외 616 = 0셀 588 + 결측 28 ③ 분산비 분모를 중앙 SE → √기대분산(19대 소분모 0.99·1.13·1.04) ④ 고정효과 1.4287 → 랜덤효과 1.4667 ⑤ 19대 합산의 분모 혼용(유효 기준 0.6209). 보완: 방향의 시도 간/내 층위, 19대 기울기 부호 정렬(+0.238), 1.5의 위치(56.6백분위), K<1 분모 명시.
