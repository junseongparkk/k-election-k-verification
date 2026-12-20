#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_report_651.py — v2 분석 보고서 PDF(A4, 한국어) 생성."""
import json
import os
import re
from xml.sax.saxutils import escape

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                                Image, PageBreak, KeepTogether, HRFlowable)

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(HERE))
ROOT = os.path.dirname(BASE)
DATA = os.path.join(BASE, "03-분석", "data")
FIG = os.path.join(BASE, "03-분석", "figs")
OUT = os.path.join(BASE, "04-보고서", "651_분석보고서.pdf")

R = json.load(open(os.path.join(DATA, "results_651.json"), encoding="utf-8"))
NEC = R["nec_official"]; MOIS = R["mois_official"]
K18 = R["k18_v2"]; K19 = R["k19_v2"]; AUD = R["audit"]; V1 = R["v1_reproduced"]

def _find_font(family, candidates):
    """Locate a CJK font from the environment, common system paths, or fontconfig."""
    for c in [os.environ.get("KR_FONT")] + candidates:
        if c and os.path.exists(c):
            return c
    try:
        from matplotlib import font_manager
        return font_manager.findfont(family, fallback_to_default=False)
    except Exception:
        return None


FONT = _find_font("Noto Sans CJK KR", [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJKkr-Regular.otf",
    "/usr/share/fonts/truetype/noto/NotoSansCJKkr-Regular.ttf",
    "/usr/share/fonts/google-noto-cjk/NotoSansCJK-Regular.ttc",
    "/System/Library/Fonts/AppleSDGothicNeo.ttc",
    "C:/Windows/Fonts/malgun.ttf",
])
SERIF = _find_font("Noto Serif CJK KR", [
    "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
    "/usr/share/fonts/opentype/noto/NotoSerifCJKkr-Regular.otf",
    "/usr/share/fonts/truetype/noto/NotoSerifCJKkr-Regular.ttf",
    "/usr/share/fonts/google-noto-cjk/NotoSerifCJK-Regular.ttc",
])
if not FONT:
    raise SystemExit("No Korean font found. Set KR_FONT to a .ttf or .otf file.")
pdfmetrics.registerFont(TTFont("NotoKR", FONT))
if SERIF and os.path.exists(SERIF):
    pdfmetrics.registerFont(TTFont("NotoSerifKR", SERIF))
    HEAD_FONT = "NotoSerifKR"
else:
    HEAD_FONT = "NotoKR"

NAVY = colors.HexColor("#1f4e79")
ACC = colors.HexColor("#b5651d")
GREY = colors.HexColor("#555555")
LIGHT = colors.HexColor("#eef2f7")
RED = colors.HexColor("#c0392b")
GREEN = colors.HexColor("#1e8449")

W, H = A4
ML, MR, MT, MB = 17 * mm, 17 * mm, 16 * mm, 18 * mm


def st(name, **kw):
    d = dict(fontName="NotoKR", fontSize=9.4, leading=14.2, textColor=colors.HexColor("#1a1a1a"),
             alignment=TA_JUSTIFY, wordWrap="CJK")
    d.update(kw)
    return ParagraphStyle(name, **d)


S_TITLE = st("title", fontName=HEAD_FONT, fontSize=25, leading=32, alignment=TA_CENTER, textColor=NAVY)
S_SUB = st("sub", fontSize=12.5, leading=18, alignment=TA_CENTER, textColor=GREY)
S_KICK = st("kick", fontSize=10, leading=14, alignment=TA_CENTER, textColor=ACC)
S_H1 = st("h1", fontName=HEAD_FONT, fontSize=15.5, leading=21, textColor=NAVY, spaceBefore=6, spaceAfter=5)
S_H2 = st("h2", fontName="NotoKR", fontSize=11.4, leading=16, textColor=NAVY, spaceBefore=7, spaceAfter=3)
S_H3 = st("h3", fontSize=9.8, leading=14, textColor=ACC, spaceBefore=4, spaceAfter=1)
S_BODY = st("body", spaceAfter=3.5)
S_SMALL = st("small", fontSize=8.2, leading=11.6, textColor=GREY)
S_CAP = st("cap", fontSize=8.2, leading=11.2, textColor=GREY, alignment=TA_CENTER, spaceAfter=5)
S_CELL = st("cell", fontSize=8.0, leading=10.8, alignment=TA_JUSTIFY)
S_CELLC = st("cellc", fontSize=8.0, leading=10.8, alignment=TA_CENTER)
S_HEAD = st("head", fontSize=8.2, leading=11, textColor=colors.white, alignment=TA_CENTER)
S_SMALLCELL = st("scell", fontSize=7.4, leading=9.8, alignment=TA_JUSTIFY)
S_SMALLC = st("scellc", fontSize=7.4, leading=9.8, alignment=TA_CENTER)
S_HEADSM = st("headsm", fontSize=7.6, leading=10, textColor=colors.white, alignment=TA_CENTER)


ALLOWED = re.compile(r"</?(?:b|i|br/?|sub|super)>")


def safe(txt):
    """<b>·<br/> 같은 허용 태그만 남기고 나머지 <·>·&는 XML 이스케이프한다."""
    txt = str(txt)
    out, pos = [], 0
    for m in ALLOWED.finditer(txt):
        out.append(escape(txt[pos:m.start()]))
        out.append(m.group(0))
        pos = m.end()
    out.append(escape(txt[pos:]))
    return "".join(out)


def P(txt, style=S_BODY):
    return Paragraph(safe(txt), style)


def fmt(x, n=4):
    return f"{x:,.{n}f}" if isinstance(x, float) else f"{x:,}"


def pct(x, n=1):
    return f"{x*100:.{n}f}%"


def table(rows, colw, header=True, small=False, align_center_cols=None, zebra=True):
    cs = S_SMALLC if small else S_CELLC
    cl = S_SMALLCELL if small else S_CELL
    ch = S_HEADSM if small else S_HEAD
    data = []
    for i, r in enumerate(rows):
        line = []
        for j, c in enumerate(r):
            stl = ch if (header and i == 0) else (cs if (align_center_cols and j in align_center_cols) else cl)
            if not (header and i == 0) and j == 0:
                stl = st("c0", fontName="NotoKR", fontSize=stl.fontSize, leading=stl.leading, textColor=NAVY)
            line.append(Paragraph(safe(str(c)), stl))
        data.append(line)
    t = Table(data, colWidths=colw, repeatRows=1 if header else 0, hAlign="LEFT")
    cmds = [
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LINEBELOW", (0, 0), (-1, 0), 0.7, NAVY),
        ("LINEBELOW", (0, -1), (-1, -1), 0.4, colors.HexColor("#bbbbbb")),
        ("TOPPADDING", (0, 0), (-1, -1), 2.4), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.4),
        ("LEFTPADDING", (0, 0), (-1, -1), 3.5), ("RIGHTPADDING", (0, 0), (-1, -1), 3.5),
    ]
    if header:
        cmds += [("BACKGROUND", (0, 0), (-1, 0), NAVY)]
    if zebra:
        for i in range(1 if header else 0, len(data)):
            if (i % 2 == 0):
                cmds.append(("BACKGROUND", (0, i), (-1, i), LIGHT))
    cmds += [("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#c9d3df"))]
    t.setStyle(TableStyle(cmds))
    return t


def fig_block(name, caption, width_mm=164):
    path = os.path.join(FIG, name)
    im = PILImage.open(path)
    w, h = im.size
    wpdf = width_mm * mm
    img = Image(path, width=wpdf, height=wpdf * h / w)
    return KeepTogether([img, Spacer(1, 1.5 * mm), P(caption, S_CAP)])


def rule():
    return HRFlowable(width="100%", thickness=0.6, color=colors.HexColor("#c9d3df"), spaceBefore=2, spaceAfter=4)


# ====================================================================== 내용
story = []

# ---------------------------------------------------------------- 표지
story += [Spacer(1, 34 * mm)]
story += [P("18–21대 대선 데이터 분석 컴피티션 · v2 교차검증·감사 보고서", S_KICK)]
story += [Spacer(1, 8 * mm)]
story += [P("「K는 단위 없이는<br/>숫자가 아니다」 — v2", S_TITLE)]
story += [Spacer(1, 5 * mm)]
story += [P("18·19대 대선 투표지분류기 아카이브 재계산,<br/>1차 공식 출처 대조, 통계 감사", S_SUB)]
story += [Spacer(1, 14 * mm)]

cover_rows = [
    ["항목", "내용"],
    ["대회", "18–21대 대선 데이터 분석 컴피티션 (Electoral Insights Hub / OhMyCode LLC)"],
    ["주제", "① 투표지분류기 운영과 K값 분석 · 대상 선거 18대(2012)·19대(2017) + 20·21대 지표 부재 확인"],
    ["마감 / 발표", "2026-12-31(목) / 2027-01-15(금) · 참가비 0원 · 개인 참가 · 자격 요건 문면 0건"],
    ["이 보고서", "v1의 원자료·산출물(110파일)은 그대로 두고 그 위에 쌓은 v2. 공개판은 내부 작업 메모와 개인 연락처만 정리했다."],
    ["v1 대비", "정정 5건 · 보완 4건 · 신규 분석 6묶음 · 도판 9장(300 dpi) · 1차 공식 출처 8파일 전수 대조"],
    ["검증", "verify_651_upgrade.py FAIL 0 (06-증빙/검증결과.md) · v1 verify_520.py 재실행 75 PASS / 0 FAIL"],
    ["상태", "v2 제출본(2026-12-17) · 이후 v3(영문 보고서·부록·영상)·v3.1(해석 보강)로 확장"],
]
story += [table(cover_rows, [28 * mm, 136 * mm], small=False, align_center_cols=[0])]
story += [Spacer(1, 12 * mm)]
story += [P("2026-12-17 · Junseong Park · <b>모든 수치는 원자료에서 재계산</b>", S_KICK)]
story += [PageBreak()]

# ---------------------------------------------------------------- 0. 요약
story += [P("0. 한 장 요약 — v2가 바꾼 것과 바꾸지 않은 것", S_H1), rule()]
story += [P(
    "v1의 결론은 그대로다. 같은 표가 집계 방식에 따라 18대 K를 <b>1.394(전국 합산)</b>에서 "
    "<b>1.481(251개 구 평균)</b>까지 움직이게 하고, 그 차 0.087은 짝지은 95% 구간 "
    f"<b>[{K18['bootstrap']['mean_minus_pooled_ci95'][0]:.4f}, {K18['bootstrap']['mean_minus_pooled_ci95'][1]:.4f}]</b>로 0을 포함하지 않는다. "
    "19대에서도 같은 집계 의존성이 반복되고(구·시군 평균−합산 <b>+6.08%</b> vs 18대 <b>+6.24%</b>), 20·21대에는 후보별 미분류 열이 없어 "
    "K 자체를 만들 수 없다. "
    "v2는 여기에 <b>1차 공식 출처 8파일 전수 대조</b>(NEC 개표 XLSX 4종·행안부 주민등록인구 4종)와 "
    "<b>통계 감사·신규 검정</b>을 더했다. 감사에서 v1의 수치·논리 오류 <b>5건</b>을 찾아 정정하고 4건을 보완했다. "
    "핵심 결론 중 바뀐 것은 없다 — 오히려 더 좁고 정확해졌다.", S_BODY)]
story += [Spacer(1, 2 * mm)]

sum_rows = [
    ["#", "항목", "v2 값", "성격"],
    ["1", "NEC 공식 개표 XLSX 4종 vs 아카이브 결과 CSV", f"{NEC['total_rows_compared']:,}행 · {NEC['numeric_fields_compared']:,} 숫자 셀 · 불일치 0", "신규 검증"],
    ["2", "18대 구 K 재현", f"{V1['k18_districts']}/251 · 최대차 {V1['k18_max_abs_diff']:.2e}", "재현"],
    ["3", "18대 합산 / 구 평균 / 중앙값", f"{K18['aggregation']['pooled']:.4f} / {K18['aggregation']['mean']:.4f} / {K18['aggregation']['median']:.4f}", "재현"],
    ["4", "구 평균−합산 차 (짝지은 95%)", f"{K18['aggregation']['mean_minus_pooled']:.4f} [{K18['bootstrap']['mean_minus_pooled_ci95'][0]:.4f}, {K18['bootstrap']['mean_minus_pooled_ci95'][1]:.4f}]", "재현"],
    ["5", "랜덤효과 요약 K / 예측구간", f"{K18['random_effects']['re_k']:.4f} [{K18['random_effects']['re_ci95_k'][0]:.3f}, {K18['random_effects']['re_ci95_k'][1]:.3f}] · PI [{K18['random_effects']['prediction_interval_k'][0]:.3f}, {K18['random_effects']['prediction_interval_k'][1]:.3f}]", "신규"],
    ["6", "차 0.087의 분해", f"가중 {K18['decomposition']['weighting_share']*100:.1f}% ({K18['decomposition']['weighting_part']:.4f}) · 비율 {100-K18['decomposition']['weighting_share']*100:.1f}% ({K18['decomposition']['ratio_part']:.4f}, 0 포함)", "신규"],
    ["7", "19대 구·시군 평균−합산", f"+{K19['sigungu']['relative_gap']*100:.2f}% [{K19['sigungu']['mean_minus_pooled_ci95'][0]:.4f}, {K19['sigungu']['mean_minus_pooled_ci95'][1]:.4f}] (n=250)", "신규"],
    ["8", "18↔19 정렬 기울기 (보수/진보)", f"+{K18['regression']['ols_logk_on_share']['slope']:.3f} vs +{K19['aligned_regression']['slope']:.3f} · 차이 p={K19['interaction_18_vs_19']['p']:.2f}", "신규"],
    ["9", "시도 내 기울기 (18대 / 19대)", f"{K18['regression']['province_fe_share_only']['slope']:+.3f} (p={K18['regression']['province_fe_share_only']['p']:.2f}) / {K19['within_province']['slope']:+.3f} (p={K19['within_province']['p']:.1e})", "보완"],
    ["10", "19대 유효단위 K<1", f"{AUD['k19_share_lt_1']['valid_share']*100:.2f}% ({AUD['k19_share_lt_1']['valid_count']:,}/{AUD['k19_share_lt_1']['valid_n']:,}) · 전체 기준 {AUD['k19_share_lt_1']['all_share']*100:.2f}%", "정정"],
    ["11", "19대 미분류 문재인 중앙값 · <30표", f"{V1['k19_median_u_moon']:.0f}표 · {V1['k19_share_u_moon_lt_30']*100:.2f}% (13,949단위)", "재현"],
    ["12", "제외 616단위의 구성", f"0셀 {AUD['k19_dropped_breakdown']['zero_cell_union']} + 결측 {AUD['k19_dropped_breakdown']['missing_count_union']} = {AUD['k19_dropped_breakdown']['dropped_total']}", "정정"],
    ["13", "분산비(관측 SD ÷ √기대분산) 보정", f"19대 소분모 3분위 {AUD['v1_dispersion_vs_corrected']['19_corrected_first3'][0]:.3f}·{AUD['v1_dispersion_vs_corrected']['19_corrected_first3'][1]:.3f}·{AUD['v1_dispersion_vs_corrected']['19_corrected_first3'][2]:.3f} · 18대 {AUD['v1_dispersion_vs_corrected']['18_corrected_range'][0]:.2f}–{AUD['v1_dispersion_vs_corrected']['18_corrected_range'][1]:.2f}", "정정"],
    ["14", "선거인수 ÷ 주민등록인구 (4개 선거)", " → ".join(f"{MOIS['elections'][e]['electors_share_of_population']*100:.1f}%" for e in ("18", "19", "20", "21")) + " · 501/501구 <1", "신규"],
    ["15", "20·21대 후보별 미분류 열", "0 · 0 (판독 17,377쪽 / 18,965쪽)", "재현"],
    ["16", "v1 데이터 SHA-256 동일 / v1 verify 재실행", "공개 정리 문서 제외 / 75 PASS · 0 FAIL", "검증"],
]
story += [table(sum_rows, [7 * mm, 47 * mm, 96 * mm, 14 * mm], small=True, align_center_cols=[0, 3])]
story += [Spacer(1, 1.5 * mm)]
story += [P("<b>정정 목록(§1.2):</b> ① 19대 K<1 비율 86.7%→86.15%(유효 기준) ② '0셀 616'→0셀 588+결측 28 "
            "③ 분산비 분모(중앙 SE→√기대분산) ④ 고정효과 1.4287을 요약으로 제시→랜덤효과 1.4667 ⑤ 19대 합산의 분모 혼용(전체 0.6270 vs 유효 0.6209). "
            "<b>보완:</b> ① 방향의 시도 간/시도 내 층위 ② 19대 기울기 부호 정렬(+0.238) ③ '1.5'의 위치(56.6백분위) ④ K<1 분모 명시(유효·전체).", S_SMALL)]
story += [PageBreak()]

# ---------------------------------------------------------------- 1. v1 감사
story += [P("1. v1 감사 — 무엇이 재현되고, 무엇을 고쳤나", S_H1), rule()]
story += [P("1.1 재현 — v1 수치는 원자료에서 그대로 나온다", S_H2)]
story += [P(
    "v1의 <b>verify_520.py를 다시 실행</b>해 <b>75 PASS / 0 FAIL</b>을 확인했다(로그: 02-감사/v1_verify_520_rerun.log). "
    "v1의 18대·19대·20·21대 핵심 수치를 v2 스크립트가 원자료 CSV에서 다시 계산한 값도 전부 일치했다: "
    f"18대 251개 구, 공개 K 재현 최대차 {V1['k18_max_abs_diff']:.2e}, 합산 {K18['aggregation']['pooled']:.4f}·평균 {K18['aggregation']['mean']:.4f}·중앙값 {K18['aggregation']['median']:.4f}, "
    f"I² {K18['random_effects']['i2']*100:.2f}%, 분류기 처리 {V1['k18_sorter_total']:,}표({V1['k18_sorter_share']*100:.2f}%), 수개표 {V1['k18_hand_total']:,}표, "
    f"19대 13,949단위, 단순 합계 {V1['k19_naive_sum']:,.0f}표(전국의 {V1['k19_naive_ratio']:.2f}배), 상향식−전국 {V1['k19_bottom_up_gap']:+,.0f}표(봉화군), "
    f"미분류 문재인 중앙값 {V1['k19_median_u_moon']:.0f}표·30표 미만 {V1['k19_share_u_moon_lt_30']*100:.2f}%, "
    f"19대 전국 행 {V1['k19_national_row_ballots']:,.0f}표 vs NEC 공식 {V1['k19_nec_national_ballots']:,}표(차 {V1['k19_gap_vs_nec']:+,}표, 커버리지 {V1['k19_coverage']*100:.2f}%), "
    f"20·21대 판독 {V1['k2021_digitization']['20']['pages']:,}쪽·{V1['k2021_digitization']['21']['pages']:,}쪽, 후보별 미분류 열 0·0.", S_BODY)]

story += [P("1.2 정정 5건과 보완 4건 — v1 문장을 그대로 쓰면 안 되는 곳", S_H2)]
corr_rows = [
    ["#", "v1의 진술", "v2 확인 결과", "판정"],
    ["①", "19대 단위 K<1 = 86.7% (11,562 / 13,333)",
     f"분자에 0셀 K=0인 76단위가 포함돼 있었다. 유효 13,333 기준 <b>{AUD['k19_share_lt_1']['valid_count']:,}/{AUD['k19_share_lt_1']['valid_n']:,} = {AUD['k19_share_lt_1']['valid_share']*100:.2f}%</b>"
     f"(K=1 {AUD['k19_share_lt_1']['valid_eq_1']}단위, K>1 {AUD['k19_share_lt_1']['valid_gt_1']:,}). 13,949 전체 기준 K<1은 {AUD['k19_share_lt_1']['all_count']:,} = {AUD['k19_share_lt_1']['all_share']*100:.2f}%.", "정정"],
    ["②", "'0셀로 제외한 단위 616 (홍 0: 512 · 문 0: 81)'",
     f"616 = <b>0셀 {AUD['k19_dropped_breakdown']['zero_cell_union']} + 결측 {AUD['k19_dropped_breakdown']['missing_count_union']}</b>. 0셀 내역: 미분류 홍 0 {AUD['k19_dropped_breakdown']['zero_u_hong']}, 미분류 문 0 {AUD['k19_dropped_breakdown']['zero_u_moon']}, 분류 홍 0 {AUD['k19_dropped_breakdown']['zero_c_hong']} "
     f"(둘 다 0 {AUD['k19_dropped_breakdown']['both_u_zero']}, 홍0&분류홍0 {AUD['k19_dropped_breakdown']['uh_zero_and_ch_zero']} 등 중복). 결측 28단위는 미분류 홍준표 값이 빈칸.", "정정"],
    ["③", "'관측SD ÷ 예측SE' 19대 소분모 3분위 1.15·1.20·1.15 / 18대 1.50–4.92",
     f"v1은 분모로 예측 SE의 <b>중앙값</b>을 썼다. 기대분산은 분위 내 σ²의 평균이므로 <b>√mean(σ²)</b>과 비교해야 한다: "
     f"19대 {AUD['v1_dispersion_vs_corrected']['19_corrected_first3'][0]:.3f}·{AUD['v1_dispersion_vs_corrected']['19_corrected_first3'][1]:.3f}·{AUD['v1_dispersion_vs_corrected']['19_corrected_first3'][2]:.3f}, "
     f"18대 {AUD['v1_dispersion_vs_corrected']['18_corrected_range'][0]:.2f}–{AUD['v1_dispersion_vs_corrected']['18_corrected_range'][1]:.2f}. 결론은 오히려 강화된다.", "정정"],
    ["④", "'분산역수 고정효과 1.4287'을 집계 요약 중 하나로 제시",
     f"I²={K18['random_effects']['i2']*100:.1f}%에서 고정효과 요약은 부적절하다. 랜덤효과(DL) <b>{K18['random_effects']['re_k']:.4f} [{K18['random_effects']['re_ci95_k'][0]:.3f}, {K18['random_effects']['re_ci95_k'][1]:.3f}]</b>, "
     f"HKSJ [{K18['random_effects']['hksj_ci95_k'][0]:.3f}, {K18['random_effects']['hksj_ci95_k'][1]:.3f}], 예측구간 [{K18['random_effects']['prediction_interval_k'][0]:.3f}, {K18['random_effects']['prediction_interval_k'][1]:.3f}]. 우연히도 중앙값 1.4667과 사실상 같다.", "정정"],
    ["⑤", "'19대 합산 0.6270'과 '평균 0.7059'의 비교",
     f"v1 합산 0.6270은 13,949 전체 합산(0 포함·결측 제외), 평균 0.7059는 유효 13,333 기준이었다. 같은 유효 표본의 합산은 <b>{K19['units']['pooled']:.4f}</b>, "
     f"평균−합산 <b>{K19['units']['mean_minus_pooled']:.4f} [{K19['units']['mean_minus_pooled_ci95'][0]:.4f}, {K19['units']['mean_minus_pooled_ci95'][1]:.4f}]</b>(+{K19['units']['relative_gap']*100:.1f}%); 전체 합산 기준 +{K19['units']['relative_gap_vs_all_basis']*100:.1f}%.", "정정"],
    ["⑥", "'K는 보수 후보 득표율과 함께 커진다 (방향)'",
     f"전체 상관 ρ=.495는 맞지만 <b>시도 간</b> 관계다(시도 평균 r={K18['regression']['province_between']['pearson_r']:.3f}, p={K18['regression']['province_between']['p']:.3f}). "
     f"시도 내 기울기는 18대 {K18['regression']['province_fe_share_only']['slope']:+.3f}(p={K18['regression']['province_fe_share_only']['p']:.2f}), 19대 {K19['within_province']['slope']:+.3f}(p={K19['within_province']['p']:.1e})로 0이거나 반대다.", "보완"],
    ["⑦", "19대 회귀 기울기 −0.238",
     f"v1의 −0.238은 문재인 분자(K_mh) 기준. 18대와 같은 규칙(보수/진보=홍/문)으로 뒤집으면 <b>+{K19['aligned_regression']['slope']:.3f}</b>"
     f"(SE {K19['aligned_regression']['se']:.3f}, p={K19['aligned_regression']['p']:.1e}). 18대와의 차이 {K19['interaction_18_vs_19']['diff_19_minus_18']:+.3f}(p={K19['interaction_18_vs_19']['p']:.2f})로 구분되지 않는다.", "보완"],
    ["⑧", "'1.5는 구 단위 요약에 가깝다'",
     f"1.5는 구 K 분포의 <b>{K18['percentile_of_1_5']*100:.1f}번째 백분위</b>. 구 평균 95% 구간 [{K18['bootstrap']['mean_ci95'][0]:.3f}, {K18['bootstrap']['mean_ci95'][1]:.3f}] 안에 들지만, "
     f"중앙값 구간 [{K18['bootstrap']['median_ci95'][0]:.3f}, {K18['bootstrap']['median_ci95'][1]:.3f}]과 합산 구간 [{K18['bootstrap']['pooled_ci95'][0]:.3f}, {K18['bootstrap']['pooled_ci95'][1]:.3f}] 밖이다.", "보완"],
    ["⑨", "제목·요지의 '단위 없이는 숫자가 아니다'",
     "그대로 유효. 오히려 19대에서 상대차(−6.08% vs +6.24%)가 거의 같은 크기로 반복돼 강해졌다.", "유지"],
]
story += [table(corr_rows, [7 * mm, 34 * mm, 108 * mm, 12 * mm], small=True, align_center_cols=[0, 3])]
story += [Spacer(1, 1.5 * mm)]
story += [P("※ ⑤의 해석: v1의 '평균÷합산 +12.6%'는 전체 합산(0.6270) 기준으로는 맞다. 그러나 평균과 같은 표본(유효 13,333)의 합산 0.6209와 비교하면 +13.7%다. "
            "v2는 두 기준을 모두 적는다.", S_SMALL)]

story += [P("1.3 v1이 정확히 재현된 부분 (원자료에서 직접 계산)", S_H2)]
rep_rows = [
    ["항목", "값", "항목", "값"],
    ["18대 구·시·군", f"{V1['k18_districts']}개", "공개 K vs 재계산 최대차", f"{V1['k18_max_abs_diff']:.2e}"],
    ["분류기 처리 표", f"{V1['k18_sorter_total']:,} ({V1['k18_sorter_share']*100:.2f}%)", "수개표", f"{V1['k18_hand_total']:,}"],
    ["분류/미분류", f"{V1['k18_classified']:,} / {V1['k18_unclassified']:,}", "18대 총투표", f"{V1['k18_total_ballots']:,}"],
    ["19대 개표단위", f"{V1['k19_units']:,}", "단위 합(선거일 투표구)", f"{V1['k19_units_sum']:,.0f} ({V1['k19_units_share']*100:.2f}%)"],
    ["19대 CSV 단순합", f"{V1['k19_naive_sum']:,.0f} ({V1['k19_naive_ratio']:.2f}배)", "하향식−전국 행", "0 (정확히 일치)"],
    ["상향식−전국", f"{V1['k19_bottom_up_gap']:+,.0f} (봉화군)", "20·21대 판독 쪽", f"{V1['k2021_digitization']['20']['pages']:,} / {V1['k2021_digitization']['21']['pages']:,}"],
    ["후보별 미분류 열", "0 / 0", "20대 stack 열", ", ".join(V1['k2021_digitization']['20']['unclassified_columns'])],
]
story += [table(rep_rows, [30 * mm, 45 * mm, 33 * mm, 53 * mm], small=True)]
story += [PageBreak()]

# ---------------------------------------------------------------- 2. 공식 출처
story += [P("2. 1차 공식 출처 다중 교차검증 (2026-12-17)", S_H1), rule()]
story += [P("2.1 요강·안내 원문 재확인 — 12월 17일 현재 규칙 변화 없음", S_H2)]
story += [P(
    "공식 가이드(영문)와 국문 컴피티션 안내를 다시 열어 v1이 보관한 원문(R2·R1)과 본문을 비교했다. "
    "두 문서 모두 <b>글자까지 동일</b>했다(가이드 8,861자, 국문 안내 2,395자). 핵심 규칙은 그대로다: 마감 2026-12-31(목), "
    "1인·팀 모두 가능, 한국어/영어, <b>공개 GitHub 저장소 또는 공개 대시보드</b>가 결과물 링크, AI 허용하되 모든 수치는 원본으로 검증, "
    "심사 배점 검증 40·통찰 30·재현 20·발표 10, 후보·정당·정책 평가 금지. "
    "가이드는 또 K를 <b>(미분류에서 당선자/경쟁자) ÷ (분류에서 당선자/경쟁자)</b>로 정의한다 — 이 정의대로면 18대 K는 박근혜/문재인, "
    "19대 K는 문재인/홍준표다. v2가 19대 기울기를 '보수 후보/진보 후보'로 뒤집어 18대와 맞춘 것은 이 정의를 바꾼 것이 아니라 "
    "<b>같은 규칙의 후보 자리를 맞춘</b> 것이다(부록 표).", S_BODY)]
story += [P("2.2 NEC 국가선거정보 개방포털 개표결과 4종 — 행·필드 전수 대조", S_H2)]
story += [P(
    "v1의 '선관위 대조'는 아카이브 안에 들어 있던 results.csv(선관위 결과 파일)를 상대로 한 것이었다. v2는 "
    "<b>중앙선거관리위원회 개방포털(data.nec.go.kr)에서 내려받은 공식 개표결과 XLSX 4종</b>을 새로 받아, "
    "아카이브의 결과 CSV와 행·필드 단위로 전부 비교했다. 21대 파일은 시도·구시군이 병합셀이라 직전 값으로 채워 비교했고, "
    "20대 파일에는 아카이브 CSV에 없는 전국 합계 1행이 있어 제외해 맞췄다.", S_BODY)]
nec_rows = [["선거", "NEC 공식 파일", "행", "필드", "숫자 셀", "불일치", "공식 전국 선거인수 · 투표수"]]
names = {"18": "제18대 (2012)", "19": "제19대 (2017)", "20": "제20대 (2022)", "21": "제21대 (2025)"}
for e in ("18", "19", "20", "21"):
    ev = NEC["elections"][e]; nr = ev["nec_national_row"]
    nec_rows.append([names[e], ev["nec_file"], f"{ev['rows_compared']:,}", str(ev["fields_per_row"]),
                     f"{ev['numeric_cells_compared']:,}", str(ev["mismatches"]),
                     f"{nr['electors']:,} · {nr['ballots']:,}"])
nec_rows.append(["합계", "4파일", f"{NEC['total_rows_compared']:,}", "—", f"{NEC['numeric_fields_compared']:,}",
                 f"{NEC['total_mismatches']}", "불일치 0"])
story += [table(nec_rows, [22 * mm, 27 * mm, 15 * mm, 10 * mm, 17 * mm, 12 * mm, 55 * mm], small=True, align_center_cols=[2, 3, 4, 5])]
story += [Spacer(1, 1.5 * mm)]
story += [P(
    f"<b>결과: {NEC['total_rows_compared']:,}행 × 필드, 숫자 셀 {NEC['numeric_fields_compared']:,}개에서 불일치 {NEC['total_mismatches']}.</b> "
    "아카이브 results.csv는 NEC 공식 파일과 값 단위로 같다. 이로써 v1이 '아카이브 내부 대조'로 확보한 251/251 일치·전국 합계는 "
    "외부 1차 출처에서도 그대로 확인됐다. 덤으로 공식 파일의 구성도 확인됐다: 21대 파일은 22,686행 중 1행이 "
    "비투표구('잘못 투입·구분된 투표지')라 투표구 행은 22,685개 — 가이드가 적은 수치와 정확히 같다. "
    f"19대의 경우 아카이브 sorter 데이터의 전국 행은 {V1['k19_national_row_ballots']:,.0f}표로, NEC 공식 투표수 "
    f"{V1['k19_nec_national_ballots']:,}표보다 {abs(V1['k19_gap_vs_nec']):,}표({(1-V1['k19_coverage'])*100:.2f}%) 적다 — v1의 '커버리지 99.20%'가 공식 기준으로 재확인된다.", S_BODY)]

story += [P("2.3 행정안전부 주민등록인구 4개월 — 유권자 명부의 외부 대조", S_H2)]
mrows = [["선거", "기준월", "주민등록인구", "공식 선거인수", "선거인수/인구", "구 단위 대조", "선거인수<인구", "피어슨 r"]]
mon = {"18": "2012-11", "19": "2017-04", "20": "2022-02", "21": "2025-05"}
for e in ("18", "19", "20", "21"):
    m = MOIS["elections"][e]; d = m.get("district")
    mrows.append([names[e], mon[e], f"{m['resident_population']:,}", f"{m['official_electors']:,}",
                  f"{m['electors_share_of_population']*100:.2f}%",
                  (f"{d['matched']}/{d['n']}" if d else "—"), (f"{d['electors_lt_population']}/{d['n']}" if d else "—"),
                  (f"{d['pearson_r']:.4f}" if d else "—")])
story += [table(mrows, [21 * mm, 15 * mm, 24 * mm, 23 * mm, 19 * mm, 18 * mm, 20 * mm, 14 * mm], small=True,
                align_center_cols=[1, 2, 3, 4, 5, 6, 7])]
story += [Spacer(1, 1.5 * mm)]
d18m = MOIS["elections"]["18"]["district"]; d19m = MOIS["elections"]["19"]["district"]
story += [P(
    f"18대 251개 구·시·군은 {mon['18']} 말 주민등록인구와 251/251 매칭됐고, 선거인수 합계 {d18m['electors_sum']:,}은 공식 선거인수와 정확히 같다. "
    f"구별 비율은 최소 {d18m['ratio_min']:.3f}({d18m['ratio_min_where']['sido']} {d18m['ratio_min_where']['sigungu']}) ~ 최대 {d18m['ratio_max']:.3f}"
    f"({d18m['ratio_max_where']['sido']} {d18m['ratio_max_where']['sigungu']}), 중앙값 {d18m['ratio_median']:.3f}. "
    f"19대 250개 구도 250/250 매칭, 비율 {d19m['ratio_min']:.3f}({d19m['ratio_min_where']['시도']} {d19m['ratio_min_where']['구시군']}) ~ "
    f"{d19m['ratio_max']:.3f}({d19m['ratio_max_where']['시도']} {d19m['ratio_max_where']['구시군']}), 중앙값 {d19m['ratio_median']:.3f}. "
    "두 선거의 구 단위 501/501에서 <b>선거인수 < 주민등록인구</b>이고 상관은 0.998이다. 네 선거의 선거인수/주민등록인구는 "
    "79.54% → 82.13% → 85.61% → 86.76%로 올라간다(고령화·유권자 연령구조 변화를 반영). "
    "이는 선거인수 분모가 행안부 공식 인구와 모순되지 않음을 보여주는 <b>외부 정합성 검사</b>다. "
    "단, 비교한 것은 연령 구분 없는 총인구이므로 '19세 이상 인구'와 정확히 같은 개념은 아니다(§5 한계).", S_BODY)]
story += [fig_block("f9_MOIS_유권자대조.png",
                    "도판 9. 행안부 주민등록인구 대조 — 18대 구별 선거인수/인구 분포(왼쪽)와 네 선거의 비율 추이(오른쪽).")]

story += [PageBreak()]

# ---------------------------------------------------------------- 3. v2 신규 분석
story += [P("3. v2 신규 정량 분석 — 집계 차는 어디서 오고, 어디까지 말할 수 있나", S_H1), rule()]
story += [P("3.1 랜덤효과 메타분석 — 고정효과 1.4287을 버린다", S_H2)]
re = K18["random_effects"]
story += [P(
    f"18대 251개 구를 연구로 놓고 log K의 역분산 가중을 하면 고정효과(FE)는 {re['fe_k']:.4f}지만 동질성 검정 Q={re['q']:,.1f}(df {re['df']})로 "
    f"I²={re['i2']*100:.2f}% — 구 간 이질성이 93%다. 이런 자료에서 FE는 '공통 K'가 있다는 가정을 강요하므로 요약으로 쓰면 안 된다. "
    f"랜덤효과(DerSimonian–Laird) 요약은 <b>{re['re_k']:.4f} [{re['re_ci95_k'][0]:.3f}, {re['re_ci95_k'][1]:.3f}]</b>"
    f"(HKSJ [{re['hksj_ci95_k'][0]:.3f}, {re['hksj_ci95_k'][1]:.3f}], τ={re['tau']:.3f})이고, "
    f"개별 구가 어디쯤 있을지의 95% 예측구간은 <b>[{re['prediction_interval_k'][0]:.3f}, {re['prediction_interval_k'][1]:.3f}]</b>로 넓다. "
    f"흥미롭게도 랜덤효과 요약 {re['re_k']:.4f}는 구 중앙값 {K18['aggregation']['median']:.4f}과 소수 넷째 자리까지 사실상 같다 — "
    "분포의 중심은 중앙값·RE 모두 1.467 부근이고, '1.5'는 그 위쪽 어딘가다.", S_BODY)]

story += [P("3.2 집계 차 0.087의 분해 — 88%는 '가중'이다", S_H2)]
dec = K18["decomposition"]
story += [P(
    f"평균 {dec['mean']:.4f}와 합산 {dec['pooled']:.4f}의 차 {dec['total_gap']:.4f}를 두 단계로 쪼갰다. "
    f"① 비가중 평균 → 미분류 문재인 표(u_moon) 가중평균: {dec['mean']:.4f} → {dec['wmean_u_moon']:.4f}, "
    f"<b>−{dec['weighting_part']:.4f} [{dec['weighting_ci95'][0]:.4f}, {dec['weighting_ci95'][1]:.4f}]</b> = 전체의 <b>{dec['weighting_share']*100:.1f}%</b>. "
    f"② u_moon 가중평균 → 진짜 비율의 합(전국 합산): {dec['wmean_u_moon']:.4f} → {dec['pooled']:.4f}, "
    f"−{dec['ratio_part']:.4f} [{dec['ratio_ci95'][0]:.4f}, {dec['ratio_ci95'][1]:.4f}] — 이 구간은 0을 포함한다. "
    f"메커니즘은 상관으로 확인된다: 소규모 구(미분류 문재인 표가 적은 구)일수록 K가 크고(스피어만 ρ={K18['correlations']['spearman_k_u_moon'][0]:.3f}, p={K18['correlations']['spearman_k_u_moon'][1]:.1e}), "
    f"그런 구가 보수 후보 득표율이 높으며(ρ={K18['correlations']['spearman_u_moon_park_share'][0]:.3f}), 표 수로 가중하면 그 구들의 비중이 줄어든다. "
    f"가중 부분은 한 구를 빼도 유지된다(leave-one-out 차 {K18['leave_one_out']['min']:.4f}–{K18['leave_one_out']['max']:.4f}, "
    f"가장 영향 큰 구: {K18['leave_one_out']['argmin']['sigungu']}·{K18['leave_one_out']['argmax']['sigungu']}; jackknife SE {K18['leave_one_out']['jackknife_se']:.4f}).", S_BODY)]

story += [P("3.3 19대 재현 — 집계 의존성은 18대만의 것이 아니다", S_H2)]
u19 = K19["units"]; g19 = K19["sigungu"]
rep19 = [
    ["자료", "단위 수", "합산(pooled)", "평균", "중앙값", "평균−합산", "상대차", "짝지은 95% 구간"],
    ["18대 구·시군", "251", f"{K18['aggregation']['pooled']:.4f}", f"{K18['aggregation']['mean']:.4f}", f"{K18['aggregation']['median']:.4f}",
     f"{K18['aggregation']['mean_minus_pooled']:.4f}", f"+{K18['aggregation']['relative_gap']*100:.2f}%",
     f"[{K18['bootstrap']['mean_minus_pooled_ci95'][0]:.4f}, {K18['bootstrap']['mean_minus_pooled_ci95'][1]:.4f}]"],
    ["19대 구·시군", "250", f"{g19['pooled']:.4f}", f"{g19['mean']:.4f}", f"{g19['median']:.4f}",
     f"{g19['mean_minus_pooled']:.4f}", f"+{g19['relative_gap']*100:.2f}%",
     f"[{g19['mean_minus_pooled_ci95'][0]:.4f}, {g19['mean_minus_pooled_ci95'][1]:.4f}]"],
    ["19대 유효 개표단위", "13,333", f"{u19['pooled']:.4f}", f"{u19['mean']:.4f}", f"{u19['median']:.4f}",
     f"{u19['mean_minus_pooled']:.4f}", f"+{u19['relative_gap']*100:.2f}%",
     f"[{u19['mean_minus_pooled_ci95'][0]:.4f}, {u19['mean_minus_pooled_ci95'][1]:.4f}]"],
]
story += [table(rep19, [24 * mm, 15 * mm, 20 * mm, 18 * mm, 18 * mm, 18 * mm, 16 * mm, 43 * mm], small=True,
                align_center_cols=[1, 2, 3, 4, 5, 6, 7])]
story += [Spacer(1, 1.5 * mm)]
story += [P(
    f"19대 구·시군(250)에서도 평균이 합산보다 <b>{g19['relative_gap']*100:.2f}%</b> 높다 — 18대 <b>{K18['aggregation']['relative_gap']*100:.2f}%</b>와 거의 같은 크기다. "
    f"19대 개표단위 수준에서는 상대차가 +{u19['relative_gap']*100:.1f}%(유효 표본 합산 {u19['pooled']:.4f} 기준)로 더 커진다. "
    f"0셀 처리 민감도: 모든 네 카운트에 Haldane–Anscombe +0.5를 더하면 19대 단위 합산은 {K19['zero_cell_sensitivity']['pooled']:.4f}"
    f"(기준 대비 {K19['zero_cell_sensitivity']['pooled_delta']:+.4f})로 안정적이지만, 평균은 {K19['zero_cell_sensitivity']['mean']:.4f}"
    f"({K19['zero_cell_sensitivity']['mean_delta']:+.4f})로 0셀 처리에 민감하다. "
    f"부호 검정: 18대 K>1 {K18['sign_test_k_gt_1']['k']}/{K18['sign_test_k_gt_1']['n']} (p={K18['sign_test_k_gt_1']['p']:.1e}); "
    f"19대 유효단위 K<1 {K19['sign_test_k_lt_1']['k']:,}/{K19['sign_test_k_lt_1']['n']:,} (p<1e-300); 19대 시군구 K<1 243/250.", S_BODY)]

story += [P("3.4 방향의 층위 — 전체 상관은 '시도 간' 패턴이고, 시도 안에서는 사라지거나 뒤집힌다", S_H2)]
reg = K18["regression"]; al = K19["aligned_regression"]; wp = K19["within_province"]; inter = K19["interaction_18_vs_19"]
regrows = [
    ["모형 / 통계", "계수 또는 r", "SE", "p", "비고"],
    ["18대 OLS logK ~ 박근혜 득표율", f"+{reg['ols_logk_on_share']['slope']:.3f}", f"{reg['ols_logk_on_share']['se']:.3f}", f"{reg['ols_logk_on_share']['p']:.1e}", "n=251 · ρ=.495"],
    ["18대 HC3: 공유율 + log(총투표)", f"+{reg['hc3_share_plus_log_total']['share']['coef']:.3f}", f"{reg['hc3_share_plus_log_total']['share']['se']:.3f}", f"{reg['hc3_share_plus_log_total']['share']['p']:.1e}", f"log(총투표) {reg['hc3_share_plus_log_total']['log_total']['coef']:+.3f} (p={reg['hc3_share_plus_log_total']['log_total']['p']:.2f})"],
    ["18대 시도 고정효과(within)", f"{reg['province_fe_share_only']['slope']:+.3f}", f"{reg['province_fe_share_only']['se']:.3f}", f"{reg['province_fe_share_only']['p']:.2f}", "17개 시도, df 233"],
    ["18대 시도 FE + log(총투표)", f"{reg['province_fe_share_plus_log_total']['share']['coef']:+.3f}", f"{reg['province_fe_share_plus_log_total']['share']['se']:.3f}", f"{reg['province_fe_share_plus_log_total']['share']['p']:.2f}", "규모 통제 후에도 0"],
    ["18대 시도 간(17개 시도 평균)", f"r={reg['province_between']['pearson_r']:.3f}", "—", f"{reg['province_between']['p']:.3f}", f"스피어만 ρ={reg['province_between']['spearman_rho']:.3f}"],
    ["19대 정렬: log(1/K_mh) ~ 홍 득표율", f"+{al['slope']:.3f}", f"{al['se']:.3f}", f"{al['p']:.1e}", f"n=250 · ρ=+{al['spearman_aligned_rho']:.3f} (p={al['spearman_aligned_p']:.3f})"],
    ["19대 시도 고정효과(within)", f"{wp['slope']:+.3f}", f"{wp['se']:.3f}", f"{wp['p']:.1e}", f"규모 통제 {wp['slope_size_control']:+.3f} (p={wp['p_size_control']:.3f})"],
    ["18 vs 19 기울기 차이", f"{inter['diff_19_minus_18']:+.3f}", f"{inter['se']:.3f}", f"{inter['p']:.3f}", "두 기울기는 구분되지 않음"],
]
story += [table(regrows, [46 * mm, 20 * mm, 14 * mm, 16 * mm, 64 * mm], small=True, align_center_cols=[1, 2, 3])]
story += [Spacer(1, 1.5 * mm)]
story += [P(
    "<b>읽는 법.</b> 두 대선을 같은 분자 규칙(보수/진보)으로 맞추면 전체 구 수준의 기울기는 18대 +0.295, 19대 +0.238로 같은 방향이고 크기도 구분되지 않는다(p=0.36). "
    "그러나 이 관계는 <b>시도 평균 사이</b>(18대 r=0.68, p=0.003)에서 오는 것이고, 같은 시도 안에서 비교하면 18대 기울기는 −0.036(p=0.86), "
    "19대는 −0.725(p<1e-8)로 0이거나 오히려 반대다. 규모(log 총투표)를 통제해도 18대 전체 기울기는 +0.294로 그대로다(크기 효과가 아님). "
    "따라서 v1의 'K는 보수 득표율과 함께 커진다'는 문장은 <b>'전국 구 수준의 기술적 상관이며 주로 시도 간 차이'</b>로만 써야 하고, "
    "개별 구의 규칙이나 인과로 읽으면 안 된다. v2는 이 문장을 그렇게 고쳐 쓴다.", S_BODY)]

story += [P("3.5 잡음의 재측정 — 19대 소분모 K는 포아송과 구별되지 않는다", S_H2)]
d18r = [x["ratio_corrected"] for x in K18["dispersion_by_size_v2"]]
d19r = [x["ratio_corrected"] for x in K19["dispersion_by_size_v2"]]
d19p = [x["p"] for x in K19["dispersion_by_size_v2"]]
d18p = [x["p"] for x in K18["dispersion_by_size_v2"]]
story += [P(
    "v1의 분산비를 올바른 분모(√mean σ²)로 다시 계산했다(§1.2 ③). 10분위별 관측 SD ÷ 기대 SD: "
    "<b>18대</b> " + " · ".join(f"{x:.2f}" for x in d18r) + " (범위 "
    f"{min(d18r):.2f}–{max(d18r):.2f}, 모든 분위 p≤{max(d18p):.2f} — 가장 작은 분위도 초과산포 유의). "
    "<b>19대</b> " + " · ".join(f"{x:.2f}" for x in d19r) + " (첫 분위 "
    f"{d19r[0]:.2f}, p={d19p[0]:.2f}로 포아송과 구별 안 됨; 둘째·셋째 분위는 {d19r[1]:.2f}(p={d19p[1]:.0e})·{d19r[2]:.2f}(p={d19p[2]:.3f})로 약한 초과산포; "
    "넷째 분위부터는 1.05 이하). "
    "즉 <b>19대 개표단위의 K는 작은 분모에서 사실상 포아송 잡음</b>이고(관측 분산이 기대와 ±10% 이내), "
    "<b>18대 구 단위 K는 포아송 잡음의 1.4–4.1배</b>로 진짜 이질성이 존재한다. v1의 결론은 유지되고 오히려 더 선명해졌다.", S_BODY)]

story += [P("3.6 그 밖의 강건성 검사", S_H2)]
story += [P(
    f"· <b>규모 통제</b>: 18대 HC3 회귀에서 박근혜 득표율 계수 +0.294 (p=6.9e-16), log(총투표) −0.004 (p=0.66) — 구 규모와 무관하게 상관이 남는다. "
    f"· <b>시도 간 vs 시도 내</b>: 위 §3.4. 시도 평균은 17개뿐이므로 해석은 신중히. "
    f"· <b>한 구 제거</b>: 18대 평균−합산 차는 어느 한 구를 빼도 {K18['leave_one_out']['min']:.4f}–{K18['leave_one_out']['max']:.4f} (point {K18['aggregation']['mean_minus_pooled']:.4f}), "
    f"jackknife SE {K18['leave_one_out']['jackknife_se']:.4f}. "
    f"· <b>부호 검정</b>: 18대 K>1 249/251 (p=1.7e-71), 19대 유효단위 K<1 11,486/13,333 (p<1e-300), 19대 시군구 243/250. "
    f"· <b>0셀 민감도</b>: Haldane +0.5에서 19대 합산 {K19['zero_cell_sensitivity']['pooled']:.4f}(+{K19['zero_cell_sensitivity']['pooled_delta']:.4f}), "
    f"평균 {K19['zero_cell_sensitivity']['mean']:.4f}(+{K19['zero_cell_sensitivity']['mean_delta']:.4f}) — 합산은 안정, 평균은 민감. "
    f"· <b>중앙값 구간</b>: [{K18['bootstrap']['median_ci95'][0]:.3f}, {K18['bootstrap']['median_ci95'][1]:.3f}] (1.5는 그 위).", S_BODY)]

story += [PageBreak()]

# ---------------------------------------------------------------- 4. 도판
story += [P("4. 도판 (300 dpi, v2 신규 9장)", S_H1), rule()]
story += [fig_block("f1_18대_K분포.png",
                    "도판 1. 18대 구별 K 분포와 네 요약(합산 1.394·평균 1.481·중앙값 1.467·RE 1.467). 음영은 부트스트랩 95% 구간, 점선은 2017년 글의 1.5.")]
story += [fig_block("f2_18대_K와_득표율.png",
                    "도판 2. 18대 K vs 박근혜 득표율. 점 크기는 미분류 문재인 표, 색은 log 크기. 전체 상관(ρ=.495)은 시도 간 차이(r=.676)이고 시도 내 기울기는 −0.036(p=.86).")]
story += [fig_block("f3_18대_깔때기.png",
                    "도판 3. 18대 깔때기 — 미분류 표가 적은 구에서 K가 넓게 퍼지며, 그 폭은 포아송 근사(±2 SE)보다 크다.")]
story += [fig_block("f4_19대_깔때기.png",
                    "도판 4. 19대 개표단위 깔때기 — 82%가 미분류 문재인 30표 미만, 관측 산포는 포아송 예상과 비슷하다(§3.5).")]
story += [fig_block("f5_집계방식.png",
                    "도판 5. 같은 표의 세 요약 — 18대 구·시군(+6.24%)과 19대 구·시군(+6.08%)의 평균÷합산 상대차가 거의 같고, 19대 단위 수준에서는 +12–14%로 커진다.")]
story += [fig_block("f6_18·19_정렬비교.png",
                    "도판 6. 두 대선을 같은 분자 규칙(보수/진보)으로 정렬 — 전체 기울기는 +0.295(18대)와 +0.238(19대)로 같다.")]
story += [fig_block("f7_집계분해.png",
                    "도판 7. 평균−합산 차 0.087의 분해 — 가중 부분 −0.0768(88.3%, 95% 구간 0.0565–0.0977)과 비율 부분 −0.0102(0 포함).")]
story += [fig_block("f8_분산보정.png",
                    "도판 8. v1의 분산비 분모(중앙 SE, 빨간 사각)와 올바른 기대 SD(√mean σ², 점) 비교. 19대(오른쪽)는 y=x 근처, 18대(왼쪽)는 그 위.")]
story += [PageBreak()]

# ---------------------------------------------------------------- 5. 한계
story += [P("5. 정직한 한계 — v2가 말하지 않는 것", S_H1), rule()]
lims = [
    "포아송 표준오차는 근사다. log K의 분산을 1/u_A+1/u_B+1/c_A+1/c_B로 계산했고 설계효과·표의 군집(분류기·손개표)은 무시했다. 랜덤효과 τ²·CI·예측구간도 이 근사 SE 위에 서므로 절대적 크기보다 상대 비교로 읽어야 한다.",
    "부트스트랩은 구(또는 단위)를 교환 가능한 단위로 본다. 18대 5,000회·19대 구 5,000회·19대 단위 2,000회, 시드 20261217. 지역 층화나 규모 가중은 없다.",
    "‘시도 내 기울기’는 17개 시도에 불과하고 일부 시도는 구가 5개 안팎이다. 18대 −0.036, 19대 −0.725는 Simpson형 역전의 기술이며 인과 주장이 아니다.",
    "18대 K의 우주는 전체 투표의 95.97%다. 수개표 1,237,337표는 K 계산에서 빠져 있고, 그 표들이 어느 방향으로 치우쳤는지는 분류·미분류 열로 알 수 없다 — 모른다고 적었다.",
    "19대 아카이브의 전국 행은 NEC 공식 투표수의 99.20%다(262,874표, 0.80% 결손). 무엇이 빠졌는지(재외·거소·국외부재자 등)는 이 자료만으로 확정하지 않았다.",
    "19대 단위 패널은 선거일 투표구만이다(21,407,312표 = 공식 전국 투표수의 65.78%). 사전투표는 구시군소계 행에 따로 있어 단위 수준 분석에서 빠졌다.",
    "19대 구·시·군 패널은 250개다(세종은 그 아카이브에서 구시군 총계 행이 아니라 시도합계 행에 기록).",
    "제외 616단위 = 0셀 588 + 결측 28. 본 분석은 대체(imputation)하지 않았고, Haldane +0.5 민감도만 제시했다(합산 +0.008, 평균 +0.028).",
    "19대 K<1 비율은 분모에 따라 86.15%(유효 13,333) 또는 82.88%(전체 13,949)다. 어느 쪽도 '전체 86.7%'로 쓰면 안 된다.",
    "방향은 상관이지 원인이 아니다. 원인 후보(인쇄·기계·표기·지역별 운영)는 이 자료로 분리되지 않으며 나열하지도 않는다.",
    "2017년 Project Boo 원문은 접속되지 않아(2026-12-17 www.projectboo.com 연결 실패) 직접 읽지 못했다. ‘1.5’는 공식 컴피티션 안내가 인용한 값이며, 그 계산 절차는 여전히 확인하지 못했다.",
    "행안부 주민등록인구 대조는 연령 구분 없는 총인구와의 비교다. 선거인수는 19세 이상 국민 등 다른 모집단이므로 79.5–86.8%라는 비율은 기술적이며, ‘19세 이상 인구와 정확히 일치’를 주장하지 않는다.",
    "20·21대 판독 열의 의미(g_cl·g_rc·g_fn)는 제공자 서술에 의존한다. 다만 이 열들은 K 계산에 쓰지 않았고, ‘후보별 미분류 열이 없다’는 사실은 열 이름 목록으로 확인된다.",
    "원본 스캔(개표상황표)과의 대조는 하지 않았다. 이 출품의 대조 대상은 표(tabular) 아카이브와 NEC 공식 결과 파일·행안부 인구 파일이다.",
    "v2의 대시보드는 새로 만들지 않았다. v1 대시보드는 그대로이며, v2 산출물은 이 PDF·README v2·도판·표·검증 스크립트로 제출한다.",
]
for x in lims:
    story += [P("• " + x, st("li", fontSize=8.7, leading=12.6, leftIndent=4 * mm, firstLineIndent=-3 * mm, spaceAfter=2.2))]

story += [PageBreak()]

# ---------------------------------------------------------------- 6. 재현 / 파일 / 심사 / 제출
story += [P("6. 재현·파일 지도·심사 대응·제출 기록", S_H1), rule()]
story += [P("6.1 재현 명령 (v1 원자료 위에서)", S_H2)]
story += [P(
    "v1의 원자료(03-분석/raw 8종)는 그대로다. v2 폴더에서 다음을 순서대로 실행하면 results_651.json·표·도판·이 PDF·검증 로그가 다시 만들어진다. "
    "외부 공식 파일은 01-원문재확인/에 SHA-256과 함께 보관돼 있어 네트워크 없이 재현된다.", S_BODY)]
code = ("cd package/05-업그레이드-651\n"
        "python3 03-분석/scripts/analyze_651.py        # → 03-분석/data/results_651.json, tables/*.csv\n"
        "python3 03-분석/scripts/make_figs_651.py        # → 03-분석/figs/f1–f9.png (300 dpi)\n"
        "python3 03-분석/scripts/build_report_651.py     # → 04-보고서/651_분석보고서.pdf\n"
        "python3 06-증빙/verify_651_upgrade.py            # → 06-증빙/verify_651_upgrade.json/.log  (FAIL 0)")
story += [Table([[Paragraph(safe(code).replace(" ", "&nbsp;").replace("\n", "<br/>"),
                            st("code", fontName="NotoKR", fontSize=7.9, leading=11.6, textColor=colors.HexColor("#222222")))],
                 ], colWidths=[164 * mm], style=TableStyle([
                     ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f2f4f7")),
                     ("BOX", (0, 0), (-1, -1), 0.4, colors.HexColor("#c9d3df")),
                     ("LEFTPADDING", (0, 0), (-1, -1), 5), ("TOPPADDING", (0, 0), (-1, -1), 4),
                     ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))]

story += [P("6.2 폴더 지도", S_H2)]
tree = """05-업그레이드-651/
  00-README.md                     v2 한 장 안내 (핵심 수치·정정·검증)
  01-원문재확인/                    가이드·컴피티션 라이브 HTML, NEC 4종·MOIS 4종 XLSX + 매니페스트
  02-감사/                          v1_감사-결과.md · v1_감사_정정표.csv · v1_SHA256SUMS.txt · v1 verify 재실행 로그
  03-분석/scripts/                  analyze_651.py · make_figs_651.py · build_report_651.py
  03-분석/data/                     results_651.json
  03-분석/tables/                   t1~t9 (NEC 대조·MOIS 대조·집계·분해·회귀·분산보정)
  03-분석/figs/                     f1~f9 (300 dpi)
  04-보고서/651_분석보고서.pdf        이 문서
  05-출품/                          README_v2.md · 참가신청_입력값_v2.md · 심사기준-대응표_v2.md
  06-증빙/                          verify_651_upgrade.py · JSON·로그 · 검증결과.md · SHA256SUMS_v2.txt"""
story += [Table([[Paragraph(safe(tree).replace("\n", "<br/>").replace(" ", "&nbsp;"),
                            st("tree", fontName="NotoKR", fontSize=7.6, leading=10.4))]],
                 colWidths=[164 * mm], style=TableStyle([
                     ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f7f7f5")),
                     ("BOX", (0, 0), (-1, -1), 0.4, colors.HexColor("#cccccc")),
                     ("LEFTPADDING", (0, 0), (-1, -1), 5), ("TOPPADDING", (0, 0), (-1, -1), 4),
                     ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))]

story += [P("6.3 심사 배점 4축 대응 (요약 — 상세는 05-출품/심사기준-대응표_v2.md)", S_H2)]
rub = [
    ["배점", "v2 대응", "증거"],
    ["검증 엄밀성 40", "NEC 공식 XLSX 4종 85,523행·1,210,077 숫자셀 전수 대조(불일치 0), 행안부 주민등록인구 4개월·501구 대조, v1 핵심 수치 재현·오류 5건 정정, verify_651 FAIL 0, v1 데이터 SHA-256 동일", "01-원문재확인/, 02-감사/, 06-증빙/"],
    ["분석 통찰 30", "랜덤효과 요약과 예측구간, 집계 차 88% 가중 분해, 19대 구 단위 재현(+6.08% vs +6.24%), 시도 간/내 층위(Simpson형 역전), 분산비 보정과 초과산포 검정, 0셀 민감도", "03-분석/, §3"],
    ["재현·명료성 20", "원자료→JSON→표→도판→PDF 4단계 코드, 시드 고정(20261217), 원자료·공식 파일 SHA-256, 외부 파일 로컬 보관, 재현 명령 4줄", "03-분석/scripts/, 01-원문재확인/매니페스트"],
    ["발표 10", "이 PDF(도판 9장 300dpi·표), README_v2, 기존 대시보드 위에 얹을 v2 문장·수치 정리", "04-보고서/, 05-출품/"],
]
story += [table(rub, [22 * mm, 108 * mm, 34 * mm], small=True)]

story += [P("6.4 제출 기록", S_H2)]
todo = [
    "1. <b>GitHub 공개 저장소</b>: https://github.com/junseongparkk/k-election-k-verification 에 v1 repo 자산과 v2 산출물 게시(가이드 3.3: 비공개 링크는 심사하지 않음).",
    "2. <b>GitHub Pages 대시보드</b>: https://junseongparkk.github.io/k-election-k-verification/ 공개.",
    "3. <b>제출 폼</b>(forms.gle/97UHnHhM1gMDAuQH8) 2026-12-17 11:32 KST 제출 완료(05-출품/제출-기록_v2.md).",
    "4. 이후 v3·v3.1로 확장(최신 제출이 채택됨). 결과 발표: 2027-01-15(금).",
]
for t in todo:
    story += [P(t, st("todo", fontSize=8.8, leading=12.8, leftIndent=4 * mm, firstLineIndent=-4 * mm, spaceAfter=2.4))]

story += [PageBreak()]

# ---------------------------------------------------------------- 부록
story += [P("부록 A. 18대 구·시군 요약 통계 (산출 JSON 기준)", S_H1), rule()]
app_rows = [
    ["지표", "값", "지표", "값"],
    ["구 수", "251", "해석 가능 유효 구", "251"],
    ["합산 pooled", f"{K18['aggregation']['pooled']:.6f}", "구 평균", f"{K18['aggregation']['mean']:.6f}"],
    ["구 중앙값", f"{K18['aggregation']['median']:.6f}", "u_moon 가중평균", f"{K18['aggregation']['wmean_by_u_moon']:.6f}"],
    ["총투표수 가중평균", f"{K18['aggregation']['wmean_by_total']:.6f}", "선거인수 가중평균", f"{K18['aggregation']['wmean_by_electors']:.6f}"],
    ["고정효과(v1)", f"{K18['aggregation']['fe_invvar_v1']:.6f}", "랜덤효과(RE)", f"{K18['random_effects']['re_k']:.6f}"],
    ["I²", f"{K18['random_effects']['i2']*100:.2f}%", "Q (df 250)", f"{K18['random_effects']['q']:,.2f}"],
    ["τ", f"{K18['random_effects']['tau']:.4f}", "RE 95% 구간", f"[{K18['random_effects']['re_ci95_k'][0]:.4f}, {K18['random_effects']['re_ci95_k'][1]:.4f}]"],
    ["평균 95% 구간", f"[{K18['bootstrap']['mean_ci95'][0]:.4f}, {K18['bootstrap']['mean_ci95'][1]:.4f}]", "합산 95% 구간", f"[{K18['bootstrap']['pooled_ci95'][0]:.4f}, {K18['bootstrap']['pooled_ci95'][1]:.4f}]"],
    ["중앙값 95% 구간", f"[{K18['bootstrap']['median_ci95'][0]:.4f}, {K18['bootstrap']['median_ci95'][1]:.4f}]", "평균−합산 95% 구간", f"[{K18['bootstrap']['mean_minus_pooled_ci95'][0]:.4f}, {K18['bootstrap']['mean_minus_pooled_ci95'][1]:.4f}]"],
    ["1.5의 백분위", f"{K18['percentile_of_1_5']*100:.1f}%", "K>1 구", f"{K18['sign_test_k_gt_1']['k']}/251 (p={K18['sign_test_k_gt_1']['p']:.1e})"],
]
story += [table(app_rows, [27 * mm, 47 * mm, 31 * mm, 59 * mm], small=True)]

story += [Spacer(1, 3 * mm)]
story += [P("부록 B. 공식 출처와 인용 규칙", S_H1), rule()]
story += [P(
    "· NEC 국가선거정보 개방포털(개표결과 XLSX 4종): http://data.nec.go.kr/open-data/file.do?dataId=8 — "
    "제18~21대 대통령선거 개표결과(각 파일 SHA-256은 01-원문재확인/매니페스트).<br/>"
    "· 행정안전부 주민등록인구통계(월별 시군구 XLSX): https://jumin.mois.go.kr/statMonth.do — 2012-11·2017-04·2022-02·2025-05 각 1파일.<br/>"
    "· 대회 공개 아카이브 4종(18·19·20·21대): storage.googleapis.com/k18-archive·k19-archive·k20-tally-archive·k21-tally-archive.<br/>"
    "· 공식 가이드·컴피티션 안내: app.ohmycodellc.com/en/competition/guide · /kr/competition (2026-12-17 재확인, v1 보관본과 본문 동일).<br/>"
    "· 규칙 준수: 후보·정당·정책 평가 0건(금지 어휘 자동 검사 통과), 모든 수치는 원자료 재계산, AI 사용 고지 유지.", S_SMALL)]


# ---------------------------------------------------------------- 빌드
def on_page(canv, doc):
    canv.saveState()
    canv.setFont("NotoKR", 7.8)
    canv.setFillColor(GREY)
    canv.drawString(ML, 10 * mm, "「K는 단위 없이는 숫자가 아니다」 v2 교차검증·감사 보고서 · 2026-12-17")
    canv.drawRightString(W - MR, 10 * mm, f"{doc.page}")
    canv.setStrokeColor(colors.HexColor("#c9d3df"))
    canv.setLineWidth(0.4)
    canv.line(ML, 13 * mm, W - MR, 13 * mm)
    canv.restoreState()


def on_cover(canv, doc):
    canv.saveState()
    canv.setStrokeColor(NAVY)
    canv.setLineWidth(2.2)
    canv.rect(11 * mm, 11 * mm, W - 22 * mm, H - 22 * mm, stroke=1, fill=0)
    canv.setLineWidth(0.5)
    canv.rect(13 * mm, 13 * mm, W - 26 * mm, H - 26 * mm, stroke=1, fill=0)
    canv.restoreState()


doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=ML, rightMargin=MR, topMargin=MT, bottomMargin=MB,
                        title="「K는 단위 없이는 숫자가 아니다」 — v2 교차검증·감사 보고서",
                        author="Junseong Park")
doc.build(story, onFirstPage=on_cover, onLaterPages=on_page)
print("saved", OUT, os.path.getsize(OUT))
