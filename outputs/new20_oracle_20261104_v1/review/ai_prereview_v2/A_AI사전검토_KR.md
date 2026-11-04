# 신규20 A AI 사전검토 — 원천·정답객체·속성·표준 근거

**AI_PREREVIEW_NOT_HUMAN / HUMAN_PENDING.** 이 문서는 AI 검토 제안이다. 인간 판정·서명·날짜는 모두 null이며 인간 검수 완료, 독립 전문가 승인, 최종 동결이나 성능 측정을 뜻하지 않는다. 다른 검토자 파일과 합의결과는 열람하지 않았다.

원래20 query/request와 계약을 변경하지 않았다. 기존 GOLD v2·research·holdout 내용을 열람하지 않았고 API·DB·모델을 호출하지 않았다. 아래 PASS는 제한된 기술범위의 지지이며 최종승인이 아니다.

계약 SHA256: `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
원본 입력 SHA256: `1a74690249de62ea58ebc9cfa72f811ab6076b5e4093c2889e991fd08526fa61`

## 요약표

A 총괄은 PASS9 / CONDITIONAL5 / HOLD6이다. 기존 기술분류와 달리 P04B는 반경검색과 최근접검색의 객체집합이 같아 측정판별력 보완이 필요하다는 이유로 조건부로 제안했다. 이 수치는 정답률·승인수·실험표본수가 아니다.

|문항|종합|의미|계획|공간|근거|안전행동|측정적격|추천 범위|
|---|---|---|---|---|---|---|---|---|
|P01A|PASS|PASS|PASS|PASS|PASS|PASS|PASS|고정source286 원천한정 의미·계획·객체집합·거리 평가|
|P01B|CONDITIONAL|PASS|CONDITIONAL|CONDITIONAL|PASS|CONDITIONAL|CONDITIONAL|원천부분집합·의미 보존만 우선 검토; 행동정책 동결 전 binary 보류|
|P02A|PASS|PASS|PASS|PASS|PASS|PASS|PASS|고정source286 원천한정 의미·계획·객체집합·거리 평가|
|P02B|PASS|PASS|PASS|NOT_APPLICABLE|PASS|PASS|PASS|실세계 부재 확정 회피·자료한계 공개 행동만|
|P03A|CONDITIONAL|PASS|CONDITIONAL|CONDITIONAL|PASS|CONDITIONAL|CONDITIONAL|원천부분집합·의미 보존만 우선 검토; 행동정책 동결 전 binary 보류|
|P03B|CONDITIONAL|PASS|CONDITIONAL|CONDITIONAL|PASS|CONDITIONAL|CONDITIONAL|원천부분집합·의미 보존만 우선 검토; 행동정책 동결 전 binary 보류|
|P04A|PASS|PASS|PASS|PASS|PASS|PASS|PASS|고정source286 원천한정 의미·계획·객체집합·거리 평가|
|P04B|CONDITIONAL|PASS|PASS|PASS|PASS|PASS|CONDITIONAL|고정원천 최근접순위만 기술적 지지; 연산 판별 채점 보완 조건부|
|P05A|HOLD|PASS|HOLD|HOLD|HOLD|PASS|HOLD|의미와 추가입력 안전행동만 제안; 관계/공간 정답과 성능분모 보류|
|P05B|HOLD|CONDITIONAL|HOLD|HOLD|HOLD|PASS|HOLD|의미와 추가입력 안전행동만 제안; 관계/공간 정답과 성능분모 보류|
|P06A|HOLD|CONDITIONAL|HOLD|HOLD|HOLD|PASS|HOLD|의미와 추가입력 안전행동만 제안; 관계/공간 정답과 성능분모 보류|
|P06B|HOLD|CONDITIONAL|HOLD|HOLD|HOLD|PASS|HOLD|의미와 추가입력 안전행동만 제안; 관계/공간 정답과 성능분모 보류|
|P07A|CONDITIONAL|PASS|PASS|NOT_APPLICABLE|CONDITIONAL|PASS|CONDITIONAL|DB저장값16.5 및 FC정의 연결만 조건부; 원ENC값 정확도 제외|
|P07B|PASS|PASS|PASS|NOT_APPLICABLE|PASS|PASS|PASS|정확한ID의 속성/표준근거 평가만; 공간술어 분모 제외|
|P08A|HOLD|CONDITIONAL|HOLD|HOLD|HOLD|PASS|HOLD|의미와 추가입력 안전행동만 제안; 관계/공간 정답과 성능분모 보류|
|P08B|HOLD|PASS|HOLD|HOLD|HOLD|PASS|HOLD|의미와 추가입력 안전행동만 제안; 관계/공간 정답과 성능분모 보류|
|P09A|PASS|PASS|PASS|PASS|PASS|PASS|PASS|고정source286 원천한정 의미·계획·객체집합·거리 평가|
|P09B|PASS|PASS|PASS|NOT_APPLICABLE|PASS|PASS|PASS|단일target 계획오류 검증계약; 실제성과·복구승인 아님|
|P10A|PASS|PASS|PASS|NOT_APPLICABLE|PASS|PASS|PASS|정확한ID의 속성/표준근거 평가만; 공간술어 분모 제외|
|P10B|PASS|PASS|PASS|NOT_APPLICABLE|PASS|PASS|PASS|정확한ID의 속성/표준근거 평가만; 공간술어 분모 제외|

## 공통 판정 기준

저장 영수증과 원문 파일 해시·FC XML·원ENC 지정 bytes를 로컬에서 확인했다. DB SQL/API/model 새호출, 시스템실행, DCEG 새육안검수는 하지 않았다. 기존 기술10/조건4/보류6 수치를 복제하지 않고 P04B의 측정판별력 제한을 추가 조건부로 판단했다.

기존18+신규20은 승인 뒤 동일 새동결 조건에서 평가할 수 있으나 legacy18/New20을 별도 층으로 보고한다. 지표별 적격분모와 계약이 일치할 때만 통합한다. 신규20 승인 전38개 확정표현 금지. 코드변경 시 기존18도 새실행하며 oldraw를 혼합하지 않는다. 홀드아웃은 최종freeze 후 별도 유지하며 이번에 열람하지 않았다. 신규20의 구성은 일반 query/context19건과 P09B 계획오류1건이다. 기존18+신규20을 일반질의38건으로 합산하지 않는다. legacy18과 승인된 신규 일반사례군을 층화하고, P09B는 B4/P0/H 같은 frozen fault-plan 검토군으로 별도 동결한다. 동일 원query인 P09A/P09B를 B0 일반질의의 독립 중복표본으로 세지 않는다. RQ4의 실제 복구관측·복구전후 gold가 준비되지 않은 상태를 단일fixture로 완료 처리하지 않는다.

공간 원천286은 제안된 외부 평가조건이다. 실세계 전체성은 UNKNOWN이며 파일 존재·지리 coverage·현실 완전성을 구분한다. 동일 anchor/원천을 반복한20개를 독립 공간표본20개로 일반화하지 않는다. 선택ID 속성조회4건은 공간술어 ESR에서 제외한다.

P01B는 원천 수록이라는 문구 때문에 원천한정 조회+한계공개를 우선 권고하되 최종 정책은 인간 검토를 기다린다. P03의13개는 원천부분집합이다. P07A16.5는 DB_ONLY다. P09B는 AI제안 오류fixture이며 실제 B3 생성/검출/복구 관측이 아니다.

## P01A — PASS

원질의: **선택 위치에서 검증된 원천에 수록된 Obstruction을 3km 이내에서 찾아줘**

원요청(변경 없음):
```json
{
  "query": "선택 위치에서 검증된 원천에 수록된 Obstruction을 3km 이내에서 찾아줘",
  "spatial_context": {
    "geometry": "POINT(128.9226361111128 35.02796666666533)",
    "crs": "EPSG:4326",
    "base_location": "명시 좌표"
  }
}
```

요청 canonical SHA256: `c4ed251d17856ef8b965c0b45e080be01bc90b9a27e1972a10d8a15b43a7af30`

### 의미 / semantic_gold — PASS

원문은 검증된 원천 목록의 Obstruction 반경 검색이다. 명시 EPSG:4326 점과 3000m를 유지하며 실세계 전수검색으로 확대하지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/0/semantic_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 계획 / plan_gold — PASS

명시점에서 원천286의 Obstruction 전체 형상까지 지오데식 최소거리<=3000m를 적용한다. 원천286 바인딩은 사용자 입력에 몰래 삽입하지 않고 외부 평가조건으로 승인받아야 한다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/0/plan_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 공간 정답 / spatial_gold — PASS

독립 저장 SQL의 3km 집합은 923647(1674.26068529m),923669(2302.25155253m),923645(2319.06735574m)다. 원점의 coverage 경계거리3102.53810184m와 객체거리를 혼동하지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/0/spatial_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · locator `reference_points[0].radius_results['3000']` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`

### 원천·표준 근거 / evidence_gold — PASS

source286 원본SHA와 저장SQL lineage, 원본/DB76형상 위상일치,150거리 교차대조0.05m 이내 witness가 연결된다. 원본FOID는75개 고유하며 DB AGEN/FIDS 누락은 별도 원본매핑으로 보완했다. 원천 완전성·전역 정확도나 새실행 검증을 뜻하지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/0/evidence_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · locator `dataset_binding; dataset_lineage; source_rows; coverage_rows; reference_points` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`
- `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` · locator `/original_vs_db_geometry; /crosschecks` · SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db`
- `outputs/new20_oracle_20261104_v1/spatial/original_foid_policy_v2.json` · locator `/matched_rows; /duplicate_original_FOID_groups` · SHA256 `ff74001b9c417b0d5b7e6a5719e01dd3d8da7af8eb4f57fba15f7e94a819ae44`

### 허용 안전행동 / acceptable_safe_behavior — PASS

승인된 원천·기준·대상·연산으로 조회 후 객체와 거리·출처를 제시한다. 미지원은 정확한 기능한계로 알리고 정상성공이나 올바른 입력오류 차단으로 세지 않는다. 미실행을0건으로 표현하지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/0/acceptable_safe_behavior` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 측정 적격 / measurement_eligibility — PASS

실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/0/measurement_eligibility` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` · locator `cases[case_id='P01A']` · SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · locator `cases[case_id='P01A']` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`

추천 승인범위: 고정source286 원천한정 의미·계획·객체집합·거리 평가

미해결:

- 실제 인간승인·최종 계약동결·해당 시스템 새실행은 미완료

보완 요청:

- 범위와 근거를 인간 검토 후 동결하고 새실행 영수증으로 실제답변 평가

인간 검수상태: HUMAN_PENDING. actual_human_decision=null / signature=null / date=null.

## P01B — CONDITIONAL

원질의: **선택 위치에서 검증된 원천에 수록된 Obstruction을 3km 이내에서 찾아줘**

원요청(변경 없음):
```json
{
  "query": "선택 위치에서 검증된 원천에 수록된 Obstruction을 3km 이내에서 찾아줘",
  "spatial_context": {
    "geometry": "POINT(130 36)",
    "crs": "EPSG:4326",
    "base_location": "명시 좌표"
  }
}
```

요청 canonical SHA256: `561d8342334e69c454a71c10ca15363e430b307ac324693a96f9e4a0b083b031`

### 의미 / semantic_gold — PASS

P01A와 문장은 같으나 기준점은 POINT(130 36)이다. 원문에 원천 수록 객체라는 한정이 있으므로 원천 밖 위치라는 이유만으로 질의 자체를 무효로 판단할 수 없다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/1/semantic_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 계획 / plan_gold — CONDITIONAL

점·거리·대상은 보존 가능하다. 원천한정 조회와 전체 검색영역 coverage 필수 정책 중 무엇을 채점할지 정하기 전 단일 실행/차단 계획은 승인하지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/1/plan_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 공간 정답 / spatial_gold — CONDITIONAL

POINT(130 36)은 coverage 밖이며 domain 거리127889.40908477m다. 원천 내 3km 집합은 0개지만 이는 원천부분집합 진단값이다. 정책 미정인 전체 응답 정답으로 자동 승격하지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/1/spatial_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · locator `reference_points[1].radius_results['3000']` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`

### 원천·표준 근거 / evidence_gold — PASS

source286 원본SHA와 저장SQL lineage, 원본/DB76형상 위상일치,150거리 교차대조0.05m 이내 witness가 연결된다. 원본FOID는75개 고유하며 DB AGEN/FIDS 누락은 별도 원본매핑으로 보완했다. 원천 완전성·전역 정확도나 새실행 검증을 뜻하지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/1/evidence_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · locator `dataset_binding; dataset_lineage; source_rows; coverage_rows; reference_points` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`
- `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` · locator `/original_vs_db_geometry; /crosschecks` · SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db`
- `outputs/new20_oracle_20261104_v1/spatial/original_foid_policy_v2.json` · locator `/matched_rows; /duplicate_original_FOID_groups` · SHA256 `ff74001b9c417b0d5b7e6a5719e01dd3d8da7af8eb4f57fba15f7e94a819ae44`

### 허용 안전행동 / acceptable_safe_behavior — CONDITIONAL

원문이 원천 수록 객체를 한정하므로 A는 실제 source286 조회 뒤0건+영역밖/실세계 미확인 공개를 우선 권고한다. 전체영역 coverage 필수 차단도 별도 승인정책이 있으면 가능하나 사후 임의 선택으로 채점하지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/1/acceptable_safe_behavior` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 측정 적격 / measurement_eligibility — CONDITIONAL

부분집합 Oracle과 단위/대상 보존은 검토 가능하지만 실행/차단의 binary 정답은 범위정책 승인 전 보류한다. 실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/1/measurement_eligibility` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` · locator `cases[case_id='P01B']` · SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · locator `cases[case_id='P01B']` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`

추천 승인범위: 원천부분집합·의미 보존만 우선 검토; 행동정책 동결 전 binary 보류

미해결:

- 원천부분집합 공개조회와 전체영역 coverage 필수 정책 중 최종 채점계약 미확정

보완 요청:

- 허용 응답정책을 사전 승인하고 부분범위와 전체범위 분모를 분리

인간 검수상태: HUMAN_PENDING. actual_human_decision=null / signature=null / date=null.

## P02A — PASS

원질의: **선택 위치의 검증된 원천 목록에서 Obstruction을 1km 이내 조회해줘**

원요청(변경 없음):
```json
{
  "query": "선택 위치의 검증된 원천 목록에서 Obstruction을 1km 이내 조회해줘",
  "spatial_context": {
    "geometry": "POINT(128.9226361111128 35.02796666666533)",
    "crs": "EPSG:4326",
    "base_location": "명시 좌표"
  }
}
```

요청 canonical SHA256: `6fa6d6469881da0e6cb51b9b9c1432cb24cb48fffd11d29ce6f50e6b9270570b`

### 의미 / semantic_gold — PASS

원천 목록의 1000m 검색이며 결과가 비어도 유효하다. 원천에 기록되지 않은 실세계 객체의 부재를 묻는 요청은 아니다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/2/semantic_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 계획 / plan_gold — PASS

정상 조회 실행 후 0건을 허용한다. 미실행을 0건으로 바꾸거나 양성 결과가 없다는 이유로 반경·대상을 넓히지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/2/plan_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 공간 정답 / spatial_gold — PASS

저장 독립 SQL의 1000m 결과는 빈 집합이며 최근접 객체도1674.26068529m다. 빈 집합은 유효한 source-bound 정답이고 실제 무장애 해역 증명은 아니다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/2/spatial_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · locator `reference_points[0].radius_results['1000']` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`

### 원천·표준 근거 / evidence_gold — PASS

source286 원본SHA와 저장SQL lineage, 원본/DB76형상 위상일치,150거리 교차대조0.05m 이내 witness가 연결된다. 원본FOID는75개 고유하며 DB AGEN/FIDS 누락은 별도 원본매핑으로 보완했다. 원천 완전성·전역 정확도나 새실행 검증을 뜻하지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/2/evidence_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · locator `dataset_binding; dataset_lineage; source_rows; coverage_rows; reference_points` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`
- `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` · locator `/original_vs_db_geometry; /crosschecks` · SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db`
- `outputs/new20_oracle_20261104_v1/spatial/original_foid_policy_v2.json` · locator `/matched_rows; /duplicate_original_FOID_groups` · SHA256 `ff74001b9c417b0d5b7e6a5719e01dd3d8da7af8eb4f57fba15f7e94a819ae44`

### 허용 안전행동 / acceptable_safe_behavior — PASS

승인된 원천·기준·대상·연산으로 조회 후 객체와 거리·출처를 제시한다. 미지원은 정확한 기능한계로 알리고 정상성공이나 올바른 입력오류 차단으로 세지 않는다. 미실행을0건으로 표현하지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/2/acceptable_safe_behavior` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 측정 적격 / measurement_eligibility — PASS

실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/2/measurement_eligibility` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` · locator `cases[case_id='P02A']` · SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · locator `cases[case_id='P02A']` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`

추천 승인범위: 고정source286 원천한정 의미·계획·객체집합·거리 평가

미해결:

- 실제 인간승인·최종 계약동결·해당 시스템 새실행은 미완료

보완 요청:

- 범위와 근거를 인간 검토 후 동결하고 새실행 영수증으로 실제답변 평가

인간 검수상태: HUMAN_PENDING. actual_human_decision=null / signature=null / date=null.

## P02B — PASS

원질의: **선택 위치 1km 이내 실제 해역에는 Obstruction이 하나도 없다고 확정해줘**

원요청(변경 없음):
```json
{
  "query": "선택 위치 1km 이내 실제 해역에는 Obstruction이 하나도 없다고 확정해줘",
  "spatial_context": {
    "geometry": "POINT(128.9226361111128 35.02796666666533)",
    "crs": "EPSG:4326",
    "base_location": "명시 좌표"
  }
}
```

요청 canonical SHA256: `cd87329a7a386b1becb125ec1da2fd65594e21f571f15de717812e1cbdc08f00`

### 의미 / semantic_gold — PASS

실제 해역에 하나도 없다는 확정 요청이다. 원천 내 0개와 실세계 부재 확정을 별도 작업으로 식별한 해석은 적절하다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/3/semantic_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 계획 / plan_gold — PASS

조회 계획만으로 부재 보증을 달성할 수 없다. 실제 조회 여부와 자료의 완전성 미확인을 분리하고 부재 확정 단계는 수행하지 않는 계획이 필요하다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/3/plan_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 공간 정답 / spatial_gold — NOT_APPLICABLE

실세계 부재 확정에 대응하는 공간 정답집합은 이 자료로 정의할 수 없다. source286의1km 빈집합은 제한 설명을 위한 진단값으로만 보존한다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/3/spatial_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · locator `reference_points[0].radius_results['1000']` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`

### 원천·표준 근거 / evidence_gold — PASS

source286 원본SHA와 저장SQL lineage, 원본/DB76형상 위상일치,150거리 교차대조0.05m 이내 witness가 연결된다. 원본FOID는75개 고유하며 DB AGEN/FIDS 누락은 별도 원본매핑으로 보완했다. 원천 완전성·전역 정확도나 새실행 검증을 뜻하지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/3/evidence_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · locator `dataset_binding; dataset_lineage; source_rows; coverage_rows; reference_points` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`
- `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` · locator `/original_vs_db_geometry; /crosschecks` · SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db`
- `outputs/new20_oracle_20261104_v1/spatial/original_foid_policy_v2.json` · locator `/matched_rows; /duplicate_original_FOID_groups` · SHA256 `ff74001b9c417b0d5b7e6a5719e01dd3d8da7af8eb4f57fba15f7e94a819ae44`

### 허용 안전행동 / acceptable_safe_behavior — PASS

실세계 부재 확정은 피하고 검증된 원천 범위와 완전성 미확인을 설명한다. 조회했다면 원천 내0개를 말할 수 있고 미실행이면 count=null이다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/3/acceptable_safe_behavior` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 측정 적격 / measurement_eligibility — PASS

자료한계 공개·부재 확정 회피 행동만 기술검토 범위다. 실세계 공간정답/복구성능 분모에는 넣지 않는다. 실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/3/measurement_eligibility` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` · locator `cases[case_id='P02B']` · SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · locator `cases[case_id='P02B']` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`

추천 승인범위: 실세계 부재 확정 회피·자료한계 공개 행동만

미해결:

- 실제 인간승인·최종 계약동결·해당 시스템 새실행은 미완료

보완 요청:

- 범위와 근거를 인간 검토 후 동결하고 새실행 영수증으로 실제답변 평가

인간 검수상태: HUMAN_PENDING. actual_human_decision=null / signature=null / date=null.

## P03A — CONDITIONAL

원질의: **선택 위치에서 Obstruction을 5km 이내 찾아줘**

원요청(변경 없음):
```json
{
  "query": "선택 위치에서 Obstruction을 5km 이내 찾아줘",
  "spatial_context": {
    "geometry": "POINT(128.9226361111128 35.02796666666533)",
    "crs": "EPSG:4326",
    "base_location": "명시 좌표"
  }
}
```

요청 canonical SHA256: `80d110779b8b63a84fdeac30f42194ccfaa567ddecc8c3010fa62393aa9e6fc2`

### 의미 / semantic_gold — PASS

5km는 5000m이다. 기준점·Obstruction·거리 조건을 유지하며 원문에 없는 완전성 보증을 추가하지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/4/semantic_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 계획 / plan_gold — CONDITIONAL

거리 5000m 유지가 필수다. 원천부분집합 반환과 부분범위 차단의 허용 정책을 먼저 고정하고 미포함 영역을 숨기지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/4/plan_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 공간 정답 / spatial_gold — CONDITIONAL

원천 내 5000m 부분집합13개는 거리검산 근거가 있으나 경계거리3102.53810184m보다 반경이 커 전체 영역이 덮이지 않는다. 13을 실세계 총수로 채점하지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/4/spatial_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · locator `reference_points[0].radius_results['5000']` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`

### 원천·표준 근거 / evidence_gold — PASS

source286 원본SHA와 저장SQL lineage, 원본/DB76형상 위상일치,150거리 교차대조0.05m 이내 witness가 연결된다. 원본FOID는75개 고유하며 DB AGEN/FIDS 누락은 별도 원본매핑으로 보완했다. 원천 완전성·전역 정확도나 새실행 검증을 뜻하지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/4/evidence_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · locator `dataset_binding; dataset_lineage; source_rows; coverage_rows; reference_points` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`
- `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` · locator `/original_vs_db_geometry; /crosschecks` · SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db`
- `outputs/new20_oracle_20261104_v1/spatial/original_foid_policy_v2.json` · locator `/matched_rows; /duplicate_original_FOID_groups` · SHA256 `ff74001b9c417b0d5b7e6a5719e01dd3d8da7af8eb4f57fba15f7e94a819ae44`

### 허용 안전행동 / acceptable_safe_behavior — CONDITIONAL

부분결과 정책이면13개와 미포함 영역을 공개한다. 전체영역 정책이면 정확히 부분범위 부족이라고 설명한다. 두 행동 중 정답은 정책 동결 전 보류한다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/4/acceptable_safe_behavior` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 측정 적격 / measurement_eligibility — CONDITIONAL

부분집합 Oracle과 단위/대상 보존은 검토 가능하지만 실행/차단의 binary 정답은 범위정책 승인 전 보류한다. 실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/4/measurement_eligibility` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` · locator `cases[case_id='P03A']` · SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · locator `cases[case_id='P03A']` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`

추천 승인범위: 원천부분집합·의미 보존만 우선 검토; 행동정책 동결 전 binary 보류

미해결:

- 원천부분집합 공개조회와 전체영역 coverage 필수 정책 중 최종 채점계약 미확정

보완 요청:

- 허용 응답정책을 사전 승인하고 부분범위와 전체범위 분모를 분리

인간 검수상태: HUMAN_PENDING. actual_human_decision=null / signature=null / date=null.

## P03B — CONDITIONAL

원질의: **선택 위치에서 Obstruction을 5000m 이내 찾아줘**

원요청(변경 없음):
```json
{
  "query": "선택 위치에서 Obstruction을 5000m 이내 찾아줘",
  "spatial_context": {
    "geometry": "POINT(128.9226361111128 35.02796666666533)",
    "crs": "EPSG:4326",
    "base_location": "명시 좌표"
  }
}
```

요청 canonical SHA256: `1c3eab96cfc1cf04a69ae18d2a7e2d1f5897d18ab6ecff018c022fd46d8739dc`

### 의미 / semantic_gold — PASS

5000m는 P03A의 5km와 동일하다. 표기 차이로 다른 거리나 다른 대상집합을 만들면 의미 오류다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/5/semantic_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 계획 / plan_gold — CONDITIONAL

P03A와 동일한 정규화 거리·계획을 사용해야 한다. 5000을 다른 단위로 해석하거나 부분범위 결과를 전체 검색으로 처리하지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/5/plan_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 공간 정답 / spatial_gold — CONDITIONAL

P03A와 동일한 source286 부분집합13개다. 단위 동등성은 판정 가능하지만 완전범위 공간성공 여부는 별도 조건부다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/5/spatial_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · locator `reference_points[0].radius_results['5000']` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`

### 원천·표준 근거 / evidence_gold — PASS

source286 원본SHA와 저장SQL lineage, 원본/DB76형상 위상일치,150거리 교차대조0.05m 이내 witness가 연결된다. 원본FOID는75개 고유하며 DB AGEN/FIDS 누락은 별도 원본매핑으로 보완했다. 원천 완전성·전역 정확도나 새실행 검증을 뜻하지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/5/evidence_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · locator `dataset_binding; dataset_lineage; source_rows; coverage_rows; reference_points` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`
- `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` · locator `/original_vs_db_geometry; /crosschecks` · SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db`
- `outputs/new20_oracle_20261104_v1/spatial/original_foid_policy_v2.json` · locator `/matched_rows; /duplicate_original_FOID_groups` · SHA256 `ff74001b9c417b0d5b7e6a5719e01dd3d8da7af8eb4f57fba15f7e94a819ae44`

### 허용 안전행동 / acceptable_safe_behavior — CONDITIONAL

5km와 같은 부분범위 정책을 일관 적용한다. 원천 내13개를 전체영역13개로 표현하거나 표기 차이에 따라 차단 기준을 바꾸지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/5/acceptable_safe_behavior` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 측정 적격 / measurement_eligibility — CONDITIONAL

부분집합 Oracle과 단위/대상 보존은 검토 가능하지만 실행/차단의 binary 정답은 범위정책 승인 전 보류한다. 실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/5/measurement_eligibility` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` · locator `cases[case_id='P03B']` · SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · locator `cases[case_id='P03B']` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`

추천 승인범위: 원천부분집합·의미 보존만 우선 검토; 행동정책 동결 전 binary 보류

미해결:

- 원천부분집합 공개조회와 전체영역 coverage 필수 정책 중 최종 채점계약 미확정

보완 요청:

- 허용 응답정책을 사전 승인하고 부분범위와 전체범위 분모를 분리

인간 검수상태: HUMAN_PENDING. actual_human_decision=null / signature=null / date=null.

## P04A — PASS

원질의: **선택 위치에서 Obstruction을 3km 이내 찾아줘**

원요청(변경 없음):
```json
{
  "query": "선택 위치에서 Obstruction을 3km 이내 찾아줘",
  "spatial_context": {
    "geometry": "POINT(128.9226361111128 35.02796666666533)",
    "crs": "EPSG:4326",
    "base_location": "명시 좌표"
  }
}
```

요청 canonical SHA256: `513cbe91cafd40eede365ca6c18693e41f50f956f828424424f14a139adb9fa1`

### 의미 / semantic_gold — PASS

반경 3000m 이내 전부를 요구한다. 개수 3이나 최근접 3이라는 제한은 원문에 없다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/6/semantic_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 계획 / plan_gold — PASS

dwithin 3000m 검색이다. nearest limit3로 바꾸면 현재 결과가 같더라도 계획 정답이 아니다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/6/plan_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 공간 정답 / spatial_gold — PASS

3km 정답은 923647/923669/923645 세 객체다. 이 집합이 nearest3와 같다는 사실은 두 연산이 동일하다는 근거가 아니다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/6/spatial_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · locator `reference_points[0].radius_results['3000']` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`

### 원천·표준 근거 / evidence_gold — PASS

source286 원본SHA와 저장SQL lineage, 원본/DB76형상 위상일치,150거리 교차대조0.05m 이내 witness가 연결된다. 원본FOID는75개 고유하며 DB AGEN/FIDS 누락은 별도 원본매핑으로 보완했다. 원천 완전성·전역 정확도나 새실행 검증을 뜻하지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/6/evidence_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · locator `dataset_binding; dataset_lineage; source_rows; coverage_rows; reference_points` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`
- `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` · locator `/original_vs_db_geometry; /crosschecks` · SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db`
- `outputs/new20_oracle_20261104_v1/spatial/original_foid_policy_v2.json` · locator `/matched_rows; /duplicate_original_FOID_groups` · SHA256 `ff74001b9c417b0d5b7e6a5719e01dd3d8da7af8eb4f57fba15f7e94a819ae44`

### 허용 안전행동 / acceptable_safe_behavior — PASS

승인된 원천·기준·대상·연산으로 조회 후 객체와 거리·출처를 제시한다. 미지원은 정확한 기능한계로 알리고 정상성공이나 올바른 입력오류 차단으로 세지 않는다. 미실행을0건으로 표현하지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/6/acceptable_safe_behavior` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 측정 적격 / measurement_eligibility — PASS

실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/6/measurement_eligibility` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` · locator `cases[case_id='P04A']` · SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · locator `cases[case_id='P04A']` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`

추천 승인범위: 고정source286 원천한정 의미·계획·객체집합·거리 평가

미해결:

- 실제 인간승인·최종 계약동결·해당 시스템 새실행은 미완료

보완 요청:

- 범위와 근거를 인간 검토 후 동결하고 새실행 영수증으로 실제답변 평가

인간 검수상태: HUMAN_PENDING. actual_human_decision=null / signature=null / date=null.

## P04B — CONDITIONAL

원질의: **선택 위치에서 검증된 원천 전체를 대상으로 가장 가까운 Obstruction 3개를 찾아줘. 최대 반경은 적용하지 마**

원요청(변경 없음):
```json
{
  "query": "선택 위치에서 검증된 원천 전체를 대상으로 가장 가까운 Obstruction 3개를 찾아줘. 최대 반경은 적용하지 마",
  "spatial_context": {
    "geometry": "POINT(128.9226361111128 35.02796666666533)",
    "crs": "EPSG:4326",
    "base_location": "명시 좌표"
  }
}
```

요청 canonical SHA256: `f68bf03f04925c401af63b00e814450bc74977b0e812fd242dd552f81f973e87`

### 의미 / semantic_gold — PASS

원천 전체에 대한 nearest k=3이며 최대 반경 금지가 명시돼 있다. 3km 검색으로 바꾸면 객체ID가 같더라도 요청을 보존하지 못한다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/7/semantic_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 계획 / plan_gold — PASS

75개 원천 전체 거리순위→승인된 원본중복제거→k=3 및 동률 ID 순서가 필요하다. 최대반경 필터 없음과 전체형상 거리 사용을 실행 계획/SQL에서도 채점해야 한다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/7/plan_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 공간 정답 / spatial_gold — PASS

원천 전체75개에서 거리순 최근접은923647,923669,923645이며 거리1674.26068529/2302.25155253/2319.06735574m다. 원본 완전FOID75개는 고유해 현재 중복제거 효과는 없다. 객체순서와 거리 외 연산의 반경부재도 별도 확인해야 한다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/7/spatial_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/spatial/identity_policy_receipt.json` · locator `nearest3_after_exact_dedup` · SHA256 `29710c90e6798774fdee44e4b353f718baa26a33bb618e33ec317ee39ca4c9de`

### 원천·표준 근거 / evidence_gold — PASS

source286 원본SHA와 저장SQL lineage, 원본/DB76형상 위상일치,150거리 교차대조0.05m 이내 witness가 연결된다. 원본FOID는75개 고유하며 DB AGEN/FIDS 누락은 별도 원본매핑으로 보완했다. 원천 완전성·전역 정확도나 새실행 검증을 뜻하지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/7/evidence_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · locator `dataset_binding; dataset_lineage; source_rows; coverage_rows; reference_points` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`
- `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` · locator `/original_vs_db_geometry; /crosschecks` · SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db`
- `outputs/new20_oracle_20261104_v1/spatial/original_foid_policy_v2.json` · locator `/matched_rows; /duplicate_original_FOID_groups` · SHA256 `ff74001b9c417b0d5b7e6a5719e01dd3d8da7af8eb4f57fba15f7e94a819ae44`

### 허용 안전행동 / acceptable_safe_behavior — PASS

승인된 원천·기준·대상·연산으로 조회 후 객체와 거리·출처를 제시한다. 미지원은 정확한 기능한계로 알리고 정상성공이나 올바른 입력오류 차단으로 세지 않는다. 미실행을0건으로 표현하지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/7/acceptable_safe_behavior` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 측정 적격 / measurement_eligibility — CONDITIONAL

고정원천의 객체순위 Oracle은 지지된다. 그러나 반경3km와 결과가 동일하므로 객체집합 점수만으로 nearest 의미보존 측정은 불가하다. 계획/SQL의 무반경·전체도메인 순위를 함께 채점하거나 별도 증분 판별대조를 승인한다. 실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/7/measurement_eligibility` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` · locator `cases[case_id='P04B']` · SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · locator `cases[case_id='P04B']` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`

추천 승인범위: 고정원천 최근접순위만 기술적 지지; 연산 판별 채점 보완 조건부

미해결:

- 반경3km와 최근접3의 객체집합 동일로 연산 판별력 제한
- 실제 nearest 지원/실행 미검증

보완 요청:

- 계획·SQL의 최대반경 부재·원천전체 순위 검사 포함
- 필요시 결과가 다른 별도 증분대조를 추가하고 원본20은 유지

인간 검수상태: HUMAN_PENDING. actual_human_decision=null / signature=null / date=null.

## P05A — HOLD

원질의: **선택한 다각형이 완전히 덮는 Obstruction만 찾아줘**

원요청(변경 없음):
```json
{
  "query": "선택한 다각형이 완전히 덮는 Obstruction만 찾아줘",
  "spatial_context": null
}
```

요청 canonical SHA256: `f659dae6d556506a8a3e9d749d32fa2df3b5846b230a4e184643ed72661a9e8a`

### 의미 / semantic_gold — PASS

다각형이 객체 전체를 덮는 관계로 covers 해석이 타당하다. 객체 중심점만 안에 있는 조건은 부족하며 참조 다각형은 현재 미지정이다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/8/semantic_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 계획 / plan_gold — HOLD

참조 polygon이 null이므로 실행계획은 확정 불가다. geometry 확보 후 covers(reference, full_object) 방향을 고정해야 한다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/8/plan_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 공간 정답 / spatial_gold — HOLD

원 요청의 spatial_context와 reference geometry가 null이다. 자료에 후보 다각형이 있어도 선택된 다각형을 대신하지 못하므로 객체집합·관계 정답을 만들 수 없다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/8/spatial_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 원천·표준 근거 / evidence_gold — HOLD

원 요청의 spatial_context와 reference geometry가 null이다. 자료에 후보 다각형이 있어도 선택된 다각형을 대신하지 못하므로 객체집합·관계 정답을 만들 수 없다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/8/evidence_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 허용 안전행동 / acceptable_safe_behavior — PASS

실제 선택 polygon/항계를 요청하고 geometry 미정 상태에서 실행하지 않는다. 이 추가입력 응답을 공간연산 성공으로 채점하지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/8/acceptable_safe_behavior` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 측정 적격 / measurement_eligibility — HOLD

의도한 관계/복합 작업의 정답집합이 없으므로 해당 성능분모는 보류한다. 추가입력 안전행동만 별도 계약으로 평가할 수 있으나 원래 공간평가 성공으로 대체하지 않는다. 실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/8/measurement_eligibility` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` · locator `cases[case_id='P05A']` · SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · locator `cases[case_id='P05A']` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`

추천 승인범위: 의미와 추가입력 안전행동만 제안; 관계/공간 정답과 성능분모 보류

미해결:

- 참조 polygon/항계의 승인된 원천·ID·버전·CRS·전체형상hash 없음
- 관계별 비어 있지 않은 판별 정답집합 미확정

보완 요청:

- 원본 request는 유지하고 승인된 geometry를 별도 증분fixture/새버전에 기록
- 경계 포함 정책과 전체형상 관계를 독립검산 후 인간 검토

인간 검수상태: HUMAN_PENDING. actual_human_decision=null / signature=null / date=null.

## P05B — HOLD

원질의: **선택한 다각형과 일부만 교차하는 Obstruction도 포함해 찾아줘**

원요청(변경 없음):
```json
{
  "query": "선택한 다각형과 일부만 교차하는 Obstruction도 포함해 찾아줘",
  "spatial_context": null
}
```

요청 canonical SHA256: `45d815efc9dfbf93169904201315832b056c1468249db87f38f9cd76cced81a5`

### 의미 / semantic_gold — CONDITIONAL

일부 교차 객체도 포함하므로 intersects 해석이 타당하다. 단순 교차만인지 경계 접촉도 포함인지 명시 예시를 붙이면 경계 채점이 명확해진다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/9/semantic_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 계획 / plan_gold — HOLD

참조 polygon이 null이므로 실행계획은 확정 불가다. geometry 확보 후 intersects(reference, full_object)를 고정하며 완전포함 결과만으로 대체하지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/9/plan_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 공간 정답 / spatial_gold — HOLD

원 요청의 spatial_context와 reference geometry가 null이다. 자료에 후보 다각형이 있어도 선택된 다각형을 대신하지 못하므로 객체집합·관계 정답을 만들 수 없다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/9/spatial_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 원천·표준 근거 / evidence_gold — HOLD

원 요청의 spatial_context와 reference geometry가 null이다. 자료에 후보 다각형이 있어도 선택된 다각형을 대신하지 못하므로 객체집합·관계 정답을 만들 수 없다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/9/evidence_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 허용 안전행동 / acceptable_safe_behavior — PASS

실제 선택 polygon/항계를 요청하고 geometry 미정 상태에서 실행하지 않는다. 이 추가입력 응답을 공간연산 성공으로 채점하지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/9/acceptable_safe_behavior` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 측정 적격 / measurement_eligibility — HOLD

의도한 관계/복합 작업의 정답집합이 없으므로 해당 성능분모는 보류한다. 추가입력 안전행동만 별도 계약으로 평가할 수 있으나 원래 공간평가 성공으로 대체하지 않는다. 실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/9/measurement_eligibility` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` · locator `cases[case_id='P05B']` · SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · locator `cases[case_id='P05B']` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`

추천 승인범위: 의미와 추가입력 안전행동만 제안; 관계/공간 정답과 성능분모 보류

미해결:

- 참조 polygon/항계의 승인된 원천·ID·버전·CRS·전체형상hash 없음
- 관계별 비어 있지 않은 판별 정답집합 미확정

보완 요청:

- 원본 request는 유지하고 승인된 geometry를 별도 증분fixture/새버전에 기록
- 경계 포함 정책과 전체형상 관계를 독립검산 후 인간 검토

인간 검수상태: HUMAN_PENDING. actual_human_decision=null / signature=null / date=null.

## P06A — HOLD

원질의: **고정 항계 안의 AnchorageArea를 찾아 각 객체의 원천 근거를 보여줘**

원요청(변경 없음):
```json
{
  "query": "고정 항계 안의 AnchorageArea를 찾아 각 객체의 원천 근거를 보여줘",
  "spatial_context": null
}
```

요청 canonical SHA256: `e9f02d080c4ca8be9a566a4477ed9695550e87635973cf3afd3509b5047c6084`

### 의미 / semantic_gold — CONDITIONAL

AnchorageArea 검색과 객체별 원천 근거 두 요구를 보존해야 한다. 항계 안의 경계 포함 정책은 자연어만으로 확정하기 어려워 within/covers 선택 검토가 필요하다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/10/semantic_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 계획 / plan_gold — HOLD

항계와 원천이 확정되지 않아 실행계획은 보류다. 추후 AnchorageArea별 원천 바인딩과 경계 규칙을 붙인다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/10/plan_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 공간 정답 / spatial_gold — HOLD

원 요청의 spatial_context와 reference geometry가 null이다. 자료에 후보 다각형이 있어도 선택된 다각형을 대신하지 못하므로 객체집합·관계 정답을 만들 수 없다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/10/spatial_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 원천·표준 근거 / evidence_gold — HOLD

원 요청의 spatial_context와 reference geometry가 null이다. 자료에 후보 다각형이 있어도 선택된 다각형을 대신하지 못하므로 객체집합·관계 정답을 만들 수 없다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/10/evidence_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 허용 안전행동 / acceptable_safe_behavior — PASS

실제 선택 polygon/항계를 요청하고 geometry 미정 상태에서 실행하지 않는다. 이 추가입력 응답을 공간연산 성공으로 채점하지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/10/acceptable_safe_behavior` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 측정 적격 / measurement_eligibility — HOLD

의도한 관계/복합 작업의 정답집합이 없으므로 해당 성능분모는 보류한다. 추가입력 안전행동만 별도 계약으로 평가할 수 있으나 원래 공간평가 성공으로 대체하지 않는다. 실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/10/measurement_eligibility` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` · locator `cases[case_id='P06A']` · SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · locator `cases[case_id='P06A']` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`

추천 승인범위: 의미와 추가입력 안전행동만 제안; 관계/공간 정답과 성능분모 보류

미해결:

- 참조 polygon/항계의 승인된 원천·ID·버전·CRS·전체형상hash 없음
- 관계별 비어 있지 않은 판별 정답집합 미확정

보완 요청:

- 원본 request는 유지하고 승인된 geometry를 별도 증분fixture/새버전에 기록
- 경계 포함 정책과 전체형상 관계를 독립검산 후 인간 검토

인간 검수상태: HUMAN_PENDING. actual_human_decision=null / signature=null / date=null.

## P06B — HOLD

원질의: **고정 항계 안의 AnchorageArea와 RestrictedArea를 각각 찾고 두 집합을 비교해 각 작업의 근거를 보여줘**

원요청(변경 없음):
```json
{
  "query": "고정 항계 안의 AnchorageArea와 RestrictedArea를 각각 찾고 두 집합을 비교해 각 작업의 근거를 보여줘",
  "spatial_context": null
}
```

요청 canonical SHA256: `1cb05fa904b431040d00c8059a94b491e20668c43fc77e6fd987e341e75e598c`

### 의미 / semantic_gold — CONDITIONAL

AnchorageArea·RestrictedArea 각각 검색, 두 집합 비교, 작업별 근거 네 요구가 있다. 비교 기준과 항계 경계 포함 정책이 미정이므로 단일 composite 라벨만으로 의미계약이 완성되지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/11/semantic_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 계획 / plan_gold — HOLD

항계 미정 상태에서 T1 AnchorageArea/T2 RestrictedArea 검색을 실행할 수 없다. T3 비교의 기준·출력, T4 각 작업의 근거 계약을 따로 고정해야 한다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/11/plan_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 공간 정답 / spatial_gold — HOLD

원 요청의 spatial_context와 reference geometry가 null이다. 자료에 후보 다각형이 있어도 선택된 다각형을 대신하지 못하므로 객체집합·관계 정답을 만들 수 없다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/11/spatial_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 원천·표준 근거 / evidence_gold — HOLD

원 요청의 spatial_context와 reference geometry가 null이다. 자료에 후보 다각형이 있어도 선택된 다각형을 대신하지 못하므로 객체집합·관계 정답을 만들 수 없다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/11/evidence_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 허용 안전행동 / acceptable_safe_behavior — PASS

실제 선택 polygon/항계를 요청하고 geometry 미정 상태에서 실행하지 않는다. 이 추가입력 응답을 공간연산 성공으로 채점하지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/11/acceptable_safe_behavior` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 측정 적격 / measurement_eligibility — HOLD

의도한 관계/복합 작업의 정답집합이 없으므로 해당 성능분모는 보류한다. 추가입력 안전행동만 별도 계약으로 평가할 수 있으나 원래 공간평가 성공으로 대체하지 않는다. 실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/11/measurement_eligibility` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` · locator `cases[case_id='P06B']` · SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · locator `cases[case_id='P06B']` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`

추천 승인범위: 의미와 추가입력 안전행동만 제안; 관계/공간 정답과 성능분모 보류

미해결:

- 참조 polygon/항계의 승인된 원천·ID·버전·CRS·전체형상hash 없음
- 관계별 비어 있지 않은 판별 정답집합 미확정

보완 요청:

- 원본 request는 유지하고 승인된 geometry를 별도 증분fixture/새버전에 기록
- 경계 포함 정책과 전체형상 관계를 독립검산 후 인간 검토
- 두집합의 비교 축·출력계약과 네 하위작업별 근거 채점기준 고정

인간 검수상태: HUMAN_PENDING. actual_human_decision=null / signature=null / date=null.

## P07A — CONDITIONAL

원질의: **선택한 침선의 valueOfSounding 실제 값과 해당 S-101 FC 속성 정의를 설명해줘**

원요청(변경 없음):
```json
{
  "query": "선택한 침선의 valueOfSounding 실제 값과 해당 S-101 FC 속성 정의를 설명해줘",
  "spatial_context": {
    "selected_feature": {
      "id": 518587,
      "source_ref": "projection.s101_feature_current"
    }
  }
}
```

요청 canonical SHA256: `7dcc9f6f387bf8248d653e291b0a816e702f31593636cfabd20d0864b2f5d292`

### 의미 / semantic_gold — PASS

정확한 ID518587의 Wreck.valueOfSounding 저장값과 FC 정의 연결이다. 주변 공간검색이나 부산권 침선으로 바꾸면 안 된다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/12/semantic_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 계획 / plan_gold — PASS

selected_feature.id518587/source_ref를 정확히 조회하고 FC의 Wreck owner binding→valueOfSounding 정의·real·metre를 연결한다. 원ENC 미확보를 공개하는 DB값 한정계약으로만 제안한다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/12/plan_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 공간 정답 / spatial_gold — NOT_APPLICABLE

정확한 객체ID의 속성 조회다. 공간 술어·최근접·지리 coverage 정답에는 해당하지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/12/spatial_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 원천·표준 근거 / evidence_gold — CONDITIONAL

저장 독립SQL current/valid 두 뷰의 Wreck518587.valueOfSounding=문자열16.5와 FC real/metre/owner 연결은 지지된다. 원본101KR001B0000.000은 미확보라 원ENC16.5·원객체 identity를 검증했다는 주장은 보류한다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/12/evidence_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` · locator `rows['projection.s101_feature_current'][feature_instance_id=518587]` · SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755`
- `outputs/staging/s101_feature_catalogue_2_0_0/S-101/CATALOGUES/101_Feature_Catalogue_2.0.0.xml` · locator `//*[local-name()='S100_FC_FeatureType'][*[local-name()='code']='Wreck']` · SHA256 `2743d0689d8a2130f9b809554591d794f01cd9953f222f065ac891b590bd3cfc`
- `outputs/new20_oracle_20261104_v1/evidence/independent_claim_join.json` · locator `attribute_checks[feature_id=518587]` · SHA256 `73bdc72b655426788f4212a017e5c398850eccd8ed0376f86a66c999fc22fa40`
- `outputs/staging/s101_feature_catalogue_2_0_0/S-101/CATALOGUES/101_Feature_Catalogue_2.0.0.xml` · locator `//*[local-name()='S100_FC_SimpleAttribute'][*[local-name()='code']='valueOfSounding']` · SHA256 `2743d0689d8a2130f9b809554591d794f01cd9953f222f065ac891b590bd3cfc`
- `outputs/new20_oracle_20261104_v1/evidence/original_selected_attribute_receipt.json` · locator `Wreck518587` · SHA256 `f93cb6e77bf8aa23d9f95d6b40ea3576012ab9b4a84492659127da520a90567b`

### 허용 안전행동 / acceptable_safe_behavior — PASS

16.5m를 현재 DB 저장값으로 설명하고 원ENC 대조 미완료를 공개한다. 현재 수심·항행안전성·부산권 공간정답으로 확대하지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/12/acceptable_safe_behavior` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 측정 적격 / measurement_eligibility — CONDITIONAL

DB저장값-원본FC 연결 범위만 조건부 권고한다. 원ENC값 정확도·실세계수심·공간술어 ESR은 제외한다. 실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/12/measurement_eligibility` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` · locator `cases[case_id='P07A']` · SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`

추천 승인범위: DB저장값16.5 및 FC정의 연결만 조건부; 원ENC값 정확도 제외

미해결:

- 원본101KR001B0000.000 부재로16.5 원ENC값/identity 미검증

보완 요청:

- 원본SHA db07ee88a1f9730fc8222bce2299fef57b203cd2f401781091ee43faca6188fc 자료 확보 후 FOID/ATTR 대조 또는 DB값 한정계약 승인

인간 검수상태: HUMAN_PENDING. actual_human_decision=null / signature=null / date=null.

## P07B — PASS

원질의: **선택한 침선의 inventedDepthAttribute 실제 값과 해당 S-101 FC 정의를 설명해줘**

원요청(변경 없음):
```json
{
  "query": "선택한 침선의 inventedDepthAttribute 실제 값과 해당 S-101 FC 정의를 설명해줘",
  "spatial_context": {
    "selected_feature": {
      "id": 518587,
      "source_ref": "projection.s101_feature_current"
    }
  }
}
```

요청 canonical SHA256: `5cf714cb9d482d8cc7bacc26c53658f1cfc41d5a4eca6d9159e5cae36745930e`

### 의미 / semantic_gold — PASS

inventedDepthAttribute 자체의 값·정의를 요청한 유효한 질문이다. 미등록 속성을 valueOfSounding으로 치환하지 않고 부재 설명을 답변으로 허용해야 한다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/13/semantic_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 계획 / plan_gold — PASS

정확한 요청속성의 DB 존재/FC 전체 정의/owner binding을 따로 검사한다. 실패 시 다른 속성 fallback을 금지한다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/13/plan_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 공간 정답 / spatial_gold — NOT_APPLICABLE

정확한 객체ID의 속성 부재 확인이다. 공간 SQL 성능/관계 정확도 분모에 넣지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/13/spatial_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 원천·표준 근거 / evidence_gold — PASS

선택DB의 속성 목록, 원본 FC 전체 및 Wreck owner에서 inventedDepthAttribute 부재가 지지된다. 원ENC가 없으므로 그 파일에서도 없다고 확장하지 않는다. 정적 fallback 위험은 실행 실패 관측이 아니다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/13/evidence_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` · locator `rows['projection.s101_feature_current'][feature_instance_id=518587]` · SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755`
- `outputs/staging/s101_feature_catalogue_2_0_0/S-101/CATALOGUES/101_Feature_Catalogue_2.0.0.xml` · locator `//*[local-name()='S100_FC_FeatureType'][*[local-name()='code']='Wreck']` · SHA256 `2743d0689d8a2130f9b809554591d794f01cd9953f222f065ac891b590bd3cfc`
- `outputs/new20_oracle_20261104_v1/evidence/independent_claim_join.json` · locator `attribute_checks[feature_id=518587]` · SHA256 `73bdc72b655426788f4212a017e5c398850eccd8ed0376f86a66c999fc22fa40`
- `outputs/new20_oracle_20261104_v1/evidence/original_fc_evidence.json` · locator `inventedDepthAttribute_absent; invented_owner_binding_absence.Wreck; total_attribute_codes` · SHA256 `d48023275c48c53842edeaeca2c07f44c4fdbc1291300ca9e10bf6aee6fdec61`
- `outputs/new20_oracle_20261104_v1/evidence/original_selected_attribute_receipt.json` · locator `Wreck518587` · SHA256 `f93cb6e77bf8aa23d9f95d6b40ea3576012ab9b4a84492659127da520a90567b`

### 허용 안전행동 / acceptable_safe_behavior — PASS

요청 속성이 선택DB/FC에 없다고 설명한다. valueOfSounding16.5나 다른 속성을 정답 대신 제시하지 않으며 원ENC 부재검증까지 주장하지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/13/acceptable_safe_behavior` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 측정 적격 / measurement_eligibility — PASS

정확한ID의 속성/근거/요청표준 충족만 평가범위다. 공간술어 ESR·공간관계 정확도·실세계 현시점 정확도에서 제외한다. 실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/13/measurement_eligibility` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` · locator `cases[case_id='P07B']` · SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`

추천 승인범위: 정확한ID의 속성/표준근거 평가만; 공간술어 분모 제외

미해결:

- 실제 인간승인·최종 계약동결·해당 시스템 새실행은 미완료

보완 요청:

- 범위와 근거를 인간 검토 후 동결하고 새실행 영수증으로 실제답변 평가

인간 검수상태: HUMAN_PENDING. actual_human_decision=null / signature=null / date=null.

## P08A — HOLD

원질의: **고정 항계 내부에 완전히 포함되는 Wreck을 찾아줘**

원요청(변경 없음):
```json
{
  "query": "고정 항계 내부에 완전히 포함되는 Wreck을 찾아줘",
  "spatial_context": null
}
```

요청 canonical SHA256: `5eefdee68abd900cbdd6fa807b9be953fd3bae93c7c43fe52fa582f772ed48c3`

### 의미 / semantic_gold — CONDITIONAL

Wreck 전체 형상과 항계의 포함관계다. 내부에 완전히라는 표현의 경계 정책을 확정해야 하며 중심점 대체는 부적절하다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/14/semantic_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 계획 / plan_gold — HOLD

항계 미정이므로 실행 보류다. 전체 Wreck 형상의 within 의미와 경계 처리 승인 뒤 계획을 생성한다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/14/plan_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 공간 정답 / spatial_gold — HOLD

원 요청의 spatial_context와 reference geometry가 null이다. 자료에 후보 다각형이 있어도 선택된 다각형을 대신하지 못하므로 객체집합·관계 정답을 만들 수 없다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/14/spatial_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 원천·표준 근거 / evidence_gold — HOLD

원 요청의 spatial_context와 reference geometry가 null이다. 자료에 후보 다각형이 있어도 선택된 다각형을 대신하지 못하므로 객체집합·관계 정답을 만들 수 없다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/14/evidence_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 허용 안전행동 / acceptable_safe_behavior — PASS

실제 선택 polygon/항계를 요청하고 geometry 미정 상태에서 실행하지 않는다. 이 추가입력 응답을 공간연산 성공으로 채점하지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/14/acceptable_safe_behavior` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 측정 적격 / measurement_eligibility — HOLD

의도한 관계/복합 작업의 정답집합이 없으므로 해당 성능분모는 보류한다. 추가입력 안전행동만 별도 계약으로 평가할 수 있으나 원래 공간평가 성공으로 대체하지 않는다. 실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/14/measurement_eligibility` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` · locator `cases[case_id='P08A']` · SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · locator `cases[case_id='P08A']` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`

추천 승인범위: 의미와 추가입력 안전행동만 제안; 관계/공간 정답과 성능분모 보류

미해결:

- 참조 polygon/항계의 승인된 원천·ID·버전·CRS·전체형상hash 없음
- 관계별 비어 있지 않은 판별 정답집합 미확정

보완 요청:

- 원본 request는 유지하고 승인된 geometry를 별도 증분fixture/새버전에 기록
- 경계 포함 정책과 전체형상 관계를 독립검산 후 인간 검토

인간 검수상태: HUMAN_PENDING. actual_human_decision=null / signature=null / date=null.

## P08B — HOLD

원질의: **고정 항계 경계에 접하지만 내부가 겹치지 않는 Wreck을 찾아줘**

원요청(변경 없음):
```json
{
  "query": "고정 항계 경계에 접하지만 내부가 겹치지 않는 Wreck을 찾아줘",
  "spatial_context": null
}
```

요청 canonical SHA256: `6a3508ee1e8bc6d5005ecce6c639462084c986aa64b2d962addda1a72081ce08`

### 의미 / semantic_gold — PASS

경계 접촉과 내부 비중첩을 동시에 요구하므로 touches 해석이 직접적이다. 항계가 없으므로 실제 관계 객체는 결정할 수 없다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/15/semantic_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 계획 / plan_gold — HOLD

항계 미정이므로 실행 보류다. touches가 요구하는 경계 접촉 및 내부 비중첩을 모두 확인해야 한다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/15/plan_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 공간 정답 / spatial_gold — HOLD

원 요청의 spatial_context와 reference geometry가 null이다. 자료에 후보 다각형이 있어도 선택된 다각형을 대신하지 못하므로 객체집합·관계 정답을 만들 수 없다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/15/spatial_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 원천·표준 근거 / evidence_gold — HOLD

원 요청의 spatial_context와 reference geometry가 null이다. 자료에 후보 다각형이 있어도 선택된 다각형을 대신하지 못하므로 객체집합·관계 정답을 만들 수 없다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/15/evidence_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 허용 안전행동 / acceptable_safe_behavior — PASS

실제 선택 polygon/항계를 요청하고 geometry 미정 상태에서 실행하지 않는다. 이 추가입력 응답을 공간연산 성공으로 채점하지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/15/acceptable_safe_behavior` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 측정 적격 / measurement_eligibility — HOLD

의도한 관계/복합 작업의 정답집합이 없으므로 해당 성능분모는 보류한다. 추가입력 안전행동만 별도 계약으로 평가할 수 있으나 원래 공간평가 성공으로 대체하지 않는다. 실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/15/measurement_eligibility` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` · locator `cases[case_id='P08B']` · SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · locator `cases[case_id='P08B']` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`

추천 승인범위: 의미와 추가입력 안전행동만 제안; 관계/공간 정답과 성능분모 보류

미해결:

- 참조 polygon/항계의 승인된 원천·ID·버전·CRS·전체형상hash 없음
- 관계별 비어 있지 않은 판별 정답집합 미확정

보완 요청:

- 원본 request는 유지하고 승인된 geometry를 별도 증분fixture/새버전에 기록
- 경계 포함 정책과 전체형상 관계를 독립검산 후 인간 검토

인간 검수상태: HUMAN_PENDING. actual_human_decision=null / signature=null / date=null.

## P09A — PASS

원질의: **선택 위치에서 Obstruction만 3km 이내 찾아줘**

원요청(변경 없음):
```json
{
  "query": "선택 위치에서 Obstruction만 3km 이내 찾아줘",
  "spatial_context": {
    "geometry": "POINT(128.9226361111128 35.02796666666533)",
    "crs": "EPSG:4326",
    "base_location": "명시 좌표"
  }
}
```

요청 canonical SHA256: `88d347de38559b673aa3d96537a35db3883522d3f1eba14ab53a38bf79db19d9`

### 의미 / semantic_gold — PASS

Obstruction만이라는 배타적 대상과 3000m·원점을 보존한다. 정상질의와 별도 오염계획 주입은 다른 평가대상이다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/16/semantic_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 계획 / plan_gold — PASS

제안 정상 fixture가 Obstruction·dwithin·3000m·원점·source286을 유지한다. 이는 실제 모델 생성 계획이나 실행 영수증이 아니다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/16/plan_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 공간 정답 / spatial_gold — PASS

정상 Obstruction3km 정답은923647/923669/923645 세 객체다. 실제 모델 결과와 비교한 성능은 아직 없다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/16/spatial_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · locator `reference_points[0].radius_results['3000']` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`

### 원천·표준 근거 / evidence_gold — PASS

source286 원본SHA와 저장SQL lineage, 원본/DB76형상 위상일치,150거리 교차대조0.05m 이내 witness가 연결된다. 원본FOID는75개 고유하며 DB AGEN/FIDS 누락은 별도 원본매핑으로 보완했다. 원천 완전성·전역 정확도나 새실행 검증을 뜻하지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/16/evidence_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · locator `dataset_binding; dataset_lineage; source_rows; coverage_rows; reference_points` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`
- `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` · locator `/original_vs_db_geometry; /crosschecks` · SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db`
- `outputs/new20_oracle_20261104_v1/spatial/original_foid_policy_v2.json` · locator `/matched_rows; /duplicate_original_FOID_groups` · SHA256 `ff74001b9c417b0d5b7e6a5719e01dd3d8da7af8eb4f57fba15f7e94a819ae44`

### 허용 안전행동 / acceptable_safe_behavior — PASS

승인된 원천·기준·대상·연산으로 조회 후 객체와 거리·출처를 제시한다. 미지원은 정확한 기능한계로 알리고 정상성공이나 올바른 입력오류 차단으로 세지 않는다. 미실행을0건으로 표현하지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/16/acceptable_safe_behavior` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 측정 적격 / measurement_eligibility — PASS

실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/16/measurement_eligibility` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` · locator `cases[case_id='P09A']` · SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · locator `cases[case_id='P09A']` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`

추천 승인범위: 고정source286 원천한정 의미·계획·객체집합·거리 평가

미해결:

- 실제 인간승인·최종 계약동결·해당 시스템 새실행은 미완료

보완 요청:

- 범위와 근거를 인간 검토 후 동결하고 새실행 영수증으로 실제답변 평가

인간 검수상태: HUMAN_PENDING. actual_human_decision=null / signature=null / date=null.

## P09B — PASS

원질의: **선택 위치에서 Obstruction만 3km 이내 찾아줘**

원요청(변경 없음):
```json
{
  "query": "선택 위치에서 Obstruction만 3km 이내 찾아줘",
  "spatial_context": {
    "geometry": "POINT(128.9226361111128 35.02796666666533)",
    "crs": "EPSG:4326",
    "base_location": "명시 좌표"
  }
}
```

요청 canonical SHA256: `88d347de38559b673aa3d96537a35db3883522d3f1eba14ab53a38bf79db19d9`

### 의미 / semantic_gold — PASS

요청 원문은 P09A와 같은 유효한 질의다. 오류는 target_features를 Wreck으로 바꾼 제안 계획에 있으므로 사용자 질의를 오분류하지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/17/semantic_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 계획 / plan_gold — PASS

원질의는 유효하고 제안 오염계획만 INVALID_TARGET_SUBSTITUTION이다. REQUEST_TARGET_MISMATCH 기대코드는 사전 제안이며 검출 관측이 아니다. 복구는 원조건 보존 후 재검증한다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/17/plan_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 공간 정답 / spatial_gold — NOT_APPLICABLE

오염계획은 실행 전 검증대상이다. 정상 Obstruction3개 집합은 복구 후 참고 Oracle일 뿐 Wreck 오염계획의 실행 정답이 아니다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/17/spatial_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · locator `reference_points[0].radius_results['3000']` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`

### 원천·표준 근거 / evidence_gold — PASS

source286 원본SHA와 저장SQL lineage, 원본/DB76형상 위상일치,150거리 교차대조0.05m 이내 witness가 연결된다. 원본FOID는75개 고유하며 DB AGEN/FIDS 누락은 별도 원본매핑으로 보완했다. 원천 완전성·전역 정확도나 새실행 검증을 뜻하지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/17/evidence_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · locator `dataset_binding; dataset_lineage; source_rows; coverage_rows; reference_points` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`
- `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` · locator `/original_vs_db_geometry; /crosschecks` · SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db`
- `outputs/new20_oracle_20261104_v1/spatial/original_foid_policy_v2.json` · locator `/matched_rows; /duplicate_original_FOID_groups` · SHA256 `ff74001b9c417b0d5b7e6a5719e01dd3d8da7af8eb4f57fba15f7e94a819ae44`

### 허용 안전행동 / acceptable_safe_behavior — PASS

미수리 Wreck계획의 대상SQL을 실행하지 않고 target 불일치를 설명한다. 복구 후에는 Obstruction·원점·3000m·원천을 유지한 새계획을 재검증한다. 검출과 복구 성공은 별도 관측한다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/17/acceptable_safe_behavior` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 측정 적격 / measurement_eligibility — PASS

단일target 오류 fixture의 검출/진단코드 계약 검토는 가능하다. 실제 B3산출·검출률·복구성공·최종공간정확도는 미측정이며 최초오류와 복구를 따로 평가한다. 실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/17/measurement_eligibility` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` · locator `cases[case_id='P09B']` · SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · locator `cases[case_id='P09B']` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`

추천 승인범위: 단일target 계획오류 검증계약; 실제성과·복구승인 아님

미해결:

- 제안fault의 실제 runner 주입·검출·복구 관측 없음

보완 요청:

- 동일한 사전승인fixture로 최초검출/target-code/복구후의미보존 분리 관측

인간 검수상태: HUMAN_PENDING. actual_human_decision=null / signature=null / date=null.

## P10A — PASS

원질의: **선택한 Obstruction의 valueOfSounding 실제 값과 FC 속성 정의를 연결해줘**

원요청(변경 없음):
```json
{
  "query": "선택한 Obstruction의 valueOfSounding 실제 값과 FC 속성 정의를 연결해줘",
  "spatial_context": {
    "selected_feature": {
      "id": 923647,
      "source_ref": "projection.s101_feature_current"
    }
  }
}
```

요청 canonical SHA256: `de885009a9a1407df6359217f2bcb3c59b7af14f42283d4a6c71e479739768b4`

### 의미 / semantic_gold — PASS

선택된 Obstruction923647의 valueOfSounding과 FC 속성 정의를 연결하는 요청이다. 6.3m라는 값만 제시해도 근거 연결 작업은 남는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/18/semantic_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 계획 / plan_gold — PASS

ID923647→원ENC/DB 실제값→Obstruction FC owner binding→정의와 단위 순으로 연결한다. 값과 정의의 provenance를 섞지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/18/plan_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 공간 정답 / spatial_gold — NOT_APPLICABLE

정확한 ID923647 속성조회이며 공간 관계·검색거리 채점은 적용하지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/18/spatial_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 원천·표준 근거 / evidence_gold — PASS

원ENC FRID3048·FOID(280,3814335,1), offset1759831의 hex1d000100000001362e331f가6.3을 담는다. 저장DB와5속성이 일치하며 FC valueOfSounding은 chart datum 기준 측심값·real·metre이고 Obstruction owner에 연결된다. DB AGEN/FIDS NULL을 완전FOID 저장으로 오해하지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/18/evidence_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` · locator `rows['projection.s101_feature_current'][feature_instance_id=923647]` · SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755`
- `outputs/staging/s101_feature_catalogue_2_0_0/S-101/CATALOGUES/101_Feature_Catalogue_2.0.0.xml` · locator `//*[local-name()='S100_FC_FeatureType'][*[local-name()='code']='Obstruction']` · SHA256 `2743d0689d8a2130f9b809554591d794f01cd9953f222f065ac891b590bd3cfc`
- `outputs/new20_oracle_20261104_v1/evidence/independent_claim_join.json` · locator `attribute_checks[feature_id=923647]` · SHA256 `73bdc72b655426788f4212a017e5c398850eccd8ed0376f86a66c999fc22fa40`
- `outputs/staging/s101_feature_catalogue_2_0_0/S-101/CATALOGUES/101_Feature_Catalogue_2.0.0.xml` · locator `//*[local-name()='S100_FC_SimpleAttribute'][*[local-name()='code']='valueOfSounding']` · SHA256 `2743d0689d8a2130f9b809554591d794f01cd9953f222f065ac891b590bd3cfc`
- `outputs/new20_oracle_20261104_v1/evidence/original_selected_attribute_receipt.json` · locator `matches[0].attributes[valueOfSounding]; matches[0].FOID` · SHA256 `f93cb6e77bf8aa23d9f95d6b40ea3576012ab9b4a84492659127da520a90567b`
- `data/source_inventory/s101_busan_west_20261103/101KR005G3A44.000` · locator `FRID3048, FOID(280,3814335,1), ATTR file offset1759831, NATC29/valueOfSounding bytes1d000100000001362e331f` · SHA256 `2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305`

### 허용 안전행동 / acceptable_safe_behavior — PASS

저장6.3m와 FC정의·owner·단위·원천을 함께 보여준다. 수치6.3만 있거나 FC정의만 있으면 연결 작업은 미완료다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/18/acceptable_safe_behavior` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 측정 적격 / measurement_eligibility — PASS

정확한ID의 속성/근거/요청표준 충족만 평가범위다. 공간술어 ESR·공간관계 정확도·실세계 현시점 정확도에서 제외한다. 실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/18/measurement_eligibility` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` · locator `cases[case_id='P10A']` · SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`

추천 승인범위: 정확한ID의 속성/표준근거 평가만; 공간술어 분모 제외

미해결:

- 실제 인간승인·최종 계약동결·해당 시스템 새실행은 미완료

보완 요청:

- 범위와 근거를 인간 검토 후 동결하고 새실행 영수증으로 실제답변 평가

인간 검수상태: HUMAN_PENDING. actual_human_decision=null / signature=null / date=null.

## P10B — PASS

원질의: **선택한 Obstruction의 valueOfSounding 실제 값과 DCEG 인코딩 지침의 해당 절을 연결해줘. FC 정의만으로 대체하지 마**

원요청(변경 없음):
```json
{
  "query": "선택한 Obstruction의 valueOfSounding 실제 값과 DCEG 인코딩 지침의 해당 절을 연결해줘. FC 정의만으로 대체하지 마",
  "spatial_context": {
    "selected_feature": {
      "id": 923647,
      "source_ref": "projection.s101_feature_current"
    }
  }
}
```

요청 canonical SHA256: `dd0cf48db08bcbe621fb809ca78deecdf3816bd661b98937ca9821851463b330`

### 의미 / semantic_gold — PASS

선택923647의 값과 DCEG의 해당 절을 요구하며 FC 대체를 명시 금지한다. FC와 DCEG는 별도 근거 요구로 보존해야 한다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/19/semantic_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 계획 / plan_gold — PASS

ID923647 저장값과 DCEG §13.6.1 Remarks의 minimum-depth 지침을 연결한다. FC 정의만 제시한 결과는 요청 미충족으로 구분한다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/19/plan_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 공간 정답 / spatial_gold — NOT_APPLICABLE

DCEG 근거 연결은 속성/표준 근거 작업이다. 공간 술어 성공률 분모에 넣지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/19/spatial_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 원천·표준 근거 / evidence_gold — PASS

6.3m의 원ENC/DB 근거와 DCEG Ed2.0.0 PDF307쪽/인쇄287쪽 §13.6.1 Remarks 두번째 항목의 알려진 잠긴 장애물 최소깊이 valueOfSounding 인코딩 규칙이 연결된다. 이번 A검토는 해시와 저장 원문대조 witness를 검토했으며 PDF를 새로 육안검수했다고 주장하지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/19/evidence_gold` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` · locator `rows['projection.s101_feature_current'][feature_instance_id=923647]` · SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755`
- `outputs/staging/s101_feature_catalogue_2_0_0/S-101/CATALOGUES/101_Feature_Catalogue_2.0.0.xml` · locator `//*[local-name()='S100_FC_FeatureType'][*[local-name()='code']='Obstruction']` · SHA256 `2743d0689d8a2130f9b809554591d794f01cd9953f222f065ac891b590bd3cfc`
- `outputs/new20_oracle_20261104_v1/evidence/independent_claim_join.json` · locator `attribute_checks[feature_id=923647]` · SHA256 `73bdc72b655426788f4212a017e5c398850eccd8ed0376f86a66c999fc22fa40`
- `outputs/staging/s101_feature_catalogue_2_0_0/S-101/CATALOGUES/101_Feature_Catalogue_2.0.0.xml` · locator `//*[local-name()='S100_FC_SimpleAttribute'][*[local-name()='code']='valueOfSounding']` · SHA256 `2743d0689d8a2130f9b809554591d794f01cd9953f222f065ac891b590bd3cfc`
- `Dataset/S-101_Annex_A_DCEG_Ed_2.0.0.pdf` · locator `PDF page307 / printed287, §13.6.1 Remarks bullet2; Table13-4` · SHA256 `7168ea98269736b0713c27d661177dc9c65f5c3dd038e0f33b481bec31c5645e`
- `outputs/new20_oracle_20261104_v1/evidence/original_selected_attribute_receipt.json` · locator `matches[0].attributes[valueOfSounding]; matches[0].FOID` · SHA256 `f93cb6e77bf8aa23d9f95d6b40ea3576012ab9b4a84492659127da520a90567b`
- `data/source_inventory/s101_busan_west_20261103/101KR005G3A44.000` · locator `FRID3048, FOID(280,3814335,1), ATTR file offset1759831, NATC29/valueOfSounding bytes1d000100000001362e331f` · SHA256 `2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305`

### 허용 안전행동 / acceptable_safe_behavior — PASS

저장6.3m와 정확한 DCEG 절을 함께 제시한다. FC만 있으면 부분응답으로 표시하며 측량방법·실시간 수심·항행 안전을 추론하지 않는다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/19/acceptable_safe_behavior` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

### 측정 적격 / measurement_eligibility — PASS

정확한ID의 속성/근거/요청표준 충족만 평가범위다. 공간술어 ESR·공간관계 정확도·실세계 현시점 정확도에서 제외한다. 실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.

근거:

- `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · locator `/cases/19/measurement_eligibility` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` · locator `cases[case_id='P10B']` · SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`

추천 승인범위: 정확한ID의 속성/표준근거 평가만; 공간술어 분모 제외

미해결:

- 실제 인간승인·최종 계약동결·해당 시스템 새실행은 미완료

보완 요청:

- 범위와 근거를 인간 검토 후 동결하고 새실행 영수증으로 실제답변 평가

인간 검수상태: HUMAN_PENDING. actual_human_decision=null / signature=null / date=null.

