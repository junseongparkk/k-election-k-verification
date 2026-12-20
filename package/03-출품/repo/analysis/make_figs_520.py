#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""make_figs_520.py — 보고서·대시보드용 그림 6장 (300dpi PNG)."""
import json
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")
FIG = (os.path.join(BASE, "figs") if os.path.basename(BASE) == "03-분석"
       else os.path.join(BASE, "figures"))
os.makedirs(FIG, exist_ok=True)

for f in [os.environ.get("KR_FONT"),
          "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
          "/usr/share/fonts/opentype/noto/NotoSansCJKkr-Regular.otf",
          "/usr/share/fonts/truetype/noto/NotoSansCJKkr-Regular.ttf",
          "/usr/share/fonts/google-noto-cjk/NotoSansCJK-Regular.ttc"]:
    if f and os.path.exists(f):
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = "Noto Sans CJK KR"
        break
else:
    try:
        f = font_manager.findfont("Noto Sans CJK KR", fallback_to_default=False)
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = "Noto Sans CJK KR"
    except Exception:
        pass
plt.rcParams.update({"axes.grid": True, "grid.alpha": .25, "figure.dpi": 110,
                     "savefig.dpi": 300, "axes.spines.top": False, "axes.spines.right": False})
C18, C19, ACC = "#1f4e79", "#b5651d", "#7a7a7a"

R = json.load(open(os.path.join(DATA, "results_520.json"), encoding="utf-8"))
d18 = pd.read_csv(os.path.join(DATA, "k18_panel.csv"), encoding="utf-8-sig")
u19 = pd.read_csv(os.path.join(DATA, "k19_panel.csv"), encoding="utf-8-sig")
g19 = pd.read_csv(os.path.join(DATA, "k19_sigungu.csv"), encoding="utf-8-sig")


def fig1():
    A = R["k18_aggregation"]; B = R["k18_bootstrap"]
    k = d18.k_calc
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    ax.hist(k, bins=np.arange(0.9, 2.25, 0.05), color=C18, alpha=.75, edgecolor="white")
    for val, lab, c, ls in ((A["pooled"], f"pooled (all ballots) {A['pooled']:.3f}", "#c0392b", "-"),
                            (A["median"], f"median of districts {A['median']:.3f}", ACC, "--"),
                            (A["mean"], f"mean of districts {A['mean']:.3f}", "#1e8449", "-.")):
        ax.axvline(val, color=c, lw=1.8, ls=ls, label=lab)
    ax.axvspan(B["pooled_k_ci95"][0], B["pooled_k_ci95"][1], color="#c0392b", alpha=.08)
    ax.axvspan(B["mean_k_ci95"][0], B["mean_k_ci95"][1], color="#1e8449", alpha=.08)
    ax.set_xlabel("K  =  (unclassified Park / unclassified Moon) ÷ (classified Park / classified Moon)")
    ax.set_ylabel("districts (n=251)")
    ax.set_title("18th (2012): one election, three different K values\n"
                 "shaded = 95% bootstrap interval of each summary (5,000 resamples)", fontsize=11)
    ax.legend(fontsize=8.5, frameon=False)
    fig.tight_layout(); fig.savefig(os.path.join(FIG, "f1_18대_K분포.png")); plt.close(fig)


def fig2():
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    s = d18.dropna(subset=["park_share", "k_calc"])
    ax.scatter(s.park_share * 100, s.k_calc, s=np.sqrt(s.u_moon) * 1.6, color=C18,
               alpha=.45, edgecolor="none")
    r = R["k18_regression"]["wls_logk_on_park_share_w_umoon"]
    x = np.linspace(s.park_share.min(), s.park_share.max(), 100)
    ax.plot(x * 100, np.exp(r["const"] + r["slope"] * x), color="#c0392b", lw=2,
            label=f"WLS slope {r['slope']:+.3f} (p={r['p']:.1e})")
    ax.axhline(R["k18_aggregation"]["pooled"], color=ACC, ls=":", lw=1.2,
               label=f"pooled K = {R['k18_aggregation']['pooled']:.3f}")
    ax.set_xlabel("Park Geun-hye share of the two-candidate vote (%)")
    ax.set_ylabel("K (district)")
    ax.set_title("18th (2012): K rises where the conservative candidate is stronger — the reason\n"
                 "the pooled figure sits below the district mean (bubble size = unclassified ballots)",
                 fontsize=10.5)
    ax.legend(fontsize=8.5, frameon=False)
    fig.tight_layout(); fig.savefig(os.path.join(FIG, "f2_18대_K와_득표율.png")); plt.close(fig)


def fig3():
    A = R["k18_aggregation"]
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    s = d18.dropna(subset=["u_moon", "k_calc"])
    ax.scatter(s.u_moon, s.k_calc, s=14, color=C18, alpha=.55, edgecolor="none")
    xs = np.logspace(np.log10(max(s.u_moon.min(), 3)), np.log10(s.u_moon.max() * 1.3), 200)
    # 예측 SE: 1/u_moon + 1/u_park(≈u_moon*1.5) + 분류항(≈0)
    pred = np.sqrt(1 / xs + 1 / (xs * 1.5))
    ax.plot(xs, np.exp(np.log(A["pooled"]) + 2 * pred), color="#c0392b", lw=1.2, ls="--")
    ax.plot(xs, np.exp(np.log(A["pooled"]) - 2 * pred), color="#c0392b", lw=1.2, ls="--",
            label="±2 Poisson SE around pooled K")
    ax.axhline(A["pooled"], color="#c0392b", lw=1.6)
    ax.set_xscale("log")
    ax.set_xlabel("unclassified Moon ballots in the district (log scale)")
    ax.set_ylabel("K (district)")
    ax.set_ylim(0.85, 2.35)
    ax.set_title("18th (2012): a funnel, not a cloud — the smallest districts carry the widest K\n"
                 "(251 districts; every one had at least 100 unclassified Moon ballots)", fontsize=10.5)
    ax.legend(fontsize=8.5, frameon=False)
    fig.tight_layout(); fig.savefig(os.path.join(FIG, "f3_18대_깔때기.png")); plt.close(fig)


def fig4():
    B = R["k19_aggregation_units"]
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    s = u19[u19.k_mh.notna() & np.isfinite(u19.k_mh) & (u19.k_mh > 0) & (u19["미분류_문재인"] > 0)]
    ax.scatter(s["미분류_문재인"], s.k_mh, s=5, color=C19, alpha=.28, edgecolor="none")
    xs = np.logspace(0, np.log10(s["미분류_문재인"].max() * 1.2), 200)
    pred = np.sqrt(1 / xs + 1 / (xs * 1.2))
    ax.plot(xs, np.exp(np.log(B["pooled"]) + 2 * pred), color="#c0392b", lw=1.2, ls="--",
            label="±2 Poisson SE around pooled K")
    ax.plot(xs, np.exp(np.log(B["pooled"]) - 2 * pred), color="#c0392b", lw=1.2, ls="--")
    ax.axhline(B["pooled"], color="#c0392b", lw=1.6,
               label=f"pooled K = {B['pooled']:.3f}")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel("unclassified Moon Jae-in ballots in the counting unit (log scale)")
    ax.set_ylabel("K = (u Moon/u Hong) ÷ (c Moon/c Hong), log scale")
    ax.set_title("19th (2017): 82% of the 13,949 counting units have fewer than 30 unclassified\n"
                 "Moon ballots — at that size, K is mostly sampling noise (observed SD ÷ predicted SE ≈ 1.2)",
                 fontsize=10)
    ax.legend(fontsize=8.5, frameon=False, loc="upper right")
    fig.tight_layout(); fig.savefig(os.path.join(FIG, "f4_19대_깔때기.png")); plt.close(fig)


def fig5():
    A, B, C, S = (R["k18_aggregation"], R["k19_aggregation_units"],
                  R["k19_aggregation_sigungu"], R["k19_aggregation_swapped"])
    groups = ["18th · 251 districts\n(Park/Moon)", "19th · 13,949 units\n(Moon/Hong)",
              "19th · 250 districts\n(Moon/Hong)", "19th · 13,949 units\n(Hong/Moon)"]
    keys = ["pooled", "mean", "median", "fe_invvar"]
    names = ["pooled (all ballots)", "unweighted mean", "median", "inverse-variance (FE)"]
    vals = [[A[k] for k in keys], [B[k] for k in keys], [C[k] for k in keys], [S[k] for k in keys]]
    x = np.arange(len(groups)); w = 0.2
    fig, ax = plt.subplots(figsize=(7.4, 4.3))
    for i, (nm, col) in enumerate(zip(names, ("#c0392b", "#1e8449", ACC, "#8e44ad"))):
        ax.bar(x + (i - 1.5) * w, [v[i] for v in vals], w, label=nm, color=col, alpha=.85)
    for xi, v in zip(x, vals):
        for i, y in enumerate(v):
            ax.text(xi + (i - 1.5) * w, y + .02, f"{y:.3f}", ha="center", fontsize=7, rotation=90)
    ax.axhline(1.0, color="black", lw=.8)
    ax.set_xticks(x); ax.set_xticklabels(groups, fontsize=8.5)
    ax.set_ylabel("K"); ax.set_ylim(0, 2.1)
    ax.set_title("Same ballots, four legitimate summaries — and one definitional flip\n"
                 "(19th: 0.62 with Moon in the numerator, 1.59 with Hong; a factor of 2.5)", fontsize=10.5)
    ax.legend(fontsize=8, frameon=False, ncol=2)
    fig.tight_layout(); fig.savefig(os.path.join(FIG, "f5_집계방식.png")); plt.close(fig)


def fig6():
    r = R["k19_regression_sigungu"]["ols_logk_on_hong_share"]
    s = g19[g19.k_mh.notna() & np.isfinite(g19.k_mh) & (g19.k_mh > 0)]
    fig, ax = plt.subplots(figsize=(7.2, 4.3))
    ax.scatter(s.hong_share * 100, s.k_mh, s=np.sqrt(s["계_계"]) / 6, color=C19, alpha=.5,
               edgecolor="none")
    x = np.linspace(s.hong_share.min(), s.hong_share.max(), 100)
    ax.plot(x * 100, np.exp(r["const"] + r["slope"] * x), color="#c0392b", lw=2,
            label=f"OLS slope {r['slope']:+.3f} (p={r['p']:.1e})")
    ax.axhline(1.0, color="black", lw=.8)
    ax.set_xlabel("Hong Joon-pyo share of the two-candidate vote (%)")
    ax.set_ylabel("K (district, Moon/Hong)")
    ax.set_title("19th (2017): the same direction as 2012 — unclassified ballots lean harder toward\n"
                 "the conservative candidate where that candidate is stronger (250 districts)", fontsize=10.5)
    ax.legend(fontsize=8.5, frameon=False)
    fig.tight_layout(); fig.savefig(os.path.join(FIG, "f6_19대_K와_득표율.png")); plt.close(fig)


if __name__ == "__main__":
    for f in (fig1, fig2, fig3, fig4, fig5, fig6):
        f(); print("ok", f.__name__)
