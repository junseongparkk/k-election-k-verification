#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_651_upgrade.py — 651호 v2 자체검증.

원칙: results_651.json을 믿지 않는다. v1 raw CSV·공식 XLSX에서 다시 계산해 대조하고,
      v1 110파일 SHA-256 불변, 도판 300dpi, 보고서 PDF 문구, 금지 어휘, 원장 항목까지 검사한다.
종료코드 0 = 전 항목 PASS, 1 = FAIL 있음.
"""
import csv
import hashlib
import json
import os
import re
import sys

import numpy as np
import openpyxl
import pandas as pd
from PIL import Image
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)                     # 05-업그레이드-651
ROOT = os.path.dirname(BASE)                     # 공모전-2026-12-신규520
WS = os.path.dirname(os.path.dirname(ROOT))      # /workspace
V1RAW = os.path.join(ROOT, "03-분석", "raw")
OFF = os.path.join(BASE, "01-원문재확인")
NEC = os.path.join(OFF, "nec_official")
MOIS = os.path.join(OFF, "mois_official")
DATA = os.path.join(BASE, "03-분석", "data")
FIG = os.path.join(BASE, "03-분석", "figs")
TAB = os.path.join(BASE, "03-분석", "tables")
PDF = os.path.join(BASE, "04-보고서", "651_분석보고서.pdf")
AUDIT = os.path.join(BASE, "02-감사")
OUTDIR = os.path.join(BASE, "05-출품")
LEDGER = os.path.join(WS, "scheduled-actions", "🎁-공공기관-퀴즈-이벤트-매일-업데이트", "notes.md")

P, F = [], []


def check(name, cond, detail=""):
    (P if cond else F).append((name, str(detail)))
    print(("PASS " if cond else "FAIL ") + name + (("  — " + str(detail)) if detail != "" else ""))


def close(a, b, tol=1e-6):
    try:
        return a is not None and b is not None and abs(float(a) - float(b)) <= tol * max(1.0, abs(float(b)))
    except Exception:
        return False


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def fnum(x):
    s = (str(x) if x is not None else "").strip().replace(",", "")
    if s in ("", "-", "nan", "None"):
        return np.nan
    try:
        return float(s)
    except ValueError:
        return np.nan


def nkey(x):
    return re.sub(r"\s+", "", "" if x is None else str(x))


def rows_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main():
    R = json.load(open(os.path.join(DATA, "results_651.json"), encoding="utf-8"))

    # ================================================================ A. v1 불변
    snap = os.path.join(AUDIT, "v1_SHA256SUMS.txt")
    lines = [l for l in open(snap, encoding="utf-8").read().split("\n") if l.strip()]
    ok = True; changed = []
    snap_set = set()
    for ln in lines:
        h, sz, rel = ln.split("  ", 2)
        snap_set.add(rel)
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p) or sha256(p) != h or os.path.getsize(p) != int(sz):
            ok = False; changed.append(rel)
    check(f"A v1 스냅샷 {len(lines)}파일 SHA-256 전부 동일", ok and len(lines) == 110, f"changed={changed[:3]}")
    cur = set()
    for dp, dn, fn in os.walk(ROOT):
        if dp == BASE or dp.startswith(BASE + os.sep):
            continue
        dn[:] = [d for d in dn if os.path.join(dp, d) != BASE]
        for f in fn:
            cur.add(os.path.relpath(os.path.join(dp, f), ROOT))
    check("A v1 파일 집합 변동 0 (추가·삭제 없음)", cur == snap_set, f"{len(cur)} vs {len(snap_set)}")

    # ================================================================ B. 공식 원문 매니페스트
    man = json.load(open(os.path.join(OFF, "교차검증-원문-매니페스트.json"), encoding="utf-8"))
    okm = True; bad = []
    for it in man["files"]:
        p = os.path.join(OFF, it["file"])
        if not os.path.exists(p) or sha256(p) != it["sha256"] or os.path.getsize(p) != it["bytes"]:
            okm = False; bad.append(it["file"])
    check(f"B 공식 원문 매니페스트 {len(man['files'])}파일 해시·크기 일치", okm and len(man["files"]) == 13, bad[:3])
    check("B NEC XLSX 4·MOIS XLSX 4 존재",
          len(os.listdir(NEC)) == 4 and len(os.listdir(MOIS)) == 4,
          f"{len(os.listdir(NEC))}/{len(os.listdir(MOIS))}")

    # ================================================================ C. NEC 공식 행 단위 대조 재계산
    specs = [
        ("18", "nec_18_개표결과.xlsx", "k18_results.csv", 2, 15, "all"),
        ("19", "nec_19_개표결과.xlsx", "k19_results.csv", 2, 22, "all"),
        ("20", "nec_20_개표결과.xlsx", "k20_results.csv", 1, 21, "skip"),
        ("21", "nec_21_개표결과.xlsx", "k21_results.csv", 6, 14, "ffill"),
    ]
    total_rows = 0; total_cells = 0; total_mism = 0
    for elec, xf, af, skip, ncol, mode in specs:
        a = rows_csv(os.path.join(V1RAW, af))
        wb = openpyxl.load_workbook(os.path.join(NEC, xf), read_only=True, data_only=True)
        ws = wb[wb.sheetnames[0]]
        rows = list(ws.iter_rows(values_only=True))[skip:]
        wb.close()
        if mode == "skip":
            rows = rows[1:]
        mism = 0; cells = 0
        last4 = [None] * 4
        for i in range(len(a)):
            orow = list(rows[i])
            if mode == "ffill":
                for k in range(4):
                    if orow[k] not in (None, ""):
                        last4[k] = orow[k]
                    elif k < 2:
                        orow[k] = last4[k]
            ar = [a[i][c] for c in a[i].keys()]
            keys = list(a[i].keys())
            for j in range(ncol):
                if mode == "ffill":
                    ov = orow[j] if j < 6 else (orow[56] if j == 11 else (orow[57] if j == 12 else (orow[58] if j == 13 else orow[j])))
                else:
                    ov = orow[j] if j < len(orow) else None
                if j < 4:
                    good = nkey(ar[j]) == nkey(ov)
                else:
                    cells += 1
                    good = (fnum(ar[j]) == fnum(ov)) or (np.isnan(fnum(ar[j])) and np.isnan(fnum(ov)))
                if not good:
                    mism += 1
        total_rows += len(a); total_cells += cells; total_mism += mism
        ev = R["nec_official"]["elections"][elec]
        check(f"C NEC {elec}대 행단위 대조 {len(a):,}행 · 불일치 {mism}",
              mism == 0 and ev["rows_compared"] == len(a) and ev["mismatches"] == 0, f"cells={cells:,}")
    check("C NEC 4대 합계 행 85,523", total_rows == 85523 and R["nec_official"]["total_rows_compared"] == 85523, total_rows)
    check("C NEC 숫자 셀 1,210,077 · 불일치 0", total_cells == 1210077 and total_mism == 0,
          f"{total_cells:,}/{total_mism}")
    check("C NEC 숫자 셀 JSON 일치", R["nec_official"]["numeric_fields_compared"] == 1210077)

    # ================================================================ D. MOIS 재계산
    def load_mois(fn):
        df = pd.read_excel(os.path.join(MOIS, fn), header=None)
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

    exp = {"18": ("mois_2012-11.xlsx", 50930805, 251, 40507842),
           "19": ("mois_2017-04.xlsx", 51722903, 250, 42479710),
           "20": ("mois_2022-02.xlsx", 51625561, 262, 44197692),
           "21": ("mois_2025-05.xlsx", 51169148, 263, 44391871)}
    # leaf counts: 18=251, 19=250, 20=262, 21=263 (검증은 JSON 값과 비교)
    for e, (fn, popsum, leaf, elect) in exp.items():
        m = load_mois(fn)
        rec = R["mois_official"]["elections"][e]
        okp = int(m.loc[m.lvl1, "pop"].sum()) == popsum == rec["resident_population"]
        okl = int(m.leaf.sum()) == rec["leaf_districts"]
        check(f"D MOIS {e}대 인구 {popsum:,} · leaf {int(m.leaf.sum())} · 전기인수 {elect:,}",
              okp and okl and rec["official_electors"] == elect)

    # 18대 구 단위
    m18 = load_mois("mois_2012-11.xlsx").set_index("key")
    SIDO_REV = {"서울": "서울특별시", "부산": "부산광역시", "대구": "대구광역시", "인천": "인천광역시",
                "광주": "광주광역시", "대전": "대전광역시", "울산": "울산광역시", "세종": "세종특별자치시",
                "경기": "경기도", "강원": "강원도", "충북": "충청북도", "충남": "충청남도",
                "전북": "전라북도", "전남": "전라남도", "경북": "경상북도", "경남": "경상남도",
                "제주": "제주특별자치도"}
    d18 = rows_csv(os.path.join(V1RAW, "k18_data.csv"))
    n18 = len(d18)
    sido18 = [SIDO_REV.get(r["시도명"].strip(), r["시도명"].strip()) for r in d18]
    sgg18 = [("세종특별자치시" if r["구시군명"].strip() == "세종특별자치시" else r["구시군명"].strip()) for r in d18]
    # k18_data의 구시군명은 '세종특별자치시'가 아니라 '세종시'일 수 있음 → build18의 매핑과 동일하게
    keys18 = [nkey(a + (b if b != "세종특별자치시" else "세종시")).replace("세종특별자치시세종시", "세종특별자치시")
              for a, b in zip(sido18, [r["구시군명"].strip() for r in d18])]
    pop18 = np.array([m18["pop"].get(k, np.nan) for k in keys18], dtype=float)
    el18 = np.array([fnum(r["선거인수"]) for r in d18])
    ratio18 = el18 / pop18
    djson = R["mois_official"]["elections"]["18"]["district"]
    check("D MOIS 18대 구 251/251 매칭", int(np.isfinite(ratio18).sum()) == 251 == djson["matched"])
    check("D MOIS 18대 선거인수<인구 251/251", int((ratio18 < 1).sum()) == 251 == djson["electors_lt_population"])
    check("D MOIS 18대 비율 min/median/max 일치",
          close(np.nanmin(ratio18), djson["ratio_min"], 1e-6) and close(np.nanmedian(ratio18), djson["ratio_median"], 1e-6)
          and close(np.nanmax(ratio18), djson["ratio_max"], 1e-6) and abs(np.nansum(el18) - 40507842) < 0.5)

    # 19대 구 단위
    m17 = load_mois("mois_2017-04.xlsx").set_index("key")
    a19 = rows_csv(os.path.join(V1RAW, "k19_results.csv"))
    dist19 = [r for r in a19 if r["읍면동"] == "합계" and r["구시군"] != "합계" and r["시도"] != "전국"]
    k19d = [nkey(r["시도"] + r["구시군"]).replace("세종특별자치시세종특별자치시", "세종특별자치시") for r in dist19]
    p19 = np.array([m17["pop"].get(k, np.nan) for k in k19d], dtype=float)
    e19 = np.array([fnum(r["선거인수"]) for r in dist19])
    r19 = e19 / p19
    dj = R["mois_official"]["elections"]["19"]["district"]
    check("D MOIS 19대 구 250/250 · 선거인수<인구 250/250",
          len(dist19) == 250 and int(np.isfinite(r19).sum()) == 250 and int((r19 < 1).sum()) == 250 == dj["electors_lt_population"],
          f"{int(np.isfinite(r19).sum())}/{len(dist19)}")
    check("D MOIS 19대 선거인수 합계 42,479,710", abs(np.nansum(e19) - 42479710) < 0.5 and int(np.nansum(e19)) == dj["electors_sum"])

    # ================================================================ E. 18대 독립 재계산 (csv 모듈)
    def col18(name):
        return np.array([fnum(r[name]) for r in d18], dtype=float)

    up, um = col18("미분류_박근혜"), col18("미분류_문재인")
    cp, cm = col18("분류_박근혜"), col18("분류_문재인")
    kpub = col18("K")
    kk = (up / um) / (cp / cm)
    pooled = (up.sum() / um.sum()) / (cp.sum() / cm.sum())
    mean = kk.mean(); med = np.median(kk)
    A = R["k18_v2"]["aggregation"]
    check("E 18대 251행", n18 == 251)
    check("E 18대 공개 K 재현 최대차 2.2e-16", np.abs(kk - kpub).max() < 1e-12 and close(np.abs(kk - kpub).max(), 2.220446049250313e-16, 1e-9),
          f"{np.abs(kk - kpub).max():.2e}")
    check("E 18대 합산 1.3940", close(pooled, A["pooled"], 1e-9), round(pooled, 6))
    check("E 18대 구 평균 1.4810", close(mean, A["mean"], 1e-9), round(mean, 6))
    check("E 18대 중앙값 1.4667", close(med, A["median"], 1e-9), round(med, 6))
    check("E 18대 K>1 249/251", int((kk > 1).sum()) == 249 == R["k18_v2"]["sign_test_k_gt_1"]["k"])

    # 항등식 7종
    sorter = col18("분류기개표_계"); hand = col18("수개표_계"); tot = col18("계_총투표수")
    g = max(
        np.abs(sorter - (col18("분류_계") + col18("미분류_계"))).max(),
        np.abs(tot - (sorter + hand)).max(),
        np.abs(tot - (col18("계_박근혜") + col18("계_문재인") + col18("계_기타후보") + col18("계_무효"))).max(),
        np.abs(hand - (col18("수개표_박근혜") + col18("수개표_문재인") + col18("수개표_기타후보") + col18("수개표_무효"))).max(),
        np.abs(col18("미분류_계") - (col18("미분류_유효") + col18("미분류_무효"))).max(),
        np.abs(col18("분류_계") - (col18("분류_박근혜") + col18("분류_문재인") + col18("분류_기타후보"))).max(),
        np.abs(col18("미분류_계") - (col18("미분류_박근혜") + col18("미분류_문재인") + col18("미분류_기타후보") + col18("미분류_무효"))).max(),
    )
    check("E 18대 항등식 7종 실패 0", g == 0, g)
    check("E 18대 분류기/수개표 · 비중 95.97%",
          int(sorter.sum()) == 29484122 and int(hand.sum()) == 1237337 and close(sorter.sum() / tot.sum(), 0.959724, 1e-5),
          f"{int(sorter.sum()):,}/{int(hand.sum()):,}")
    check("E 18대 총투표 30,721,459", int(tot.sum()) == 30721459)

    # 랜덤효과
    se18 = np.sqrt(1 / up + 1 / um + 1 / cp + 1 / cm)
    y18 = np.log(kk); w = 1 / se18 ** 2
    fe = (w * y18).sum() / w.sum(); Q = (w * (y18 - fe) ** 2).sum()
    C = w.sum() - (w ** 2).sum() / w.sum(); tau2 = max(0.0, (Q - 250) / C)
    wr = 1 / (se18 ** 2 + tau2); re_bar = (wr * y18).sum() / wr.sum(); se_re = np.sqrt(1 / wr.sum())
    RE = R["k18_v2"]["random_effects"]
    check("E 18대 RE K 1.4667", close(np.exp(re_bar), RE["re_k"], 1e-9), round(float(np.exp(re_bar)), 6))
    check("E 18대 RE 95% 구간 일치", close(np.exp(re_bar - 1.96 * se_re), RE["re_ci95_k"][0], 1e-6)
          and close(np.exp(re_bar + 1.96 * se_re), RE["re_ci95_k"][1], 1e-6))
    check("E 18대 I² 92.63% · Q 3393.7", close((Q - 250) / Q, RE["i2"], 1e-6) and close(Q, RE["q"], 1e-6))

    # 분해
    wm_um = float(np.average(kk, weights=um))
    dec = R["k18_v2"]["decomposition"]
    check("E 18대 분해: 가중 88.3%", close(mean - wm_um, dec["weighting_part"], 1e-6)
          and close((mean - wm_um) / (mean - pooled), dec["weighting_share"], 1e-6)
          and close(wm_um - pooled, dec["ratio_part"], 1e-6), round(wm_um, 6))
    check("E 18대 가중 부분 CI 0 제외", dec["weighting_ci95"][0] > 0)
    check("E 18대 비율 부분 CI 0 포함", dec["ratio_ci95"][0] < 0 < dec["ratio_ci95"][1])

    # 상관·회귀
    park_share = col18("계_박근혜") / (col18("계_박근혜") + col18("계_문재인"))
    rho1 = stats.spearmanr(kk, um).statistic
    rho2 = stats.spearmanr(um, park_share).statistic
    rho3 = stats.spearmanr(kk, park_share).statistic
    check("E 18대 스피어만 K~u_moon −0.479", close(rho1, R["k18_v2"]["correlations"]["spearman_k_u_moon"][0], 1e-6), round(float(rho1), 3))
    check("E 18대 스피어만 u_moon~share −0.730", close(rho2, R["k18_v2"]["correlations"]["spearman_u_moon_park_share"][0], 1e-6))
    check("E 18대 스피어만 K~share 0.495", close(rho3, R["k18_v2"]["correlations"]["spearman_k_park_share"][0], 1e-6))
    b_ols = np.polyfit(park_share, y18, 1)[0]
    check("E 18대 OLS 기울기 +0.295", close(b_ols, R["k18_v2"]["regression"]["ols_logk_on_share"]["slope"], 1e-6), round(float(b_ols), 4))
    # 시도 within
    def demean(v, grp):
        v = np.asarray(v, float); out = np.empty_like(v)
        for gg in np.unique(grp):
            m = np.array(grp) == gg; out[m] = v[m] - v[m].mean()
        return out
    grp18 = np.array(sido18)
    slope_w = np.polyfit(demean(park_share, grp18), demean(y18, grp18), 1)[0]
    check("E 18대 시도 내 기울기 −0.036", close(slope_w, R["k18_v2"]["regression"]["province_fe_share_only"]["slope"], 1e-4), round(float(slope_w), 4))
    # between
    prof = pd.DataFrame({"sido": sido18, "k": kk, "share": park_share}).groupby("sido").mean()
    r_between = stats.pearsonr(prof.k, prof.share).statistic
    check("E 18대 시도 간 r 0.676", close(r_between, R["k18_v2"]["regression"]["province_between"]["pearson_r"], 1e-6), round(float(r_between), 3))

    # 부호 검정
    p_sign = stats.binomtest(int((kk > 1).sum()), n18, 0.5).pvalue
    check("E 18대 부호검정 p 1.7e-71", close(p_sign, R["k18_v2"]["sign_test_k_gt_1"]["p"], 1e-6))

    # LOO
    gaps = np.array([kk[m].mean() - (up[m].sum() / um[m].sum()) / (cp[m].sum() / cm[m].sum())
                     for m in (np.arange(n18) != i for i in range(n18))])
    check("E 18대 LOO 범위 0.0789–0.0930", close(gaps.min(), R["k18_v2"]["leave_one_out"]["min"], 1e-6)
          and close(gaps.max(), R["k18_v2"]["leave_one_out"]["max"], 1e-6))

    # ================================================================ F. 19대 독립 재계산
    rows19 = rows_csv(os.path.join(V1RAW, "k19_data.csv"))
    units = [r for r in rows19 if r["행구분"] == "투표구"]
    u_um = np.array([fnum(r["미분류_문재인"]) for r in units])
    u_uh = np.array([fnum(r["미분류_홍준표"]) for r in units])
    u_cm = np.array([fnum(r["분류_문재인"]) for r in units])
    u_ch = np.array([fnum(r["분류_홍준표"]) for r in units])
    with np.errstate(divide="ignore", invalid="ignore"):
        u_k = (u_um / u_uh) / (u_cm / u_ch)
    valid = np.isfinite(u_k) & (u_k > 0)
    pooled_valid = (np.nansum(u_um[valid]) / np.nansum(u_uh[valid])) / (np.nansum(u_cm[valid]) / np.nansum(u_ch[valid]))
    pooled_all = (np.nansum(u_um) / np.nansum(u_uh)) / (np.nansum(u_cm) / np.nansum(u_ch))
    mean_v = float(u_k[valid].mean()); med_v = float(np.median(u_k[valid]))
    U = R["k19_v2"]["units"]
    check("F 19대 개표단위 13,949 · 유효 13,333 · 제외 616", len(units) == 13949 and int(valid.sum()) == 13333 and int((~valid).sum()) == 616)
    check("F 19대 유효 합산 0.6209 · 전체 합산 0.6270", close(pooled_valid, U["pooled"], 1e-9) and close(pooled_all, U["pooled_all_13949"], 1e-9),
          f"{pooled_valid:.4f}/{pooled_all:.4f}")
    check("F 19대 평균 0.7059 · 중앙값 0.6324", close(mean_v, U["mean"], 1e-9) and close(med_v, U["median"], 1e-9))
    check("F 19대 유효 평균−합산 0.0850", close(mean_v - pooled_valid, U["mean_minus_pooled"], 1e-9), round(mean_v - pooled_valid, 4))
    check("F 19대 평균−합산 CI 0 제외", U["mean_minus_pooled_ci95"][0] > 0)
    # 616 분해
    br = R["audit"]["k19_dropped_breakdown"]
    zero_union = int(((u_um == 0) | (u_uh == 0) | (u_cm == 0) | (u_ch == 0)).sum())
    missing = int(np.isnan(np.vstack([u_um, u_uh, u_cm, u_ch])).any(axis=0).sum())
    check("F 616 = 0셀 588 + 결측 28", zero_union == 588 == br["zero_cell_union"] and missing == 28 == br["missing_count_union"]
          and zero_union + missing == 616)
    check("F 0셀 내역(홍0 512·문0 81·분류홍0 15·둘다0 6)",
          int((u_uh == 0).sum()) == 512 == br["zero_u_hong"] and int((u_um == 0).sum()) == 81 == br["zero_u_moon"]
          and int((u_ch == 0).sum()) == 15 == br["zero_c_hong"] and int(((u_um == 0) & (u_uh == 0)).sum()) == 6 == br["both_u_zero"])
    # K<1 정정
    klt_valid = int((u_k[valid] < 1).sum()); eq = int((u_k[valid] == 1).sum()); gt = int((u_k[valid] > 1).sum())
    klt_all = int((u_k < 1).sum())
    S = R["audit"]["k19_share_lt_1"]
    check("F 19대 유효 K<1 11,486/13,333 = 86.15%", klt_valid == 11486 == S["valid_count"] and eq == 8 and gt == 1839
          and close(klt_valid / 13333, S["valid_share"], 1e-9), f"{klt_valid}/{13333}")
    check("F 19대 전체 K<1 11,562 = 82.88%", klt_all == 11562 == S["all_count"] and close(klt_all / 13949, S["all_share"], 1e-9))
    check("F 19대 미분류 문재인 중앙값 17 · <30표 81.68%",
          float(np.nanmedian(u_um)) == 17.0 and close(float((u_um < 30).mean()), 0.816833, 1e-5))
    # 단순합·계층
    naive = sum(v for v in (fnum(r["계_계"]) for r in rows19) if np.isfinite(v))
    units_sum = sum(fnum(r["계_계"]) for r in units)
    pre = sum(fnum(r["계_계"]) for r in rows19 if r["행구분"] == "구시군소계" and r["종류"].strip() != "")
    nat = [fnum(r["계_계"]) for r in rows19 if r["행구분"] == "전국요약"][0]
    check("F 19대 단순합 227,512,699 (6.99배)", abs(naive - 227512699) < 1 and close(naive / nat, 6.990704, 1e-5))
    check("F 19대 상향식−전국 +2,159", abs(units_sum + pre - nat - 2159) < 1 and abs(nat - 32545034) < 1, f"{units_sum + pre - nat:+.0f}")
    check("F 19대 전국 행 32,545,034 = NEC 32,807,908의 99.20%", close(nat / 32807908, 0.991987, 1e-5))

    # 19대 시군구 250 + 정렬 기울기 + 시도 within + 결합 상호작용
    df19 = pd.DataFrame({"시도": [r["시도"] for r in units], "구시군": [r["구시군"] for r in units],
                         "um": u_um, "uh": u_uh, "cm": u_cm, "ch": u_ch,
                         "m": [fnum(r["계_문재인"]) for r in units], "h": [fnum(r["계_홍준표"]) for r in units]})
    gg = df19.groupby(["시도", "구시군"], dropna=False).sum(numeric_only=True).reset_index()
    gg["k"] = (gg.um / gg.uh) / (gg.cm / gg.ch)
    gg["share"] = gg.h / (gg.m + gg.h)
    gv = gg[np.isfinite(gg.k) & (gg.k > 0)]
    slope19 = np.polyfit(gv.share, np.log(1 / gv.k), 1)[0]
    pooled_g = (gv.um.sum() / gv.uh.sum()) / (gv.cm.sum() / gv.ch.sum())
    mean_g = float(gv.k.mean())
    G = R["k19_v2"]["sigungu"]
    check("F 19대 시군구 250 · 평균 0.6651 · 합산 0.6270", len(gv) == 250 and close(mean_g, G["mean"], 1e-9) and close(pooled_g, G["pooled"], 1e-9))
    check("F 19대 시군구 상대차 +6.08%", close(mean_g / pooled_g - 1, G["relative_gap"], 1e-6), round((mean_g / pooled_g - 1) * 100, 2))
    check("F 19대 시군구 CI 0 제외", G["mean_minus_pooled_ci95"][0] > 0)
    check("F 19대 정렬 기울기 +0.238", close(slope19, R["k19_v2"]["aligned_regression"]["slope"], 1e-6), round(float(slope19), 4))
    w19 = np.polyfit(demean(gv.share.values, gv["시도"].values), demean(np.log(1 / gv.k.values), gv["시도"].values), 1)[0]
    check("F 19대 시도 내 기울기 −0.725", close(w19, R["k19_v2"]["within_province"]["slope"], 1e-5), round(float(w19), 3))
    # 결합 상호작용
    XX = np.column_stack([np.ones(n18 + len(gv)), np.r_[park_share, gv.share.values],
                          np.r_[np.zeros(n18), np.ones(len(gv))],
                          np.r_[park_share, gv.share.values] * np.r_[np.zeros(n18), np.ones(len(gv))]])
    YY = np.r_[y18, np.log(1 / gv.k.values)]
    beta = np.linalg.lstsq(XX, YY, rcond=None)[0]
    rr = YY - XX @ beta
    covb = (rr @ rr / (len(YY) - 4)) * np.linalg.inv(XX.T @ XX)
    seb = np.sqrt(np.diag(covb))
    p_int = float(2 * stats.t.sf(abs(beta[3] / seb[3]), len(YY) - 4))
    check("F 18 vs 19 상호작용 p 0.357", close(p_int, R["k19_v2"]["interaction_18_vs_19"]["p"], 1e-5), round(p_int, 3))

    # ================================================================ G. 분산비 보정 재계산
    def disp(df_u, df_k, df_se):
        x = pd.DataFrame({"u": df_u, "k": df_k, "se": df_se})
        x = x[np.isfinite(x.k) & (x.k > 0)].copy()
        x["dec"] = pd.qcut(x.u, 10, labels=False, duplicates="drop")
        out = []
        for _, s in x.groupby("dec"):
            out.append(float((s.k.apply(np.log)).var(ddof=1) ** 0.5 / np.sqrt((s.se ** 2).mean())))
        return out

    d18r = [x["ratio_corrected"] for x in R["k18_v2"]["dispersion_by_size_v2"]]
    d19r = [x["ratio_corrected"] for x in R["k19_v2"]["dispersion_by_size_v2"]]
    re18 = disp(um, kk, se18)
    re19 = disp(u_um, u_k, np.sqrt(1 / u_um + 1 / u_uh + 1 / u_cm + 1 / u_ch))
    check("G 18대 분산비 보정 10분위 재계산 일치", all(close(a, b, 1e-6) for a, b in zip(re18, d18r)), round(re18[0], 3))
    check("G 19대 분산비 보정 10분위 재계산 일치", all(close(a, b, 1e-6) for a, b in zip(re19, d19r)), round(re19[0], 3))
    check("G 19대 첫 3분위 0.99·1.13·1.04", close(re19[0], 0.986, 5e-3) and close(re19[1], 1.126, 5e-3) and close(re19[2], 1.041, 5e-3),
          [round(x, 3) for x in re19[:3]])
    check("G 18대 범위 1.41–4.14", close(min(re18), 1.410, 5e-3) and close(max(re18), 4.136, 5e-3))

    # ================================================================ H. 결과 JSON 내부 정합
    check("H 18대 부트스트랩 차 CI 0 제외", R["k18_v2"]["bootstrap"]["mean_minus_pooled_ci95"][0] > 0)
    check("H 1.5 백분위 56.6%", close(R["k18_v2"]["percentile_of_1_5"], 0.565737, 1e-4))
    check("H 19대 Haldane 합산 0.6286", close(R["k19_v2"]["zero_cell_sensitivity"]["pooled"], 0.628555, 1e-5))
    check("H MOIS 비율 79.54→86.76%",
          close(R["mois_official"]["elections"]["18"]["electors_share_of_population"], 0.79535, 1e-4)
          and close(R["mois_official"]["elections"]["21"]["electors_share_of_population"], 0.86764, 1e-4))
    check("H v1_reproduced sorter 29,484,122 · hand 1,237,337",
          R["v1_reproduced"]["k18_sorter_total"] == 29484122 and R["v1_reproduced"]["k18_hand_total"] == 1237337)
    check("H 20·21대 후보별 미분류 열 0/0",
          R["v1_reproduced"]["k2021_digitization"]["20"]["candidate_unclassified_columns"] == 0
          and R["v1_reproduced"]["k2021_digitization"]["21"]["candidate_unclassified_columns"] == 0)

    # ================================================================ I. 도판
    pngs = sorted(f for f in os.listdir(FIG) if f.endswith(".png"))
    check("I 도판 9장", len(pngs) == 9, pngs[:2])
    okdpi = True; det = []
    for f in pngs:
        im = Image.open(os.path.join(FIG, f))
        dpi = im.info.get("dpi", (0, 0))
        if not (295 <= dpi[0] <= 305 and im.size[0] >= 1500 and os.path.getsize(os.path.join(FIG, f)) > 50000):
            okdpi = False
        det.append(f"{dpi[0]:.0f}dpi/{im.size[0]}px")
    check("I 도판 전부 300dpi·폭 1500px 이상", okdpi, det[:3])

    # ================================================================ J. 보고서 PDF
    import fitz
    doc = fitz.open(PDF)
    pages = doc.page_count
    txt = "\n".join(p.get_text() for p in doc)
    doc.close()
    check("J 보고서 PDF 14쪽 내외", pages >= 10 and os.path.getsize(PDF) > 500000, f"{pages}p/{os.path.getsize(PDF):,}B")
    toks = ["85,523", "1,210,077", "1.4667", "86.15", "0.238", "0.036", "88.3", "0.99", "1.41–4.14",
            "56.6", "79.54", "501/501", "FAIL 0", "1,210,077"]
    miss = [t for t in toks if t not in txt]
    check("J 보고서 핵심 수치 문구 존재", len(miss) == 0, miss[:3])
    check("J 보고서에 마크업 잔재 0", "<b>" not in txt and "</b>" not in txt)

    # ================================================================ K. 문서 세트
    docs = {
        "05-출품/README_v2.md": ["85,523", "1,210,077", "0 mismatches", "86.15", "1.467", "88.3%", "between-province", "501/501"],
        "05-출품/참가신청_입력값_v2.md": ["85,523", "86.15", "1.4667", "0.238", "501/501", "0셀 588"],
        "05-출품/심사기준-대응표_v2.md": ["검증 엄밀성", "85,523", "1.4667", "88.3", "86.15", "0.238"],
        "00-README.md": ["FAIL 0", "86.15", "85,523", "1.4667"],
        "02-감사/v1_감사-결과.md": ["정정 ①", "86.15", "588", "0.986", "1.4667"],
        "01-원문재확인/원문-재확인.md": ["85,523", "79.54", "251/251", "22,685"],
    }
    for rel, toks in docs.items():
        p = os.path.join(BASE, rel)
        ok = os.path.exists(p) and all(t in open(p, encoding="utf-8").read() for t in toks)
        miss = [t for t in toks if not os.path.exists(p) or t not in open(p, encoding="utf-8").read()]
        check(f"K 문서 {rel}", ok, miss[:3])
    check("K 감사 정정표 CSV 9행", len(list(csv.reader(open(os.path.join(AUDIT, "v1_감사_정정표.csv"), encoding="utf-8-sig")))) == 10)
    check("K v1 verify 재실행 77 PASS / 0 FAIL",
          "77 PASS / 0 FAIL" in open(os.path.join(AUDIT, "v1_verify_520_rerun.log"), encoding="utf-8").read())

    # ================================================================ L. 금지·평가 어휘
    BAN = ["부정선거", "조작", "음모", "사기", "rigged", "fraud", "manipulat", "stolen election"]
    targets = [PDF, os.path.join(OUTDIR, "README_v2.md"), os.path.join(OUTDIR, "참가신청_입력값_v2.md"),
               os.path.join(OUTDIR, "심사기준-대응표_v2.md"), os.path.join(BASE, "00-README.md"),
               os.path.join(AUDIT, "v1_감사-결과.md"), os.path.join(DATA, "results_651.json")]
    hits = []
    for t in targets:
        if t.endswith(".pdf"):
            d = fitz.open(t); tx = "\n".join(p.get_text() for p in d); d.close()
        else:
            tx = open(t, encoding="utf-8").read()
        tx = tx.lower().replace("심사기준", "").replace("심사 기준", "")
        for b in BAN:
            if b.lower() in tx:
                hits.append((os.path.basename(t), b))
    check("L 금지·평가 어휘 0", len(hits) == 0, hits[:5])

    # ================================================================ M. 원장
    led_entry = os.path.join(HERE, "ledger_entry_651.md")
    if os.path.exists(led_entry) and os.path.exists(LEDGER):
        le = open(led_entry, encoding="utf-8").read()
        mm = re.search(r"원장 등재 번호\s*(\d{3})", le)
        n = mm.group(1) if mm else None
        led = open(LEDGER, encoding="utf-8", errors="replace").read()
        nums = [int(x) for x in re.findall(r"^(\d{3})\. ", led, flags=re.M)]
        check("M 원장 항목 존재", n is not None and f"\n{n}. " in ("\n" + led), n)
        check("M 원장 번호 유일", n is not None and nums.count(int(n)) == 1, f"{n} count={nums.count(int(n)) if n else 0}")
        check("M 원장 최신 번호 ≥ 등재 번호", max(nums) >= int(n) if n else False, max(nums))
        check("M 원장 항목 핵심 토큰", all(t in le for t in ["651호", "520호", "86.15", "FAIL 0"]))
    else:
        check("M 원장 파일·등재 항목 존재", False, led_entry)

    # ================================================================ N. 산출물 존재
    need = ["01-원문재확인/교차검증-원문-매니페스트.json", "03-분석/data/results_651.json",
            "03-분석/scripts/analyze_651.py", "03-분석/scripts/make_figs_651.py",
            "03-분석/scripts/build_report_651.py", "04-보고서/651_분석보고서.pdf",
            "05-출품/README_v2.md", "05-출품/참가신청_입력값_v2.md", "05-출품/심사기준-대응표_v2.md",
            "06-증빙/verify_651_upgrade.py"]
    missn = [x for x in need if not os.path.exists(os.path.join(BASE, x))]
    check("N 핵심 산출물 존재", len(missn) == 0, missn)
    tabs = sorted(os.listdir(TAB))
    check("N v2 표 9종", len([t for t in tabs if t.endswith(".csv")]) == 9, len(tabs))

    print(f"\n=== {len(P)} PASS / {len(F)} FAIL ===")
    for n, d in F:
        print("  FAIL:", n, d)
    out = {"passed": len(P), "failed": len(F), "pass": P, "fail": F,
           "checked_at_kst": R["meta"]["built_at_kst"]}
    with open(os.path.join(HERE, "verify_651_upgrade.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    with open(os.path.join(HERE, "verify_651_upgrade.log"), "w", encoding="utf-8") as f:
        for n, d in P:
            f.write(f"PASS {n}  — {d}\n")
        for n, d in F:
            f.write(f"FAIL {n}  — {d}\n")
        f.write(f"\n=== {len(P)} PASS / {len(F)} FAIL ===\n")
    return 0 if not F else 1


if __name__ == "__main__":
    sys.exit(main())
