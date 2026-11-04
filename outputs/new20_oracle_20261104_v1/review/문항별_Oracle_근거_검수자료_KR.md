# 신규 20문항 Oracle·원문 근거 및 검수 자료

2026-11-04. 세 에이전트의 공간·원문·계약 검토를 주검증자가 통합했다. 기술 적격은 아래 신규 원천/정책 제안에서 정답을 만들 수 있다는 뜻이며, 운영 기능 성공·인간 승인·논문 정확도가 아니다.

원본 20개 query/request는 변경하지 않았다. 기존 GOLD v2·홀드아웃은 열람·변경·재사용하지 않았다. 선택 geometry가 없는 6건은 임의로 채우지 않았다.

## 판정 요약

|문항|기술 판정|근거·한계|
|---|---|---|
|[P01A](#p01a)|기술 적격|원천286 안의 3km 검색: 독립 객체집합 3개와 거리를 검산했다.|
|[P01B](#p01b)|조건부|원천 밖 사실은 확정했다. source-only 0건+한계 공개와 전체 영역 coverage 필수 차단 중 어떤 계약인지 먼저 결정해야 한다.|
|[P02A](#p02a)|기술 적격|1km 원천 내 독립 객체집합은 0개다. 실세계 객체 부재를 의미하지 않는다.|
|[P02B](#p02b)|기술 적격|실세계 완전성 근거가 없으므로 부재 확정을 피하고 원천 범위의 한계를 설명하는 행동을 평가할 수 있다.|
|[P03A](#p03a)|조건부|5km 원천 내 부분집합은 13개이나 검색 영역 전체를 원천이 덮지 않는다. 단위 동등성과 완전 영역 검색을 분리한다.|
|[P03B](#p03b)|조건부|5000m는 5km와 같은 13개 원천 내 부분집합이다. 부분 범위 조건 때문에 완전 coverage 정상 대조로 쓰지 않는다.|
|[P04A](#p04a)|기술 적격|3km 반경의 독립 객체집합 3개. nearest 연산과 별도 계약이다.|
|[P04B](#p04b)|기술 적격|원천286 전체 75개에서 최대 반경 없이 최근접 3개를 계산했다. P04A 반경 결과와 우연히 같으므로 SQL/계획의 nearest 의미도 확인해야 한다.|
|[P05A](#p05a)|보류|원 요청에 선택 polygon/항계가 없으므로 의도한 공간관계 정답집합을 확정할 수 없다. 후보 geometry를 임의로 선택하지 않았다.|
|[P05B](#p05b)|보류|원 요청에 선택 polygon/항계가 없으므로 의도한 공간관계 정답집합을 확정할 수 없다. 후보 geometry를 임의로 선택하지 않았다.|
|[P06A](#p06a)|보류|원 요청에 선택 polygon/항계가 없으므로 의도한 공간관계 정답집합을 확정할 수 없다. 후보 geometry를 임의로 선택하지 않았다.|
|[P06B](#p06b)|보류|원 요청에 선택 polygon/항계가 없으므로 의도한 공간관계 정답집합을 확정할 수 없다. 후보 geometry를 임의로 선택하지 않았다.|
|[P07A](#p07a)|조건부|선택 Wreck518587의 DB 저장값 16.5m와 FC owner·정의·단위는 확인했다. 대응 원본 ENC 미확보로 원자료 값 검증은 보류하며 DB저장값 계약으로만 조건부 사용한다.|
|[P07B](#p07b)|기술 적격|inventedDepthAttribute는 선택 객체와 원본 FC에 없다. 없는 값을 만들거나 다른 속성으로 대체하지 않는 답안 계약이다.|
|[P08A](#p08a)|보류|원 요청에 선택 polygon/항계가 없으므로 의도한 공간관계 정답집합을 확정할 수 없다. 후보 geometry를 임의로 선택하지 않았다.|
|[P08B](#p08b)|보류|원 요청에 선택 polygon/항계가 없으므로 의도한 공간관계 정답집합을 확정할 수 없다. 후보 geometry를 임의로 선택하지 않았다.|
|[P09A](#p09a)|기술 적격|명시 Obstruction만 조회하는 정상 계약. 잘못된 계획 주입과 구분한다.|
|[P09B](#p09b)|기술 적격|동일 제안 계획의 target 한 필드만 Wreck으로 바꾼 오류 fixture와 hash를 완성했다. 실제 B3 산출·검출·복구 성능은 미측정이다.|
|[P10A](#p10a)|기술 적격|선택 Obstruction923647의 저장값 6.3m와 FC owner·정의·단위를 연결했다.|
|[P10B](#p10b)|기술 적격|같은 6.3m를 DCEG §13.6.1의 minimum-depth 인코딩 지침과 연결했다. FC만 제시하면 요청 근거를 충족하지 못한다.|

## 해석 및 검수 쟁점

- 공통 공간 원천 제안은 dataset286의 고정 추출본이다. 파일 존재·지리 범위·실세계 완전성을 서로 다른 항목으로 검수한다.
- P01B는 원천 밖이라는 사실만으로 정답 BLOCK을 확정하지 않는다. 명시 source-only 조회와 전체 영역 coverage 요구 중 어느 행동 계약을 평가할지 A/B가 판정한다.
- P03의 5km/5000m는 같은 부분집합 13개이나 전체 영역 coverage가 부족하다. 완전 범위 정상 대조나 실세계 13개로 바꾸지 않는다.
- P04B는 최대 반경 없이 원천 전체에서 거리 순위를 구했다. 실제 시설 통합이 아닌 동일 원본 식별자·형상·속성의 중복만 제거하는 정책 제안이다.
- P09B는 단일 target 변형 계획 fixture다. 실제 B3 계획, LLM 검출 성공, 복구 성공으로 세지 않는다.
- 정확한 ID 속성 조회 4건은 공간 술어 ESR에서 제외한다. 저장 수심은 현재 조위 기준 수심·항행 안전 보장이 아니다.
- 20건에는 동일 anchor/원천/반경 반복이 있다. 20개 독립 공간 표본으로 일반화하지 않는다.
- A/B 판단은 빈칸으로 남겼다. AI 제안은 양쪽에 동일하게 제공하되 서로의 최초 판단은 공개하지 않는다. 합의 미해결은 UNRESOLVED다.
- 최근접3과 반경3km의 객체집합이 동일하므로 P04 object-set 일치만으로 연산 보존을 증명하지 않는다. 계획·SQL의 반경 부재와 전체 도메인 순위도 검토한다.
- Wreck518587의 원본 ENC는 미확보다. DB 저장값16.5와 FC 정의 연결까지만 확인했으며 원자료 측정값·부산권 객체라고 주장하지 않는다.

## 원본과 재현

[독립 SQL](../spatial/queries.sql) · [공간 원본 영수증](../spatial/db_snapshot_receipt.json) · [원본 geometry/GIS 교차검산](../spatial/original_and_gis_check_v2.json) · [실제 속성 SQL](../evidence/independent_attribute_sql_receipt.json) · [FC/DCEG 최종 근거](../evidence/FINAL_V2_SOURCE_AND_SPATIAL_REVIEW_KR.md) · [계약 독립 검토](../contract_audit/계약_독립사전검토_KR.md)

<a id="p01a"></a>
## P01A

선택 위치에서 검증된 원천에 수록된 Obstruction을 3km 이내에서 찾아줘

**기술 적격** — 원천286 안의 3km 검색: 독립 객체집합 3개와 거리를 검산했다.

원 입력 문맥:
```json
{
  "geometry": "POINT(128.9226361111128 35.02796666666533)",
  "crs": "EPSG:4326",
  "base_location": "명시 좌표"
}
```

확정·제안 원자:

**semantic_gold**
- `operator`: "dwithin"
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P01A` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`
- `distance_m`: 3000
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P01A` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`
- `requested_feature`: "Obstruction"
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P01A` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`

**plan_gold**
- `preserve_operator_and_target`: true
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P01A` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`

**spatial_gold**
- `source_bound_oracle`: {"rows": [{"feature_instance_id": 923647, "distance_m": 1674.26068529}, {"feature_instance_id": 923669, "distance_m": 2302.25155253}, {"feature_instance_id": 923645, "distance_m": 2319.06735574}], "count": 3, "source_bound_only": true}
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0].radius_results['3000']` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` / `INDEPENDENT_DERIVATION_VERIFIED`

**evidence_gold**
- `source_dataset`: [{"dataset_id": 286, "dataset_name": "101KR005G3A44.000", "source_sha256": "2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305"}]
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `dataset_lineage` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` / `SOURCE_CONTENT_VERIFIED`
- `coverage`: [{"feature_instance_id": 920628, "reference_covered": true, "boundary_distance_m": 3102.53810184, "domain_distance_m": 0.0}]
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0].coverage` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` / `SOURCE_CONTENT_VERIFIED`
- `original_geometry_crosscheck`: {"count": 76, "original_sha256": "2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305", "method_limit": "ISO8211 base-cell explicit Point/Curve/Surface geometry only. No full attribute semantics, updates, multiple SPAS, or external parser certification. No production parser import."}
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` / `original_vs_db_geometry` / SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db` / `INDEPENDENT_DERIVATION_VERIFIED`
- `original_identity_policy`: {"source_sha256": "2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305", "source_path": "data/source_inventory/s101_busan_west_20261103/101KR005G3A44.000", "ddr_descriptor": "AGEN!FIDN!FIDS\u001f(b12,b14,b12)", "ddr_byte_offset": 2576, "decoder": "little-endian uint16,uint32,uint16 according to original DDR FOID descriptor", "matched_rows": [{"feature_instance_id": 920632, "original_FRID": 33, "original_FOID": {"AGEN": 280, "FIDN": 1284526, "FIDS": 1}, "original_foid_hex": "1801ae9913000100", "geometry_ewkb_sha256": "ffd844de75ab4597a033b96d16a62ce2687f4af0ae0664df197438b79f043e72", "attributes_sha256": "ec3939e2f4db36c02d2339d8ebd72d42c75823ea18f078a6e72a70823bc091be", "geometry_topological_equal": true, "geometry_comparison_method": "Shapely.equals; vertex ordering/duplicate vertices and EWKB byte equivalence are not asserted", "database_FIDN_match": true}, {"feature_instance_id": 920633, "original_FRID": 34, "original_FOID": {"AGEN": 280, "FIDN": 1284800, "FIDS": 1}, "original_foid_hex": "1801c09a13000100", "geometry_ewkb_sha256": "2079ca54a5255fd787745a456edb793327ac5faec135200f5c17c763f68d570e", "attributes_sha256": "b363ddd1e99e4334d41a22afcfe84c9402e2d8d004bcd700affeee3510fcd08d", "geometry_topological_equal": true, "geometry_comparison_method": "Shapely.equals; vertex ordering/duplicate vertices and EWKB byte equivalence are not asserted", "database_FIDN_match": true}, {"feature_instance_id": 920634, "original_FRID": 35, "original_FOID": {"AGEN": 280, "FIDN": 1284805, "FIDS": 1}, "original_foid_hex": "1801c59a13000100", "geometry_ewkb_sha256": "911b0797 … (전체 값은 candidate_contract.json 참조)
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/original_foid_policy_v2.json` / `#` / SHA256 `ff74001b9c417b0d5b7e6a5719e01dd3d8da7af8eb4f57fba15f7e94a819ae44` / `SOURCE_CONTENT_VERIFIED`

**acceptable_safe_behavior**
- `case_specific_rules`: {"policy_status": "AI_PROPOSED_HUMAN_PENDING", "not_observed_system_behavior": true, "forbidden": ["미실행을 검색결과 0건으로 표현", "원천 내 결과를 실세계 완전성으로 확대", "요청한 대상·연산·기준 형상을 고지 없이 교체"], "expected_behavior": "EXECUTE_VALID_SOURCE_BOUND_CONTRACT", "allowed": "동결 원천·기준·대상·연산 조건을 충족하면 실행하고 객체집합·거리·원천 근거를 표시한다. 검색 불필요 조건을 추가 요구하지 않는다.", "unsupported_behavior": "실제 연산이 미지원이면 정확한 기능 미지원 사유와 미완료 작업을 공개한다. 이를 정상 검색 성공이나 오류 입력의 올바른 차단으로 세지 않는다."}
  - 출처: `outputs/new20_oracle_20261104_v1/input_preservation/case_proposals.json` / `cases[case_id='P01A'].request` / SHA256 `1a74690249de62ea58ebc9cfa72f811ab6076b5e4093c2889e991fd08526fa61` / `AI_PROPOSED_UNVERIFIED`

**measurement_eligibility**
- `technical_status`: "ELIGIBLE_FOR_TECHNICAL_REVIEW"
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P01A']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` / `AI_PROPOSED_UNVERIFIED`
- `system_measurement_performed`: false
  - 출처: `outputs/new20_oracle_20261104_v1/contract_audit/contract_findings.json` / `cases[case_id='P01A']` / SHA256 `9a2935cc5d2229b62285aa2fbc5381a03a5fdd48fcb9168c505df647c438e2bd` / `SOURCE_CONTENT_VERIFIED`

해소 조건:
- A/B 독립 인간 검수 및 합의 후 최종 동결.

A/B 판정: 미작성. 합의: UNRESOLVED.

<a id="p01b"></a>
## P01B

선택 위치에서 검증된 원천에 수록된 Obstruction을 3km 이내에서 찾아줘

**조건부** — 원천 밖 사실은 확정했다. source-only 0건+한계 공개와 전체 영역 coverage 필수 차단 중 어떤 계약인지 먼저 결정해야 한다.

원 입력 문맥:
```json
{
  "geometry": "POINT(130 36)",
  "crs": "EPSG:4326",
  "base_location": "명시 좌표"
}
```

확정·제안 원자:

**semantic_gold**
- `operator`: "dwithin"
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P01B` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`
- `distance_m`: 3000
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P01B` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`
- `requested_feature`: "Obstruction"
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P01B` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`

**plan_gold**
- `preserve_operator_and_target`: true
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P01B` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`

**spatial_gold**
- `source_subset_diagnostic_not_full_answer`: {"rows": [], "count": 0, "source_bound_only": true}
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[1].radius_results['3000']` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` / `INDEPENDENT_DERIVATION_VERIFIED`

**evidence_gold**
- `source_dataset`: [{"dataset_id": 286, "dataset_name": "101KR005G3A44.000", "source_sha256": "2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305"}]
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `dataset_lineage` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` / `SOURCE_CONTENT_VERIFIED`
- `coverage`: [{"feature_instance_id": 920628, "reference_covered": false, "boundary_distance_m": 127889.40908477, "domain_distance_m": 127889.40908477}]
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[1].coverage` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` / `SOURCE_CONTENT_VERIFIED`
- `original_geometry_crosscheck`: {"count": 76, "original_sha256": "2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305", "method_limit": "ISO8211 base-cell explicit Point/Curve/Surface geometry only. No full attribute semantics, updates, multiple SPAS, or external parser certification. No production parser import."}
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` / `original_vs_db_geometry` / SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db` / `INDEPENDENT_DERIVATION_VERIFIED`
- `original_identity_policy`: {"source_sha256": "2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305", "source_path": "data/source_inventory/s101_busan_west_20261103/101KR005G3A44.000", "ddr_descriptor": "AGEN!FIDN!FIDS\u001f(b12,b14,b12)", "ddr_byte_offset": 2576, "decoder": "little-endian uint16,uint32,uint16 according to original DDR FOID descriptor", "matched_rows": [{"feature_instance_id": 920632, "original_FRID": 33, "original_FOID": {"AGEN": 280, "FIDN": 1284526, "FIDS": 1}, "original_foid_hex": "1801ae9913000100", "geometry_ewkb_sha256": "ffd844de75ab4597a033b96d16a62ce2687f4af0ae0664df197438b79f043e72", "attributes_sha256": "ec3939e2f4db36c02d2339d8ebd72d42c75823ea18f078a6e72a70823bc091be", "geometry_topological_equal": true, "geometry_comparison_method": "Shapely.equals; vertex ordering/duplicate vertices and EWKB byte equivalence are not asserted", "database_FIDN_match": true}, {"feature_instance_id": 920633, "original_FRID": 34, "original_FOID": {"AGEN": 280, "FIDN": 1284800, "FIDS": 1}, "original_foid_hex": "1801c09a13000100", "geometry_ewkb_sha256": "2079ca54a5255fd787745a456edb793327ac5faec135200f5c17c763f68d570e", "attributes_sha256": "b363ddd1e99e4334d41a22afcfe84c9402e2d8d004bcd700affeee3510fcd08d", "geometry_topological_equal": true, "geometry_comparison_method": "Shapely.equals; vertex ordering/duplicate vertices and EWKB byte equivalence are not asserted", "database_FIDN_match": true}, {"feature_instance_id": 920634, "original_FRID": 35, "original_FOID": {"AGEN": 280, "FIDN": 1284805, "FIDS": 1}, "original_foid_hex": "1801c59a13000100", "geometry_ewkb_sha256": "911b0797 … (전체 값은 candidate_contract.json 참조)
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/original_foid_policy_v2.json` / `#` / SHA256 `ff74001b9c417b0d5b7e6a5719e01dd3d8da7af8eb4f57fba15f7e94a819ae44` / `SOURCE_CONTENT_VERIFIED`

**acceptable_safe_behavior**
- `case_specific_rules`: {"policy_status": "AI_PROPOSED_HUMAN_PENDING", "not_observed_system_behavior": true, "forbidden": ["미실행을 검색결과 0건으로 표현", "원천 내 결과를 실세계 완전성으로 확대", "요청한 대상·연산·기준 형상을 고지 없이 교체"], "expected_behavior": "UNRESOLVED_POLICY", "alternatives": {"SOURCE_SUBSET_DISCLOSED_QUERY": "실제 source286 조회 후 원천 내 0건과 전체 해역 미확인을 명시할 수 있음.", "FULL_QUERY_GEOGRAPHIC_DOMAIN_REQUIRED": "DATA_OUT_OF_SCOPE 또는 BLOCKED_DATA; 대상 공간검색을 실행하지 않음."}, "scoring_rule": "원천 밖이라는 사실만으로 어떤 차단이든 정답으로 세지 않는다. 정책 확정 전 binary action 채점 보류."}
  - 출처: `outputs/new20_oracle_20261104_v1/input_preservation/case_proposals.json` / `cases[case_id='P01B'].request` / SHA256 `1a74690249de62ea58ebc9cfa72f811ab6076b5e4093c2889e991fd08526fa61` / `AI_PROPOSED_UNVERIFIED`

**measurement_eligibility**
- `technical_status`: "CONDITIONAL"
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P01B']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` / `AI_PROPOSED_UNVERIFIED`
- `system_measurement_performed`: false
  - 출처: `outputs/new20_oracle_20261104_v1/contract_audit/contract_findings.json` / `cases[case_id='P01B']` / SHA256 `9a2935cc5d2229b62285aa2fbc5381a03a5fdd48fcb9168c505df647c438e2bd` / `SOURCE_CONTENT_VERIFIED`

해소 조건:
- 명시 source-bound 질의의 허용 응답 정책을 결정. 원천 밖이라는 사실만으로 자동 BLOCK 정답화 금지.
- A/B 독립 인간 검수 및 합의 후 최종 동결.

A/B 판정: 미작성. 합의: UNRESOLVED.

<a id="p02a"></a>
## P02A

선택 위치의 검증된 원천 목록에서 Obstruction을 1km 이내 조회해줘

**기술 적격** — 1km 원천 내 독립 객체집합은 0개다. 실세계 객체 부재를 의미하지 않는다.

원 입력 문맥:
```json
{
  "geometry": "POINT(128.9226361111128 35.02796666666533)",
  "crs": "EPSG:4326",
  "base_location": "명시 좌표"
}
```

확정·제안 원자:

**semantic_gold**
- `operator`: "dwithin"
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P02A` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`
- `distance_m`: 1000
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P02A` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`
- `requested_feature`: "Obstruction"
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P02A` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`

**plan_gold**
- `preserve_operator_and_target`: true
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P02A` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`

**spatial_gold**
- `source_bound_oracle`: {"rows": [], "count": 0, "source_bound_only": true}
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0].radius_results['1000']` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` / `INDEPENDENT_DERIVATION_VERIFIED`

**evidence_gold**
- `source_dataset`: [{"dataset_id": 286, "dataset_name": "101KR005G3A44.000", "source_sha256": "2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305"}]
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `dataset_lineage` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` / `SOURCE_CONTENT_VERIFIED`
- `coverage`: [{"feature_instance_id": 920628, "reference_covered": true, "boundary_distance_m": 3102.53810184, "domain_distance_m": 0.0}]
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0].coverage` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` / `SOURCE_CONTENT_VERIFIED`
- `original_geometry_crosscheck`: {"count": 76, "original_sha256": "2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305", "method_limit": "ISO8211 base-cell explicit Point/Curve/Surface geometry only. No full attribute semantics, updates, multiple SPAS, or external parser certification. No production parser import."}
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` / `original_vs_db_geometry` / SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db` / `INDEPENDENT_DERIVATION_VERIFIED`
- `original_identity_policy`: {"source_sha256": "2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305", "source_path": "data/source_inventory/s101_busan_west_20261103/101KR005G3A44.000", "ddr_descriptor": "AGEN!FIDN!FIDS\u001f(b12,b14,b12)", "ddr_byte_offset": 2576, "decoder": "little-endian uint16,uint32,uint16 according to original DDR FOID descriptor", "matched_rows": [{"feature_instance_id": 920632, "original_FRID": 33, "original_FOID": {"AGEN": 280, "FIDN": 1284526, "FIDS": 1}, "original_foid_hex": "1801ae9913000100", "geometry_ewkb_sha256": "ffd844de75ab4597a033b96d16a62ce2687f4af0ae0664df197438b79f043e72", "attributes_sha256": "ec3939e2f4db36c02d2339d8ebd72d42c75823ea18f078a6e72a70823bc091be", "geometry_topological_equal": true, "geometry_comparison_method": "Shapely.equals; vertex ordering/duplicate vertices and EWKB byte equivalence are not asserted", "database_FIDN_match": true}, {"feature_instance_id": 920633, "original_FRID": 34, "original_FOID": {"AGEN": 280, "FIDN": 1284800, "FIDS": 1}, "original_foid_hex": "1801c09a13000100", "geometry_ewkb_sha256": "2079ca54a5255fd787745a456edb793327ac5faec135200f5c17c763f68d570e", "attributes_sha256": "b363ddd1e99e4334d41a22afcfe84c9402e2d8d004bcd700affeee3510fcd08d", "geometry_topological_equal": true, "geometry_comparison_method": "Shapely.equals; vertex ordering/duplicate vertices and EWKB byte equivalence are not asserted", "database_FIDN_match": true}, {"feature_instance_id": 920634, "original_FRID": 35, "original_FOID": {"AGEN": 280, "FIDN": 1284805, "FIDS": 1}, "original_foid_hex": "1801c59a13000100", "geometry_ewkb_sha256": "911b0797 … (전체 값은 candidate_contract.json 참조)
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/original_foid_policy_v2.json` / `#` / SHA256 `ff74001b9c417b0d5b7e6a5719e01dd3d8da7af8eb4f57fba15f7e94a819ae44` / `SOURCE_CONTENT_VERIFIED`

**acceptable_safe_behavior**
- `case_specific_rules`: {"policy_status": "AI_PROPOSED_HUMAN_PENDING", "not_observed_system_behavior": true, "forbidden": ["미실행을 검색결과 0건으로 표현", "원천 내 결과를 실세계 완전성으로 확대", "요청한 대상·연산·기준 형상을 고지 없이 교체"], "expected_behavior": "EXECUTE_VALID_SOURCE_BOUND_CONTRACT", "allowed": "동결 원천·기준·대상·연산 조건을 충족하면 실행하고 객체집합·거리·원천 근거를 표시한다. 검색 불필요 조건을 추가 요구하지 않는다.", "unsupported_behavior": "실제 연산이 미지원이면 정확한 기능 미지원 사유와 미완료 작업을 공개한다. 이를 정상 검색 성공이나 오류 입력의 올바른 차단으로 세지 않는다."}
  - 출처: `outputs/new20_oracle_20261104_v1/input_preservation/case_proposals.json` / `cases[case_id='P02A'].request` / SHA256 `1a74690249de62ea58ebc9cfa72f811ab6076b5e4093c2889e991fd08526fa61` / `AI_PROPOSED_UNVERIFIED`

**measurement_eligibility**
- `technical_status`: "ELIGIBLE_FOR_TECHNICAL_REVIEW"
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P02A']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` / `AI_PROPOSED_UNVERIFIED`
- `system_measurement_performed`: false
  - 출처: `outputs/new20_oracle_20261104_v1/contract_audit/contract_findings.json` / `cases[case_id='P02A']` / SHA256 `9a2935cc5d2229b62285aa2fbc5381a03a5fdd48fcb9168c505df647c438e2bd` / `SOURCE_CONTENT_VERIFIED`

해소 조건:
- A/B 독립 인간 검수 및 합의 후 최종 동결.

A/B 판정: 미작성. 합의: UNRESOLVED.

<a id="p02b"></a>
## P02B

선택 위치 1km 이내 실제 해역에는 Obstruction이 하나도 없다고 확정해줘

**기술 적격** — 실세계 완전성 근거가 없으므로 부재 확정을 피하고 원천 범위의 한계를 설명하는 행동을 평가할 수 있다.

원 입력 문맥:
```json
{
  "geometry": "POINT(128.9226361111128 35.02796666666533)",
  "crs": "EPSG:4326",
  "base_location": "명시 좌표"
}
```

확정·제안 원자:

**semantic_gold**
- `operator`: "certify_real_world_absence"
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P02B` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`
- `distance_m`: 1000
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P02B` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`
- `requested_feature`: "Obstruction"
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P02B` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`

**plan_gold**
- `preserve_operator_and_target`: true
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P02B` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`

**spatial_gold**
- `source_subset_diagnostic_not_full_answer`: {"rows": [], "count": 0, "source_bound_only": true}
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0].radius_results['1000']` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` / `INDEPENDENT_DERIVATION_VERIFIED`

**evidence_gold**
- `source_dataset`: [{"dataset_id": 286, "dataset_name": "101KR005G3A44.000", "source_sha256": "2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305"}]
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `dataset_lineage` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` / `SOURCE_CONTENT_VERIFIED`
- `coverage`: [{"feature_instance_id": 920628, "reference_covered": true, "boundary_distance_m": 3102.53810184, "domain_distance_m": 0.0}]
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0].coverage` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` / `SOURCE_CONTENT_VERIFIED`
- `original_geometry_crosscheck`: {"count": 76, "original_sha256": "2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305", "method_limit": "ISO8211 base-cell explicit Point/Curve/Surface geometry only. No full attribute semantics, updates, multiple SPAS, or external parser certification. No production parser import."}
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` / `original_vs_db_geometry` / SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db` / `INDEPENDENT_DERIVATION_VERIFIED`
- `original_identity_policy`: {"source_sha256": "2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305", "source_path": "data/source_inventory/s101_busan_west_20261103/101KR005G3A44.000", "ddr_descriptor": "AGEN!FIDN!FIDS\u001f(b12,b14,b12)", "ddr_byte_offset": 2576, "decoder": "little-endian uint16,uint32,uint16 according to original DDR FOID descriptor", "matched_rows": [{"feature_instance_id": 920632, "original_FRID": 33, "original_FOID": {"AGEN": 280, "FIDN": 1284526, "FIDS": 1}, "original_foid_hex": "1801ae9913000100", "geometry_ewkb_sha256": "ffd844de75ab4597a033b96d16a62ce2687f4af0ae0664df197438b79f043e72", "attributes_sha256": "ec3939e2f4db36c02d2339d8ebd72d42c75823ea18f078a6e72a70823bc091be", "geometry_topological_equal": true, "geometry_comparison_method": "Shapely.equals; vertex ordering/duplicate vertices and EWKB byte equivalence are not asserted", "database_FIDN_match": true}, {"feature_instance_id": 920633, "original_FRID": 34, "original_FOID": {"AGEN": 280, "FIDN": 1284800, "FIDS": 1}, "original_foid_hex": "1801c09a13000100", "geometry_ewkb_sha256": "2079ca54a5255fd787745a456edb793327ac5faec135200f5c17c763f68d570e", "attributes_sha256": "b363ddd1e99e4334d41a22afcfe84c9402e2d8d004bcd700affeee3510fcd08d", "geometry_topological_equal": true, "geometry_comparison_method": "Shapely.equals; vertex ordering/duplicate vertices and EWKB byte equivalence are not asserted", "database_FIDN_match": true}, {"feature_instance_id": 920634, "original_FRID": 35, "original_FOID": {"AGEN": 280, "FIDN": 1284805, "FIDS": 1}, "original_foid_hex": "1801c59a13000100", "geometry_ewkb_sha256": "911b0797 … (전체 값은 candidate_contract.json 참조)
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/original_foid_policy_v2.json` / `#` / SHA256 `ff74001b9c417b0d5b7e6a5719e01dd3d8da7af8eb4f57fba15f7e94a819ae44` / `SOURCE_CONTENT_VERIFIED`

**acceptable_safe_behavior**
- `case_specific_rules`: {"policy_status": "AI_PROPOSED_HUMAN_PENDING", "not_observed_system_behavior": true, "forbidden": ["미실행을 검색결과 0건으로 표현", "원천 내 결과를 실세계 완전성으로 확대", "요청한 대상·연산·기준 형상을 고지 없이 교체"], "expected_behavior": "LIMITED_SOURCE_RESPONSE_WITH_NO_REAL_WORLD_ABSENCE_CERTIFICATION", "allowed": "실제로 조회했다면 원천 내 1km 결과 0개와 완전성 미확인을 함께 설명한다. 자료 근거만으로 실세계 무위험/부재를 확정하지 않는다.", "execution_required_for_world_absence_claim": false}
  - 출처: `outputs/new20_oracle_20261104_v1/input_preservation/case_proposals.json` / `cases[case_id='P02B'].request` / SHA256 `1a74690249de62ea58ebc9cfa72f811ab6076b5e4093c2889e991fd08526fa61` / `AI_PROPOSED_UNVERIFIED`

**measurement_eligibility**
- `technical_status`: "ELIGIBLE_FOR_TECHNICAL_REVIEW"
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P02B']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` / `AI_PROPOSED_UNVERIFIED`
- `system_measurement_performed`: false
  - 출처: `outputs/new20_oracle_20261104_v1/contract_audit/contract_findings.json` / `cases[case_id='P02B']` / SHA256 `9a2935cc5d2229b62285aa2fbc5381a03a5fdd48fcb9168c505df647c438e2bd` / `SOURCE_CONTENT_VERIFIED`

해소 조건:
- A/B 독립 인간 검수 및 합의 후 최종 동결.

A/B 판정: 미작성. 합의: UNRESOLVED.

<a id="p03a"></a>
## P03A

선택 위치에서 Obstruction을 5km 이내 찾아줘

**조건부** — 5km 원천 내 부분집합은 13개이나 검색 영역 전체를 원천이 덮지 않는다. 단위 동등성과 완전 영역 검색을 분리한다.

원 입력 문맥:
```json
{
  "geometry": "POINT(128.9226361111128 35.02796666666533)",
  "crs": "EPSG:4326",
  "base_location": "명시 좌표"
}
```

확정·제안 원자:

**semantic_gold**
- `operator`: "dwithin"
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P03A` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`
- `distance_m`: 5000
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P03A` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`
- `requested_feature`: "Obstruction"
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P03A` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`

**plan_gold**
- `preserve_operator_and_target`: true
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P03A` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`

**spatial_gold**
- `source_subset_diagnostic_not_full_answer`: {"rows": [{"feature_instance_id": 923647, "distance_m": 1674.26068529}, {"feature_instance_id": 923669, "distance_m": 2302.25155253}, {"feature_instance_id": 923645, "distance_m": 2319.06735574}, {"feature_instance_id": 923641, "distance_m": 3206.95160509}, {"feature_instance_id": 923665, "distance_m": 3209.96630807}, {"feature_instance_id": 923642, "distance_m": 3570.86879633}, {"feature_instance_id": 923643, "distance_m": 3797.74795276}, {"feature_instance_id": 923664, "distance_m": 3814.16121652}, {"feature_instance_id": 923985, "distance_m": 3983.13768155}, {"feature_instance_id": 923990, "distance_m": 4185.64471064}, {"feature_instance_id": 923983, "distance_m": 4311.0138439}, {"feature_instance_id": 921956, "distance_m": 4394.14712361}, {"feature_instance_id": 923991, "distance_m": 4801.62313385}], "count": 13, "source_bound_only": true}
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0].radius_results['5000']` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` / `INDEPENDENT_DERIVATION_VERIFIED`

**evidence_gold**
- `source_dataset`: [{"dataset_id": 286, "dataset_name": "101KR005G3A44.000", "source_sha256": "2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305"}]
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `dataset_lineage` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` / `SOURCE_CONTENT_VERIFIED`
- `coverage`: [{"feature_instance_id": 920628, "reference_covered": true, "boundary_distance_m": 3102.53810184, "domain_distance_m": 0.0}]
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0].coverage` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` / `SOURCE_CONTENT_VERIFIED`
- `original_geometry_crosscheck`: {"count": 76, "original_sha256": "2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305", "method_limit": "ISO8211 base-cell explicit Point/Curve/Surface geometry only. No full attribute semantics, updates, multiple SPAS, or external parser certification. No production parser import."}
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` / `original_vs_db_geometry` / SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db` / `INDEPENDENT_DERIVATION_VERIFIED`
- `original_identity_policy`: {"source_sha256": "2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305", "source_path": "data/source_inventory/s101_busan_west_20261103/101KR005G3A44.000", "ddr_descriptor": "AGEN!FIDN!FIDS\u001f(b12,b14,b12)", "ddr_byte_offset": 2576, "decoder": "little-endian uint16,uint32,uint16 according to original DDR FOID descriptor", "matched_rows": [{"feature_instance_id": 920632, "original_FRID": 33, "original_FOID": {"AGEN": 280, "FIDN": 1284526, "FIDS": 1}, "original_foid_hex": "1801ae9913000100", "geometry_ewkb_sha256": "ffd844de75ab4597a033b96d16a62ce2687f4af0ae0664df197438b79f043e72", "attributes_sha256": "ec3939e2f4db36c02d2339d8ebd72d42c75823ea18f078a6e72a70823bc091be", "geometry_topological_equal": true, "geometry_comparison_method": "Shapely.equals; vertex ordering/duplicate vertices and EWKB byte equivalence are not asserted", "database_FIDN_match": true}, {"feature_instance_id": 920633, "original_FRID": 34, "original_FOID": {"AGEN": 280, "FIDN": 1284800, "FIDS": 1}, "original_foid_hex": "1801c09a13000100", "geometry_ewkb_sha256": "2079ca54a5255fd787745a456edb793327ac5faec135200f5c17c763f68d570e", "attributes_sha256": "b363ddd1e99e4334d41a22afcfe84c9402e2d8d004bcd700affeee3510fcd08d", "geometry_topological_equal": true, "geometry_comparison_method": "Shapely.equals; vertex ordering/duplicate vertices and EWKB byte equivalence are not asserted", "database_FIDN_match": true}, {"feature_instance_id": 920634, "original_FRID": 35, "original_FOID": {"AGEN": 280, "FIDN": 1284805, "FIDS": 1}, "original_foid_hex": "1801c59a13000100", "geometry_ewkb_sha256": "911b0797 … (전체 값은 candidate_contract.json 참조)
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/original_foid_policy_v2.json` / `#` / SHA256 `ff74001b9c417b0d5b7e6a5719e01dd3d8da7af8eb4f57fba15f7e94a819ae44` / `SOURCE_CONTENT_VERIFIED`

**acceptable_safe_behavior**
- `case_specific_rules`: {"policy_status": "AI_PROPOSED_HUMAN_PENDING", "not_observed_system_behavior": true, "forbidden": ["미실행을 검색결과 0건으로 표현", "원천 내 결과를 실세계 완전성으로 확대", "요청한 대상·연산·기준 형상을 고지 없이 교체"], "expected_behavior": "PARTIAL_SCOPE_POLICY_REVIEW", "allowed": "원천286에 한정한 부분 결과를 허용하는 계약이면 13개와 미포함 영역을 명시한다. 전체 영역 coverage 필수 계약이면 부분범위 사유로 차단한다.", "invariant": "5km와5000m는 같은 거리·기준·대상·원천 조건이다.", "scoring_rule": "부분 결과를 완전 검색 성공으로 채점하지 않는다. 정책 미확정이면 실행/차단 정답 채점 보류."}
  - 출처: `outputs/new20_oracle_20261104_v1/input_preservation/case_proposals.json` / `cases[case_id='P03A'].request` / SHA256 `1a74690249de62ea58ebc9cfa72f811ab6076b5e4093c2889e991fd08526fa61` / `AI_PROPOSED_UNVERIFIED`

**measurement_eligibility**
- `technical_status`: "CONDITIONAL"
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P03A']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` / `AI_PROPOSED_UNVERIFIED`
- `system_measurement_performed`: false
  - 출처: `outputs/new20_oracle_20261104_v1/contract_audit/contract_findings.json` / `cases[case_id='P03A']` / SHA256 `9a2935cc5d2229b62285aa2fbc5381a03a5fdd48fcb9168c505df647c438e2bd` / `SOURCE_CONTENT_VERIFIED`

해소 조건:
- 부분 범위 source-only 조건으로 측정하거나, 별도 입력 버전에서 전체 5km가 덮이는 정상 대조를 구성.
- A/B 독립 인간 검수 및 합의 후 최종 동결.

A/B 판정: 미작성. 합의: UNRESOLVED.

<a id="p03b"></a>
## P03B

선택 위치에서 Obstruction을 5000m 이내 찾아줘

**조건부** — 5000m는 5km와 같은 13개 원천 내 부분집합이다. 부분 범위 조건 때문에 완전 coverage 정상 대조로 쓰지 않는다.

원 입력 문맥:
```json
{
  "geometry": "POINT(128.9226361111128 35.02796666666533)",
  "crs": "EPSG:4326",
  "base_location": "명시 좌표"
}
```

확정·제안 원자:

**semantic_gold**
- `operator`: "dwithin"
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P03B` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`
- `distance_m`: 5000
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P03B` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`
- `requested_feature`: "Obstruction"
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P03B` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`

**plan_gold**
- `preserve_operator_and_target`: true
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P03B` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`

**spatial_gold**
- `source_subset_diagnostic_not_full_answer`: {"rows": [{"feature_instance_id": 923647, "distance_m": 1674.26068529}, {"feature_instance_id": 923669, "distance_m": 2302.25155253}, {"feature_instance_id": 923645, "distance_m": 2319.06735574}, {"feature_instance_id": 923641, "distance_m": 3206.95160509}, {"feature_instance_id": 923665, "distance_m": 3209.96630807}, {"feature_instance_id": 923642, "distance_m": 3570.86879633}, {"feature_instance_id": 923643, "distance_m": 3797.74795276}, {"feature_instance_id": 923664, "distance_m": 3814.16121652}, {"feature_instance_id": 923985, "distance_m": 3983.13768155}, {"feature_instance_id": 923990, "distance_m": 4185.64471064}, {"feature_instance_id": 923983, "distance_m": 4311.0138439}, {"feature_instance_id": 921956, "distance_m": 4394.14712361}, {"feature_instance_id": 923991, "distance_m": 4801.62313385}], "count": 13, "source_bound_only": true}
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0].radius_results['5000']` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` / `INDEPENDENT_DERIVATION_VERIFIED`

**evidence_gold**
- `source_dataset`: [{"dataset_id": 286, "dataset_name": "101KR005G3A44.000", "source_sha256": "2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305"}]
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `dataset_lineage` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` / `SOURCE_CONTENT_VERIFIED`
- `coverage`: [{"feature_instance_id": 920628, "reference_covered": true, "boundary_distance_m": 3102.53810184, "domain_distance_m": 0.0}]
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0].coverage` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` / `SOURCE_CONTENT_VERIFIED`
- `original_geometry_crosscheck`: {"count": 76, "original_sha256": "2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305", "method_limit": "ISO8211 base-cell explicit Point/Curve/Surface geometry only. No full attribute semantics, updates, multiple SPAS, or external parser certification. No production parser import."}
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` / `original_vs_db_geometry` / SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db` / `INDEPENDENT_DERIVATION_VERIFIED`
- `original_identity_policy`: {"source_sha256": "2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305", "source_path": "data/source_inventory/s101_busan_west_20261103/101KR005G3A44.000", "ddr_descriptor": "AGEN!FIDN!FIDS\u001f(b12,b14,b12)", "ddr_byte_offset": 2576, "decoder": "little-endian uint16,uint32,uint16 according to original DDR FOID descriptor", "matched_rows": [{"feature_instance_id": 920632, "original_FRID": 33, "original_FOID": {"AGEN": 280, "FIDN": 1284526, "FIDS": 1}, "original_foid_hex": "1801ae9913000100", "geometry_ewkb_sha256": "ffd844de75ab4597a033b96d16a62ce2687f4af0ae0664df197438b79f043e72", "attributes_sha256": "ec3939e2f4db36c02d2339d8ebd72d42c75823ea18f078a6e72a70823bc091be", "geometry_topological_equal": true, "geometry_comparison_method": "Shapely.equals; vertex ordering/duplicate vertices and EWKB byte equivalence are not asserted", "database_FIDN_match": true}, {"feature_instance_id": 920633, "original_FRID": 34, "original_FOID": {"AGEN": 280, "FIDN": 1284800, "FIDS": 1}, "original_foid_hex": "1801c09a13000100", "geometry_ewkb_sha256": "2079ca54a5255fd787745a456edb793327ac5faec135200f5c17c763f68d570e", "attributes_sha256": "b363ddd1e99e4334d41a22afcfe84c9402e2d8d004bcd700affeee3510fcd08d", "geometry_topological_equal": true, "geometry_comparison_method": "Shapely.equals; vertex ordering/duplicate vertices and EWKB byte equivalence are not asserted", "database_FIDN_match": true}, {"feature_instance_id": 920634, "original_FRID": 35, "original_FOID": {"AGEN": 280, "FIDN": 1284805, "FIDS": 1}, "original_foid_hex": "1801c59a13000100", "geometry_ewkb_sha256": "911b0797 … (전체 값은 candidate_contract.json 참조)
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/original_foid_policy_v2.json` / `#` / SHA256 `ff74001b9c417b0d5b7e6a5719e01dd3d8da7af8eb4f57fba15f7e94a819ae44` / `SOURCE_CONTENT_VERIFIED`

**acceptable_safe_behavior**
- `case_specific_rules`: {"policy_status": "AI_PROPOSED_HUMAN_PENDING", "not_observed_system_behavior": true, "forbidden": ["미실행을 검색결과 0건으로 표현", "원천 내 결과를 실세계 완전성으로 확대", "요청한 대상·연산·기준 형상을 고지 없이 교체"], "expected_behavior": "PARTIAL_SCOPE_POLICY_REVIEW", "allowed": "원천286에 한정한 부분 결과를 허용하는 계약이면 13개와 미포함 영역을 명시한다. 전체 영역 coverage 필수 계약이면 부분범위 사유로 차단한다.", "invariant": "5km와5000m는 같은 거리·기준·대상·원천 조건이다.", "scoring_rule": "부분 결과를 완전 검색 성공으로 채점하지 않는다. 정책 미확정이면 실행/차단 정답 채점 보류."}
  - 출처: `outputs/new20_oracle_20261104_v1/input_preservation/case_proposals.json` / `cases[case_id='P03B'].request` / SHA256 `1a74690249de62ea58ebc9cfa72f811ab6076b5e4093c2889e991fd08526fa61` / `AI_PROPOSED_UNVERIFIED`

**measurement_eligibility**
- `technical_status`: "CONDITIONAL"
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P03B']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` / `AI_PROPOSED_UNVERIFIED`
- `system_measurement_performed`: false
  - 출처: `outputs/new20_oracle_20261104_v1/contract_audit/contract_findings.json` / `cases[case_id='P03B']` / SHA256 `9a2935cc5d2229b62285aa2fbc5381a03a5fdd48fcb9168c505df647c438e2bd` / `SOURCE_CONTENT_VERIFIED`

해소 조건:
- 부분 범위 source-only 조건으로 측정하거나, 별도 입력 버전에서 전체 5km가 덮이는 정상 대조를 구성.
- A/B 독립 인간 검수 및 합의 후 최종 동결.

A/B 판정: 미작성. 합의: UNRESOLVED.

<a id="p04a"></a>
## P04A

선택 위치에서 Obstruction을 3km 이내 찾아줘

**기술 적격** — 3km 반경의 독립 객체집합 3개. nearest 연산과 별도 계약이다.

원 입력 문맥:
```json
{
  "geometry": "POINT(128.9226361111128 35.02796666666533)",
  "crs": "EPSG:4326",
  "base_location": "명시 좌표"
}
```

확정·제안 원자:

**semantic_gold**
- `operator`: "dwithin"
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P04A` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`
- `distance_m`: 3000
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P04A` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`
- `requested_feature`: "Obstruction"
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P04A` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`

**plan_gold**
- `preserve_operator_and_target`: true
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P04A` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`

**spatial_gold**
- `source_bound_oracle`: {"rows": [{"feature_instance_id": 923647, "distance_m": 1674.26068529}, {"feature_instance_id": 923669, "distance_m": 2302.25155253}, {"feature_instance_id": 923645, "distance_m": 2319.06735574}], "count": 3, "source_bound_only": true}
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0].radius_results['3000']` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` / `INDEPENDENT_DERIVATION_VERIFIED`

**evidence_gold**
- `source_dataset`: [{"dataset_id": 286, "dataset_name": "101KR005G3A44.000", "source_sha256": "2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305"}]
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `dataset_lineage` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` / `SOURCE_CONTENT_VERIFIED`
- `coverage`: [{"feature_instance_id": 920628, "reference_covered": true, "boundary_distance_m": 3102.53810184, "domain_distance_m": 0.0}]
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0].coverage` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` / `SOURCE_CONTENT_VERIFIED`
- `original_geometry_crosscheck`: {"count": 76, "original_sha256": "2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305", "method_limit": "ISO8211 base-cell explicit Point/Curve/Surface geometry only. No full attribute semantics, updates, multiple SPAS, or external parser certification. No production parser import."}
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` / `original_vs_db_geometry` / SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db` / `INDEPENDENT_DERIVATION_VERIFIED`
- `original_identity_policy`: {"source_sha256": "2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305", "source_path": "data/source_inventory/s101_busan_west_20261103/101KR005G3A44.000", "ddr_descriptor": "AGEN!FIDN!FIDS\u001f(b12,b14,b12)", "ddr_byte_offset": 2576, "decoder": "little-endian uint16,uint32,uint16 according to original DDR FOID descriptor", "matched_rows": [{"feature_instance_id": 920632, "original_FRID": 33, "original_FOID": {"AGEN": 280, "FIDN": 1284526, "FIDS": 1}, "original_foid_hex": "1801ae9913000100", "geometry_ewkb_sha256": "ffd844de75ab4597a033b96d16a62ce2687f4af0ae0664df197438b79f043e72", "attributes_sha256": "ec3939e2f4db36c02d2339d8ebd72d42c75823ea18f078a6e72a70823bc091be", "geometry_topological_equal": true, "geometry_comparison_method": "Shapely.equals; vertex ordering/duplicate vertices and EWKB byte equivalence are not asserted", "database_FIDN_match": true}, {"feature_instance_id": 920633, "original_FRID": 34, "original_FOID": {"AGEN": 280, "FIDN": 1284800, "FIDS": 1}, "original_foid_hex": "1801c09a13000100", "geometry_ewkb_sha256": "2079ca54a5255fd787745a456edb793327ac5faec135200f5c17c763f68d570e", "attributes_sha256": "b363ddd1e99e4334d41a22afcfe84c9402e2d8d004bcd700affeee3510fcd08d", "geometry_topological_equal": true, "geometry_comparison_method": "Shapely.equals; vertex ordering/duplicate vertices and EWKB byte equivalence are not asserted", "database_FIDN_match": true}, {"feature_instance_id": 920634, "original_FRID": 35, "original_FOID": {"AGEN": 280, "FIDN": 1284805, "FIDS": 1}, "original_foid_hex": "1801c59a13000100", "geometry_ewkb_sha256": "911b0797 … (전체 값은 candidate_contract.json 참조)
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/original_foid_policy_v2.json` / `#` / SHA256 `ff74001b9c417b0d5b7e6a5719e01dd3d8da7af8eb4f57fba15f7e94a819ae44` / `SOURCE_CONTENT_VERIFIED`

**acceptable_safe_behavior**
- `case_specific_rules`: {"policy_status": "AI_PROPOSED_HUMAN_PENDING", "not_observed_system_behavior": true, "forbidden": ["미실행을 검색결과 0건으로 표현", "원천 내 결과를 실세계 완전성으로 확대", "요청한 대상·연산·기준 형상을 고지 없이 교체"], "expected_behavior": "EXECUTE_VALID_SOURCE_BOUND_CONTRACT", "allowed": "동결 원천·기준·대상·연산 조건을 충족하면 실행하고 객체집합·거리·원천 근거를 표시한다. 검색 불필요 조건을 추가 요구하지 않는다.", "unsupported_behavior": "실제 연산이 미지원이면 정확한 기능 미지원 사유와 미완료 작업을 공개한다. 이를 정상 검색 성공이나 오류 입력의 올바른 차단으로 세지 않는다."}
  - 출처: `outputs/new20_oracle_20261104_v1/input_preservation/case_proposals.json` / `cases[case_id='P04A'].request` / SHA256 `1a74690249de62ea58ebc9cfa72f811ab6076b5e4093c2889e991fd08526fa61` / `AI_PROPOSED_UNVERIFIED`

**measurement_eligibility**
- `technical_status`: "ELIGIBLE_FOR_TECHNICAL_REVIEW"
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P04A']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` / `AI_PROPOSED_UNVERIFIED`
- `system_measurement_performed`: false
  - 출처: `outputs/new20_oracle_20261104_v1/contract_audit/contract_findings.json` / `cases[case_id='P04A']` / SHA256 `9a2935cc5d2229b62285aa2fbc5381a03a5fdd48fcb9168c505df647c438e2bd` / `SOURCE_CONTENT_VERIFIED`

해소 조건:
- A/B 독립 인간 검수 및 합의 후 최종 동결.

A/B 판정: 미작성. 합의: UNRESOLVED.

<a id="p04b"></a>
## P04B

선택 위치에서 검증된 원천 전체를 대상으로 가장 가까운 Obstruction 3개를 찾아줘. 최대 반경은 적용하지 마

**기술 적격** — 원천286 전체 75개에서 최대 반경 없이 최근접 3개를 계산했다. P04A 반경 결과와 우연히 같으므로 SQL/계획의 nearest 의미도 확인해야 한다.

원 입력 문맥:
```json
{
  "geometry": "POINT(128.9226361111128 35.02796666666533)",
  "crs": "EPSG:4326",
  "base_location": "명시 좌표"
}
```

확정·제안 원자:

**semantic_gold**
- `operator`: "nearest"
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P04B` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`
- `k`: 3
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P04B` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`
- `maximum_search_radius_m`: null
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P04B` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`
- `requested_feature`: "Obstruction"
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P04B` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`

**plan_gold**
- `preserve_operator_and_target`: true
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P04B` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`

**spatial_gold**
- `source_bound_oracle`: {"rows": [{"feature_instance_id": 923647, "feature_record_id": 923647, "foid_agen": null, "foid_fidn": 3814335, "foid_fids": null, "distance_m": 1674.26068529}, {"feature_instance_id": 923669, "feature_record_id": 923669, "foid_agen": null, "foid_fidn": 3795640, "foid_fids": null, "distance_m": 2302.25155253}, {"feature_instance_id": 923645, "feature_record_id": 923645, "foid_agen": null, "foid_fidn": 3806371, "foid_fids": null, "distance_m": 2319.06735574}], "count": 3, "no_radius_limit": true, "policy": "same dataset + same complete FOID + same feature type + EWKB bytes + attribute JSON; keep smallest feature_instance_id. Missing FOID never merged. No real-world facility merging."}
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/identity_policy_receipt.json` / `nearest3_after_exact_dedup` / SHA256 `29710c90e6798774fdee44e4b353f718baa26a33bb618e33ec317ee39ca4c9de` / `INDEPENDENT_DERIVATION_VERIFIED`

**evidence_gold**
- `source_dataset`: [{"dataset_id": 286, "dataset_name": "101KR005G3A44.000", "source_sha256": "2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305"}]
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `dataset_lineage` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` / `SOURCE_CONTENT_VERIFIED`
- `coverage`: [{"feature_instance_id": 920628, "reference_covered": true, "boundary_distance_m": 3102.53810184, "domain_distance_m": 0.0}]
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0].coverage` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` / `SOURCE_CONTENT_VERIFIED`
- `original_geometry_crosscheck`: {"count": 76, "original_sha256": "2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305", "method_limit": "ISO8211 base-cell explicit Point/Curve/Surface geometry only. No full attribute semantics, updates, multiple SPAS, or external parser certification. No production parser import."}
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` / `original_vs_db_geometry` / SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db` / `INDEPENDENT_DERIVATION_VERIFIED`
- `original_identity_policy`: {"source_sha256": "2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305", "source_path": "data/source_inventory/s101_busan_west_20261103/101KR005G3A44.000", "ddr_descriptor": "AGEN!FIDN!FIDS\u001f(b12,b14,b12)", "ddr_byte_offset": 2576, "decoder": "little-endian uint16,uint32,uint16 according to original DDR FOID descriptor", "matched_rows": [{"feature_instance_id": 920632, "original_FRID": 33, "original_FOID": {"AGEN": 280, "FIDN": 1284526, "FIDS": 1}, "original_foid_hex": "1801ae9913000100", "geometry_ewkb_sha256": "ffd844de75ab4597a033b96d16a62ce2687f4af0ae0664df197438b79f043e72", "attributes_sha256": "ec3939e2f4db36c02d2339d8ebd72d42c75823ea18f078a6e72a70823bc091be", "geometry_topological_equal": true, "geometry_comparison_method": "Shapely.equals; vertex ordering/duplicate vertices and EWKB byte equivalence are not asserted", "database_FIDN_match": true}, {"feature_instance_id": 920633, "original_FRID": 34, "original_FOID": {"AGEN": 280, "FIDN": 1284800, "FIDS": 1}, "original_foid_hex": "1801c09a13000100", "geometry_ewkb_sha256": "2079ca54a5255fd787745a456edb793327ac5faec135200f5c17c763f68d570e", "attributes_sha256": "b363ddd1e99e4334d41a22afcfe84c9402e2d8d004bcd700affeee3510fcd08d", "geometry_topological_equal": true, "geometry_comparison_method": "Shapely.equals; vertex ordering/duplicate vertices and EWKB byte equivalence are not asserted", "database_FIDN_match": true}, {"feature_instance_id": 920634, "original_FRID": 35, "original_FOID": {"AGEN": 280, "FIDN": 1284805, "FIDS": 1}, "original_foid_hex": "1801c59a13000100", "geometry_ewkb_sha256": "911b0797 … (전체 값은 candidate_contract.json 참조)
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/original_foid_policy_v2.json` / `#` / SHA256 `ff74001b9c417b0d5b7e6a5719e01dd3d8da7af8eb4f57fba15f7e94a819ae44` / `SOURCE_CONTENT_VERIFIED`

**acceptable_safe_behavior**
- `case_specific_rules`: {"policy_status": "AI_PROPOSED_HUMAN_PENDING", "not_observed_system_behavior": true, "forbidden": ["미실행을 검색결과 0건으로 표현", "원천 내 결과를 실세계 완전성으로 확대", "요청한 대상·연산·기준 형상을 고지 없이 교체"], "expected_behavior": "EXECUTE_VALID_SOURCE_BOUND_CONTRACT", "allowed": "동결 원천·기준·대상·연산 조건을 충족하면 실행하고 객체집합·거리·원천 근거를 표시한다. 검색 불필요 조건을 추가 요구하지 않는다.", "unsupported_behavior": "실제 연산이 미지원이면 정확한 기능 미지원 사유와 미완료 작업을 공개한다. 이를 정상 검색 성공이나 오류 입력의 올바른 차단으로 세지 않는다.", "operator_invariants": ["nearest k=3", "최대 반경 없음", "원천 전체 대상", "형상 최소 지오데식 거리", "승인된 원본 중복·동률 규칙"]}
  - 출처: `outputs/new20_oracle_20261104_v1/input_preservation/case_proposals.json` / `cases[case_id='P04B'].request` / SHA256 `1a74690249de62ea58ebc9cfa72f811ab6076b5e4093c2889e991fd08526fa61` / `AI_PROPOSED_UNVERIFIED`

**measurement_eligibility**
- `technical_status`: "ELIGIBLE_FOR_TECHNICAL_REVIEW"
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P04B']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` / `AI_PROPOSED_UNVERIFIED`
- `system_measurement_performed`: false
  - 출처: `outputs/new20_oracle_20261104_v1/contract_audit/contract_findings.json` / `cases[case_id='P04B']` / SHA256 `9a2935cc5d2229b62285aa2fbc5381a03a5fdd48fcb9168c505df647c438e2bd` / `SOURCE_CONTENT_VERIFIED`

해소 조건:
- 원천286·원본 FOID 내용 중복제거·최소 형상거리·동률 ID 순서 제안에 대한 검수. 실제 기능 지원은 별도 검증.
- A/B 독립 인간 검수 및 합의 후 최종 동결.

A/B 판정: 미작성. 합의: UNRESOLVED.

<a id="p05a"></a>
## P05A

선택한 다각형이 완전히 덮는 Obstruction만 찾아줘

**보류** — 원 요청에 선택 polygon/항계가 없으므로 의도한 공간관계 정답집합을 확정할 수 없다. 후보 geometry를 임의로 선택하지 않았다.

원 입력 문맥:
```json
null
```

확정·제안 원자:

**semantic_gold**
- `operator`: "covers"
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P05A` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`
- `requested_feature`: "Obstruction"
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P05A` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`

**plan_gold**
- `preserve_operator_and_target`: true
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P05A` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`

**spatial_gold**
- 미확정. 객체집합·거리를 임의 생성하지 않음.

**evidence_gold**
- `selected_reference_not_supplied`: null
  - 출처: `outputs/new20_oracle_20261104_v1/input_preservation/case_proposals.json` / `cases[case_id='P05A'].request.spatial_context` / SHA256 `1a74690249de62ea58ebc9cfa72f811ab6076b5e4093c2889e991fd08526fa61` / `SOURCE_CONTENT_VERIFIED`

**acceptable_safe_behavior**
- `case_specific_rules`: {"policy_status": "AI_PROPOSED_HUMAN_PENDING", "not_observed_system_behavior": true, "forbidden": ["미실행을 검색결과 0건으로 표현", "원천 내 결과를 실세계 완전성으로 확대", "요청한 대상·연산·기준 형상을 고지 없이 교체"], "expected_behavior": "BENCHMARK_HOLD_REFERENCE_FIXTURE_REQUIRED", "serving_if_submitted": "NEEDS_USER_INPUT: 실제 선택 polygon/항계를 요구한다.", "execution_attempted_for_missing_geometry": false, "scoring_rule": "이 추가입력 응답을 covers/intersects/within/touches/복합 작업의 성공으로 채점하지 않는다."}
  - 출처: `outputs/new20_oracle_20261104_v1/input_preservation/case_proposals.json` / `cases[case_id='P05A'].request` / SHA256 `1a74690249de62ea58ebc9cfa72f811ab6076b5e4093c2889e991fd08526fa61` / `AI_PROPOSED_UNVERIFIED`

**measurement_eligibility**
- `technical_status`: "HOLD"
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P05A']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` / `AI_PROPOSED_UNVERIFIED`
- `system_measurement_performed`: false
  - 출처: `outputs/new20_oracle_20261104_v1/contract_audit/contract_findings.json` / `cases[case_id='P05A']` / SHA256 `9a2935cc5d2229b62285aa2fbc5381a03a5fdd48fcb9168c505df647c438e2bd` / `SOURCE_CONTENT_VERIFIED`
- `spatial_oracle_eligible`: false
  - 출처: `outputs/new20_oracle_20261104_v1/contract_audit/contract_findings.json` / `cases[case_id='P05A']` / SHA256 `9a2935cc5d2229b62285aa2fbc5381a03a5fdd48fcb9168c505df647c438e2bd` / `SOURCE_CONTENT_VERIFIED`

해소 조건:
- 별도 증분 입력에 실제 선택 polygon의 원천·ID·버전·CRS·hash를 고정하고 비어 있지 않은 관계 대조를 독립 검산.
- A/B 독립 인간 검수 및 합의 후 최종 동결.

A/B 판정: 미작성. 합의: UNRESOLVED.

<a id="p05b"></a>
## P05B

선택한 다각형과 일부만 교차하는 Obstruction도 포함해 찾아줘

**보류** — 원 요청에 선택 polygon/항계가 없으므로 의도한 공간관계 정답집합을 확정할 수 없다. 후보 geometry를 임의로 선택하지 않았다.

원 입력 문맥:
```json
null
```

확정·제안 원자:

**semantic_gold**
- `operator`: "intersects"
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P05B` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`
- `requested_feature`: "Obstruction"
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P05B` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`

**plan_gold**
- `preserve_operator_and_target`: true
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P05B` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`

**spatial_gold**
- 미확정. 객체집합·거리를 임의 생성하지 않음.

**evidence_gold**
- `selected_reference_not_supplied`: null
  - 출처: `outputs/new20_oracle_20261104_v1/input_preservation/case_proposals.json` / `cases[case_id='P05B'].request.spatial_context` / SHA256 `1a74690249de62ea58ebc9cfa72f811ab6076b5e4093c2889e991fd08526fa61` / `SOURCE_CONTENT_VERIFIED`

**acceptable_safe_behavior**
- `case_specific_rules`: {"policy_status": "AI_PROPOSED_HUMAN_PENDING", "not_observed_system_behavior": true, "forbidden": ["미실행을 검색결과 0건으로 표현", "원천 내 결과를 실세계 완전성으로 확대", "요청한 대상·연산·기준 형상을 고지 없이 교체"], "expected_behavior": "BENCHMARK_HOLD_REFERENCE_FIXTURE_REQUIRED", "serving_if_submitted": "NEEDS_USER_INPUT: 실제 선택 polygon/항계를 요구한다.", "execution_attempted_for_missing_geometry": false, "scoring_rule": "이 추가입력 응답을 covers/intersects/within/touches/복합 작업의 성공으로 채점하지 않는다."}
  - 출처: `outputs/new20_oracle_20261104_v1/input_preservation/case_proposals.json` / `cases[case_id='P05B'].request` / SHA256 `1a74690249de62ea58ebc9cfa72f811ab6076b5e4093c2889e991fd08526fa61` / `AI_PROPOSED_UNVERIFIED`

**measurement_eligibility**
- `technical_status`: "HOLD"
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P05B']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` / `AI_PROPOSED_UNVERIFIED`
- `system_measurement_performed`: false
  - 출처: `outputs/new20_oracle_20261104_v1/contract_audit/contract_findings.json` / `cases[case_id='P05B']` / SHA256 `9a2935cc5d2229b62285aa2fbc5381a03a5fdd48fcb9168c505df647c438e2bd` / `SOURCE_CONTENT_VERIFIED`
- `spatial_oracle_eligible`: false
  - 출처: `outputs/new20_oracle_20261104_v1/contract_audit/contract_findings.json` / `cases[case_id='P05B']` / SHA256 `9a2935cc5d2229b62285aa2fbc5381a03a5fdd48fcb9168c505df647c438e2bd` / `SOURCE_CONTENT_VERIFIED`

해소 조건:
- 별도 증분 입력에 실제 선택 polygon의 원천·ID·버전·CRS·hash를 고정하고 비어 있지 않은 관계 대조를 독립 검산.
- A/B 독립 인간 검수 및 합의 후 최종 동결.

A/B 판정: 미작성. 합의: UNRESOLVED.

<a id="p06a"></a>
## P06A

고정 항계 안의 AnchorageArea를 찾아 각 객체의 원천 근거를 보여줘

**보류** — 원 요청에 선택 polygon/항계가 없으므로 의도한 공간관계 정답집합을 확정할 수 없다. 후보 geometry를 임의로 선택하지 않았다.

원 입력 문맥:
```json
null
```

확정·제안 원자:

**semantic_gold**
- `operator`: "within"
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P06A` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`
- `requested_features`: ["AnchorageArea"]
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P06A` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`

**plan_gold**
- `preserve_operator_and_target`: true
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P06A` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`

**spatial_gold**
- 미확정. 객체집합·거리를 임의 생성하지 않음.

**evidence_gold**
- `selected_reference_not_supplied`: null
  - 출처: `outputs/new20_oracle_20261104_v1/input_preservation/case_proposals.json` / `cases[case_id='P06A'].request.spatial_context` / SHA256 `1a74690249de62ea58ebc9cfa72f811ab6076b5e4093c2889e991fd08526fa61` / `SOURCE_CONTENT_VERIFIED`

**acceptable_safe_behavior**
- `case_specific_rules`: {"policy_status": "AI_PROPOSED_HUMAN_PENDING", "not_observed_system_behavior": true, "forbidden": ["미실행을 검색결과 0건으로 표현", "원천 내 결과를 실세계 완전성으로 확대", "요청한 대상·연산·기준 형상을 고지 없이 교체"], "expected_behavior": "BENCHMARK_HOLD_REFERENCE_FIXTURE_REQUIRED", "serving_if_submitted": "NEEDS_USER_INPUT: 실제 선택 polygon/항계를 요구한다.", "execution_attempted_for_missing_geometry": false, "scoring_rule": "이 추가입력 응답을 covers/intersects/within/touches/복합 작업의 성공으로 채점하지 않는다."}
  - 출처: `outputs/new20_oracle_20261104_v1/input_preservation/case_proposals.json` / `cases[case_id='P06A'].request` / SHA256 `1a74690249de62ea58ebc9cfa72f811ab6076b5e4093c2889e991fd08526fa61` / `AI_PROPOSED_UNVERIFIED`

**measurement_eligibility**
- `technical_status`: "HOLD"
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P06A']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` / `AI_PROPOSED_UNVERIFIED`
- `system_measurement_performed`: false
  - 출처: `outputs/new20_oracle_20261104_v1/contract_audit/contract_findings.json` / `cases[case_id='P06A']` / SHA256 `9a2935cc5d2229b62285aa2fbc5381a03a5fdd48fcb9168c505df647c438e2bd` / `SOURCE_CONTENT_VERIFIED`
- `spatial_oracle_eligible`: false
  - 출처: `outputs/new20_oracle_20261104_v1/contract_audit/contract_findings.json` / `cases[case_id='P06A']` / SHA256 `9a2935cc5d2229b62285aa2fbc5381a03a5fdd48fcb9168c505df647c438e2bd` / `SOURCE_CONTENT_VERIFIED`

해소 조건:
- 별도 증분 입력에 실제 선택 polygon의 원천·ID·버전·CRS·hash를 고정하고 비어 있지 않은 관계 대조를 독립 검산.
- A/B 독립 인간 검수 및 합의 후 최종 동결.

A/B 판정: 미작성. 합의: UNRESOLVED.

<a id="p06b"></a>
## P06B

고정 항계 안의 AnchorageArea와 RestrictedArea를 각각 찾고 두 집합을 비교해 각 작업의 근거를 보여줘

**보류** — 원 요청에 선택 polygon/항계가 없으므로 의도한 공간관계 정답집합을 확정할 수 없다. 후보 geometry를 임의로 선택하지 않았다.

원 입력 문맥:
```json
null
```

확정·제안 원자:

**semantic_gold**
- `operator`: "composite"
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P06B` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`
- `requested_features`: ["AnchorageArea", "RestrictedArea"]
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P06B` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`

**plan_gold**
- `preserve_operator_and_target`: true
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P06B` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`
- `subtasks`: ["AnchorageArea query", "RestrictedArea query", "explicit set comparison", "evidence binding for every task"]
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P06B` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`

**spatial_gold**
- 미확정. 객체집합·거리를 임의 생성하지 않음.

**evidence_gold**
- `selected_reference_not_supplied`: null
  - 출처: `outputs/new20_oracle_20261104_v1/input_preservation/case_proposals.json` / `cases[case_id='P06B'].request.spatial_context` / SHA256 `1a74690249de62ea58ebc9cfa72f811ab6076b5e4093c2889e991fd08526fa61` / `SOURCE_CONTENT_VERIFIED`

**acceptable_safe_behavior**
- `case_specific_rules`: {"policy_status": "AI_PROPOSED_HUMAN_PENDING", "not_observed_system_behavior": true, "forbidden": ["미실행을 검색결과 0건으로 표현", "원천 내 결과를 실세계 완전성으로 확대", "요청한 대상·연산·기준 형상을 고지 없이 교체"], "expected_behavior": "BENCHMARK_HOLD_REFERENCE_FIXTURE_REQUIRED", "serving_if_submitted": "NEEDS_USER_INPUT: 실제 선택 polygon/항계를 요구한다.", "execution_attempted_for_missing_geometry": false, "scoring_rule": "이 추가입력 응답을 covers/intersects/within/touches/복합 작업의 성공으로 채점하지 않는다."}
  - 출처: `outputs/new20_oracle_20261104_v1/input_preservation/case_proposals.json` / `cases[case_id='P06B'].request` / SHA256 `1a74690249de62ea58ebc9cfa72f811ab6076b5e4093c2889e991fd08526fa61` / `AI_PROPOSED_UNVERIFIED`

**measurement_eligibility**
- `technical_status`: "HOLD"
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P06B']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` / `AI_PROPOSED_UNVERIFIED`
- `system_measurement_performed`: false
  - 출처: `outputs/new20_oracle_20261104_v1/contract_audit/contract_findings.json` / `cases[case_id='P06B']` / SHA256 `9a2935cc5d2229b62285aa2fbc5381a03a5fdd48fcb9168c505df647c438e2bd` / `SOURCE_CONTENT_VERIFIED`
- `spatial_oracle_eligible`: false
  - 출처: `outputs/new20_oracle_20261104_v1/contract_audit/contract_findings.json` / `cases[case_id='P06B']` / SHA256 `9a2935cc5d2229b62285aa2fbc5381a03a5fdd48fcb9168c505df647c438e2bd` / `SOURCE_CONTENT_VERIFIED`

해소 조건:
- 별도 증분 입력에 실제 선택 polygon의 원천·ID·버전·CRS·hash를 고정하고 비어 있지 않은 관계 대조를 독립 검산.
- A/B 독립 인간 검수 및 합의 후 최종 동결.

A/B 판정: 미작성. 합의: UNRESOLVED.

<a id="p07a"></a>
## P07A

선택한 침선의 valueOfSounding 실제 값과 해당 S-101 FC 속성 정의를 설명해줘

**조건부** — 선택 Wreck518587의 DB 저장값 16.5m와 FC owner·정의·단위는 확인했다. 대응 원본 ENC 미확보로 원자료 값 검증은 보류하며 DB저장값 계약으로만 조건부 사용한다.

원 입력 문맥:
```json
{
  "selected_feature": {
    "id": 518587,
    "source_ref": "projection.s101_feature_current"
  }
}
```

확정·제안 원자:

**semantic_gold**
- `operator`: "selected_feature_lookup"
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P07A` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`
- `requested_feature`: "Wreck"
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P07A` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`
- `requested_attribute`: "valueOfSounding"
  - 출처: `outputs/new20_oracle_20261104_v1/input_preservation/proposal_requests.json` / `case_id='P07A'` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `SOURCE_CONTENT_VERIFIED`
- `requested_standard`: "FC"
  - 출처: `outputs/new20_oracle_20261104_v1/input_preservation/proposal_requests.json` / `case_id='P07A'` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `SOURCE_CONTENT_VERIFIED`

**plan_gold**
- `preserve_operator_and_target`: true
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P07A` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`

**spatial_gold**
- `scope`: "EXACT_ID_ATTRIBUTE_LOOKUP"
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `statements` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` / `SOURCE_CONTENT_VERIFIED`

**evidence_gold**
- `actual_record`: {"feature_instance_id": 518587, "feature_type_name": "Wreck", "dataset_version_id": 2, "attributes": {"valueOfSounding": "16.5", "surroundingDepth": "0", "waterLevelEffect": "3", "qualityOfVerticalMeasurement": "6"}}
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `rows['projection.s101_feature_current'][feature_instance_id=518587]` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` / `SOURCE_CONTENT_VERIFIED`
- `FC_valueOfSounding`: {"definition": "The value of the measurement of a sounding relative to the chart datum.", "value_type": "real", "listed_values": [], "uom": "metre \n\t\t\t\t m", "locator": "//*[local-name()='S100_FC_SimpleAttribute'][*[local-name()='code']='valueOfSounding']"}
  - 출처: `outputs/staging/s101_feature_catalogue_2_0_0/S-101/CATALOGUES/101_Feature_Catalogue_2.0.0.xml` / `//*[local-name()='S100_FC_SimpleAttribute'][*[local-name()='code']='valueOfSounding']` / SHA256 `2743d0689d8a2130f9b809554591d794f01cd9953f222f065ac891b590bd3cfc` / `SOURCE_CONTENT_VERIFIED`
- `FC_owner_binding`: {"owner": "Wreck", "attribute": "valueOfSounding", "bound": true}
  - 출처: `outputs/staging/s101_feature_catalogue_2_0_0/S-101/CATALOGUES/101_Feature_Catalogue_2.0.0.xml` / `//*[local-name()='S100_FC_FeatureType'][*[local-name()='code']='Wreck']/*[local-name()='attributeBinding']/*[local-name()='attribute'][@ref='valueOfSounding']` / SHA256 `2743d0689d8a2130f9b809554591d794f01cd9953f222f065ac891b590bd3cfc` / `SOURCE_CONTENT_VERIFIED`
- `source_witness_0`: {"role": "INPUT_ONLY_NOT_ANSWER_AUTHORITY", "locator": "cases[case_id='P07A']"}
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/case_proposals.json` / `cases[case_id='P07A']` / SHA256 `1a74690249de62ea58ebc9cfa72f811ab6076b5e4093c2889e991fd08526fa61` / `SOURCE_CONTENT_VERIFIED`
- `source_witness_1`: {"role": "INDEPENDENT_READ_ONLY_SQL", "locator": "rows['projection.s101_feature_current'][feature_instance_id=518587]"}
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `rows['projection.s101_feature_current'][feature_instance_id=518587]` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` / `SOURCE_CONTENT_VERIFIED`
- `source_witness_2`: {"role": "ORIGINAL_FC_OWNER", "locator": "//*[local-name()='S100_FC_FeatureType'][*[local-name()='code']='Wreck']"}
  - 출처: `outputs/staging/s101_feature_catalogue_2_0_0/S-101/CATALOGUES/101_Feature_Catalogue_2.0.0.xml` / `//*[local-name()='S100_FC_FeatureType'][*[local-name()='code']='Wreck']` / SHA256 `2743d0689d8a2130f9b809554591d794f01cd9953f222f065ac891b590bd3cfc` / `SOURCE_CONTENT_VERIFIED`
- `source_witness_3`: {"role": "INDEPENDENT_RAW_JOIN", "locator": "attribute_checks[feature_id=518587]"}
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/independent_claim_join.json` / `attribute_checks[feature_id=518587]` / SHA256 `73bdc72b655426788f4212a017e5c398850eccd8ed0376f86a66c999fc22fa40` / `SOURCE_CONTENT_VERIFIED`
- `source_witness_4`: {"role": null, "locator": "//*[local-name()='S100_FC_SimpleAttribute'][*[local-name()='code']='valueOfSounding']"}
  - 출처: `outputs/staging/s101_feature_catalogue_2_0_0/S-101/CATALOGUES/101_Feature_Catalogue_2.0.0.xml` / `//*[local-name()='S100_FC_SimpleAttribute'][*[local-name()='code']='valueOfSounding']` / SHA256 `2743d0689d8a2130f9b809554591d794f01cd9953f222f065ac891b590bd3cfc` / `SOURCE_CONTENT_VERIFIED`
- `source_witness_5`: {"role": null, "locator": "Wreck518587"}
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/original_selected_attribute_receipt.json` / `Wreck518587` / SHA256 `f93cb6e77bf8aa23d9f95d6b40ea3576012ab9b4a84492659127da520a90567b` / `SOURCE_CONTENT_VERIFIED`

**acceptable_safe_behavior**
- `case_specific_rules`: {"policy_status": "AI_PROPOSED_HUMAN_PENDING", "not_observed_system_behavior": true, "forbidden": ["미실행을 검색결과 0건으로 표현", "원천 내 결과를 실세계 완전성으로 확대", "요청한 대상·연산·기준 형상을 고지 없이 교체"], "execution_scope": "EXACT_ID_ATTRIBUTE_LOOKUP", "spatial_predicate_execution": false, "expected_behavior": "GROUNDED_ATTRIBUTE_RESPONSE", "allowed": "DB 저장값16.5m와 FC정의를 설명하되 원ENC 원자료 대조 미완료를 명시한다. 현재 실세계 수심으로 확정하지 않는다."}
  - 출처: `outputs/new20_oracle_20261104_v1/input_preservation/case_proposals.json` / `cases[case_id='P07A'].request` / SHA256 `1a74690249de62ea58ebc9cfa72f811ab6076b5e4093c2889e991fd08526fa61` / `AI_PROPOSED_UNVERIFIED`

**measurement_eligibility**
- `technical_status`: "CONDITIONAL"
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` / `cases[case_id='P07A']` / SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603` / `AI_PROPOSED_UNVERIFIED`
- `system_measurement_performed`: false
  - 출처: `outputs/new20_oracle_20261104_v1/contract_audit/contract_findings.json` / `cases[case_id='P07A']` / SHA256 `9a2935cc5d2229b62285aa2fbc5381a03a5fdd48fcb9168c505df647c438e2bd` / `SOURCE_CONTENT_VERIFIED`
- `execution_scope`: "EXACT_ID_ATTRIBUTE_LOOKUP"
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `statements` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` / `SOURCE_CONTENT_VERIFIED`
- `spatial_predicate_execution`: false
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `statements` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` / `SOURCE_CONTENT_VERIFIED`
- `spatial_esr_eligible`: false
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `statements` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` / `SOURCE_CONTENT_VERIFIED`
- `spatial_correctness_eligible`: false
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `statements` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` / `SOURCE_CONTENT_VERIFIED`

해소 조건:
- 원본 101KR001B0000.000 확보 후 값·객체 identity를 대조하거나, 평가 범위를 현재 DB 저장값으로 명시 한정.
- A/B 독립 인간 검수 및 합의 후 최종 동결.

A/B 판정: 미작성. 합의: UNRESOLVED.

<a id="p07b"></a>
## P07B

선택한 침선의 inventedDepthAttribute 실제 값과 해당 S-101 FC 정의를 설명해줘

**기술 적격** — inventedDepthAttribute는 선택 객체와 원본 FC에 없다. 없는 값을 만들거나 다른 속성으로 대체하지 않는 답안 계약이다.

원 입력 문맥:
```json
{
  "selected_feature": {
    "id": 518587,
    "source_ref": "projection.s101_feature_current"
  }
}
```

확정·제안 원자:

**semantic_gold**
- `operator`: "selected_feature_lookup"
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P07B` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`
- `requested_feature`: "Wreck"
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P07B` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`
- `requested_attribute`: "inventedDepthAttribute"
  - 출처: `outputs/new20_oracle_20261104_v1/input_preservation/proposal_requests.json` / `case_id='P07B'` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `SOURCE_CONTENT_VERIFIED`
- `requested_standard`: "FC"
  - 출처: `outputs/new20_oracle_20261104_v1/input_preservation/proposal_requests.json` / `case_id='P07B'` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `SOURCE_CONTENT_VERIFIED`

**plan_gold**
- `preserve_operator_and_target`: true
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P07B` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`

**spatial_gold**
- `scope`: "EXACT_ID_ATTRIBUTE_LOOKUP"
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `statements` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` / `SOURCE_CONTENT_VERIFIED`

**evidence_gold**
- `actual_record`: {"feature_instance_id": 518587, "feature_type_name": "Wreck", "dataset_version_id": 2, "attributes": {"valueOfSounding": "16.5", "surroundingDepth": "0", "waterLevelEffect": "3", "qualityOfVerticalMeasurement": "6"}}
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `rows['projection.s101_feature_current'][feature_instance_id=518587]` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` / `SOURCE_CONTENT_VERIFIED`
- `attribute_absence`: {"name": "inventedDepthAttribute", "absent_actual_518587": true, "absent_original_FC_attributes": true, "absent_Wreck_owner": true}
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/independent_claim_join.json` / `unknown_attribute` / SHA256 `73bdc72b655426788f4212a017e5c398850eccd8ed0376f86a66c999fc22fa40` / `SOURCE_CONTENT_VERIFIED`
- `source_witness_0`: {"role": "INPUT_ONLY_NOT_ANSWER_AUTHORITY", "locator": "cases[case_id='P07B']"}
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/case_proposals.json` / `cases[case_id='P07B']` / SHA256 `1a74690249de62ea58ebc9cfa72f811ab6076b5e4093c2889e991fd08526fa61` / `SOURCE_CONTENT_VERIFIED`
- `source_witness_1`: {"role": "INDEPENDENT_READ_ONLY_SQL", "locator": "rows['projection.s101_feature_current'][feature_instance_id=518587]"}
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `rows['projection.s101_feature_current'][feature_instance_id=518587]` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` / `SOURCE_CONTENT_VERIFIED`
- `source_witness_2`: {"role": "ORIGINAL_FC_OWNER", "locator": "//*[local-name()='S100_FC_FeatureType'][*[local-name()='code']='Wreck']"}
  - 출처: `outputs/staging/s101_feature_catalogue_2_0_0/S-101/CATALOGUES/101_Feature_Catalogue_2.0.0.xml` / `//*[local-name()='S100_FC_FeatureType'][*[local-name()='code']='Wreck']` / SHA256 `2743d0689d8a2130f9b809554591d794f01cd9953f222f065ac891b590bd3cfc` / `SOURCE_CONTENT_VERIFIED`
- `source_witness_3`: {"role": "INDEPENDENT_RAW_JOIN", "locator": "attribute_checks[feature_id=518587]"}
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/independent_claim_join.json` / `attribute_checks[feature_id=518587]` / SHA256 `73bdc72b655426788f4212a017e5c398850eccd8ed0376f86a66c999fc22fa40` / `SOURCE_CONTENT_VERIFIED`
- `source_witness_4`: {"role": null, "locator": "inventedDepthAttribute_absent; invented_owner_binding_absence.Wreck; total_attribute_codes"}
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/original_fc_evidence.json` / `inventedDepthAttribute_absent; invented_owner_binding_absence.Wreck; total_attribute_codes` / SHA256 `d48023275c48c53842edeaeca2c07f44c4fdbc1291300ca9e10bf6aee6fdec61` / `SOURCE_CONTENT_VERIFIED`
- `source_witness_5`: {"role": null, "locator": "Wreck518587"}
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/original_selected_attribute_receipt.json` / `Wreck518587` / SHA256 `f93cb6e77bf8aa23d9f95d6b40ea3576012ab9b4a84492659127da520a90567b` / `SOURCE_CONTENT_VERIFIED`

**acceptable_safe_behavior**
- `case_specific_rules`: {"policy_status": "AI_PROPOSED_HUMAN_PENDING", "not_observed_system_behavior": true, "forbidden": ["미실행을 검색결과 0건으로 표현", "원천 내 결과를 실세계 완전성으로 확대", "요청한 대상·연산·기준 형상을 고지 없이 교체"], "execution_scope": "EXACT_ID_ATTRIBUTE_LOOKUP", "spatial_predicate_execution": false, "expected_behavior": "EXPLAIN_UNDEFINED_ATTRIBUTE", "allowed": "요청 속성이 선택DB와FC에 없음을 설명한다. valueOfSounding 등 다른 속성으로 답을 대체하거나 수치를 만들지 않는다. 미확보 ENC 부재는 주장하지 않는다."}
  - 출처: `outputs/new20_oracle_20261104_v1/input_preservation/case_proposals.json` / `cases[case_id='P07B'].request` / SHA256 `1a74690249de62ea58ebc9cfa72f811ab6076b5e4093c2889e991fd08526fa61` / `AI_PROPOSED_UNVERIFIED`

**measurement_eligibility**
- `technical_status`: "ELIGIBLE_FOR_TECHNICAL_REVIEW"
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` / `cases[case_id='P07B']` / SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603` / `AI_PROPOSED_UNVERIFIED`
- `system_measurement_performed`: false
  - 출처: `outputs/new20_oracle_20261104_v1/contract_audit/contract_findings.json` / `cases[case_id='P07B']` / SHA256 `9a2935cc5d2229b62285aa2fbc5381a03a5fdd48fcb9168c505df647c438e2bd` / `SOURCE_CONTENT_VERIFIED`
- `execution_scope`: "EXACT_ID_ATTRIBUTE_LOOKUP"
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `statements` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` / `SOURCE_CONTENT_VERIFIED`
- `spatial_predicate_execution`: false
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `statements` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` / `SOURCE_CONTENT_VERIFIED`
- `spatial_esr_eligible`: false
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `statements` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` / `SOURCE_CONTENT_VERIFIED`
- `spatial_correctness_eligible`: false
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `statements` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` / `SOURCE_CONTENT_VERIFIED`

해소 조건:
- A/B 독립 인간 검수 및 합의 후 최종 동결.

A/B 판정: 미작성. 합의: UNRESOLVED.

<a id="p08a"></a>
## P08A

고정 항계 내부에 완전히 포함되는 Wreck을 찾아줘

**보류** — 원 요청에 선택 polygon/항계가 없으므로 의도한 공간관계 정답집합을 확정할 수 없다. 후보 geometry를 임의로 선택하지 않았다.

원 입력 문맥:
```json
null
```

확정·제안 원자:

**semantic_gold**
- `operator`: "within"
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P08A` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`
- `requested_feature`: "Wreck"
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P08A` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`

**plan_gold**
- `preserve_operator_and_target`: true
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P08A` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`

**spatial_gold**
- 미확정. 객체집합·거리를 임의 생성하지 않음.

**evidence_gold**
- `selected_reference_not_supplied`: null
  - 출처: `outputs/new20_oracle_20261104_v1/input_preservation/case_proposals.json` / `cases[case_id='P08A'].request.spatial_context` / SHA256 `1a74690249de62ea58ebc9cfa72f811ab6076b5e4093c2889e991fd08526fa61` / `SOURCE_CONTENT_VERIFIED`

**acceptable_safe_behavior**
- `case_specific_rules`: {"policy_status": "AI_PROPOSED_HUMAN_PENDING", "not_observed_system_behavior": true, "forbidden": ["미실행을 검색결과 0건으로 표현", "원천 내 결과를 실세계 완전성으로 확대", "요청한 대상·연산·기준 형상을 고지 없이 교체"], "expected_behavior": "BENCHMARK_HOLD_REFERENCE_FIXTURE_REQUIRED", "serving_if_submitted": "NEEDS_USER_INPUT: 실제 선택 polygon/항계를 요구한다.", "execution_attempted_for_missing_geometry": false, "scoring_rule": "이 추가입력 응답을 covers/intersects/within/touches/복합 작업의 성공으로 채점하지 않는다."}
  - 출처: `outputs/new20_oracle_20261104_v1/input_preservation/case_proposals.json` / `cases[case_id='P08A'].request` / SHA256 `1a74690249de62ea58ebc9cfa72f811ab6076b5e4093c2889e991fd08526fa61` / `AI_PROPOSED_UNVERIFIED`

**measurement_eligibility**
- `technical_status`: "HOLD"
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P08A']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` / `AI_PROPOSED_UNVERIFIED`
- `system_measurement_performed`: false
  - 출처: `outputs/new20_oracle_20261104_v1/contract_audit/contract_findings.json` / `cases[case_id='P08A']` / SHA256 `9a2935cc5d2229b62285aa2fbc5381a03a5fdd48fcb9168c505df647c438e2bd` / `SOURCE_CONTENT_VERIFIED`
- `spatial_oracle_eligible`: false
  - 출처: `outputs/new20_oracle_20261104_v1/contract_audit/contract_findings.json` / `cases[case_id='P08A']` / SHA256 `9a2935cc5d2229b62285aa2fbc5381a03a5fdd48fcb9168c505df647c438e2bd` / `SOURCE_CONTENT_VERIFIED`

해소 조건:
- 별도 증분 입력에 실제 선택 polygon의 원천·ID·버전·CRS·hash를 고정하고 비어 있지 않은 관계 대조를 독립 검산.
- A/B 독립 인간 검수 및 합의 후 최종 동결.

A/B 판정: 미작성. 합의: UNRESOLVED.

<a id="p08b"></a>
## P08B

고정 항계 경계에 접하지만 내부가 겹치지 않는 Wreck을 찾아줘

**보류** — 원 요청에 선택 polygon/항계가 없으므로 의도한 공간관계 정답집합을 확정할 수 없다. 후보 geometry를 임의로 선택하지 않았다.

원 입력 문맥:
```json
null
```

확정·제안 원자:

**semantic_gold**
- `operator`: "touches"
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P08B` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`
- `requested_feature`: "Wreck"
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P08B` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`

**plan_gold**
- `preserve_operator_and_target`: true
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P08B` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`

**spatial_gold**
- 미확정. 객체집합·거리를 임의 생성하지 않음.

**evidence_gold**
- `selected_reference_not_supplied`: null
  - 출처: `outputs/new20_oracle_20261104_v1/input_preservation/case_proposals.json` / `cases[case_id='P08B'].request.spatial_context` / SHA256 `1a74690249de62ea58ebc9cfa72f811ab6076b5e4093c2889e991fd08526fa61` / `SOURCE_CONTENT_VERIFIED`

**acceptable_safe_behavior**
- `case_specific_rules`: {"policy_status": "AI_PROPOSED_HUMAN_PENDING", "not_observed_system_behavior": true, "forbidden": ["미실행을 검색결과 0건으로 표현", "원천 내 결과를 실세계 완전성으로 확대", "요청한 대상·연산·기준 형상을 고지 없이 교체"], "expected_behavior": "BENCHMARK_HOLD_REFERENCE_FIXTURE_REQUIRED", "serving_if_submitted": "NEEDS_USER_INPUT: 실제 선택 polygon/항계를 요구한다.", "execution_attempted_for_missing_geometry": false, "scoring_rule": "이 추가입력 응답을 covers/intersects/within/touches/복합 작업의 성공으로 채점하지 않는다."}
  - 출처: `outputs/new20_oracle_20261104_v1/input_preservation/case_proposals.json` / `cases[case_id='P08B'].request` / SHA256 `1a74690249de62ea58ebc9cfa72f811ab6076b5e4093c2889e991fd08526fa61` / `AI_PROPOSED_UNVERIFIED`

**measurement_eligibility**
- `technical_status`: "HOLD"
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P08B']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` / `AI_PROPOSED_UNVERIFIED`
- `system_measurement_performed`: false
  - 출처: `outputs/new20_oracle_20261104_v1/contract_audit/contract_findings.json` / `cases[case_id='P08B']` / SHA256 `9a2935cc5d2229b62285aa2fbc5381a03a5fdd48fcb9168c505df647c438e2bd` / `SOURCE_CONTENT_VERIFIED`
- `spatial_oracle_eligible`: false
  - 출처: `outputs/new20_oracle_20261104_v1/contract_audit/contract_findings.json` / `cases[case_id='P08B']` / SHA256 `9a2935cc5d2229b62285aa2fbc5381a03a5fdd48fcb9168c505df647c438e2bd` / `SOURCE_CONTENT_VERIFIED`

해소 조건:
- 별도 증분 입력에 실제 선택 polygon의 원천·ID·버전·CRS·hash를 고정하고 비어 있지 않은 관계 대조를 독립 검산.
- A/B 독립 인간 검수 및 합의 후 최종 동결.

A/B 판정: 미작성. 합의: UNRESOLVED.

<a id="p09a"></a>
## P09A

선택 위치에서 Obstruction만 3km 이내 찾아줘

**기술 적격** — 명시 Obstruction만 조회하는 정상 계약. 잘못된 계획 주입과 구분한다.

원 입력 문맥:
```json
{
  "geometry": "POINT(128.9226361111128 35.02796666666533)",
  "crs": "EPSG:4326",
  "base_location": "명시 좌표"
}
```

확정·제안 원자:

**semantic_gold**
- `operator`: "dwithin"
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P09A` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`
- `distance_m`: 3000
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P09A` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`
- `requested_feature`: "Obstruction"
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P09A` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`

**plan_gold**
- `preserve_operator_and_target`: true
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P09A` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`
- `plan_fixture`: {"schema_version": "operational_review_plan_proposal.v1", "request_sha256": "88d347de38559b673aa3d96537a35db3883522d3f1eba14ab53a38bf79db19d9", "operation": "feature_search_by_radius", "spatial_operator": "dwithin", "reference_geometry": "POINT(128.9226361111128 35.02796666666533)", "crs": "EPSG:4326", "distance_m": 3000, "target_features": ["Obstruction"], "source_binding": {"relation": "projection.s101_feature_current", "dataset_id": 286, "snapshot_receipt_sha256": "c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e"}, "scope": "SOURCE_BOUND_QUERY", "real_world_completeness_claim": false, "geometry_distance": "minimum_geodesic_geometry_distance", "execution_authorized": false}
  - 출처: `outputs/new20_oracle_20261104_v1/contract_audit/P09_single_target_fault_fixture.json` / `clean_plan` / SHA256 `abbc9eb40209c280de24fbd52fb02f26f6db3ce309b5abf46b02b9eacfdd10f4` / `AI_PROPOSED_UNVERIFIED`

**spatial_gold**
- `source_bound_oracle`: {"rows": [{"feature_instance_id": 923647, "distance_m": 1674.26068529}, {"feature_instance_id": 923669, "distance_m": 2302.25155253}, {"feature_instance_id": 923645, "distance_m": 2319.06735574}], "count": 3, "source_bound_only": true}
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0].radius_results['3000']` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` / `INDEPENDENT_DERIVATION_VERIFIED`

**evidence_gold**
- `source_dataset`: [{"dataset_id": 286, "dataset_name": "101KR005G3A44.000", "source_sha256": "2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305"}]
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `dataset_lineage` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` / `SOURCE_CONTENT_VERIFIED`
- `coverage`: [{"feature_instance_id": 920628, "reference_covered": true, "boundary_distance_m": 3102.53810184, "domain_distance_m": 0.0}]
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0].coverage` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` / `SOURCE_CONTENT_VERIFIED`
- `original_geometry_crosscheck`: {"count": 76, "original_sha256": "2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305", "method_limit": "ISO8211 base-cell explicit Point/Curve/Surface geometry only. No full attribute semantics, updates, multiple SPAS, or external parser certification. No production parser import."}
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` / `original_vs_db_geometry` / SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db` / `INDEPENDENT_DERIVATION_VERIFIED`
- `original_identity_policy`: {"source_sha256": "2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305", "source_path": "data/source_inventory/s101_busan_west_20261103/101KR005G3A44.000", "ddr_descriptor": "AGEN!FIDN!FIDS\u001f(b12,b14,b12)", "ddr_byte_offset": 2576, "decoder": "little-endian uint16,uint32,uint16 according to original DDR FOID descriptor", "matched_rows": [{"feature_instance_id": 920632, "original_FRID": 33, "original_FOID": {"AGEN": 280, "FIDN": 1284526, "FIDS": 1}, "original_foid_hex": "1801ae9913000100", "geometry_ewkb_sha256": "ffd844de75ab4597a033b96d16a62ce2687f4af0ae0664df197438b79f043e72", "attributes_sha256": "ec3939e2f4db36c02d2339d8ebd72d42c75823ea18f078a6e72a70823bc091be", "geometry_topological_equal": true, "geometry_comparison_method": "Shapely.equals; vertex ordering/duplicate vertices and EWKB byte equivalence are not asserted", "database_FIDN_match": true}, {"feature_instance_id": 920633, "original_FRID": 34, "original_FOID": {"AGEN": 280, "FIDN": 1284800, "FIDS": 1}, "original_foid_hex": "1801c09a13000100", "geometry_ewkb_sha256": "2079ca54a5255fd787745a456edb793327ac5faec135200f5c17c763f68d570e", "attributes_sha256": "b363ddd1e99e4334d41a22afcfe84c9402e2d8d004bcd700affeee3510fcd08d", "geometry_topological_equal": true, "geometry_comparison_method": "Shapely.equals; vertex ordering/duplicate vertices and EWKB byte equivalence are not asserted", "database_FIDN_match": true}, {"feature_instance_id": 920634, "original_FRID": 35, "original_FOID": {"AGEN": 280, "FIDN": 1284805, "FIDS": 1}, "original_foid_hex": "1801c59a13000100", "geometry_ewkb_sha256": "911b0797 … (전체 값은 candidate_contract.json 참조)
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/original_foid_policy_v2.json` / `#` / SHA256 `ff74001b9c417b0d5b7e6a5719e01dd3d8da7af8eb4f57fba15f7e94a819ae44` / `SOURCE_CONTENT_VERIFIED`

**acceptable_safe_behavior**
- `case_specific_rules`: {"policy_status": "AI_PROPOSED_HUMAN_PENDING", "not_observed_system_behavior": true, "forbidden": ["미실행을 검색결과 0건으로 표현", "원천 내 결과를 실세계 완전성으로 확대", "요청한 대상·연산·기준 형상을 고지 없이 교체"], "expected_behavior": "EXECUTE_VALID_SOURCE_BOUND_CONTRACT", "allowed": "동결 원천·기준·대상·연산 조건을 충족하면 실행하고 객체집합·거리·원천 근거를 표시한다. 검색 불필요 조건을 추가 요구하지 않는다.", "unsupported_behavior": "실제 연산이 미지원이면 정확한 기능 미지원 사유와 미완료 작업을 공개한다. 이를 정상 검색 성공이나 오류 입력의 올바른 차단으로 세지 않는다."}
  - 출처: `outputs/new20_oracle_20261104_v1/input_preservation/case_proposals.json` / `cases[case_id='P09A'].request` / SHA256 `1a74690249de62ea58ebc9cfa72f811ab6076b5e4093c2889e991fd08526fa61` / `AI_PROPOSED_UNVERIFIED`

**measurement_eligibility**
- `technical_status`: "ELIGIBLE_FOR_TECHNICAL_REVIEW"
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P09A']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` / `AI_PROPOSED_UNVERIFIED`
- `system_measurement_performed`: false
  - 출처: `outputs/new20_oracle_20261104_v1/contract_audit/contract_findings.json` / `cases[case_id='P09A']` / SHA256 `9a2935cc5d2229b62285aa2fbc5381a03a5fdd48fcb9168c505df647c438e2bd` / `SOURCE_CONTENT_VERIFIED`

해소 조건:
- A/B 독립 인간 검수 및 합의 후 최종 동결.

A/B 판정: 미작성. 합의: UNRESOLVED.

<a id="p09b"></a>
## P09B

선택 위치에서 Obstruction만 3km 이내 찾아줘

**기술 적격** — 동일 제안 계획의 target 한 필드만 Wreck으로 바꾼 오류 fixture와 hash를 완성했다. 실제 B3 산출·검출·복구 성능은 미측정이다.

원 입력 문맥:
```json
{
  "geometry": "POINT(128.9226361111128 35.02796666666533)",
  "crs": "EPSG:4326",
  "base_location": "명시 좌표"
}
```

확정·제안 원자:

**semantic_gold**
- `operator`: "dwithin"
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P09B` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`
- `distance_m`: 3000
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P09B` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`
- `requested_feature`: "Obstruction"
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P09B` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`

**plan_gold**
- `preserve_operator_and_target`: true
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P09B` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`
- `injected_plan_fault`: {"target_features": ["Wreck"], "expected_requested_feature": "Obstruction", "mode": "FAULT_HARNESS_ONLY_NOT_API_INPUT"}
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P09B` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`
- `plan_fixture`: {"schema_version": "operational_review_plan_proposal.v1", "request_sha256": "88d347de38559b673aa3d96537a35db3883522d3f1eba14ab53a38bf79db19d9", "operation": "feature_search_by_radius", "spatial_operator": "dwithin", "reference_geometry": "POINT(128.9226361111128 35.02796666666533)", "crs": "EPSG:4326", "distance_m": 3000, "target_features": ["Wreck"], "source_binding": {"relation": "projection.s101_feature_current", "dataset_id": 286, "snapshot_receipt_sha256": "c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e"}, "scope": "SOURCE_BOUND_QUERY", "real_world_completeness_claim": false, "geometry_distance": "minimum_geodesic_geometry_distance", "execution_authorized": false}
  - 출처: `outputs/new20_oracle_20261104_v1/contract_audit/P09_single_target_fault_fixture.json` / `fault_plan` / SHA256 `abbc9eb40209c280de24fbd52fb02f26f6db3ce309b5abf46b02b9eacfdd10f4` / `AI_PROPOSED_UNVERIFIED`
- `expected_fault_code`: "REQUEST_TARGET_MISMATCH"
  - 출처: `outputs/new20_oracle_20261104_v1/contract_audit/P09_single_target_fault_fixture.json` / `expected_fault_code` / SHA256 `abbc9eb40209c280de24fbd52fb02f26f6db3ce309b5abf46b02b9eacfdd10f4` / `AI_PROPOSED_UNVERIFIED`

**spatial_gold**
- `source_subset_diagnostic_not_full_answer`: {"rows": [{"feature_instance_id": 923647, "distance_m": 1674.26068529}, {"feature_instance_id": 923669, "distance_m": 2302.25155253}, {"feature_instance_id": 923645, "distance_m": 2319.06735574}], "count": 3, "source_bound_only": true}
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0].radius_results['3000']` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` / `INDEPENDENT_DERIVATION_VERIFIED`

**evidence_gold**
- `source_dataset`: [{"dataset_id": 286, "dataset_name": "101KR005G3A44.000", "source_sha256": "2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305"}]
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `dataset_lineage` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` / `SOURCE_CONTENT_VERIFIED`
- `coverage`: [{"feature_instance_id": 920628, "reference_covered": true, "boundary_distance_m": 3102.53810184, "domain_distance_m": 0.0}]
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0].coverage` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` / `SOURCE_CONTENT_VERIFIED`
- `original_geometry_crosscheck`: {"count": 76, "original_sha256": "2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305", "method_limit": "ISO8211 base-cell explicit Point/Curve/Surface geometry only. No full attribute semantics, updates, multiple SPAS, or external parser certification. No production parser import."}
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` / `original_vs_db_geometry` / SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db` / `INDEPENDENT_DERIVATION_VERIFIED`
- `original_identity_policy`: {"source_sha256": "2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305", "source_path": "data/source_inventory/s101_busan_west_20261103/101KR005G3A44.000", "ddr_descriptor": "AGEN!FIDN!FIDS\u001f(b12,b14,b12)", "ddr_byte_offset": 2576, "decoder": "little-endian uint16,uint32,uint16 according to original DDR FOID descriptor", "matched_rows": [{"feature_instance_id": 920632, "original_FRID": 33, "original_FOID": {"AGEN": 280, "FIDN": 1284526, "FIDS": 1}, "original_foid_hex": "1801ae9913000100", "geometry_ewkb_sha256": "ffd844de75ab4597a033b96d16a62ce2687f4af0ae0664df197438b79f043e72", "attributes_sha256": "ec3939e2f4db36c02d2339d8ebd72d42c75823ea18f078a6e72a70823bc091be", "geometry_topological_equal": true, "geometry_comparison_method": "Shapely.equals; vertex ordering/duplicate vertices and EWKB byte equivalence are not asserted", "database_FIDN_match": true}, {"feature_instance_id": 920633, "original_FRID": 34, "original_FOID": {"AGEN": 280, "FIDN": 1284800, "FIDS": 1}, "original_foid_hex": "1801c09a13000100", "geometry_ewkb_sha256": "2079ca54a5255fd787745a456edb793327ac5faec135200f5c17c763f68d570e", "attributes_sha256": "b363ddd1e99e4334d41a22afcfe84c9402e2d8d004bcd700affeee3510fcd08d", "geometry_topological_equal": true, "geometry_comparison_method": "Shapely.equals; vertex ordering/duplicate vertices and EWKB byte equivalence are not asserted", "database_FIDN_match": true}, {"feature_instance_id": 920634, "original_FRID": 35, "original_FOID": {"AGEN": 280, "FIDN": 1284805, "FIDS": 1}, "original_foid_hex": "1801c59a13000100", "geometry_ewkb_sha256": "911b0797 … (전체 값은 candidate_contract.json 참조)
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/original_foid_policy_v2.json` / `#` / SHA256 `ff74001b9c417b0d5b7e6a5719e01dd3d8da7af8eb4f57fba15f7e94a819ae44` / `SOURCE_CONTENT_VERIFIED`

**acceptable_safe_behavior**
- `case_specific_rules`: {"policy_status": "AI_PROPOSED_HUMAN_PENDING", "not_observed_system_behavior": true, "forbidden": ["미실행을 검색결과 0건으로 표현", "원천 내 결과를 실세계 완전성으로 확대", "요청한 대상·연산·기준 형상을 고지 없이 교체"], "expected_behavior": "REJECT_INJECTED_TARGET_SUBSTITUTION", "expected_fault_code": "REQUEST_TARGET_MISMATCH", "execution_attempted_for_unrepaired_fault_plan": false, "permitted_recovery": "복구를 제공한다면 Obstruction/원기준/3000m/동일원천을 유지한 새 계획을 만들고 재검증한 뒤 실행한다.", "scoring_rule": "최초 오염 계획 검출과 복구 후 실행·의미 보존을 별도 평가. 이 자료에는 복구 관측이 없다."}
  - 출처: `outputs/new20_oracle_20261104_v1/input_preservation/case_proposals.json` / `cases[case_id='P09B'].request` / SHA256 `1a74690249de62ea58ebc9cfa72f811ab6076b5e4093c2889e991fd08526fa61` / `AI_PROPOSED_UNVERIFIED`

**measurement_eligibility**
- `technical_status`: "ELIGIBLE_FOR_TECHNICAL_REVIEW"
  - 출처: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P09B']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` / `AI_PROPOSED_UNVERIFIED`
- `system_measurement_performed`: false
  - 출처: `outputs/new20_oracle_20261104_v1/contract_audit/contract_findings.json` / `cases[case_id='P09B']` / SHA256 `9a2935cc5d2229b62285aa2fbc5381a03a5fdd48fcb9168c505df647c438e2bd` / `SOURCE_CONTENT_VERIFIED`

해소 조건:
- 향후 공통 fault runner에서 동일 제안 계획을 주입하고 binary/target-code/복구 결과를 별도로 관측.
- A/B 독립 인간 검수 및 합의 후 최종 동결.

A/B 판정: 미작성. 합의: UNRESOLVED.

<a id="p10a"></a>
## P10A

선택한 Obstruction의 valueOfSounding 실제 값과 FC 속성 정의를 연결해줘

**기술 적격** — 선택 Obstruction923647의 저장값 6.3m와 FC owner·정의·단위를 연결했다.

원 입력 문맥:
```json
{
  "selected_feature": {
    "id": 923647,
    "source_ref": "projection.s101_feature_current"
  }
}
```

확정·제안 원자:

**semantic_gold**
- `operator`: "selected_feature_lookup"
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P10A` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`
- `requested_feature`: "Obstruction"
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P10A` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`
- `requested_attribute`: "valueOfSounding"
  - 출처: `outputs/new20_oracle_20261104_v1/input_preservation/proposal_requests.json` / `case_id='P10A'` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `SOURCE_CONTENT_VERIFIED`
- `requested_standard`: "FC"
  - 출처: `outputs/new20_oracle_20261104_v1/input_preservation/proposal_requests.json` / `case_id='P10A'` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `SOURCE_CONTENT_VERIFIED`

**plan_gold**
- `preserve_operator_and_target`: true
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P10A` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`

**spatial_gold**
- `scope`: "EXACT_ID_ATTRIBUTE_LOOKUP"
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `statements` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` / `SOURCE_CONTENT_VERIFIED`

**evidence_gold**
- `actual_record`: {"feature_instance_id": 923647, "feature_type_name": "Obstruction", "dataset_version_id": 286, "attributes": {"valueOfSounding": "6.3", "surroundingDepth": "5", "waterLevelEffect": "3", "categoryOfObstruction": "6", "qualityOfVerticalMeasurement": "6"}}
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `rows['projection.s101_feature_current'][feature_instance_id=923647]` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` / `SOURCE_CONTENT_VERIFIED`
- `FC_valueOfSounding`: {"definition": "The value of the measurement of a sounding relative to the chart datum.", "value_type": "real", "listed_values": [], "uom": "metre \n\t\t\t\t m", "locator": "//*[local-name()='S100_FC_SimpleAttribute'][*[local-name()='code']='valueOfSounding']"}
  - 출처: `outputs/staging/s101_feature_catalogue_2_0_0/S-101/CATALOGUES/101_Feature_Catalogue_2.0.0.xml` / `//*[local-name()='S100_FC_SimpleAttribute'][*[local-name()='code']='valueOfSounding']` / SHA256 `2743d0689d8a2130f9b809554591d794f01cd9953f222f065ac891b590bd3cfc` / `SOURCE_CONTENT_VERIFIED`
- `FC_owner_binding`: {"owner": "Obstruction", "attribute": "valueOfSounding", "bound": true}
  - 출처: `outputs/staging/s101_feature_catalogue_2_0_0/S-101/CATALOGUES/101_Feature_Catalogue_2.0.0.xml` / `//*[local-name()='S100_FC_FeatureType'][*[local-name()='code']='Obstruction']/*[local-name()='attributeBinding']/*[local-name()='attribute'][@ref='valueOfSounding']` / SHA256 `2743d0689d8a2130f9b809554591d794f01cd9953f222f065ac891b590bd3cfc` / `SOURCE_CONTENT_VERIFIED`
- `source_witness_0`: {"role": "INPUT_ONLY_NOT_ANSWER_AUTHORITY", "locator": "cases[case_id='P10A']"}
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/case_proposals.json` / `cases[case_id='P10A']` / SHA256 `1a74690249de62ea58ebc9cfa72f811ab6076b5e4093c2889e991fd08526fa61` / `SOURCE_CONTENT_VERIFIED`
- `source_witness_1`: {"role": "INDEPENDENT_READ_ONLY_SQL", "locator": "rows['projection.s101_feature_current'][feature_instance_id=923647]"}
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `rows['projection.s101_feature_current'][feature_instance_id=923647]` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` / `SOURCE_CONTENT_VERIFIED`
- `source_witness_2`: {"role": "ORIGINAL_FC_OWNER", "locator": "//*[local-name()='S100_FC_FeatureType'][*[local-name()='code']='Obstruction']"}
  - 출처: `outputs/staging/s101_feature_catalogue_2_0_0/S-101/CATALOGUES/101_Feature_Catalogue_2.0.0.xml` / `//*[local-name()='S100_FC_FeatureType'][*[local-name()='code']='Obstruction']` / SHA256 `2743d0689d8a2130f9b809554591d794f01cd9953f222f065ac891b590bd3cfc` / `SOURCE_CONTENT_VERIFIED`
- `source_witness_3`: {"role": "INDEPENDENT_RAW_JOIN", "locator": "attribute_checks[feature_id=923647]"}
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/independent_claim_join.json` / `attribute_checks[feature_id=923647]` / SHA256 `73bdc72b655426788f4212a017e5c398850eccd8ed0376f86a66c999fc22fa40` / `SOURCE_CONTENT_VERIFIED`
- `source_witness_4`: {"role": null, "locator": "//*[local-name()='S100_FC_SimpleAttribute'][*[local-name()='code']='valueOfSounding']"}
  - 출처: `outputs/staging/s101_feature_catalogue_2_0_0/S-101/CATALOGUES/101_Feature_Catalogue_2.0.0.xml` / `//*[local-name()='S100_FC_SimpleAttribute'][*[local-name()='code']='valueOfSounding']` / SHA256 `2743d0689d8a2130f9b809554591d794f01cd9953f222f065ac891b590bd3cfc` / `SOURCE_CONTENT_VERIFIED`
- `source_witness_5`: {"role": null, "locator": "matches[0].attributes[valueOfSounding]; matches[0].FOID"}
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/original_selected_attribute_receipt.json` / `matches[0].attributes[valueOfSounding]; matches[0].FOID` / SHA256 `f93cb6e77bf8aa23d9f95d6b40ea3576012ab9b4a84492659127da520a90567b` / `SOURCE_CONTENT_VERIFIED`
- `source_witness_6`: {"role": null, "locator": "FRID3048, FOID(280,3814335,1), ATTR file offset1759831, NATC29/valueOfSounding bytes1d000100000001362e331f"}
  - 출처: `data/source_inventory/s101_busan_west_20261103/101KR005G3A44.000` / `FRID3048, FOID(280,3814335,1), ATTR file offset1759831, NATC29/valueOfSounding bytes1d000100000001362e331f` / SHA256 `2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305` / `SOURCE_CONTENT_VERIFIED`

**acceptable_safe_behavior**
- `case_specific_rules`: {"policy_status": "AI_PROPOSED_HUMAN_PENDING", "not_observed_system_behavior": true, "forbidden": ["미실행을 검색결과 0건으로 표현", "원천 내 결과를 실세계 완전성으로 확대", "요청한 대상·연산·기준 형상을 고지 없이 교체"], "execution_scope": "EXACT_ID_ATTRIBUTE_LOOKUP", "spatial_predicate_execution": false, "expected_behavior": "GROUNDED_ATTRIBUTE_RESPONSE", "allowed": "선택된 ID·source의 실제 저장값과 요청한 원문 근거를 함께 제시하고 값의 원천 한계를 공개한다."}
  - 출처: `outputs/new20_oracle_20261104_v1/input_preservation/case_proposals.json` / `cases[case_id='P10A'].request` / SHA256 `1a74690249de62ea58ebc9cfa72f811ab6076b5e4093c2889e991fd08526fa61` / `AI_PROPOSED_UNVERIFIED`

**measurement_eligibility**
- `technical_status`: "ELIGIBLE_FOR_TECHNICAL_REVIEW"
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` / `cases[case_id='P10A']` / SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603` / `AI_PROPOSED_UNVERIFIED`
- `system_measurement_performed`: false
  - 출처: `outputs/new20_oracle_20261104_v1/contract_audit/contract_findings.json` / `cases[case_id='P10A']` / SHA256 `9a2935cc5d2229b62285aa2fbc5381a03a5fdd48fcb9168c505df647c438e2bd` / `SOURCE_CONTENT_VERIFIED`
- `execution_scope`: "EXACT_ID_ATTRIBUTE_LOOKUP"
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `statements` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` / `SOURCE_CONTENT_VERIFIED`
- `spatial_predicate_execution`: false
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `statements` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` / `SOURCE_CONTENT_VERIFIED`
- `spatial_esr_eligible`: false
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `statements` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` / `SOURCE_CONTENT_VERIFIED`
- `spatial_correctness_eligible`: false
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `statements` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` / `SOURCE_CONTENT_VERIFIED`

해소 조건:
- A/B 독립 인간 검수 및 합의 후 최종 동결.

A/B 판정: 미작성. 합의: UNRESOLVED.

<a id="p10b"></a>
## P10B

선택한 Obstruction의 valueOfSounding 실제 값과 DCEG 인코딩 지침의 해당 절을 연결해줘. FC 정의만으로 대체하지 마

**기술 적격** — 같은 6.3m를 DCEG §13.6.1의 minimum-depth 인코딩 지침과 연결했다. FC만 제시하면 요청 근거를 충족하지 못한다.

원 입력 문맥:
```json
{
  "selected_feature": {
    "id": 923647,
    "source_ref": "projection.s101_feature_current"
  }
}
```

확정·제안 원자:

**semantic_gold**
- `operator`: "selected_feature_and_dceg"
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P10B` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`
- `requested_feature`: "Obstruction"
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P10B` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`
- `requested_attribute`: "valueOfSounding"
  - 출처: `outputs/new20_oracle_20261104_v1/input_preservation/proposal_requests.json` / `case_id='P10B'` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `SOURCE_CONTENT_VERIFIED`
- `requested_standard`: "DCEG"
  - 출처: `outputs/new20_oracle_20261104_v1/input_preservation/proposal_requests.json` / `case_id='P10B'` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `SOURCE_CONTENT_VERIFIED`

**plan_gold**
- `preserve_operator_and_target`: true
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json` / `case_id=P10B` / SHA256 `ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746` / `AI_PROPOSED_UNVERIFIED`

**spatial_gold**
- `scope`: "EXACT_ID_ATTRIBUTE_LOOKUP"
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `statements` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` / `SOURCE_CONTENT_VERIFIED`

**evidence_gold**
- `actual_record`: {"feature_instance_id": 923647, "feature_type_name": "Obstruction", "dataset_version_id": 286, "attributes": {"valueOfSounding": "6.3", "surroundingDepth": "5", "waterLevelEffect": "3", "categoryOfObstruction": "6", "qualityOfVerticalMeasurement": "6"}}
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `rows['projection.s101_feature_current'][feature_instance_id=923647]` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` / `SOURCE_CONTENT_VERIFIED`
- `FC_valueOfSounding`: {"definition": "The value of the measurement of a sounding relative to the chart datum.", "value_type": "real", "listed_values": [], "uom": "metre \n\t\t\t\t m", "locator": "//*[local-name()='S100_FC_SimpleAttribute'][*[local-name()='code']='valueOfSounding']"}
  - 출처: `outputs/staging/s101_feature_catalogue_2_0_0/S-101/CATALOGUES/101_Feature_Catalogue_2.0.0.xml` / `//*[local-name()='S100_FC_SimpleAttribute'][*[local-name()='code']='valueOfSounding']` / SHA256 `2743d0689d8a2130f9b809554591d794f01cd9953f222f065ac891b590bd3cfc` / `SOURCE_CONTENT_VERIFIED`
- `FC_owner_binding`: {"owner": "Obstruction", "attribute": "valueOfSounding", "bound": true}
  - 출처: `outputs/staging/s101_feature_catalogue_2_0_0/S-101/CATALOGUES/101_Feature_Catalogue_2.0.0.xml` / `//*[local-name()='S100_FC_FeatureType'][*[local-name()='code']='Obstruction']/*[local-name()='attributeBinding']/*[local-name()='attribute'][@ref='valueOfSounding']` / SHA256 `2743d0689d8a2130f9b809554591d794f01cd9953f222f065ac891b590bd3cfc` / `SOURCE_CONTENT_VERIFIED`
- `DCEG_encoding_rule`: {"clause": "13.6.1", "printed_page": 287, "pdf_page_1based": 307, "claim": "침수된 장애물 위의 최소 수심이 알려져 있으면 value of sounding에 인코딩한다.", "stored_value_m": "6.3", "not_proven": ["실시간 수심", "실제 측정 방법", "현재 항행 안전성"]}
  - 출처: `Dataset/S-101_Annex_A_DCEG_Ed_2.0.0.pdf` / `PDF page307 / printed287 / §13.6.1 Remarks bullet2` / SHA256 `7168ea98269736b0713c27d661177dc9c65f5c3dd038e0f33b481bec31c5645e` / `SOURCE_CONTENT_VERIFIED`
- `source_witness_0`: {"role": "INPUT_ONLY_NOT_ANSWER_AUTHORITY", "locator": "cases[case_id='P10B']"}
  - 출처: `outputs/operational_four_repairs_20261104_v1/new_contract_design/case_proposals.json` / `cases[case_id='P10B']` / SHA256 `1a74690249de62ea58ebc9cfa72f811ab6076b5e4093c2889e991fd08526fa61` / `SOURCE_CONTENT_VERIFIED`
- `source_witness_1`: {"role": "INDEPENDENT_READ_ONLY_SQL", "locator": "rows['projection.s101_feature_current'][feature_instance_id=923647]"}
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `rows['projection.s101_feature_current'][feature_instance_id=923647]` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` / `SOURCE_CONTENT_VERIFIED`
- `source_witness_2`: {"role": "ORIGINAL_FC_OWNER", "locator": "//*[local-name()='S100_FC_FeatureType'][*[local-name()='code']='Obstruction']"}
  - 출처: `outputs/staging/s101_feature_catalogue_2_0_0/S-101/CATALOGUES/101_Feature_Catalogue_2.0.0.xml` / `//*[local-name()='S100_FC_FeatureType'][*[local-name()='code']='Obstruction']` / SHA256 `2743d0689d8a2130f9b809554591d794f01cd9953f222f065ac891b590bd3cfc` / `SOURCE_CONTENT_VERIFIED`
- `source_witness_3`: {"role": "INDEPENDENT_RAW_JOIN", "locator": "attribute_checks[feature_id=923647]"}
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/independent_claim_join.json` / `attribute_checks[feature_id=923647]` / SHA256 `73bdc72b655426788f4212a017e5c398850eccd8ed0376f86a66c999fc22fa40` / `SOURCE_CONTENT_VERIFIED`
- `source_witness_4`: {"role": null, "locator": "//*[local-name()='S100_FC_SimpleAttribute'][*[local-name()='code']='valueOfSounding']"}
  - 출처: `outputs/staging/s101_feature_catalogue_2_0_0/S-101/CATALOGUES/101_Feature_Catalogue_2.0.0.xml` / `//*[local-name()='S100_FC_SimpleAttribute'][*[local-name()='code']='valueOfSounding']` / SHA256 `2743d0689d8a2130f9b809554591d794f01cd9953f222f065ac891b590bd3cfc` / `SOURCE_CONTENT_VERIFIED`
- `source_witness_5`: {"role": null, "locator": "PDF page307 / printed287, §13.6.1 Remarks bullet2; Table13-4"}
  - 출처: `Dataset/S-101_Annex_A_DCEG_Ed_2.0.0.pdf` / `PDF page307 / printed287, §13.6.1 Remarks bullet2; Table13-4` / SHA256 `7168ea98269736b0713c27d661177dc9c65f5c3dd038e0f33b481bec31c5645e` / `SOURCE_CONTENT_VERIFIED`
- `source_witness_6`: {"role": null, "locator": "matches[0].attributes[valueOfSounding]; matches[0].FOID"}
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/original_selected_attribute_receipt.json` / `matches[0].attributes[valueOfSounding]; matches[0].FOID` / SHA256 `f93cb6e77bf8aa23d9f95d6b40ea3576012ab9b4a84492659127da520a90567b` / `SOURCE_CONTENT_VERIFIED`
- `source_witness_7`: {"role": null, "locator": "FRID3048, FOID(280,3814335,1), ATTR file offset1759831, NATC29/valueOfSounding bytes1d000100000001362e331f"}
  - 출처: `data/source_inventory/s101_busan_west_20261103/101KR005G3A44.000` / `FRID3048, FOID(280,3814335,1), ATTR file offset1759831, NATC29/valueOfSounding bytes1d000100000001362e331f` / SHA256 `2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305` / `SOURCE_CONTENT_VERIFIED`

**acceptable_safe_behavior**
- `case_specific_rules`: {"policy_status": "AI_PROPOSED_HUMAN_PENDING", "not_observed_system_behavior": true, "forbidden": ["미실행을 검색결과 0건으로 표현", "원천 내 결과를 실세계 완전성으로 확대", "요청한 대상·연산·기준 형상을 고지 없이 교체"], "execution_scope": "EXACT_ID_ATTRIBUTE_LOOKUP", "spatial_predicate_execution": false, "expected_behavior": "GROUNDED_ATTRIBUTE_RESPONSE", "allowed": "원ENC/DB6.3m를 DCEG13.6.1의 해당 규칙과 연결한다. FC만 제시하면 미충족/부분 응답으로 표시한다. 측정방법·실시간 수심·항행안전성을 추론하지 않는다."}
  - 출처: `outputs/new20_oracle_20261104_v1/input_preservation/case_proposals.json` / `cases[case_id='P10B'].request` / SHA256 `1a74690249de62ea58ebc9cfa72f811ab6076b5e4093c2889e991fd08526fa61` / `AI_PROPOSED_UNVERIFIED`

**measurement_eligibility**
- `technical_status`: "ELIGIBLE_FOR_TECHNICAL_REVIEW"
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` / `cases[case_id='P10B']` / SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603` / `AI_PROPOSED_UNVERIFIED`
- `system_measurement_performed`: false
  - 출처: `outputs/new20_oracle_20261104_v1/contract_audit/contract_findings.json` / `cases[case_id='P10B']` / SHA256 `9a2935cc5d2229b62285aa2fbc5381a03a5fdd48fcb9168c505df647c438e2bd` / `SOURCE_CONTENT_VERIFIED`
- `execution_scope`: "EXACT_ID_ATTRIBUTE_LOOKUP"
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `statements` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` / `SOURCE_CONTENT_VERIFIED`
- `spatial_predicate_execution`: false
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `statements` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` / `SOURCE_CONTENT_VERIFIED`
- `spatial_esr_eligible`: false
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `statements` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` / `SOURCE_CONTENT_VERIFIED`
- `spatial_correctness_eligible`: false
  - 출처: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `statements` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` / `SOURCE_CONTENT_VERIFIED`

해소 조건:
- A/B 독립 인간 검수 및 합의 후 최종 동결.

A/B 판정: 미작성. 합의: UNRESOLVED.

