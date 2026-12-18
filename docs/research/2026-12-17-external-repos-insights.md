# 외부 트레이딩 저장소 참고 인사이트 (2026-12-17)

작성일: 2026-12-17
목적: 추후 2~5단계 개발 시 참고할 만한 외부 오픈소스 설계·기능 아이디어를 단계별·이슈별로 정리한다.
주의: 이 문서의 내용은 **확정된 원칙이 아닌 참고 후보**다. 실제 코드나 라이브러리를 가져다 쓸 때는 라이선스(비상업용 제외, `CLAUDE.md` §0)와 우리 원칙(`PROJECT_GUIDELINES.md`) 충돌 여부를 먼저 확인한다.

---

## 1. 단계별 · 이슈별 적용 후보

### 2단계: 백테스트 · 통계 (`BORB-66`, `BORB-100`, `BORB-109`, ADR-0029)
* **실행 카드(Run Card) 기반 산출물 고정** — 출처: `HKUDS/Vibe-Trading`
  * 백테스트·분석 1회 실행마다 데이터 구간, 설정값, 실행 ID, 근거 도구를 묶어 수정 불가능한 기록(실행 카드)으로 남기는 구조.
  * 적용 지점: `PROJECT_GUIDELINES.md` §4.6("실험 하나 = 산출물 한 벌")과 ADR-0029("탈락한 시도까지 전부 기록")를 화면과 저장 구조로 구현할 때 참고.
* **시장 상황(Market Regime) · 시장 폭 진단 지표** — 출처: `tradermonty/claude-trading-skills`
  * `market-breadth-analyzer`, `uptrend-analyzer`, `ftd-detector`(추세 전환일 탐지) 등 시장 전체 건강도를 숫자로 판별하는 아이디어.
  * 적용 지점: 전략 9단 계층 중 2번째 칸(시장 상황: 오름장·횡보장·내림장)과 `BORB-59`(한국형 공포·탐욕 지수), `BORB-109`(종합 판단) 설계 시 한국 증시 데이터로 가설 검증 후 반영.

### 4단계: LLM 시나리오 · 전략 발굴 · 복기 (ADR-0024, ADR-0027)
* **강세/약세(Bull vs. Bear) 반박 토론 구조** — 출처: `TauricResearch/TradingAgents`
  * 단일 LLM의 확증 편향을 줄이기 위해 매수 근거와 반박(위험) 근거를 분리해 뽑고 나란히 대조하는 패턴.
  * 적용 지점: 4단계에서 정량 결과 + 영상/뉴스를 바탕으로 시나리오를 쓸 때, "왜 살 만한지"와 "왜 무너질 수 있는지"를 함께 제시해 5단계 사람 승인의 판단 근거로 활용.
* **자연어 → 정량 설정 번역 흐름** — 출처: `HKUDS/Vibe-Trading`
  * 말로 한 지시를 백테스트 설정·전략 정의로 바꾸는 흐름.
  * 적용 지점: ADR-0027(말로 한 지시를 9단 계층 전략 정의로 번역, 없는 값은 `[결정 필요]`로 비워 두기).
* **절차 중심 스킬 구조(`SKILL.md` + 로컬 Python) & 복기 코치** — 출처: `tradermonty/claude-trading-skills`
  * `trade-performance-coach`, `residual-edge-analyzer`처럼 실제 매매 기록을 기준선과 대조해 전략의 힘이 남아 있는지 점검하는 구조.
  * 적용 지점: `PROJECT_GUIDELINES.md` §8.2(전략 힘 약화 감시)와 저녁 회고 루틴.

### 5단계: 시나리오 제안 · 사람 승인 · 예약 주문 (`BORB-99`, §7 위험 관리)
* **비동기 작업 + 작업함(Task Inbox) UX** — 출처: `HKUDS/Vibe-Trading`
  * 오래 걸리는 백테스트·조회를 뒤로 넘기고, 완료 알림·승인 대기·위험 경고를 작업함에서 모아 보는 인터페이스.
  * 적용 지점: 5단계 승인 대기 화면 및 전략 힘 약화 알림 화면.
* **수동 승인 관문 · 진입 전 청산 계획 고정 · 예산 한도 검사** — 출처: `Jakeschincariol/day-trader-skill`
  * 모의투자 기본값, 주문 직전 명시적 수동 승인, 매수 전 손절선·목표가 선행 고정(`trader-exit`), 현금 비중·종목별 한도 분리 검사(`trader-budget`, `trader-risk`).
  * 적용 지점: `BORB-99`(5단계 승인·예약 주문 화면)와 §7 위험 관리 안전장치.

### 장기 연구 후보 (당장 보류)
* **확률적 경로 예측(몬테카를로) · 합성 캔들 데이터** — 출처: `shiyu-coder/Kronos`
  * 단일 가격 예측이 아닌 변동성·확률 구간 추정이나 극단적 장세 스트레스 테스트용 합성 데이터 아이디어.
  * 보류 이유: 해석 불가능한 블랙박스 모델이며, 한국 시장 핵심 무기인 외인/기관 일별 수급이 없고, 글로벌 주가 사전학습에 따른 미래 정보 오염 위험이 큼.

---

## 2. 우리 원칙과 충돌해 가져오지 않을 것

| 저장소 | 가져오지 않을 요소 | 충돌하는 우리 원칙 |
|---|---|---|
| `TauricResearch/TradingAgents` | 펀드매니저 에이전트의 자율 매수/매도 결정, 종목명·날짜를 노출한 과거 LLM 백테스트 | 판단·최종 승인은 사람, 4단계→5단계 호출 금지(ADR-0024), LLM 미래 정보 차단(§9.2) |
| `HKUDS/Vibe-Trading` | MCP 서버를 실행·연구 경로에 직접 연결 | 영상·뉴스 검색은 Python 코드 모드(ADR-0028), 주문 경로 MCP 금지(`CLAUDE.md`) |
| `tradermonty/claude-trading-skills` | 미국 주식·배당·CANSLIM 임계값 그대로 사용 | 모든 임계값은 한국 데이터로 검증 후 교체(§0.6) |
| `Jakeschincariol/day-trader-skill` | 장중 실시간 스캐너, ORB, 장중 알림 등 단타 기능 | 스윙 전용, 장중 의도적 무개입(§0.8, §8.1) |
| `shiyu-coder/Kronos` | 메인 매매 신호로 딥러닝 블랙박스 모델 채택 | 해석 가능한 9단 계층 규칙 검증 중심(§0.1, §3) |

---

## 3. 참고 저장소 목록

1. https://github.com/TauricResearch/TradingAgents
2. https://github.com/shiyu-coder/Kronos
3. https://github.com/HKUDS/Vibe-Trading
4. https://github.com/tradermonty/claude-trading-skills
5. https://github.com/Jakeschincariol/day-trader-skill
