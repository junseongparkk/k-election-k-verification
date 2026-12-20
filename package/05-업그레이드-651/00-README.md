# 대선 데이터 분석 v2 업그레이드 패키지

**대상** OhMyCode LLC(Electoral Insights Hub) 「18–21대 대선 데이터 분석 컴피티션」 · 주제 ① 투표지분류기 운영과 K값 분석
**마감** 2026-12-31(목) · **발표** 2027-01-15(금) · **v2 작업일** 2026-12-17 KST
**상태** v2 제출본(2026-12-17 11:32 KST 접수) — 공개 저장소·Pages 대시보드 게시. 이후 v3(영문 보고서·부록·영상)와 v3.1(해석 보강)로 확장되었다.

> v1 산출물의 데이터·분석 결과는 v2 작업 중 바뀌지 않았다. 공개판에서는 내부 작업 메모와 개인 연락처를 정리했고, 그 밖의 v1 파일은 `02-감사/v1_SHA256SUMS.txt`와 `verify_651_upgrade.py`의 해시 대조로 확인한다.

---

## 1. v2 한 줄 결과

v1의 결론(같은 표가 집계에 따라 1.394→1.481로 움직인다)은 재현되고, v2는
**1차 공식 출처 8파일 전수 대조**(NEC 개표 XLSX 4종·행안부 주민등록인구 4종)로 이를 외부에서 확인하고,
v1의 수치·논리 오류 **5건을 정정·4건을 보완**했으며, **랜덤효과 요약·집계 차 분해·시도 간/내 검정·19대 재현**을 새로 세웠다.

- **NEC 공식 개표 XLSX 4종 vs 아카이브 결과 CSV: 85,523행 · 1,210,077 숫자 셀 · 불일치 0**
- 18대 구 K 재현 251/251 (최대차 2.2e-16) · 합산 **1.3940** · 구 평균 **1.4810** · 중앙값 1.4667 · 랜덤효과 **1.4667 [1.441–1.493]** (예측구간 1.129–1.905)
- 평균−합산 0.0870 [0.0337, 0.1410] → **가중 88.3%** (−0.0768 [0.0565, 0.0977]) + 비율 11.7% (−0.0102, 0 포함)
- 19대 구·시군 평균−합산 **+6.08%** (18대 +6.24%) · 19대 유효단위 +13.7%
- 18↔19 정렬 기울기 +0.295 vs +0.238 (차이 p=.36) · **시도 간** r=.676 (p=.003) · **시도 내** −0.036 (p=.86) / −0.725 (p=6.5e-9)
- 19대 유효단위 K<1 **86.15%** (11,486/13,333) — v1 86.7% 정정 · 전체 13,949 기준 82.88%
- 제외 616 = **0셀 588 + 결측 28** — v1 '0셀 616' 정정
- 분산비 보정(√mean σ²): 19대 소분모 3분위 **0.99·1.13·1.04**, 18대 **1.41–4.14** — v1 1.15·1.20·1.15 / 1.50–4.92 정정
- 선거인수 ÷ 주민등록인구 **79.54→82.13→85.61→86.76%**, 501/501구에서 선거인수<인구, 선거인수 합계 공식값과 정확히 일치
- 20·21대 후보별 미분류 열 **0/0** (판독 17,377·18,965쪽) → K 계산 불가
- **`verify_651_upgrade.py` FAIL 0** · v1 `verify_520.py` 재실행 **75 PASS / 0 FAIL**

## 2. 먼저 읽을 것 (순서)

1. `04-보고서/651_분석보고서.pdf` — 14쪽 한국어 보고서(도판 9장·표 9종·감사·한계).
2. `02-감사/v1_감사-결과.md` — v1에서 무엇이 재현되고 무엇을 고쳤는지(정정 5·보완 4).
3. `05-출품/심사기준-대응표_v2.md` — 배점 4축(검증 40·통찰 30·재현 20·발표 10) 대응.
4. `05-출품/README_v2.md` · `05-출품/참가신청_입력값_v2.md` — 저장소 README와 제출 폼 값(한·영).
5. `06-증빙/검증결과.md` — `verify_651_upgrade.py` 실행 결과(FAIL 0).

## 3. 폴더 지도

```
05-업그레이드-651/
  00-README.md                     이 문서
  01-원문재확인/
    교차검증-원문-매니페스트.json    라이브 가이드·컴피티션 HTML, NEC 4종, MOIS 4종 — URL·SHA-256·byte
    guide_EN_live.html · competition_KR_live.html · competition_EN_live.html
    nec_opendata_file8.html · mois_statMonth.html
    nec_official/  nec_18·19·20·21_개표결과.xlsx   (NEC 공식 개표결과 4종)
    mois_official/ mois_2012-11·2017-04·2022-02·2025-05.xlsx (행안부 주민등록인구)
  02-감사/
    v1_감사-결과.md · v1_감사_정정표.csv
    v1_SHA256SUMS.txt (v1 110파일) · v1_snapshot_meta.json · v1_verify_520_rerun.log
  03-분석/
    scripts/ analyze_651.py · make_figs_651.py · build_report_651.py
    data/    results_651.json
    tables/  t1~t9 (NEC 대조·MOIS 대조·집계·분해·회귀·시도별·분산보정·집계비교)
    figs/    f1~f9 (300 dpi PNG)
  04-보고서/ 651_분석보고서.pdf
  05-출품/    README_v2.md · 참가신청_입력값_v2.md · 심사기준-대응표_v2.md · 제출-기록_v2.md
  06-증빙/    verify_651_upgrade.py · verify_651_upgrade.json · .log · 검증결과.md · SHA256SUMS_v2.txt
```

## 4. 재현

```bash
cd package/05-업그레이드-651
python3 03-분석/scripts/analyze_651.py      # → results_651.json, tables/*.csv
python3 03-분석/scripts/make_figs_651.py     # → figs/f1~f9.png (300 dpi)
python3 03-분석/scripts/build_report_651.py  # → 04-보고서/651_분석보고서.pdf
python3 06-증빙/verify_651_upgrade.py        # → FAIL 0, verify_651_upgrade.json/.log
```
- 외부 공식 파일은 `01-원문재확인/`에 SHA-256과 함께 보관되어 네트워크 없이 재현된다.
- v1 원자료 8종은 `../03-분석/raw/`에서 읽기만 한다.

## 5. v1과의 관계

- v1 폴더 `../`(00~06 및 `03-출품/`)은 그대로 보존되어 있고, `05-업그레이드-651/`만 신규 추가되었다.
- v1 데이터·분석 산출물의 SHA-256은 `02-감사/v1_SHA256SUMS.txt`와 `verify_651_upgrade.py`가 대조한다. 공개판에서 내부 작업 메모·개인 정보를 정리한 문서와 스크립트는 해시 대조에서 제외한다.
- v1 자체검증: 재실행 **75 PASS / 0 FAIL** (`02-감사/v1_verify_520_rerun.log`).

## 6. 제출 기록 (2026-12-17 완료)

1. **GitHub 공개 저장소** https://github.com/junseongparkk/k-election-k-verification 에 v1 repo 자산과 v2 산출물(`README_v2.md`, `analysis/analyze_651.py · make_figs_651.py · build_report_651.py · verify_651_upgrade.py`, `data/results_651.json`, `figures/f1–f9`, `report/651_report.pdf`, `01-원문재확인/`)을 게시했다. 가이드 3.3에 따라 비공개 링크는 심사하지 않는다.
2. GitHub Pages 대시보드 공개: https://junseongparkk.github.io/k-election-k-verification/
3. **제출 폼** `https://forms.gle/97UHnHhM1gMDAuQH8` 에 `05-출품/참가신청_입력값_v2.md` 값으로 제출(2026-12-17 11:32 KST). 응답 기록은 `06-증빙/제출확인_2026-12-17.png`.
4. 이후 v3·v3.1로 확장되었으며, 최신 제출본이 심사 대상이다. 결과 발표는 2027-01-15(금).

**제출 결과**: 저장소 <https://github.com/junseongparkk/k-election-k-verification> · 대시보드 <https://junseongparkk.github.io/k-election-k-verification/> · 제출 당시 폼 응답 "Your response has been recorded"(`06-증빙/제출확인_2026-12-17.png`). 입력값·판단 기록은 `05-출품/제출-기록_v2.md`.

## 7. 유의

- **금지 어휘 0건**: 후보·정당·정책 평가 어휘 자동 검사(가이드 3.6, 위반은 실격).
- 방향(상관)만 기술하고 원인은 단정하지 않는다. **시도 간 상관**임을 명시한다(§3.4).
- 모든 수치는 원자료 재계산이다. **AI는 수치의 출처가 아니다**(가이드 3.7).
- 2017년 Project Boo 원문은 2026-12-17 접속 실패로 직접 읽지 못했다. '1.5'는 공식 대회 안내 인용값이다.
