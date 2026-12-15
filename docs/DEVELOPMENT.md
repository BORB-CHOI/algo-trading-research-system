# 개발 안내

개발 환경 셋업, 개발 워크플로우, 수집 진단 로그 운영을 한 파일에 모았다.
(2026-12-15 ADR-0025: development/·operations/ 폴더를 없애고 병합. 원문은 그대로다.)

## 1. 개발 환경 셋업

### 요구사항

- **Python 3.12+** (pyproject `requires-python`)
- **uv** 권장 (빠른 패키지 매니저) 또는 pip
- git

### uv 설치 (권장)

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
uv python install 3.12
```

### 프로젝트 설치

```bash
# uv
uv venv --python 3.12
source .venv/bin/activate
uv pip install -e ".[dev,oracle]"

# 또는 pip
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev,oracle]"
```

### pre-commit 훅

```bash
make hooks     # pre-commit install
```

### 자주 쓰는 명령 (`make help`)

| 명령 | 하는 일 |
|------|---------|
| `make fmt` | ruff 포맷 + 자동수정 |
| `make lint` | ruff 린트 |
| `make typecheck` | mypy |
| `make test` | 빠른 테스트 (slow 제외) |
| `make test-all` | 전체 (네트워크/데이터 필요) |
| `make check` | lint + typecheck + test (커밋 전) |

### 머신을 옮겼을 때 (노트북 ↔ 데스크톱)

git 에 없는 것들이 있다. 코드만 `pull` 하고 끝내면 API 가 503 으로 뜬다.

```bash
git pull
make setup     # .venv + 파이썬/프런트 의존성
make data      # marcap 클론 + 수정주가 빌드 + 지연분 보충 (수 분)
```

| 항목 | git 에 있나 | 어떻게 |
|---|---|---|
| 코드·문서·ADR | ✅ | `git pull` |
| `.venv`, `web/node_modules` | ❌ | `make setup` |
| `data/marcap`, `data/derived/**` | ❌ (대용량) | `make data` |
| `.env` (KIS·DART 키) | ❌ (비밀) | 손으로 옮긴다. 예시는 `.env.example` |
| MCP 인증 토큰 (Linear 등) | ❌ (머신별) | 대화형 세션에서 `/mcp` → 재인증 |
| playwright (UI 캡처용) | ❌ (전역 도구) | 필요할 때 `uv pip install playwright && python -m playwright install chromium` |

이미 받아둔 marcap 을 최신으로만 올리려면 `make data-refresh`.

### 데이터 준비 (marcap)

가격/시총 데이터는 커밋하지 않는다 (`.gitignore`의 `*.parquet`, `data/`). 로컬에 clone:

```bash
# data/ 아래(무시됨)에 clone. --depth 1 로 최신 스냅샷만 받는다.
# 전체 이력까지 받으면 3.4GB 지만 우리는 최신 parquet 만 쓴다.
git clone --depth 1 https://github.com/FinanceData/marcap.git data/marcap
```

갱신은 같은 디렉터리에서 `git pull --depth 1`. 로더가 보는 경로는
`data/marcap/data/marcap-{연도}.parquet` (1995~현재).
marcap 저장소 갱신은 며칠~몇 주 늦으므로 그 공백은 `scripts/update_recent.py` 가 채운다 (BORB-44).

수급(외인/기관/개인)은 아직 미정 (ADR-0002). KIS API 도입 시 별도 안내.

### 비밀정보

- API 키·토큰은 **절대 커밋하지 않는다.** `.env`, `*.key`, `kis_token.json` 등은 `.gitignore`+
  `.claude/settings.json` deny로 이중 차단.
- KIS 인증정보는 `.env`(로컬)로 주입. 예시는 `.env.example`(도입 시 추가) 참조.

### MCP (선택, 개발 보조용)

- **실행 경로엔 넣지 않는다** (CLAUDE.md). API 검색·이슈 관리 등 개발 보조로만.
- 서버 등록은 `.mcp.json`(리포에 있음)이 이미 하고 있다 — Linear·KIS Code Assistant 둘 다.
  새 머신에서는 Claude Code 첫 실행 때 이 프로젝트 MCP 를 신뢰할지 묻는다.
- **Linear** (이슈 관리): 등록은 끝났고 **인증만 남는다** — 대화형 세션에서 `/mcp` → linear → 브라우저 로그인.
  엔드포인트 `https://mcp.linear.app/mcp` (HTTP). `/sse`는 폐기됨(404).
- **KIS Code Assistant** (API 검색 보조): `uv` + Python 3.12 필요. 인증 없음.
- MCP 인증(OAuth)은 브라우저 상호작용이 필요해 **대화형 세션에서 사용자가 직접** 해야 한다.

## 2. 개발 워크플로우

혼자 개발하지만 GitHub에 공개·기록으로 남기므로 최소 규율을 지킨다.

### 브랜치 & 커밋

- `master`에 직접 커밋하지 않는다. 작업은 브랜치에서.
  - 이름: `feat/…`, `fix/…`, `docs/…`, `chore/…`
- 커밋 메시지: `<type>: <요약>` (한국어 OK). 예: `feat: marcap 로더 + point-in-time universe`.
- 커밋 전 `make check` (lint + typecheck + test) 통과.

### PR

- 작은 단위로. 한 PR = 한 관심사.
- CI(GitHub Actions) 통과 필수.
- 방법론에 영향 주는 변경(신호 채택, look-ahead 처리, 3분할 등)은 **ADR을 함께** 추가/갱신.

### 문서 규율

- **지침서(`foundation/PROJECT_GUIDELINES.md`) 변경은 실제 구현·데이터·실거래 경험 기반으로만** (§0.1,
  README 버전 관리 원칙). 머릿속 시뮬레이션으로 갱신하지 않는다.
- 지침서 변경 시 `archive/CHANGELOG-guidelines-v4.md`(2026-12-15 이후 변경 이력은 ADR)에 버전 엔트리, 상위 호환 유지.
- 구현 결정은 지침서가 아니라 **ADR**(`docs/adr/`)에 기록.

### Linear 연동

- 빌드 단계·TBD 항목은 Linear 이슈로 관리(인증 후). 이슈 ↔ 브랜치 이름/PR 연결.
- **주의:** Linear MCP는 이슈 관리(개발 보조)로만. 매매 실행 경로와 무관 (CLAUDE.md).

### 절대 하지 말 것

- 비밀정보(API 키·토큰) 커밋 (`.gitignore` + `.claude` deny로 막혀 있으나 항상 확인).
- 대용량 데이터(marcap parquet 등) 커밋.
- 방법론 가드레일 우회 (survivorship/look-ahead/3분할 — CLAUDE.md). 어기면 백테스트 전체 무효.

## 3. 수집 진단 로그 운영

적용일: 2026-11-10. 정본 구현은 `src/collection_logging.py`.

### 구성과 적용 범위

- `python-json-logger` 4.x(BSD-2-Clause)가 JSON 직렬화를 담당한다.
- Python 표준 `QueueHandler`, `QueueListener`, `RotatingFileHandler`를 사용한다.
- CLI와 웹의 공용 `scripts.update_data.run_update()`가 회차 시작/종료를 기록한다.
- KIS 공통 `KisClient.get()`의 모든 시도(성공/업무 실패/HTTP 실패/전송 예외)와
  `get_access_token()`의 캐시 사용/미스, `issue_token()`의 발급 시도/응답/결과를 기록한다.
- 다른 증권사 요청, 공통 클라이언트를 거치지 않는 직접 requests 호출,
  운영체제·브라우저 로그까지 수집하는 시스템은 아니다.
- 실행 중인 Python 프로세스에는 디스크 수정이 자동 적용된다고 보장하지 않는다.
  수집 종료 후 정상적인 서버 재시작이 필요하다. 이 변경 때문에 수집을 시작하거나
  실행 중 서버를 강제 종료하지 않는다.

### 저장과 조회

상세 기록은 Git에서 제외된 `data/logs/collection/` 아래에 UTF-8 JSONL로 저장한다.
한 줄이 하나의 이벤트다. 첫 이벤트가 발생할 때 자동으로 파일을 만든다.

파일명: `collection-<UTC 시작시각>-<PID>-<임의 ID>.jsonl`.
웹 서버, 별도 CLI 등 프로세스마다 파일을 분리해 동시 회전 충돌을 피한다.
시각은 UTC ISO 8601(`+00:00`)이다. 한국 시간은 9시간을 더한다.

기존 `data/derived/_update_log.jsonl`의 회차별 데이터 요약은 유지한다.
새 회차 요약에 `run_id`를 추가해 상세 기록과 연결한다.
웹 화면의 최근 120개 메모리 이벤트는 그대로이며, 파일 이력 조회/다운로드 UI는 추가하지 않았다.

PowerShell에서 최근 파일의 끝부분 보기:

```powershell
$latestLog = Get-ChildItem data/logs/collection -Filter '*.jsonl' |
    Sort-Object LastWriteTime -Descending | Select-Object -First 1
Get-Content -LiteralPath $latestLog.FullName -Tail 30
```

최근 파일에서 실패만 읽기:

```powershell
Get-Content -LiteralPath $latestLog.FullName | ForEach-Object { $_ | ConvertFrom-Json } |
    Where-Object { $_.severity -eq 'ERROR' } |
    Select-Object timestamp, event, endpoint, http_status, provider_code, run_id
```

### 이벤트와 해석

| 이벤트 | 주요 필드 | 답할 수 있는 질문 |
|---|---|---|
| `collection.started` | run_id, git_commit, git_dirty | 어느 회차, 어떤 커밋으로 실행했나? |
| `collection.finished` | ok, counts, error_type, dropped, write_errors | 회차가 정상 종료됐나, 로그 손실이 있었나? |
| `collection.progress` | phase, done, total | 어느 단계의 진행 콜백이 계속 발생했나? |
| `kis.request_succeeded/failed` | endpoint, tr_id, symbol(인식 가능한 경우), attempt, duration_ms, http_status, rt_cd, provider_code | 어느 조회부터 실패했나, 재시도가 있었나? |
| `kis.transport_failed` | error_type, duration_ms | HTTP 응답 전에 타임아웃 등 전송 예외가 났나? |
| `kis.token_cache_used/miss` | account_ref, expires_at, reason | 기존 토큰을 썼나, 왜 재발급 경로로 갔나? |
| `kis.token_issue_started/succeeded/failed` | account_ref, expires_at, error_type | 발급을 언제 시도하고 성공했나? |
| `kis.token_response` | http_status, content_type, redirect_path, provider_code | 토큰 발급에도 302나 API 오류가 발생했나? |

`account_ref`는 앱키의 SHA-256 앞 12자리로, 계좌번호나 앱키 원문이 아니다.
캐시 미스의 상세 원인(파일 없음/파일 손상/앱키 불일치)은 현재 묶어서 표시한다.
`git_dirty=true`는 미커밋 변경이 있다는 뜻이며, 당시 변경 내용의 복사본은 아니다.
진행 메시지는 자유 형식 문자열의 개인정보 유입을 피하기 위해 알려진 단계명과 숫자만 남긴다.
인식하지 못한 단계는 `other`로 표시한다.

회차 ID는 ContextVar로 관리하고, 수집기와 KIS 수집 스크립트의 스레드 풀은
작업 제출 시 문맥을 복사한다. 이전 회차에서 늦게 끝난 작업은 이전 ID를 유지하며,
관련 없는 웹 요청은 현재 수집 회차로 잘못 묶이지 않는다.
회차 밖에서 실행한 KIS 요청은 `run_id=null`이다. 별도 자식 프로세스 및 새로 추가한
일반 ThreadPoolExecutor에는 자동 전파되지 않는다.
예외로 회차가 먼저 종료된 경우 늦게 도착한 요청 기록은 파일에 남지만, 이미 출력된
종료 이벤트의 counts에는 포함되지 않는다. counts는 종료 이벤트 당시의 스냅샷이다.

### 보관 정책

- 파일당 10 MiB에서 회전하고 `.1`~`.5` 백업을 유지한다.
- 프로세스 실행 한 번당 현재 파일 포함 약 60 MiB 상한이다(마지막 레코드 크기만큼 차이 가능).
- 로거 초기화 시 수정 시각이 30일 지난 `collection-*.jsonl*` 파일을 정리한다.
- 정리는 초기화 시에만 실행된다. 오랫동안 켜둔 서버에서 매일 정리하는 작업은 없다.
- 압축/클라우드 업로드/외부 알림은 하지 않는다. 오래된 파일이나 회전 상한을 넘긴 기록은 복구할 수 없다.
- **전체 폴더의 절대 용량 상한은 아니다.** 재시작이 많으면 파일 묶음이 늘어난다.
  운영 중 폴더 크기를 확인하고, 필요하면 별도 보관 작업을 추가한다.
- 기존 `_update_log.jsonl` 요약 파일에는 이번 변경의 회전·보존 정책을 적용하지 않는다.

### 보안과 실패 시 동작

허용 목록에 있는 진단 필드만 기록한다. 요청 헤더·전체 파라미터·토큰 응답 본문·
서버 응답 원문·계좌번호·예외 문자열·스택의 지역변수는 기록하지 않는다.
인증 계층에서 알고 있는 앱키/시크릿/토큰 값도 문자열 필드에서 제거한다.
리다이렉트 주소는 경로만 저장하고 쿼리와 fragment는 버린다.
자유 형식 응답 원문을 저장하지 않으므로 `Page Unavailable`의 HTML 전체는 남지 않는다.

이 필터는 새 진단 채널에 적용된다. 기존 stdout·웹 진행 문구 등 모든 출력 경로의
보안 필터를 교체한 것은 아니다. 로그 폴더는 로컬 사용자 권한을 따르며 별도 암호화는 없다.

대기 큐는 최대 10,000건. 가득 차면 수집을 막지 않고 새 기록을 버리며 stderr에 알린다.
파일 생성/기록 실패도 stderr에 알리고 수집은 계속한다. 종료 이벤트의 `dropped`,
`write_errors`는 프로세스 누적 값이다. 디스크 자체가 기록 불가하면 그 종료 이벤트도
파일에 남길 수 없으므로 stderr 확인이 필요하다.
정상 회차 종료·프로세스 종료 시 큐를 비운다. 강제 종료·전원 차단에서는 마지막 기록이
손실될 수 있으며, fsync나 원격 복제에 의한 영속성 보장은 없다.
반복 오류를 생략하지 않고 각 시도를 기록한다. 파일 회전으로 저장량을 제한한다.

### 이 로그로 해결할 수 없는 것

- KIS의 방화벽/WAF/계정 정책 내부 판단: 302 발생 시점·범위는 확인해도 차단 사유는 KIS 확인 필요.
- HTTP 200과 `rt_cd=0`만으로 데이터 완전성 판단: 누락 날짜/중복/필드 차이는 별도 데이터 검증 필요.
- 과거 장애 복원: 적용 전에 저장되지 않은 상세 응답은 복원 불가.
- 당시 미커밋 소스 완전 재현: git_dirty만으로 어느 줄이 달랐는지는 알 수 없음.
- 모든 호출 경로의 원인 분석: 기록한 공통 KIS 경로 밖의 실패에는 별도 계측 필요.
- 완전한 무손실 감사 기록: 큐 포화, 디스크 장애, 강제 종료, 보존 기간 만료로 손실 가능.

공식 자료:
- https://github.com/nhairs/python-json-logger (BSD-2-Clause)
- https://nhairs.github.io/python-json-logger/latest/quickstart/
- https://docs.python.org/3.12/library/logging.handlers.html

### 적용 검증

- 전체 기존/신규 테스트 112개 통과. 신규 로그 테스트 10개 포함.
- 공통 로깅·KIS 인증·클라이언트 모듈 mypy 통과, 해당 모듈 및 신규 테스트 Ruff 통과.
- 오프라인 302 모의 응답으로 시작/실패/종료 JSONL을 실제 생성해 확인했다.
  종목·상태·경로는 유지되고 리다이렉트 쿼리의 토큰은 제거됐다.
- Python 리뷰에서 발견한 이전 회차 스레드의 ID 혼입 문제를 수정하고 재검토를 통과했다.
- 실제 KIS 호출·전체 재수집·기존 서버 강제 재시작은 이 로깅 적용 검증에서 수행하지 않았다.
