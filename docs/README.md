# 문서 안내

이 파일이 `docs/`의 유일한 시작점이다. 파일 이름을 훑지 말고, 지금 궁금한 질문에 맞는
문서부터 읽는다.

## 무엇을 찾고 있나

| 질문 | 먼저 읽을 문서 | 역할 |
|---|---|---|
| 이 시스템은 무엇을 지키는가? | [확정 원칙](foundation/PROJECT_GUIDELINES.md) | 목적·역할 경계·연구 및 안전 원칙의 정본 |
| 코드는 어디에 있고 어떻게 연결되는가? | [아키텍처](foundation/ARCHITECTURE.md) | 5단계 구조·데이터 흐름·모듈 책임 |
| 데이터 열과 시점 기준은 무엇인가? | [데이터 계약](foundation/DATA_SCHEMA.md) | 스키마·단위·결측·시점 규칙 |
| 어떤 주장을 아직 확인하지 않았나? | [연구 문서 흐름](#연구-문서-흐름) | 가설 원재료와 분석 절차로 안내 |
| 지금까지 데이터로 무엇을 확인했나? | [검증 결과](research/FINDINGS.md) | 재현 가능한 분석 결과 누적 |
| 영상·AI 선생님 설계는? | [영상·AI 선생님 spec](research/2026-12-13-ai-trading-system-spec.md) | 영상 전사본 기반 AI 선생님·매매 전략 설계(2026-12-13, 검토 대기). 결정은 ADR-0027~0034(2026-12-16 수락). 근거 조사는 [조사 보고서](research/2026-12-13-ai-trading-web-research.md) |
| 외부 오픈소스 참고 아이디어는? | [외부 저장소 인사이트](research/2026-12-17-external-repos-insights.md) | 2~5단계 개발 시 참고할 외부 저장소 설계·기능 후보와 제외 항목 |
| 왜 이런 구현 결정을 했나? | [ADR 목록](adr/README.md) | 되돌리기 어려운 결정과 폐기 이력 |
| 개발 환경을 어떻게 띄우나? | [개발 안내 1장](DEVELOPMENT.md#1-개발-환경-셋업) | 설치·실행·검사 명령 |
| 문서를 포함해 어떻게 변경하나? | [개발 안내 2장](DEVELOPMENT.md#2-개발-워크플로우) | 브랜치·테스트·문서 갱신 규칙 |
| 수집 진단 로그는 어떻게 보나? | [개발 안내 3장](DEVELOPMENT.md#3-수집-진단-로그-운영) | 수집 로그 구성·저장·해석 |
| 2026-09까지 무엇을 만들었나? | [작업 대장](archive/PROGRESS-ledger-2026-09.md) | 보관본(이후는 git 이력과 Linear) |
| 지침서가 v4.0.x에서 어떻게 바뀌었나? | [지침서 변경 이력](archive/CHANGELOG-guidelines-v4.md) | 보관본(이후 변경은 ADR) |

## 폴더 책임

```text
docs/
├── README.md          이 안내서
├── DEVELOPMENT.md     개발 환경·기여 절차·수집 진단 로그 운영
├── foundation/        지금 유효한 확정 원칙·아키텍처·데이터 계약
├── research/          확인 전 가설과 확인 후 결과, 점검 기록
│   └── hypotheses/    출처와 원문을 보존한 확인 대기 원재료
├── adr/               구현 결정 기록 (변경 이력도 여기에 쓴다)
└── archive/           끝났거나 낡은 문서 보관 (내용은 지우지 않는다)
```

책임이 겹치지 않게 다음 규칙을 지킨다.

- `foundation/`에는 **현재 유효한 내용만** 둔다. 후보나 실험 결과를 섞지 않는다.
- `research/hypotheses/`에는 아직 확인하지 않은 주장, `research/FINDINGS.md`에는 실제 분석
  결과를 둔다.
- 구현 결정을 뒤집을 때 ADR을 삭제하지 않고 상태를 `폐기`로 바꾼다.
- 앞으로의 변경 기록은 CHANGELOG 한 파일이 아니라 `adr/`의 ADR 한 건당 파일 하나로 쓴다.
- 끝났거나 낡은 문서는 지우지 않고 `archive/`로 옮긴다(ADR-0025).

## 읽는 순서

새 개발자는 루트 `README.md` → [개발 안내](DEVELOPMENT.md) →
[아키텍처](foundation/ARCHITECTURE.md) 순서로 읽는다.

연구 작업은 [확정 원칙](foundation/PROJECT_GUIDELINES.md)의 방법론 →
[연구 문서 흐름](#연구-문서-흐름) → 해당 가설 → [검증 결과](research/FINDINGS.md) 순서로 읽는다.

설계 이유를 추적할 때는 [ADR 목록](adr/README.md)에서 현재 상태를 먼저 확인하고, 필요할 때만
개별 ADR과 [지침서 변경 이력](archive/CHANGELOG-guidelines-v4.md)을 읽는다.

## 연구 문서 흐름

(원래 `research/README.md`. 2026-12-15 병합, 원문 그대로.)

연구 문서는 **확인 전**과 **확인 후**를 분리한다.

| 단계 | 위치 | 내용 |
|---|---|---|
| 확인 전 | [hypotheses/](research/hypotheses/README.md) | 트레이더 발언·직관·학술 통설과 필요한 데이터 |
| 확인 후 | [FINDINGS.md](research/FINDINGS.md) | 정의·표본·구간·세부 집단·불확실성을 포함한 분석 결과 |

### 작업 흐름

1. 오너가 [가설 목록](research/hypotheses/README.md)에서 확인할 주장과 조건·임계값·구간을 고른다.
2. AI는 [확정 원칙](foundation/PROJECT_GUIDELINES.md)의 방법론에 따라 데이터를 계산한다.
3. 전체 평균뿐 아니라 사전에 고른 시기·거래대금·시총·시장 국면 등의 차이를 확인한다.
4. 실행 명령과 상세 산출물을 남기고 [검증 결과](research/FINDINGS.md)에 요약한다.
5. 같은 구간을 보며 정의를 바꿨다면 탐색 결과로 표시하고 별도 구간에서 다시 확인한다.

가설 파일에는 결과를 쓰지 않는다. 결과 때문에 가설 원문과 출처가 조용히 바뀌는 일을 막기
위해서다. 반대로 `FINDINGS.md`에는 근거 없는 후보를 추가하지 않는다.
