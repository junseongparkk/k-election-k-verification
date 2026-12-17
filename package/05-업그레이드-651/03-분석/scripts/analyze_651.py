#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""analyze_651.py — 520호 v1의 v2 교차검증·감사·신규 분석.

입력
  - v1 원자료 8종 (../03-분석/raw/*.csv)  ← 읽기만 한다(수정 금지)
  - v1 파생 패널 (../03-분석/data/k18_panel.csv, k19_panel.csv, k19_sigungu.csv) — 대조용
  - NEC 공식 개방포털 XLSX 4종 (01-원문재확인/nec_official/)
  - 행안부 주민등록인구 XLSX 4종 (01-원문재확인/mois_official/)

출력
  - 03-분석/data/results_651.json
  - 03-분석/tables/*.csv
모든 수치는 이 스크립트가 원자료에서 다시 계산한다. 시드 고정(20261217).
"""
import csv
import hashlib
import json
import os
import re
from datetime import datetime, timezone, timedelta

import numpy as np
import pandas as pd
import openpyxl
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(HERE))          # 05-업그레이드-651
ROOT = os.path.dirname(BASE)                            # 공모전-2026-12-신규520
V1RAW = os.path.join(ROOT, "03-분석", "raw")
V1DATA = os.path.join(ROOT, "03-분석", "data")
OFF = os.path.join(BASE, "01-원문재확인")
NEC = os.path.join(OFF, "nec_official")
MOIS = os.path.join(OFF, "mois_official")
OUTDATA = os.path.join(BASE, "03-분석", "data")
OUTTAB = os.path.join(BASE, "03-분석", "tables")
SEED = 20261217
KST = timezone(timedelta(hours=9))

os.makedirs(OUTDATA, exist_ok=True)
os.makedirs(OUTTAB, exist_ok=True)

SIDO = {"서울특별시": "서울", "부산광역시": "부산", "대구광역시": "대구", "인천광역시": "인천",
        "광주광역시": "광주", "대전광역시": "대전", "울산광역시": "울산", "세종특별자치시": "세종",
        "경기도": "경기", "강원도": "강원", "충청북도": "충북", "충청남도": "충남",
        "전라북도": "전북", "전라남도": "전남", "경상북도": "경북", "경상남도": "경남",
        "제주특별자치도": "제주", "경상남": "경남", "경상북": "경북", "전라남": "전남",
        "전라북": "전북", "충청남": "충남", "충청북": "충북"}
SIDO_REV = {"서울": "서울특별시", "부산": "부산광역시", "대구": "대구광역시", "인천": "인천광역시",
            "광주": "광주광역시", "대전": "대전광역시", "울산": "울산광역시", "세종": "세종특별자치시",
            "경기": "경기도", "강원": "강원도", "충북": "충청북도", "충남": "충청남도",
            "전북": "전라북도", "전남": "전라남도", "경북": "경상북도", "경남": "경상남도",
            "제주": "제주특별자치도"}
SIGUNGU_MAP = {"세종특별자치시": "세종시"}


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def num(x):
    if x is None:
        return None
    s = str(x).strip().replace(",", "")
    if s in ("", "-", "nan", "None"):
        return None
    try:
        return int(float(s))
    except ValueError:
        return None


def norm_key(s):
    return re.sub(r"\s+", "", "" if s is None else str(s))


def rows_csv(path, enc="utf-8-sig"):
    with open(path, encoding=enc, newline="") as f:
        return list(csv.DictReader(f))


# ------------------------------------------------------------------ 18대
def build18():
    d = pd.read_csv(os.path.join(V1RAW, "k18_data.csv"), encoding="utf-8-sig")
    d = d.rename(columns={
        "시도명": "sido", "구시군명": "sigungu", "선거인수": "electors", "계_총투표수": "total",
        "계_박근혜": "v_park", "계_문재인": "v_moon", "계_기타후보": "v_other",
        "계_무효": "invalid", "수개표_계": "hand_total", "분류기개표_계": "sorter_total",
        "분류_박근혜": "c_park", "분류_문재인": "c_moon", "분류_계": "c_total",
        "미분류_박근혜": "u_park", "미분류_문재인": "u_moon", "미분류_계": "u_total",
        "K": "k_published"})
    d["sido"] = d["sido"].map(lambda x: SIDO.get(str(x).strip(), str(x).strip()))
    d["sigungu"] = d["sigungu"].map(lambda x: SIGUNGU_MAP.get(str(x).strip(), str(x).strip()))
    d["k_calc"] = (d.u_park / d.u_moon) / (d.c_park / d.c_moon)
    d["logk"] = np.log(d.k_calc)
    d["se_logk"] = np.sqrt(1 / d.u_park + 1 / d.u_moon + 1 / d.c_park + 1 / d.c_moon)
    d["park_share"] = d.v_park / (d.v_park + d.v_moon)
    d["u_moon"] = d.u_moon.astype(float)
    return d


def hc3_ols(X, y):
    X = np.asarray(X, float); y = np.asarray(y, float)
    XtXi = np.linalg.inv(X.T @ X)
    b = XtXi @ X.T @ y
    e = y - X @ b
    h = np.sum(X * (X @ XtXi), axis=1)
    meat = X.T @ np.diag(e ** 2 / (1 - h) ** 2) @ X
    cov = XtXi @ meat @ XtXi
    se = np.sqrt(np.diag(cov))
    n, p = X.shape
    tval = b / se
    pval = 2 * stats.t.sf(np.abs(tval), n - p)
    return b, se, tval, pval


def within_transform(v, groups):
    v = np.asarray(v, float); out = np.empty_like(v)
    for g in np.unique(groups):
        m = groups == g
        out[m] = v[m] - v[m].mean()
    return out


def dispersion_corrected(df, col_u, logk="logk", se="se_logk"):
    """분위별 관측 분산 ÷ 포아송 기대분산.

    v1은 관측 SD를 '예측 SE의 중앙값'으로 나눴다. 기대분산은 분위 내 σ_i^2의 평균이므로
    올바른 비교는 obs_var / mean(σ_i^2) 의 제곱근이다. 두 값을 모두 남긴다.
    """
    x = df[df[logk].notna() & np.isfinite(df[logk])].copy()
    x["dec"] = pd.qcut(x[col_u], 10, labels=False, duplicates="drop")
    out = []
    for g, s in x.groupby("dec"):
        n = len(s)
        obs_var = float(s[logk].var(ddof=1))
        pred_var = float((s[se] ** 2).mean())
        pred_sd_mean = float(np.sqrt(pred_var))
        med_se = float(s[se].median())
        chi2 = (n - 1) * obs_var / pred_var
        p = float(stats.chi2.sf(chi2, n - 1))
        # 분산비의 95% 구간(카이제곱 근사)
        lo = (n - 1) * obs_var / stats.chi2.ppf(0.975, n - 1) / pred_var
        hi = (n - 1) * obs_var / stats.chi2.ppf(0.025, n - 1) / pred_var
        out.append({
            "decile": int(g) + 1, "n": int(n),
            "median_u": float(s[col_u].median()),
            "obs_sd_logk": obs_var ** 0.5,
            "sqrt_mean_pred_var": pred_sd_mean,
            "median_pred_se_v1": med_se,
            "ratio_corrected": float((obs_var ** 0.5) / pred_sd_mean),
            "ratio_v1_median_se": float((obs_var ** 0.5) / med_se),
            "var_ratio": float(obs_var / pred_var),
            "var_ratio_ci95": [float(lo), float(hi)],
            "chi2": float(chi2), "df": int(n - 1), "p": p,
        })
    return out


# ------------------------------------------------------------------ 19대
def build19():
    d = pd.read_csv(os.path.join(V1RAW, "k19_data.csv"), encoding="utf-8-sig")
    d["시도"] = d["시도"].map(lambda x: SIDO.get(str(x).strip(), str(x).strip()))
    u = d[d["행구분"] == "투표구"].copy()
    u["k_mh"] = (u["미분류_문재인"] / u["미분류_홍준표"]) / (u["분류_문재인"] / u["분류_홍준표"])
    u["se_logk"] = np.sqrt(1 / u["미분류_문재인"] + 1 / u["미분류_홍준표"]
                           + 1 / u["분류_문재인"] + 1 / u["분류_홍준표"])
    u["logk"] = np.log(u.k_mh)
    u["hong_share"] = u["계_홍준표"] / (u["계_문재인"] + u["계_홍준표"])
    g = u.groupby(["시도", "구시군"], dropna=False)[
        ["분류_문재인", "분류_홍준표", "미분류_문재인", "미분류_홍준표",
         "계_계", "계_문재인", "계_홍준표"]].sum().reset_index()
    g["k_mh"] = (g["미분류_문재인"] / g["미분류_홍준표"]) / (g["분류_문재인"] / g["분류_홍준표"])
    g["hong_share"] = g["계_홍준표"] / (g["계_문재인"] + g["계_홍준표"])
    g["logk"] = np.log(g.k_mh)
    g["se_logk"] = np.sqrt(1 / g["미분류_문재인"] + 1 / g["미분류_홍준표"]
                           + 1 / g["분류_문재인"] + 1 / g["분류_홍준표"])
    return d, u, g


# ------------------------------------------------------------------ NEC 공식 대조
def nec_crosscheck():
    """NEC 국가선거정보 개방포털 XLSX(4대) vs 아카이브 results.csv — 행·필드 전수 비교."""
    res = {"elections": {}, "total_rows_compared": 0, "total_mismatches": 0,
           "numeric_fields_compared": 0}
    specs = [
        ("18", "nec_18_개표결과.xlsx", "k18_results.csv", 2,
         ["시도", "구시군", "읍면동", "투표구", "선거인수", "투표수",
          "새누리당 박근혜", "민주통합당 문재인", "무소속 박종선", "무소속 김소연",
          "무소속 강지원", "무소속 김순자", "계", "무효", "기권"], 15, "all"),
        ("19", "nec_19_개표결과.xlsx", "k19_results.csv", 2,
         ["시도", "구시군", "읍면동", "투표구", "선거인수", "투표수",
          "더불어민주당 문재인", "자유한국당 홍준표", "국민의당 안철수", "바른정당 유승민",
          "정의당 심상정", "새누리당 조원진", "경제애국당 오영국", "국민대통합당 장성민",
          "늘푸른한국당 이재오", "민중연합당 김선동", "한국국민당 이경희", "홍익당 윤홍식",
          "무소속 김민찬", "계", "무효", "기권"], 22, "all"),
        ("20", "nec_20_개표결과.xlsx", "k20_results.csv", 1,
         ["시도", "구시군", "읍면동", "투표구", "선거인수", "투표수",
          "이재명", "윤석열", "심상정", "오준호", "허경영", "이백윤", "옥은호", "김경재",
          "조원진", "김재연", "이경희", "김민찬", "계", "무효", "기권"], 21, "skip_national"),
        ("21", "nec_21_개표결과.xlsx", "k21_results.csv", 6,
         ["시도명", "구시군명", "읍면동명", "투표구명", "선거인수", "투표수",
          "이재명", "김문수", "이준석", "권영국", "송진호", None, None, None, None, None,
          None, None, None, None, None, None, None, None, None, None, None, None, None, None,
          None, None, None, None, None, None, None, None, None, None, None, None, None, None,
          None, None, None, None, None, None, None, None, None, None,
          "계", "무효", "기권"], 14, "ffill"),
    ]
    for elec, xf, af, skip, cols, ncol, mode in specs:
        a = pd.read_csv(os.path.join(V1RAW, af), encoding="utf-8-sig", dtype=str).fillna("")
        wb = openpyxl.load_workbook(os.path.join(NEC, xf), read_only=True, data_only=True)
        ws = wb[wb.sheetnames[0]]
        rows = list(ws.iter_rows(values_only=True))[skip:]
        wb.close()
        if mode == "skip_national":
            rows = rows[1:]  # NEC 파일의 첫 행은 전국 합계 — 아카이브 results.csv에는 없음
        mism = 0
        examples = []
        numeric_compared = 0
        last4 = [None, None, None, None]   # 21대 NEC 파일은 병합셀로 시도·구시군이 첫 행에만 있다
        for i in range(len(a)):
            orow = list(rows[i])
            if mode == "ffill":
                for k in range(4):
                    if orow[k] not in (None, ""):
                        last4[k] = orow[k]
                    elif k < 2:
                        orow[k] = last4[k]
            ar = list(a.iloc[i])
            for j in range(ncol):
                if mode == "ffill":
                    ov = orow[j] if j < 6 else (orow[56] if j == 11 else (orow[57] if j == 12 else (orow[58] if j == 13 else orow[j])))
                    # j=11,12,13 → 계, 무효, 기권 (NEC 21대 파일은 56·57·58열)
                else:
                    ov = orow[j] if j < len(orow) else None
                av = ar[j]
                if j < 4:
                    ok = norm_key(av) == norm_key(ov)
                else:
                    numeric_compared += 1
                    ok = num(av) == num(ov)
                if not ok:
                    mism += 1
                    if len(examples) < 5:
                        examples.append({"row": i, "col": j, "archive": str(av), "nec": str(ov)})
        # 전국 합계 (NEC 공식 파일 첫 데이터 행)
        nat = list(rows[0]) if mode != "skip_national" else None
        res["elections"][elec] = {
            "nec_file": xf, "nec_sha256": sha256(os.path.join(NEC, xf)),
            "nec_bytes": os.path.getsize(os.path.join(NEC, xf)),
            "archive_file": af, "archive_sha256": sha256(os.path.join(V1RAW, af)),
            "rows_compared": int(len(a)), "fields_per_row": ncol,
            "numeric_cells_compared": int(numeric_compared),
            "mismatches": int(mism), "examples": examples,
        }
        res["total_rows_compared"] += int(len(a))
        res["total_mismatches"] += int(mism)
        res["numeric_fields_compared"] += int(numeric_compared)
    # NEC 공식 파일의 전국 합계(첫 데이터 행)를 별도로 기록
    nat_specs = [("18", "nec_18_개표결과.xlsx", 2, [4, 5, 6, 7, 13, 14]),
                 ("19", "nec_19_개표결과.xlsx", 2, [4, 5, 6, 7, 20, 21]),
                 ("20", "nec_20_개표결과.xlsx", 1, [4, 5, 6, 7, 19, 20]),
                 ("21", "nec_21_개표결과.xlsx", 6, [4, 5, 6, 7, 57, 58])]
    for elec, xf, skip, idx in nat_specs:
        wb = openpyxl.load_workbook(os.path.join(NEC, xf), read_only=True, data_only=True)
        ws = wb[wb.sheetnames[0]]
        row = list(list(ws.iter_rows(values_only=True))[skip])
        wb.close()
        res["elections"][elec]["nec_national_row"] = {
            "electors": num(row[idx[0]]), "ballots": num(row[idx[1]]),
            "top1": num(row[idx[2]]), "top2": num(row[idx[3]]),
            "invalid": num(row[idx[4]]),
        }
    return res


# ------------------------------------------------------------------ MOIS 전기인수 대조
def load_mois(fname):
    df = pd.read_excel(os.path.join(MOIS, fname), header=None)
    d = df.iloc[3:, :8].copy()
    d.columns = ["code", "name", "pop", "hh", "hhmem", "male", "female", "mf"]
    d = d.dropna(subset=["name"])
    d["name"] = d["name"].astype(str).str.strip().str.replace(r"\s+", " ", regex=True)
    d["pop"] = pd.to_numeric(d["pop"].astype(str).str.replace(",", ""), errors="coerce")
    d["code"] = d["code"].astype(str).str.strip().str.replace(".0", "", regex=False)
    d = d.drop_duplicates("name")
    names = set(d.name)
    d["leaf"] = [not any(x.startswith(n + " ") for x in names) for n in d.name]
    d["lvl1"] = d.code.str.endswith("00000000")
    d["key"] = d.name.str.replace(" ", "")
    return d


def mois_crosscheck(d18, d19_results):
    out = {"files": {}, "elections": {}}
    months = {"18": ("mois_2012-11.xlsx", "2012-11", 40507842, 251),
              "19": ("mois_2017-04.xlsx", "2017-04", 42479710, 250),
              "20": ("mois_2022-02.xlsx", "2022-02", 44197692, None),
              "21": ("mois_2025-05.xlsx", "2025-05", 44391871, None)}
    for k, (fn, ym, electors, _) in months.items():
        m = load_mois(fn)
        rec = {"file": fn, "month": ym, "sha256": sha256(os.path.join(MOIS, fn)),
               "bytes": os.path.getsize(os.path.join(MOIS, fn)),
               "resident_population": int(m.loc[m.lvl1, "pop"].sum()),
               "leaf_districts": int(m.leaf.sum()),
               "official_electors": int(electors),
               "electors_share_of_population": float(electors / m.loc[m.lvl1, "pop"].sum())}
        out["files"][k] = rec
        out["elections"][k] = rec
    # 18대 구 단위
    m = load_mois("mois_2012-11.xlsx").set_index("key")
    key = (d18.sido.map(SIDO_REV) + d18.sigungu).str.replace(" ", "").str.replace(
        "세종특별자치시세종시", "세종특별자치시")
    pop = key.map(m["pop"]).values
    ratio = d18.electors.values / pop
    ok = np.isfinite(ratio)
    out["elections"]["18"]["district"] = {
        "matched": int(ok.sum()), "n": int(len(d18)),
        "electors_lt_population": int((ratio < 1).sum()),
        "ratio_min": float(np.nanmin(ratio)), "ratio_median": float(np.nanmedian(ratio)),
        "ratio_max": float(np.nanmax(ratio)),
        "ratio_min_where": d18.iloc[int(np.nanargmin(ratio))][["sido", "sigungu"]].to_dict(),
        "ratio_max_where": d18.iloc[int(np.nanargmax(ratio))][["sido", "sigungu"]].to_dict(),
        "electors_sum": int(d18.electors.sum()), "population_sum": int(np.nansum(pop)),
        "pearson_r": float(stats.pearsonr(d18.electors[ok], pop[ok]).statistic),
        "spearman_rho": float(stats.spearmanr(d18.electors[ok], pop[ok]).statistic),
        "sum_ratio": float(d18.electors.sum() / np.nansum(pop)),
    }
    # 19대 구 단위
    m17 = load_mois("mois_2017-04.xlsx").set_index("key")
    k19 = (d19_results["시도"] + d19_results["구시군"]).str.replace(" ", "").str.replace(
        "세종특별자치시세종특별자치시", "세종특별자치시")
    pop19 = k19.map(m17["pop"]).values
    el19 = d19_results["선거인수"].astype(float).values
    r19 = el19 / pop19
    ok = np.isfinite(r19)
    out["elections"]["19"]["district"] = {
        "matched": int(ok.sum()), "n": int(len(d19_results)),
        "electors_lt_population": int((r19 < 1).sum()),
        "ratio_min": float(np.nanmin(r19)), "ratio_median": float(np.nanmedian(r19)),
        "ratio_max": float(np.nanmax(r19)),
        "ratio_min_where": d19_results.iloc[int(np.nanargmin(r19))][["시도", "구시군"]].to_dict(),
        "ratio_max_where": d19_results.iloc[int(np.nanargmax(r19))][["시도", "구시군"]].to_dict(),
        "electors_sum": int(el19.sum()), "population_sum": int(np.nansum(pop19)),
        "pearson_r": float(stats.pearsonr(el19[ok], pop19[ok]).statistic),
        "spearman_rho": float(stats.spearmanr(el19[ok], pop19[ok]).statistic),
        "sum_ratio": float(el19.sum() / np.nansum(pop19)),
    }
    return out


# ------------------------------------------------------------------ 메타분석
def random_effects(logk, se):
    y = np.asarray(logk, float); s = np.asarray(se, float)
    w = 1 / s ** 2
    fe = float((w * y).sum() / w.sum())
    q = float((w * (y - fe) ** 2).sum())
    k = len(y)
    c = float(w.sum() - (w ** 2).sum() / w.sum())
    tau2 = max(0.0, (q - (k - 1)) / c)
    wr = 1 / (s ** 2 + tau2)
    re = float((wr * y).sum() / wr.sum())
    se_re = float(np.sqrt(1 / wr.sum()))
    q_hk = float((wr * (y - re) ** 2).sum() / (k - 1))
    se_hk = float(np.sqrt(q_hk / wr.sum()))
    return {
        "k": int(k), "fe_log": fe, "fe_k": float(np.exp(fe)),
        "q": q, "df": int(k - 1), "i2": float(max(0.0, (q - (k - 1)) / q)),
        "tau2": float(tau2), "tau": float(np.sqrt(tau2)),
        "re_log": re, "re_k": float(np.exp(re)), "re_se_log": se_re,
        "re_ci95_k": [float(np.exp(re - 1.96 * se_re)), float(np.exp(re + 1.96 * se_re))],
        "hksj_ci95_k": [float(np.exp(re - 1.96 * se_hk)), float(np.exp(re + 1.96 * se_hk))],
        "prediction_interval_k": [float(np.exp(re - 1.96 * np.sqrt(tau2 + se_re ** 2))),
                                  float(np.exp(re + 1.96 * np.sqrt(tau2 + se_re ** 2)))],
    }


def main():
    rng = np.random.default_rng(SEED)
    R = {"meta": {"built_at_kst": datetime.now(KST).isoformat(timespec="seconds"),
                  "seed": SEED,
                  "v1_results_sha256": sha256(os.path.join(V1DATA, "results_520.json"))}}

    # ---------- 데이터
    d18 = build18()
    d19raw, u19, g19 = build19()

    # ---------- NEC 공식 대조
    R["nec_official"] = nec_crosscheck()

    # ---------- v1 핵심 수치 재현(원자료에서 직접)
    sorter = int(d18.sorter_total.sum()); hand = int(d18.hand_total.sum())
    nat19 = float(d19raw.loc[d19raw["행구분"] == "전국요약", "계_계"].iloc[0])
    units_sum19 = float(d19raw.loc[d19raw["행구분"] == "투표구", "계_계"].sum())
    pre19 = float(d19raw.loc[(d19raw["행구분"] == "구시군소계") & d19raw["종류"].notna(), "계_계"].sum())
    nec19_nat = R["nec_official"]["elections"]["19"]["nec_national_row"]["ballots"]
    dig = {}
    for e in ("20", "21"):
        dv = pd.read_csv(os.path.join(V1RAW, f"k{e}_digitization.csv"), encoding="utf-8-sig")
        cand = [c for c in dv.columns if c.startswith(("g_cl_", "g_rc_", "g_fn_"))]
        unclass_cand = [c for c in dv.columns if "unclass" in c and any(
            c.endswith(x.split("_", 2)[-1]) for x in cand)]
        dig[e] = {"pages": int(len(dv)), "districts": int(dv["district"].nunique()),
                  "candidate_value_columns": len(cand),
                  "candidate_unclassified_columns": len(unclass_cand),
                  "unclassified_columns": [c for c in dv.columns if "unclass" in c]}
    R["v1_reproduced"] = {
        "k18_districts": int(len(d18)),
        "k18_max_abs_diff": float(np.abs(d18.k_published - d18.k_calc).max()),
        "k18_sorter_total": sorter, "k18_hand_total": hand,
        "k18_sorter_share": sorter / (sorter + hand),
        "k18_classified": int(d18.c_total.sum()), "k18_unclassified": int(d18.u_total.sum()),
        "k18_u_park": int(d18.u_park.sum()), "k18_u_moon": int(d18.u_moon.sum()),
        "k18_c_park": int(d18.c_park.sum()), "k18_c_moon": int(d18.c_moon.sum()),
        "k18_total_ballots": int(d18.total.sum()),
        "k19_units": int(len(u19)),
        "k19_national_row_ballots": nat19,
        "k19_nec_national_ballots": int(nec19_nat),
        "k19_gap_vs_nec": int(nat19 - nec19_nat),
        "k19_coverage": float(nat19 / nec19_nat),
        "k19_naive_sum": float(d19raw["계_계"].sum()),
        "k19_naive_ratio": float(d19raw["계_계"].sum() / nat19),
        "k19_units_sum": units_sum19, "k19_units_share": float(units_sum19 / nat19),
        "k19_bottom_up": float(units_sum19 + pre19),
        "k19_bottom_up_gap": float(units_sum19 + pre19 - nat19),
        "k19_median_u_moon": float(u19["미분류_문재인"].median()),
        "k19_share_u_moon_lt_30": float((u19["미분류_문재인"] < 30).mean()),
        "k2021_digitization": dig,
    }

    # ---------- MOIS 대조
    a19 = pd.read_csv(os.path.join(V1RAW, "k19_results.csv"), encoding="utf-8-sig", dtype=str).fillna("")
    dist19 = a19[(a19["읍면동"] == "합계") & (a19["구시군"] != "합계") & (a19["시도"] != "전국")].copy()
    R["mois_official"] = mois_crosscheck(d18, dist19)

    # ---------- v1 감사: 19대 제외 사유 분해
    um, uh = u19["미분류_문재인"], u19["미분류_홍준표"]
    cm, ch = u19["분류_문재인"], u19["분류_홍준표"]
    k19 = u19["k_mh"]
    bad = ~(np.isfinite(k19) & (k19 > 0))
    anyna = u19[["미분류_문재인", "미분류_홍준표", "분류_문재인", "분류_홍준표"]].isna().any(axis=1)
    zero_union = ((um == 0) | (uh == 0) | (cm == 0) | (ch == 0))
    R["audit"] = {
        "k19_dropped_breakdown": {
            "dropped_total": int(bad.sum()), "valid_used": int((~bad).sum()),
            "zero_cell_union": int(zero_union.sum()),
            "missing_count_union": int(anyna.sum()),
            "zero_u_hong": int((uh == 0).sum()), "zero_u_moon": int((um == 0).sum()),
            "zero_c_hong": int((ch == 0).sum()), "zero_c_moon": int((cm == 0).sum()),
            "both_u_zero": int(((um == 0) & (uh == 0)).sum()),
            "uh_zero_and_ch_zero": int(((uh == 0) & (ch == 0)).sum()),
            "inf_k": int(np.isinf(k19).sum()), "zero_k": int((k19 == 0).sum()),
            "nan_k": int(k19.isna().sum()),
            "note": "v1은 616을 '0셀'이라 적었으나 실제로는 0셀 588단위 + 결측 28단위다.",
        },
        "k19_share_lt_1": {
            "valid_share": float((k19[~bad] < 1).mean()),
            "valid_count": int((k19[~bad] < 1).sum()), "valid_n": int((~bad).sum()),
            "valid_eq_1": int((k19[~bad] == 1).sum()),
            "valid_gt_1": int((k19[~bad] > 1).sum()),
            "all_share": float((k19 < 1).sum() / len(k19)),
            "all_count": int((k19 < 1).sum()), "all_n": int(len(k19)),
            "all_zero_k": int((k19 == 0).sum()),
            "note": ("v1의 '86.7%(11,562/13,333)'는 분자에 0셀 K=0인 76단위가 포함된 값이다. "
                     "올바른 유효 13,333 기준 K<1은 11,486=86.15%(K=1 8, K>1 1,839); "
                     "전체 13,949 기준 K<1은 11,562=82.88%."),
        },
        "v1_dispersion_vs_corrected": {},
    }

    # ---------- 18대 v2
    k18 = d18.k_calc.values
    um18 = d18.u_moon.values; up18 = d18.u_park.values
    cm18 = d18.c_moon.values; cp18 = d18.c_park.values
    n18 = len(d18)
    pooled18 = (up18.sum() / um18.sum()) / (cp18.sum() / cm18.sum())
    mean18 = k18.mean(); med18 = np.median(k18)
    fe18 = float(np.exp((np.average(np.log(k18), weights=1 / d18.se_logk ** 2))))
    re18 = random_effects(d18.logk, d18.se_logk)
    wm_um = float(np.average(k18, weights=um18))
    wm_tot = float(np.average(k18, weights=d18.total))
    wm_el = float(np.average(k18, weights=d18.electors))

    # 부트스트랩 5,000
    B = 5000
    idx = np.arange(n18)
    b_mean = np.empty(B); b_pool = np.empty(B); b_med = np.empty(B)
    b_diff = np.empty(B); b_A = np.empty(B); b_Bc = np.empty(B)
    for b in range(B):
        s = rng.choice(idx, size=n18, replace=True)
        ks = k18[s]; ums = um18[s]; ups = up18[s]; cms = cm18[s]; cps = cp18[s]
        pooled_b = (ups.sum() / ums.sum()) / (cps.sum() / cms.sum())
        mean_b = ks.mean(); wm_b = float(np.average(ks, weights=ums))
        b_mean[b] = mean_b; b_pool[b] = pooled_b; b_med[b] = np.median(ks)
        b_diff[b] = mean_b - pooled_b
        b_A[b] = mean_b - wm_b
        b_Bc[b] = wm_b - pooled_b
    ci = lambda x: [float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5))]
    R["k18_v2"] = {
        "aggregation": {"n": int(n18), "mean": float(mean18), "median": float(med18),
                        "pooled": float(pooled18), "fe_invvar_v1": fe18,
                        "wmean_by_u_moon": wm_um, "wmean_by_total": wm_tot,
                        "wmean_by_electors": wm_el,
                        "mean_minus_pooled": float(mean18 - pooled18),
                        "relative_gap": float(mean18 / pooled18 - 1)},
        "bootstrap": {
            "reps": B,
            "mean_ci95": ci(b_mean), "pooled_ci95": ci(b_pool), "median_ci95": ci(b_med),
            "mean_minus_pooled_ci95": ci(b_diff),
            "mean_minus_pooled_share_le_0": float((b_diff <= 0).mean()),
        },
        "random_effects": re18,
        "decomposition": {
            "mean": float(mean18), "wmean_u_moon": wm_um, "pooled": float(pooled18),
            "total_gap": float(mean18 - pooled18),
            "weighting_part": float(mean18 - wm_um),
            "ratio_part": float(wm_um - pooled18),
            "weighting_share": float((mean18 - wm_um) / (mean18 - pooled18)),
            "weighting_ci95": ci(b_A), "ratio_ci95": ci(b_Bc),
        },
        "percentile_of_1_5": float((k18 < 1.5).mean()),
        "sign_test_k_gt_1": {"k": int((k18 > 1).sum()), "n": int(n18),
                             "p": float(stats.binomtest(int((k18 > 1).sum()), n18, 0.5).pvalue)},
        "correlations": {
            "spearman_k_u_moon": [float(stats.spearmanr(k18, um18).statistic), float(stats.spearmanr(k18, um18).pvalue)],
            "spearman_k_park_share": [float(stats.spearmanr(k18, d18.park_share).statistic), float(stats.spearmanr(k18, d18.park_share).pvalue)],
            "spearman_u_moon_park_share": [float(stats.spearmanr(um18, d18.park_share).statistic), float(stats.spearmanr(um18, d18.park_share).pvalue)],
            "pearson_logk_log_u_moon": [float(stats.pearsonr(d18.logk, np.log(um18)).statistic), float(stats.pearsonr(d18.logk, np.log(um18)).pvalue)],
            "spearman_k_total": [float(stats.spearmanr(k18, d18.total).statistic), float(stats.spearmanr(k18, d18.total).pvalue)],
        },
        "dispersion_by_size_v2": dispersion_corrected(d18, "u_moon"),
    }

    # LOO
    gaps = np.empty(n18)
    for i in range(n18):
        m = np.ones(n18, bool); m[i] = False
        gaps[i] = k18[m].mean() - (up18[m].sum() / um18[m].sum()) / (cp18[m].sum() / cm18[m].sum())
    R["k18_v2"]["leave_one_out"] = {
        "min": float(gaps.min()), "max": float(gaps.max()),
        "argmin": d18.loc[int(gaps.argmin()), ["sido", "sigungu"]].to_dict(),
        "argmax": d18.loc[int(gaps.argmax()), ["sido", "sigungu"]].to_dict(),
        "jackknife_se": float(np.sqrt((n18 - 1) / n18 * ((gaps - gaps.mean()) ** 2).sum())),
    }

    # 회귀 강건성 (18대)
    y18 = d18.logk.values; x18 = d18.park_share.values; lt18 = np.log(d18.total.values)
    b_ols = np.polyfit(x18, y18, 1)
    res_ols = y18 - np.polyval(b_ols, x18)
    se_ols = np.sqrt((res_ols @ res_ols / (n18 - 2)) / np.sum((x18 - x18.mean()) ** 2))
    b_hc3, se_hc3, t_hc3, p_hc3 = hc3_ols(np.column_stack([np.ones(n18), x18, lt18]), y18)
    b_x, se_x, t_x, p_x = hc3_ols(np.column_stack([np.ones(n18), x18]), y18)
    # 시도 고정효과(within)
    sido18 = d18.sido.values
    yw = within_transform(y18, sido18); xw = within_transform(x18, sido18); lw = within_transform(lt18, sido18)
    b_fe, se_fe, t_fe, p_fe = hc3_ols(np.column_stack([xw, lw]), yw)
    b_fe2, se_fe2, t_fe2, p_fe2 = hc3_ols(xw.reshape(-1, 1), yw)
    # 시도별 요약
    prov = []
    for s, x in d18.groupby("sido"):
        prov.append({"sido": s, "n": int(len(x)),
                     "mean_k": float(x.k_calc.mean()),
                     "pooled_k": float((x.u_park.sum() / x.u_moon.sum()) / (x.c_park.sum() / x.c_moon.sum())),
                     "park_share": float(x.park_share.mean())})
    prov = sorted(prov, key=lambda r: r["park_share"])
    pmean = np.array([r["mean_k"] for r in prov]); psh = np.array([r["park_share"] for r in prov])
    between = stats.pearsonr(pmean, psh)
    R["k18_v2"]["regression"] = {
        "ols_logk_on_share": {"slope": float(b_ols[0]), "se": float(se_ols),
                              "p": float(2 * stats.t.sf(abs(b_ols[0] / se_ols), n18 - 2)), "n": int(n18)},
        "hc3_share_only": {"slope": float(b_x[1]), "se": float(se_x[1]), "p": float(p_x[1])},
        "hc3_share_plus_log_total": {
            "share": {"coef": float(b_hc3[1]), "se": float(se_hc3[1]), "p": float(p_hc3[1])},
            "log_total": {"coef": float(b_hc3[2]), "se": float(se_hc3[2]), "p": float(p_hc3[2])}},
        "province_fe_share_only": {"slope": float(b_fe2[0]), "se": float(se_fe2[0]),
                                   "p": float(p_fe2[0]), "df": int(n18 - 17 - 1)},
        "province_fe_share_plus_log_total": {
            "share": {"coef": float(b_fe[0]), "se": float(se_fe[0]), "p": float(p_fe[0])},
            "log_total": {"coef": float(b_fe[1]), "se": float(se_fe[1]), "p": float(p_fe[1])}},
        "province_between": {"n_provinces": int(len(prov)),
                             "pearson_r": float(between.statistic), "p": float(between.pvalue),
                             "spearman_rho": float(stats.spearmanr(pmean, psh).statistic),
                             "spearman_p": float(stats.spearmanr(pmean, psh).pvalue)},
        "province_table": prov,
    }
    pd.DataFrame(prov).to_csv(os.path.join(OUTTAB, "t6_시도별_18대.csv"), index=False, encoding="utf-8-sig")

    # ---------- 19대 v2
    u = u19[~bad].copy()
    ku = u.k_mh.values
    pooled_u = (u["미분류_문재인"].sum() / u["미분류_홍준표"].sum()) / (u["분류_문재인"].sum() / u["분류_홍준표"].sum())
    mean_u = float(ku.mean()); med_u = float(np.median(ku))
    kg = g19.k_mh.dropna().values
    okg = np.isfinite(kg) & (kg > 0)
    gv = g19[okg].copy()
    pooled_g = (gv["미분류_문재인"].sum() / gv["미분류_홍준표"].sum()) / (gv["분류_문재인"].sum() / gv["분류_홍준표"].sum())
    mean_g = float(gv.k_mh.mean()); med_g = float(np.median(gv.k_mh))

    # 19대 단위 부트스트랩(2,000)
    B19 = 2000
    nu = len(u)
    iu = np.arange(nu)
    um_u = u["미분류_문재인"].values; uh_u = u["미분류_홍준표"].values
    cm_u = u["분류_문재인"].values; ch_u = u["분류_홍준표"].values
    bd_u = np.empty(B19); bm_u = np.empty(B19); bp_u = np.empty(B19)
    for b in range(B19):
        s = rng.choice(iu, size=nu, replace=True)
        pb = (um_u[s].sum() / uh_u[s].sum()) / (cm_u[s].sum() / ch_u[s].sum())
        mb = ku[s].mean()
        bm_u[b] = mb; bp_u[b] = pb; bd_u[b] = mb - pb
    # 19대 시군구 부트스트랩(5,000)
    ng = len(gv); ig = np.arange(ng)
    kgv = gv.k_mh.values; umg = gv["미분류_문재인"].values; uhg = gv["미분류_홍준표"].values
    cmg = gv["분류_문재인"].values; chg = gv["분류_홍준표"].values
    bg_mean = np.empty(B); bg_pool = np.empty(B); bd_g = np.empty(B)
    for b in range(B):
        s = rng.choice(ig, size=ng, replace=True)
        pb = (umg[s].sum() / uhg[s].sum()) / (cmg[s].sum() / chg[s].sum())
        bg_mean[b] = kgv[s].mean(); bg_pool[b] = pb; bd_g[b] = kgv[s].mean() - pb

    # 19대 정렬(보수 후보=홍준표 분자) 회귀
    y19 = np.log(1 / gv.k_mh.values)           # Hong / Moon (conservative in numerator)
    x19 = gv.hong_share.values
    b19 = np.polyfit(x19, y19, 1)
    r19 = y19 - np.polyval(b19, x19)
    se19 = np.sqrt((r19 @ r19 / (ng - 2)) / np.sum((x19 - x19.mean()) ** 2))
    p19 = float(2 * stats.t.sf(abs(b19[0] / se19), ng - 2))
    # 시도 고정효과(19대)
    sido19 = gv["시도"].values
    yw19 = within_transform(y19, sido19); xw19 = within_transform(x19, sido19)
    lw19 = within_transform(np.log(gv["계_계"].values), sido19)
    b_fe19, se_fe19, t_fe19, p_fe19 = hc3_ols(xw19.reshape(-1, 1), yw19)
    b_fe19b, se_fe19b, t_fe19b, p_fe19b = hc3_ols(np.column_stack([xw19, lw19]), yw19)
    # 결합 상호작용 검정
    X = np.column_stack([
        np.ones(n18 + ng), np.r_[x18, x19],
        np.r_[np.zeros(n18), np.ones(ng)],
        np.r_[x18, x19] * np.r_[np.zeros(n18), np.ones(ng)]])
    Y = np.r_[y18, y19]
    beta = np.linalg.lstsq(X, Y, rcond=None)[0]
    resid = Y - X @ beta
    s2 = resid @ resid / (len(Y) - 4)
    covb = s2 * np.linalg.inv(X.T @ X)
    seb = np.sqrt(np.diag(covb))
    tb = beta / seb
    pb = 2 * stats.t.sf(np.abs(tb), len(Y) - 4)

    # Haldane–Anscombe +0.5 민감도 (19대 13,949 전체)
    add = 0.5
    ka = ((um + add) / (uh + add)) / ((cm + add) / (ch + add))
    pooled_h = float((((um + add).sum() / (uh + add).sum())) / (((cm + add).sum() / (ch + add).sum())))
    R["k19_v2"] = {
        "units": {"n_all": int(len(u19)), "n_valid": int(nu), "n_dropped": int(bad.sum()),
                  "pooled": float(pooled_u), "pooled_all_13949": float(
                      (u19["미분류_문재인"].sum() / u19["미분류_홍준표"].sum())
                      / (u19["분류_문재인"].sum() / u19["분류_홍준표"].sum())),
                  "mean": mean_u, "median": med_u,
                  "mean_minus_pooled": float(mean_u - pooled_u),
                  "relative_gap": float(mean_u / pooled_u - 1),
                  "relative_gap_vs_all_basis": float(mean_u / ((u19["미분류_문재인"].sum() / u19["미분류_홍준표"].sum())
                      / (u19["분류_문재인"].sum() / u19["분류_홍준표"].sum())) - 1),
                  "bootstrap_reps": B19,
                  "mean_minus_pooled_ci95": ci(bd_u),
                  "share_le_0": float((bd_u <= 0).mean()),
                  "mean_ci95": ci(bm_u), "pooled_ci95": ci(bp_u)},
        "sigungu": {"n": int(ng), "pooled": float(pooled_g), "mean": mean_g, "median": med_g,
                    "mean_minus_pooled": float(mean_g - pooled_g),
                    "relative_gap": float(mean_g / pooled_g - 1),
                    "mean_ci95": ci(bg_mean), "pooled_ci95": ci(bg_pool),
                    "mean_minus_pooled_ci95": ci(bd_g),
                    "share_le_0": float((bd_g <= 0).mean())},
        "relative_gap_18_district": float(mean18 / pooled18 - 1),
        "aligned_regression": {
            "note": "18대와 같은 규칙(보수 후보/진보 후보)으로 19대 K를 뒤집어(log(1/K_mh)) 홍준표 득표율에 회귀",
            "slope": float(b19[0]), "se": float(se19), "p": p19,
            "t": float(b19[0] / se19), "n": int(ng),
            "spearman_aligned_rho": float(stats.spearmanr(1 / gv.k_mh.values, x19).statistic),
            "spearman_aligned_p": float(stats.spearmanr(1 / gv.k_mh.values, x19).pvalue),
            "spearman_v1_k_mh_rho": float(stats.spearmanr(gv.k_mh.values, x19).statistic),
        },
        "within_province": {
            "slope": float(b_fe19[0]), "se": float(se_fe19[0]), "p": float(p_fe19[0]),
            "df": int(ng - 17 - 1),
            "slope_size_control": float(b_fe19b[0]), "p_size_control": float(p_fe19b[0]),
        },
        "interaction_18_vs_19": {
            "slope_18": float(beta[1]), "slope_19": float(beta[1] + beta[3]),
            "diff_19_minus_18": float(beta[3]), "se": float(seb[3]),
            "t": float(tb[3]), "p": float(pb[3]), "n": int(len(Y)),
        },
        "zero_cell_sensitivity": {
            "haldane_add": add, "pooled": pooled_h, "mean": float(ka.mean()),
            "median": float(ka.median()),
            "pooled_delta": float(pooled_h - pooled_u),
            "mean_delta": float(ka.mean() - mean_u),
        },
        "sign_test_k_lt_1": {"k": int((ku < 1).sum()), "n": int(nu),
                             "p": float(stats.binomtest(int((ku < 1).sum()), nu, 0.5).pvalue)},
        "dispersion_by_size_v2": dispersion_corrected(u, "미분류_문재인"),
    }
    R["audit"]["v1_dispersion_vs_corrected"] = {
        "18_v1_range": [1.497, 4.920],
        "18_corrected_range": [round(min(x["ratio_corrected"] for x in R["k18_v2"]["dispersion_by_size_v2"]), 3),
                               round(max(x["ratio_corrected"] for x in R["k18_v2"]["dispersion_by_size_v2"]), 3)],
        "19_v1_first3": [1.147, 1.202, 1.151],
        "19_corrected_first3": [round(x["ratio_corrected"], 3) for x in R["k19_v2"]["dispersion_by_size_v2"][:3]],
        "19_corrected_range": [round(min(x["ratio_corrected"] for x in R["k19_v2"]["dispersion_by_size_v2"]), 3),
                               round(max(x["ratio_corrected"] for x in R["k19_v2"]["dispersion_by_size_v2"]), 3)],
        "note": "v1은 관측 SD를 예측 SE의 중앙값으로 나눴다(부적절). 기대분산의 제곱근(√mean σ²)과 비교해야 한다.",
    }

    # ---------- 표
    # t1 NEC 대조
    t1 = []
    for e, v in R["nec_official"]["elections"].items():
        t1.append({"선거": e, "NEC파일": v["nec_file"], "행수": v["rows_compared"],
                   "비교필드": v["fields_per_row"], "숫자셀": v["numeric_cells_compared"],
                   "불일치": v["mismatches"]})
    pd.DataFrame(t1).to_csv(os.path.join(OUTTAB, "t1_NEC공식_행단위대조.csv"), index=False, encoding="utf-8-sig")

    # t2 MOIS
    t2 = []
    for e in ("18", "19", "20", "21"):
        rec = R["mois_official"]["elections"][e]
        row = {"선거": e, "주민등록기준월": rec["month"],
               "주민등록인구": rec["resident_population"], "공식선거인수": rec["official_electors"],
               "선거인수비율": round(rec["electors_share_of_population"], 4)}
        dd = rec.get("district")
        if dd:
            row.update({"구단위_대조": dd["matched"], "선거인수<인구": dd["electors_lt_population"],
                        "비율_최소": round(dd["ratio_min"], 4), "비율_중앙": round(dd["ratio_median"], 4),
                        "비율_최대": round(dd["ratio_max"], 4), "피어슨r": round(dd["pearson_r"], 4)})
        t2.append(row)
    pd.DataFrame(t2).to_csv(os.path.join(OUTTAB, "t2_MOIS_주민등록_대조.csv"), index=False, encoding="utf-8-sig")

    # t3 18대 집계
    t3 = pd.DataFrame([{"통계량": "합산(pooled)", "K": pooled18},
                       {"통계량": "구 평균", "K": mean18},
                       {"통계량": "구 중앙값", "K": med18},
                       {"통계량": "고정효과(v1)", "K": fe18},
                       {"통계량": "랜덤효과(RE)", "K": re18["re_k"]},
                       {"통계량": "u_moon 가중평균", "K": wm_um},
                       {"통계량": "총투표수 가중평균", "K": wm_tot}])
    t3.to_csv(os.path.join(OUTTAB, "t3_18대_집계_v2.csv"), index=False, encoding="utf-8-sig")

    # t4 분해
    t4 = pd.DataFrame([{"항목": "평균−합산 차", "값": mean18 - pooled18,
                        "95%하": ci(b_diff)[0], "95%상": ci(b_diff)[1]},
                       {"항목": "가중 부분(평균−u가중평균)", "값": mean18 - wm_um,
                        "95%하": ci(b_A)[0], "95%상": ci(b_A)[1]},
                       {"항목": "비율 부분(u가중평균−합산)", "값": wm_um - pooled18,
                        "95%하": ci(b_Bc)[0], "95%상": ci(b_Bc)[1]}])
    t4.to_csv(os.path.join(OUTTAB, "t4_18대_집계분해.csv"), index=False, encoding="utf-8-sig")

    # t5 회귀
    reg = R["k18_v2"]["regression"]
    t5 = pd.DataFrame([
        {"모형": "OLS logK~share", "계수": reg["ols_logk_on_share"]["slope"], "SE": reg["ols_logk_on_share"]["se"], "p": reg["ols_logk_on_share"]["p"]},
        {"모형": "HC3 share+log(total) · share", "계수": reg["hc3_share_plus_log_total"]["share"]["coef"], "SE": reg["hc3_share_plus_log_total"]["share"]["se"], "p": reg["hc3_share_plus_log_total"]["share"]["p"]},
        {"모형": "HC3 share+log(total) · log(total)", "계수": reg["hc3_share_plus_log_total"]["log_total"]["coef"], "SE": reg["hc3_share_plus_log_total"]["log_total"]["se"], "p": reg["hc3_share_plus_log_total"]["log_total"]["p"]},
        {"모형": "시도 FE share (within)", "계수": reg["province_fe_share_only"]["slope"], "SE": reg["province_fe_share_only"]["se"], "p": reg["province_fe_share_only"]["p"]},
        {"모형": "19대 정렬 OLS log(1/K)~홍 share", "계수": R["k19_v2"]["aligned_regression"]["slope"], "SE": R["k19_v2"]["aligned_regression"]["se"], "p": R["k19_v2"]["aligned_regression"]["p"]},
        {"모형": "19대 시도 FE(within)", "계수": R["k19_v2"]["within_province"]["slope"], "SE": R["k19_v2"]["within_province"]["se"], "p": R["k19_v2"]["within_province"]["p"]},
    ])
    t5.to_csv(os.path.join(OUTTAB, "t5_회귀_강건성.csv"), index=False, encoding="utf-8-sig")

    pd.DataFrame(R["k18_v2"]["dispersion_by_size_v2"]).to_csv(
        os.path.join(OUTTAB, "t7_분산_보정_18대.csv"), index=False, encoding="utf-8-sig")
    pd.DataFrame(R["k19_v2"]["dispersion_by_size_v2"]).to_csv(
        os.path.join(OUTTAB, "t8_분산_보정_19대.csv"), index=False, encoding="utf-8-sig")

    # t9 19대 집계
    t9 = pd.DataFrame([
        {"단위": "19대 개표단위(유효 13,333)", "합산": pooled_u, "평균": mean_u, "중앙값": med_u,
         "평균−합산": mean_u - pooled_u, "상대차": mean_u / pooled_u - 1},
        {"단위": "19대 구·시군(250)", "합산": pooled_g, "평균": mean_g, "중앙값": med_g,
         "평균−합산": mean_g - pooled_g, "상대차": mean_g / pooled_g - 1},
        {"단위": "18대 구·시군(251)", "합산": pooled18, "평균": mean18, "중앙값": med18,
         "평균−합산": mean18 - pooled18, "상대차": mean18 / pooled18 - 1},
    ])
    t9.to_csv(os.path.join(OUTTAB, "t9_집계_비교_v2.csv"), index=False, encoding="utf-8-sig")

    # t10 시도별
    R["meta"]["tables"] = sorted(os.listdir(OUTTAB))
    with open(os.path.join(OUTDATA, "results_651.json"), "w", encoding="utf-8") as f:
        json.dump(R, f, ensure_ascii=False, indent=2, default=float)
    print("saved", os.path.join(OUTDATA, "results_651.json"))
    print(json.dumps({
        "nec": {k: {"rows": v["rows_compared"], "mism": v["mismatches"]} for k, v in R["nec_official"]["elections"].items()},
        "nec_total_rows": R["nec_official"]["total_rows_compared"],
        "mois": {k: round(v["electors_share_of_population"], 4) for k, v in R["mois_official"]["elections"].items()},
        "k18": {"pooled": pooled18, "mean": mean18, "median": med18, "re": re18["re_k"],
                "re_ci": re18["re_ci95_k"], "decomp": R["k18_v2"]["decomposition"],
                "within_slope": reg["province_fe_share_only"], "between": reg["province_between"]},
        "k19": {"units_gap": R["k19_v2"]["units"]["mean_minus_pooled"],
                "units_ci": R["k19_v2"]["units"]["mean_minus_pooled_ci95"],
                "g_gap": R["k19_v2"]["sigungu"]["mean_minus_pooled"],
                "g_ci": R["k19_v2"]["sigungu"]["mean_minus_pooled_ci95"],
                "within": R["k19_v2"]["within_province"], "inter": R["k19_v2"]["interaction_18_vs_19"]},
        "audit": R["audit"]["k19_dropped_breakdown"], "disp": R["audit"]["v1_dispersion_vs_corrected"],
    }, ensure_ascii=False, indent=1, default=float))
    return R


if __name__ == "__main__":
    main()
