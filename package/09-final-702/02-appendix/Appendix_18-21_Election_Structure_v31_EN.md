# Where early voting grew, and where the margin split

**Appendix — turnout, early voting and the 1st–2nd vote margin in the 18th–21st presidential elections**  
Junseong Park · B.B.A. in Digital Management, Korea University (Class of 2026) · 2026-12-17  
2022390635@korea.ac.kr  ·  github.com/junseongparkk  ·  linkedin.com/in/junseong-park-970b592b3  
Sources: National Election Commission count files (XLSX, four elections); Ministry of the Interior and Safety resident-registration population (XLSX, four months). Every value recomputed.


---


---

## 0. Ten numbers

- The 20th and 21st elections publish <b>no candidate-level unclassified column</b> (0 of 0, after reading 17,377 and 18,965 pages). K therefore cannot be computed for them, so this appendix compares the four elections on measures that are defined the same way in all four.
- <b>Turnout</b> was 75.84% in 2012, 77.23% in 2017, 77.08% in 2022 and <b>79.38%</b> in 2025 — the highest of the four (3.54pp above 2012).
- <b>Early voting</b> ran 26.29% of electors in 2017, <b>37.15%</b> in 2022 and 34.93% in 2025; its share of all ballots rose 34.0% → 48.2% → 44.0%. In 2022 almost one ballot in two was cast early.
- The <b>in-district</b> share of early votes was 66.6% → 75.7% → 71.8%: the expansion happened mostly at the voter's own early-voting station, not out of district.
- The national <b>1st–2nd vote gap</b> was 3.53pp (2012), 17.05pp (2017), <b>0.73pp</b> (2022) and 8.27pp (2025).
- <b>The two channels diverged.</b> In 2017 early votes (+26.8pp) and election-day votes (+12.0pp) pointed the same way; in 2022 they split (-7.6pp early, +8.5pp on the day) and in 2025 the sign reverses (+37.1pp early, -14.4pp on the day).
- In 2025 the early-voting rate fell -2.23pp below 2022 while turnout rose 2.30pp: election-day turnout climbed from 39.93% to 44.45%. Early voting and election-day voting were complements, not substitutes.
- Across the 17 provinces the <b>early-voting rate and the 1st–2nd gap</b> are positively correlated in all three early-voting elections: r = 0.58 (p = 0.015), 0.76 (p = 0.0004) and 0.77 (p = 0.0003).
- The highest provincial early-voting rate in 2025 was <b>S. Jeolla 56.97%</b> and the lowest <b>Daegu 25.78%</b> — a spread of 31.2pp inside a single election.
- <b>Verification</b>: re-reading the four official NEC count files and reconciling national, provincial and district totals passed <b>40 of 40 integrity checks (0 failures)</b>. Electors match the official national figures in all four elections, and stand at 79.54% / 82.13% / 85.61% / 86.76% of the resident-registration population.

> **So what.** Read together, the ten numbers say one thing: over thirteen years turnout moved by 3.5 points, while the early-voting channel moved ten points up and then two points back, and its share of all ballots ran 34.0% → 48.2% → 44.0%. A comparison that keeps only turnout therefore hides the change the later elections actually produced.


---

## 1. Why there is no K for 2022 and 2025 — and what is compared instead

Theme 1 of the competition is the operation of ballot-sorting machines and the K ratio. K is built from the ballots a machine leaves <b>unclassified per candidate</b>, so the per-candidate unclassified column has to exist in the primary file. The count archive carries that column up to the 19th election (2017); the public count files for the 20th (2022) and 21st (2025) elections do not contain it. Reading 17,377 pages for 2022 and 18,965 pages for 2025 returned <b>no candidate-level unclassified column at all</b> (0 of 0), and the cumulative unclassified stack is not split by candidate either.

Producing a K for those two elections would therefore be an estimate, not a measurement, and this appendix does not do it. What it does instead is compare the four elections on measures that are defined identically in all of them: electors, ballots, turnout, the volume and composition of early voting (in district, out of district, residential/shipboard), provincial turnout, and a <b>signed 1st–2nd margin</b> computed separately inside each channel. The K analysis (18th–19th) and this appendix (18th–21st vote structure) answer different questions on the same primary files.

<b>Scope of the claims.</b> Every figure below is recomputed from the NEC count files. The relationship between early voting and the vote gap is a <b>correlation observed across 17 provincial aggregates</b>, not evidence of causation, and it says nothing about any individual voter. The appendix records direction and magnitude only; it offers no assessment of any candidate, party or policy.


---

## 2. Data and method


### 2.1 Primary files

All values were computed directly from the National Election Commission's ballot-count files (XLSX, one row per counting unit) for the four elections, and the Ministry of the Interior and Safety's monthly resident-registration population files (XLSX) for the month closest to each election. The files are kept with SHA-256 digests, so everything can be rebuilt offline.

| Election | Official count file | Bytes | SHA-256 (first 16) | District totals |
|---|---|---|---|---|
| 18th (2012) | nec_18_gaepyo.xlsx | 1,711,159 | 2e115c6b130afa1b… | 251 |
| 19th (2017) | nec_19_gaepyo.xlsx | 2,917,944 | 9f8f4c9fbd5a3d49… | 250 |
| 20th (2022) | nec_20_gaepyo.xlsx | 2,805,137 | 972e67ac119961ed… | 250 |
| 21st (2025) | nec_21_gaepyo.xlsx | 5,610,356 | c179b9545c0aed31… | 253 |

<b>Table 1.</b> Primary official files. The four files contain 1,004 district totals in total; an earlier cross-check compared these files with the public archive table row by row — <b>85,523 rows and 1,210,077 numeric cells, 0 mismatches</b>. This appendix adds the turnout and early-voting measures on top of that verified base.


### 2.2 Definitions

- <b>Turnout</b> = ballots ÷ electors, taken from district total rows; provincial and national figures are sums of districts.
- <b>Early-voting rate</b> = (in-district + out-of-district + residential/shipboard early votes) ÷ electors. Overseas ballots are cast abroad and are counted separately, not as early votes (see Table 3).
- <b>Early votes as a share of all ballots</b> = early votes ÷ all ballots; <b>in-district share</b> = in-district early votes ÷ early votes.
- <b>Election-day turnout</b> = (ballots − early votes) ÷ electors.
- <b>Signed margin</b> = (national winner's votes − runner-up's votes) ÷ valid votes in that channel × 100, computed for the same two candidates inside each channel (early only, election-day only), so the signs of the two values are directly comparable. The absolute 1st–2nd gap in Table 2 is a magnitude and is used for size comparisons only.


### 2.3 Integrity checks

The four NEC files were re-read and checked on 40 items — ten kinds of check on each of the four elections — and all of them passed (0 failures): ① national row equals the provincial sum, ② national row equals the district sum, ③ electors agree with the provincial sum, ④ electors agree with the district sum, ⑤ national ballots equal the published spec value, ⑥ national electors equal the published spec value, ⑦ candidate votes sum to valid votes, ⑧ district-internal sums reconcile with township subtotals and special rows, ⑨ early-vote components sum to the national figure by province, ⑩ all votes by province sum to the national figure.

| Check | 18th (2012) | 19th (2017) | 20th (2022) | 21st (2025) |
|---|---|---|---|---|
| National row = provincial sum | 0 | 0 | 0 | 0 |
| National row = district sum | 0 | 0 | 0 | 0 |
| Electors: national = provinces | 0 | 0 | 0 | 0 |
| Electors: national = districts | 0 | 0 | 0 | 0 |
| National ballots = published spec | 0 | 0 | 0 | 0 |
| National electors = published spec | 0 | 0 | 0 | 0 |
| Candidate votes = valid votes | 0 | 0 | 0 | 0 |
| District internal sum (districts passed) | 251/251 | 250/250 | 250/250 | 253/253 |
| Early votes: provinces = national | 0 | 0 | 0 | 0 |
| All votes: provinces = national | 0 | 0 | 0 | 0 |

<b>Table 2.</b> Integrity checks on the primary files (0 = pass; for district-internal sums, the number of districts passed).


---

## 3. Results


### 3.1 The vote structure of four elections

| Measure | 18th (2012) | 19th (2017) | 20th (2022) | 21st (2025) |
|---|---|---|---|---|
| Electors | 40,507,842 | 42,479,710 | 44,197,692 | 44,391,871 |
| Ballots | 30,721,459 | 32,807,908 | 34,067,853 | 35,236,497 |
| Turnout | 75.84% | 77.23% | 77.08% | 79.38% |
| Election-day turnout | 75.84% | 50.94% | 39.93% | 44.45% |
| Invalid ballots | 0.41% | 0.41% | 0.90% | 0.73% |
| Early votes | not introduced | 11,169,102 | 16,420,961 | 15,504,780 |
| Early-voting rate | — | 26.29% | 37.15% | 34.93% |
| Early votes as % of all ballots | — | 34.0% | 48.2% | 44.0% |
| In-district / out-of-district share | — | 66.6% / 32.6% | 75.7% / 23.7% | 71.8% / 27.7% |
| 1st / 2nd vote share | 51.56 / 48.02 | 41.09 / 24.04 | 48.56 / 47.83 | 49.42 / 41.15 |
| 1st–2nd gap | 3.53pp | 17.05pp | 0.73pp | 8.27pp |

<b>Table 3.</b> Vote structure, 18th–21st presidential elections. Early voting was introduced in 2013 and first applied to a presidential election in 2017, so the 2012 row reads 'not introduced' (the absentee system then in use was counted separately).

Three things stand out. First, 2025 turnout of 79.38% is the highest of the four. Second, the early-voting rate jumped from 26.29% (2017) to 37.15% (2022) and then fell to 34.93% (2025), while election-day turnout rose from 39.93% to 44.45% — the opposite of the common claim that convenience voting drains election day. Third, invalid ballots were 0.41% and 0.41% in 2012 and 2017, then 0.90% and 0.73% — roughly double. That coincides with a change in ballot format and reading method, so it is recorded here as a fact requiring separate investigation, not explained.

> **So what.** The rise in turnout was not produced by the new channel. Early voting fell 2.2 points in 2025 while election-day turnout rose 4.52 points, so the extra voters of 2025 were election-day voters — the opposite of the claim that convenient voting empties the polling station. The invalid-ballot line points the other way and matters more than its size suggests: 0.41% of ballots in 2012 is one in 242, 0.90% in 2022 is one in 111, and the 307,542 ballots set aside in 2022 are more than the 247,077-vote margin between first and second place.

![fig10_turnout_early_vote.png](figs/fig10_turnout_early_vote.png)

*Figure 1. (a) Turnout and early-voting rate; (b) volume and composition of early votes. Source: recomputed from the NEC count files.*


### 3.2 Where early voting grew — in district and out of district

Early votes rose from 11,169,102 in 2017 to 16,420,961 in 2022 (+5,251,859) and fell back to 15,504,780 in 2025 (-916,181). The in-district share moved 66.6% → 75.7% → 71.8%, the out-of-district share 32.6% → 23.7% → 27.7%, and residential/shipboard ballots accounted for 82,184 votes in 2025 (0.53% of early votes). Roughly three early votes in four were cast at the voter's own district early-voting station; out-of-district voting was least common in 2022 and recovered somewhat in 2025.

The provincial spread in out-of-district voting is wide: Daegu 32.0% against Jeju 18.3% in 2025. Because an out-of-district early vote is cast away from the address of registration, this share also reflects how much of a province's population is resident elsewhere on polling day.

> **So what.** Two to three early votes in four are cast in the voter's own district (66.6%, 75.7% and 71.8% across the three elections). What grew, then, is the same electorate voting at a familiar station on an extra day — not a new kind of portable vote. An early-vote total is a turnout figure, not an absentee figure, and reading it as people voting away from home overstates how mobile the electorate became.


### 3.3 Provincial turnout and early-voting rate

In 2025 the highest provincial turnout was <b>Gwangju 83.90%</b> and the lowest <b>Jeju 74.58%</b>. The early-voting rate ranged from <b>S. Jeolla 56.97%</b> to <b>Daegu 25.78%</b>, a spread of 31.2pp within one election. Turnout was highest in Gwangju in all four elections and lowest in Jeju or South Chungcheong by turn.

> **So what.** A 31.2pp spread in early-voting rates inside a single election means that "the early electorate" is not one behaviour but seventeen local habits. Any national sentence about early voting — who uses it, whom it favours — is an average across that spread, so a campaign or a commentator who treats early voters as one block is averaging over regions that demonstrably behave differently.

![fig11_province_turnout_early.png](figs/fig11_province_turnout_early.png)

*Figure 2. Provincial turnout (left) and early-voting rate (right). Early voting did not exist in 2012 (shown as —).*

| Province | 2025 turnout | 2025 early rate | 2025 gap | 2022 gap | Change 2022→2025 |
|---|---|---|---|---|---|
| Seoul | 80.08% | 34.40% | 5.57pp | 4.83pp | +0.7pp |
| Busan | 78.37% | 30.57% | 11.26pp | 20.10pp | -8.8pp |
| Daegu | 80.18% | 25.78% | 44.40pp | 53.53pp | -9.1pp |
| Incheon | 77.70% | 32.94% | 13.23pp | 1.86pp | +11.4pp |
| Gwangju | 83.90% | 52.34% | 76.75pp | 72.10pp | +4.7pp |
| Daejeon | 78.72% | 34.01% | 7.92pp | 3.11pp | +4.8pp |
| Ulsan | 80.04% | 32.14% | 5.03pp | 13.62pp | -8.6pp |
| Sejong | 82.94% | 41.30% | 22.41pp | 7.77pp | +14.6pp |
| Gyeonggi | 79.36% | 33.03% | 14.26pp | 5.32pp | +8.9pp |
| Gangwon | 77.57% | 36.89% | 3.35pp | 12.46pp | -9.1pp |
| N. Chungcheong | 77.26% | 33.88% | 4.25pp | 5.55pp | -1.3pp |
| S. Chungcheong | 75.98% | 32.55% | 4.41pp | 6.12pp | -1.7pp |
| N. Jeolla | 82.47% | 53.30% | 71.75pp | 68.55pp | +3.2pp |
| S. Jeolla | 83.58% | 56.97% | 77.33pp | 74.65pp | +2.7pp |
| N. Gyeongsang | 78.94% | 31.75% | 41.34pp | 48.96pp | -7.6pp |
| S. Gyeongsang | 78.53% | 32.01% | 12.59pp | 20.86pp | -8.3pp |
| Jeju | 74.58% | 35.35% | 19.98pp | 9.90pp | +10.1pp |

<b>Table 4.</b> Provincial turnout, early-voting rate and the absolute 1st–2nd gap in 2022 and 2025. The gap here is a magnitude; its direction is in Table 5.


### 3.4 The vote gap and the direction of early voting

The national 1st–2nd gap was 3.53pp (2012), 17.05pp (2017), 0.73pp (2022) and 8.27pp (2025): smallest in 2022, largest in 2017. Magnitudes alone, however, erase the question of who led in which channel. Splitting each election into early votes and election-day votes, and using the same two national candidates in both, exposes the structure.

| Election | Early votes only | Election-day only | Direction | Early share of ballots | Absolute gap |
|---|---|---|---|---|---|
| 19th (2017) | +26.84pp | +12.01pp | same | 34.0% | 17.05pp |
| 20th (2022) | -7.64pp | +8.55pp | reversed | 48.2% | 0.73pp |
| 21st (2025) | +37.15pp | -14.42pp | reversed | 44.0% | 8.27pp |

<b>Table 5.</b> Signed margin inside each channel (+ = the national winner led in that channel). The channels agree in 2017 and reverse in 2022 and 2025.

In 2017 the early-vote channel (+26.84pp) and election day (+12.01pp) pointed to the same candidate. In 2022 early votes were -7.64pp and election day +8.55pp; in 2025 the margin ran +37.15pp among early votes and -14.42pp on election day — the sign reverses. In 2025 the national winner led early votes by 37.1pp and trailed on the day by 14.4pp, with early votes carrying 44.0% of all ballots. The published national gap is a weighted average of two electorates that voted in opposite directions, so a single number describes neither of them.

![fig12_province_gap.png](figs/fig12_province_gap.png)

*Figure 3. The absolute 1st–2nd gap by province and election (pp). The colours show how the geography of the gap changes across the four elections.*

The same split appears province by province: in 2025 the sign of the margin differs between channels in 10 of 17 provinces (4 of 17 in 2022). Two channels pointing in opposite directions is therefore not an artefact of the national average; it is observed in most regions.

> **So what.** This is the finding that a single margin cannot carry. A national result of 37.1 points among early votes and -14.4 on the day is neither a comfortable win nor a narrow loss: it is the net of two electorates that chose different candidates, with 44.0% of the weight on one side. Whoever reads only the national number is reading the average of two opposite answers, and the same is true, in smaller form, of 2022.


### 3.5 Early voting and the size of the gap

Across the 17 provinces the early-voting rate and the 1st–2nd gap are positively correlated — r = 0.577 (p = 0.015) in 2017, r = 0.762 (p = 0.0004) in 2022 and r = 0.773 (p = 0.0003) in 2025. Rank correlations (Spearman) are 0.490, 0.461 and 0.289 — positive throughout but weaker in 2025, because the Pearson correlation leans on a few provinces (Gwangju, South Jeolla) where both values are large.

Changes between elections point the same way: from 2022 to 2025 the change in a province's gap correlates with the change in its early-voting rate at r = 0.517 (p = 0.0334), and from 2017 to 2022 at r = 0.743 (p = 0.0006). Provinces where early voting rose more also moved further on the gap. Both are <b>province-level associations</b> and say nothing about how any individual voted (ecological fallacy).

> **So what.** The correlation does not say that early voting causes a wider gap, but it does say where to look: the provinces that vote early in larger numbers are the provinces where the winner's margin is larger, in all three early-voting elections (r = 0.58, 0.76, 0.77). For a reader, a provincial gap cannot be interpreted without the province's early-vote share; for a campaign, the early-voting field is not a side activity — although this appendix stops at the association and claims no mechanism.

![fig13_early_gap_relation.png](figs/fig13_early_gap_relation.png)

*Figure 4. (a) Provincial early-voting rate against the 1st–2nd gap, with regression lines and r/p; (b) the signed margin inside each channel.*


---

## 4. How this connects to the K analysis (18th–19th)

The K analysis concluded that the same ballots move with the aggregation rule: for 2012, K is 1.394 as a ratio of sums and 1.481 as an unweighted district mean, and 88.3% of the 0.0870 gap comes from <b>how much weight each unit is given</b>. The 2017 districts repeat the gap at +6.08%.

This appendix shows where that weight sits in the actual vote structure. The 18th-election K has a between-province correlation of r = 0.676 (p = 0.0029) with the conservative vote share, and a K computed on election-day ballots only weighs the electorate differently from one computed on all ballots. In 2022 and 2025, where early votes are 44–48% of all ballots, a discussion of aggregation units that ignores the channel is no longer meaningful. Even in the elections where K cannot be computed, the point of the competition's question survives: <b>split the electorate before you average it</b>.

In short: the K analysis answers what K is for 2012 and 2017 and how sensitive it is to the unit; this appendix answers what the same four elections look like on measures that exist in all four. Both end in the same place — <b>an average that does not state its unit and its channel is not an answer</b>.

> **So what.** In one line: the K analysis says that an average without its unit is not an answer, and this appendix says the same about an average without its channel. The competition's question about sorting machines turns out to be a question about the denominator — which ballots, from which places, counted how — and the four elections answer it differently every time.


---

## 5. Limitations

- <b>No K for 2022 and 2025.</b> The per-candidate unclassified column does not exist in those public files; it is not filled in with estimates.
- <b>Ecological correlation.</b> The early-voting/gap relationship is measured on 17 provincial aggregates. It is not individual behaviour and not a causal claim.
- <b>Direction vs magnitude.</b> Tables 3 and 4 report absolute gaps; only Table 5 carries direction. Because the winner differs across elections, absolute gaps are comparable in size only.
- <b>Definition of early voting.</b> In-district + out-of-district + residential/shipboard. Overseas ballots (221,933, 161,863 and 205,268 in 2017, 2022 and 2025) are cast abroad and excluded. Mis-sorted or misclassified ballots are counted separately.
- <b>2012.</b> Early voting did not exist; the row reads 'not introduced', which is not the same as 0%.
- <b>Changing district counts.</b> 251, 250, 250 and 253 districts respectively. The 2025 figure reflects administrative mergers, so no district-count time series is presented.
- <b>Invalid ballots.</b> They roughly doubled after 2022. This coincides with changes in ballot format and reading method; the fact is recorded and the cause is not asserted.


---

## 6. Reproducing this appendix

The numbers and figures below are rebuilt from the primary files by the scripts in <code>scripts/</code>, offline and with a fixed seed (20261217).

<b>python3 scripts/make_figs_en_695.py</b> → 02-appendix/figs/fig10–fig13 (300 dpi)  
<b>python3 scripts/build_appendix_en_702.py</b> → this PDF and its Markdown source  
<b>python3 04-evidence/verify_702.py</b> → re-derives the figures and checks every file (0 failures)

| File | Contents |
|---|---|
| data/results_653_appendix.json | Every computed value: national, provincial, district, correlations, checks |
| tables/t10_election_overview.csv | Source data for Table 3 (all measures, four elections) |
| tables/t11_province_4elections.csv | 17 provinces × 4 elections: turnout, early rate, gap |
| tables/t12_2022_2025_province_detail.csv | Provincial composition of early votes, 2022 and 2025 |
| tables/t13_early_vs_election_day.csv | Source data for Table 5 (signed margins) |
| tables/t14_province_changes.csv | Provincial changes in turnout, early rate and gap |
| tables/t15_integrity_checks.csv | Full log of the checks in Table 2 |
| tables/t16_correlations.csv | Correlations and tests of Section 3.5 |
| figs/fig10–fig13*.png | Figures 1–4 at 300 dpi |
