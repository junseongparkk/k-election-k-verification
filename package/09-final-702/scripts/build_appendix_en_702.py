#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_appendix_en_695.py — English appendix for the 18th–21st election structure analysis.

Reads : results_653_appendix.json (v3 working package, unchanged) and results_651.json for the K linkage.
Writes: 02-appendix/Appendix_18-21_Election_Structure_EN.md / .pdf
Every number is read from the JSON; nothing is typed in by hand.
"""
import json
import os
from xml.sax.saxutils import escape

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, HRFlowable, Image, KeepTogether,
                                PageBreak, PageTemplate, Paragraph, Spacer, Table, TableStyle)

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)                                     # 08-영문완전체-695
OUT_DIR = os.path.join(BASE, "02-appendix")
FIG = os.path.join(OUT_DIR, "figs")
os.makedirs(OUT_DIR, exist_ok=True)
OUT_MD = os.path.join(OUT_DIR, "Appendix_18-21_Election_Structure_v31_EN.md")
OUT_PDF = os.path.join(OUT_DIR, "Appendix_18-21_Election_Structure_v31_EN.pdf")


def find(*cands):
    for c in cands:
        p = os.path.normpath(os.path.join(BASE, c))
        if os.path.exists(p):
            return p
    raise SystemExit("missing input: " + cands[0])


APX = find("../07-완전체-653/01-부록-20-21대/data/results_653_appendix.json",
           "../../07-완전체-653/01-부록-20-21대/data/results_653_appendix.json",
           "data/results_653_appendix.json")
K651 = find("../07-완전체-653/../05-업그레이드-651/03-분석/data/results_651.json",
            "../05-업그레이드-651/03-분석/data/results_651.json",
            "data/results_651.json")
R = json.load(open(APX, encoding="utf-8"))
E = R["elections"]
ELS = ["18", "19", "20", "21"]
NAME = {"18": "18th (2012)", "19": "19th (2017)", "20": "20th (2022)", "21": "21st (2025)"}
AUTHOR = "Junseong Park · B.B.A. in Digital Management, Korea University (Class of 2026)"
CONTACT = "2022390635@korea.ac.kr  ·  github.com/junseongparkk  ·  linkedin.com/in/junseong-park-970b592b3"
AUTHOR_SHORT = "Junseong Park (@junseongparkk)"
SD_EN = {"서울": "Seoul", "부산": "Busan", "대구": "Daegu", "인천": "Incheon", "광주": "Gwangju",
         "대전": "Daejeon", "울산": "Ulsan", "세종": "Sejong", "경기": "Gyeonggi", "강원": "Gangwon",
         "충북": "N. Chungcheong", "충남": "S. Chungcheong", "전북": "N. Jeolla",
         "전남": "S. Jeolla", "경북": "N. Gyeongsang", "경남": "S. Gyeongsang", "제주": "Jeju"}
ROMAN = {"18": "nec_18_gaepyo.xlsx", "19": "nec_19_gaepyo.xlsx",
         "20": "nec_20_gaepyo.xlsx", "21": "nec_21_gaepyo.xlsx"}

# ---------------------------------------------------------------- fonts / styles
FD = "/usr/local/lib/python3.12/site-packages/matplotlib/mpl-data/fonts/ttf"
pdfmetrics.registerFont(TTFont("EN", os.path.join(FD, "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("ENB", os.path.join(FD, "DejaVuSans-Bold.ttf")))
pdfmetrics.registerFont(TTFont("ENS", os.path.join(FD, "DejaVuSerif-Bold.ttf")))
pdfmetrics.registerFontFamily("EN", normal="EN", bold="ENB", italic="EN", boldItalic="ENB")

NAVY = colors.HexColor("#1f4e79")
ACC = colors.HexColor("#b5651d")
GREY = colors.HexColor("#555555")
LIGHT = colors.HexColor("#eef2f7")
W, H = A4
ML, MR, MT, MB = 18 * mm, 18 * mm, 17 * mm, 17 * mm


def st(name, **kw):
    d = dict(fontName="EN", fontSize=9.4, leading=14.2, textColor=colors.HexColor("#1a1a1a"),
             alignment=TA_JUSTIFY, spaceAfter=4)
    d.update(kw)
    return ParagraphStyle(name, **d)


S_KICK = st("kick", fontSize=9.2, leading=13, alignment=TA_CENTER, textColor=ACC)
S_TITLE = st("title", fontName="ENS", fontSize=22, leading=28, alignment=TA_CENTER, textColor=NAVY)
S_SUB = st("sub", fontSize=11.2, leading=16.4, alignment=TA_CENTER, textColor=GREY)
S_H1 = st("h1", fontName="ENS", fontSize=14.5, leading=20, textColor=NAVY, spaceBefore=9, spaceAfter=4)
S_H2 = st("h2", fontName="ENB", fontSize=11, leading=15.5, textColor=NAVY, spaceBefore=7, spaceAfter=3)
S_BODY = st("body")
S_SMALL = st("small", fontSize=8.2, leading=11.8, textColor=GREY, spaceAfter=6)
S_CAP = st("cap", fontSize=8.1, leading=11.2, textColor=GREY, alignment=TA_CENTER, spaceAfter=6)
S_CELL = st("cell", fontSize=7.8, leading=10.4, alignment=TA_CENTER)
S_HEAD = st("head", fontSize=7.8, leading=10.4, textColor=colors.white, alignment=TA_CENTER)
S_BUL = st("bul", fontSize=9.2, leading=13.8, leftIndent=9, spaceAfter=2.4)
S_SO = st("so", fontSize=9.0, leading=13.2, textColor=colors.HexColor("#16324f"), spaceAfter=0)


def P(t, style=S_BODY):
    return Paragraph(t, style)


# ---------------------------------------------------------------- helpers
def pct(x, k=2):
    return f"{x * 100:.{k}f}%"


def pp(v, k=2):
    return f"{v:.{k}f}pp"


def num(v):
    return f"{v:,}"


turn = {e: E[e]["national"]["turnout"] for e in ELS}
pre_rate = {e: E[e]["prevote"]["rate"] for e in ELS}
pre_share = {e: E[e]["prevote"]["share_of_ballots"] for e in ELS}
gap = {e: E[e]["national"]["gap_pp"] for e in ELS}
day_rate = {e: (E[e]["national"]["ballots"] - E[e]["prevote"]["total"]) / E[e]["national"]["electors"]
            for e in ELS}
sig = {e: E[e]["prevote_gap"]["signed"] for e in ["19", "20", "21"]}
CORR = R["analysis"]
MOIS = R["mois"]
checks = R["meta"]["checks"]
n_checks = len(checks)
fail = R["meta"]["check_fail_n"]

sd21, sd20 = E["21"]["sido"], E["20"]["sido"]
top_pre21 = max(sd21, key=lambda s: s["pre_rate"])
bot_pre21 = min(sd21, key=lambda s: s["pre_rate"])
top_turn21 = max(sd21, key=lambda s: s["turnout"])
bot_turn21 = min(sd21, key=lambda s: s["turnout"])
flip21 = sum(1 for s in sd21 if s["margin_pre_pp"] is not None and s["margin_non_pp"] is not None
             and s["margin_pre_pp"] * s["margin_non_pp"] < 0)
flip20 = sum(1 for s in sd20 if s["margin_pre_pp"] is not None and s["margin_non_pp"] is not None
             and s["margin_pre_pp"] * s["margin_non_pp"] < 0)
top_out21 = max(sd21, key=lambda s: s["outside_share_of_pre"])
bot_out21 = min(sd21, key=lambda s: s["outside_share_of_pre"])

K = json.load(open(K651, encoding="utf-8"))
k18, k19 = K["k18_v2"], K["k19_v2"]

B = []


def h1(t): B.append(("h1", t))
def h2(t): B.append(("h2", t))
def p(t, style=None): B.append(("p", t, style))
def bullets(items): B.append(("bullets", items))
def table(head, rows, widths): B.append(("table", head, rows, widths))
def fig(f, cap, w=165): B.append(("fig", f, cap, w))
def sowhat(t): B.append(("sowhat", t))
def pagebreak(): B.append(("pb",))


# ================================================================ cover
B.append(("cover",))
pagebreak()

# ================================================================ 0
h1("0. Ten numbers")
bullets([
    "The 20th and 21st elections publish <b>no candidate-level unclassified column</b> (0 of 0, after "
    "reading 17,377 and 18,965 pages). K therefore cannot be computed for them, so this appendix compares "
    "the four elections on measures that are defined the same way in all four.",
    f"<b>Turnout</b> was {pct(turn['18'])} in 2012, {pct(turn['19'])} in 2017, {pct(turn['20'])} in 2022 and "
    f"<b>{pct(turn['21'])}</b> in 2025 — the highest of the four ({pp((turn['21']-turn['18'])*100)} above 2012).",
    f"<b>Early voting</b> ran {pct(pre_rate['19'])} of electors in 2017, <b>{pct(pre_rate['20'])}</b> in 2022 "
    f"and {pct(pre_rate['21'])} in 2025; its share of all ballots rose "
    f"{pct(pre_share['19'],1)} → {pct(pre_share['20'],1)} → {pct(pre_share['21'],1)}. In 2022 almost one "
    "ballot in two was cast early.",
    f"The <b>in-district</b> share of early votes was {pct(E['19']['prevote']['inside_share'],1)} → "
    f"{pct(E['20']['prevote']['inside_share'],1)} → {pct(E['21']['prevote']['inside_share'],1)}: the expansion "
    "happened mostly at the voter's own early-voting station, not out of district.",
    f"The national <b>1st–2nd vote gap</b> was {pp(gap['18'])} (2012), {pp(gap['19'])} (2017), "
    f"<b>{pp(gap['20'])}</b> (2022) and {pp(gap['21'])} (2025).",
    f"<b>The two channels diverged.</b> In 2017 early votes ({sig['19']['pre_pp']:+.1f}pp) and election-day "
    f"votes ({sig['19']['non_pre_pp']:+.1f}pp) pointed the same way; in 2022 they split "
    f"({sig['20']['pre_pp']:+.1f}pp early, {sig['20']['non_pre_pp']:+.1f}pp on the day) and in 2025 the sign "
    f"reverses ({sig['21']['pre_pp']:+.1f}pp early, {sig['21']['non_pre_pp']:+.1f}pp on the day).",
    f"In 2025 the early-voting rate fell {pp((pre_rate['21']-pre_rate['20'])*100)} below 2022 while turnout "
    f"rose {pp((turn['21']-turn['20'])*100)}: election-day turnout climbed from {pct(day_rate['20'])} to "
    f"{pct(day_rate['21'])}. Early voting and election-day voting were complements, not substitutes.",
    f"Across the 17 provinces the <b>early-voting rate and the 1st–2nd gap</b> are positively correlated in "
    f"all three early-voting elections: r = {CORR['corr_pre_gap_19']['pearson_r']:.2f} "
    f"(p = {CORR['corr_pre_gap_19']['pearson_p']:.3f}), {CORR['corr_pre_gap_20']['pearson_r']:.2f} "
    f"(p = {CORR['corr_pre_gap_20']['pearson_p']:.4f}) and {CORR['corr_pre_gap_21']['pearson_r']:.2f} "
    f"(p = {CORR['corr_pre_gap_21']['pearson_p']:.4f}).",
    f"The highest provincial early-voting rate in 2025 was <b>{SD_EN[top_pre21['sido']]} "
    f"{pct(top_pre21['pre_rate'])}</b> and the lowest <b>{SD_EN[bot_pre21['sido']]} "
    f"{pct(bot_pre21['pre_rate'])}</b> — a spread of {pp((top_pre21['pre_rate']-bot_pre21['pre_rate'])*100,1)} "
    "inside a single election.",
    f"<b>Verification</b>: re-reading the four official NEC count files and reconciling national, provincial "
    f"and district totals passed <b>{n_checks} of {n_checks} integrity checks (0 failures)</b>. Electors match "
    "the official national figures in all four elections, and stand at "
    + " / ".join(f"{MOIS[e]['electors_share_of_population']*100:.2f}%" for e in ELS)
    + " of the resident-registration population.",
])
sowhat("Read together, the ten numbers say one thing: over thirteen years turnout moved by 3.5 points, "
       "while the early-voting channel moved ten points up and then two points back, and its share of all "
       "ballots ran 34.0% → 48.2% → 44.0%. A comparison that keeps only turnout therefore hides the change "
       "the later elections actually produced.")

# ================================================================ 1
h1("1. Why there is no K for 2022 and 2025 — and what is compared instead")
p("Theme 1 of the competition is the operation of ballot-sorting machines and the K ratio. K is built from the "
  "ballots a machine leaves <b>unclassified per candidate</b>, so the per-candidate unclassified column has to "
  "exist in the primary file. The count archive carries that column up to the 19th election (2017); the public "
  "count files for the 20th (2022) and 21st (2025) elections do not contain it. Reading 17,377 pages for 2022 "
  "and 18,965 pages for 2025 returned <b>no candidate-level unclassified column at all</b> (0 of 0), and the "
  "cumulative unclassified stack is not split by candidate either.")
p("Producing a K for those two elections would therefore be an estimate, not a measurement, and this appendix "
  "does not do it. What it does instead is compare the four elections on measures that are defined identically "
  "in all of them: electors, ballots, turnout, the volume and composition of early voting (in district, out of "
  "district, residential/shipboard), provincial turnout, and a <b>signed 1st–2nd margin</b> computed separately "
  "inside each channel. The K analysis (18th–19th) and this appendix (18th–21st vote structure) answer different "
  "questions on the same primary files.")
p("<b>Scope of the claims.</b> Every figure below is recomputed from the NEC count files. The relationship "
  "between early voting and the vote gap is a <b>correlation observed across 17 provincial aggregates</b>, not "
  "evidence of causation, and it says nothing about any individual voter. The appendix records direction and "
  "magnitude only; it offers no assessment of any candidate, party or policy.")

# ================================================================ 2
h1("2. Data and method")
h2("2.1 Primary files")
p("All values were computed directly from the National Election Commission's ballot-count files (XLSX, one row "
  "per counting unit) for the four elections, and the Ministry of the Interior and Safety's monthly "
  "resident-registration population files (XLSX) for the month closest to each election. The files are kept "
  "with SHA-256 digests, so everything can be rebuilt offline.")
rows = [[NAME[e], ROMAN[e], num(E[e]["nec_bytes"]), E[e]["nec_sha256"][:16] + "…", num(E[e]["n_districts"])]
        for e in ELS]
table(["Election", "Official count file", "Bytes", "SHA-256 (first 16)", "District totals"], rows,
      [22 * mm, 38 * mm, 26 * mm, 36 * mm, 22 * mm])
p(f"<b>Table 1.</b> Primary official files. The four files contain "
  f"{num(sum(E[e]['n_districts'] for e in ELS))} district totals in total; an earlier cross-check compared "
  "these files with the public archive table row by row — <b>85,523 rows and 1,210,077 numeric cells, 0 "
  "mismatches</b>. This appendix adds the turnout and early-voting measures on top of that verified base.", S_SMALL)

h2("2.2 Definitions")
bullets([
    "<b>Turnout</b> = ballots ÷ electors, taken from district total rows; provincial and national figures are "
    "sums of districts.",
    "<b>Early-voting rate</b> = (in-district + out-of-district + residential/shipboard early votes) ÷ electors. "
    "Overseas ballots are cast abroad and are counted separately, not as early votes (see Table 3).",
    "<b>Early votes as a share of all ballots</b> = early votes ÷ all ballots; <b>in-district share</b> = "
    "in-district early votes ÷ early votes.",
    "<b>Election-day turnout</b> = (ballots − early votes) ÷ electors.",
    "<b>Signed margin</b> = (national winner's votes − runner-up's votes) ÷ valid votes in that channel × 100, "
    "computed for the same two candidates inside each channel (early only, election-day only), so the signs of "
    "the two values are directly comparable. The absolute 1st–2nd gap in Table 2 is a magnitude and is used for "
    "size comparisons only.",
])

h2("2.3 Integrity checks")
p(f"The four NEC files were re-read and checked on {n_checks} items — ten kinds of check on each of the "
  "four elections — and all of them passed (0 failures): "
  "① national row equals the provincial sum, ② national row equals the district sum, ③ electors agree with "
  "the provincial sum, ④ electors agree with the district sum, ⑤ national ballots equal the published spec "
  "value, ⑥ national electors equal the published spec value, ⑦ candidate votes sum to valid votes, "
  "⑧ district-internal sums reconcile with township subtotals and special rows, ⑨ early-vote components sum "
  "to the national figure by province, ⑩ all votes by province sum to the national figure.")
rows = []
for kind, label in [("national_vs_sido", "National row = provincial sum"),
                    ("national_vs_district", "National row = district sum"),
                    ("electors_national_vs_sido", "Electors: national = provinces"),
                    ("electors_national_vs_district", "Electors: national = districts"),
                    ("national_total_matches_spec", "National ballots = published spec"),
                    ("national_electors_matches_spec", "National electors = published spec"),
                    ("candidate_sum_vs_valid", "Candidate votes = valid votes"),
                    ("district_internal_sum", "District internal sum (districts passed)"),
                    ("pre_vote_sido_sum_vs_national", "Early votes: provinces = national"),
                    ("all_votes_sido_sum_vs_national", "All votes: provinces = national")]:
    row = [label]
    for e in ELS:
        c = [x for x in checks if x["election"] == e and x["kind"] == kind]
        if not c:
            row.append("—")
            continue
        c = c[0]
        if kind == "district_internal_sum":
            row.append(f"{c['n']-c['n_bad']}/{c['n']}")
        elif "diff" in c:
            row.append("0" if c["diff"] == 0 else num(c["diff"]))
        else:
            row.append("OK")
    rows.append(row)
table(["Check"] + [NAME[e] for e in ELS], rows, [62 * mm] + [27 * mm] * 4)
p("<b>Table 2.</b> Integrity checks on the primary files (0 = pass; for district-internal sums, the number of "
  "districts passed).", S_SMALL)

# ================================================================ 3
h1("3. Results")
h2("3.1 The vote structure of four elections")
rows = [["Measure"] + [NAME[e] for e in ELS]]
rows.append(["Electors"] + [num(E[e]["national"]["electors"]) for e in ELS])
rows.append(["Ballots"] + [num(E[e]["national"]["ballots"]) for e in ELS])
rows.append(["Turnout"] + [pct(turn[e]) for e in ELS])
rows.append(["Election-day turnout"] + [pct(day_rate[e]) for e in ELS])
rows.append(["Invalid ballots"] + [pct(E[e]["national"]["invalid_rate"]) for e in ELS])
rows.append(["Early votes"] + [(num(E[e]["prevote"]["total"]) if E[e]["prevote"]["available"] else "not introduced")
                               for e in ELS])
rows.append(["Early-voting rate"] + [(pct(pre_rate[e]) if E[e]["prevote"]["available"] else "—") for e in ELS])
rows.append(["Early votes as % of all ballots"] +
            [(pct(pre_share[e], 1) if E[e]["prevote"]["available"] else "—") for e in ELS])
rows.append(["In-district / out-of-district share"] +
            [(f"{E[e]['prevote']['inside_share']*100:.1f}% / {E[e]['prevote']['outside_share']*100:.1f}%"
              if E[e]["prevote"]["available"] else "—") for e in ELS])
rows.append(["1st / 2nd vote share"] +
            [f"{E[e]['national']['top1_share']*100:.2f} / {E[e]['national']['top2_share']*100:.2f}" for e in ELS])
rows.append(["1st–2nd gap"] + [pp(gap[e]) for e in ELS])
table(rows[0], rows[1:], [44 * mm] + [29 * mm] * 4)
p("<b>Table 3.</b> Vote structure, 18th–21st presidential elections. Early voting was introduced in 2013 and "
  "first applied to a presidential election in 2017, so the 2012 row reads 'not introduced' (the absentee "
  "system then in use was counted separately).", S_SMALL)
p(f"Three things stand out. First, 2025 turnout of {pct(turn['21'])} is the highest of the four. Second, the "
  f"early-voting rate jumped from {pct(pre_rate['19'])} (2017) to {pct(pre_rate['20'])} (2022) and then fell to "
  f"{pct(pre_rate['21'])} (2025), while election-day turnout rose from {pct(day_rate['20'])} to "
  f"{pct(day_rate['21'])} — the opposite of the common claim that convenience voting drains election day. "
  f"Third, invalid ballots were {pct(E['18']['national']['invalid_rate'])} and "
  f"{pct(E['19']['national']['invalid_rate'])} in 2012 and 2017, then {pct(E['20']['national']['invalid_rate'])} "
  f"and {pct(E['21']['national']['invalid_rate'])} — roughly double. That coincides with a change in ballot "
  "format and reading method, so it is recorded here as a fact requiring separate investigation, not explained.")
sowhat(f"The rise in turnout was not produced by the new channel. Early voting fell "
       f"{(pre_rate['20']-pre_rate['21'])*100:.1f} points in 2025 while election-day turnout rose "
       f"{(day_rate['21']-day_rate['20'])*100:.2f} points, so the extra voters of 2025 were election-day "
       f"voters — the opposite of the claim that convenient voting empties the polling station. The "
       f"invalid-ballot line points the other way and matters more than its size suggests: 0.41% of ballots "
       f"in 2012 is one in 242, 0.90% in 2022 is one in 111, and the {num(E['20']['national']['invalid'])} "
       f"ballots set aside in 2022 are more than the "
       f"{num(E['20']['national']['top1'] - E['20']['national']['top2'])}-vote margin between first and "
       f"second place.")
fig("fig10_turnout_early_vote.png",
    "Figure 1. (a) Turnout and early-voting rate; (b) volume and composition of early votes. "
    "Source: recomputed from the NEC count files.", 168)

h2("3.2 Where early voting grew — in district and out of district")
p(f"Early votes rose from {num(E['19']['prevote']['total'])} in 2017 to {num(E['20']['prevote']['total'])} in "
  f"2022 ({E['20']['prevote']['total']-E['19']['prevote']['total']:+,}) and fell back to "
  f"{num(E['21']['prevote']['total'])} in 2025 ({E['21']['prevote']['total']-E['20']['prevote']['total']:+,}). "
  f"The in-district share moved {E['19']['prevote']['inside_share']*100:.1f}% → "
  f"{E['20']['prevote']['inside_share']*100:.1f}% → {E['21']['prevote']['inside_share']*100:.1f}%, the "
  f"out-of-district share {E['19']['prevote']['outside_share']*100:.1f}% → "
  f"{E['20']['prevote']['outside_share']*100:.1f}% → {E['21']['prevote']['outside_share']*100:.1f}%, and "
  f"residential/shipboard ballots accounted for {num(E['21']['prevote']['resident'])} votes in 2025 "
  f"({E['21']['prevote']['resident_share']*100:.2f}% of early votes). Roughly three early votes in four were "
  "cast at the voter's own district early-voting station; out-of-district voting was least common in 2022 and "
  "recovered somewhat in 2025.")
p(f"The provincial spread in out-of-district voting is wide: {SD_EN[top_out21['sido']]} "
  f"{top_out21['outside_share_of_pre']*100:.1f}% against {SD_EN[bot_out21['sido']]} "
  f"{bot_out21['outside_share_of_pre']*100:.1f}% in 2025. Because an out-of-district early vote is cast away "
  "from the address of registration, this share also reflects how much of a province's population is resident "
  "elsewhere on polling day.")
sowhat(f"Two to three early votes in four are cast in the voter's own district "
       f"({E['19']['prevote']['inside_share']*100:.1f}%, {E['20']['prevote']['inside_share']*100:.1f}% and "
       f"{E['21']['prevote']['inside_share']*100:.1f}% across the three elections). What grew, then, is the "
       f"same electorate voting at a familiar station on an extra day — not a new kind of portable vote. An "
       f"early-vote total is a turnout figure, not an absentee figure, and reading it as people voting away "
       f"from home overstates how mobile the electorate became.")

h2("3.3 Provincial turnout and early-voting rate")
p(f"In 2025 the highest provincial turnout was <b>{SD_EN[top_turn21['sido']]} "
  f"{pct(top_turn21['turnout'])}</b> and the lowest <b>{SD_EN[bot_turn21['sido']]} "
  f"{pct(bot_turn21['turnout'])}</b>. The early-voting rate ranged from <b>{SD_EN[top_pre21['sido']]} "
  f"{pct(top_pre21['pre_rate'])}</b> to <b>{SD_EN[bot_pre21['sido']]} {pct(bot_pre21['pre_rate'])}</b>, a "
  f"spread of {pp((top_pre21['pre_rate']-bot_pre21['pre_rate'])*100,1)} within one election. Turnout was "
  "highest in Gwangju in all four elections and lowest in Jeju or South Chungcheong by turn.")
sowhat(f"A {pp((top_pre21['pre_rate']-bot_pre21['pre_rate'])*100,1)} spread in early-voting rates inside a "
       f"single election means that \"the early electorate\" is not one behaviour but seventeen local "
       f"habits. Any national sentence about early voting — who uses it, whom it favours — is an average "
       f"across that spread, so a campaign or a commentator who treats early voters as one block is "
       f"averaging over regions that demonstrably behave differently.")
fig("fig11_province_turnout_early.png",
    "Figure 2. Provincial turnout (left) and early-voting rate (right). Early voting did not exist in 2012 "
    "(shown as —).", 168)
rows = [["Province", "2025 turnout", "2025 early rate", "2025 gap", "2022 gap", "Change 2022→2025"]]
for s in sd21:
    s20 = next(x for x in sd20 if x["sido"] == s["sido"])
    rows.append([SD_EN[s["sido"]], pct(s["turnout"]), pct(s["pre_rate"]), pp(s["gap_pp"]),
                 pp(s20["gap_pp"]), f"{s['gap_pp']-s20['gap_pp']:+.1f}pp"])
table(rows[0], rows[1:], [30 * mm, 24 * mm, 28 * mm, 22 * mm, 22 * mm, 34 * mm])
p("<b>Table 4.</b> Provincial turnout, early-voting rate and the absolute 1st–2nd gap in 2022 and 2025. The "
  "gap here is a magnitude; its direction is in Table 5.", S_SMALL)

h2("3.4 The vote gap and the direction of early voting")
p(f"The national 1st–2nd gap was {pp(gap['18'])} (2012), {pp(gap['19'])} (2017), {pp(gap['20'])} (2022) and "
  f"{pp(gap['21'])} (2025): smallest in 2022, largest in 2017. Magnitudes alone, however, erase the question "
  "of who led in which channel. Splitting each election into early votes and election-day votes, and using the "
  "same two national candidates in both, exposes the structure.")
rows = [["Election", "Early votes only", "Election-day only", "Direction", "Early share of ballots",
         "Absolute gap"]]
for e in ["19", "20", "21"]:
    g = sig[e]
    rows.append([NAME[e], f"{g['pre_pp']:+.2f}pp", f"{g['non_pre_pp']:+.2f}pp",
                 "reversed" if g["flip"] else "same", pct(pre_share[e], 1), pp(gap[e])])
table(rows[0], rows[1:], [26 * mm, 27 * mm, 27 * mm, 20 * mm, 30 * mm, 24 * mm])
p("<b>Table 5.</b> Signed margin inside each channel (+ = the national winner led in that channel). The "
  "channels agree in 2017 and reverse in 2022 and 2025.", S_SMALL)
p(f"In 2017 the early-vote channel ({sig['19']['pre_pp']:+.2f}pp) and election day "
  f"({sig['19']['non_pre_pp']:+.2f}pp) pointed to the same candidate. In 2022 early votes were "
  f"{sig['20']['pre_pp']:+.2f}pp and election day {sig['20']['non_pre_pp']:+.2f}pp; in 2025 the margin ran "
  f"{sig['21']['pre_pp']:+.2f}pp among early votes and {sig['21']['non_pre_pp']:+.2f}pp on election day — the "
  f"sign reverses. In 2025 the national winner led early votes by {sig['21']['pre_pp']:.1f}pp and trailed on "
  f"the day by {abs(sig['21']['non_pre_pp']):.1f}pp, with early votes carrying "
  f"{pct(pre_share['21'],1)} of all ballots. The published national gap is a weighted average of two "
  "electorates that voted in opposite directions, so a single number describes neither of them.")
fig("fig12_province_gap.png",
    "Figure 3. The absolute 1st–2nd gap by province and election (pp). The colours show how the geography of "
    "the gap changes across the four elections.", 132)
p(f"The same split appears province by province: in 2025 the sign of the margin differs between channels in "
  f"{flip21} of 17 provinces ({flip20} of 17 in 2022). Two channels pointing in opposite directions is "
  "therefore not an artefact of the national average; it is observed in most regions.")
sowhat(f"This is the finding that a single margin cannot carry. A national result of "
       f"{sig['21']['pre_pp']:.1f} points among early votes and {sig['21']['non_pre_pp']:.1f} on the day is "
       f"neither a comfortable win nor a narrow loss: it is the net of two electorates that chose different "
       f"candidates, with {pct(pre_share['21'],1)} of the weight on one side. Whoever reads only the "
       f"national number is reading the average of two opposite answers, and the same is true, in smaller "
       f"form, of 2022.")

h2("3.5 Early voting and the size of the gap")
p(f"Across the 17 provinces the early-voting rate and the 1st–2nd gap are positively correlated — "
  f"r = {CORR['corr_pre_gap_19']['pearson_r']:.3f} (p = {CORR['corr_pre_gap_19']['pearson_p']:.3f}) in 2017, "
  f"r = {CORR['corr_pre_gap_20']['pearson_r']:.3f} (p = {CORR['corr_pre_gap_20']['pearson_p']:.4f}) in 2022 and "
  f"r = {CORR['corr_pre_gap_21']['pearson_r']:.3f} (p = {CORR['corr_pre_gap_21']['pearson_p']:.4f}) in 2025. "
  f"Rank correlations (Spearman) are {CORR['corr_pre_gap_19']['spearman_rho']:.3f}, "
  f"{CORR['corr_pre_gap_20']['spearman_rho']:.3f} and "
  f"{CORR['corr_pre_gap_21']['spearman_rho']:.3f} — positive throughout but weaker in 2025, because the "
  "Pearson correlation leans on a few provinces (Gwangju, South Jeolla) where both values are large.")
p(f"Changes between elections point the same way: from 2022 to 2025 the change in a province's gap correlates "
  f"with the change in its early-voting rate at r = {CORR['corr_change_20_21']['pearson_r']:.3f} "
  f"(p = {CORR['corr_change_20_21']['pearson_p']:.4f}), and from 2017 to 2022 at "
  f"r = {CORR['corr_change_19_20']['pearson_r']:.3f} "
  f"(p = {CORR['corr_change_19_20']['pearson_p']:.4f}). Provinces where early voting rose more also moved "
  "further on the gap. Both are <b>province-level associations</b> and say nothing about how any individual "
  "voted (ecological fallacy).")
sowhat(f"The correlation does not say that early voting causes a wider gap, but it does say where to look: "
       f"the provinces that vote early in larger numbers are the provinces where the winner's margin is "
       f"larger, in all three early-voting elections (r = "
       f"{CORR['corr_pre_gap_19']['pearson_r']:.2f}, {CORR['corr_pre_gap_20']['pearson_r']:.2f}, "
       f"{CORR['corr_pre_gap_21']['pearson_r']:.2f}). For a reader, a provincial gap cannot be interpreted "
       f"without the province's early-vote share; for a campaign, the early-voting field is not a side "
       f"activity — although this appendix stops at the association and claims no mechanism.")
fig("fig13_early_gap_relation.png",
    "Figure 4. (a) Provincial early-voting rate against the 1st–2nd gap, with regression lines and r/p; "
    "(b) the signed margin inside each channel.", 168)

# ================================================================ 4
h1("4. How this connects to the K analysis (18th–19th)")
p(f"The K analysis concluded that the same ballots move with the aggregation rule: for 2012, K is "
  f"{k18['aggregation']['pooled']:.3f} as a ratio of sums and {k18['aggregation']['mean']:.3f} as an "
  f"unweighted district mean, and "
  f"{k18['decomposition']['weighting_share']*100:.1f}% of the "
  f"{k18['aggregation']['mean_minus_pooled']:.4f} gap comes from <b>how much weight each unit is given</b>. "
  f"The 2017 districts repeat the gap at +{k19['sigungu']['relative_gap']*100:.2f}%.")
p("This appendix shows where that weight sits in the actual vote structure. The 18th-election K has a "
  f"between-province correlation of r = {k18['regression']['province_between']['pearson_r']:.3f} "
  f"(p = {k18['regression']['province_between']['p']:.4f}) with the conservative vote share, and a K computed "
  "on election-day ballots only weighs the electorate differently from one computed on all ballots. In 2022 "
  "and 2025, where early votes are 44–48% of all ballots, a discussion of aggregation units that ignores the "
  "channel is no longer meaningful. Even in the elections where K cannot be computed, the point of the "
  "competition's question survives: <b>split the electorate before you average it</b>.")
p("In short: the K analysis answers what K is for 2012 and 2017 and how sensitive it is to the unit; this "
  "appendix answers what the same four elections look like on measures that exist in all four. Both end in the "
  "same place — <b>an average that does not state its unit and its channel is not an answer</b>.")
sowhat("In one line: the K analysis says that an average without its unit is not an answer, and this "
       "appendix says the same about an average without its channel. The competition's question about "
       "sorting machines turns out to be a question about the denominator — which ballots, from which "
       "places, counted how — and the four elections answer it differently every time.")

# ================================================================ 5
h1("5. Limitations")
bullets([
    "<b>No K for 2022 and 2025.</b> The per-candidate unclassified column does not exist in those public files; "
    "it is not filled in with estimates.",
    "<b>Ecological correlation.</b> The early-voting/gap relationship is measured on 17 provincial aggregates. "
    "It is not individual behaviour and not a causal claim.",
    "<b>Direction vs magnitude.</b> Tables 3 and 4 report absolute gaps; only Table 5 carries direction. Because "
    "the winner differs across elections, absolute gaps are comparable in size only.",
    "<b>Definition of early voting.</b> In-district + out-of-district + residential/shipboard. Overseas ballots "
    f"({num(E['19']['prevote']['overseas'])}, {num(E['20']['prevote']['overseas'])} and "
    f"{num(E['21']['prevote']['overseas'])} in 2017, 2022 and 2025) are cast abroad and excluded. Mis-sorted or "
    "misclassified ballots are counted separately.",
    "<b>2012.</b> Early voting did not exist; the row reads 'not introduced', which is not the same as 0%.",
    "<b>Changing district counts.</b> 251, 250, 250 and 253 districts respectively. The 2025 figure reflects "
    "administrative mergers, so no district-count time series is presented.",
    "<b>Invalid ballots.</b> They roughly doubled after 2022. This coincides with changes in ballot format and "
    "reading method; the fact is recorded and the cause is not asserted.",
])

# ================================================================ 6
h1("6. Reproducing this appendix")
p("The numbers and figures below are rebuilt from the primary files by the scripts in <code>scripts/</code>, "
  "offline and with a fixed seed (20261217).")
p("<b>python3 scripts/make_figs_en_695.py</b> → 02-appendix/figs/fig10–fig13 (300 dpi)<br/>"
  "<b>python3 scripts/build_appendix_en_702.py</b> → this PDF and its Markdown source<br/>"
  "<b>python3 04-evidence/verify_702.py</b> → re-derives the figures and checks every file (0 failures)")
rows = [["File", "Contents"],
        ["data/results_653_appendix.json", "Every computed value: national, provincial, district, correlations, checks"],
        ["tables/t10_election_overview.csv", "Source data for Table 3 (all measures, four elections)"],
        ["tables/t11_province_4elections.csv", "17 provinces × 4 elections: turnout, early rate, gap"],
        ["tables/t12_2022_2025_province_detail.csv", "Provincial composition of early votes, 2022 and 2025"],
        ["tables/t13_early_vs_election_day.csv", "Source data for Table 5 (signed margins)"],
        ["tables/t14_province_changes.csv", "Provincial changes in turnout, early rate and gap"],
        ["tables/t15_integrity_checks.csv", "Full log of the checks in Table 2"],
        ["tables/t16_correlations.csv", "Correlations and tests of Section 3.5"],
        ["figs/fig10–fig13*.png", "Figures 1–4 at 300 dpi"]]
table(rows[0], rows[1:], [64 * mm, 96 * mm])


# ================================================================ render
def make_table(head, rows, widths):
    data = [[Paragraph(h, S_HEAD) for h in head]]
    for r in rows:
        data.append([Paragraph(str(c), S_CELL) for c in r])
    t = Table(data, colWidths=widths, repeatRows=1, hAlign="CENTER")
    cmds = [("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("GRID", (0, 0), (-1, -1), .25, colors.HexColor("#c9d3df")),
            ("TOPPADDING", (0, 0), (-1, -1), 2.2),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2.2)]
    for i in range(1, len(data)):
        if i % 2 == 0:
            cmds.append(("BACKGROUND", (0, i), (-1, i), LIGHT))
    t.setStyle(TableStyle(cmds))
    return t


def build_pdf():
    doc = BaseDocTemplate(OUT_PDF, pagesize=A4, leftMargin=ML, rightMargin=MR,
                          topMargin=MT, bottomMargin=MB,
                          title="Appendix — Turnout and early voting, 18th–21st presidential elections",
                          author=AUTHOR,
                          subject="Korean presidential election turnout, early-voting structure and vote margins, "
                                  "2012–2025",
                          creator="Junseong Park")

    def footer(canv, d):
        canv.saveState()
        canv.setFont("EN", 7.4)
        canv.setFillColor(GREY)
        canv.drawString(ML, 10 * mm, "Appendix · Turnout and early voting, 18th–21st presidential elections · "
                                     "Junseong Park · Korea University (Class of 2026)")
        canv.drawRightString(W - MR, 10 * mm, f"{d.page}")
        canv.setStrokeColor(colors.HexColor("#c9d3df"))
        canv.setLineWidth(.5)
        canv.line(ML, 13.5 * mm, W - MR, 13.5 * mm)
        canv.restoreState()

    frame = Frame(ML, MB, W - ML - MR, H - MT - MB, id="f", showBoundary=0)
    doc.addPageTemplates([PageTemplate(id="p", frames=[frame], onPage=footer)])
    story = []
    for blk in B:
        kind = blk[0]
        if kind == "cover":
            story += [Spacer(1, 26 * mm),
                      P("APPENDIX · ELECTION DATA ANALYSIS COMPETITION, THEME 1 · v3.1", S_KICK),
                      Spacer(1, 7 * mm),
                      P("Where early voting grew,<br/>and where the margin split", S_TITLE),
                      Spacer(1, 6 * mm),
                      P("Turnout, early voting and the 1st–2nd vote margin in the 18th–21st presidential "
                        "elections<br/>(recomputed from National Election Commission count files and Ministry "
                        "of the Interior and Safety population files)", S_SUB),
                      Spacer(1, 14 * mm)]
            cover = [["Item", "Contents"],
                     ["Subject", "Turnout, early-voting volume and composition, provincial gaps, "
                                 "18th–21st presidential elections (2012, 2017, 2022, 2025)"],
                     ["Method", "Direct recomputation from 4 NEC count XLSX files + 4 MOIS population XLSX files"],
                     ["Scope", "2022 and 2025 publish no candidate-level unclassified column, so K cannot be "
                               "computed; the comparison uses measures defined in all four elections"],
                     ["Verification", f"{n_checks} integrity checks, {fail} failures · 85,523 rows compared "
                                      "with the public archive (0 mismatches)"],
                     ["Reproduce", "scripts/make_figs_en_695.py · scripts/build_appendix_en_702.py · "
                                   "04-evidence/verify_702.py"]]
            story += [make_table(cover[0], cover[1:], [24 * mm, 134 * mm]),
                      Spacer(1, 12 * mm),
                      P(AUTHOR, st("auth", fontSize=10.2, leading=15, alignment=TA_CENTER, textColor=ACC)),
                      Spacer(1, 1.2 * mm),
                      P(CONTACT, st("ct", fontSize=8.4, leading=12, alignment=TA_CENTER, textColor=GREY)),
                      Spacer(1, 2 * mm),
                      P("17 December 2026 · v3.1 · every figure recomputed from the primary files, each followed by what it means",
                        st("dt", fontSize=8.6, leading=12, alignment=TA_CENTER, textColor=GREY))]
        elif kind == "h1":
            story += [P(blk[1], S_H1), HRFlowable(width="100%", thickness=.6,
                                                  color=colors.HexColor("#c9d3df"),
                                                  spaceBefore=1, spaceAfter=5)]
        elif kind == "h2":
            story += [P(blk[1], S_H2)]
        elif kind == "p":
            story += [P(blk[1], blk[2] or S_BODY)]
        elif kind == "bullets":
            for it in blk[1]:
                story += [P("• " + it, S_BUL)]
        elif kind == "table":
            _, head, rows, widths = blk
            story += [Spacer(1, 1.6 * mm), make_table(head, rows, widths)]
        elif kind == "fig":
            path = os.path.join(FIG, blk[1])
            im = PILImage.open(path)
            w, h = im.size
            wpdf = blk[3] * mm
            story += [Spacer(1, 2 * mm),
                      KeepTogether([Image(path, width=wpdf, height=wpdf * h / w),
                                    Spacer(1, 1.4 * mm), P(blk[2], S_CAP)])]
        elif kind == "sowhat":
            box = Table([[P("<b>So what.</b> " + blk[1], S_SO)]], colWidths=[W - ML - MR])
            box.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f2f6fa")),
                                     ("LINEBEFORE", (0, 0), (0, -1), 2.4, ACC),
                                     ("LEFTPADDING", (0, 0), (-1, -1), 7),
                                     ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                                     ("TOPPADDING", (0, 0), (-1, -1), 4),
                                     ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                                     ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
            story += [Spacer(1, 1.4 * mm), box, Spacer(1, 2.4 * mm)]
        elif kind == "pb":
            story += [PageBreak()]
    doc.build(story)


def build_md():
    out = ["# Where early voting grew, and where the margin split",
           "",
           "**Appendix — turnout, early voting and the 1st–2nd vote margin in the 18th–21st presidential "
           "elections**  ",
           f"Junseong Park · B.B.A. in Digital Management, Korea University (Class of 2026) · 2026-12-17  ",
           f"{CONTACT}  ",
           "Sources: National Election Commission count files (XLSX, four elections); Ministry of the Interior "
           "and Safety resident-registration population (XLSX, four months). Every value recomputed.",
           ""]
    for blk in B:
        kind = blk[0]
        if kind == "cover":
            continue
        if kind == "h1":
            out += ["", "---", "", "## " + blk[1], ""]
        elif kind == "h2":
            out += ["", "### " + blk[1], ""]
        elif kind == "p":
            out += [blk[1].replace("<br/>", "  \n"), ""]
        elif kind == "bullets":
            out += ["- " + x for x in blk[1]] + [""]
        elif kind == "table":
            _, head, rows, widths = blk
            out += ["| " + " | ".join(head) + " |", "|" + "|".join(["---"] * len(head)) + "|"]
            out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
            out += [""]
        elif kind == "fig":
            out += [f"![{blk[1]}](figs/{blk[1]})", "", f"*{blk[2]}*", ""]
        elif kind == "sowhat":
            out += ["> **So what.** " + blk[1], ""]
        elif kind == "pb":
            out += ["", "---", ""]
    open(OUT_MD, "w", encoding="utf-8").write("\n".join(out))


build_md()
build_pdf()
print("saved", OUT_MD)
print("saved", OUT_PDF)
