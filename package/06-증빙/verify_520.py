#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_520.py — 원자료에서 다시 계산해 산출물 전체를 대조한다.

원칙: JSON을 믿지 않는다. raw/*.csv 를 csv 모듈로 직접 읽어 다시 계산하고,
      그 값이 results_520.json·대시보드·문서에 있는 값과 같은지 본다.
종료코드 0 = 전 항목 PASS · 1 = FAIL 있음.
"""
import csv
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def _first(*cands):
    for c in cands:
        if os.path.exists(c):
            return c
    return cands[0]


# 두 배치를 모두 지원한다: 작업 폴더(03-분석/·03-출품/)와 공개 저장소(analysis/·dashboard/).
ROOT = os.path.dirname(HERE)
BASE = _first(os.path.join(ROOT, "03-분석"), os.path.dirname(HERE))
RAW = _first(os.path.join(BASE, "raw"), os.path.join(HERE, "raw"))
DATA = _first(os.path.join(BASE, "data"), os.path.join(ROOT, "data"))
FIGD = _first(os.path.join(BASE, "figs"), os.path.join(ROOT, "figures"))
DASH = _first(os.path.join(ROOT, "03-출품", "dashboard", "index.html"),
              os.path.join(ROOT, "dashboard", "index.html"))
REPO = _first(os.path.join(ROOT, "03-출품", "repo"), ROOT)
ENTRY = _first(os.path.join(ROOT, "03-출품", "참가신청_입력값.md"), os.path.join(ROOT, "entry", "SUBMISSION.md"))
LEDGER = os.path.join(os.path.dirname(os.path.dirname(ROOT)), "scheduled-actions",
                      "🎁-공공기관-퀴즈-이벤트-매일-업데이트", "notes.md")

P, F = [], []


def check(name, cond, detail=""):
    (P if cond else F).append((name, detail))
    print(("PASS " if cond else "FAIL ") + name + (("  — " + str(detail)) if detail else ""))


def rows(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def num(x):
    x = (x or "").strip()
    if x in ("", "nan", "None"):
        return None
    try:
        return float(x.replace(",", ""))
    except ValueError:
        return None


def close(a, b, tol=1e-6):
    return a is not None and b is not None and abs(a - b) <= tol * max(1.0, abs(b))


def main():
    R = json.load(open(os.path.join(DATA, "results_520.json"), encoding="utf-8"))

    # ---------- A. 원자료
    man = json.load(open(os.path.join(RAW, "manifest_fetch.json"), encoding="utf-8"))
    import hashlib
    for s in man["sources"]:
        p = os.path.join(RAW, s["file"])
        h = hashlib.sha256(open(p, "rb").read()).hexdigest()
        check(f"A 원자료 해시 {s['file']}", h == s["sha256"] and os.path.getsize(p) == s["bytes"])

    # ---------- B1. 18대 독립 재계산 (csv 모듈)
    d18 = rows(os.path.join(RAW, "k18_data.csv"))
    r18 = rows(os.path.join(RAW, "k18_results.csv"))
    check("B 18대 구·시·군 251행", len(d18) == 251, len(d18))

    up = sum(num(r["미분류_박근혜"]) for r in d18)
    um = sum(num(r["미분류_문재인"]) for r in d18)
    cp = sum(num(r["분류_박근혜"]) for r in d18)
    cm = sum(num(r["분류_문재인"]) for r in d18)
    pooled = (up / um) / (cp / cm)
    check("B 18대 합산 K = 1.3940", close(pooled, R["k18_aggregation"]["pooled"], 1e-9),
          round(pooled, 6))

    ks, diffs = [], []
    for r in d18:
        a, b, c, d = num(r["미분류_박근혜"]), num(r["미분류_문재인"]), num(r["분류_박근혜"]), num(r["분류_문재인"])
        k = (a / b) / (c / d)
        ks.append(k)
        diffs.append(abs(k - num(r["K"])))
    ks.sort()
    mean_k = sum(ks) / len(ks)
    med_k = ks[len(ks) // 2]
    check("B 18대 구 평균 K = 1.4810", close(mean_k, R["k18_aggregation"]["mean"], 1e-4), round(mean_k, 6))
    check("B 18대 중앙값 = 1.4667", close(med_k, R["k18_aggregation"]["median"], 1e-4), round(med_k, 6))
    check("B K 재계산 vs 공개 K 최대차 < 1e-12", max(diffs) < 1e-12, f"{max(diffs):.2e}")
    check("B K>1 구 249개", sum(1 for k in ks if k > 1) == 249, sum(1 for k in ks if k > 1))
    check("B 평균/합산 = +6.24%", close(mean_k / pooled - 1, 0.0624, 5e-3), round(mean_k / pooled - 1, 5))

    # 항등식
    bad = 0
    for r in d18:
        s = num(r["분류_계"]) + num(r["미분류_계"])
        if abs(s - num(r["분류기개표_계"])) > 0: bad += 1
        if abs(num(r["분류기개표_계"]) + num(r["수개표_계"]) - num(r["계_총투표수"])) > 0: bad += 1
    check("B 18대 항등식 위반 0", bad == 0, bad)

    # 선관위 대조
    SIDO = {"서울특별시": "서울", "부산광역시": "부산", "대구광역시": "대구", "인천광역시": "인천",
            "광주광역시": "광주", "대전광역시": "대전", "울산광역시": "울산", "세종특별자치시": "세종",
            "경기도": "경기", "강원도": "강원", "충청북도": "충북", "충청남도": "충남",
            "전라북도": "전북", "전라남도": "전남", "경상북도": "경북", "경상남도": "경남",
            "제주특별자치도": "제주"}
    nec = {}
    for r in r18:
        if r["읍면동"] == "합계":
            nec[(SIDO.get(r["시도"], r["시도"]), "세종시" if r["구시군"] == "세종특별자치시" else r["구시군"])] = r
    check("B 선관위 구 합계 행 251", len(nec) == 251, len(nec))
    matched, mism = 0, 0
    for r in d18:
        key = (r["시도명"], r["구시군명"])
        n = nec.get(key)
        if not n:
            continue
        matched += 1
        if (num(r["선거인수"]) != num(n["선거인수"]) or num(r["계_총투표수"]) != num(n["투표수"])
                or num(r["계_박근혜"]) != num(n["새누리당 박근혜"]) or num(r["계_문재인"]) != num(n["민주통합당 문재인"])
                or num(r["계_무효"]) != num(n["무효"])):
            mism += 1
    check("B 선관위 대조 251/251", matched == 251 and mism == 0, f"{matched}/{mism}")

    hand = sum(num(r["수개표_계"]) for r in d18)
    sorter = sum(num(r["분류기개표_계"]) for r in d18)
    check("B 분류기 비중 95.97%", close(sorter / (sorter + hand), R["k18_universe"]["sorter_share"], 1e-6),
          round(sorter / (sorter + hand), 5))

    # ---------- B2. 19대
    d19 = rows(os.path.join(RAW, "k19_data.csv"))
    units = [r for r in d19 if r["행구분"] == "투표구"]
    check("B 19대 개표단위 13,949", len(units) == 13949, len(units))
    u2 = sum(num(r["미분류_문재인"]) or 0 for r in units)
    h2 = sum(num(r["미분류_홍준표"]) or 0 for r in units)
    c2m = sum(num(r["분류_문재인"]) or 0 for r in units)
    c2h = sum(num(r["분류_홍준표"]) or 0 for r in units)
    pooled19 = (u2 / h2) / (c2m / c2h)
    check("B 19대 합산 K = 0.6270", close(pooled19, R["k19_aggregation_units"]["pooled"], 1e-9), round(pooled19, 6))
    check("B 19대 분자 교환 K = 1.5948", close((h2 / u2) / (c2h / c2m),
                                             R["k19_aggregation_swapped"]["pooled"], 1e-9),
          round((h2 / u2) / (c2h / c2m), 6))
    ums = sorted(num(r["미분류_문재인"]) or 0 for r in units)
    check("B 19대 미분류 문재인 표 중앙값 17", ums[len(ums) // 2] == 17, ums[len(ums) // 2])
    check("B 19대 30표 미만 81.7%", close(sum(1 for x in ums if x < 30) / len(ums),
                                        R["k19_units"]["share_u_moon_lt_30"], 1e-3))
    naive = sum(num(r["계_계"]) or 0 for r in d19)
    check("B 19대 단순 합계 227,512,699", naive == 227512699, naive)
    nat19 = [r for r in d19 if r["행구분"] == "전국요약"][0]
    check("B 19대 전국 행 32,545,034", num(nat19["계_계"]) == 32545034, nat19["계_계"])
    # 하향식: 구시군 총계(중복 제거) + 세종
    seen, tot = set(), 0.0
    for r in d19:
        if r["행구분"] == "구시군소계" and (r["종류"] or "").strip() == "":
            key = (r["시도"], r["구시군"])
            if key in seen: continue
            seen.add(key); tot += num(r["계_계"]) or 0
    sejong = [num(r["계_계"]) for r in d19 if r["행구분"] == "시도합계" and r["시도"] == "세종"][0]
    check("B 19대 하향식 = 전국", tot + sejong == 32545034, tot + sejong)
    pre = sum(num(r["계_계"]) or 0 for r in d19 if r["행구분"] == "구시군소계" and (r["종류"] or "").strip())
    check("B 19대 상향식−전국 = +2,159", sum(num(r["계_계"]) or 0 for r in units) + pre - 32545034 == 2159)

    # ---------- B3. 20·21대
    for e, pages in (("20", 17377), ("21", 18965)):
        dv = rows(os.path.join(RAW, f"k{e}_digitization.csv"))
        cols = list(dv[0].keys())
        check(f"B {e}대 판독 쪽 {pages:,}", len(dv) == pages, len(dv))
        cand = [c for c in cols if c.startswith(("g_cl_", "g_rc_", "g_fn_"))]
        unclass_cand = [c for c in cols if "unclass" in c and any(c.endswith(x.split("_", 2)[-1]) for x in cand)]
        check(f"B {e}대 후보별 미분류 열 0", len(unclass_cand) == 0, unclass_cand)

    # ---------- C. JSON 자체 정합
    A = R["k18_aggregation"]
    check("C JSON 합산<평균", A["pooled"] < A["mean"])
    d_lo, d_hi = R["k18_bootstrap"]["mean_minus_pooled_ci95"]
    check("C 평균−합산 짝지은 95% 구간이 0을 제외", d_lo > 0, f"[{d_lo:.4f}, {d_hi:.4f}]")
    hi_p = R["k18_bootstrap"]["pooled_k_ci95"][1]
    lo_m = R["k18_bootstrap"]["mean_k_ci95"][0]
    check("C 두 주변 구간 겹침 < 0.001 (사실상 맞닿음)", abs(lo_m - hi_p) < 0.001, f"{lo_m:.4f}/{hi_p:.4f}")
    check("C I² 0.9 이상", A["i2"] > 0.9, round(A["i2"], 4))
    check("C 18대 방향 249/251", R["k18_direction"]["districts_k_gt_1"] == 249)
    check("C 19대 방향 86.7%", close(R["k19_direction"]["share_k_lt_1"], 0.8672, 1e-3))
    check("C 회귀 부호(+18대, −19대)", R["k18_regression"]["ols_logk_on_park_share"]["slope"] > 0 and
          R["k19_regression_sigungu"]["ols_logk_on_hong_share"]["slope"] < 0)
    check("C 19대 커버리지 99.20%", close(R["k19_universe"]["coverage"], 0.99199, 1e-3))
    check("C 18대 항등식 실패 0", R["k18_identities"]["checks_failing"] == 0)

    # ---------- D. 그림
    figs = sorted(f for f in os.listdir(FIGD) if f.endswith(".png"))
    check("D 그림 6장", len(figs) == 6, figs)
    for f in figs:
        check(f"D 그림 크기 {f}", os.path.getsize(os.path.join(FIGD, f)) > 30_000)
    figrepo = os.path.join(REPO, "figures")
    check("D 저장소 그림 사본 6장",
          (not os.path.isdir(figrepo)) or
          len([f for f in os.listdir(figrepo) if f.endswith(".png")]) == 6)

    # ---------- E. 대시보드
    h = open(DASH, encoding="utf-8").read()
    for lab, val in (("합산 K", f"{A['pooled']:.3f}"), ("평균 K", f"{A['mean']:.3f}"),
                     ("19대 합산", f"{R['k19_aggregation_units']['pooled']:.3f}"),
                     ("19대 교환", f"{R['k19_aggregation_swapped']['pooled']:.3f}"),
                     ("선관위", "251/251"), ("분류기 표", "29,484,122"), ("허수 합계", "6.99"),
                     ("봉화 잔차", "2,159")):
        check(f"E 대시보드 수치 {lab}", val in h, val)
    check("E 대시보드 표 251행", h.count('"s":') == 251, h.count('"s":'))
    check("E 대시보드 그림 6개", h.count("<img ") == 6, h.count("<img "))
    check("E 대시보드 템플릿 잔재 0", "{F(" not in h and "None" not in h)
    repodash = os.path.join(REPO, "dashboard", "index.html")
    check("E 대시보드·저장소 대시보드 동일",
          (not os.path.exists(repodash)) or os.path.samefile(repodash, DASH)
          or open(repodash, encoding="utf-8").read() == h)

    # ---------- F. 중립·금지 어휘
    BAN = ["부정선거", "조작", "음모", "사기", "rigged", "fraud", "manipulat", "stolen election"]
    targets = [DASH, os.path.join(REPO, "README.md"), ENTRY,
               os.path.join(ROOT, "00-README.md"), os.path.join(ROOT, "00-문서", "00_한장-요약.md"),
               os.path.join(ROOT, "02-기획", "01_사실-근거표.md")]
    hit = []
    for t in targets:
        if not os.path.exists(t):
            continue
        tx = open(t, encoding="utf-8").read().lower()
        hit += [(os.path.basename(t), b) for b in BAN if b.lower() in tx]
    check("F 금지·평가 어휘 0", len(hit) == 0, hit[:5])

    # ---------- G. 참가신청 입력값
    ent = open(ENTRY, encoding="utf-8").read()
    for k in ("K는 단위 없이는 숫자가 아니다", "투표지분류기 운영과 K값", "18대(2012)",
              "Verification method", "검증 방법", "Contact email", "연락 이메일"):
        check(f"G 입력값 항목 {k[:20]}", k in ent)
    check("G 저장소 파일 30개 이상", sum(len(f) for _, _, f in os.walk(REPO)) >= 30,
          sum(len(f) for _, _, f in os.walk(REPO)))
    for need in ("README.md", "analysis/verify_520.py", "data/results_520.json",
                 "dashboard/index.html", ".gitignore"):
        check(f"G 저장소 파일 {need}", os.path.exists(os.path.join(REPO, need)))

    # ---------- H. 원장
    if os.path.exists(LEDGER):
        led = open(os.path.abspath(LEDGER), encoding="utf-8", errors="replace").read()
        nums = [int(x) for x in re.findall(r"^(\d{3})\. ", led, flags=re.M)]
        check("H 원장 최대 번호 617 이상", max(nums) >= 617, max(nums))
        check("H 이번 등재 번호 유일", nums.count(max(nums)) == 1, max(nums))
    else:
        check("H 원장 파일 없음 — 저장소 배치이므로 원장 검사 생략", True, LEDGER)

    print(f"\n=== {len(P)} PASS / {len(F)} FAIL ===")
    if F:
        for n, d in F:
            print("  FAIL:", n, d)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
