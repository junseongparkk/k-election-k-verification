# Demo video narration script (v3.1, female anchor, 1080p60) — “K Is Not a Number Without a Unit”

**v3.1** rewrote every cue so that each number is followed by what it means (So what); each slide carries the same line on screen.

- File: `03-video/demo_520_v31_female.mp4` (1920×1080 · **60 fps** · H.264/AAC · English narration · English/Korean dual subtitles)
- Narration: media-generation `speech`, voice `Kore` (female, news-anchor delivery)
- Motion: 60 fps, slow eased zoom/pan per slide — `cubic-bezier(0.22, 1, 0.36, 1)`, 0.5 s cross-dissolve between slides, subpixel BICUBIC downscale from a 1.6× master
- Score: `bgm/bgm_keynote_695.mp3` — minimal tech instrumental, side-chain ducked to −27 dBFS under the voice and lifted in the gaps/head/tail; final mix −14.0 LUFS, −1.9 dBTP
- Subtitles: **English above, Korean below**, in a translucent dark glass band (fill alpha 0.45, backdrop Gaussian blur 22px, 1 px white highlight at 0.18), text with a light drop shadow; 0.3 s eased fade-in per cue
- Prepared by Junseong Park · B.B.A. in Digital Management, Korea University (Class of 2026) · 2022390635@korea.ac.kr · github.com/junseongparkk · linkedin.com/in/junseong-park-970b592b3 · 2026-12-17
- Affiliation appears in English only, as above, on the cover, the closing card and this script.

| Cue | Start (s) | Narration (s) | On screen (s) | Slide |
|---|---|---|---|---|
| s1_0 |   0.00 |  8.53 |  8.80 | cover |
| s1_1 |   8.80 |  8.13 |  8.40 | cover |
| s1_2 |  17.20 |  7.24 |  7.52 | cover |
| s2_0 |  24.72 |  8.62 |  8.90 | First, does the data itself hold? |
| s2_1 |  33.62 |  7.86 |  8.13 | First, does the data itself hold? |
| s2_2 |  41.75 |  6.53 |  6.80 | First, does the data itself hold? |
| s2_3 |  48.55 |  7.16 |  7.43 | First, does the data itself hold? |
| s3_0 |  55.98 | 11.50 | 11.77 | K is not one number — it is a choice of unit |
| s3_1 |  67.75 |  7.42 |  7.70 | K is not one number — it is a choice of unit |
| s3_2 |  75.45 |  6.49 |  6.77 | K is not one number — it is a choice of unit |
| s4_0 |  82.22 |  6.76 |  7.03 | The gap is weighting, not machine behaviour |
| s4_1 |  89.25 |  6.92 |  7.20 | The gap is weighting, not machine behaviour |
| s4_2 |  96.45 |  6.13 |  6.40 | The gap is weighting, not machine behaviour |
| s5_0 | 102.85 |  9.06 |  9.33 | K cannot see when the ballot was cast |
| s5_1 | 112.18 |  8.11 |  8.38 | K cannot see when the ballot was cast |
| s5_2 | 120.57 |  5.29 |  5.57 | K cannot see when the ballot was cast |
| s6_0 | 126.13 |  6.90 |  7.17 | Two electorates, two directions |
| s6_1 | 133.30 |  5.39 |  5.67 | Two electorates, two directions |
| s6_2 | 138.97 |  6.06 |  6.33 | Two electorates, two directions |
| s7_0 | 145.30 |  6.60 |  6.87 | closing |
| s7_1 | 152.17 |  6.02 |  6.30 | closing |
| s7_2 | 158.47 |  6.92 |  7.20 | closing |

**Total 165.7 s (2 min 46 s) — under three minutes**

- Narration length: **382 words** · 2.31 words per second

---

## S1 · Opening

**Narration 1 (EN)**  · 0.00s–8.53s

> How do you judge a ballot-counting machine? Korea answers with one ratio, K — and here is what it can and cannot tell us.

**Subtitle, top line (EN)**  
How do you judge a ballot-counting machine? Korea answers with one ratio, K — and here is what it can and cannot tell us.

**Subtitle, bottom line (KR)**  
투표지분류기를 어떻게 평가할까요? 한국 선거 데이터는 K라는 비율 하나로 답합니다. 이 영상은 그 숫자가 무엇을 말해주고, 무엇은 말하지 못하는지 보여줍니다.

**Narration 2 (EN)**  · 8.80s–16.93s

> Four presidential elections, 2012 to 2025, recomputed from the official count files — nothing copied from a summary.

**Subtitle, top line (EN)**  
Four presidential elections, 2012 to 2025, recomputed from the official count files — nothing copied from a summary.

**Subtitle, bottom line (KR)**  
2012년부터 2025년까지 네 번의 대선을 공식 개표 원자료로 다시 계산했습니다. 요약표에서 옮겨 적은 숫자는 없습니다.

**Narration 3 (EN)**  · 17.20s–24.44s

> The answer is not one number: the same table gives several, and each means something different about the machines.

**Subtitle, top line (EN)**  
The answer is not one number: the same table gives several, and each means something different about the machines.

**Subtitle, bottom line (KR)**  
답은 하나의 숫자가 아닙니다. 같은 공식 표가 여러 개의 값을 내고, 그 값마다 분류기에 대해 말하는 바가 다릅니다.

---

## S2 · First, does the data itself hold?

**Narration 1 (EN)**  · 24.72s–33.34s

> First the data: four official count files, one thousand and four districts, compared cell by cell with the public archive.

**Subtitle, top line (EN)**  
First the data: four official count files, one thousand and four districts, compared cell by cell with the public archive.

**Subtitle, bottom line (KR)**  
먼저 데이터입니다. 공식 개표 원자료 4종, 1,004개 구시군 합계를 공개 아카이브와 셀 단위로 대조했습니다.

**Narration 2 (EN)**  · 33.62s–41.48s

> Eighty-five thousand rows, one point two million cells: zero mismatches. Forty integrity checks: no failures.

**Subtitle, top line (EN)**  
Eighty-five thousand rows, one point two million cells: zero mismatches. Forty integrity checks: no failures.

**Subtitle, bottom line (KR)**  
85,523개 행, 121만 개 숫자 셀의 불일치 0건. 40개 무결성 점검도 전부 통과했습니다.

**Narration 3 (EN)**  · 41.75s–48.28s

> That ends the tampering argument. When not one cell differs, the numbers are not the place to look.

**Subtitle, top line (EN)**  
That ends the tampering argument. When not one cell differs, the numbers are not the place to look.

**Subtitle, bottom line (KR)**  
조작 논란은 여기서 끝납니다. 단 하나의 셀도 아카이브와 다르지 않다면, 의심할 곳은 숫자가 아닙니다.

**Narration 4 (EN)**  · 48.55s–55.71s

> And in 2022, the ballots set aside outnumbered the votes that separated first and second place.

**Subtitle, top line (EN)**  
And in 2022, the ballots set aside outnumbered the votes that separated first and second place.

**Subtitle, bottom line (KR)**  
실제로도 그렇습니다. 2022년 무효표 307,542장은 1·2위 득표 차 247,077표보다 많았습니다.

---

## S3 · K is not one number — it is a choice of unit

**Narration 1 (EN)**  · 55.98s–67.48s

> For 2012, the same 251 districts give 1.394 pooled, 1.481 as a plain average, 1.467 under random effects.

**Subtitle, top line (EN)**  
For 2012, the same 251 districts give 1.394 pooled, 1.481 as a plain average, 1.467 under random effects.

**Subtitle, bottom line (KR)**  
2012년, 같은 251개 구가 합산 비율로는 1.394, 단순평균으로는 1.481, 랜덤효과로는 1.467을 냅니다.

**Narration 2 (EN)**  · 67.75s–75.17s

> So 1.4 or 1.5 is not a fact about a machine; it is a fact about who you let into the average.

**Subtitle, top line (EN)**  
So 1.4 or 1.5 is not a fact about a machine; it is a fact about who you let into the average.

**Subtitle, bottom line (KR)**  
즉 K가 1.4냐 1.5냐는 기계의 사실이 아니라, 평균에 누구를 넣었느냐의 문제입니다.

**Narration 3 (EN)**  · 75.45s–81.94s

> A K without its unit lets anyone publish the answer they prefer. K is not a number without a unit.

**Subtitle, top line (EN)**  
A K without its unit lets anyone publish the answer they prefer. K is not a number without a unit.

**Subtitle, bottom line (KR)**  
단위를 빼고 K를 말하면 누구든 원하는 답을 낼 수 있습니다. 단위 없는 K는 숫자가 아닙니다.

---

## S4 · The gap is weighting, not machine behaviour

**Narration 1 (EN)**  · 82.22s–88.98s

> Split that gap, and 88 percent is weighting: a noisy small county speaks as loudly as Seoul.

**Subtitle, top line (EN)**  
Split that gap, and 88 percent is weighting: a noisy small county speaks as loudly as Seoul.

**Subtitle, bottom line (KR)**  
그 0.087의 차이를 쪼개면 88.3%가 가중 효과입니다. 단순평균에서는 K가 불안정한 작은 군이 서울과 같은 목소리를 냅니다.

**Narration 2 (EN)**  · 89.25s–96.17s

> The pure ratio effect is indistinguishable from zero — no sign of one candidate's ballots being mishandled.

**Subtitle, top line (EN)**  
The pure ratio effect is indistinguishable from zero — no sign of one candidate's ballots being mishandled.

**Subtitle, bottom line (KR)**  
순수한 비율 효과는 0과 구분되지 않습니다. 한 후보 표만 체계적으로 잘못 분류됐다는 증거는 없습니다.

**Narration 3 (EN)**  · 96.45s–102.58s

> So the old dispute was about units, not machines — and writing the unit down settles it.

**Subtitle, top line (EN)**  
So the old dispute was about units, not machines — and writing the unit down settles it.

**Subtitle, bottom line (KR)**  
그러니 지난 논쟁의 정체는 단위였지 기계가 아니었습니다. 단위를 적어 두면 그 논쟁은 끝납니다.

---

## S5 · K cannot see when the ballot was cast

**Narration 1 (EN)**  · 102.85s–111.91s

> K cannot see when a ballot was cast. Early voting arrived in 2013; by 2022 it was 48 percent of all ballots.

**Subtitle, top line (EN)**  
K cannot see when a ballot was cast. Early voting arrived in 2013; by 2022 it was 48 percent of all ballots.

**Subtitle, bottom line (KR)**  
K는 투표가 언제 이뤄졌는지도 보지 못합니다. 2013년 도입된 사전투표는 2022년 전체 표의 48%를 차지했습니다.

**Narration 2 (EN)**  · 112.18s–120.29s

> In 2025 early voting fell two points, and turnout still hit 79.4 percent, the highest of the four.

**Subtitle, top line (EN)**  
In 2025 early voting fell two points, and turnout still hit 79.4 percent, the highest of the four.

**Subtitle, bottom line (KR)**  
2025년에는 사전투표율이 2%p 낮아졌는데도 투표율은 79.4%로 네 번 중 가장 높았습니다. 본투표가 늘었기 때문입니다.

**Narration 3 (EN)**  · 120.57s–125.86s

> So convenience voting did not drain election day. It added an earlier electorate.

**Subtitle, top line (EN)**  
So convenience voting did not drain election day. It added an earlier electorate.

**Subtitle, bottom line (KR)**  
편의투표가 본투표를 빼간 것이 아니라, 더 이른 두 번째 유권자 집단을 더한 것입니다.

---

## S6 · Two electorates, two directions

**Narration 1 (EN)**  · 126.13s–133.03s

> Those two electorates disagree. In 2017 both channels pointed one way; in 2022 they split.

**Subtitle, top line (EN)**  
Those two electorates disagree. In 2017 both channels pointed one way; in 2022 they split.

**Subtitle, bottom line (KR)**  
그 두 유권자 집단은 서로 다른 쪽을 봅니다. 2017년에는 두 구간이 같은 방향이었지만 2022년에는 갈렸습니다.

**Narration 2 (EN)**  · 133.30s–138.69s

> In 2025, plus thirty-seven points early, minus fourteen on the day.

**Subtitle, top line (EN)**  
In 2025, plus thirty-seven points early, minus fourteen on the day.

**Subtitle, bottom line (KR)**  
2025년에는 사전투표 +37%p, 본투표 −14%p, 전체 표의 44%가 한쪽에 실렸습니다.

**Narration 3 (EN)**  · 138.97s–145.03s

> So the result averages two opposing groups, and ten of seventeen provinces flip the same way.

**Subtitle, top line (EN)**  
So the result averages two opposing groups, and ten of seventeen provinces flip the same way.

**Subtitle, bottom line (KR)**  
공표된 결과는 반대 방향의 두 집단을 평균한 값이고, 17개 시도 중 10곳에서도 부호가 갈립니다. 구간을 나누지 않은 투표율은 어느 쪽도 설명하지 못합니다.

---

## S7 · Closing

**Narration 1 (EN)**  · 145.30s–151.90s

> Everything here is reproducible: data, scripts, figures, a six-page report and an appendix.

**Subtitle, top line (EN)**  
Everything here is reproducible: data, scripts, figures, a six-page report and an appendix.

**Subtitle, bottom line (KR)**  
이 영상의 모든 수치는 공식 원자료에서 재현됩니다. 데이터, 스크립트, 도판, 6쪽 보고서와 영문 부록까지.

**Narration 2 (EN)**  · 152.17s–158.19s

> What a number needs is the unit and the channel. An average without them is not an answer.

**Subtitle, top line (EN)**  
What a number needs is the unit and the channel. An average without them is not an answer.

**Subtitle, bottom line (KR)**  
숫자에 필요한 것은 단위와 구간입니다. 둘을 밝히지 않은 평균은 답이 아닙니다.

**Narration 3 (EN)**  · 158.47s–165.39s

> K is not a number without a unit. Junseong Park, Korea University, class of 2026.

**Subtitle, top line (EN)**  
K is not a number without a unit. Junseong Park, Korea University, class of 2026.

**Subtitle, bottom line (KR)**  
감사합니다. 작성: Junseong Park · B.B.A. in Digital Management, Korea University (Class of 2026).

