#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""make_figs_651.py — v2 도판 9장(300 dpi PNG)."""
import json
import os
import sys

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import analyze_651 as A  # noqa: E402

FIG = os.path.join(BASE, "03-분석", "figs")
DATA = os.path.join(BASE, "03-분석", "data")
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
                     "savefig.dpi": 300, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.unicode_minus": False})
C18, C19, ACC, RED = "#1f4e79", "#b5651d", "#6b6b6b", "#c0392b"

R = json.load(open(os.path.join(DATA, "results_651.json"), encoding="utf-8"))
d18 = A.build18()
d19raw, u19, g19 = A.build19()
k18 = d18.k_calc.values
k19 = u19.k_mh.values
valid19 = np.isfinite(k19) & (k19 > 0)
u19v = u19[valid19].copy()
g19v = g19[np.isfinite(g19.k_mh) & (g19.k_mh > 0)].copy()

k18v2 = R["k18_v2"]
k19v2 = R["k19_v2"]


def save(fig, name):
    p = os.path.join(FIG, name)
    fig.savefig(p, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("saved", name)


# f1 — 18대 K 분포와 네 개의 요약
def f1():
    agg = k18v2["aggregation"]; bs = k18v2["bootstrap"]; re = k18v2["random_effects"]
    fig, ax = plt.subplots(figsize=(7.4, 4.3))
    ax.hist(k18, bins=np.arange(0.9, 2.25, 0.05), color=C18, alpha=.72, edgecolor="white")
    lines = [
        (agg["pooled"], f"pooled {agg['pooled']:.3f}", RED, "-"),
        (agg["mean"], f"district mean {agg['mean']:.3f}", "#1e8449", "-."),
        (agg["median"], f"median {agg['median']:.3f}", ACC, "--"),
        (0, "", ACC, "-"),
    ]
    for val, lab, c, ls in lines[:3]:
        ax.axvline(val, color=c, lw=1.8, ls=ls, label=lab)
    ax.axvline(1.5, color="black", lw=1.2, ls=":", label="2017 post: 1.5")
    ax.axvspan(bs["pooled_ci95"][0], bs["pooled_ci95"][1], color=RED, alpha=.08)
    ax.axvspan(bs["mean_ci95"][0], bs["mean_ci95"][1], color="#1e8449", alpha=.08)
    ax.set_xlabel("K = (미분류 박근혜/문재인) ÷ (분류 박근혜/문재인)  — 18대 구·시·군 251")
    ax.set_ylabel("구·시·군 수")
    ax.set_title("18대(2012): 같은 표가 집계에 따라 다른 K를 낸다\n"
                 "음영 = 각 요약의 부트스트랩 95% 구간 (5,000회)", fontsize=11)
    txt = (f"RE(랜덤효과) = {re['re_k']:.3f} [{re['re_ci95_k'][0]:.3f}–{re['re_ci95_k'][1]:.3f}]\n"
           f"중앙값 95% 구간 = [{bs['median_ci95'][0]:.3f}, {bs['median_ci95'][1]:.3f}]\n"
           f"평균−합산 = {agg['mean_minus_pooled']:.3f} "
           f"[{bs['mean_minus_pooled_ci95'][0]:.3f}, {bs['mean_minus_pooled_ci95'][1]:.3f}]")
    ax.text(0.985, 0.62, txt, transform=ax.transAxes, ha="right", va="top",
            fontsize=8.5, bbox=dict(fc="white", ec="#ccc", alpha=.9))
    ax.legend(fontsize=8.3, frameon=False, loc="upper right")
    fig.tight_layout(); save(fig, "f1_18대_K분포.png")


# f2 — 18대 K vs 박근혜 득표율 (구별)
def f2():
    reg = k18v2["regression"]
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    sc = ax.scatter(d18.park_share, k18, s=np.sqrt(d18.u_moon) * .55,
                    c=np.log10(d18.u_moon), cmap="viridis", alpha=.65, edgecolor="white", lw=.4)
    x = np.linspace(d18.park_share.min(), d18.park_share.max(), 100)
    b = reg["ols_logk_on_share"]
    # OLS is on log K → curve back
    coef = np.polyfit(d18.park_share, np.log(k18), 1)
    ax.plot(x, np.exp(np.polyval(coef, x)), color=RED, lw=2,
            label=f"OLS log K 기울기 {b['slope']:+.3f} (p={b['p']:.1e})")
    # binned medians (20 bins)
    q = pd.qcut(d18.park_share, 20, duplicates="drop")
    bm = d18.groupby(q, observed=True).agg(x=("park_share", "mean"), y=("k_calc", "median"))
    ax.plot(bm.x, bm.y, color="black", lw=1.4, marker="o", ms=3.5, label="20분위 중앙값")
    rho = reg["province_between"]
    ax.text(0.02, 0.97,
            f"스피어만 ρ = {k18v2['correlations']['spearman_k_park_share'][0]:.3f}\n"
            f"시도 간 r = {rho['pearson_r']:.3f} (p={rho['p']:.3f})\n"
            f"시도 내 기울기 = {reg['province_fe_share_only']['slope']:+.3f} (p={reg['province_fe_share_only']['p']:.2f})",
            transform=ax.transAxes, va="top", fontsize=8.5,
            bbox=dict(fc="white", ec="#ccc", alpha=.9))
    cb = fig.colorbar(sc, ax=ax, pad=.01)
    cb.set_label("log10(미분류 문재인 표)")
    ax.set_xlabel("18대 구·시·군 박근혜 득표율 (박+문 득표 대비)")
    ax.set_ylabel("K")
    ax.set_title("18대: K는 보수 후보 득표율과 함께 크지만 — 그것은 주로 시도 간 차이다", fontsize=11)
    ax.legend(fontsize=8, frameon=False, loc="upper left", bbox_to_anchor=(0.02, 0.80))
    fig.tight_layout(); save(fig, "f2_18대_K와_득표율.png")


# f3 — 18대 깔때기
def f3():
    agg = k18v2["aggregation"]
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    x = d18.u_moon.values; y = k18
    ax.scatter(x, y, s=14, color=C18, alpha=.55, edgecolor="none")
    xs = np.logspace(np.log10(max(x.min(), 20)), np.log10(x.max()), 200)
    # 포아송 근사: Var(log K) ≈ 1/u_m + 1/u_p (분류항 무시), u_p ≈ 1.5 u_m (18대 경험적 비)
    pred = np.sqrt(1 / xs + 1 / (xs * 1.5))
    band = agg["pooled"] * np.exp(np.array([-2, 2])[:, None] * pred[None, :])
    ax.plot(xs, band[0], color=RED, ls="--", lw=1.3, label="포아송 근사 ±2 SE (u_p≈1.5·u_m)")
    ax.plot(xs, band[1], color=RED, ls="--", lw=1.3)
    ax.axhline(agg["pooled"], color="black", lw=1.2, label=f"합산 K {agg['pooled']:.3f}")
    ax.axhline(agg["mean"], color="#1e8449", lw=1.2, ls="-.", label=f"구 평균 {agg['mean']:.3f}")
    ax.set_xscale("log")
    ax.set_ylim(0.8, 2.3)
    ax.set_xlabel("구별 미분류 문재인 표 (로그 눈금)")
    ax.set_ylabel("K")
    ax.set_title("18대 구별 K: 미분류 표가 적은 구에서 위아래로 퍼진다 — 실제 이질성이 잡음보다 크다", fontsize=10.5)
    ax.legend(fontsize=8, frameon=False, loc="upper right")
    fig.tight_layout(); save(fig, "f3_18대_깔때기.png")


# f4 — 19대 깔때기
def f4():
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    x = u19v["미분류_문재인"].values; y = u19v.k_mh.values
    ax.scatter(x, y, s=6, color=C19, alpha=.35, edgecolor="none")
    pooled = k19v2["units"]["pooled_all_13949"]
    xs = np.logspace(0, np.log10(x.max() * 1.2), 200)
    pred = np.sqrt(1 / xs + 1 / (xs * 1.2))  # u_h ≈ 1.2 u_m (19대 경험적 비)
    band = pooled * np.exp(np.array([-2, 2])[:, None] * pred[None, :])
    ax.plot(xs, band[0], color=RED, ls="--", lw=1.2, label="포아송 근사 ±2 SE (u_h≈1.2·u_m)")
    ax.plot(xs, band[1], color=RED, ls="--", lw=1.2)
    ax.axhline(pooled, color="black", lw=1.2, label=f"전체 합산 K {pooled:.3f}")
    ax.axhline(k19v2["units"]["mean"], color="#1e8449", lw=1.2, ls="-.", label=f"유효단위 평균 {k19v2['units']['mean']:.3f}")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_ylim(0.03, 20)
    ax.set_xlabel("개표단위 미분류 문재인 표 (로그 눈금) — 19대 유효 13,333단위")
    ax.set_ylabel("K (문재인/홍준표)")
    ax.set_title("19대 개표단위 K: 미분류 표가 30표 미만이 82% — 대부분 포아송 잡음 폭 안", fontsize=10.5)
    ax.legend(fontsize=8, frameon=False, loc="upper right")
    fig.tight_layout(); save(fig, "f4_19대_깔때기.png")


# f5 — 집계 비교
def f5():
    u = k19v2["units"]; g = k19v2["sigungu"]; a = k18v2["aggregation"]
    groups = ["18대 구·시군 (251)", "19대 구·시군 (250)", "19대 개표단위 (유효 13,333)"]
    pooled = [a["pooled"], g["pooled"], u["pooled_all_13949"]]
    mean = [a["mean"], g["mean"], u["mean"]]
    median = [a["median"], g["median"], u["median"]]
    x = np.arange(3); w = .26
    fig, ax = plt.subplots(figsize=(7.6, 4.2))
    b1 = ax.bar(x - w, pooled, w, label="합산(pooled)", color=RED)
    b2 = ax.bar(x, mean, w, label="단위 평균", color="#1e8449")
    b3 = ax.bar(x + w, median, w, label="단위 중앙값", color=ACC)
    for bars in (b1, b2, b3):
        for r in bars:
            ax.text(r.get_x() + r.get_width() / 2, r.get_height() + .01, f"{r.get_height():.3f}",
                    ha="center", va="bottom", fontsize=7.5)
    # 상대차 주석
    rel = [a["mean"] / a["pooled"] - 1, g["mean"] / g["pooled"] - 1, u["mean"] / u["pooled_all_13949"] - 1]
    for i, r in enumerate(rel):
        ax.text(i, max(mean[i], pooled[i], median[i]) + .12, f"평균÷합산 +{r*100:.1f}%",
                ha="center", fontsize=8.2, color="#333")
    ax.set_xticks(x); ax.set_xticklabels(groups, fontsize=8.6)
    ax.set_ylim(0, 1.85)
    ax.set_ylabel("K")
    ax.set_title("같은 표, 세 가지 요약 — 집계 의존성은 19대에서도 반복된다", fontsize=11)
    ax.legend(fontsize=8.5, frameon=False, ncol=3, loc="upper right")
    fig.tight_layout(); save(fig, "f5_집계방식.png")


# f6 — 18·19 정렬 비교
def f6():
    reg = k18v2["regression"]; al = k19v2["aligned_regression"]
    fig, axes = plt.subplots(1, 2, figsize=(8.6, 4.0), sharey=False)
    ax = axes[0]
    ax.scatter(d18.park_share, k18, s=18, color=C18, alpha=.55, edgecolor="none")
    co = np.polyfit(d18.park_share, np.log(k18), 1)
    xs = np.linspace(d18.park_share.min(), d18.park_share.max(), 100)
    ax.plot(xs, np.exp(np.polyval(co, xs)), color=RED, lw=2)
    ax.set_title("18대: K(박근혜/문재인) vs 박근혜 득표율", fontsize=10)
    ax.set_xlabel("박근혜 득표율"); ax.set_ylabel("K")
    ax.text(.03, .96, f"기울기 {reg['ols_logk_on_share']['slope']:+.3f}\nρ = {k18v2['correlations']['spearman_k_park_share'][0]:.3f}",
            transform=ax.transAxes, va="top", fontsize=8.5,
            bbox=dict(fc="white", ec="#ccc", alpha=.9))
    ax = axes[1]
    yk = np.log1p(0)  # placeholder
    ax.scatter(g19v.hong_share, 1 / g19v.k_mh.values, s=18, color=C19, alpha=.55, edgecolor="none")
    co = np.polyfit(g19v.hong_share, np.log(1 / g19v.k_mh.values), 1)
    xs = np.linspace(g19v.hong_share.min(), g19v.hong_share.max(), 100)
    ax.plot(xs, np.exp(np.polyval(co, xs)), color=RED, lw=2)
    ax.set_yscale("log")
    ax.set_title("19대: K(홍준표/문재인)=1/K vs 홍준표 득표율 — 같은 규칙", fontsize=10)
    ax.set_xlabel("홍준표 득표율"); ax.set_ylabel("K (보수 후보/진보 후보)")
    ax.text(.03, .96, f"기울기 {al['slope']:+.3f}\nρ = {al['spearman_aligned_rho']:+.3f}",
            transform=ax.transAxes, va="top", fontsize=8.5,
            bbox=dict(fc="white", ec="#ccc", alpha=.9))
    fig.suptitle("두 대선을 같은 분자 규칙으로 맞추면 방향은 같다 (다만 시도 내에서는 아니다)", fontsize=11)
    fig.tight_layout(); save(fig, "f6_18·19_정렬비교.png")


# f7 — 분해 waterfall
def f7():
    dec = k18v2["decomposition"]
    fig, ax = plt.subplots(figsize=(7.4, 4.0))
    vals = [dec["mean"], dec["wmean_u_moon"], dec["pooled"]]
    parts = [dec["weighting_part"], dec["ratio_part"]]
    xs = [0, 1, 2]
    ax.bar(0, vals[0], .55, color=C18)
    ax.bar(1, -parts[0], .55, bottom=vals[0] - parts[0], color="#1e8449")
    ax.bar(2, -parts[1], .55, bottom=vals[1] - parts[1], color=ACC)
    ax.plot([0, 1], [vals[1], vals[1]], color="gray", ls=":", lw=1)
    ax.plot([1, 2], [vals[2], vals[2]], color="gray", ls=":", lw=1)
    for i, v in enumerate(vals):
        ax.text(i, v + .012, f"{v:.4f}", ha="center", fontsize=9)
    ax.errorbar(1, vals[0] - parts[0] / 2, yerr=[[(dec["weighting_ci95"][1] - dec["weighting_ci95"][0]) / 2],
                                                  [(dec["weighting_ci95"][1] - dec["weighting_ci95"][0]) / 2]],
                fmt="none", ecolor="black", capsize=4)
    ax.text(0.02, 0.44,
            f"가중 부분 = −{parts[0]:.4f}  ({dec['weighting_share']*100:.1f}%)\n"
            f"  95% 구간 [{dec['weighting_ci95'][0]:.4f}, {dec['weighting_ci95'][1]:.4f}]\n"
            f"비율 부분 = −{parts[1]:.4f}  ({(1-dec['weighting_share'])*100:.1f}%)\n"
            f"  95% 구간 [{dec['ratio_ci95'][0]:.4f}, {dec['ratio_ci95'][1]:.4f}]  (0 포함)",
            transform=ax.transAxes, fontsize=8.5, va="top",
            bbox=dict(fc="white", ec="#ccc", alpha=.9))
    ax.set_xticks(xs); ax.set_xticklabels(["구 평균\n(비가중)", "u_moon 가중평균", "전국 합산\n(비율의 합)"], fontsize=8.8)
    ax.set_ylim(1.30, 1.55)
    ax.set_ylabel("K")
    ax.set_title("평균−합산 차 0.087의 88%는 '가중'에서 온다 — K는 미분류 표가 적은 구에서 크다", fontsize=10.5)
    fig.tight_layout(); save(fig, "f7_집계분해.png")


# f8 — 분산 보정 (v1 오류 정정)
def f8():
    a18 = k18v2["dispersion_by_size_v2"]; a19 = k19v2["dispersion_by_size_v2"]
    fig, axes = plt.subplots(1, 2, figsize=(8.6, 4.0))
    for ax, arr, col, title, n in (
            (axes[0], a18, C18, "18대 구·시군 (10분위)", 251),
            (axes[1], a19, C19, "19대 개표단위 (10분위)", 13333)):
        obs = np.array([x["obs_sd_logk"] for x in arr])
        pred = np.array([x["sqrt_mean_pred_var"] for x in arr])
        med = np.array([x["median_pred_se_v1"] for x in arr])
        ax.scatter(pred, obs, s=30, color=col, label="기대 SD(√mean σ²) 기준", zorder=3)
        ax.scatter(med, obs, s=24, facecolors="none", edgecolors=RED, marker="s",
                   label="v1이 쓴 '중앙 SE' 기준", zorder=3)
        lim = max(obs.max(), pred.max(), med.max()) * 1.08
        ax.plot([0, lim], [0, lim], color="black", ls="--", lw=1.1, label="관측 = 기대 (y=x)")
        for i, (px, oy) in enumerate(zip(pred, obs)):
            ax.annotate(str(i + 1), (px, oy), fontsize=6.5, xytext=(3, 2), textcoords="offset points", color="#444")
        ax.set_xlim(0, lim); ax.set_ylim(0, lim)
        ax.set_xlabel("예측 SD (log K)"); ax.set_ylabel("관측 SD (log K)")
        ax.set_title(title, fontsize=9.5)
        ax.legend(fontsize=7, frameon=False, loc="upper left")
    fig.suptitle("v1의 '관측SD÷예측SE'는 분모가 중앙값이었다 — 기대분산의 제곱근과 비교하면 19대 소분모는 ≈1", fontsize=10.5)
    fig.tight_layout(); save(fig, "f8_분산보정.png")


# f9 — MOIS 유권자 대조
def f9():
    m = R["mois_official"]["elections"]
    fig, axes = plt.subplots(1, 2, figsize=(8.6, 3.9))
    ax = axes[0]
    mm = A.load_mois("mois_2012-11.xlsx").set_index("key")
    key = (d18.sido.map(A.SIDO_REV) + d18.sigungu).str.replace(" ", "").str.replace(
        "세종특별자치시세종시", "세종특별자치시")
    pop = key.map(mm["pop"]).values
    ratio = d18.electors.values / pop
    ax.hist(ratio, bins=30, color=C18, alpha=.75, edgecolor="white")
    ax.axvline(np.nanmedian(ratio), color=RED, ls="--", lw=1.5)
    ax.set_xlabel("선거인수 ÷ 주민등록인구 (2012-11) — 18대 251개 구")
    ax.set_ylabel("구 수")
    ax.set_title(f"18대 구별 선거인수/주민등록인구\n중앙값 {np.nanmedian(ratio):.3f} · 전부 1 미만 ({int((ratio < 1).sum())}/251)", fontsize=9.5)
    ax = axes[1]
    es = [18, 19, 20, 21]
    shares = [m[str(e)]["electors_share_of_population"] * 100 for e in es]
    ax.plot(es, shares, marker="o", color=C19, lw=2)
    for e, s in zip(es, shares):
        ax.text(e, s + .5, f"{s:.1f}%", ha="center", fontsize=8.5)
    ax.set_xticks(es); ax.set_xticklabels(["18대\n2012", "19대\n2017", "20대\n2022", "21대\n2025"])
    ax.set_ylim(75, 92); ax.set_ylabel("공식 선거인수 ÷ 주민등록인구 (%)")
    ax.set_title("네 대선의 유권자 명부 외부 대조\n(행안부 주민등록인구, 선거 전월 말)", fontsize=9.5)
    fig.suptitle("주민등록인구와 선거인수: 4개 선거·501개 구에서 모두 선거인수 < 인구, 선거인수 합계는 공식값과 정확히 일치", fontsize=10)
    fig.tight_layout(); save(fig, "f9_MOIS_유권자대조.png")


if __name__ == "__main__":
    f1(); f2(); f3(); f4(); f5(); f6(); f7(); f8(); f9()
