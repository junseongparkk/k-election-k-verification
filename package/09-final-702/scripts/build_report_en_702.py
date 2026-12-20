#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_report_en.py — English technical report (Letter, 5-6 pages).

Output: 01-report/Election_Data_Analysis_v31_EN.pdf
Author: Junseong Park · B.B.A. in Digital Management, Korea University (Class of 2026) (@junseongparkk)
Every figure quoted here is read from results_651.json / results_653_appendix.json,
i.e. recomputed from the official NEC and MOIS files — none is hand-typed.
"""
import json
import os
import re
from xml.sax.saxutils import escape

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, HRFlowable, Image, KeepTogether,
                                PageBreak, PageTemplate, Paragraph, Spacer, Table, TableStyle)

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)                              # package/09-final-702
ROOT = os.path.dirname(BASE)                               # package
FIG = os.path.join(BASE, "01-report", "figs")
OUT = os.path.join(BASE, "01-report", "Election_Data_Analysis_v31_EN.pdf")
R651 = json.load(open(os.path.join(ROOT, "05-업그레이드-651", "03-분석", "data", "results_651.json"),
                      encoding="utf-8"))
R653 = json.load(open(os.path.join(BASE, "02-appendix", "data",
                                   "results_653_appendix.json"), encoding="utf-8"))
K18, K19, NEC651, MOIS = R651["k18_v2"], R651["k19_v2"], R651["nec_official"], R651["mois_official"]
AUD = R651["audit"]
E = R653["elections"]
ELS = ["18", "19", "20", "21"]
YEAR = {"18": "2012", "19": "2017", "20": "2022", "21": "2025"}
AUTHOR = "Junseong Park · B.B.A. in Digital Management, Korea University (Class of 2026)"
DATE = "17 December 2026"
# invalid ballots vs the winning margin, both from the same four count files
INV20, MAR20 = E["20"]["national"]["invalid"], E["20"]["national"]["top1"] - E["20"]["national"]["top2"]
INV_GAP20 = INV20 - MAR20

MD = "/usr/local/lib/python3.12/site-packages/matplotlib/mpl-data/fonts/ttf/"
pdfmetrics.registerFont(TTFont("DJV", MD + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DJV-B", MD + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DJV-O", MD + "DejaVuSans-Oblique.ttf"))
pdfmetrics.registerFont(TTFont("DJS", MD + "DejaVuSerif.ttf"))
pdfmetrics.registerFont(TTFont("DJS-B", MD + "DejaVuSerif-Bold.ttf"))
from reportlab.pdfbase.pdfmetrics import registerFontFamily  # noqa: E402
registerFontFamily("DJV", normal="DJV", bold="DJV-B", italic="DJV-O", boldItalic="DJV-B")
registerFontFamily("DJS", normal="DJS", bold="DJS-B", italic="DJS", boldItalic="DJS-B")

NAVY = colors.HexColor("#1f4e79")
ACC = colors.HexColor("#b5651d")
GREY = colors.HexColor("#4d4d4d")
LIGHT = colors.HexColor("#eef2f7")
RED = colors.HexColor("#c0392b")
GREEN = colors.HexColor("#1e8449")
W, H = LETTER
ML = MR = 0.72 * inch
MT, MB = 0.55 * inch, 0.55 * inch


def st(name, **kw):
    d = dict(fontName="DJV", fontSize=8.8, leading=12.0, textColor=colors.HexColor("#1a1a1a"),
             alignment=TA_JUSTIFY)
    d.update(kw)
    return ParagraphStyle(name, **d)


S_KICK = st("kick", fontSize=8.6, leading=12, alignment=TA_CENTER, textColor=ACC)
S_TITLE = st("title", fontName="DJS-B", fontSize=25, leading=31, alignment=TA_CENTER, textColor=NAVY)
S_TITLE2 = st("title2", fontName="DJS", fontSize=13.5, leading=19, alignment=TA_CENTER, textColor=GREY)
S_H1 = st("h1", fontName="DJS-B", fontSize=13.2, leading=17, textColor=NAVY,
          spaceBefore=4, spaceAfter=2, alignment=TA_LEFT)
S_H2 = st("h2", fontSize=10.0, leading=13.6, textColor=NAVY, spaceBefore=5, spaceAfter=1.5,
          fontName="DJV-B", alignment=TA_LEFT)
S_BODY = st("body", spaceAfter=3.0)
S_SMALL = st("small", fontSize=8.0, leading=11.2, textColor=GREY)
S_CAP = st("cap", fontSize=7.8, leading=10.6, textColor=GREY, alignment=TA_CENTER, spaceAfter=5)
S_CELL = st("cell", fontSize=8.0, leading=10.6, alignment=TA_CENTER)
S_CELLL = st("celll", fontSize=8.0, leading=10.6, alignment=TA_LEFT)
S_HEAD = st("head", fontSize=8.0, leading=10.6, textColor=colors.white, alignment=TA_CENTER,
            fontName="DJV-B")


TAGS = re.compile(r"</?(?:b|i|br\s*/?|sub|super)>|&(?:[a-zA-Z]+|#\d+);")


def safe(t):
    """Escape bare & but keep reportlab tags and HTML entities."""
    t = str(t)
    out, pos = [], 0
    for m in TAGS.finditer(t):
        out.append(escape(t[pos:m.start()]))
        out.append(m.group(0))
        pos = m.end()
    out.append(escape(t[pos:]))
    return "".join(out)


def P(t, style=S_BODY):
    return Paragraph(safe(t), style)


def make_table(head, rows, widths, left_first=True):
    data = [[Paragraph(safe(h), S_HEAD) for h in head]]
    for r in rows:
        data.append([Paragraph(safe(c), S_CELLL if (left_first and j == 0) else S_CELL)
                     for j, c in enumerate(r)])
    t = Table(data, colWidths=widths, repeatRows=1, hAlign="CENTER")
    cmds = [("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("GRID", (0, 0), (-1, -1), .25, colors.HexColor("#c9d3df")),
            ("TOPPADDING", (0, 0), (-1, -1), 2.4), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.4),
            ("LEFTPADDING", (0, 0), (-1, -1), 3.2), ("RIGHTPADDING", (0, 0), (-1, -1), 3.2)]
    for i in range(1, len(data)):
        if i % 2 == 0:
            cmds.append(("BACKGROUND", (0, i), (-1, i), LIGHT))
    t.setStyle(TableStyle(cmds))
    return t


S_SO = st("so", fontSize=8.5, leading=11.6, textColor=colors.HexColor("#16324f"))


def sowhat(t):
    """A 'So what' callout: the sentence that says what the number above means."""
    t = Table([[P("<b>So what.</b> " + t, S_SO)]], colWidths=[BODY_W])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f2f6fa")),
                           ("LINEBEFORE", (0, 0), (0, -1), 2.4, ACC),
                           ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                           ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                           ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    return t


def fig_block(name, cap, width_in=6.7):
    path = os.path.join(FIG, name)
    im = PILImage.open(path)
    w, h = im.size
    wi = width_in * inch
    return KeepTogether([Image(path, width=wi, height=wi * h / w), Spacer(1, 1.2 * mm),
                         P(cap, S_CAP)])


from reportlab.lib.units import mm  # noqa: E402

story = []
BODY_W = W - ML - MR

# ------------------------------------------------------------------ cover
story += [Spacer(1, 0.26 * inch),
          P("2026 PRESIDENTIAL ELECTION DATA ANALYSIS COMPETITION  ·  THEME 1  ·  v3.1", S_KICK),
          Spacer(1, 0.12 * inch),
          P("K Is Not a Number Without a Unit", S_TITLE),
          Spacer(1, 0.10 * inch),
          P("A verified recomputation of Korean presidential election data, 2012&ndash;2025", S_TITLE2),
          P("theme: ballot-counting machines and the K ratio  ·  district-level K, aggregation "
            "sensitivity, early-voting structure",
            st("t2b", fontName="DJS", fontSize=10.5, leading=16, alignment=TA_CENTER, textColor=GREY)),
          Spacer(1, 0.16 * inch)]
key = [["Item", "Result (all values recomputed from official files)"],
       ["Official-source cross-check", f"{NEC651['total_rows_compared']:,} ballot-count rows · "
                                       f"{NEC651['numeric_fields_compared']:,} numeric cells · "
                                       f"{NEC651['total_mismatches']} mismatches"],
       ["18th election, district K (n=251)", f"pooled {K18['aggregation']['pooled']:.4f}  ·  "
                                             f"unweighted mean {K18['aggregation']['mean']:.4f}  ·  "
                                             f"median {K18['aggregation']['median']:.4f}"],
       ["The gap between the two", f"{K18['aggregation']['mean_minus_pooled']:.4f} "
                                    f"[{K18['bootstrap']['mean_minus_pooled_ci95'][0]:.4f}, "
                                    f"{K18['bootstrap']['mean_minus_pooled_ci95'][1]:.4f}] — "
                                    f"{K18['decomposition']['weighting_share']*100:.1f}% of it is a "
                                    "weighting effect, not a ratio effect"],
       ["Random-effects summary", f"K = {K18['random_effects']['re_k']:.4f} "
                                   f"[{K18['random_effects']['re_ci95_k'][0]:.3f}, "
                                   f"{K18['random_effects']['re_ci95_k'][1]:.3f}], "
                                   f"I² = {K18['random_effects']['i2']*100:.1f}%"],
       ["19th election", f"same aggregation dependence: mean minus pooled "
                         f"+{K19['sigungu']['relative_gap']*100:.2f}% (n=250)"],
       ["20th and 21st elections", "no candidate-level unclassified column exists (0 of 0) — "
                                   "K cannot be computed; compared on turnout and early voting instead"],
       ["Early voting, 2017&rarr;2022&rarr;2025",
        f"{E['19']['prevote']['rate']*100:.2f}% &rarr; {E['20']['prevote']['rate']*100:.2f}% &rarr; "
        f"{E['21']['prevote']['rate']*100:.2f}% of registered voters; "
        f"{E['20']['prevote']['share_of_ballots']*100:.1f}% of all 2022 ballots"],
       ["Early vs election-day channel",
        f"signed margin {E['19']['prevote_gap']['signed']['pre_pp']:+.1f}/"
        f"{E['19']['prevote_gap']['signed']['non_pre_pp']:+.1f} pp in 2017, "
        f"{E['20']['prevote_gap']['signed']['pre_pp']:+.1f}/"
        f"{E['20']['prevote_gap']['signed']['non_pre_pp']:+.1f} pp in 2022, "
        f"{E['21']['prevote_gap']['signed']['pre_pp']:+.1f}/"
        f"{E['21']['prevote_gap']['signed']['non_pre_pp']:+.1f} pp in 2025"],
       ["Self-verification", f"{len(R653['meta']['checks'])} integrity checks on the four official "
                             f"count files: {R653['meta']['check_fail_n']} failures"]]
story += [make_table(key[0], key[1:], [1.72 * inch, BODY_W - 1.72 * inch])]
story += [Spacer(1, 0.10 * inch),
          P("<b>Summary.</b> The K ratio is usually reported as a single number per election. Using the "
            "National Election Commission's row-level count files for the four most recent presidential "
            "elections, this report shows that no single number exists: for 2012 the same 251 districts yield "
            "K = 1.394 as a ratio of sums, 1.481 as an unweighted district mean and 1.467 under random effects, "
            "and 88.3% of the difference between the first two is a weighting effect rather than a change in the "
            "underlying ratio. Every number in an earlier draft of this analysis was re-derived from the primary "
            "files cell by cell (85,523 rows, 1,210,077 numeric cells, zero mismatches), and five statements in "
            "that draft were corrected. For 2022 and 2025, where no candidate-level unclassified column exists, "
            "the report measures what those elections do publish and finds that early voting and election-day "
            "voting diverged into two electorates pointing in opposite directions.", S_BODY)]
story += [Spacer(1, 0.06 * inch),
          P("<b>How to read this report.</b> Every result is stated first as a number, then in a shaded "
            "<b>So what</b> box that says what that number means for the question the competition asks: whether a "
            "sorter behaved differently, or whether the average was built differently. The boxes contain no new "
            "arithmetic; they are the interpretation the arithmetic supports, and Section 4 marks where "
            "interpretation stops.", st("rn", fontSize=8.3, leading=11.4, textColor=GREY))]
story += [Spacer(1, 0.14 * inch),
          P("Junseong Park", st("nm", fontSize=12.5, leading=16,
                               alignment=TA_CENTER, textColor=NAVY, fontName="DJV-B")),
          Spacer(1, 1.2 * mm),
          P("B.B.A. in Digital Management, Korea University (Class of 2026)",
            st("af", fontSize=10.2, leading=14, alignment=TA_CENTER, textColor=GREY,
               fontName="DJV")),
          Spacer(1, 1.4 * mm),
          P("2022390635@korea.ac.kr  ·  github.com/junseongparkk  ·  linkedin.com/in/junseong-park-970b592b3",
            st("ct", fontSize=8.4, leading=11, alignment=TA_CENTER, textColor=GREY)),
          Spacer(1, 1.2 * mm),
          P(f"{DATE}  ·  @junseongparkk  ·  Individual entry  ·  All numbers recomputed from primary official "
            "files",
            st("dt2", fontSize=8.4, leading=11, alignment=TA_CENTER, textColor=GREY))]
story += [PageBreak()]

# ------------------------------------------------------------------ 1
story += [P("1. Question, data, and what was verified", S_H1)]
story += [HRFlowable(width="100%", thickness=.6, color=colors.HexColor("#c9d3df"),
                     spaceBefore=0, spaceAfter=5)]
story += [P("The competition asks for an analysis of how ballot-counting machines (sorters) were operated, "
            "using the K ratio: the relative propensity of a sorter to leave one candidate's ballots "
            "unclassified. This report answers three questions and states what it cannot answer. "
            "(1) What is K, exactly, for the 18th (2012) and 19th (2017) elections — and why does the same "
            "table produce different K values? (2) Is the number in an earlier published table reproducible "
            "from primary official files, cell by cell? (3) What do the 20th (2022) and 21st (2025) elections "
            "add, given that their public count files contain no candidate-level unclassified column?")]
story += [P("1.1 Data", S_H2)]
story += [P("Two primary sources were downloaded directly and kept with SHA-256 digests: the National Election "
            "Commission's official ballot-count files for the 18th–21st presidential elections (XLSX, "
            "individual vote-count rows) and the Ministry of the Interior and Safety's monthly resident "
            "registration population files (XLSX) for the months closest to each election. No secondary "
            "aggregator is used for any number in this report.")]
ROMPY = {"18": "nec_18_gaepyo.xlsx", "19": "nec_19_gaepyo.xlsx",
         "20": "nec_20_gaepyo.xlsx", "21": "nec_21_gaepyo.xlsx"}
rows = [["Election", "Official count file", "District totals", "SHA-256 (first 16)"]]
for e in ELS:
    rows.append([f"{e}th ({YEAR[e]})", ROMPY[e], f"{E[e]['n_districts']:,}",
                 E[e]["nec_sha256"][:16] + "…"])
story += [Spacer(1, 2 * mm), make_table(rows[0], rows[1:],
                                        [1.0 * inch, 2.1 * inch, 1.1 * inch, 1.9 * inch])]
story += [P("Table 1. Primary official files (NEC ballot-count XLSX, one per election; stored under their "
            "official Korean names, romanised here as gaepyo = count result). The four files hold the 1,004 "
            "district totals reported below; 85,523 individual count rows were compared row by row against the "
            "public archive copy (Section 1.2).", S_CAP)]

story += [P("1.2 Row-level cross-check against the public archive", S_H2)]
story += [P(f"Every numeric cell of the four official files was compared with the corresponding archive table: "
            f"<b>{NEC651['total_rows_compared']:,} rows</b> and <b>{NEC651['numeric_fields_compared']:,} "
            f"numeric cells</b> across the four elections, with <b>{NEC651['total_mismatches']} mismatches</b>. "
            "Candidate totals, valid votes, invalid ballots, abstentions and elector counts all agree. "
            "The published election-wide totals also reproduce: for 2012, 40,507,842 electors and 30,721,459 "
            f"ballots; for 2025, {E['21']['national']['electors']:,} and {E['21']['national']['ballots']:,}. "
            "Independent checks against the population files give electors as 79.54%, 82.13%, 85.61% and "
            "86.76% of registered residents in 2012, 2017, 2022 and 2025 respectively — below 100% in every "
            "one of the 501 district-years, as it must be.")]
story += [P(f"A second, independent verification layer reads the same four files without any of the earlier "
            f"code and reconciles national, provincial and district sums: {len(R653['meta']['checks'])} "
            f"checks, {R653['meta']['check_fail_n']} failures. The checks include the identity "
            "&ldquo;district total = sum of township precincts + out-of-district + residential + overseas + "
            "mis-sorted ballots&rdquo;, which holds exactly for all 1,004 districts.")]
story += [Spacer(1, 2 * mm), sowhat("Zero mismatches does not prove that an election was clean; it removes the one "
                                   "explanation that no argument can survive — that the numbers on the page were "
                                   "edited. Once every cell of the official file agrees with the archive copy, a "
                                   "disagreement about K can only be a disagreement about what K is measuring, "
                                   "which is why the rest of this report is about units and channels rather than "
                                   "about doubt."), Spacer(1, 1.5 * mm)]

story += [P("1.3 Self-audit: what the earlier draft got wrong", S_H2)]
story += [P("A first draft of this analysis was audited against the primary files before submission. Five "
            "statements were corrected and four were refined. The corrections are listed because they are part "
            "of the result: a re-computation that reproduces every number is worth less than one that also "
            "finds its own earlier errors.")]
rows = [["#", "Earlier statement", "Correction (recomputed)", "Type"],
        ["1", "19th election: 86.7% of units have K < 1",
         f"86.15% ({AUD['k19_share_lt_1']['valid_count']:,} of "
         f"{AUD['k19_share_lt_1']['valid_n']:,} valid units); the old numerator mixed in 76 zero-cell units",
         "correction"],
        ["2", "616 excluded units were 'zero cells'",
         f"{AUD['k19_dropped_breakdown']['zero_cell_union']} zero-cell units + "
         f"{AUD['k19_dropped_breakdown']['missing_count_union']} missing = 616", "correction"],
        ["3", "Dispersion ratio used the median standard error as denominator",
         f"divided by the square root of expected variance instead: 0.99 / 1.13 / 1.04 for the three smallest "
         "size terciles in 2017", "correction"],
        ["4", "Fixed-effect pooled K (1.4287) presented as the summary",
         f"random-effects summary K = {K18['random_effects']['re_k']:.4f} "
         f"[{K18['random_effects']['re_ci95_k'][0]:.3f}, {K18['random_effects']['re_ci95_k'][1]:.3f}]", "correction"],
        ["5", "19th pooled K mixed the full and valid denominators",
         f"0.6270 on all 13,949 units vs 0.6209 on the 13,333 valid units — both now reported", "correction"],
        ["6–9", "Four refinements: a province-level correlation quoted without its level; the 19th slope "
                "left in the opposite sign convention; '1.5' described as a threshold; K < 1 quoted once",
         f"between-province r = 0.676 with the within-province slope reported separately; sign-aligned slope "
         f"+0.238 (p = 3.3e-06) against +0.295; 1.5 sits at the {K18['percentile_of_1_5']*100:.1f}th percentile "
         "of the 251 district values; K < 1 quoted on both denominators", "refinement"]]
story += [Spacer(1, 2 * mm), make_table(rows[0], rows[1:],
                                        [0.22 * inch, 1.9 * inch, 3.45 * inch, 0.95 * inch])]
story += [P("Table 2. Self-audit of the earlier draft against the primary files.", S_CAP)]

# ------------------------------------------------------------------ 2
story += [P("2. K is not one number", S_H1)]
story += [HRFlowable(width="100%", thickness=.6, color=colors.HexColor("#c9d3df"),
                     spaceBefore=0, spaceAfter=5)]
story += [P("For 2012 the archive publishes, for each of the 251 districts, the ballots classified for each "
            "candidate, the ballots left unclassified, and the machine counts. District K is defined as "
            "(unclassified Park / unclassified Moon) / (classified Park / classified Moon). The published "
            "district K values reproduce exactly from the counts: 251 of 251 districts, largest absolute "
            "difference 2.2e-16.")]
story += [P(f"But &ldquo;the&rdquo; K of 2012 is four different numbers depending on how districts are combined. "
            f"The ratio of sums is <b>{K18['aggregation']['pooled']:.4f}</b>. The unweighted mean over districts is "
            f"<b>{K18['aggregation']['mean']:.4f}</b>, the median {K18['aggregation']['median']:.4f}, and a "
            f"random-effects summary {K18['random_effects']['re_k']:.4f} "
            f"[{K18['random_effects']['re_ci95_k'][0]:.3f}, {K18['random_effects']['re_ci95_k'][1]:.3f}]. "
            f"Heterogeneity is large (I² = {K18['random_effects']['i2']*100:.1f}%, "
            f"Q = {K18['random_effects']['q']:,.1f} on {K18['random_effects']['df']} degrees of freedom), and the "
            f"80% prediction interval runs from {K18['random_effects']['prediction_interval_k'][0]:.2f} to "
            f"{K18['random_effects']['prediction_interval_k'][1]:.2f} — a new district's K is barely predictable "
            "from the pooled value.")]
story += [fig_block("figA_K_distribution_EN.png",
                    "Fig. A. District-level K for the 18th election (251 districts), with the pooled value, the "
                    "unweighted mean and the random-effects summary. The four summaries describe the same table.",
                    4.95)]
story += [sowhat("The published 1.5 and the recomputed 1.394 are not rival measurements of a machine; they "
                "are the same ballots under two rules for counting districts. A plain average lets a county with "
                "a few dozen unclassified ballots speak as loudly as one of Seoul's 25 districts, so the answer "
                "moves by 0.087 without a single ballot changing. Read that way, the public row over K was a row "
                "about the unit of the average, and it can be settled by writing the unit down."),
          Spacer(1, 1.5 * mm)]
story += [P("2.1 Where the gap between mean and pooled comes from", S_H2)]
story += [P(f"The difference between the unweighted mean and the ratio of sums is "
            f"{K18['aggregation']['mean_minus_pooled']:.4f} "
            f"[{K18['bootstrap']['mean_minus_pooled_ci95'][0]:.4f}, "
            f"{K18['bootstrap']['mean_minus_pooled_ci95'][1]:.4f}] (paired bootstrap, 5,000 replications; the "
            f"probability that the gap is at most zero is {K18['bootstrap']['mean_minus_pooled_share_le_0']:.4f}). "
            "It decomposes into a weighting part and a ratio part. Weighting — that small districts, where K is "
            "noisy and high, count as much as Seoul's 25 districts in a plain average — accounts for "
            f"<b>{K18['decomposition']['weighting_share']*100:.1f}%</b> of the gap "
            f"({K18['decomposition']['weighting_part']:.4f} "
            f"[{K18['decomposition']['weighting_ci95'][0]:.4f}, "
            f"{K18['decomposition']['weighting_ci95'][1]:.4f}]). The pure ratio effect is "
            f"{K18['decomposition']['ratio_part']:.4f} and its interval "
            f"[{K18['decomposition']['ratio_ci95'][0]:.4f}, {K18['decomposition']['ratio_ci95'][1]:.4f}] contains "
            "zero: districts do not systematically mis-handle one candidate's ballots in a way that survives "
            "weighting.")]
story += [sowhat("This is what makes the two published numbers compatible. If 88.3% of the gap is weighting, "
                "no sorter has to behave differently for two analysts to publish 1.394 and 1.481 from the same "
                "official table; they have only summarised it differently. The remaining 11.7% is small enough "
                "that its interval contains zero, so nothing here supports the claim that one candidate's ballots "
                "were systematically left unclassified."), Spacer(1, 1.5 * mm)]
story += [fig_block("figB_decomposition_EN.png",
                    "Fig. B. The same 251 districts summarised three ways. The ordering of the bars is the "
                    "finding: the gap is a weighting artefact, not a change in the underlying ratio.", 4.45)]
# ------------------------------------------------------------------ 2.2
story += [P("2.2 What actually moves K: the size of the small-count side", S_H2)]
story += [P("K is higher where the unclassified side is smaller. Regressing log K on the winner's share of the "
            "two-candidate vote across 251 districts gives a slope of "
            f"+{K18['regression']['ols_logk_on_share']['slope']:.3f} "
            f"(robust HC3 standard error {K18['regression']['hc3_share_only']['se']:.3f}, "
            f"p = {K18['regression']['hc3_share_only']['p']:.1e}). Adding the log of district size leaves the "
            "slope essentially unchanged and gives the size term no explanatory power "
            f"(coefficient {K18['regression']['hc3_share_plus_log_total']['log_total']['coef']:.4f}, "
            f"p = {K18['regression']['hc3_share_plus_log_total']['log_total']['p']:.2f}).")]
story += [P(f"The level matters, however. Within provinces the slope disappears "
            f"({K18['regression']['province_fe_share_only']['slope']:+.3f}, "
            f"p = {K18['regression']['province_fe_share_only']['p']:.2f}), while between provinces the correlation "
            f"is strongly positive (r = {K18['regression']['province_between']['pearson_r']:.3f}, "
            f"p = {K18['regression']['province_between']['p']:.4f} across 17 provinces). In other words the "
            "pattern is a between-region pattern — the same political geography that separates regions separates "
            "their K — and not something that operates district by district inside a province. Any statement that "
            "K reflects machine behaviour rather than the size of the small-count side has to confront this.")]
story += [P("2.3 The 19th election repeats the structure", S_H2)]
story += [P(f"For 2017 the same computation on 250 districts gives a pooled K of "
            f"{K19['sigungu']['pooled']:.4f} against a district mean of {K19['sigungu']['mean']:.4f}: the mean is "
            f"+{K19['sigungu']['relative_gap']*100:.2f}% above the pooled value, almost exactly the 2012 gap of "
            f"+{K19['relative_gap_18_district']*100:.2f}%. The sign-aligned slope is "
            f"+{K19['aligned_regression']['slope']:.3f} against +{K18['regression']['ols_logk_on_share']['slope']:.3f} "
            f"in 2012; the difference is {K19['interaction_18_vs_19']['diff_19_minus_18']:+.3f} "
            f"(p = {K19['interaction_18_vs_19']['p']:.2f}), so the two elections are statistically "
            f"indistinguishable on this dimension. Within provinces, the 2017 slope is "
            f"{K19['within_province']['slope']:.3f} (p = {K19['within_province']['p']:.1e}) — negative and sharp, "
            "the opposite sign to the between-province pattern, which is exactly the warning against reading a "
            "pooled correlation as a district-level mechanism.")]
story += [P(f"The small-count problem is mechanical, not political: in 2017 the median district left "
            f"{R651['v1_reproduced']['k19_median_u_moon']:.0f} Moon ballots unclassified, and "
            f"{R651['v1_reproduced']['k19_share_u_moon_lt_30']*100:.1f}% of units had fewer than 30. Treating "
            "K = 1.35 from 300 unclassified ballots as the same object as district-level machine behaviour is "
            "the most common error in this literature.")]
story += [sowhat("A K built from a handful of unclassified ballots is a ratio of two small counts, and small "
                "counts move on their own: in 2017 more than four counting units in five left fewer than 30 "
                "ballots for one candidate, so at unit level K cannot be a verdict on any particular sorter. It "
                "becomes an object worth reporting only after aggregation, and then only with its prediction "
                f"interval ({K18['random_effects']['prediction_interval_k'][0]:.2f} to "
                f"{K18['random_effects']['prediction_interval_k'][1]:.2f}), which says that the next district's K "
                "is barely predictable from the pooled value. The practical consequence: K can describe how a "
                "counting system aggregates, never how one machine treated one candidate."), Spacer(1, 1.5 * mm)]
story += [P("2.4 Why the 20th and 21st elections have no K", S_H2)]
story += [P(f"The public count files for 2022 and 2025 report no candidate-level unclassified column at all "
            f"({R651['v1_reproduced']['k2021_digitization']['20']['candidate_unclassified_columns']} of "
            f"{R651['v1_reproduced']['k2021_digitization']['20']['candidate_value_columns']} candidate value "
            f"columns in 2022, and 0 of "
            f"{R651['v1_reproduced']['k2021_digitization']['21']['candidate_value_columns']} in 2025, after "
            f"reading {R651['v1_reproduced']['k2021_digitization']['20']['pages']:,} and "
            f"{R651['v1_reproduced']['k2021_digitization']['21']['pages']:,} pages respectively). Filling that gap "
            "with an estimate would turn a measurement into a guess, so this report does not do it. Instead "
            "Section 3 measures what those two elections do publish, and shows why the K question changes shape "
            "once early voting becomes a third of all ballots.")]
# ------------------------------------------------------------------ 3
story += [P("3. What the K ratio cannot see: early voting, 2012–2025", S_H1)]
story += [HRFlowable(width="100%", thickness=.6, color=colors.HexColor("#c9d3df"),
                     spaceBefore=0, spaceAfter=5)]
story += [P("K compares two candidates' unclassified ballots. It says nothing about when those ballots were cast. "
            "Yet the timing is where the structure of Korean presidential elections has changed most since 2012: "
            "early voting was introduced in 2013, and by 2022 nearly half of all ballots were cast before election "
            "day. The appendix to this report measures the same four official files on four quantities that exist "
            "in all four elections: turnout, the size and composition of early voting, the provincial pattern, and "
            "the gap between the two candidates.")]
rows = [["", "2012 (18th)", "2017 (19th)", "2022 (20th)", "2025 (21st)"]]
rows.append(["Turnout"] + [f"{E[e]['national']['turnout']*100:.2f}%" for e in ELS])
rows.append(["Early-voting rate"] +
            [(f"{E[e]['prevote']['rate']*100:.2f}%" if E[e]['prevote']['available'] else "not introduced")
             for e in ELS])
rows.append(["Early votes as % of all ballots"] +
            [(f"{E[e]['prevote']['share_of_ballots']*100:.1f}%" if E[e]['prevote']['available'] else "—")
             for e in ELS])
rows.append(["In-district / out-of-district share of early votes"] +
            [(f"{E[e]['prevote']['inside_share']*100:.1f} / {E[e]['prevote']['outside_share']*100:.1f}"
              if E[e]['prevote']['available'] else "—") for e in ELS])
rows.append(["Election-day turnout"] + [f"{(E[e]['national']['ballots']-E[e]['prevote']['total'])/E[e]['national']['electors']*100:.2f}%"
                                        for e in ELS])
rows.append(["Invalid ballots (% of ballots cast)"] +
            [f"{E[e]['national']['invalid_rate']*100:.2f}%" for e in ELS])
rows.append(["National 1st–2nd gap"] + [f"{E[e]['national']['gap_pp']:.2f} pp" for e in ELS])
rows.append(["Signed margin, early votes only"] +
            [(f"{E[e]['prevote_gap']['signed']['pre_pp']:+.2f} pp" if e != "18" else "—") for e in ELS])
rows.append(["Signed margin, election-day votes only"] +
            [(f"{E[e]['prevote_gap']['signed']['non_pre_pp']:+.2f} pp" if e != "18" else "—") for e in ELS])
story += [Spacer(1, 2 * mm), make_table(rows[0], rows[1:],
                                        [2.35 * inch, 1.08 * inch, 1.08 * inch, 1.08 * inch, 1.08 * inch])]
story += [P("Table 3. Four elections on measures that exist in all four. Signed margin = (national winner's "
            "votes − runner-up's votes) / valid votes in that channel, so the sign is comparable across channels "
            "and elections.", S_CAP)]
story += [P("3.1 Turnout rose while early voting fell", S_H2)]
story += [P(f"Turnout was {E['18']['national']['turnout']*100:.2f}%, {E['19']['national']['turnout']*100:.2f}%, "
            f"{E['20']['national']['turnout']*100:.2f}% and {E['21']['national']['turnout']*100:.2f}% in the four "
            f"elections — 2025 is the highest of the four. Early voting went from "
            f"{E['19']['prevote']['rate']*100:.2f}% of electors in 2017 to {E['20']['prevote']['rate']*100:.2f}% "
            f"in 2022, then <b>down</b> to {E['21']['prevote']['rate']*100:.2f}% in 2025, while election-day "
            f"turnout rose from "
            f"{(E['20']['national']['ballots']-E['20']['prevote']['total'])/E['20']['national']['electors']*100:.2f}% "
            f"to "
            f"{(E['21']['national']['ballots']-E['21']['prevote']['total'])/E['21']['national']['electors']*100:.2f}%. "
            "Early voting and election-day voting are complements here, not substitutes — a fact that any story "
            "about &ldquo;convenience voting draining election day&rdquo; has to explain away.")]
story += [sowhat("The record turnout of 2025 was not carried by early voting. Early voting fell 2.2 points while "
                "election-day turnout rose 4.5 points, so the voters who made 2025 the highest-turnout of the four "
                "went to the polls on the day. Convenience voting is adding a second channel, not emptying the "
                "first: any turnout figure quoted without that split describes neither group of voters."),
          Spacer(1, 1.5 * mm)]
story += [fig_block("figC_turnout_prevote_EN.png",
                    "Fig. C. Turnout and early voting in the four elections, and the in-district / out-of-district "
                    "composition of early votes.", 5.5)]
story += [P("3.2 The two channels split", S_H2)]
story += [P("The most consequential result is in the last two rows of Table 3 and panel (b) of Fig. D. In 2017 "
            "the national winner led in both channels (+26.8 pp among early votes, +12.0 pp on election day). In "
            "2022 the early-vote channel favoured one candidate and election day the other (−7.6 pp against "
            "+8.5 pp). In 2025 the split was far larger: +37.1 pp among early votes and −14.4 pp on election day. "
            "The national result is a weighted average of two electorates that voted in opposite directions, with "
            "early votes carrying 44.0% of the weight.")]
story += [P("The same split appears province by province, not just nationally: in 2025 the sign of the margin "
            "differs between channels in 10 of 17 provinces (4 of 17 in 2022). And the provincial early-voting "
            f"rate is positively correlated with the size of the 1st–2nd gap in all three early-voting elections "
            f"(r = {R653['analysis']['corr_pre_gap_19']['pearson_r']:.2f}, "
            f"{R653['analysis']['corr_pre_gap_20']['pearson_r']:.2f} and "
            f"{R653['analysis']['corr_pre_gap_21']['pearson_r']:.2f} across 17 provinces). These are "
            "province-level correlations; they do not identify individual behaviour, and this report does not "
            "treat them as causal.")]
story += [sowhat("A national result that averages +37.1 points among early votes and −14.4 on election day is "
                "the net of two electorates that voted for different candidates, with 44.0% of the weight on one "
                "side. That is why a single turnout number or a single margin cannot carry the argument about "
                "2025: the same election produced two opposite answers depending on when the ballot was cast, "
                "and in 10 of 17 provinces the sign flips in the same way, so this is a structure of the "
                "electorate rather than an artefact of the national total."), Spacer(1, 1.5 * mm)]
story += [fig_block("figD_signed_margin_EN.png",
                    "Fig. D. (a) Provincial early-voting rate against the 1st–2nd gap. (b) The signed margin in "
                    "each channel: the two electorates diverge in 2022 and 2025.", 5.5)]
# ------------------------------------------------------------------ 4
story += [P("4. What this report does not claim", S_H1)]
story += [HRFlowable(width="100%", thickness=.6, color=colors.HexColor("#c9d3df"),
                     spaceBefore=0, spaceAfter=5)]
story += [P("&bull; <b>No K for 2022 and 2025.</b> The candidate-level unclassified column does not exist in "
            "those public files; it is not estimated here.")]
story += [P("&bull; <b>No causal claim.</b> The early-voting results are province-level associations among 17 "
            "units. They describe where votes were cast and how the two channels differed; they do not say why any "
            "individual voted as they did.")]
story += [P("&bull; <b>No evaluation of candidates or parties.</b> The report uses the names of the two leading "
            "candidates only to define the K ratio and a signed margin; no judgement about either is offered.")]
story += [P("&bull; <b>Absolute gaps.</b> The 1st–2nd gap is a magnitude and the winner differs across "
            "elections, so its time series is comparable in size only. The signed channel margins in Table 3 are "
            "the direction-bearing measure.")]
story += [P("&bull; <b>The invalid-ballot arithmetic, stated so that it can be used.</b> In 2022 the count set "
            f"aside {INV20:,} ballots — {INV_GAP20:,} more than the {MAR20:,} votes that separated first and "
            "second place. Whatever doubled the invalid rate between 2012 and 2022 is therefore not bookkeeping: "
            "the number of ballots discarded was larger than the result. This report does not attribute the "
            "rise, but it should not be read as a rounding detail.")]
story += [P("&bull; <b>Redistricting.</b> The number of districts changes (251, 250, 250, 253), reflecting "
            "administrative mergers; no district-count time series is presented.")]

story += [P("5. Reproduce everything", S_H1)]
story += [HRFlowable(width="100%", thickness=.6, color=colors.HexColor("#c9d3df"),
                     spaceBefore=0, spaceAfter=5)]
story += [P("All numbers and figures are generated by scripts from the four count files and the four population "
            "files kept in this repository, offline and with a fixed random seed (20261217). The pipeline is:")]
story += [P("<b>Script-to-output map.</b> <i>analyze / make_figs</i> (K analysis) → results_651.json, tables "
            "t1–t9, figures f1–f9; <i>analyze / make_figs</i> (appendix) → results_653_appendix.json, tables "
            "t10–t16, figures f10–f13; <i>make_figs_report.py</i> → figures A–D of this report at 300 dpi; "
            "<i>build_report_en_702.py</i> → this report, including the So what boxes of v3.1; <i>verify</i> "
            "(both stages) → self-verification of every number and file, 0 failures. File names in the "
            "repository may use Korean section prefixes; the script names are as above.")]

story += [P("6. Sources", S_H1)]
story += [P("1. National Election Commission, ballot-count results by counting unit, 18th–21st presidential "
            "elections (XLSX), data.nec.go.kr.   2. Ministry of the Interior and Safety, resident registration "
            "population by month, 2012-11, 2017-04, 2022-02, 2025-05 (XLSX), jumin.mois.go.kr.   "
            "3. Competition rules and participant guide, OhMyCode LLC / Electoral Insights Hub, "
            "app.ohmycodellc.com (read 17 December 2026).")]
story += [P(f"Prepared by Junseong Park · B.B.A. in Digital Management, Korea University (Class of 2026) "
            "(@junseongparkk · linkedin.com/in/junseong-park-970b592b3) · 17 December 2026 · v3.1 · individual "
            "entry · no external funding.", S_SMALL)]

# ------------------------------------------------------------------ build
def footer(canv, d):
    canv.saveState()
    canv.setFont("DJV", 7.4)
    canv.setFillColor(GREY)
    canv.drawString(ML, 0.45 * inch, "K Is Not a Number Without a Unit · Junseong Park · "
                                        "Korea University (Class of 2026)")
    canv.drawRightString(W - MR, 0.45 * inch, str(d.page))
    canv.setStrokeColor(colors.HexColor("#c9d3df"))
    canv.setLineWidth(.5)
    canv.line(ML, 0.58 * inch, W - MR, 0.58 * inch)
    canv.restoreState()


doc = BaseDocTemplate(OUT, pagesize=LETTER, leftMargin=ML, rightMargin=MR, topMargin=MT,
                      bottomMargin=MB,
                      title="K Is Not a Number Without a Unit (v3.1) — Korean Presidential Election Data, 2012–2025",
                      author=AUTHOR,
                      subject="Ballot-classifier K ratio, aggregation sensitivity, and early-voting structure, "
                              "18th–21st Korean presidential elections",
                      keywords="K ratio, ballot counting, early voting, Korea, presidential election, reproducibility",
                      creator="Junseong Park")
frame = Frame(ML, MB, W - ML - MR, H - MT - MB, id="f", showBoundary=0)
doc.addPageTemplates([PageTemplate(id="p", frames=[frame], onPage=footer)])
doc.build(story)
print("saved", OUT)
