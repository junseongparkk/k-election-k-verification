#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""make_figs_en_695.py — English appendix figures (300 dpi) for the 18–21st election structure appendix.

Input : 01-부록-20-21대/data/results_653_appendix.json  (from the v3 working package, unchanged)
Output: 02-appendix/figs/fig10..fig13_*.png
All labels are English; the numbers are read from the JSON, never retyped.
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)                       # 08-영문완전체-695
for cand in ("../07-완전체-653/01-부록-20-21대/data/results_653_appendix.json",
             "../../07-완전체-653/01-부록-20-21대/data/results_653_appendix.json",
             "data/results_653_appendix.json"):
    p = os.path.normpath(os.path.join(BASE, cand))
    if os.path.exists(p):
        JSON = p
        break
else:
    raise SystemExit("results_653_appendix.json not found")

FIG = os.path.join(BASE, "02-appendix", "figs")
os.makedirs(FIG, exist_ok=True)

plt.rcParams.update({"axes.grid": True, "grid.alpha": .25, "figure.dpi": 110,
                     "savefig.dpi": 300, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.unicode_minus": False,
                     "font.family": "DejaVu Sans"})
NAVY, ORANGE, GREY, RED, BLUE2 = "#1f4e79", "#b5651d", "#6b6b6b", "#c0392b", "#2e6f9e"

R = json.load(open(JSON, encoding="utf-8"))
E = R["elections"]
ELS = ["18", "19", "20", "21"]
LBL = {"18": "18th (2012)", "19": "19th (2017)", "20": "20th (2022)", "21": "21st (2025)"}
SHORT = {"18": "18th", "19": "19th", "20": "20th", "21": "21st"}
SD = {"서울": "Seoul", "부산": "Busan", "대구": "Daegu", "인천": "Incheon", "광주": "Gwangju",
      "대전": "Daejeon", "울산": "Ulsan", "세종": "Sejong", "경기": "Gyeonggi", "강원": "Gangwon",
      "충북": "N. Chungcheong", "충남": "S. Chungcheong", "전북": "N. Jeolla",
      "전남": "S. Jeolla", "경북": "N. Gyeongsang", "경남": "S. Gyeongsang", "제주": "Jeju"}
ORDER = ["서울", "부산", "대구", "인천", "광주", "대전", "울산", "세종", "경기",
         "강원", "충북", "충남", "전북", "전남", "경북", "경남", "제주"]


def save(fig, name):
    p = os.path.join(FIG, name)
    fig.savefig(p, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("saved", os.path.relpath(p, BASE))


def f10():
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 4.5))
    ax = axes[0]
    x = np.arange(4)
    turn = [E[e]["national"]["turnout"] * 100 for e in ELS]
    pre = [E[e]["prevote"]["rate"] * 100 if E[e]["prevote"]["available"] else 0 for e in ELS]
    b1 = ax.bar(x - .19, turn, .38, color=NAVY, label="Turnout")
    b2 = ax.bar(x + .19, pre, .38, color=ORANGE, label="Early-voting rate")
    for b, v in zip(b1, turn):
        ax.text(b.get_x() + b.get_width() / 2, v + .35, f"{v:.2f}%", ha="center", fontsize=9.5)
    for i, (b, v) in enumerate(zip(b2, pre)):
        if i == 0:
            ax.text(b.get_x() + b.get_width() / 2, 3.0, "not introduced", ha="center",
                    fontsize=8, color=RED)
        else:
            ax.text(b.get_x() + b.get_width() / 2, v + .35, f"{v:.2f}%", ha="center", fontsize=9.5)
    ax.set_xticks(x, [LBL[e] for e in ELS])
    ax.set_ylim(0, 100)
    ax.set_ylabel("%")
    ax.set_title("(a) Turnout and early-voting rate", fontsize=11.5, color=NAVY, loc="left")
    ax.legend(frameon=True, framealpha=.92, edgecolor="none", fontsize=9, loc="upper left", ncol=2)

    ax = axes[1]
    inside = [E[e]["prevote"]["inside"] / 1e6 if E[e]["prevote"]["available"] else 0 for e in ELS]
    outside = [E[e]["prevote"]["outside"] / 1e6 if E[e]["prevote"]["available"] else 0 for e in ELS]
    resid = [E[e]["prevote"]["resident"] / 1e6 if E[e]["prevote"]["available"] else 0 for e in ELS]
    ax.bar(x, inside, .52, color=BLUE2, label="Early votes in own district")
    ax.bar(x, outside, .52, bottom=inside, color=ORANGE, label="Early votes elsewhere")
    ax.bar(x, resid, .52, bottom=np.array(inside) + np.array(outside), color=GREY,
           label="Residential / shipboard")
    for i, e in enumerate(ELS):
        if e == "18":
            ax.text(i, .4, "not introduced", ha="center", fontsize=8, color=RED)
            continue
        tot = E[e]["prevote"]["total"]
        ins = E[e]["prevote"]["inside_share"] * 100
        ax.text(i, tot / 1e6 + .35, f"{tot/1e6:.2f}m\n({ins:.1f}% in district)",
                ha="center", fontsize=8.6)
    ax.set_xticks(x, [LBL[e] for e in ELS])
    ax.set_ylabel("Early votes (millions)")
    ax.set_ylim(0, 21)
    ax.set_title("(b) Volume and composition of early votes", fontsize=11.5, color=NAVY, loc="left")
    ax.legend(frameon=False, fontsize=8.6, loc="upper left", ncol=1)
    fig.suptitle("Turnout and early-voting structure, 2012–2025 — recomputed from NEC count files",
                 fontsize=12.5, color=NAVY, y=1.02)
    fig.tight_layout()
    save(fig, "fig10_turnout_early_vote.png")


def f11():
    fig, axes = plt.subplots(1, 2, figsize=(11.4, 5.6))
    for ax, key, title, cmap, fmt in [
            (axes[0], "turnout", "(a) Provincial turnout (%)", "Blues", "{:.1f}"),
            (axes[1], "pre_rate", "(b) Provincial early-voting rate (%) — from 2017", "Oranges", "{:.1f}")]:
        M = np.full((len(ORDER), 4), np.nan)
        for i, sd in enumerate(ORDER):
            for j, e in enumerate(ELS):
                v = R["panel_sido"].get(sd, {}).get(e, {}).get(key)
                if v is not None and (key != "pre_rate" or E[e]["prevote"]["available"]):
                    M[i, j] = v * 100
        im = ax.imshow(M, cmap=cmap, aspect="auto",
                       vmin=np.nanmin(M) if key == "turnout" else 20,
                       vmax=np.nanmax(M) if key == "turnout" else 55)
        for i in range(len(ORDER)):
            for j in range(4):
                if np.isnan(M[i, j]):
                    ax.text(j, i, "—", ha="center", va="center", color=GREY, fontsize=9)
                else:
                    v = M[i, j]
                    col = "white" if (key == "turnout" and v > 82) or (key == "pre_rate" and v > 45) else "#222"
                    ax.text(j, i, fmt.format(v), ha="center", va="center", fontsize=8.4, color=col)
        ax.set_xticks(range(4), [SHORT[e] for e in ELS], fontsize=9)
        ax.set_yticks(range(len(ORDER)), [SD[s] for s in ORDER], fontsize=9)
        ax.set_title(title, fontsize=11.5, color=NAVY, loc="left")
        ax.grid(False)
        fig.colorbar(im, ax=ax, fraction=.035, pad=.02, label="%")
    fig.suptitle("Provincial turnout and early-voting rate across four elections (early voting was introduced in 2013)",
                 fontsize=12.5, color=NAVY, y=1.0)
    fig.tight_layout()
    save(fig, "fig11_province_turnout_early.png")


def f12():
    M = np.full((len(ORDER), 4), np.nan)
    for i, sd in enumerate(ORDER):
        for j, e in enumerate(ELS):
            v = R["panel_sido"].get(sd, {}).get(e, {}).get("gap_pp")
            if v is not None:
                M[i, j] = v
    fig, ax = plt.subplots(figsize=(7.6, 6.4))
    im = ax.imshow(M, cmap="RdYlBu_r", aspect="auto", vmin=0, vmax=80)
    for i in range(len(ORDER)):
        for j in range(4):
            v = M[i, j]
            if np.isnan(v):
                continue
            col = "white" if v > 55 else "#222"
            ax.text(j, i, f"{v:.1f}", ha="center", va="center", fontsize=9, color=col)
    ax.set_xticks(range(4), [LBL[e] for e in ELS], fontsize=9.5)
    ax.set_yticks(range(len(ORDER)), [SD[s] for s in ORDER], fontsize=9.5)
    ax.grid(False)
    nat = [E[e]["national"]["gap_pp"] for e in ELS]
    ax.set_title("Provincial 1st–2nd vote gap (pp) — national " + " / ".join(f"{v:.1f}" for v in nat),
                 fontsize=11.5, color=NAVY, loc="left")
    cb = fig.colorbar(im, ax=ax, fraction=.04, pad=.02)
    cb.set_label("1st–2nd gap (pp)")
    fig.tight_layout()
    save(fig, "fig12_province_gap.png")


def f13():
    fig, axes = plt.subplots(1, 2, figsize=(11.4, 4.7))
    ax = axes[0]
    for e, mk, c in [("19", "^", GREY), ("20", "o", ORANGE), ("21", "s", NAVY)]:
        xs, ys = [], []
        for sd in ORDER:
            v = R["panel_sido"].get(sd, {}).get(e, {})
            if v.get("pre_rate") is not None and v.get("gap_pp") is not None:
                xs.append(v["pre_rate"] * 100)
                ys.append(v["gap_pp"])
        r = R["analysis"][f"corr_pre_gap_{e}"]
        ax.scatter(xs, ys, s=34, marker=mk, color=c, alpha=.85,
                   label=f"{SHORT[e]} (r={r['pearson_r']:.2f}, p={r['pearson_p']:.3f})")
        b, a = np.polyfit(xs, ys, 1)
        xx = np.linspace(min(xs), max(xs), 20)
        ax.plot(xx, a + b * xx, color=c, lw=1.4, alpha=.8)
    ax.set_xlabel("Provincial early-voting rate (%)")
    ax.set_ylabel("Provincial 1st–2nd gap (pp)")
    ax.set_title("(a) Early voting and the 1st–2nd gap — 17 provinces", fontsize=11.5, color=NAVY, loc="left")
    ax.legend(frameon=False, fontsize=8.4, loc="upper left")

    ax = axes[1]
    x = np.arange(3)
    pres = [E[e]["prevote_gap"]["signed"]["pre_pp"] for e in ["19", "20", "21"]]
    non = [E[e]["prevote_gap"]["signed"]["non_pre_pp"] for e in ["19", "20", "21"]]
    b1 = ax.bar(x - .19, pres, .38, color=ORANGE, label="Early votes only")
    b2 = ax.bar(x + .19, non, .38, color=NAVY, label="Election-day votes only")
    for bars in (b1, b2):
        for b in bars:
            h = b.get_height()
            ax.text(b.get_x() + b.get_width() / 2, h + (1.4 if h >= 0 else -3.4),
                    f"{h:+.1f}", ha="center", fontsize=9)
    ax.axhline(0, color="#333", lw=.9)
    ax.set_xticks(x, [LBL[e] for e in ["19", "20", "21"]])
    ax.set_ylabel("National 1st − 2nd vote share (pp)")
    ax.set_ylim(-30, 46)
    ax.set_title("(b) Early vs election-day: the direction of the margin", fontsize=11.5, color=NAVY, loc="left")
    ax.legend(frameon=False, fontsize=9, loc="upper left")
    ax.text(.02, .02, "+ means the national winner led in that channel", transform=ax.transAxes,
            fontsize=8.2, color=GREY)
    fig.tight_layout()
    save(fig, "fig13_early_gap_relation.png")


if __name__ == "__main__":
    print("data:", JSON)
    f10(); f11(); f12(); f13()
    print("done")
