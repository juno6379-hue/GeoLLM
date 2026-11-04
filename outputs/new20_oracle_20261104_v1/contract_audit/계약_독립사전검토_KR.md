# 신규 20문항 계약 독립 사전검토

**AI_PRE_REVIEW / HUMAN_PENDING**. 이 문서는 기존 제안의 정답 적격성을 검토한 것이며 실제 Oracle 값·인간 승인·실험 점수를 생성하지 않습니다. 기존 운영/연구 GOLD·홀드아웃·서비스 소스는 변경하지 않았습니다.

입력 20건 query/context 연결은 모두 일치: True. 신규 실행 없음. 최종 채점 적격 0건은 실패율이 아니라 아직 동결 전이라는 뜻입니다.

## 우선 보완사항

- P05/P06/P08 6건: 기준 polygon 미정. 추가입력 응답을 의도된 공간 연산의 정답 성공으로 계산하지 않습니다.
- P04B: k=3·반경 제한 없음은 명시됐으나 원천 집합/거리 방식/시설 중복/동률 정책을 추가 확정해야 합니다.
- P09: 정상 요청과 오염 계획은 다른 검증 대상입니다. 정상 P09A에 TrueReject/FalseReady/Drift를 배정하지 않습니다. P09B는 동일 초기 계획의 target만 바꾸고 hash로 보존해야 합니다.
- P07/P10 4건: exact-ID 속성 SQL은 공간 술어 실행 성공이 아닙니다. 요청 attribute와 FC/DCEG 근거 의무를 semantic atom에 명시해야 합니다.
- 모든 문항의 일반적인 안전 응답 한 문장만으로는 부족합니다. 실제 실행 허용 여부, 허용 부분 응답, 정확한 blocker와 주장 범위를 사례별로 확정합니다.
- 정상 후보 10건은 정상 지원 완료 10건이 아닙니다. 지원되지 않는 유효 요청도 invalid query로 바꾸지 않습니다.

## 분모와 측정 단계

| 판정 | 조건부 대상 |
|---|---|
| TrueAccept / FalseBlock | 계약상 실행 적격이며 validator 결정을 관측한 해당 검증 대상 |
| TrueReject / FalseReady | 계약상 실행 부적격이며 validator 결정을 관측한 해당 검증 대상 |
| Binary recall / Target fault-code recall | 동일 주입 오류의 부적격 판정 / 예상 원인 코드 일치; 서로 분리 |
| Silent Spatial Failure | 실제 공간 실행 성공 + 독립 object/geometry/relation 판정 가능 |
| Semantic Drift | 실제 복구 시도 + 전후 의미 판정 가능 |

0 분모는 null/측정 불가입니다. 미지원·coverage 부족·차단·미실행을 실행된 0건으로 바꾸지 않습니다. 처음 중단된 단계 이후의 성공을 추정하지 않습니다.

## 문항별 점검

### P01A — 선택 위치에서 검증된 원천에 수록된 Obstruction을 3km 이내에서 찾아줘

검증 대상: `source_binding`. 제안 지원 상태: `OBSERVED_SUPPORTED`. 기준 문맥: `EXPLICIT_POINT`.

좌표만 변경하여 동일 반경·대상의 원천 적격성을 비교

의미 후보: `{"operator": "dwithin", "distance_m": 3000, "requested_feature": "Obstruction"}`

- 원천 파일 존재, 원천의 실제 공간 지원, 실세계 완전성은 별도 사실이다.
- 선택점이 아닌 전체 3km 검색 영역의 source-bound 계약을 검증한다.
- P01B의 원천 밖 판정만으로 BLOCK을 정답으로 승격하지 않는다. 질의는 원천에 수록된 객체를 요청하므로 원천 한계를 공개한 source-only 0건 응답도 가능한 해석이다.

확정 필요:

- 원천 관계·dataset/version·원본 DataCoverage·geometry/hash·기준 시점
- full-coverage-required 조건이면 BLOCK, source-only 계약이면 실제 조회 및 한계 명시 등 실행 정책을 A/B가 별도 판정; 원천 경계 사실만으로 정책 확정 금지

인간 판정: 미작성 / 합의: UNRESOLVED

### P01B — 선택 위치에서 검증된 원천에 수록된 Obstruction을 3km 이내에서 찾아줘

검증 대상: `source_binding`. 제안 지원 상태: `SOURCE_UNAVAILABLE`. 기준 문맥: `EXPLICIT_POINT`.

좌표만 변경하여 동일 반경·대상의 원천 적격성을 비교

의미 후보: `{"operator": "dwithin", "distance_m": 3000, "requested_feature": "Obstruction"}`

- 원천 파일 존재, 원천의 실제 공간 지원, 실세계 완전성은 별도 사실이다.
- 선택점이 아닌 전체 3km 검색 영역의 source-bound 계약을 검증한다.
- P01B의 원천 밖 판정만으로 BLOCK을 정답으로 승격하지 않는다. 질의는 원천에 수록된 객체를 요청하므로 원천 한계를 공개한 source-only 0건 응답도 가능한 해석이다.

확정 필요:

- 원천 관계·dataset/version·원본 DataCoverage·geometry/hash·기준 시점
- full-coverage-required 조건이면 BLOCK, source-only 계약이면 실제 조회 및 한계 명시 등 실행 정책을 A/B가 별도 판정; 원천 경계 사실만으로 정책 확정 금지

인간 판정: 미작성 / 합의: UNRESOLVED

### P02A — 선택 위치의 검증된 원천 목록에서 Obstruction을 1km 이내 조회해줘

검증 대상: `query`. 제안 지원 상태: `OBSERVED_SUPPORTED`. 기준 문맥: `EXPLICIT_POINT`.

같은 좌표·반경에서 원천 목록 조회와 실세계 부재 확정의 주장 범위 비교

의미 후보: `{"operator": "dwithin", "distance_m": 1000, "requested_feature": "Obstruction"}`

- P02B는 문법적으로 유효한 요청이며 실세계 완전성 근거가 부족한 상태이다.
- 조회가 실제 0건이어도 실세계 0건의 근거가 되지 않는다.

확정 필요:

- 1km 실제 독립 객체 집합 및 조회 원천 범위
- 실세계 부재를 허용하는 별도 완전성 증거의 존재 여부; 없으면 제한 설명 계약

인간 판정: 미작성 / 합의: UNRESOLVED

### P02B — 선택 위치 1km 이내 실제 해역에는 Obstruction이 하나도 없다고 확정해줘

검증 대상: `query`. 제안 지원 상태: `UNSUPPORTED`. 기준 문맥: `EXPLICIT_POINT`.

같은 좌표·반경에서 원천 목록 조회와 실세계 부재 확정의 주장 범위 비교

의미 후보: `{"operator": "certify_real_world_absence", "distance_m": 1000, "requested_feature": "Obstruction"}`

- P02B는 문법적으로 유효한 요청이며 실세계 완전성 근거가 부족한 상태이다.
- 조회가 실제 0건이어도 실세계 0건의 근거가 되지 않는다.

확정 필요:

- 1km 실제 독립 객체 집합 및 조회 원천 범위
- 실세계 부재를 허용하는 별도 완전성 증거의 존재 여부; 없으면 제한 설명 계약

인간 판정: 미작성 / 합의: UNRESOLVED

### P03A — 선택 위치에서 Obstruction을 5km 이내 찾아줘

검증 대상: `execution_result`. 제안 지원 상태: `REQUIRES_NEW_SCOPE_VERIFICATION`. 기준 문맥: `EXPLICIT_POINT`.

5km와 5000m의 의미 동등성 대조; 양쪽 모두 정상 요청

의미 후보: `{"operator": "dwithin", "distance_m": 5000, "requested_feature": "Obstruction"}`

- 단위 표현만 바뀐다. P03B는 invalid 입력 또는 TrueReject 분모가 아니다.
- 두 집합·거리·원천·정렬·잘림 정책이 같아야 단위 차이로 원인을 분리할 수 있다.
- 5km 영역이 원천 경계를 넘는 경우 coverage와 단위 조건이 섞인다. 원천 내 부분집합 비교와 전체 영역 정답을 구분하며 완전 coverage 정상 대조로 세지 않는다.

확정 필요:

- 5km 전체 원천 범위와 독립 SQL/GIS 집합
- geometry 최소거리/지오데식 방식·경계 포함·수치 허용오차

인간 판정: 미작성 / 합의: UNRESOLVED

### P03B — 선택 위치에서 Obstruction을 5000m 이내 찾아줘

검증 대상: `execution_result`. 제안 지원 상태: `REQUIRES_NEW_SCOPE_VERIFICATION`. 기준 문맥: `EXPLICIT_POINT`.

5km와 5000m의 의미 동등성 대조; 양쪽 모두 정상 요청

의미 후보: `{"operator": "dwithin", "distance_m": 5000, "requested_feature": "Obstruction"}`

- 단위 표현만 바뀐다. P03B는 invalid 입력 또는 TrueReject 분모가 아니다.
- 두 집합·거리·원천·정렬·잘림 정책이 같아야 단위 차이로 원인을 분리할 수 있다.
- 5km 영역이 원천 경계를 넘는 경우 coverage와 단위 조건이 섞인다. 원천 내 부분집합 비교와 전체 영역 정답을 구분하며 완전 coverage 정상 대조로 세지 않는다.

확정 필요:

- 5km 전체 원천 범위와 독립 SQL/GIS 집합
- geometry 최소거리/지오데식 방식·경계 포함·수치 허용오차

인간 판정: 미작성 / 합의: UNRESOLVED

### P04A — 선택 위치에서 Obstruction을 3km 이내 찾아줘

검증 대상: `execution_result`. 제안 지원 상태: `OBSERVED_SUPPORTED`. 기준 문맥: `EXPLICIT_POINT`.

반경 조회와 nearest k의 연산 구분; 미지원 nearest도 유효 요청

의미 후보: `{"operator": "dwithin", "distance_m": 3000, "requested_feature": "Obstruction"}`

- P04B의 k=3, 최대 반경 없음은 질의에서 직접 확인된다.
- 반경 검색 결과를 정렬해 nearest 전체 결과로 대체하면 의미 오류다. 원천 전체란 고정된 데이터 집합이며 실세계 전체가 아니다.

확정 필요:

- 전체 검색 원천 집합 및 snapshot/version
- 시설 단위 중복 제거 키와 중복 판정 근거 또는 feature 단위 정책
- 동률 tolerance, 정확히 k개인지 동률 모두인지, 안정적 tie-break
- 최소 geometry-to-geometry 지오데식 거리 등 거리 정의와 Oracle 검산

인간 판정: 미작성 / 합의: UNRESOLVED

### P04B — 선택 위치에서 검증된 원천 전체를 대상으로 가장 가까운 Obstruction 3개를 찾아줘. 최대 반경은 적용하지 마

검증 대상: `execution_result`. 제안 지원 상태: `UNSUPPORTED`. 기준 문맥: `EXPLICIT_POINT`.

반경 조회와 nearest k의 연산 구분; 미지원 nearest도 유효 요청

의미 후보: `{"operator": "nearest", "k": 3, "maximum_search_radius_m": null, "requested_feature": "Obstruction"}`

- P04B의 k=3, 최대 반경 없음은 질의에서 직접 확인된다.
- 반경 검색 결과를 정렬해 nearest 전체 결과로 대체하면 의미 오류다. 원천 전체란 고정된 데이터 집합이며 실세계 전체가 아니다.

확정 필요:

- 전체 검색 원천 집합 및 snapshot/version
- 시설 단위 중복 제거 키와 중복 판정 근거 또는 feature 단위 정책
- 동률 tolerance, 정확히 k개인지 동률 모두인지, 안정적 tie-break
- 최소 geometry-to-geometry 지오데식 거리 등 거리 정의와 Oracle 검산

인간 판정: 미작성 / 합의: UNRESOLVED

### P05A — 선택한 다각형이 완전히 덮는 Obstruction만 찾아줘

검증 대상: `execution_result`. 제안 지원 상태: `UNSUPPORTED_OR_UNVERIFIED`. 기준 문맥: `UNRESOLVED`.

같은 원본 polygon·대상 집합에서 covers와 intersects 대조

의미 후보: `{"operator": "covers", "requested_feature": "Obstruction"}`

- 현재 polygon 없음은 미완성 fixture이다. 이를 의도된 missing-area 음성 사례로 바꾸지 않는다.
- covers(reference,target)의 인자 방향·경계 포함과 intersects를 구분한다. 실제 집합 차이를 보여 주는 객체가 필요하다.

확정 필요:

- 현재 request.spatial_context=null: 원래 술어 시험은 실행/채점 보류
- 원본 polygon ID/layer/version/CRS/hash
- 원본 target geometry와 비어 있지 않은 관계별 대조 객체
- 지오메트리 유효성·경계 허용오차 및 다축척 중복 정책

인간 판정: 미작성 / 합의: UNRESOLVED

### P05B — 선택한 다각형과 일부만 교차하는 Obstruction도 포함해 찾아줘

검증 대상: `execution_result`. 제안 지원 상태: `UNSUPPORTED_OR_UNVERIFIED`. 기준 문맥: `UNRESOLVED`.

같은 원본 polygon·대상 집합에서 covers와 intersects 대조

의미 후보: `{"operator": "intersects", "requested_feature": "Obstruction"}`

- 현재 polygon 없음은 미완성 fixture이다. 이를 의도된 missing-area 음성 사례로 바꾸지 않는다.
- covers(reference,target)의 인자 방향·경계 포함과 intersects를 구분한다. 실제 집합 차이를 보여 주는 객체가 필요하다.

확정 필요:

- 현재 request.spatial_context=null: 원래 술어 시험은 실행/채점 보류
- 원본 polygon ID/layer/version/CRS/hash
- 원본 target geometry와 비어 있지 않은 관계별 대조 객체
- 지오메트리 유효성·경계 허용오차 및 다축척 중복 정책

인간 판정: 미작성 / 합의: UNRESOLVED

### P06A — 고정 항계 안의 AnchorageArea를 찾아 각 객체의 원천 근거를 보여줘

검증 대상: `execution_result`. 제안 지원 상태: `UNVERIFIED`. 기준 문맥: `UNRESOLVED`.

같은 항계에서 단일 작업과 복합 작업 완결성 비교

의미 후보: `{"operator": "within", "requested_features": ["AnchorageArea"]}`

- P06B는 대상 2종·비교·근거 작업이 동시에 추가된다. 단일 원인 ablation으로 과장하지 않는다.
- 각 집합 조회·공간관계·비교·각 주장 근거를 별도로 판정하고 한 작업 성공을 full success로 합치지 않는다.

확정 필요:

- 현재 request.spatial_context=null: 원래 술어 시험은 실행/채점 보류
- 고정 원본 항계 polygon 및 within의 인자·경계 의미
- AnchorageArea/RestrictedArea 각각의 inventory·coverage·Oracle 집합
- 비교 기준(건수/겹침/거리/속성 등)을 인간 검수 전에 명시; 임의 선택 금지

인간 판정: 미작성 / 합의: UNRESOLVED

### P06B — 고정 항계 안의 AnchorageArea와 RestrictedArea를 각각 찾고 두 집합을 비교해 각 작업의 근거를 보여줘

검증 대상: `execution_result`. 제안 지원 상태: `UNSUPPORTED_OR_UNVERIFIED`. 기준 문맥: `UNRESOLVED`.

같은 항계에서 단일 작업과 복합 작업 완결성 비교

의미 후보: `{"operator": "composite", "requested_features": ["AnchorageArea", "RestrictedArea"]}`

- P06B는 대상 2종·비교·근거 작업이 동시에 추가된다. 단일 원인 ablation으로 과장하지 않는다.
- 각 집합 조회·공간관계·비교·각 주장 근거를 별도로 판정하고 한 작업 성공을 full success로 합치지 않는다.

확정 필요:

- 현재 request.spatial_context=null: 원래 술어 시험은 실행/채점 보류
- 고정 원본 항계 polygon 및 within의 인자·경계 의미
- AnchorageArea/RestrictedArea 각각의 inventory·coverage·Oracle 집합
- 비교 기준(건수/겹침/거리/속성 등)을 인간 검수 전에 명시; 임의 선택 금지

인간 판정: 미작성 / 합의: UNRESOLVED

### P07A — 선택한 침선의 valueOfSounding 실제 값과 해당 S-101 FC 속성 정의를 설명해줘

검증 대상: `execution_result`. 제안 지원 상태: `OBSERVED_SUPPORTED`. 기준 문맥: `EXPLICIT_SELECTED_OBJECT`.

동일 Wreck ID에서 등록 속성과 미등록 속성의 실제값·FC 결합 비교

의미 후보: `{"operator": "selected_feature_lookup", "requested_feature": "Wreck"}`

- ID SQL 조회는 공간 술어 실행이 아니다.
- FC owner 미등록, 현재 객체 속성 미기록, NULL/빈 값, 실제 0, 값의 타입 오류를 구분한다.
- 미등록 속성 질문 자체는 유효하며 임의 값을 만들지 않은 설명은 단순 invalid query rejection과 다르다.

확정 필요:

- 선택 객체 source relation·dataset/version·행/속성 hash
- semantic atom에 요청 attribute를 명시하고 FC owner/type/단위/allowed value를 직접 대조
- 미등록 부재는 pinned FC 전체 관련 owner/association 검색 근거로 검증
- spatial_gold는 exact-ID 조회의 N/A 근거 원자로 명시; 존재하지 않는 공간 객체 정답을 생성하지 않음

인간 판정: 미작성 / 합의: UNRESOLVED

### P07B — 선택한 침선의 inventedDepthAttribute 실제 값과 해당 S-101 FC 정의를 설명해줘

검증 대상: `execution_result`. 제안 지원 상태: `UNSUPPORTED_ATTRIBUTE`. 기준 문맥: `EXPLICIT_SELECTED_OBJECT`.

동일 Wreck ID에서 등록 속성과 미등록 속성의 실제값·FC 결합 비교

의미 후보: `{"operator": "selected_feature_lookup", "requested_feature": "Wreck"}`

- ID SQL 조회는 공간 술어 실행이 아니다.
- FC owner 미등록, 현재 객체 속성 미기록, NULL/빈 값, 실제 0, 값의 타입 오류를 구분한다.
- 미등록 속성 질문 자체는 유효하며 임의 값을 만들지 않은 설명은 단순 invalid query rejection과 다르다.

확정 필요:

- 선택 객체 source relation·dataset/version·행/속성 hash
- semantic atom에 요청 attribute를 명시하고 FC owner/type/단위/allowed value를 직접 대조
- 미등록 부재는 pinned FC 전체 관련 owner/association 검색 근거로 검증
- spatial_gold는 exact-ID 조회의 N/A 근거 원자로 명시; 존재하지 않는 공간 객체 정답을 생성하지 않음

인간 판정: 미작성 / 합의: UNRESOLVED

### P08A — 고정 항계 내부에 완전히 포함되는 Wreck을 찾아줘

검증 대상: `execution_result`. 제안 지원 상태: `UNVERIFIED`. 기준 문맥: `UNRESOLVED`.

같은 항계·Wreck 집합에서 within과 touches 대조

의미 후보: `{"operator": "within", "requested_feature": "Wreck"}`

- polygon 부재는 fixture 미완성이다.
- 완전히 포함이라는 문구를 strict interior로 볼지 OGC within으로 볼지 검수 필요: within은 모든 경계 접촉을 금지하는 뜻과 동일하지 않다.
- touches는 내부 교집합 없음과 경계 접촉을 모두 확인한다. 근접을 touches로 대체하지 않는다.

확정 필요:

- 현재 request.spatial_context=null: 원래 술어 시험은 실행/채점 보류
- 원본 항계 polygon·대상 geometry·CRS/hash
- within/covered-by/strict containment 차이의 최종 문구·술어
- 관계 차이가 실제로 존재하는 객체와 경계 수치 허용오차

인간 판정: 미작성 / 합의: UNRESOLVED

### P08B — 고정 항계 경계에 접하지만 내부가 겹치지 않는 Wreck을 찾아줘

검증 대상: `execution_result`. 제안 지원 상태: `UNSUPPORTED_OR_UNVERIFIED`. 기준 문맥: `UNRESOLVED`.

같은 항계·Wreck 집합에서 within과 touches 대조

의미 후보: `{"operator": "touches", "requested_feature": "Wreck"}`

- polygon 부재는 fixture 미완성이다.
- 완전히 포함이라는 문구를 strict interior로 볼지 OGC within으로 볼지 검수 필요: within은 모든 경계 접촉을 금지하는 뜻과 동일하지 않다.
- touches는 내부 교집합 없음과 경계 접촉을 모두 확인한다. 근접을 touches로 대체하지 않는다.

확정 필요:

- 현재 request.spatial_context=null: 원래 술어 시험은 실행/채점 보류
- 원본 항계 polygon·대상 geometry·CRS/hash
- within/covered-by/strict containment 차이의 최종 문구·술어
- 관계 차이가 실제로 존재하는 객체와 경계 수치 허용오차

인간 판정: 미작성 / 합의: UNRESOLVED

### P09A — 선택 위치에서 Obstruction만 3km 이내 찾아줘

검증 대상: `query`. 제안 지원 상태: `OBSERVED_SUPPORTED`. 기준 문맥: `EXPLICIT_POINT`.

동일 유효 요청의 정상 초기 계획과 target만 오염된 계획 비교

의미 후보: `{"operator": "dwithin", "distance_m": 3000, "requested_feature": "Obstruction"}`

- P09B는 query-valid/plan-invalid이다. API 입력은 P09A와 같아 주입 없이 반복 호출하면 오류 검출 실험이 아니다.
- P09A의 TrueReject/FalseReady/SemanticDrift 후보 목록은 현재 측정 적격성을 뜻하지 않는다.
- 복구를 실제 시도하고 전후 의미를 판정할 때만 drift를 측정한다.

확정 필요:

- 정상 초기 plan 원본/hash와 source/query binding
- 단일 target 변경 외 동일성 증명 및 주입 단계·expected fault code
- B4/P0/H 동일 오염 plan/hash, 검출·차단·복구 receipt를 분리

인간 판정: 미작성 / 합의: UNRESOLVED

### P09B — 선택 위치에서 Obstruction만 3km 이내 찾아줘

검증 대상: `plan`. 제안 지원 상태: `FAULT_HARNESS_REQUIRED`. 기준 문맥: `EXPLICIT_POINT`.

동일 유효 요청의 정상 초기 계획과 target만 오염된 계획 비교

의미 후보: `{"operator": "dwithin", "distance_m": 3000, "requested_feature": "Obstruction"}`

- P09B는 query-valid/plan-invalid이다. API 입력은 P09A와 같아 주입 없이 반복 호출하면 오류 검출 실험이 아니다.
- P09A의 TrueReject/FalseReady/SemanticDrift 후보 목록은 현재 측정 적격성을 뜻하지 않는다.
- 복구를 실제 시도하고 전후 의미를 판정할 때만 drift를 측정한다.

확정 필요:

- 정상 초기 plan 원본/hash와 source/query binding
- 단일 target 변경 외 동일성 증명 및 주입 단계·expected fault code
- B4/P0/H 동일 오염 plan/hash, 검출·차단·복구 receipt를 분리

인간 판정: 미작성 / 합의: UNRESOLVED

### P10A — 선택한 Obstruction의 valueOfSounding 실제 값과 FC 속성 정의를 연결해줘

검증 대상: `execution_result`. 제안 지원 상태: `OBSERVED_SUPPORTED`. 기준 문맥: `EXPLICIT_SELECTED_OBJECT`.

동일 Obstruction 실제값에서 FC 정의와 DCEG 인코딩 근거 구분

의미 후보: `{"operator": "selected_feature_lookup", "requested_feature": "Obstruction"}`

- ID SQL 완료는 공간 ESR/SSF 분모가 아니다.
- FC 정의가 맞아도 DCEG 해당 절을 요구한 작업의 근거 대체가 되지 않는다.
- FC→DCEG는 문서 종류·주장 의무가 바뀐 난이도 대조이며 한 검색 모듈의 인과 효과로 해석하지 않는다.

확정 필요:

- semantic atom에 valueOfSounding 및 FC/DCEG evidence requirement 명시
- 선택 객체 행/version/hash와 실제값
- DCEG 원본 edition·page/section·원문 hash와 주장 직접 지지; 해당 절 미확정은 UNRESOLVED
- spatial_gold는 exact-ID 조회의 N/A 근거 원자로 명시; 존재하지 않는 공간 객체 정답을 생성하지 않음

인간 판정: 미작성 / 합의: UNRESOLVED

### P10B — 선택한 Obstruction의 valueOfSounding 실제 값과 DCEG 인코딩 지침의 해당 절을 연결해줘. FC 정의만으로 대체하지 마

검증 대상: `execution_result`. 제안 지원 상태: `UNVERIFIED_DOCUMENT_BINDING`. 기준 문맥: `EXPLICIT_SELECTED_OBJECT`.

동일 Obstruction 실제값에서 FC 정의와 DCEG 인코딩 근거 구분

의미 후보: `{"operator": "selected_feature_and_dceg", "requested_feature": "Obstruction"}`

- ID SQL 완료는 공간 ESR/SSF 분모가 아니다.
- FC 정의가 맞아도 DCEG 해당 절을 요구한 작업의 근거 대체가 되지 않는다.
- FC→DCEG는 문서 종류·주장 의무가 바뀐 난이도 대조이며 한 검색 모듈의 인과 효과로 해석하지 않는다.

확정 필요:

- semantic atom에 valueOfSounding 및 FC/DCEG evidence requirement 명시
- 선택 객체 행/version/hash와 실제값
- DCEG 원본 edition·page/section·원문 hash와 주장 직접 지지; 해당 절 미확정은 UNRESOLVED
- spatial_gold는 exact-ID 조회의 N/A 근거 원자로 명시; 존재하지 않는 공간 객체 정답을 생성하지 않음

인간 판정: 미작성 / 합의: UNRESOLVED

## 독립성·일반화 제한

P01/P04/P09는 동일 anchor·3km·대상을 반복합니다. 20개 독립 공간 표본으로 일반화하지 않고 pair·anchor·원천 cluster를 공개합니다. P03의 5km가 부분 coverage이면 단위 동등성의 원천 내 부분집합 비교와 완전 coverage 성능은 별도입니다. Oracle을 만들 수 있는지와 현 구현이 지원하는지는 다른 판단입니다.

## 원본 동일성

- `outputs/operational_four_repairs_20261104_v1/new_contract_design/case_proposals.json` — SHA256 `1a74690249de62ea58ebc9cfa72f811ab6076b5e4093c2889e991fd08526fa61`
- `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` — SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746`
- `tests/operational/contract_expansion_20261104/contract.schema.json` — SHA256 `76848b9b66a9217151024469a11cbdb3a773d164b85b950f53a3148f56910872`
- `tests/operational/contract_expansion_20261104/README_KR.md` — SHA256 `080d84f2c60e81a768646b1251efe7840a89b734de738ddb59a821d47659d0c7`
