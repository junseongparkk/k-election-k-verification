# K Is Not a Number Without a Unit
### Recomputing and reconciling the 18th–19th presidential election ballot-sorter archives

**Entry for the 18th–21st Presidential Election Data Analysis Competition** (Electoral Insights Hub / OhMyCode LLC)
Topic 1 — ballot-sorter operation and K-value analysis · Elections covered: 18th (2012), 19th (2017)

---

## What this entry does

The 2017 Project Boo explainer reports the 18th-election K value as **1.5**. This entry does not repeat
that reading — it rebuilds K from the four raw counts in the published archives, checks the arithmetic
against the National Election Commission's precinct-level results, and asks a question the headline number
hides:

> **Which K?** The same ballots give **1.394** if you pool them, **1.481** if you average the 251 districts,
> and **1.467** if you take the median. The gap is 0.087 — a paired bootstrap puts its 95% interval at
> [0.034, 0.140], so it does not cross zero (the two marginal intervals nearly touch at 1.4555/1.4554, which is why
> the paired comparison, not the overlap of the two, is the honest test).

Five findings, each traceable to a published record:

| # | Finding | Where it comes from |
|---|---|---|
| 1 | Every published district K **reproduces** from its four component counts (max abs. difference **2.2e-16**, 251/251 districts). | `k18-archive/data.csv` |
| 2 | K is **aggregation-dependent**: pooled **1.394** [1.335–1.456] vs. district mean **1.481** [1.455–1.507]; median 1.467; inverse-variance 1.429. The difference (0.087) has a paired-bootstrap interval of [0.034, 0.140]. The "1.5" is a district-level summary, 6.2% above the pooled figure. | same, 5,000 bootstrap resamples |
| 3 | The gap has a **direction**: district K rises with the conservative candidate's vote share (Spearman ρ = 0.495; log-K slope +0.295, p = 2.0e-14). Because larger districts lean the other way (ρ = −0.275 with size), pooling weights the low-K districts more. The 19th election shows the same pattern at district level (slope −0.238 on Hong's share, p = 3.3e-6). | `k18_data.csv`, `k19_data.csv` |
| 4 | At counting-unit scale K is mostly **noise**: 82% of the 13,949 units in the 19th election have fewer than 30 unclassified Moon ballots (median 17). Their observed spread is ≈1.2× the Poisson prediction; at 18th-district scale the same ratio runs 1.5–4.9× across size deciles and rises with size, i.e. heterogeneity beyond noise (I² = 92.6%). | `k19_data.csv` |
| 5 | The series **stops at the 19th election**. The 20th and 21st archives publish per-candidate classified / re-check / final columns but **no per-candidate unclassified column**, so K cannot be computed for them. A "K trend to 2025" would be a trend in a missing metric. | `k20/k21 digitization.csv` |

Definitional trap, stated plainly: K = (unclassified A / unclassified B) ÷ (classified A / classified B).
With Moon in the numerator the 19th election gives **0.627**; with Hong it gives **1.595** — a factor of 2.54.
No cross-election comparison is meaningful unless the convention is written down.

Two reconciliation results that make the numbers usable:

* **251/251 districts** of the 18th archive match the NEC precinct file on electors, turnout, Park, Moon and
  invalid ballots, with **zero** mismatches and identical national totals (30,721,459). The K universe is
  95.97% of those ballots (29,484,122 through the sorter; 1,237,337 hand-counted).
* The 19th CSV is **not summable as-is**: row types overlap and summary rows repeat, so a naive sum gives
  **227,512,699** ballots — 6.99× the national figure. Rebuilt as a hierarchy, district totals plus Sejong equal
  the national row exactly (32,545,034), while the bottom-up sum is **2,159 ballots higher**, entirely in
  Bonghwa-gun. One precinct row in Songpa-gu carries a blank district label.

## Why this matters (without evaluating anyone)

K is quoted as a single number and compared across elections. The archives show that the number is a
function of (a) the unit you compute it on, (b) the weights you pool with, and (c) which candidate you put
in the numerator — and that after the 19th election the underlying column no longer exists. None of this
requires a claim about any candidate or party; it is arithmetic that the original records already contain,
and that the headline figure hides.

## Repository layout

```
analysis/fetch_520.py       download the 8 CSVs, record SHA-256 and byte size
analysis/analyze_520.py     all statistics → data/results_520.json
analysis/make_figs_520.py   six figures (300 dpi)
analysis/build_dashboard_520.py  the dashboard in dashboard/index.html
analysis/verify_520.py      re-derive every figure from the raw files and compare
data/manifest_fetch.json    URL, bytes, SHA-256, fetch time for each source
data/results_520.json       single source of every number in the dashboard
data/k18_panel.csv          251 districts × 46 columns (derived)
data/k19_panel.csv          13,949 counting units (derived)
data/k19_sigungu.csv        250 districts, 19th election (derived)
tables/*.csv                the tables quoted in the text
figures/*.png               f1–f6
dashboard/index.html        interactive: every figure, sortable 251-district table with a search box
```

## Reproduce

```bash
python3 -m pip install pandas numpy scipy matplotlib
python3 analysis/fetch_520.py
python3 analysis/analyze_520.py
python3 analysis/make_figs_520.py
python3 analysis/build_dashboard_520.py
python3 analysis/verify_520.py        # exits 0 only if everything reconciles
```

`verify_520.py` does not trust the JSON: it re-reads the raw CSVs and recomputes K, the pooled/mean/median
values, the dispatch of the 251 districts, the NEC match count, the 19th-election hierarchy and the
2,159-ballot gap, then compares each against `results_520.json` and the numbers printed in the dashboard.
`analysis` output is deterministic; the only random step (bootstrap) is seeded (20261216).

## Verification method (in the competition's sense)

1. **Every figure from four counts.** K is never taken from the `K` column; it is computed from
   `미분류_박근혜`, `미분류_문재인`, `분류_박근혜`, `분류_문재인`. The published column is then compared; the difference is 2.2e-16.
2. **Identities first.** Seven arithmetic identities (sorter = classified + unclassified; total = sorter + hand
   count; unclassified = candidates + invalid; …) are checked per district; zero failures.
3. **Against a second publication.** 251 district totals are matched to the NEC precinct file, field by field.
4. **Hierarchy, not sums.** The 19th election file is reassembled by row type before any total is quoted, and the
   residual is localised to a named district rather than left as an unexplained difference.
5. **Absences are reported as absences.** Units with a zero cell (616 of 13,949) are excluded and counted, not
   imputed; the 0.80% of 19th-election ballots missing from the archive's national row is stated, not filled.

## AI use

AI tools were used for coding, computation and drafting, as the rules allow (rule 3.7). No figure in this
repository was produced by an AI: every number is computed by `analysis/analyze_520.py` from the CSV files
listed in `data/manifest_fetch.json`, and `analysis/verify_520.py` recomputes them from the same files
without reading the JSON. The archive's own data-exploration agent was not used, because its output is not
a source under rule 3.7.

## Limitations

* The 18th-election original scans in the Project Boo mirror are partially missing (the archive index says so);
  nothing here claims completeness of the scans. All K values use the tabular archive only.
* Poisson standard errors ignore design effects and the sorter's own clustering; they are used to describe the
  *scale* of noise at small denominators, not as a test of any hypothesis about the counts.
* The direction of K relative to vote share is reported as an empirical regularity. This entry does not claim a
  cause (ballot design, sorter calibration, marking behaviour and other explanations are not separated here).
* The 19th-election archive's national total is 99.20% of NEC turnout (18th: 100%). K for the 19th is computed on
  that 99.20%.
* 250 of 251 districts are used for the 19th-election district-level panel (Sejong is recorded on the province
  summary row in that archive).

## Sources

* 18th: https://storage.googleapis.com/k18-archive/index.html (`data.csv`, `results/results.csv`)
* 19th: https://storage.googleapis.com/k19-archive/index.html (`data.csv`, `results/results.csv`)
* 20th: https://storage.googleapis.com/k20-tally-archive/index.html (`results/digitization.csv`, `results/results.csv`)
* 21st: https://storage.googleapis.com/k21-tally-archive/index.html (`results/digitization.csv`, `results/results.csv`)
* Participant guide (official rules, approved 2026-11-03): https://app.ohmycodellc.com/en/competition/guide
* Competition page: https://app.ohmycodellc.com/kr/competition

---

## 한국어 요약

2017년 글은 18대 K를 “1.5”라고 적었다. 이 출품은 그 해석을 옮기지 않고, 공개 아카이브의 네 카운트에서
K를 다시 계산해 **같은 표가 세 가지 K를 낸다**는 것을 보인다 — 전국 합산 **1.394**, 251개 구 평균 **1.481**,
중앙값 **1.467**. 두 값의 차 0.087은 짝지은 부트스트랩 95% 구간 [0.034, 0.140]으로 0을 포함하지 않는다
(각각의 구간은 1.4555/1.4554에서 사실상 맞닿으므로, 두 구간의 겹침이 아니라 짝지은 차이로 판정하는 것이 정직하다). 구별 K는 보수 후보 득표율과 함께 커지므로
(ρ=0.495) 규모 가중 합산이 낮아지고, 이 방향은 19대 구 단위에서도 같다(기울기 −0.238).
19대 개표단위 13,949개의 82%는 미분류 문재인 표가 30표 미만이어서 단위 K는 대부분 잡음이다.
20·21대 판독값에는 후보별 미분류 열이 없어 K 자체를 만들 수 없으므로, “2025년까지의 K 추세”는
지표의 추세가 아니라 지표의 부재다.

검증은 네 겹이다. ① K를 구성요소에서 재계산(공개 K열과 최대 2.2e-16 차) ② 구별 산술 항등식 7종 무실패
③ 251개 구 합계를 선관위 투표구 결과와 5개 필드 대조(251/251 일치, 불일치 0) ④ 19대 CSV를 행구분으로
재조립해 계층을 세우고 잔차 2,159표를 봉화군으로 특정. 모든 수치는 `data/results_520.json` 하나에서 나오고,
`analysis/verify_520.py`가 원자료에서 다시 계산해 대조한다.
