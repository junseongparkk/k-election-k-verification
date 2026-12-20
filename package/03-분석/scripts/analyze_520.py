#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""analyze_520.py — 18-21대 대선 아카이브 재계산·대조·민감도 분석 (최종).

산출물
  data/k18_panel.csv · data/k19_panel.csv · data/k19_sigungu.csv · data/results_520.json
  tables/t1..t8.csv
모든 수치의 단일 출처는 data/results_520.json 이다.
"""
import json
import os
import numpy as np
import pandas as pd
from scipy import stats

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW, DATA, TAB = (os.path.join(BASE, x) for x in ("raw", "data", "tables"))
RNG = np.random.default_rng(20261216)

SIDO_MAP = {
    "서울특별시": "서울", "부산광역시": "부산", "대구광역시": "대구", "인천광역시": "인천",
    "광주광역시": "광주", "대전광역시": "대전", "울산광역시": "울산", "세종특별자치시": "세종",
    "경기도": "경기", "강원도": "강원", "충청북도": "충북", "충청남도": "충남",
    "전라북도": "전북", "전라남도": "전남", "경상북도": "경북", "경상남도": "경남",
    "제주특별자치도": "제주", "경상남": "경남", "경상북": "경북", "전라남": "전남",
    "전라북": "전북", "충청남": "충남", "충청북": "충북",
}
SIGUNGU_MAP = {"세종특별자치시": "세종시"}


def norm(df, col, mapping):
    df[col] = df[col].map(lambda x: mapping.get(str(x).strip(), str(x).strip()))
    return df


def k_ratio(u_num, u_den, c_num, c_den):
    with np.errstate(divide="ignore", invalid="ignore"):
        return (u_num / u_den) / (c_num / c_den)


def se_log_k(u_num, u_den, c_num, c_den):
    """포아송 근사: Var(log K) = 1/u_num + 1/u_den + 1/c_num + 1/c_den."""
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.sqrt(1 / u_num + 1 / u_den + 1 / c_num + 1 / c_den)


def agg_compare(df, num, den, cnum, cden, label):
    pooled = (df[num].sum() / df[den].sum()) / (df[cnum].sum() / df[cden].sum())
    k = k_ratio(df[num], df[den], df[cnum], df[cden])
    ok = k.notna() & np.isfinite(k) & (k > 0)
    ks = k[ok]
    se = se_log_k(df.loc[ok, num], df.loc[ok, den], df.loc[ok, cnum], df.loc[ok, cden])
    w = 1.0 / se ** 2
    logk = np.log(ks)
    fe_log = float((w * logk).sum() / w.sum())
    q = float((w * (logk - fe_log) ** 2).sum())
    dfree = int(ok.sum() - 1)
    return {
        "label": label, "n_units": int(len(df)), "n_used": int(ok.sum()),
        "n_dropped": int(len(df) - ok.sum()),
        "pooled": float(pooled), "mean": float(ks.mean()), "median": float(ks.median()),
        "sd": float(ks.std(ddof=1)), "q25": float(ks.quantile(.25)), "q75": float(ks.quantile(.75)),
        "min": float(ks.min()), "max": float(ks.max()),
        "fe_invvar": float(np.exp(fe_log)), "fe_se_log": float(1 / np.sqrt(w.sum())),
        "cochran_q": q, "q_df": dfree, "q_pvalue": float(stats.chi2.sf(q, dfree)),
        "i2": float(max(0.0, (q - dfree) / q)) if q > 0 else 0.0,
        "share_gt_1": float((ks > 1).mean()),
    }


def wmean(values, weights):
    values = np.asarray(values, float); weights = np.asarray(weights, float)
    m = np.isfinite(values) & np.isfinite(weights)
    return float((values[m] * weights[m]).sum() / weights[m].sum())


# ------------------------------------------------------------------ 18대
def build18():
    d = pd.read_csv(os.path.join(RAW, "k18_data.csv"), encoding="utf-8-sig")
    d = norm(d, "시도명", SIDO_MAP)
    d = norm(d, "구시군명", SIGUNGU_MAP)
    d = d.rename(columns={
        "시도명": "sido", "구시군명": "sigungu", "선거인수": "electors", "계_총투표수": "total",
        "계_박근혜": "v_park", "계_문재인": "v_moon", "계_기타후보": "v_other",
        "계_무효": "invalid", "수개표_계": "hand_total", "수개표_박근혜": "hand_park",
        "수개표_문재인": "hand_moon", "수개표_기타후보": "hand_other", "수개표_무효": "hand_invalid",
        "분류기개표_계": "sorter_total", "분류_계": "c_total", "분류_박근혜": "c_park",
        "분류_문재인": "c_moon", "분류_기타후보": "c_other", "미분류_계": "u_total",
        "미분류_유효": "u_valid", "미분류_박근혜": "u_park", "미분류_문재인": "u_moon",
        "미분류_기타후보": "u_other", "미분류_무효": "u_invalid", "K": "k_published",
    })
    d["k_calc"] = k_ratio(d.u_park, d.u_moon, d.c_park, d.c_moon)
    d["k_abs_diff"] = (d.k_calc - d.k_published).abs()
    d["se_logk"] = se_log_k(d.u_park, d.u_moon, d.c_park, d.c_moon)
    d["logk"] = np.log(d.k_calc)
    d["z_vs_1"] = d.logk / d.se_logk
    d["park_share"] = d.v_park / (d.v_park + d.v_moon)
    d["sorter_share"] = d.sorter_total / d.total
    d["u_rate_park"] = d.u_park / (d.c_park + d.u_park)
    d["u_rate_moon"] = d.u_moon / (d.c_moon + d.u_moon)
    return d


def identities18(d):
    checks = {
        "분류기개표 = 분류 + 미분류": float((d.sorter_total - (d.c_total + d.u_total)).abs().max()),
        "총투표 = 분류기개표 + 수개표": float((d.total - (d.sorter_total + d.hand_total)).abs().max()),
        "총투표 = 박+문+기타+무효": float((d.total - (d.v_park + d.v_moon + d.v_other + d.invalid)).abs().max()),
        "수개표계 = 후보별 합": float((d.hand_total - (d.hand_park + d.hand_moon + d.hand_other + d.hand_invalid)).abs().max()),
        "미분류계 = 유효 + 무효": float((d.u_total - (d.u_valid + d.u_invalid)).abs().max()),
        "분류계 = 박+문+기타": float((d.c_total - (d.c_park + d.c_moon + d.c_other)).abs().max()),
        "미분류계 = 박+문+기타+무효": float((d.u_total - (d.u_park + d.u_moon + d.u_other + d.u_invalid)).abs().max()),
    }
    return {"max_abs_gap_by_district": checks,
            "checks_failing": int(sum(1 for v in checks.values() if v > 0)),
            "districts": int(len(d))}


def reconcile18(d):
    r = pd.read_csv(os.path.join(RAW, "k18_results.csv"), encoding="utf-8-sig")
    r = norm(r, "시도", SIDO_MAP); r = norm(r, "구시군", SIGUNGU_MAP)
    r = r.rename(columns={"시도": "sido", "구시군": "sigungu"})
    tot = r[r["읍면동"] == "합계"][["sido", "sigungu", "선거인수", "투표수",
                                   "새누리당 박근혜", "민주통합당 문재인", "계", "무효"]]
    m = d.merge(tot, on=["sido", "sigungu"], how="outer", indicator=True)
    both = m[m._merge == "both"]
    out = {"archive_districts": int(len(d)), "nec_total_rows": int(len(tot)),
           "matched_districts": int(len(both)), "unmatched": int((m._merge != "both").sum()),
           "field_gaps": {}}
    for a, b in (("electors", "선거인수"), ("total", "투표수"), ("v_park", "새누리당 박근혜"),
                 ("v_moon", "민주통합당 문재인"), ("invalid", "무효")):
        out["field_gaps"][a] = {"mismatched_districts": int((both[a] != both[b]).sum()),
                                "max_abs_gap": float((both[a] - both[b]).abs().max())}
    out["nec_national_total"] = int(r.loc[r["sido"] == "전국", "투표수"].iloc[0])
    out["archive_national_total"] = int(d.total.sum())
    out["nec_rows_total"] = int(len(r))
    out["nec_district_total_rows"] = int(len(tot))
    return out


# ------------------------------------------------------------------ 19대
def build19():
    d = pd.read_csv(os.path.join(RAW, "k19_data.csv"), encoding="utf-8-sig")
    d = norm(d, "시도", SIDO_MAP)
    u = d[d["행구분"] == "투표구"].copy()
    u["k_mh"] = k_ratio(u["미분류_문재인"], u["미분류_홍준표"], u["분류_문재인"], u["분류_홍준표"])
    u["se_logk"] = se_log_k(u["미분류_문재인"], u["미분류_홍준표"], u["분류_문재인"], u["분류_홍준표"])
    u["logk"] = np.log(u["k_mh"])
    u["z_vs_1"] = u["logk"] / u["se_logk"]
    u["hong_share"] = u["계_홍준표"] / (u["계_문재인"] + u["계_홍준표"])
    u["u_rate_moon"] = u["미분류_문재인"] / (u["분류_문재인"] + u["미분류_문재인"])
    u["u_rate_hong"] = u["미분류_홍준표"] / (u["분류_홍준표"] + u["미분류_홍준표"])
    return d, u


def hierarchy19(d):
    units = d[d["행구분"] == "투표구"]
    pre = d[(d["행구분"] == "구시군소계") & (d["종류"].notna())]
    tots = d[(d["행구분"] == "구시군소계") & (d["종류"].isna())]
    tot = tots.drop_duplicates(["시도", "구시군"]).set_index(["시도", "구시군"])["계_계"]
    a = units.groupby(["시도", "구시군"])["계_계"].sum().rename("units")
    b = pre.groupby(["시도", "구시군"])["계_계"].sum().rename("pre")
    j = pd.concat([a, b, tot.rename("total")], axis=1).fillna(0)
    j["gap"] = j.total - (j.units + j.pre)
    sejong = float(d[(d["행구분"] == "시도합계") & (d["시도"] == "세종")]["계_계"].iloc[0])
    nat = float(d.loc[d["행구분"] == "전국요약", "계_계"].iloc[0])
    sido_rows = d[d["행구분"] == "시도합계"]
    return {
        "rows_total": int(len(d)),
        "rows_by_type": d["행구분"].value_counts().to_dict(),
        "naive_sum_all_rows": float(d["계_계"].sum()),
        "naive_sum_ratio_to_national": float(d["계_계"].sum() / nat),
        "sido_summary_rows": int(len(sido_rows)),
        "sido_summary_duplicated": int(sido_rows.duplicated(["시도"]).sum()),
        "sigungu_total_rows": int(len(tots)),
        "sigungu_total_duplicated": int(tots.duplicated(["시도", "구시군"]).sum()),
        "unit_rows": int(len(units)),
        "unit_key_duplicates": int(units.duplicated(["시도", "구시군", "읍면동", "투표구"]).sum()),
        "sigungu_with_gap": int((j.gap.abs() > 0).sum()),
        "sigungu_gap_detail": j[j.gap.abs() > 0].reset_index().to_dict(orient="records"),
        "sigungu_total_sum_plus_sejong": float(tot.sum() + sejong),
        "national_row": nat,
        "national_gap_vs_sigungu": float(nat - (tot.sum() + sejong)),
        "bottom_up_sum": float(units["계_계"].sum() + pre["계_계"].sum()),
        "bottom_up_gap_vs_national": float(units["계_계"].sum() + pre["계_계"].sum() - nat),
    }, j


def build19_sigungu(u):
    g = u.groupby(["시도", "구시군"], dropna=False)[
        ["분류_문재인", "분류_홍준표", "미분류_문재인", "미분류_홍준표", "계_계",
         "계_문재인", "계_홍준표"]].sum().reset_index()
    g["k_mh"] = k_ratio(g["미분류_문재인"], g["미분류_홍준표"], g["분류_문재인"], g["분류_홍준표"])
    g["hong_share"] = g["계_홍준표"] / (g["계_문재인"] + g["계_홍준표"])
    g["logk"] = np.log(g["k_mh"])
    return g


# ------------------------------------------------------------------ 20·21대
def structure_2021():
    out = {}
    for e in ("20", "21"):
        d = pd.read_csv(os.path.join(RAW, f"k{e}_digitization.csv"), encoding="utf-8-sig")
        cand = [c for c in d.columns if c.startswith(("g_cl_", "g_rc_", "g_fn_"))]
        unclass_cand = [c for c in d.columns if "unclass" in c]
        out[e] = {
            "pages": int(len(d)), "districts": int(d["district"].nunique()),
            "regions": int(d["region"].nunique()),
            "candidate_value_columns": len(cand),
            "unclassified_columns": unclass_cand,
            "has_candidate_level_unclassified": bool(
                any("unclass" in c and any(c.endswith(s) for s in
                    {x.split("_", 2)[-1] for x in cand}) for c in d.columns)),
            "status_counts": {str(k): int(v) for k, v in d["status"].value_counts().items()},
            "constraint_pass": int((d["constraint_pass"] == 1).sum()),
            "nec_matched": int((d["nec_matched"] == 1).sum()),
            "nec_agree_among_matched": (float((d.loc[d["nec_matched"] == 1, "nec_agree"] == 1).mean())
                                        if (d["nec_matched"] == 1).any() else None),
        }
    return out


# ------------------------------------------------------------------ 회귀
def ols_logk(df, xcol, ycol="logk", weights=None):
    x = np.column_stack([np.ones(len(df)), df[xcol].values])
    y = df[ycol].values
    if weights is None:
        beta, *_ = np.linalg.lstsq(x, y, rcond=None)
        resid = y - x @ beta
        n, p = x.shape
        s2 = resid @ resid / (n - p)
        cov = s2 * np.linalg.inv(x.T @ x)
    else:
        w = df[weights].values.astype(float)
        w = np.where(np.isfinite(w) & (w > 0), w, 0)
        W = np.diag(w)
        beta = np.linalg.solve(x.T @ W @ x, x.T @ W @ y)
        resid = y - x @ beta
        cov = np.linalg.inv(x.T @ W @ x) * (resid @ W @ resid) / (len(df) - 2)
    se = np.sqrt(np.diag(cov))
    return {"const": float(beta[0]), "slope": float(beta[1]),
            "slope_se": float(se[1]), "t": float(beta[1] / se[1]),
            "p": float(2 * stats.t.sf(abs(beta[1] / se[1]), len(df) - 2)), "n": int(len(df))}


def dispersion_by_size(df, col_u, col_k="logk"):
    x = df[df[col_k].notna() & np.isfinite(df[col_k])].copy()
    x["dec"] = pd.qcut(x[col_u], 10, labels=False, duplicates="drop")
    rows = []
    for g, s in x.groupby("dec"):
        rows.append({"decile": int(g) + 1, "n": int(len(s)),
                     "median_u": float(s[col_u].median()),
                     "obs_sd_logk": float(s[col_k].std(ddof=1)),
                     "median_pred_se": float(s["se_logk"].median()),
                     "ratio_obs_to_pred": float(s[col_k].std(ddof=1) / s["se_logk"].median())})
    return rows


def main():
    os.makedirs(DATA, exist_ok=True); os.makedirs(TAB, exist_ok=True)
    R = {}

    # ---- 18대
    d18 = build18()
    d18.to_csv(os.path.join(DATA, "k18_panel.csv"), index=False, encoding="utf-8-sig")
    R["k18_identities"] = identities18(d18)
    R["k18_k_reproduce"] = {"districts": int(len(d18)),
                            "max_abs_diff_calc_vs_published": float(d18.k_abs_diff.max()),
                            "districts_diff_lt_1e_9": int((d18.k_abs_diff < 1e-9).sum())}
    A = agg_compare(d18, "u_park", "u_moon", "c_park", "c_moon", "18대 구·시·군 251 (박근혜/문재인)")
    R["k18_aggregation"] = A
    R["k18_weighted_means"] = {
        "unweighted": A["mean"],
        "by_u_moon": wmean(d18.k_calc, d18.u_moon),
        "by_total_votes": wmean(d18.k_calc, d18.total),
        "by_electors": wmean(d18.k_calc, d18.electors),
        "pooled": A["pooled"],
    }
    idx = np.arange(len(d18))
    boot_mean, boot_pool, boot_term, boot_diff = [], [], [], []
    for _ in range(5000):
        s = RNG.choice(idx, size=len(idx), replace=True)
        sub = d18.iloc[s]
        boot_mean.append(float(k_ratio(sub.u_park, sub.u_moon, sub.c_park, sub.c_moon).mean()))
        boot_pool.append(float((sub.u_park.sum() / sub.u_moon.sum()) / (sub.c_park.sum() / sub.c_moon.sum())))
        boot_term.append(float(d18.park_share.iloc[s].mean() - wmean(d18.park_share.iloc[s], d18.total.iloc[s])))
        boot_diff.append(float(boot_mean[-1] - boot_pool[-1]))
    R["k18_bootstrap"] = {
        "reps": 5000,
        "mean_k_ci95": [float(np.percentile(boot_mean, 2.5)), float(np.percentile(boot_mean, 97.5))],
        "pooled_k_ci95": [float(np.percentile(boot_pool, 2.5)), float(np.percentile(boot_pool, 97.5))],
        "mean_k_boot_sd": float(np.std(boot_mean, ddof=1)),
        "pooled_k_boot_sd": float(np.std(boot_pool, ddof=1)),
        "park_share_unweighted_minus_weighted": float(d18.park_share.mean() - wmean(d18.park_share, d18.total)),
        "park_share_gap_ci95": [float(np.percentile(boot_term, 2.5)), float(np.percentile(boot_term, 97.5))],
        "mean_minus_pooled_point": float(A["mean"] - A["pooled"]),
        "mean_minus_pooled_ci95": [float(np.percentile(boot_diff, 2.5)), float(np.percentile(boot_diff, 97.5))],
        "mean_minus_pooled_share_le_0": float(np.mean(np.array(boot_diff) <= 0)),
        "ci_overlap": float(max(0.0, B_hi := 0.0)) if False else None,
    }
    R["k18_direction"] = {
        "districts_k_gt_1": int((d18.k_calc > 1).sum()),
        "share_k_gt_1": float((d18.k_calc > 1).mean()),
        "median_u_rate_park": float(d18.u_rate_park.median()),
        "median_u_rate_moon": float(d18.u_rate_moon.median()),
        "pooled_u_rate_park": float(d18.u_park.sum() / (d18.c_park.sum() + d18.u_park.sum())),
        "pooled_u_rate_moon": float(d18.u_moon.sum() / (d18.c_moon.sum() + d18.u_moon.sum())),
    }
    R["k18_dispersion_by_size"] = dispersion_by_size(d18, "u_moon")
    R["k18_regression"] = {
        "ols_logk_on_park_share": ols_logk(d18, "park_share"),
        "wls_logk_on_park_share_w_umoon": ols_logk(d18, "park_share", weights="u_moon"),
        "spearman_k_park_share": dict(zip(("rho", "p"), map(float, stats.spearmanr(d18.k_calc, d18.park_share)))),
        "spearman_park_share_total": dict(zip(("rho", "p"), map(float, stats.spearmanr(d18.park_share, d18.total)))),
    }
    rows = []
    for cut in (0, 10, 30, 50, 100, 300, 1000):
        sub = d18[d18.u_moon >= cut]
        rows.append({"cut_u_moon": cut, "n": int(len(sub)),
                     "share_kept": float(len(sub) / len(d18)),
                     "mean_k": float(k_ratio(sub.u_park, sub.u_moon, sub.c_park, sub.c_moon).mean()),
                     "pooled_k": float((sub.u_park.sum() / sub.u_moon.sum()) / (sub.c_park.sum() / sub.c_moon.sum())),
                     "share_of_unclassified_moon": float(sub.u_moon.sum() / d18.u_moon.sum())})
    R["k18_small_denominator"] = rows
    pd.DataFrame(rows).to_csv(os.path.join(TAB, "t5_민감도_작은분모.csv"), index=False, encoding="utf-8-sig")
    ext = d18.sort_values("k_calc")
    cols = ["sido", "sigungu", "u_park", "u_moon", "c_park", "c_moon", "k_calc"]
    R["k18_extremes"] = {"min3": ext.head(3)[cols].round(4).to_dict(orient="records"),
                         "max3": ext.tail(3)[cols].round(4).to_dict(orient="records")}
    R["k18_reconcile"] = reconcile18(d18)
    R["k18_universe"] = {
        "total_ballots": int(d18.total.sum()), "sorter_total": int(d18.sorter_total.sum()),
        "hand_total": int(d18.hand_total.sum()),
        "sorter_share": float(d18.sorter_total.sum() / d18.total.sum()),
        "classified": int(d18.c_total.sum()), "unclassified": int(d18.u_total.sum()),
        "u_park": int(d18.u_park.sum()), "u_moon": int(d18.u_moon.sum()),
        "c_park": int(d18.c_park.sum()), "c_moon": int(d18.c_moon.sum()),
    }
    t1 = d18[["sido", "sigungu", "electors", "total", "v_park", "v_moon", "sorter_total",
              "hand_total", "c_park", "c_moon", "u_park", "u_moon", "k_published", "k_calc",
              "se_logk", "z_vs_1", "park_share"]].copy()
    t1.to_csv(os.path.join(TAB, "t1_구별K_18대.csv"), index=False, encoding="utf-8-sig")

    # ---- 19대
    d19, u19 = build19()
    u19.to_csv(os.path.join(DATA, "k19_panel.csv"), index=False, encoding="utf-8-sig")
    B = agg_compare(u19, "미분류_문재인", "미분류_홍준표", "분류_문재인", "분류_홍준표",
                    "19대 개표단위 13,949 (문재인/홍준표)")
    R["k19_units"] = {"unit_rows": int(len(u19)),
                      "dropped_zero_or_nan": int(B["n_dropped"]),
                      "zero_u_hong": int((u19["미분류_홍준표"] == 0).sum()),
                      "zero_u_moon": int((u19["미분류_문재인"] == 0).sum()),
                      "median_u_moon": float(u19["미분류_문재인"].median()),
                      "share_u_moon_lt_30": float((u19["미분류_문재인"] < 30).mean()),
                      "units_sum_ballots": int(u19["계_계"].sum()),
                      "national_row_ballots": float(d19.loc[d19["행구분"] == "전국요약", "계_계"].iloc[0])}
    R["k19_aggregation_units"] = B
    g19 = build19_sigungu(u19)
    g19.to_csv(os.path.join(DATA, "k19_sigungu.csv"), index=False, encoding="utf-8-sig")
    C = agg_compare(g19, "미분류_문재인", "미분류_홍준표", "분류_문재인", "분류_홍준표",
                    "19대 구·시·군 250 (문재인/홍준표)")
    R["k19_aggregation_sigungu"] = C
    S = agg_compare(u19, "미분류_홍준표", "미분류_문재인", "분류_홍준표", "분류_문재인",
                    "19대 개표단위 (분자·분모 교환: 홍준표/문재인)")
    R["k19_aggregation_swapped"] = S
    R["k19_direction"] = {"units_k_lt_1": int((u19.k_mh < 1).sum()), "units_used": B["n_used"],
                          "share_k_lt_1": float((u19.k_mh < 1).sum() / B["n_used"]),
                          "sigungu_k_lt_1": int((g19.k_mh < 1).sum()), "sigungu_n": int(len(g19))}
    R["k19_dispersion_by_size"] = dispersion_by_size(u19, "미분류_문재인")
    gg = g19[g19.k_mh.notna() & np.isfinite(g19.k_mh) & (g19.k_mh > 0)]
    R["k19_regression_sigungu"] = {
        "ols_logk_on_hong_share": ols_logk(gg, "hong_share"),
        "spearman": dict(zip(("rho", "p"), map(float, stats.spearmanr(gg.k_mh, gg.hong_share)))),
        "n": int(len(gg))}
    nat = d19[d19["행구분"] == "전국요약"].iloc[0]
    R["k19_national_row"] = {
        "classified_moon": int(nat["분류_문재인"]), "classified_hong": int(nat["분류_홍준표"]),
        "unclassified_moon": int(nat["미분류_문재인"]), "unclassified_hong": int(nat["미분류_홍준표"]),
        "k_pooled_national": float((nat["미분류_문재인"] / nat["미분류_홍준표"]) /
                                   (nat["분류_문재인"] / nat["분류_홍준표"])),
        "ballots_national_row": int(nat["계_계"]),
        "units_share_of_national": float(u19["계_계"].sum() / nat["계_계"]),
    }
    nec19 = pd.read_csv(os.path.join(RAW, "k19_results.csv"), encoding="utf-8-sig")
    nec19_turnout = int(nec19.loc[nec19["시도"] == "전국", "투표수"].iloc[0])
    nec19_valid = int(nec19.loc[nec19["시도"] == "전국", "계"].iloc[0])
    R["k19_universe"] = {
        "nec_turnout_national": nec19_turnout,
        "nec_valid_national": nec19_valid,
        "archive_national_ballots": int(nat["계_계"]),
        "gap_vs_nec_turnout": int(nat["계_계"]) - nec19_turnout,
        "coverage": float(nat["계_계"] / nec19_turnout),
    }
    h19, j19 = hierarchy19(d19)
    R["k19_hierarchy"] = h19
    j19.reset_index().to_csv(os.path.join(TAB, "t6_19대_계층.csv"), index=False, encoding="utf-8-sig")

    # ---- 20·21대
    R["k2021_structure"] = structure_2021()

    # ---- 표
    t2 = pd.DataFrame([
        {"자료": A["label"], "단위수": A["n_units"], "pooled": A["pooled"], "평균": A["mean"],
         "중앙값": A["median"], "FE": A["fe_invvar"], "I²": A["i2"]},
        {"자료": B["label"], "단위수": B["n_units"], "pooled": B["pooled"], "평균": B["mean"],
         "중앙값": B["median"], "FE": B["fe_invvar"], "I²": B["i2"]},
        {"자료": C["label"], "단위수": C["n_units"], "pooled": C["pooled"], "평균": C["mean"],
         "중앙값": C["median"], "FE": C["fe_invvar"], "I²": C["i2"]},
        {"자료": S["label"], "단위수": S["n_units"], "pooled": S["pooled"], "평균": S["mean"],
         "중앙값": S["median"], "FE": S["fe_invvar"], "I²": S["i2"]},
    ])
    t2.to_csv(os.path.join(TAB, "t2_집계방식_비교.csv"), index=False, encoding="utf-8-sig")
    t3 = pd.DataFrame(R["k18_weighted_means"], index=["K"]).T.reset_index()
    t3.columns = ["가중치", "K"]
    t3.to_csv(os.path.join(TAB, "t3_가중평균.csv"), index=False, encoding="utf-8-sig")
    t4 = pd.DataFrame([{"항목": k, **v} for k, v in R["k18_reconcile"]["field_gaps"].items()])
    t4.to_csv(os.path.join(TAB, "t4_선관위대조_18대.csv"), index=False, encoding="utf-8-sig")
    pd.DataFrame(R["k18_dispersion_by_size"]).to_csv(os.path.join(TAB, "t7_크기별_분산_18대.csv"),
                                                    index=False, encoding="utf-8-sig")
    pd.DataFrame(R["k19_dispersion_by_size"]).to_csv(os.path.join(TAB, "t8_크기별_분산_19대.csv"),
                                                    index=False, encoding="utf-8-sig")

    with open(os.path.join(DATA, "results_520.json"), "w", encoding="utf-8") as f:
        json.dump(R, f, ensure_ascii=False, indent=2, default=float)
    print("saved results_520.json")
    print(json.dumps({"k18": {k: R[k] for k in ("k18_k_reproduce", "k18_weighted_means", "k18_direction", "k18_reconcile")},
                      "k19": {k: R[k] for k in ("k19_units", "k19_direction", "k19_regression_sigungu")},
                      "h19": R["k19_hierarchy"]}, ensure_ascii=False, indent=1, default=float)[:5000])
    return R


if __name__ == "__main__":
    main()
