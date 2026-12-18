# Algo Trading Research System (ATS)

> 한국 주식 스윙 매매 — **데이터로 확인하고, 사람이 승인하고, 그다음 예약 주문하는** 시스템.
> 주식 영상 5,677편의 전사본과 한국 증시 과거 데이터를 결합해 **AI 선생님**과 **검증된 매매 전략**을 만든다.

---

## 이게 뭔가

검증된 트레이더(실전 10년+, 큰 자금 운용)의 매매 관점과 영상 발언을 확인할 수 있는 주장으로 바꾸고, 한국 증시 과거 데이터(1995~, 상장폐지 종목 포함)로 실제 미래 수익과 관계가 있는지 확인한다.

만드는 결과물은 두 가지다([spec](docs/research/2026-12-13-ai-trading-system-spec.md), [ADR-0027~0034](docs/adr/README.md)):

| 결과물 | 하는 일 | 내용 기준 |
|---|---|---|
| **AI 선생님** | 진행자의 사고방식으로 시황·종목·매매를 묻고 답한다 (단타 설명 포함) | 영상에서 한 말 그대로. 근거 수준(직접 발언·적용 추론·근거 없음)과 검증 결과를 함께 표시 |
| **매매 전략** | 시황·테마·종목 등급을 종합해 스윙 후보와 주문 계획을 만든다 | 연도 단위 K겹 백테스트와 사람 승인을 통과한 것만 예약 주문 |

- **아닌 것:** AI가 알아서 사고파는 자율 자동매매 ❌ · 검증과 승인 없이 AI 전략을 쓰는 시스템 ❌ · 증시 전체에 통하는 만능 전략 하나를 찾는 일 ❌
- **역할 경계:** 사람이 무엇을 확인할지·검사 구간·최종 승인을 맡는다. AI(Claude)는 코딩·글 해석·계산 실행·전략 발굴·말로 한 지시의 전략 정의 번역·값 제안을 맡는다([ADR-0027](docs/adr/0027-ai-strategy-discovery-translation.md)). **AI가 제안한 값은 검증과 승인 없이 쓰지 않고, 주문은 어떤 경우에도 AI가 내지 않는다**([ADR-0024](docs/adr/0024-llm-research-partner.md)).
- **한국 시장인 이유:** 외인·기관 일별 수급이 공개된다 — 미국엔 없다.

---

## 전체 구조

### 전체 그림

```mermaid
flowchart TD
  subgraph VIDEO["영상: 오너"]
    V1["유튜브 영상 5,677편"] --> V2["전사와 보정"] --> V3["영상 검색"]
  end
  subgraph NEWS["뉴스: 팀원"]
    N1["토스증권 종목 뉴스 수집<br/>news.db"] --> N2["뉴스 검색 구현"]
  end
  PORT["공통 검색 형식 search_port.py<br/>search, read, coverage<br/>조회 시점 as_of 필수"]
  V3 --> PORT
  N2 --> PORT
  DATA["ATS 데이터<br/>일봉, 수급, 공시"]
  PORT --> AI["Claude (코드 모드)"]
  DATA --> AI
  AI --> TEACHER["질문 답변, AI 선생님"]
  AI --> STRATEGY["전략 정의<br/>시황, 테마, 종목 등급 판단<br/>진입, 비중, 청산"]
  STRATEGY --> BT["백테스트"]
  DATA --> BT
  N1 -. "뉴스를 매매 조건으로 (작업 미정)" .-> BT
  BT --> ORDER["모의투자, 사람 승인, 예약 주문"]
```

### 영상에서 지침 문서까지

```mermaid
flowchart TD
  subgraph S1["1. 전사, 보정, 화면 읽기"]
    direction TB
    A["음성 전사<br/>Cohere Transcribe 2.0"] --> A1["전사본 보정<br/>용어, 종목명, 약어"]
    A2["화면 읽기<br/>가리키는 종목과 가격"]
  end
  subgraph S2["2. 색인"]
    direction TB
    B1["청크 임베딩<br/>뜻이 비슷하면 검색"]
    B2["BM25<br/>글자가 같으면 검색"]
    B3["종목 코드 연결<br/>업로드일 당시 종목명"]
  end
  subgraph S3["3. 전체 탐색"]
    direction TB
    C1["계층 군집화<br/>대주제와 세부 주제"]
    C2["하이브리드 검색<br/>리랭커로 순위 조정"]
    C3["에이전트 탐색<br/>LLM이 검색 코드를 짜서 반복 실행"]
  end
  D["4. 주장 고르기<br/>오너가 조건과 수치 결정"]
  E["5. 백테스트<br/>전 기간, 업로드 이후"]
  F["6. 지침 문서<br/>항목별 검증 상태"]
  T1["사고방식 문서<br/>판단 사례"]
  T2["AI 선생님과 대화"]
  S1 --> S2 --> S3 --> D --> E --> F
  S3 --> T1 --> T2
  F -. 다시 탐색 .-> S3
```

### 지침과 오너의 말에서 주문까지

```mermaid
flowchart TD
  O["오너의 말"] --> L["전략 정의 (아홉 칸)<br/>LLM이 번역하거나 발굴"]
  V["지침 문서와 주장 기록"] --> L
  L --> T["백테스트<br/>연도 단위 K겹"]
  T --> J{"채택 판정"}
  J -- 탈락 --> X["기록만 남김"]
  J -- 통과 --> A["계좌 자금 성과"]
  A --> P["모의투자"]
  P --> M["오늘의 종합 판단<br/>시황, 테마 강도<br/>종목 등급 (재료, 차트, 거래대금)"]
  M --> G{"살 종목이 있는가"}
  G -- 아니오 --> C["현금 보유<br/>새 주문 없음"]
  G -- 예 --> W["비중 결정<br/>등급과 시황에 맞춤"]
  W --> H{"사람 승인"}
  H -- 승인 --> R["예약 주문"]
```

---

## 저장소 역할과 5단계 상태

저장소는 둘로 나눈다([ADR-0034](docs/adr/0034-two-repos-roles.md)):
- **`simple-stock-tv-archive`**: 영상 자료·전사본(5,677편)·색인
- **`auto-trading-system` (이 저장소)**: 정량 데이터·백테스트·검색 읽기·LLM·승인 및 예약 주문

| 단계 | 폴더 | 하는 일 | 상태 |
|---|---|---|---|
| 1 | `src/layer1_market_data/` | 정량 데이터 모으기 (가격·수급·분봉·공시·재무 + 증권사 조회 창구) | 가동 중 |
| 2 | `src/layer2_backtest/` | 통계 — 전략 규칙 + 백테스트 (연도 단위 K겹·자본 배분·종합 판단 확장 중) | 가동 중 |
| 3 | `src/layer3_text_data/` | 주관적 데이터 — 영상 전사본 검색 먼저 구축([ADR-0028](docs/adr/0028-video-search-first.md)), 뉴스는 팀원 담당 | 진행 중 |
| 4 | `src/layer4_llm_reading/` | LLM — 질문 답변(AI 선생님)·시나리오·전략 발굴/번역 (코드 모드) | 비어 있음 |
| 5 | `src/layer5_execution/` | 시나리오 제안 → 사람 승인 → 나무증권 예약 주문 (모의투자 먼저) | 비어 있음 |

> 큰 번호가 작은 번호를 부른다. 단, **4단계(LLM)는 5단계(주문)를 부를 수 없다** — 테스트로 막는다([ADR-0024](docs/adr/0024-llm-research-partner.md)).

### 보유 데이터 현황

| 데이터 | 범위 | 규모 | 정본 |
|---|---|---|---|
| 가격·시총·거래대금 | **1995 ~ 2026** | 전 종목 (상폐 포함) | `marcap` + KRX |
| 수정주가 일봉 | 1995 ~ | **5,478종목** (상폐 포함) | 나무 PLUG / `marcap` |
| 수급 (외인·기관·개인) | 1995 ~ | **5,478종목** (상폐 포함) | KIS (조회 전용) |
| 주·월봉 | 일봉과 같음 | 4,310종목 | 일봉으로 합성([ADR-0021](docs/adr/0021-period-bars-from-daily.md)) |
| 분봉 1~240분 | 굵기마다 다름 | 4,310종목 | 키움 1분봉 + 합성([ADR-0022](docs/adr/0022-minute-bars-from-one-minute.md)·[0023](docs/adr/0023-min1-two-brokers.md)) |
| 공시·분기 재무 | 2015Q4 ~ 2026Q2 | 3,121종목 | DART |
| 주식 영상 전사본 | 5,677편 | 전사 완료 (`simple-stock-tv-archive`) | Cohere Transcribe 2.0 |

---

## 디렉토리 구조

```text
auto-trading-system/
├── README.md                     ← 이 파일
├── CLAUDE.md                     ← 코드·도구 사용 규칙
├── docs/
│   ├── README.md                 ← 문서의 단일 시작점
│   ├── foundation/               ← 확정 원칙·아키텍처·데이터 계약
│   ├── research/                 ← 확인 전 가설·확인 후 결과·설계 spec
│   ├── DEVELOPMENT.md            ← 개발 환경·기여 절차·수집 로그 운영
│   ├── adr/                      ← 되돌리기 어려운 구현 결정(변경 이력 포함)
│   └── archive/                  ← 끝난 문서 보관
├── src/
│   ├── layer1_market_data/       ← 1단계 정량 데이터·증권사 조회 창구
│   ├── layer2_backtest/          ← 2단계 전략 규칙·백테스트
│   ├── layer3_text_data/         ← 3단계 영상·뉴스 검색 읽기
│   ├── layer4_llm_reading/       ← 4단계 LLM 해석·시나리오·AI 선생님
│   └── layer5_execution/         ← 5단계 사람 승인·예약 주문
├── api/ + web/                   ← 케이스 검사기 웹 (ADR-0005·0008)
├── scripts/                      ← 수집·백필 도구
└── tests/                        ← 테스트
```

---

## 실행 (케이스 검사기 웹 도구)

터미널 두 개를 저장소 루트에서 띄운다.

```bash
make api   # 백엔드 — FastAPI :8000
make web   # 프런트 — Vite :5173
```

- 백엔드를 띄우지 않으면 화면은 열리지만 차트가 빈다(`/api/*` 프록시).
- 직접 실행: `uvicorn api.main:app --reload --port 8000` / `cd web && npm run dev`
- 이 서버는 **조회·시뮬레이션·백테스트 전용**이며 주문 기능은 없다. 나머지 명령은 `make help`.

---

## 핵심 원칙 다섯 가지

1. **역할 경계** — 사람이 확인할 주장·검사 구간·최종 승인을 결정한다. AI는 전략을 발굴·번역하고 값을 제안할 수 있지만, 검증과 승인 없이 쓰지 않는다.
2. **그때 알 수 있었던 정보만** — 가격·시총·수급·재무(접수일 기준)·영상(업로드일 기준) 모두 미래 데이터 훔쳐보기를 코드와 테스트로 차단한다.
3. **당시 기준 종목 목록** — 상장폐지 종목을 데이터에 남긴다. 빼면 살아남은 것만 보는 착시로 수익률이 부풀려진다.
4. **5단계 분리와 검증** — 정량 데이터 → 통계(연도 단위 K겹 · 전체 시도 기록) → 주관적 데이터 → LLM(코드 모드, MCP 주문 금지) → 사람 승인 후 예약 주문.
5. **살아남는 것이 먼저** — 스윙만(단타 ❌, AI 선생님 설명 제외), 미수·신용·스탁론 ❌, 살 것이 없으면 현금 보유, 장중 무개입, 안전장치는 실행 중 변경 불가.

---

## 문서 안내

- 전체 문서 길잡이: [docs/README.md](docs/README.md)
- 확정 원칙 정본: [docs/foundation/PROJECT_GUIDELINES.md](docs/foundation/PROJECT_GUIDELINES.md)
- 영상·AI 선생님 설계 spec: [docs/research/2026-12-13-ai-trading-system-spec.md](docs/research/2026-12-13-ai-trading-system-spec.md)
- 구현 결정 기록: [docs/adr/README.md](docs/adr/README.md)
- 개발 환경·절차: [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)
