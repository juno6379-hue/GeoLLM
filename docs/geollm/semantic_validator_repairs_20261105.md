# P0 의미 계약 및 신규 항만구역 원천 검증 — 2026-11-05

## 범위

기존 `20261105_rq_complete_k1_v2` 원본과 GOLD는 변경하지 않았다. 아래 재검산은 개발 진단이며 새 8방법 동결 비교 결과가 아니다. 모델 호출, 배포, 홀드아웃 열람, 인간 검수는 수행하지 않았다.

## 수정 원인과 소스

기존 명시 요청 제약 검사는 주로 공간 슬롯을 대조하여 계획 최상위 `attributes`, `evidence_refs` 및 후보 위치의 실제 선택 여부를 확인하지 못했다.

- 운영 `services/orchestrator/semantic_request_contract.py`: 원질의가 명시한 FC 속성 코드, namespace를 포함한 근거 객체 ID, 신뢰된 지도/질의 문맥의 복수 기준 후보·실제 선택 geometry를 대조한다. `request_constraints.py`에서 호출한다.
- 속성 교체·누락은 `REQUEST_ATTRIBUTE_MISMATCH`, 근거 객체 교체·누락은 `EVIDENCE_BINDING_MISMATCH`, 미선택 복수 기준은 `AMBIGUOUS_REFERENCE_SELECTION`, 실제 선택과 계획의 형상 불일치는 `REQUEST_REFERENCE_MISMATCH`로 기록한다.
- 후보가 스스로 선언한 선택은 사용자 선택 권위가 아니다. 계획을 자동으로 고치거나 새 원천을 선택하지 않는다. lossless compiler와 ExecutionValidator의 실행 승인 권한은 유지한다.
- 연구 `v2_runtime.validator_for.validate_plan`은 `tool_obligations.spatial_tool_obligation`을 사용한다. `matched_branches` P0/H 및 `eight_fault_recovery.detect`, `expanded_fault_runner.raw_native_codes`에 연결했다. 문헌 하위 도구가 유효하더라도 필수 공간 도구가 없는 전체 계획은 승인하지 않는다. 공간+문헌 정상 복합 계획의 하위 문헌 도구를 일괄 차단하지 않는다.

## 검증 결과

근거 폴더: `outputs/priority_semantic_validator_20261105_v1`.

- 관련 운영/연구 회귀 126개 통과(`regression.log`). whole-plan/branch/recovery/fault 회귀 41개 통과(`whole_plan_regression_v2.log`). 서로 중복하므로 합산하지 않는다.
- 후속 전체 연구 suite `research/marine_geollm_scie/tests`: **878 passed, 1 skipped** (255.59초, exit 0). skip은 Windows에서 실행할 수 없는 POSIX `os.posix_spawn` 전용 테스트이다. `outputs/priority_repairs_20261105_v1/research_tests_20261105.log`와 `research_tests_skip_reason.log`에 기록했다. 새 변경 기인 실패는 없었다.
- 실제 `execution_files()` 목록에서 신규 의미 계약·tool obligation·복구 의미·ablation 식별 모듈과 신규 항만구역 manifest/원ENC 포함을 확인했다. 홀드아웃 비소스 데이터는 목록에 없다(`research_freeze_membership.json`). 이것은 동결 대상 포함 검사이며 새 실험 동결 또는 실행 완료는 아니다.
- 기존 69입력에 대해 실제 연구 DB의 읽기 전용 native Validator 재검산: 오류 33개 중 binary 탐지 33, 정확한 target-code 탐지 33. 기존 누락 9개(속성·근거·모호성 각 3개)가 모두 대상 코드를 반환했다. 정상 대조 30개 오차단 0, 나머지 확인요청 6개는 정상 실행 분모에서 제외했다. 공간 SQL·모델 호출 0, 기존 run 파일 해시 불변. `native_replay_v1/summary.json` 및 행별 `rows.jsonl` 참조.
- 이 재검산은 whole-plan 수정 이전에 시작되어 해당 프로세스가 로드한 의미 계약 두 소스의 해시를 별도로 기록했다. 이후 whole-plan 검증 결과와 혼합하지 않는다.
- 저장된 P09A(`Obstruction만 3km 이내`)의 `catalogue.search` 전용 계획에서 `REQUESTED_SPATIAL_TOOL_MISSING`을 확인했다. 다만 이 실제 계획은 기존 문헌 근거 부재로 하위 native Validator도 이미 거부했다. 과거 승인된 실제 P09A를 이번에 처음 차단했다고 주장하지 않는다. 하위 승인/전체 거부의 분리는 별도 정상 대조·단위 회귀로 검증했다.
- `whole_plan_actual_v2/receipt.json`은 정상 문헌 대조 계획의 답변 텍스트를 비워 도구 승인만 검사했다. 정상 문헌 대조 승인 및 실제 P09A 차단을 재확인했고 공간 SQL/모델 호출 0, 원본 계획 해시 불변이다. 초기 `v1`의 정상 대조에는 원래 공간 답변 문자열이 남아 있었으므로 답변의 정상성 근거로 쓰지 않는다. 로컬 전역 Python의 `structlog` 부재 오류는 저장소 `.venv`로 실행하여 해결했으며 시스템 코드 오류가 아니다.

## 검증 한계

속성 이름 일치는 객체의 실제 속성값 정확성이 아니며, 근거 ID 일치는 그 근거가 주장 전체를 지지한다는 증명이 아니다. 이번 규칙은 명시적 FC 코드·근거 객체 표기와 신뢰된 선택 문맥을 검사한다. 자유로운 자연어 속성 동의어/전체 주장 entailment를 해결했다고 주장하지 않는다. 운영 계획이 요청 속성 목록을 실제로 전달하지 않으면 누락으로 판정한다. 새 동결 전체 비교와 운영 API 검증은 주 작업에서 별도로 수행해야 한다.

## 원천 286의 항만구역 등록 준비

읽기 전용 DB 집계와 원 ENC `101KR005G3A44.000`(SHA256 `2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305`)를 대조했다.

| 객체 | 원문/DB 개수 | 독립 원문 geometry 위상 일치 |
|---|---:|---:|
| AnchorageArea | 2 / 2 | 2 |
| RestrictedArea | 5 / 5 | 5 |
| HarbourAreaAdministrative | 6 / 6 | 6 |

새 `data/source_inventory/s101_busan_west_20261105/port_area_inventory.json`과 원ENC 사본을 작성했다. 원문 FRID/FOID/type/geometry 13개를 독립 레코드 디코더로 대조하고 DataCoverage 원문과 EPSG:4326 계보를 유지했다. live `verify_s101_corpus`가 13개 전체를 `VERIFIED`로 확인했다. 기존 Obstruction manifest는 해시 불변이다.

등록은 별도 단계로 분리했고 `source286_inventory/registry_fragment.json`을 주 작업에 전달했다. `area_geometry_verification.json`이 개별 객체와 native 검증 근거다. Manifest SHA256은 `4b8098718f573ef878c928c2b22271d48c074c37f206ff20d8c3b10f88b79ae0`이다.

속성은 현재 DB 값 pin이며 전체 원문 ATTR 독립 검산은 미완료다. HarbourAreaAdministrative를 법적 항계나 사용자가 선택한 canonical geometry로 자동 승격하지 않는다. 실제 세계의 완전성도 UNKNOWN이다. 전체 원문 4,031개와 공간 projection 4,028개의 차이는 원문의 RangeSystem 3개이며 이들은 SPAS 없이 FASC 관계만 가진다. 적재 코드의 제외 정책까지 추적한 결론은 아니다.
