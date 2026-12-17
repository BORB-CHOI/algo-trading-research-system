# Architecture Decision Records (ADR)

되돌리기 어렵거나 방법론에 영향을 주는 결정을 한 건씩 기록한다.
"왜 이렇게 정했는가"를 나중에 추적하기 위한 것. `docs/foundation/PROJECT_GUIDELINES.md`(방법론)와
`docs/archive/CHANGELOG-guidelines-v4.md`(지침서 v4.0.x 버전 이력, 이후 변경 이력은 ADR)와는 별개 — ADR은 **구현 결정**을 다룬다.

## 작성 규칙

- 새 결정은 `NNNN-제목.md` (4자리 일련번호). `0000-template.md` 복사해서 시작.
- 상태: `제안(proposed)` → `수락(accepted)` → (뒤집히면) `대체됨(superseded by ADR-XXXX)`.
- 결정을 **뒤집을 때 기존 ADR을 지우지 않는다.** 상태만 `대체됨`으로 바꾸고 새 ADR을 쓴다.
- 일부만 뒤집히면 상태에 `일부 대체됨(ADR-XXXX)`을 덧붙인다. 새 ADR이 `제안` 상태이면 목록에 그 사실을 함께 적는다.
- 정량 임계값은 placeholder로 명시 (지침서 §0.1). 확정 사양으로 못 박지 않는다.

## 목록

| ADR | 제목 | 상태 |
|-----|------|------|
| [0001](0001-close-entry-lookahead.md) | 종가 진입의 look-ahead 처리 | 폐기 (2026-07-24) |
| [0002](0002-data-source.md) | 데이터 소스 (가격/시총 = marcap, 수급 = 미정) | 부분 수락 / 수급 미정 |
| [0003](0003-universe-exclusions.md) | 유니버스 제외 종목 (KONEX·스팩·우선주·리츠) | 수락 |
| [0004](0004-transaction-costs.md) | 거래비용·슬리피지 모델 (§6.4 정액률 다단계) | 수락 (정액률+제곱근 슬리피지 / 비대칭 미해결) |
| [0005](0005-case-inspector-webapp.md) | 케이스 검사기 웹 도구 (Vite+React / FastAPI) | 수락 (1단계 차트 완료) |
| [0006](0006-split-adjustment.md) | 수정주가 보정 (액면분할 back-adjust) | 수락 (분할만 / 배당 미보정) |
| [0007](0007-backtest-skeleton.md) | 백테스트 엔진 골격 (얇은 자체 엔진) | 수락 (골격만 / 체결 시점 미확정) |
| [0008](0008-hts-multiview-ui.md) | HTS형 멀티뷰 UI (dockview + ECharts) | 수락 |
| [0009](0009-strategy-as-data.md) | 전략·조건은 데이터로 정의 (숨은 하드코딩 금지) | 수락 |
| [0010](0010-kis-broker-adapter.md) | KIS 브로커 어댑터 (조회 전용) | 수락 (조회만 / 주문 미착수) |
| [0011](0011-strategy-one-anchor-and-splits.md) | 전략 1호 — 급등 앵커 피보나치 + 분할 매수/매도 | 수락 (계산 코어만 / 체결·UI 미착수) |
| [0012](0012-supply-demand-data-source.md) | 수급 데이터 소스 (KIS 정본 + 나무 보조, 전 종목 1995~) | 수락 (2026-08-15) |
| [0013](0013-fib-start-cycle-low.md) | 전략 1호 파동 = 상승장 사이클 | 수락 → [개정](0013-fib-start-cycle-low-revision.md)(6차, 2026-08-07) |
| [0014](0014-support-resistance-targets.md) | 목표가 = 지지/저항 존 (라운드 피겨·VWAP 폐기) | 수락 (개정 2 적용) |
| [0015](0015-strategy-one-backtest-v1.md) | ④ 백테스팅 — 전략 1호 전수 검사 v1 | 수락 |
| [0016](0016-industry-momentum.md) | 업종/산업 모멘텀 | 대체됨 (ADR-0030, 2026-12-17) |
| [0017](0017-daily-wave-replan.md) | 백테스트 라운드 중 파동 매일 갱신 (주문 정정) | 폐기 (2026-08-22) |
| [0018](0018-namuh-plug-broker.md) | 주문 창구 = 나무증권(PLUG), KIS 는 데이터용 병행 | 수락 (모의 왕복 검증 1건 조건부) |
| [0019](0019-ats-identity-v4.md) | ATS 정체성 v4.0 — 확인하는 시스템 + 전략 9단 계층 | 수락 (2026-08-16) · 일부 대체됨(ADR-0027·0029, 둘 다 2026-12-16 수락) |
| [0020](0020-stage-values-flow-through.md) | 단계 사이로 값이 흐르게 한다 (검색식 → 진입) | 수락 (2026-12-17) |
| [0021](0021-period-bars-from-daily.md) | 주·월봉은 일봉으로 만들고 매일 전수 대조 | 수락 |
| [0022](0022-minute-bars-from-one-minute.md) | 굵은 분봉은 1분봉으로 만들고 전수 대조 | 수락 (2026-08-29) |
| [0023](0023-min1-two-brokers.md) | 1분봉은 시장마다 창구 하나씩(전부 키움) · 한도 끝까지 | 수락 (2026-08-30) |
| [0024](0024-llm-research-partner.md) | LLM 은 리서치 파트너 + 5단계 구조로 개편 | 수락 (2026-09-11) · 일부 대체됨(ADR-0028, 2026-12-16 수락) |
| [0025](0025-minimal-docs-structure.md) | 문서 구조를 최소로 줄인다 | 수락 (2026-12-15) |
| [0026](0026-analysis-period-2023-09.md) | 분석 기간을 2023-09쯤부터로 바꾼다 | 제안 (2026-12-15) · 시작일 미확정 |
| [0027](0027-ai-strategy-discovery-translation.md) | AI가 전략을 발굴하고, 말로 한 지시를 전략 정의로 바꾼다 | 수락 (2026-12-16) |
| [0028](0028-video-search-first.md) | 영상 검색을 먼저 만든다 | 수락 (2026-12-16) |
| [0029](0029-yearly-kfold-trial-log.md) | 검증 구간을 연도 단위 K겹으로 하고 시도 기록으로 채택을 판정한다 | 수락 (2026-12-16) |
| [0030](0030-composite-judgment-grade.md) | 종합 판단 — 시황·테마·종목 등급(S·A·B·C), 살 것이 없으면 현금 | 수락 (2026-12-16) |
| [0031](0031-account-capital-performance.md) | 계좌 자금 기준 성과와 자본 배분 | 수락 (2026-12-16) |
| [0032](0032-ai-teacher.md) | AI 선생님 — 영상 그대로 답하고 근거 수준을 밝힌다 | 수락 (2026-12-16) |
| [0033](0033-swing-only-teacher-daytrade.md) | 매매 전략은 스윙만, AI 선생님은 단타까지 | 수락 (2026-12-16) |
| [0034](0034-two-repos-roles.md) | 두 저장소의 역할과 산출물 위치 | 수락 (2026-12-16) |
