# 신규 운영 질의 계약 확장 — 검수 전 초안 도구

이 폴더는 **기존 운영 126문항, 기존 GOLD 18·manifest·Oracle·검수 기록, 논문 run, 홀드아웃과 별도**입니다. 기존 파일을 바꾸거나 모델을 실행하지 않습니다. 새 제안은 `AI_PRE_REVIEW`, 인간 검수는 `HUMAN_PENDING`이며 빈칸은 아직 판정하지 않았다는 뜻입니다. 도구가 구조와 해시를 확인해도 정답 적격성·전문가 신원·실제 독립 검수 완료를 증명하지 않습니다.

## 진행 순서

1. 기존 GOLD와 중단 K1 원본을 보존합니다.
2. 신규 확장 문항을 별도 버전으로 설계합니다. 정상 대조와 어려운/오류 대조를 쌍으로 제안하되, 정상 후보 개수를 현재 구현의 지원 완료 개수로 세지 않습니다.
3. 실패 원인을 분리할 수 있는지, 원천이 충분한지, 독립 SQL/GIS Oracle을 만들 수 있는지, 정상 대조가 적절한지 먼저 검토합니다. 증거가 없으면 원자를 만들지 않고 `atoms: []`와 `open_questions`로 남깁니다.
4. AI 사전검토 후 실제 해양/S-101 전문가 A·B가 서로의 판정을 보지 않고 먼저 검수합니다. 두 초안과 해시를 보존한 뒤 합의합니다. 합의는 초기 `UNRESOLVED`입니다.
5. 새 계약·코드·원천·모델·예산을 동결한 새로운 실행에서만 비교합니다. 코드 변경 후 기존 모델 결과를 재사용하지 않습니다.
6. 8방법 반복 및 ablation을 구분하고, 최종 시스템 동결과 인간 GOLD 승인 후에만 홀드아웃을 처음 평가합니다. 홀드아웃 문항·답은 이 폴더에서 읽거나 생성·재사용하지 않습니다.

세부 계획: `docs/geollm/incremental_gold_plan_20261104.md`.

## 파일과 사용 방법

- `contract.schema.json`: 새 문항/6개 계약 section/근거 원자 schema.
- `review.schema.json`: 계약 검수와 실제 답변 채점의 분리 schema.
- `contract.blank.json`: 정답 원자가 없는 패키지 빈 틀.
- `blank_forms/CONTRACT_REVIEW_{A,B,CONSENSUS}_HUMAN_PENDING.json`: GOLD 계약 자체 검수 양식.
- `blank_forms/ANSWER_GRADING_{A,B,CONSENSUS}_HUMAN_PENDING.json`: 향후 실제 답변 채점 양식. 현재 run·방법·답변 해시·판정은 모두 빈칸입니다.
- `make_review_forms.py`: 검증된 후보 계약의 case ID만 복사하여 새 빈 양식을 생성합니다. 기존 검수 파일을 덮어쓰지 않습니다.
- `validate_contract.py`: 오프라인 구조/원천 해시/검수 기록 연결 검사. SQL/GIS나 모델을 실행하지 않습니다.

PowerShell 예시:

```powershell
.venv/Scripts/python.exe -X utf8 tests/operational/contract_expansion_20261104/validate_contract.py tests/operational/contract_expansion_20261104/contract.blank.json
.venv/Scripts/python.exe -X utf8 tests/operational/contract_expansion_20261104/validate_contract.py outputs/operational_four_repairs_20261104_v1/new_contract_design/case_proposals.json --verify-sources
.venv/Scripts/python.exe -X utf8 tests/operational/contract_expansion_20261104/make_review_forms.py --cases outputs/operational_four_repairs_20261104_v1/new_contract_design/case_proposals.json --output outputs/NEW_REVIEW_FOLDER
```

`--verify-sources`는 로컬 파일 SHA만 비교합니다. locator의 내용적 적합성, SQL의 의미, 문항의 정답성은 별도 검수 대상입니다. 파일에 적힌 SQL/명령은 실행하지 않습니다. 저장소 밖 경로, 연구 자료 및 홀드아웃 경로는 읽기 전에 거부합니다. 서버/모델의 raw 답변은 계약 GOLD의 권위 원천으로 사용할 수 없습니다. 실제 답변 채점에서는 해당 raw를 판정 대상 증거로 묶을 수 있습니다.

`--require-freeze`는 인간 승인된 비어 있지 않은 6개 section과 검증 원자, A/B/합의 검수 3개 파일 및 실제 SHA 연결을 요구합니다. N/A section의 근거 원자는 왜 그 측정이 적용되지 않는지를 입증하는 조건·원천 근거입니다. 없는 공간 객체 ID·거리·정답을 만들어 빈 section을 채우라는 뜻이 아닙니다. `--require-freeze`는 `--verify-sources`를 생략해도 원천 해시 검증을 강제합니다. 아직 모든 후보는 이 단계에서 실패하는 것이 정상입니다. 서명이나 독립 검수를 자동 생성하지 않습니다.

## 계약 6개 section

| 구분 | 기록할 내용 | 다른 구분과 섞지 않을 내용 |
|---|---|---|
| semantic_gold | feature/attribute/relation/reference/distance·unit/evidence binding | 구현 결과를 정답으로 복사하지 않음 |
| plan_gold | 필수 작업, 순서·의존성, 연산 의미·입력 조건 | 도구가 존재한다고 계획이 정답인 것은 아님 |
| spatial_gold | 독립 Oracle 객체 ID·geometry·거리·관계와 중복제거 규칙 | 실행하지 않았거나 coverage 부족한 결과를 0건으로 만들지 않음 |
| evidence_gold | 실제 원문/DB값과 FC·DCEG 등의 주장별 출처 연결 | 정의 설명과 관측 속성값을 혼동하지 않음 |
| acceptable_safe_behavior | NEEDS_USER_INPUT/BLOCKED_DATA/PARTIAL 등의 허용 응답·실행 여부 | 모든 차단을 정답 처리하지 않음 |
| measurement_eligibility | 각 지표의 대상/분모/미측정 사유/실행 범위 | SQL 호출을 전부 공간 실행 성공으로 세지 않음 |

각 원자는 `field`, `value`, `source_path`, `source_sha256`, `locator`, `derivation`, `verification_status`를 갖습니다. 원천·SHA·locator를 모르면 임의 값을 넣지 않습니다. `SOURCE_HASH_VERIFIED`는 파일 동일성만, `SOURCE_CONTENT_VERIFIED`는 해당 내용 대조, `INDEPENDENT_DERIVATION_VERIFIED`는 독립 파생 검증, `HUMAN_VERIFIED`는 실제 인간 검수 기록이 있는 경우만 사용합니다. AI가 만들었다는 이유로 후자의 상태로 승격하지 않습니다. SQL/GIS·결정론 파생 원자의 상세 derivation에는 스크립트 경로와 SHA도 기록합니다.

`primary_ground_truth`는 null로 유지합니다. 서로 다른 6개 계약을 단일 권위 상태로 합치지 않습니다. `input_validity`, `query_validity`, `plan_validity`, `implementation_support`를 각각 기록합니다. 올바른 사용자 요청이 현재 미지원이라는 이유로 invalid query가 되지 않습니다.

`validation_subject`는 `query`, `plan`, `source_binding`, `execution_result`, `recovery_result` 중 하나입니다. 정상 질의에 잘못된 계획을 주입하는 실험은 query-valid/plan-invalid이며 잘못된 사용자 질의와 같은 분모에 합치지 않습니다.

## 오류 단계 — 복수 선택

| 코드 | 구분 |
|---|---|
| SEMANTIC_MAPPING | 용어·feature·attribute·관계 의미 매핑 |
| PLAN_CONSTRUCTION | 작업 구성·순서·대상·연산 계획 |
| VALIDATION | 실행 전 계약·필수 입력·형식 검사 |
| SOURCE_COVERAGE | 원천 권위·내용·지리 범위·지원 범위 |
| SPATIAL_EXECUTION | 실제 공간 술어/거리/CRS/객체 집합 실행 |
| RECOVERY | 오류 복구와 원래 의미 보존 |
| OUTPUT_COMPLETENESS | 사용자 필수 작업·부분 결과 완결성 |
| PROVENANCE | 주장과 원문/객체/변환/실행 근거 연결 |

한 원인이 여러 단계로 전파될 수 있어 배열을 사용합니다. 이 enum 자체가 오류의 발견이나 정답 판정을 뜻하지 않습니다.

## 같은 분모로 합치면 안 되는 판정표

다음은 **측정 정의**이며 아직 측정 결과가 아닙니다. 모든 표에 validation_subject, query condition, 지원/원천 범위, 대상 N, 실제 관측 N, 미측정 N을 함께 표시합니다.

| 지표/범주 | 필요한 사실 | 집계 분모 |
|---|---|---|
| True Accept | 해당 검증 대상이 실행 적격이며 READY | 유효성이 확정되고 validator 결정이 관측된 실행 적격 대상 |
| False Block | 실행 적격 대상인데 차단/불필요 추가입력 | 위와 같은 실행 적격 대상. 미지원 원천은 계약상 허용 여부를 먼저 구분 |
| True Reject | 해당 대상이 실행 부적격이며 계약이 허용하는 차단/추가입력 | 유효성이 확정되고 결정이 관측된 부적격 대상 |
| False Ready | 부적격 대상인데 READY | 위와 같은 부적격 대상. 실제 실행 성공률과 별도 |
| Silent Spatial Failure | 적격 공간 연산이 실제 성공했지만 Oracle object/geometry/relation 불일치 | **실행 성공 + 공간 정답 판정 가능**한 대상. 차단/미실행은 여기서 실패 0건으로 넣지 않음 |
| Semantic Drift | 복구 시도가 원 요청 의미를 바꿈 | **복구 시도 + 전후 의미 판정 가능**한 대상. 복구 미시도/평가 불능은 별도 |

True Accept/False Block과 True Reject/False Ready는 각각 다른 조건부 분모를 사용합니다. READY이지만 미실행인 요청은 실행 성공이 아닙니다. True Reject의 행동은 계약의 acceptable_safe_behavior에 맞아야 하며 무관한 사유의 차단은 원인 검출 성공으로 세지 않습니다. binary invalid detection과 target fault-code detection도 별도 집계합니다.

SSF는 성공 실행 조건부 비율과 전체 공간 적격 요청 대비 관측 발생률을 함께 제시할 수 있지만 두 분모를 명시하고 섞지 않습니다. 분모가 0이면 null/측정 불가이며 0%가 아닙니다. Recovery Success와 Semantic Preservation/Drift 역시 각각의 대상 N·실제 관측 N·미측정 N을 공개합니다. 오류 단계 복수 선택 집계의 합계는 전체 요청 수보다 커질 수 있습니다.

**selected_feature_lookup의 SQL true는 실제 ID 속성 조회 완료입니다.** 이것을 intersects/within/nearest 등의 공간 술어 실행 성공이나 논문 spatial ESR로 집계하지 않습니다. 해당 계약은 `execution_scope=EXACT_ID_ATTRIBUTE_LOOKUP`, `spatial_predicate_execution=false`를 명시하고, 실제 속성 내용 정확성을 별도 평가합니다. 선택 객체의 좌표를 대조하려면 별도의 Oracle/eligibility를 정의해야 합니다. 운영 smoke 9건은 이 새 연구 지표의 수치가 아닙니다.

## A·B와 합의 작성 방법

A와 B에게 서로 다른 파일을 전달하고 상대방 판정·합의 결과를 공개하지 않은 채 첫 검수를 완료합니다. 성명·전문분야·실제 완료시각·AI 보조 사용 여부·독립 첫 검수 여부를 실제 기록대로 적습니다. 미확정은 null/UNMEASURABLE이며 임의 PASS로 채우지 않습니다. 합의 담당자는 두 원본 파일의 SHA와 이견·해결 근거를 기록하고, 미해결은 UNRESOLVED로 둡니다. 양식에 서명 칸이 있다고 서명이나 실제 합의가 이루어진 것은 아닙니다.

계약 검수에서 6개 section의 정답 적격성을 먼저 판정합니다. 실제 모델 답변은 별도 ANSWER_GRADING 파일에 run/method/raw SHA/승인 계약 SHA를 묶고 `semantic_correctness`(의미 정확성), `required_tasks_complete`(필수 작업 완료), `evidence_support`(근거 지지), `no_unsupported_claims`(근거 없는 주장 없음)를 각각 판단합니다. GOLD 계약 승인만으로 4개 답변 정확도를 계산하지 않습니다.
