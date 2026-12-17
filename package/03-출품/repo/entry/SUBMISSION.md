# 참가 신청서 입력값 — 18–21대 대선 데이터 분석 컴피티션

접수 폼: https://forms.gle/97UHnHhM1gMDAuQH8 (마감 **2026-12-31(목)**, 발표 2027-01-15)
폼 항목은 참가자 가이드(2026-11-03 승인) 3.3 기준. 아래 값은 복사해 붙일 수 있게 한국어·영어 두 벌로 적었다.
**연락 이메일과 저장소 주소는 본인 확인 후 확정한다**(아래 ⚠️ 표시).

---

## 1. 한국어로 낼 때

**참가 제목 (Entry title)**
> K는 단위 없이는 숫자가 아니다 — 18·19대 대선 투표지분류기 아카이브 재계산과 선관위 대조

**팀 이름 (Team name)**
> 박준성 (개인 참가)

**팀 구성원 (Team members)**
> 박준성 (1인)

**연락 이메일 (Contact email)**
> ⚠️ 연락 이메일은 참가 신청 폼으로만 제출합니다(공개 저장소에는 싣지 않습니다). / Contact e-mail is supplied with the entry form; it is not published in this repository.

**주제 (Topic)**
> ① 투표지분류기 운영과 K값 분석

**대상 선거 (Elections covered)**
> 18대(2012), 19대(2017) — 20대·21대는 같은 지표를 만들 수 있는지 확인하는 데 사용(후보별 미분류 열 없음)

**분석 요약 (Analysis summary, 약 250단어)**
> 2017년 글이 18대 K를 1.5라고 적은 뒤 이 값은 하나의 숫자처럼 인용돼 왔다. 이 분석은 그 해석을 옮기지 않고, 공개 아카이브의 네 카운트(분류·미분류 × 두 후보)에서 K를 다시 계산해 “어떤 K인가”를 물었다.
>
> 첫째, 251개 구·시·군의 공개 K는 모두 구성요소에서 재현된다(최대 차 2.2e-16, 251/251). 둘째, 같은 표가 집계 방식에 따라 1.394(전국 합산, 95% 부트스트랩 1.335–1.456)에서 1.481(구 평균, 1.455–1.507)까지 움직인다. 차 0.087의 짝지은 부트스트랩 95% 구간은 0.034–0.140으로 0을 포함하지 않는다. 중앙값은 1.467, 분산역수 고정효과는 1.429다. “1.5”는 구 단위 요약에 가깝고 합산값과 6.2% 차이가 난다.
>
> 셋째, 이 차이는 방향이 있다. 구별 K는 보수 후보 득표율과 함께 커지고(스피어만 0.495, 로그 K 기울기 +0.295, p=2.0e-14), 구 규모와 득표율은 약한 음의 관계(ρ=−0.275)이므로 표 수 가중 합산이 낮아진다. 19대 구 단위에서도 방향이 같다(기울기 −0.238, p=3.3e-6).
>
> 넷째, 단위 수준의 K는 대부분 잡음이다. 19대 개표단위 13,949개의 미분류 문재인 표 중앙값은 17표이고 82%가 30표 미만이며, 그 구간의 관측 산포는 포아송 예측의 1.2배에 그친다(18대 구 단위는 규모 10분위에 따라 1.5–4.9배, I²=92.6%).
>
> 다섯째, 지표는 19대에서 끝난다. 20·21대 판독값에는 후보별 미분류 열이 없어 K를 만들 수 없다.

**검증 방법 (Verification method)**
> 모든 수치는 원자료에서 다시 계산했고, 계산 경로를 코드로 공개했다. ① K는 K열을 읽지 않고 네 카운트에서 계산한 뒤 공개값과 대조(최대 차 2.2e-16). ② 구별 산술 항등식 7종(분류기개표=분류+미분류, 총투표=분류기+수개표, 미분류계=후보별+무효 등) 검사, 251개 구 전부 실패 0. ③ 251개 구 합계(선거인수·투표수·박근혜·문재인·무효)를 선관위 투표구별 결과 파일과 대조 — 251/251 일치, 필드별 불일치 0, 전국 합계 30,721,459 동일. ④ 19대 CSV는 행구분(투표구·구시군소계·시도합계·전국요약)으로 재조립한 뒤에만 합계를 인용했고, 그대로 더하면 227,512,699표(전국의 6.99배)가 되는 중복 구조를 밝혔다. 하향식 구·시·군 합계+세종은 전국 행과 정확히 일치하고, 상향식 합계와의 차 2,159표는 봉화군 한 곳으로 특정했다. ⑤ 원자료 8종의 SHA-256을 기록하고, verify 스크립트가 JSON·그림·대시보드의 수치를 원자료에서 다시 계산해 대조한다. 검증할 수 없는 값은 채우지 않고 제외했다(0셀 616개 단위, 19대 전국 행의 0.80% 결손).

**무엇을 보여주는가 (What the analysis shows)**
> K는 “얼마인가”보다 “무엇에 대해 계산한 값인가”가 먼저 정해져야 하는 지표다. 단위(개표단위/구·시·군/전국), 가중(합산/평균), 분자 선택(문재인/홍준표)에 따라 같은 표가 0.63에서 1.59까지 움직인다. 이 사실을 적지 않은 채 선거 간 K를 비교하면, 비교하는 것은 실적이 아니라 계산 규칙이다. 그리고 20대 이후에는 그 열 자체가 없으므로 “2025년까지의 추세”는 지표의 추세가 아니다.

**공개 자료 (Additional public sources)**
> 없음 — 대회가 공개한 네 아카이브만 사용했다.

**발표 영상 (Optional presentation video)**
> ⚠️ 미제작. 필요하면 3분 이내로 만들 수 있다(대시보드 화면 녹화 + 해설).

---

## 2. 영어로 낼 때 (English submission)

**Entry title**
> K Is Not a Number Without a Unit: Recomputing and Reconciling the 18th–19th Presidential Election Ballot-Sorter Archives

**Team name / members**
> Junseong Park (individual) / Park, Junseong (1)

**Topic / Elections covered**
> 1. Ballot-sorter operation and K-value analysis → 18th (2012), 19th (2017); the 20th and 21st archives were checked for whether the metric exists at all (it does not).

**Analysis summary**
> The 2017 Project Boo explainer reports the 18th-election K as 1.5, and the number has since been quoted as a single value. This entry rebuilds K from the four raw counts in the published archives and asks which K it is.
>
> (1) All 251 district K values reproduce from their components (max abs. difference 2.2e-16). (2) The same ballots give 1.394 when pooled (95% bootstrap CI 1.335–1.456) and 1.481 when the 251 districts are averaged (1.455–1.507); the 0.087 gap has a paired-bootstrap interval of 0.034–0.140, which excludes zero. The median is 1.467 and the inverse-variance estimate 1.429. The quoted 1.5 is a district-level summary, 6.2% above the pooled figure.
>
> (3) The gap has a direction: district K rises with the conservative candidate's vote share (Spearman 0.495; log-K slope +0.295, p = 2.0e-14), while district size and that share are weakly negative (ρ = −0.275), so count-weighted pooling lowers the figure. The 19th election reproduces the direction at district level (slope −0.238, p = 3.3e-6).
>
> (4) At counting-unit scale K is mostly noise: the median unclassified Moon ballot count across 13,949 units is 17, 82% of units have fewer than 30, and their observed spread is only ~1.2× the Poisson prediction (18th districts: 1.5–4.9× across size deciles, I² = 92.6%).
>
> (5) The series ends at the 19th election: the 20th and 21st archives publish per-candidate classified, re-check and final columns but no per-candidate unclassified column, so K cannot be computed.

**Verification method**
> Every figure is recomputed from the published files and the code is public. K is computed from the four counts, never read from the K column, then compared with the published value (max difference 2.2e-16). Seven arithmetic identities are checked per district with zero failures. The 251 district totals (electors, turnout, Park, Moon, invalid) are matched to the NEC precinct file: 251/251 match, zero mismatches, identical national total (30,721,459). The 19th-election CSV is reassembled by row type before any total is quoted — summed naively it yields 227,512,699 ballots, 6.99× the national figure — and the 2,159-ballot residual between the top-down and bottom-up hierarchies is localised to Bonghwa-gun. SHA-256 hashes for all eight source files are recorded; `verify_520.py` re-derives the JSON, the figures and the dashboard numbers from the raw files. Values that could not be verified were excluded rather than imputed (616 units with a zero cell; the 0.80% of 19th-election ballots absent from the archive's national row).

**What it shows**
> For K, the question "on what unit, with what weights, with which candidate in the numerator" comes before "how large". The same ballots move between 0.63 and 1.59 across those choices, and after the 19th election the column no longer exists — so a "trend to 2025" would be a trend in a missing metric, not in counting.


**AI 사용 고지 (두 벌 공통)**
> 분석·코딩·문장 초안에 AI를 사용했습니다(가이드 3.7 허용). 제출물의 어떤 수치도 AI가 산출한 것이 아니며,
> 전부 원자료 CSV에서 `analysis/analyze_520.py`로 계산하고 `analysis/verify_520.py`가 같은 원자료에서
> 다시 계산해 대조합니다. 아카이브의 데이터 탐색 에이전트는 사용하지 않았습니다(3.7 — 에이전트 출력은 출처가 아님).

---

## 3. 제출물 링크 (Deliverable)

> ⚠️ **아직 공개하지 않았습니다.** 가이드 3.3은 *공개* GitHub 저장소 또는 공개 대시보드를 요구하고,
> 3.11은 제출물의 게시·홍보 동의를 받습니다. 즉 제출은 실명·공개가 전제입니다.
>
> 준비된 폴더: `documents/공모전-2026-12-신규520/03-출품/repo/` (32개 파일, 8.0MB)
> 권장 저장소 이름: `k-election-k-verification` (공개)
> 공개 후 URL 예: `https://github.com/jdaun213/k-election-k-verification`
> 대시보드: 저장소의 `dashboard/index.html` (GitHub Pages로 열면 공개 대시보드 URL이 된다)

## 4. 제출 전 본인이 정할 것

1. **공개 여부** — 저장소를 공개로 올릴지(실명·공개 게시에 동의하는지).
2. **연락 이메일** — 위 두 주소 중 무엇으로 받을지.
3. **영상 제작 여부** — 3분 이내 발표 영상(선택, 발표 10% 배점에 도움).
4. **문장 검토** — README의 한국어·영어 요약을 본인 말투로 다듬을지(그대로 내도 됨).
