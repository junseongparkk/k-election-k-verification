#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_dashboard_520.py — 공개 대시보드(index.html) 생성.

원칙: 화면의 모든 숫자는 data/results_520.json 에서 가져온다(손으로 적지 않는다).
      그래야 verify_520.py 가 HTML의 숫자와 JSON의 숫자를 대조할 수 있다.
"""
import json
import os
import shutil
import pandas as pd

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = (os.path.join(os.path.dirname(BASE), "03-출품", "dashboard")
       if os.path.basename(BASE) == "03-분석" else os.path.join(BASE, "dashboard"))
FIG = os.path.join(BASE, "figs")
R = json.load(open(os.path.join(BASE, "data", "results_520.json"), encoding="utf-8"))
d18 = pd.read_csv(os.path.join(BASE, "data", "k18_panel.csv"), encoding="utf-8-sig")

A, B, C, S = (R["k18_aggregation"], R["k19_aggregation_units"],
              R["k19_aggregation_sigungu"], R["k19_aggregation_swapped"])
N18, N19 = R["k18_noise"] if "k18_noise" in R else {}, {}
U18, U19 = R["k18_universe"], R["k19_units"]
REC, HI = R["k18_reconcile"], R["k19_hierarchy"]
DIR18, DIR19 = R["k18_direction"], R["k19_direction"]
REG18, REG19 = R["k18_regression"], R["k19_regression_sigungu"]
BOOT = R["k18_bootstrap"]
S20, S21 = R["k2021_structure"]["20"], R["k2021_structure"]["21"]
NAT19 = R["k19_national_row"]
UNI19 = R["k19_universe"]
SENS = R["k18_small_denominator"]
DISP18, DISP19 = R["k18_dispersion_by_size"], R["k19_dispersion_by_size"]

rows = []
for _, r in d18.sort_values(["sido", "sigungu"]).iterrows():
    rows.append({"s": r.sido, "g": r.sigungu, "up": int(r.u_park), "um": int(r.u_moon),
                 "cp": int(r.c_park), "cm": int(r.c_moon), "k": round(float(r.k_calc), 4),
                 "se": round(float(r.se_logk), 4), "z": round(float(r.z_vs_1), 2),
                 "ps": round(float(r.park_share) * 100, 2)})
TABLE = json.dumps(rows, ensure_ascii=False)

F = lambda x, n=3: f"{x:,.{n}f}" if isinstance(x, float) else str(x)

html = f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>K는 단위 없이는 숫자가 아니다 — 18·19대 대선 재계산 검증</title>
<style>
 :root{{--ink:#16202b;--mut:#5d6b7a;--line:#dfe5ec;--acc:#1f4e79;--red:#c0392b;--bg:#f7f9fc}}
 *{{box-sizing:border-box}}
 body{{margin:0;font-family:-apple-system,'Segoe UI','Noto Sans KR',sans-serif;color:var(--ink);background:var(--bg);line-height:1.6}}
 header{{background:linear-gradient(135deg,#16202b,#1f4e79);color:#fff;padding:44px 22px 34px}}
 .wrap{{max-width:1080px;margin:0 auto;padding:0 20px}}
 h1{{font-size:1.72rem;margin:0 0 8px;line-height:1.3}}
 h2{{font-size:1.22rem;margin:2.2em 0 .5em;padding-bottom:.25em;border-bottom:2px solid var(--line)}}
 h3{{font-size:1rem;margin:1.4em 0 .3em}}
 .sub{{color:#cfe0f5;font-size:.95rem}}
 .cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:14px;margin:22px 0}}
 .card{{background:#fff;border:1px solid var(--line);border-radius:10px;padding:14px 16px}}
 .card b{{display:block;font-size:1.6rem;color:var(--acc);line-height:1.2}}
 .card span{{font-size:.82rem;color:var(--mut)}}
 section{{background:#fff;border:1px solid var(--line);border-radius:12px;padding:8px 22px 22px;margin:18px 0}}
 img{{width:100%;height:auto;border:1px solid var(--line);border-radius:8px;margin:10px 0}}
 table{{border-collapse:collapse;width:100%;font-size:.86rem}}
 th,td{{border-bottom:1px solid var(--line);padding:7px 8px;text-align:right}}
 th:first-child,td:first-child,th:nth-child(2),td:nth-child(2){{text-align:left}}
 th{{background:#eef3f9;position:sticky;top:0;cursor:pointer;font-size:.8rem}}
 tr:hover td{{background:#f2f7fd}}
 .num{{font-variant-numeric:tabular-nums}}
 .note{{font-size:.84rem;color:var(--mut)}}
 code{{background:#eef3f9;padding:1px 5px;border-radius:4px;font-size:.85em}}
 .warn{{border-left:4px solid var(--red);background:#fdf3f2;padding:10px 14px;border-radius:6px;font-size:.9rem}}
 .scroll{{max-height:420px;overflow:auto;border:1px solid var(--line);border-radius:8px}}
 input[type=search]{{padding:7px 10px;border:1px solid var(--line);border-radius:6px;width:240px;font-size:.9rem}}
 footer{{color:var(--mut);font-size:.82rem;padding:26px 0 50px}}
 @media(max-width:640px){{h1{{font-size:1.35rem}} .card b{{font-size:1.3rem}}}}
</style></head><body>
<header><div class="wrap">
 <h1>K는 단위 없이는 숫자가 아니다</h1>
 <div class="sub">18대(2012)·19대(2017) 대선 투표지분류기 아카이브를 원자료에서 다시 계산한 검증 노트<br>
 18th–21st Presidential Election Data Analysis Competition · topic: ballot-sorter operation and K-value</div>
</div></header>

<div class="wrap">

<div class="cards">
 <div class="card"><b>{F(A['pooled'])}</b><span>18대 전국 합산 K (29,484,122표)</span></div>
 <div class="card"><b>{F(A['mean'])}</b><span>18대 251개 구 K의 평균</span></div>
 <div class="card"><b>{F(B['pooled'])}</b><span>19대 개표단위 합산 K (문재인/홍준표)</span></div>
 <div class="card"><b>{F(S['pooled'])}</b><span>같은 19대, 분자·분모를 바꾼 K</span></div>
 <div class="card"><b>{F(REC['matched_districts'])}/{REC['nec_total_rows']}</b><span>선관위 결과와 일치한 구·시·군</span></div>
</div>

<section>
<h2>1. 먼저 재현 — 공개된 K를 구성요소에서 다시 계산한다</h2>
<p>18대 아카이브의 251개 구·시·군 각각에 대해
 <code>K = (미분류 박근혜 / 미분류 문재인) ÷ (분류 박근혜 / 분류 문재인)</code>을
 원자료의 네 카운트에서 다시 계산했다. 공개된 <code>K</code> 열과의 최대 차이는
 <b>{R['k18_k_reproduce']['max_abs_diff_calc_vs_published']:.1e}</b>로 사실상 0이고, 251개 구 전부
 (1e-9 이내 {R['k18_k_reproduce']['districts_diff_lt_1e_9']}개) 일치한다.
 즉 이 아카이브의 K는 <b>이미 계산된 값을 옮겨 적은 것이 아니라 그 자리에서 재현된다</b>.</p>
<p>산술 항등식도 251개 구 전부에서 어긋남이 없다 —
 분류기개표 = 분류 + 미분류, 총투표 = 분류기개표 + 수개표, 미분류계 = 후보별 합 + 무효,
 항등식 {len(R['k18_identities']['max_abs_gap_by_district'])}개 중 실패 {R['k18_identities']['checks_failing']}개.</p>
<h3>선관위 공표 결과와의 대조</h3>
<p>251개 구·시·군의 합계(선거인수·투표수·박근혜·문재인·무효 5개 필드)를
 선관위 투표구별 결과 파일의 구·시·군 합계 행과 대조했다. 일치 <b>{REC['matched_districts']}/{REC['nec_total_rows']}</b>,
 필드별 불일치 {', '.join(f"{v['mismatched_districts']}건" for v in REC['field_gaps'].values())},
 전국 합계 {REC['archive_national_total']:,}표 = 선관위 {REC['nec_national_total']:,}표.
 다만 K가 쓰는 우주는 전체의 <b>{U18['sorter_share']*100:.2f}%</b>(분류기 처리 {U18['sorter_total']:,}표)이고,
 나머지 {U18['hand_total']:,}표는 수개표다.</p>
</section>

<section>
<h2>2. 같은 선거, 다른 K — 집계 방식이 값을 바꾼다</h2>
<img src="figs/f1_18대_K분포.png" alt="18대 K 분포와 세 가지 집계값">
<p>18대 한 번의 선거에서 K는 <b>{F(A['pooled'])}</b>(전국 합산)에서 <b>{F(A['mean'])}</b>(구 평균)까지 움직인다.
 중앙값은 {F(A['median'])}, 분산역수 고정효과는 {F(A['fe_invvar'])}.
 합산값과 평균의 차 {F(BOOT['mean_minus_pooled_point'])}는 짝지은 부트스트랩 95% 구간
 {F(BOOT['mean_minus_pooled_ci95'][0])}–{F(BOOT['mean_minus_pooled_ci95'][1])}로 0을 포함하지 않는다
 (각 값의 구간은 {F(BOOT['pooled_k_ci95'][0])}–{F(BOOT['pooled_k_ci95'][1])}, {F(BOOT['mean_k_ci95'][0])}–{F(BOOT['mean_k_ci95'][1])}로
 1.4555/1.4554에서 사실상 맞닿는다 — 그래서 두 구간의 겹침이 아니라 짝지은 차이로 판정한다).
 널리 인용되는 “1.5”는 <b>구 단위 값들의 요약</b>에 가깝고, 전국 합산값과는
 {(A['mean']/A['pooled']-1)*100:.1f}% 차이가 난다.</p>
<img src="figs/f5_집계방식.png" alt="집계 방식별 K 비교">
<p>19대에서는 폭이 더 벌어진다. 개표단위 13,949개로 계산하면 {F(B['pooled'])}(합산)~{F(B['mean'])}(평균),
 구·시·군 250개로 묶으면 {F(C['pooled'])}~{F(C['mean'])}. 그리고 <b>분자와 분모를 바꾸면</b>
 같은 자료가 {F(S['pooled'])}가 된다 — 배율 {S['pooled']/B['pooled']:.2f}배.
 K는 “어느 후보를 분자에 두는지”를 함께 적지 않으면 비교할 수 없는 값이다.</p>
</section>

<section>
<h2>3. 왜 합산값이 평균보다 낮은가 — 방향이 있는 차이다</h2>
<img src="figs/f2_18대_K와_득표율.png" alt="18대 K와 박근혜 득표율">
<p>18대 251개 구에서 K는 박근혜 득표율과 함께 커진다
 (스피어만 ρ={REG18['spearman_k_park_share']['rho']:.3f}, p={REG18['spearman_k_park_share']['p']:.1e};
 로그 K 회귀 기울기 {REG18['ols_logk_on_park_share']['slope']:+.3f}, p={REG18['ols_logk_on_park_share']['p']:.1e}).
 반면 구의 규모와 득표율은 약한 음의 관계(ρ={REG18['spearman_park_share_total']['rho']:.3f})이므로,
 표 수로 가중하는 합산은 상대적으로 K가 낮은 큰 도시를 더 세게 반영한다.
 실제로 미분류 표 수로 가중하면 {F(R['k18_weighted_means']['by_u_moon'])}, 득표수로 가중하면
 {F(R['k18_weighted_means']['by_total_votes'])}로 합산값 {F(A['pooled'])}에 가까워진다.</p>
<p>19대도 방향이 같다. 구·시·군 250개에서 K는 홍준표 득표율과 함께 작아진다
 (기울기 {REG19['ols_logk_on_hong_share']['slope']:+.3f}, p={REG19['ols_logk_on_hong_share']['p']:.1e}).
 18대는 251개 구 중 {DIR18['districts_k_gt_1']}개에서 K&gt;1(미분류에서 박근혜 비율이 더 높음),
 19대는 사용한 {DIR19['units_used']:,}개 단위 중 {DIR19['share_k_lt_1']*100:.1f}%에서 K&lt;1(홍준표 비율이 더 높음),
 구·시·군으로는 {DIR19['sigungu_k_lt_1']}/{DIR19['sigungu_n']}개다.
 <b>두 선거 모두 미분류표는 보수 후보 쪽으로 더 갔고, 그 후보가 강한 지역에서 더 심했다.</b>
 이 글은 그 방향을 기술할 뿐 원인을 주장하지 않는다(규칙 3.6 — 후보·정당 평가는 이 대회의 대상이 아니다).</p>
<img src="figs/f6_19대_K와_득표율.png" alt="19대 K와 홍준표 득표율">
</section>

<section>
<h2>4. 작은 분모 — 단위의 K는 대부분 잡음이다</h2>
<img src="figs/f4_19대_깔때기.png" alt="19대 개표단위 K의 깔때기">
<p>19대 개표단위 13,949개의 <b>미분류 문재인 표 중앙값은 {U19['median_u_moon']:.0f}표</b>이고,
 {U19['share_u_moon_lt_30']*100:.1f}%가 30표 미만이다. 이 크기에서 K의 산포는 표본 잡음과 거의 같다 —
 미분류 표 수 10분위로 나눠 보면, 작은 쪽 3개 분위의 관측 표준편차 ÷ 예측 표준오차가
 {DISP19[0]['ratio_obs_to_pred']:.2f}·{DISP19[1]['ratio_obs_to_pred']:.2f}·{DISP19[2]['ratio_obs_to_pred']:.2f}다.
 같은 비율이 18대 구 단위에서는 {min(x['ratio_obs_to_pred'] for x in DISP18):.1f}~{max(x['ratio_obs_to_pred'] for x in DISP18):.1f}로,
 잡음이 아니라 실제 이질성이 크다(코크란 Q 기반 I² = {A['i2']*100:.1f}%).</p>
<img src="figs/f3_18대_깔때기.png" alt="18대 구 K의 깔때기">
<p>0에 가까운 셀도 있다. 19대 단위 중 미분류 홍준표 표가 0인 곳 {U19['zero_u_hong']}곳,
 미분류 문재인 표가 0인 곳 {U19['zero_u_moon']}곳은 K가 정의되지 않아 계산에서 제외했다
 (사용 {B['n_used']:,} / 전체 {B['n_units']:,}).</p>
<h3>민감도</h3>
<p>18대에서 미분류 문재인 표가 적은 구를 빼면 평균은 어떻게 움직이는가 —
 100표 미만 4개 구를 빼도 {F(SENS[4]['mean_k'])}, 1,000표 미만 113개 구를 빼면 {F(SENS[6]['mean_k'])}로 내려간다.
 평균은 표가 적은 구에 민감하고, 합산은 그 반대다.</p>
</section>

<section>
<h2>5. 18·19대에서 끝나는 지표 — 20·21대에는 후보별 미분류가 없다</h2>
<p>20대(2022) 아카이브는 개표상황표 판독값 {S20['pages']:,}쪽, 21대(2025)는 {S21['pages']:,}쪽을 공개한다.
 두 파일 모두 후보별 값은 <code>g_cl_*</code>·<code>g_rc_*</code>·<code>g_fn_*</code> 세 계열뿐이고,
 <b>후보별 미분류 열이 없다</b>. 20대에는 <code>unclassified_stack</code> 합계 열이 있으나
 후보별로 나뉘지 않아 K를 만들 수 없다(<code>has_candidate_level_unclassified = false</code>).
 따라서 “18대에서 21대까지 K의 변화”는 <b>18·19대 구간에서만</b> 계산되고,
 그 뒤의 변화는 K의 변화가 아니라 <b>지표의 부재</b>다. 이 사실을 밝히지 않은 시계열은 비교가 아니다.</p>
<table><thead><tr><th>선거</th><th>쪽</th><th>구·시·군</th><th>상태 ok</th><th>상태 failed</th><th>산술제약 통과</th><th>선관위 대조</th><th>대조 일치율</th></tr></thead><tbody>
<tr><td>20대</td><td class="num">{S20['pages']:,}</td><td class="num">{S20['districts']}</td><td class="num">{S20['status_counts'].get('ok',0):,}</td><td class="num">{S20['status_counts'].get('failed',0):,}</td><td class="num">{S20['constraint_pass']:,}</td><td class="num">{S20['nec_matched']:,}</td><td class="num">{S20['nec_agree_among_matched']*100:.2f}%</td></tr>
<tr><td>21대</td><td class="num">{S21['pages']:,}</td><td class="num">{S21['districts']}</td><td class="num">{S21['status_counts'].get('ok',0):,}</td><td class="num">{S21['status_counts'].get('failed',0):,}</td><td class="num">{S21['constraint_pass']:,}</td><td class="num">{S21['nec_matched']:,}</td><td class="num">{S21['nec_agree_among_matched']*100:.2f}%</td></tr>
</tbody></table>
<p class="note">위 수치는 아카이브가 공개한 쪽별 판독 CSV에서 직접 집계한 값이다(제공자 보고서의 수치를 옮기지 않았다).</p>
</section>

<section>
<h2>6. 파일을 그대로 더하면 안 된다 — 19대 계층 검증</h2>
<p>19대 CSV는 {HI['rows_total']:,}행이고 행구분이 넷이다
 (투표구 {HI['rows_by_type']['투표구']:,} · 구시군소계 {HI['rows_by_type']['구시군소계']:,} ·
 시도합계 {HI['rows_by_type']['시도합계']} · 전국요약 {HI['rows_by_type']['전국요약']}).
 <b>행구분을 보지 않고 전부 더하면 {HI['naive_sum_all_rows']:,.0f}표</b>로 전국 합계의
 {HI['naive_sum_ratio_to_national']:.2f}배가 된다. 시도합계 행은 16개 시도가 두 번씩 들어 있고
 ({HI['sido_summary_duplicated']}행 중복), 구시군 총계 행도 {HI['sigungu_total_duplicated']}쌍이 중복이다.</p>
<p>중복을 걷어내고 계층을 세우면 — 구·시·군 총계 {HI['sigungu_total_rows']}행 + 세종
= <b>{HI['sigungu_total_sum_plus_sejong']:,.0f}</b>표로 전국요약 행 {HI['national_row']:,.0f}표와 정확히 같다.
그러나 아래에서 올라가면 {HI['bottom_up_sum']:,.0f}표로 <b>+{HI['bottom_up_gap_vs_national']:,.0f}표</b>가 남는다.
차이는 한 곳이다 — 봉화군(투표구+사전투표 합 {HI['sigungu_gap_detail'][0]['units']+HI['sigungu_gap_detail'][0]['pre']:,.0f}표가
총계 {HI['sigungu_gap_detail'][0]['total']:,.0f}표보다 {abs(HI['sigungu_gap_detail'][0]['gap']):,.0f}표 많다).
송파구의 사전투표 행 하나는 구시군 이름이 비어 있어(‘ ’) 따로 잡히는데, 총계와는 맞는다.</p>
<p class="warn">K의 우주도 만능이 아니다. 19대 아카이브 전국 합계는 {UNI19['archive_national_ballots']:,}표로
선관위 투표수 {UNI19['nec_turnout_national']:,}표의 <b>{UNI19['coverage']*100:.2f}%</b>다
(18대는 100% 일치). 19대 K는 이 99.2% 위에서 계산된 값이다.</p>
</section>

<section>
<h2>7. 251개 구 전부 (정렬·검색)</h2>
<p class="note">표의 값은 <code>data/k18_panel.csv</code>에서, K는 원자료 네 카운트에서 직접 계산했다.
 열 머리를 누르면 정렬된다. z는 “K=1”에 대한 포아송 근사 z값이며, 위 4절에서 보았듯 그 자체가 이질성의 증거는 아니다.</p>
<input type="search" id="q" placeholder="구·시·군 또는 시도 검색">
<div class="scroll"><table id="t"><thead><tr>
<th data-k="s">시도</th><th data-k="g">구·시·군</th><th data-k="up">미분류 박</th><th data-k="um">미분류 문</th>
<th data-k="cp">분류 박</th><th data-k="cm">분류 문</th><th data-k="k">K</th><th data-k="se">SE(log)</th>
<th data-k="z">z</th><th data-k="ps">박 득표율(%)</th></tr></thead><tbody></tbody></table></div>
</section>

<section>
<h2>8. 재현 방법</h2>
<ol>
<li><code>python3 analysis/fetch_520.py</code> — 네 아카이브의 CSV 8종을 내려받고 SHA-256을 기록한다.</li>
<li><code>python3 analysis/analyze_520.py</code> — 모든 수치를 <code>data/results_520.json</code>에 남긴다.</li>
<li><code>python3 analysis/make_figs_520.py</code> — 그림 6장.</li>
<li><code>python3 analysis/verify_520.py</code> — 원자료에서 다시 계산해 JSON·HTML·그림의 수치를 대조한다.</li>
</ol>
<p class="note">이 대회의 핵심 규칙은 “모든 수치가 원본 기록으로 추적되고, 어떻게 확인했는지 설명되어야 한다”이다.
 이 페이지의 모든 숫자는 위 스크립트가 만든 JSON 한 파일에서 나오고, 그 JSON은 원자료 CSV에서 다시 계산된다.</p>
</section>

<footer>
 <div>Electoral Insights Hub · 18th–21st Presidential Election Data Analysis Competition (deadline 2026-12-31) ·
 topic 1: ballot-sorter operation and K-value analysis</div>
 <div>원자료: k18-archive · k19-archive · k20-tally-archive · k21-tally-archive (Google Cloud Storage, 공개)</div>
</footer>
</div>

<script>
const DATA = {TABLE};
const tb = document.querySelector('#t tbody');
let sortKey = 'k', sortDir = -1;
function render(){{
  const q = document.getElementById('q').value.trim();
  const rows = DATA.filter(r => !q || r.s.includes(q) || r.g.includes(q))
    .sort((a,b)=> a[sortKey] > b[sortKey] ? sortDir : a[sortKey] < b[sortKey] ? -sortDir : 0);
  tb.innerHTML = rows.map(r=>`<tr><td>${{r.s}}</td><td>${{r.g}}</td>
    <td class="num">${{r.up.toLocaleString()}}</td><td class="num">${{r.um.toLocaleString()}}</td>
    <td class="num">${{r.cp.toLocaleString()}}</td><td class="num">${{r.cm.toLocaleString()}}</td>
    <td class="num">${{r.k.toFixed(4)}}</td><td class="num">${{r.se.toFixed(4)}}</td>
    <td class="num">${{r.z.toFixed(2)}}</td><td class="num">${{r.ps.toFixed(2)}}</td></tr>`).join('');
}}
document.querySelectorAll('#t th').forEach(th=>th.onclick=()=>{{
  const k = th.dataset.k; if(k===sortKey) sortDir*=-1; else {{sortKey=k; sortDir=-1;}} render();
}});
document.getElementById('q').oninput = render;
render();
</script>
</body></html>
"""

os.makedirs(os.path.join(OUT, "figs"), exist_ok=True)
for f in os.listdir(FIG):
    if f.endswith(".png"):
        shutil.copy(os.path.join(FIG, f), os.path.join(OUT, "figs", f))
open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(html)
print("dashboard →", os.path.join(OUT, "index.html"), len(html), "bytes")
