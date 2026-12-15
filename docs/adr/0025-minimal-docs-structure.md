# ADR-0025: 문서 구조를 최소로 줄인다

- **상태:** 수락
- **날짜:** 2026-12-15
- **관련:** 프로젝트 지침 원칙 2·5·10 (2026-12-14 개정), ADR 번호는 0001~0024를 유지하고 0025부터 이어 쓴다

## 맥락 (Context)

`docs/`가 폴더 8개, 파일 49개였다. 폴더 하나에 파일 하나만 든 곳(`operations/`)이 있었고,
README가 4개라 안내가 겹쳤다. 지침서 버전 이력(CHANGELOG)과 작업 대장(PROGRESS)은 2026-09-15
이후 갱신이 없었다. 변경 기록은 CHANGELOG 한 파일이 아니라 ADR 한 건당 파일 하나로 쓰기로 했다.

## 검토한 선택지 (Options)

- 지금 구조를 유지한다: 찾기 어려운 상태가 계속된다.
- 파일을 지운다: 지침 원칙 2(의심스러우면 살린다)에 어긋난다.
- 중간 폴더를 없애고 병합·보관한다: 내용이 사라지지 않고 폴더만 줄어든다. 이 안을 택했다.
- `PROJECT_GUIDELINES.md`를 주제별로 쪼갠다: 링크가 많이 바뀌고 디테일 손실 위험이 있어 보류했다.

OpenSpec에서는 "유효한 문서와 끝난 문서를 따로 둔다"는 점만 가져왔다. Spec Kit의 변경별 폴더는 혼자 쓰기에 무거워 가져오지 않았다.

## 결정 (Decision)

- `development/`(2개)와 `operations/`(1개)는 `docs/DEVELOPMENT.md` 한 파일의 1~3장으로 병합한다.
- `project/CHANGELOG.md`는 `archive/CHANGELOG-guidelines-v4.md`, `project/PROGRESS.md`는 `archive/PROGRESS-ledger-2026-09.md`로 옮긴다(`git mv`).
- `research/README.md`는 `docs/README.md`의 "연구 문서 흐름" 절로 병합한다.
- `research/kis-302-provider-enquiry-draft.md`는 `2026-11-09-kis-collection-audit.md` 끝 부록으로 병합한다.
- 병합한 문서는 원문을 그대로 두고 제목 단계만 낮췄다. 삭제한 내용은 없다.

## 결과 (Consequences)

- 폴더 8개 → 6개, 파일 49개 → 45개(ADR 2건 추가 전 기준).
- `src/collection_logging.py` 독스트링이 옛 경로 `docs/operations/collection-logging.md`를 가리킨다. 코드는 이 변경에서 고치지 않았으므로 코드 담당 작업에서 `docs/DEVELOPMENT.md`로 바꿔야 한다.
- 이후 변경 이력은 ADR로 쓴다. `archive/`의 두 파일은 더 갱신하지 않는다.

## 미해결 (Open questions)

- `PROJECT_GUIDELINES.md` 분할 여부(보류).
