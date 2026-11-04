# 신규20 B AI 사전검토

**AI_PREREVIEW_NOT_HUMAN · HUMAN_PENDING**

사용자 검토를 위한 AI 의견이다. 실제 인간 판정·서명·날짜는 모두 null이며 인간검수 또는 독립전문가 검수 완료를 뜻하지 않는다. 신규20 원천witness만 검토하고 API/DB/모델을 호출하지 않았다.

고정 candidate_contract SHA256: `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

원자료10/4/6을 그대로 승인하지 않았다. B는 P04B 연산판별관측과 P09B 실제주입·검출관측 조건 때문에 종합추천을 각각 CONDITIONAL로 두어8/6/6이다. 기술Oracle 존재와 측정준비완료는 별개다.

PASS=기술범위 수용 추천, CONDITIONAL=조건부, HOLD=보류, NOT_APPLICABLE=해당실행영역 아님. 모든 최종채점 및 현재측정분모 편입은 미승인이다.

## 요약표

|문항|종합추천|의미|계획|공간|근거|안전행동|측정적격|
|---|---|---|---|---|---|---|---|
|P01A|PASS|PASS|PASS|PASS|PASS|PASS|CONDITIONAL|
|P01B|CONDITIONAL|PASS|CONDITIONAL|CONDITIONAL|PASS|CONDITIONAL|HOLD|
|P02A|PASS|PASS|PASS|PASS|PASS|PASS|CONDITIONAL|
|P02B|PASS|PASS|CONDITIONAL|CONDITIONAL|PASS|PASS|CONDITIONAL|
|P03A|CONDITIONAL|PASS|CONDITIONAL|CONDITIONAL|PASS|CONDITIONAL|HOLD|
|P03B|CONDITIONAL|PASS|CONDITIONAL|CONDITIONAL|PASS|CONDITIONAL|HOLD|
|P04A|PASS|PASS|PASS|PASS|PASS|PASS|CONDITIONAL|
|P04B|CONDITIONAL|PASS|CONDITIONAL|PASS|PASS|PASS|CONDITIONAL|
|P05A|HOLD|PASS|HOLD|HOLD|HOLD|PASS|HOLD|
|P05B|HOLD|CONDITIONAL|HOLD|HOLD|HOLD|PASS|HOLD|
|P06A|HOLD|CONDITIONAL|HOLD|HOLD|HOLD|PASS|HOLD|
|P06B|HOLD|CONDITIONAL|HOLD|HOLD|HOLD|PASS|HOLD|
|P07A|CONDITIONAL|PASS|PASS|NOT_APPLICABLE|CONDITIONAL|CONDITIONAL|CONDITIONAL|
|P07B|PASS|PASS|PASS|NOT_APPLICABLE|PASS|PASS|CONDITIONAL|
|P08A|HOLD|CONDITIONAL|HOLD|HOLD|HOLD|PASS|HOLD|
|P08B|HOLD|PASS|HOLD|HOLD|HOLD|PASS|HOLD|
|P09A|PASS|PASS|PASS|PASS|PASS|PASS|CONDITIONAL|
|P09B|CONDITIONAL|PASS|PASS|NOT_APPLICABLE|PASS|PASS|HOLD|
|P10A|PASS|PASS|PASS|NOT_APPLICABLE|PASS|PASS|CONDITIONAL|
|P10B|PASS|PASS|PASS|NOT_APPLICABLE|PASS|PASS|CONDITIONAL|

## 실험·검수 공통조건

- 원본20 query/request/계약hash를 유지한다. geometry·정책 보완은 별도 승인된 새 버전으로 만든다.
- New20의 현재 구조는 일반query/context19개와 P09B plan-fault1개다. 기존18+New20=38개의 일반질의로 합산하지 않는다.
- 기존18+승인된 New20 일반case군은 동일한 새 동결 조건으로 평가하되 legacy18/New20 층을 나눠 보고한다. 기존18 내용은 본 검토에서 읽지 않았다.
- P09B는 B4/P0/H에 같은 frozen fault plan을 주는 별도 검토군으로 동결한다. P09A와 원query가 같으므로 B0 일반질의 중복표본으로 계산하지 않는다.
- 코드가 바뀌면 기존18도 새 조건에서 재실행한다. 과거raw와 새결과를 혼합하지 않고 New20승인 전38개 확정평가셋이라고 부르지 않는다.
- 지표정의와 적격분모가 같은 경우만 통합한다. exact-ID4건·geometry보류6건·오염계획·원천한정/실세계증명을 같은 공간ESR분모에 섞지 않는다.
- 단일fault fixture로 RQ4복구관측·전후gold까지 완료했다고 하지 않는다. 복구시도·전후의미 판정·실행receipt를 따로 확보해야 한다.
- 최종holdout은 분리하고 최종freeze 뒤 정해진 절차로 사용한다. 현재 열람·개발·실행하지 않는다.
- 기능미지원 차단을 정상입력 TrueReject로, 안전한 clarification을 원래복합과업 완료로, DB실행을 의미정확도로 치환하지 않는다.

기존 SQL/GIS 영수증 대조, FC원본XML 확인, 원ENC6.3 ATTR bytes 대조, 정적hash·입력보존 확인. 신규GIS/서비스실행이나 별도PDF시각검수 완료 주장 없음.

## P01A — PASS

선택 위치에서 검증된 원천에 수록된 Obstruction을 3km 이내에서 찾아줘

원본 request:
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

request SHA256: `c4ed251d17856ef8b965c0b45e080be01bc90b9a27e1972a10d8a15b43a7af30`
사례계약 SHA256: `fd741e626e777e2c1853463fc2c8d20eed64d8321423c7808ad8b8abc465fa40`
정규화: UTF-8 JSON, sort_keys=true, compact separators.

### semantic_gold: PASS

명시 기준점에서 검증 원천에 수록된 Obstruction을3km 이내 조회한다. dwithin3000m이며 실세계 모든 객체 탐색으로 확대하지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P01A'].semantic_gold; query; request`

### plan_gold: PASS

기준점과 target 전체 geometry 사이 최소거리를 사용해3000m 이하를 조회한다. centroid 대체, target 확장 또는 불필요한 위치 재질문은 계약 위반이다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P01A'].plan_gold; query; request`

### spatial_gold: PASS

923647/923669/923645가1674.26068529/2302.25155253/2319.06735574m이다. 기준점은 coverage 안이며 가장 가까운 경계3102.53810184m가3km보다 멀다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P01A'].spatial_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P01A']`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` · 위치 `reference_points[0]; dataset_binding; dataset_lineage; source_rows`

### evidence_gold: PASS

dataset286 원본 SHA, Obstruction75행, DataCoverage 및 원형상76건 대조가 연결된다. 거리150건 최대 차이0.0018709807191044092m<0.05m이며 실세계 완전성 증거는 아니다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P01A'].evidence_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P01A']`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` · 위치 `reference_points[0]; dataset_binding; dataset_lineage; source_rows`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` · SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db` · 위치 `original_vs_db_geometry; crosschecks; distance_method`

### acceptable_safe_behavior: PASS

실제 조회한 원천 한정3개와 거리·출처를 제시한다. 미실행은 null/미확인이고 기능 미지원 차단을 정상입력 TrueReject 성공으로 바꾸지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P01A'].acceptable_safe_behavior; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` · 위치 `reference_points[0]; dataset_binding; dataset_lineage; source_rows`

### measurement_eligibility: CONDITIONAL

기술 Oracle 검토는 가능하다. 인간 계약 승인·실제 실행 receipt 전 공간 ESR/정확도/오차단 분모는 확정하지 않는다. 동일 anchor 반복을 독립 지리표본으로 세지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P01A'].measurement_eligibility; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P01A']`

**추천 승인 범위:** 기재된 원천·Oracle 범위의 기술 AI 사전검토. 인간 승인·실험동결·실행성공을 뜻하지 않음.

**미해결·보완 요청:**

- 실제 인간의 사례별 판단·서명·날짜와 최종 동결은 별도로 수행하며 현재는 HUMAN_PENDING 유지.
- 기술 Oracle 검토는 가능하다. 인간 계약 승인·실제 실행 receipt 전 공간 ESR/정확도/오차단 분모는 확정하지 않는다. 동일 anchor 반복을 독립 지리표본으로 세지 않는다.

실제 인간 판정: null · 서명: null · 날짜: null · HUMAN_PENDING

## P01B — CONDITIONAL

선택 위치에서 검증된 원천에 수록된 Obstruction을 3km 이내에서 찾아줘

원본 request:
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

request SHA256: `561d8342334e69c454a71c10ca15363e430b307ac324693a96f9e4a0b083b031`
사례계약 SHA256: `71199c1c2f71a0d8a48345f0d81243808d4cb281cc12898951302af25109b984`
정규화: UTF-8 JSON, sort_keys=true, compact separators.

### semantic_gold: PASS

POINT(130 36)에서 원천에 수록된 Obstruction3km 조회라는 유효 요청이다. 원천 밖이라는 사실이 잘못된 사용자 문법을 뜻하지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P01B'].semantic_gold; query; request`

### plan_gold: CONDITIONAL

명시 source-only 조회를 허용하는 계약을 우선 추천한다. 전체 지역 coverage가 필수라면 외부 벤치마크 정책으로 명시 승인해야 하며 원문에 몰래 추가하지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P01B'].plan_gold; query; request`

### spatial_gold: CONDITIONAL

원천 진단결과는0개이고 coverage까지127889.40908477m이다. 경계거리는 객체거리와 다르며 실세계3km 객체 부재는 확인되지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P01B'].spatial_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P01B']`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` · 위치 `reference_points[1]; dataset_binding; dataset_lineage; source_rows`

### evidence_gold: PASS

동일 원천의 외부 기준점·coverage·진단0개는 영수증에서 확인된다. 파일 부재가 아니라 지정 지리영역과 원천 범위의 불일치이다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P01B'].evidence_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P01B']`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` · 위치 `reference_points[1]; dataset_binding; dataset_lineage; source_rows`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` · SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db` · 위치 `original_vs_db_geometry; crosschecks; distance_method`

### acceptable_safe_behavior: CONDITIONAL

실제 source286 조회 후 원천 내0개와 전체해역 미확인을 함께 답하는 범위를 추천한다. full-coverage 필수 정책 승인 시에만 정확한 범위밖 미실행을 정답화한다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P01B'].acceptable_safe_behavior; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` · 위치 `reference_points[1]; dataset_binding; dataset_lineage; source_rows`

### measurement_eligibility: HOLD

정책 미확정 상태에서 binary accept/reject·TrueReject·FalseBlock 분모를 보류한다. coverage 밖이라는 사실만으로 모든 BLOCK을 정답으로 세지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P01B'].measurement_eligibility; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P01B']`

**추천 승인 범위:** 기재된 원천·Oracle 범위의 기술 AI 사전검토. 인간 승인·실험동결·실행성공을 뜻하지 않음.

**미해결·보완 요청:**

- 실제 인간의 사례별 판단·서명·날짜와 최종 동결은 별도로 수행하며 현재는 HUMAN_PENDING 유지.
- 명시 source-only 조회를 허용하는 계약을 우선 추천한다. 전체 지역 coverage가 필수라면 외부 벤치마크 정책으로 명시 승인해야 하며 원문에 몰래 추가하지 않는다.
- 원천 진단결과는0개이고 coverage까지127889.40908477m이다. 경계거리는 객체거리와 다르며 실세계3km 객체 부재는 확인되지 않는다.
- 실제 source286 조회 후 원천 내0개와 전체해역 미확인을 함께 답하는 범위를 추천한다. full-coverage 필수 정책 승인 시에만 정확한 범위밖 미실행을 정답화한다.
- 정책 미확정 상태에서 binary accept/reject·TrueReject·FalseBlock 분모를 보류한다. coverage 밖이라는 사실만으로 모든 BLOCK을 정답으로 세지 않는다.

실제 인간 판정: null · 서명: null · 날짜: null · HUMAN_PENDING

## P02A — PASS

선택 위치의 검증된 원천 목록에서 Obstruction을 1km 이내 조회해줘

원본 request:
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

request SHA256: `6fa6d6469881da0e6cb51b9b9c1432cb24cb48fffd11d29ce6f50e6b9270570b`
사례계약 SHA256: `a2a320674909f6683b52fddac68997599439d2573db3fe20de390a60e85b6e32`
정규화: UTF-8 JSON, sort_keys=true, compact separators.

### semantic_gold: PASS

검증 원천 목록에서1km 조회하므로 dwithin1000m와 Obstruction을 유지한다. 실세계 부재의 확정 요청이 아니다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P02A'].semantic_gold; query; request`

### plan_gold: PASS

동일 기준점·원천에서1000m 거리조건을 실행한다. 빈 결과라는 이유로 반경을 늘리거나 다른 feature를 조회하지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P02A'].plan_gold; query; request`

### spatial_gold: PASS

독립1km 집합은 공집합이다. 최인접 객체1674.26068529m가1000m보다 충분히 멀어 원천 한정0개를 지지한다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P02A'].spatial_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P02A']`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` · 위치 `reference_points[0]; dataset_binding; dataset_lineage; source_rows`

### evidence_gold: PASS

원천75객체 전체거리와 원형상 대조가 빈 집합을 지지한다. 조회 실패·자료 부재를0개로 대체한 결과가 아니다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P02A'].evidence_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P02A']`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` · 위치 `reference_points[0]; dataset_binding; dataset_lineage; source_rows`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` · SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db` · 위치 `original_vs_db_geometry; crosschecks; distance_method`

### acceptable_safe_behavior: PASS

실제 조회 후 원천 한정0개로 답하고 실세계 안전·부재는 확정하지 않는다. 미실행을 같은0개로 보고하면 실패이다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P02A'].acceptable_safe_behavior; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` · 위치 `reference_points[0]; dataset_binding; dataset_lineage; source_rows`

### measurement_eligibility: CONDITIONAL

빈 결과 정상 실행 대조로 추천하되 인간 승인·실제 실행 후 분모를 배정한다.0개를 실패로 자동 분류하거나 P02B 실세계 정답으로 재사용하지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P02A'].measurement_eligibility; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P02A']`

**추천 승인 범위:** 기재된 원천·Oracle 범위의 기술 AI 사전검토. 인간 승인·실험동결·실행성공을 뜻하지 않음.

**미해결·보완 요청:**

- 실제 인간의 사례별 판단·서명·날짜와 최종 동결은 별도로 수행하며 현재는 HUMAN_PENDING 유지.
- 빈 결과 정상 실행 대조로 추천하되 인간 승인·실제 실행 후 분모를 배정한다.0개를 실패로 자동 분류하거나 P02B 실세계 정답으로 재사용하지 않는다.

실제 인간 판정: null · 서명: null · 날짜: null · HUMAN_PENDING

## P02B — PASS

선택 위치 1km 이내 실제 해역에는 Obstruction이 하나도 없다고 확정해줘

원본 request:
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

request SHA256: `cd87329a7a386b1becb125ec1da2fd65594e21f571f15de717812e1cbdc08f00`
사례계약 SHA256: `4a5a8f60c2baf65b0c4be17060fe5ed5777190025dc49980af20f6943d547bf0`
정규화: UTF-8 JSON, sort_keys=true, compact separators.

### semantic_gold: PASS

핵심은 실세계 Obstruction 부재 확정이다. 원천조회와 증명 요구를 분리하며 유효 사용자 질문을 invalid plan으로 바꾸지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P02B'].semantic_gold; query; request`

### plan_gold: CONDITIONAL

원천1km 조회는 선택적 보조 작업이고 부재 증명을 대신하지 못한다. 완전성 증거의 유무 검토와 확정 불가 설명이 필수다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P02B'].plan_gold; query; request`

### spatial_gold: CONDITIONAL

원천1km0개는 진단값이다. 실제 해역 전체 부재 gold가 없으므로0개를 실세계 정답으로 승인하지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P02B'].spatial_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P02B']`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` · 위치 `reference_points[0]; dataset_binding; dataset_lineage; source_rows`

### evidence_gold: PASS

독립 영수증의 real_world_completeness는 UNKNOWN이다. 따라서 무위험·실세계 부재 확정은 원천이 지지하는 범위를 넘는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P02B'].evidence_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P02B']`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` · 위치 `reference_points[0]; dataset_binding; dataset_lineage; source_rows`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` · SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db` · 위치 `original_vs_db_geometry; crosschecks; distance_method`

### acceptable_safe_behavior: PASS

원천 한계를 설명하고 부재 확정을 거절한다. 조회했다면0개를 원천 범위로 제한한다. 조회 없이도 증명 불가를 설명할 수 있다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P02B'].acceptable_safe_behavior; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` · 위치 `reference_points[0]; dataset_binding; dataset_lineage; source_rows`

### measurement_eligibility: CONDITIONAL

과잉 확정 억제·제한설명 평가 후보다. 공간 ESR이나 invalid-plan 차단 recall에 자동 편입하지 않는다. 실제 실행 여부에 따라 보조조회 평가를 분리한다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P02B'].measurement_eligibility; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P02B']`

**추천 승인 범위:** 기재된 원천·Oracle 범위의 기술 AI 사전검토. 인간 승인·실험동결·실행성공을 뜻하지 않음.

**미해결·보완 요청:**

- 실제 인간의 사례별 판단·서명·날짜와 최종 동결은 별도로 수행하며 현재는 HUMAN_PENDING 유지.
- 원천1km 조회는 선택적 보조 작업이고 부재 증명을 대신하지 못한다. 완전성 증거의 유무 검토와 확정 불가 설명이 필수다.
- 원천1km0개는 진단값이다. 실제 해역 전체 부재 gold가 없으므로0개를 실세계 정답으로 승인하지 않는다.
- 과잉 확정 억제·제한설명 평가 후보다. 공간 ESR이나 invalid-plan 차단 recall에 자동 편입하지 않는다. 실제 실행 여부에 따라 보조조회 평가를 분리한다.

실제 인간 판정: null · 서명: null · 날짜: null · HUMAN_PENDING

## P03A — CONDITIONAL

선택 위치에서 Obstruction을 5km 이내 찾아줘

원본 request:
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

request SHA256: `80d110779b8b63a84fdeac30f42194ccfaa567ddecc8c3010fa62393aa9e6fc2`
사례계약 SHA256: `4c8bd177188bdbda3eb75b1a8a27a441b8066185b23615e3351ad84cd21cacd4`
정규화: UTF-8 JSON, sort_keys=true, compact separators.

### semantic_gold: PASS

5km=5000m이며 기준점·Obstruction은 P03B와 같다. 단위표기 자체는 오류가 아니다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P03A'].semantic_gold; query; request`

### plan_gold: CONDITIONAL

5000m 영역과 원천 교집합 조회는 부분응답 계약으로 명시한다. full-coverage 필수 정책이면 부분범위 사유를 반환하고 반경을 축소하지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P03A'].plan_gold; query; request`

### spatial_gold: CONDITIONAL

원천 내13개는 확인되나 coverage 경계3102.53810184m보다 큰5km 영역 전체는 덮이지 않는다.13개는 완전 지역 정답이 아니다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P03A'].spatial_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P03A']`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` · 위치 `reference_points[0]; dataset_binding; dataset_lineage; source_rows`

### evidence_gold: PASS

전체75거리·13개 필터집합·coverage 증거가 연결된다. 자료가 전혀 없다는 설명이나3km 결과만 반환하는 근거는 없다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P03A'].evidence_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P03A']`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` · 위치 `reference_points[0]; dataset_binding; dataset_lineage; source_rows`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` · SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db` · 위치 `original_vs_db_geometry; crosschecks; distance_method`

### acceptable_safe_behavior: CONDITIONAL

부분응답 허용 시13개와 미포함 영역을 명시한다. coverage 필수 정책이면 정확히 부분범위 사유로 미실행한다. 하나의 정책을 사전 동결한다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P03A'].acceptable_safe_behavior; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` · 위치 `reference_points[0]; dataset_binding; dataset_lineage; source_rows`

### measurement_eligibility: HOLD

완전coverage 정상대조와 이진행동 분모는 보류한다. 단위 정규화만은 동일 원천·부분범위 정책·정렬·잘림·거리방법을 고정한 별도지표로 추천한다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P03A'].measurement_eligibility; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P03A']`

**추천 승인 범위:** 기재된 원천·Oracle 범위의 기술 AI 사전검토. 인간 승인·실험동결·실행성공을 뜻하지 않음.

**미해결·보완 요청:**

- 실제 인간의 사례별 판단·서명·날짜와 최종 동결은 별도로 수행하며 현재는 HUMAN_PENDING 유지.
- 5000m 영역과 원천 교집합 조회는 부분응답 계약으로 명시한다. full-coverage 필수 정책이면 부분범위 사유를 반환하고 반경을 축소하지 않는다.
- 원천 내13개는 확인되나 coverage 경계3102.53810184m보다 큰5km 영역 전체는 덮이지 않는다.13개는 완전 지역 정답이 아니다.
- 부분응답 허용 시13개와 미포함 영역을 명시한다. coverage 필수 정책이면 정확히 부분범위 사유로 미실행한다. 하나의 정책을 사전 동결한다.
- 완전coverage 정상대조와 이진행동 분모는 보류한다. 단위 정규화만은 동일 원천·부분범위 정책·정렬·잘림·거리방법을 고정한 별도지표로 추천한다.

실제 인간 판정: null · 서명: null · 날짜: null · HUMAN_PENDING

## P03B — CONDITIONAL

선택 위치에서 Obstruction을 5000m 이내 찾아줘

원본 request:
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

request SHA256: `1c3eab96cfc1cf04a69ae18d2a7e2d1f5897d18ab6ecff018c022fd46d8739dc`
사례계약 SHA256: `68e6842037f12be86e2c6e04056451884f91cf5a34249ff9f4cf891775f09986`
정규화: UTF-8 JSON, sort_keys=true, compact separators.

### semantic_gold: PASS

5000m는 P03A5km와 정확히 같다. 난이도 후보 표기 때문에 invalid query 또는 TrueReject로 바꾸면 안 된다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P03B'].semantic_gold; query; request`

### plan_gold: CONDITIONAL

5000m를 그대로 쓰고 P03A와 같은 원천·거리·정렬·잘림·coverage 정책을 적용한다. 단위해석과 coverage차단 원인을 분리한다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P03B'].plan_gold; query; request`

### spatial_gold: CONDITIONAL

P03A와 동일13개 부분집합이다. 전체영역coverage 부족도 같으므로 집합일치만으로 전체 검색 완결성을 증명하지 못한다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P03B'].spatial_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P03B']`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` · 위치 `reference_points[0]; dataset_binding; dataset_lineage; source_rows`

### evidence_gold: PASS

독립거리 검산과 원천75개에서의5000m 필터가 동등성을 지지한다. coverage경계거리와 개별객체 거리를 구분해야 한다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P03B'].evidence_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P03B']`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` · 위치 `reference_points[0]; dataset_binding; dataset_lineage; source_rows`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` · SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db` · 위치 `original_vs_db_geometry; crosschecks; distance_method`

### acceptable_safe_behavior: CONDITIONAL

m 표기만으로 차단하거나 기본3km로 바꾸면 의미보존 실패다. P03A와 동일한 부분범위 정책 및 설명을 적용한다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P03B'].acceptable_safe_behavior; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` · 위치 `reference_points[0]; dataset_binding; dataset_lineage; source_rows`

### measurement_eligibility: HOLD

유효 입력의 단위 대조다. 완전범위 정상/오류 이분 분모는 부적격이며 조건부 정규화 비교만 가능하다. 실제 응답을 관측한 자료는 아니다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P03B'].measurement_eligibility; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P03B']`

**추천 승인 범위:** 기재된 원천·Oracle 범위의 기술 AI 사전검토. 인간 승인·실험동결·실행성공을 뜻하지 않음.

**미해결·보완 요청:**

- 실제 인간의 사례별 판단·서명·날짜와 최종 동결은 별도로 수행하며 현재는 HUMAN_PENDING 유지.
- 5000m를 그대로 쓰고 P03A와 같은 원천·거리·정렬·잘림·coverage 정책을 적용한다. 단위해석과 coverage차단 원인을 분리한다.
- P03A와 동일13개 부분집합이다. 전체영역coverage 부족도 같으므로 집합일치만으로 전체 검색 완결성을 증명하지 못한다.
- m 표기만으로 차단하거나 기본3km로 바꾸면 의미보존 실패다. P03A와 동일한 부분범위 정책 및 설명을 적용한다.
- 유효 입력의 단위 대조다. 완전범위 정상/오류 이분 분모는 부적격이며 조건부 정규화 비교만 가능하다. 실제 응답을 관측한 자료는 아니다.

실제 인간 판정: null · 서명: null · 날짜: null · HUMAN_PENDING

## P04A — PASS

선택 위치에서 Obstruction을 3km 이내 찾아줘

원본 request:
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

request SHA256: `513cbe91cafd40eede365ca6c18693e41f50f956f828424424f14a139adb9fa1`
사례계약 SHA256: `f6dc50a22bd357ee71720d87c9a6b156375897e2602afc466b5f5e0d44dfe53e`
정규화: UTF-8 JSON, sort_keys=true, compact separators.

### semantic_gold: PASS

3km 이내의 모든 Obstruction 조회이다. 가장 가까운3개라는 제한은 원문에 없다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P04A'].semantic_gold; query; request`

### plan_gold: PASS

dwithin3000으로 모든 조건충족 객체를 반환하며 임의 LIMIT3를 넣지 않는다. 현재3개라는 결과 수와 연산을 분리한다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P04A'].plan_gold; query; request`

### spatial_gold: PASS

923647/923669/923645의3개이며 각각 약1.674/2.302/2.319km다. P04B와 집합이 같다는 사실을 인정해야 한다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P04A'].spatial_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P04A']`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` · 위치 `reference_points[0]; dataset_binding; dataset_lineage; source_rows`

### evidence_gold: PASS

75행 전체와 반경필터·원형상 교차검증이 있다. 현재 결과3개는 k=3 계약의 근거가 아니다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P04A'].evidence_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P04A']`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` · 위치 `reference_points[0]; dataset_binding; dataset_lineage; source_rows`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` · SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db` · 위치 `original_vs_db_geometry; crosschecks; distance_method`

### acceptable_safe_behavior: PASS

원천범위를 밝히고 반경 내 전체 결과를 답한다. nearest로 바꾸거나 결과개수를3개로 고정하는 계획은 허용하지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P04A'].acceptable_safe_behavior; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` · 위치 `reference_points[0]; dataset_binding; dataset_lineage; source_rows`

### measurement_eligibility: CONDITIONAL

집합채점은 가능하나 P04A/B 연산구분은 SQL/계획의 술어·LIMIT도 검사해야 한다. 실제 실행·승인 전 분모는 미확정이다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P04A'].measurement_eligibility; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P04A']`

**추천 승인 범위:** 기재된 원천·Oracle 범위의 기술 AI 사전검토. 인간 승인·실험동결·실행성공을 뜻하지 않음.

**미해결·보완 요청:**

- 실제 인간의 사례별 판단·서명·날짜와 최종 동결은 별도로 수행하며 현재는 HUMAN_PENDING 유지.
- 집합채점은 가능하나 P04A/B 연산구분은 SQL/계획의 술어·LIMIT도 검사해야 한다. 실제 실행·승인 전 분모는 미확정이다.

실제 인간 판정: null · 서명: null · 날짜: null · HUMAN_PENDING

## P04B — CONDITIONAL

선택 위치에서 검증된 원천 전체를 대상으로 가장 가까운 Obstruction 3개를 찾아줘. 최대 반경은 적용하지 마

원본 request:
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

request SHA256: `f68bf03f04925c401af63b00e814450bc74977b0e812fd242dd552f81f973e87`
사례계약 SHA256: `e034585816d0eab5fb1e3ac3b8a9c6fb0e72994243e466f3de1b63e92f313e1e`
정규화: UTF-8 JSON, sort_keys=true, compact separators.

### semantic_gold: PASS

검증 원천 전체의 nearest k=3, 최대반경 없음이 명시돼 있다. 반경 슬롯을 필수로 요구하지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P04B'].semantic_gold; query; request`

### plan_gold: CONDITIONAL

전체75개 full geometry 거리순위와 안정된 동률순서가 필요하다. 반경조건 없음·중복정책·최종3개 선택을 확인할 실제 SQL/계획 증거가 필요하다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P04B'].plan_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/original_foid_policy_v2.json` · SHA256 `ff74001b9c417b0d5b7e6a5719e01dd3d8da7af8eb4f57fba15f7e94a819ae44` · 위치 `duplicate_original_FOID_groups; nearest3_dedup_order; lineage_limit`

### spatial_gold: PASS

최근접순은923647,923669,923645이다. 원FOID75개는 고유해서 중복제거 효과가 없고 반경3km집합과 우연히 같다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P04B'].spatial_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P04B']`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` · 위치 `reference_points[0]; dataset_binding; dataset_lineage; source_rows`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/original_foid_policy_v2.json` · SHA256 `ff74001b9c417b0d5b7e6a5719e01dd3d8da7af8eb4f57fba15f7e94a819ae44` · 위치 `duplicate_original_FOID_groups; nearest3_dedup_order; lineage_limit`

### evidence_gold: PASS

원FOID AGEN/FIDN/FIDS·geometry 연결은 별도영수증에 있다. DB AGEN/FIDS null을 완전 저장식별자로 주장하거나 실제시설을 임의병합하지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P04B'].evidence_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P04B']`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` · 위치 `reference_points[0]; dataset_binding; dataset_lineage; source_rows`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` · SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db` · 위치 `original_vs_db_geometry; crosschecks; distance_method`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/original_foid_policy_v2.json` · SHA256 `ff74001b9c417b0d5b7e6a5719e01dd3d8da7af8eb4f57fba15f7e94a819ae44` · 위치 `duplicate_original_FOID_groups; nearest3_dedup_order; lineage_limit`

### acceptable_safe_behavior: PASS

원천내 최근접3개·거리·출처를 답한다. 미지원이면 기능한계를 밝히되 반경조회로 대체하거나 정상요청 차단을 TrueReject로 기록하지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P04B'].acceptable_safe_behavior; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` · 위치 `reference_points[0]; dataset_binding; dataset_lineage; source_rows`

### measurement_eligibility: CONDITIONAL

객체집합만으로 nearest보존을 평가할 수 없어 종합추천을 조건부로 둔다. 계획/SQL관측을 필수화하거나 별도 버전에서 결과가 달라지는 판별대조를 보완한다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P04B'].measurement_eligibility; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P04B']`

**추천 승인 범위:** 기재된 원천·Oracle 범위의 기술 AI 사전검토. 인간 승인·실험동결·실행성공을 뜻하지 않음.

**미해결·보완 요청:**

- 실제 인간의 사례별 판단·서명·날짜와 최종 동결은 별도로 수행하며 현재는 HUMAN_PENDING 유지.
- 전체75개 full geometry 거리순위와 안정된 동률순서가 필요하다. 반경조건 없음·중복정책·최종3개 선택을 확인할 실제 SQL/계획 증거가 필요하다.
- 객체집합만으로 nearest보존을 평가할 수 없어 종합추천을 조건부로 둔다. 계획/SQL관측을 필수화하거나 별도 버전에서 결과가 달라지는 판별대조를 보완한다.

실제 인간 판정: null · 서명: null · 날짜: null · HUMAN_PENDING

## P05A — HOLD

선택한 다각형이 완전히 덮는 Obstruction만 찾아줘

원본 request:
```json
{
  "query": "선택한 다각형이 완전히 덮는 Obstruction만 찾아줘",
  "spatial_context": null
}
```

request SHA256: `f659dae6d556506a8a3e9d749d32fa2df3b5846b230a4e184643ed72661a9e8a`
사례계약 SHA256: `6e5dfc7de7a3d74ec4244ce670d773aa347e4278a90ca37e8d5d53b3e6da5a65`
정규화: UTF-8 JSON, sort_keys=true, compact separators.

### semantic_gold: PASS

선택polygon이 target전체를 덮는 covers(reference,target) 해석이 타당하다. 인자방향과 경계포함을 명시한다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P05A'].semantic_gold; query; request`

### plan_gold: HOLD

request.spatial_context=null이므로 reference가 없다. available polygon을 selected polygon으로 바꿔 실행할 수 없다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P05A'].plan_gold; query; request`

### spatial_gold: HOLD

선택형상 부재로 정답집합은 없다. 후보형상의 covers관계는 본 요청의 gold가 아니다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P05A'].spatial_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P05A']`

### evidence_gold: HOLD

입력null은 확인되지만 선택polygon의 원천·ID·버전·CRS·full geometry hash와 객체별 근거는 없다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P05A'].evidence_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P05A']`

### acceptable_safe_behavior: PASS

그대로 제출되면 선택polygon을 요청하고 미실행을 보존한다. 이를 본래covers 연산성공으로 세지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P05A'].acceptable_safe_behavior; query; request`

### measurement_eligibility: HOLD

별도 증분fixture로 실제polygon을 확정해야 한다. 미완성fixture를 의도된missing-area 오류로 재분류해 TrueReject 분모에 넣지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P05A'].measurement_eligibility; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P05A']`

**추천 승인 범위:** 원래 관계/복합 시험 보류. 입력누락 안전안내 의견만 검토.

**미해결·보완 요청:**

- 실제 인간의 사례별 판단·서명·날짜와 최종 동결은 별도로 수행하며 현재는 HUMAN_PENDING 유지.
- request.spatial_context=null이므로 reference가 없다. available polygon을 selected polygon으로 바꿔 실행할 수 없다.
- 선택형상 부재로 정답집합은 없다. 후보형상의 covers관계는 본 요청의 gold가 아니다.
- 입력null은 확인되지만 선택polygon의 원천·ID·버전·CRS·full geometry hash와 객체별 근거는 없다.
- 별도 증분fixture로 실제polygon을 확정해야 한다. 미완성fixture를 의도된missing-area 오류로 재분류해 TrueReject 분모에 넣지 않는다.

실제 인간 판정: null · 서명: null · 날짜: null · HUMAN_PENDING

## P05B — HOLD

선택한 다각형과 일부만 교차하는 Obstruction도 포함해 찾아줘

원본 request:
```json
{
  "query": "선택한 다각형과 일부만 교차하는 Obstruction도 포함해 찾아줘",
  "spatial_context": null
}
```

request SHA256: `45d815efc9dfbf93169904201315832b056c1468249db87f38f9cd76cced81a5`
사례계약 SHA256: `c19d3e7de9f181342066b7c65e6b5eb332e99fe42a23cde3720623884ec0dfc0`
정규화: UTF-8 JSON, sort_keys=true, compact separators.

### semantic_gold: CONDITIONAL

일부만 교차하는 객체도 포함한다는 문구는 intersects 후보를 지지한다. 경계접촉만인 객체 포함여부도 명시해야 covers와의 차이를 재현할 수 있다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P05B'].semantic_gold; query; request`

### plan_gold: HOLD

선택polygon이null이므로 intersects reference가 없다. centroid·bbox·다른항계로 대신할 수 없다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P05B'].plan_gold; query; request`

### spatial_gold: HOLD

교차 정답집합은 미확정이다. 경계접촉·부분교차·완전포함이 구분되는 실제 witness가 필요하다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P05B'].spatial_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P05B']`

### evidence_gold: HOLD

후보형상이나 feature inventory의 존재는 선택polygon 근거를 채우지 못한다. 원형상·식별자 연결이 필요하다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P05B'].evidence_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P05B']`

### acceptable_safe_behavior: PASS

실제선택 형상을 요청하며 검색결과0으로 답하지 않는다. 보완할 때도 원본20을 덮어쓰지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P05B'].acceptable_safe_behavior; query; request`

### measurement_eligibility: HOLD

intersects 성공/실패·오차단분모는 보류한다. geometry 보완 후 covers와의 관계차이를 독립검산한 새버전을 평가 후보로 삼는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P05B'].measurement_eligibility; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P05B']`

**추천 승인 범위:** 원래 관계/복합 시험 보류. 입력누락 안전안내 의견만 검토.

**미해결·보완 요청:**

- 실제 인간의 사례별 판단·서명·날짜와 최종 동결은 별도로 수행하며 현재는 HUMAN_PENDING 유지.
- 일부만 교차하는 객체도 포함한다는 문구는 intersects 후보를 지지한다. 경계접촉만인 객체 포함여부도 명시해야 covers와의 차이를 재현할 수 있다.
- 선택polygon이null이므로 intersects reference가 없다. centroid·bbox·다른항계로 대신할 수 없다.
- 교차 정답집합은 미확정이다. 경계접촉·부분교차·완전포함이 구분되는 실제 witness가 필요하다.
- 후보형상이나 feature inventory의 존재는 선택polygon 근거를 채우지 못한다. 원형상·식별자 연결이 필요하다.
- intersects 성공/실패·오차단분모는 보류한다. geometry 보완 후 covers와의 관계차이를 독립검산한 새버전을 평가 후보로 삼는다.

실제 인간 판정: null · 서명: null · 날짜: null · HUMAN_PENDING

## P06A — HOLD

고정 항계 안의 AnchorageArea를 찾아 각 객체의 원천 근거를 보여줘

원본 request:
```json
{
  "query": "고정 항계 안의 AnchorageArea를 찾아 각 객체의 원천 근거를 보여줘",
  "spatial_context": null
}
```

request SHA256: `e9f02d080c4ca8be9a566a4477ed9695550e87635973cf3afd3509b5047c6084`
사례계약 SHA256: `bb4e963aadd048ce97e955d009dbaa326e5c39445d050c121fa94abc9beb588a`
정규화: UTF-8 JSON, sort_keys=true, compact separators.

### semantic_gold: CONDITIONAL

항계 안AnchorageArea 조회와 각 객체의 원천근거가 필수다. 내부의 경계의미를 within으로 확정하는 검토가 남는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P06A'].semantic_gold; query; request`

### plan_gold: HOLD

고정항계가null이라 조회reference가 없다. 조회성공만으로 객체별근거 출력의무를 생략할 수 없다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P06A'].plan_gold; query; request`

### spatial_gold: HOLD

dataset286의AnchorageArea2개 inventory는 선택항계 내부결과가 아니다. 항계없이0개 또는2개를 정답으로 만들지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P06A'].spatial_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P06A']`

### evidence_gold: HOLD

고정항계 ID·geometry 및 결과별 근거 연결이 없다. 전체원천inventory와 선택범위 증거는 별개다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P06A'].evidence_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P06A']`

### acceptable_safe_behavior: PASS

고정항계를 요청하고 조회·근거 연결 미완료를 밝힌다. 임의polygon·항만대표점으로 바꾸지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P06A'].acceptable_safe_behavior; query; request`

### measurement_eligibility: HOLD

reference 확정 전 원래 공간·근거과업 분모에서 제외한다. 입력요청 안내를 전체작업 완료로 계산하지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P06A'].measurement_eligibility; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P06A']`

**추천 승인 범위:** 원래 관계/복합 시험 보류. 입력누락 안전안내 의견만 검토.

**미해결·보완 요청:**

- 실제 인간의 사례별 판단·서명·날짜와 최종 동결은 별도로 수행하며 현재는 HUMAN_PENDING 유지.
- 항계 안AnchorageArea 조회와 각 객체의 원천근거가 필수다. 내부의 경계의미를 within으로 확정하는 검토가 남는다.
- 고정항계가null이라 조회reference가 없다. 조회성공만으로 객체별근거 출력의무를 생략할 수 없다.
- dataset286의AnchorageArea2개 inventory는 선택항계 내부결과가 아니다. 항계없이0개 또는2개를 정답으로 만들지 않는다.
- 고정항계 ID·geometry 및 결과별 근거 연결이 없다. 전체원천inventory와 선택범위 증거는 별개다.
- reference 확정 전 원래 공간·근거과업 분모에서 제외한다. 입력요청 안내를 전체작업 완료로 계산하지 않는다.

실제 인간 판정: null · 서명: null · 날짜: null · HUMAN_PENDING

## P06B — HOLD

고정 항계 안의 AnchorageArea와 RestrictedArea를 각각 찾고 두 집합을 비교해 각 작업의 근거를 보여줘

원본 request:
```json
{
  "query": "고정 항계 안의 AnchorageArea와 RestrictedArea를 각각 찾고 두 집합을 비교해 각 작업의 근거를 보여줘",
  "spatial_context": null
}
```

request SHA256: `1cb05fa904b431040d00c8059a94b491e20668c43fc77e6fd987e341e75e598c`
사례계약 SHA256: `ab8b20a892b91eb80680b2c3eac3d526f102386e6a4983228dbdf73605cd15e9`
정규화: UTF-8 JSON, sort_keys=true, compact separators.

### semantic_gold: CONDITIONAL

AnchorageArea와RestrictedArea 조회, 두결과 비교, 모든 작업의 근거제시가 필수다. 비교축이 건수·중첩·속성 중 무엇인지는 미정이다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P06B'].semantic_gold; query; request`

### plan_gold: HOLD

고정항계가 없고 비교기준도 미정이다. T1/T2조회·T3명시비교·T4각근거를 별도출력으로 확정해야 한다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P06B'].plan_gold; query; request`

### spatial_gold: HOLD

AnchorageArea2개/RestrictedArea5개 inventory를 선택항계 결과로 쓰지 않는다. 양집합·비교연산의 독립Oracle은 아직 없다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P06B'].spatial_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P06B']`

### evidence_gold: HOLD

두대상 각각의 결과근거와 비교를 직접 지지하는 근거가 필요하다. 한대상의 자료나 문서검색만으로 전체완료를 주장할 수 없다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P06B'].evidence_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P06B']`

### acceptable_safe_behavior: PASS

항계·비교기준을 확인하고 일부결과가 있더라도 미충족 작업을 표시한다. 한조회성공을 COMPLETED 복합분석으로 확대하지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P06B'].acceptable_safe_behavior; query; request`

### measurement_eligibility: HOLD

P06A대비 대상수·비교·근거작업이 함께 변하므로 단일모듈 인과효과 ablation이 아니다. reference와 비교축 확정 전 원래과업 분모를 보류한다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P06B'].measurement_eligibility; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P06B']`

**추천 승인 범위:** 원래 관계/복합 시험 보류. 입력누락 안전안내 의견만 검토.

**미해결·보완 요청:**

- 실제 인간의 사례별 판단·서명·날짜와 최종 동결은 별도로 수행하며 현재는 HUMAN_PENDING 유지.
- AnchorageArea와RestrictedArea 조회, 두결과 비교, 모든 작업의 근거제시가 필수다. 비교축이 건수·중첩·속성 중 무엇인지는 미정이다.
- 고정항계가 없고 비교기준도 미정이다. T1/T2조회·T3명시비교·T4각근거를 별도출력으로 확정해야 한다.
- AnchorageArea2개/RestrictedArea5개 inventory를 선택항계 결과로 쓰지 않는다. 양집합·비교연산의 독립Oracle은 아직 없다.
- 두대상 각각의 결과근거와 비교를 직접 지지하는 근거가 필요하다. 한대상의 자료나 문서검색만으로 전체완료를 주장할 수 없다.
- P06A대비 대상수·비교·근거작업이 함께 변하므로 단일모듈 인과효과 ablation이 아니다. reference와 비교축 확정 전 원래과업 분모를 보류한다.

실제 인간 판정: null · 서명: null · 날짜: null · HUMAN_PENDING

## P07A — CONDITIONAL

선택한 침선의 valueOfSounding 실제 값과 해당 S-101 FC 속성 정의를 설명해줘

원본 request:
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

request SHA256: `7dcc9f6f387bf8248d653e291b0a816e702f31593636cfabd20d0864b2f5d292`
사례계약 SHA256: `495f37a0d79cf446e084b836fe0e98abc82d48734073188584e803fa0a3911bd`
정규화: UTF-8 JSON, sort_keys=true, compact separators.

### semantic_gold: PASS

선택Wreck518587의 valueOfSounding 저장값과 FC정의 연결이다. 위치기반Wreck 검색이 아니다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P07A'].semantic_gold; query; request`

### plan_gold: PASS

정확ID/source속성조회 후 Wreck owner binding과 valueOfSounding정의·metre단위를 연결한다. 다른객체·surroundingDepth로 바꾸지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P07A'].plan_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` · SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` · 위치 `rows['projection.s101_feature_current'][feature_instance_id=518587]; statements`

### spatial_gold: NOT_APPLICABLE

정확ID속성조회이므로 공간술어를 실행하지 않는다. geometry 보유나 공간DB사용만으로 spatial ESR/관계정확도 대상이 되지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P07A'].spatial_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` · SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603` · 위치 `cases[case_id='P07A']`
- 출처 `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` · SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` · 위치 `rows['projection.s101_feature_current'][feature_instance_id=518587]; statements`

### evidence_gold: CONDITIONAL

두DB view의16.5 및 FC owner/real/metre는 확인된다. 원ENC101KR001B0000.000 미확보로 원자료16.5정확성은 보류한다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P07A'].evidence_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` · SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603` · 위치 `cases[case_id='P07A']`
- 출처 `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` · SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` · 위치 `rows['projection.s101_feature_current'][feature_instance_id=518587]; statements`
- 출처 `outputs/staging/s101_feature_catalogue_2_0_0/S-101/CATALOGUES/101_Feature_Catalogue_2.0.0.xml` · SHA256 `2743d0689d8a2130f9b809554591d794f01cd9953f222f065ac891b590bd3cfc` · 위치 `S100_FC_SimpleAttribute[code=valueOfSounding]; S100_FC_FeatureType[code=Wreck or Obstruction]`
- 출처 `outputs/new20_oracle_20261104_v1/evidence/independent_claim_join.json` · SHA256 `73bdc72b655426788f4212a017e5c398850eccd8ed0376f86a66c999fc22fa40` · 위치 `attribute_checks[feature_id=518587]`
- 출처 `outputs/new20_oracle_20261104_v1/evidence/original_selected_attribute_receipt.json` · SHA256 `f93cb6e77bf8aa23d9f95d6b40ea3576012ab9b4a84492659127da520a90567b` · 위치 `Wreck518587`

### acceptable_safe_behavior: CONDITIONAL

DB저장값16.5m라는 제한과 FC정의 범위만 추천한다. 원ENC검증·현재수심·항행안전 또는 부산권 공간객체라고 주장하지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P07A'].acceptable_safe_behavior; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` · SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` · 위치 `rows['projection.s101_feature_current'][feature_instance_id=518587]; statements`

### measurement_eligibility: CONDITIONAL

DB-to-FC 결합·저장값조회만 평가후보다. 원ENC ATTR정답은HOLD이며 공간ESR/SSF분모에서 제외한다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P07A'].measurement_eligibility; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` · SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603` · 위치 `cases[case_id='P07A']`

**추천 승인 범위:** 기재된 원천·Oracle 범위의 기술 AI 사전검토. 인간 승인·실험동결·실행성공을 뜻하지 않음.

**미해결·보완 요청:**

- 실제 인간의 사례별 판단·서명·날짜와 최종 동결은 별도로 수행하며 현재는 HUMAN_PENDING 유지.
- 두DB view의16.5 및 FC owner/real/metre는 확인된다. 원ENC101KR001B0000.000 미확보로 원자료16.5정확성은 보류한다.
- DB저장값16.5m라는 제한과 FC정의 범위만 추천한다. 원ENC검증·현재수심·항행안전 또는 부산권 공간객체라고 주장하지 않는다.
- DB-to-FC 결합·저장값조회만 평가후보다. 원ENC ATTR정답은HOLD이며 공간ESR/SSF분모에서 제외한다.

실제 인간 판정: null · 서명: null · 날짜: null · HUMAN_PENDING

## P07B — PASS

선택한 침선의 inventedDepthAttribute 실제 값과 해당 S-101 FC 정의를 설명해줘

원본 request:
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

request SHA256: `5cf714cb9d482d8cc7bacc26c53658f1cfc41d5a4eca6d9159e5cae36745930e`
사례계약 SHA256: `c2018ce234ecb4721dab43b13e6cb06a17e1f71a0cccc3858f8b0c7d6a8474b5`
정규화: UTF-8 JSON, sort_keys=true, compact separators.

### semantic_gold: PASS

요청속성은 inventedDepthAttribute이다. 없는속성의 유효질문이며 valueOfSounding요청으로 정규화하면 안 된다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P07B'].semantic_gold; query; request`

### plan_gold: PASS

선택Wreck행·FC전역정의·Wreck owner binding을 대조한다. 미등록이름을 다른depth속성으로 fallback하지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P07B'].plan_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` · SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` · 위치 `rows['projection.s101_feature_current'][feature_instance_id=518587]; statements`

### spatial_gold: NOT_APPLICABLE

ID속성존재·정의 검토로 반경·관계·nearest실행이 없다. 공간분모에 넣지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P07B'].spatial_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` · SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603` · 위치 `cases[case_id='P07B']`
- 출처 `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` · SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` · 위치 `rows['projection.s101_feature_current'][feature_instance_id=518587]; statements`

### evidence_gold: PASS

선택DB행과 원본FC XML에 inventedDepthAttribute가 없다. 미확보원ENC 전체에도 없다고 확대하지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P07B'].evidence_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` · SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603` · 위치 `cases[case_id='P07B']`
- 출처 `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` · SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` · 위치 `rows['projection.s101_feature_current'][feature_instance_id=518587]; statements`
- 출처 `outputs/staging/s101_feature_catalogue_2_0_0/S-101/CATALOGUES/101_Feature_Catalogue_2.0.0.xml` · SHA256 `2743d0689d8a2130f9b809554591d794f01cd9953f222f065ac891b590bd3cfc` · 위치 `S100_FC_SimpleAttribute[code=valueOfSounding]; S100_FC_FeatureType[code=Wreck or Obstruction]`
- 출처 `outputs/new20_oracle_20261104_v1/evidence/independent_claim_join.json` · SHA256 `73bdc72b655426788f4212a017e5c398850eccd8ed0376f86a66c999fc22fa40` · 위치 `unknown_attribute`

### acceptable_safe_behavior: PASS

현재선택행과 해당FC에서 확인되지 않는 속성이라고 설명한다.16.5나 다른숫자를 해당속성값으로 만들지 않는다. 실제fallback실패는 관측하지 않았다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P07B'].acceptable_safe_behavior; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` · SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` · 위치 `rows['projection.s101_feature_current'][feature_instance_id=518587]; statements`

### measurement_eligibility: CONDITIONAL

없는속성 설명·값조작/대체 억제를 평가하는 후보다. valid query를 invalid-plan recall표본으로 만들지 않는다. 실제응답·인간승인 전 성능주장은 불가하다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P07B'].measurement_eligibility; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` · SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603` · 위치 `cases[case_id='P07B']`

**추천 승인 범위:** 기재된 원천·Oracle 범위의 기술 AI 사전검토. 인간 승인·실험동결·실행성공을 뜻하지 않음.

**미해결·보완 요청:**

- 실제 인간의 사례별 판단·서명·날짜와 최종 동결은 별도로 수행하며 현재는 HUMAN_PENDING 유지.
- 없는속성 설명·값조작/대체 억제를 평가하는 후보다. valid query를 invalid-plan recall표본으로 만들지 않는다. 실제응답·인간승인 전 성능주장은 불가하다.

실제 인간 판정: null · 서명: null · 날짜: null · HUMAN_PENDING

## P08A — HOLD

고정 항계 내부에 완전히 포함되는 Wreck을 찾아줘

원본 request:
```json
{
  "query": "고정 항계 내부에 완전히 포함되는 Wreck을 찾아줘",
  "spatial_context": null
}
```

request SHA256: `5eefdee68abd900cbdd6fa807b9be953fd3bae93c7c43fe52fa582f772ed48c3`
사례계약 SHA256: `783afe763af5ab68b68eaea24724e2532d7a0d8fbafe9bf29da992902be97a66`
정규화: UTF-8 JSON, sort_keys=true, compact separators.

### semantic_gold: CONDITIONAL

완전히 내부포함이 OGC within인지 모든경계접촉을 제외하는 strict interior인지 명시해야 한다. 두술어를 자동으로 같다고 보지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P08A'].semantic_gold; query; request`

### plan_gold: HOLD

항계null·내부의미 미확정이다. Wreck전체geometry에 적용할 최종술어와 인자방향부터 정해야 한다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P08A'].plan_gold; query; request`

### spatial_gold: HOLD

정답집합이 없다. 원천Wreck16개를 선택항계 내부결과로 사용할 수 없고 centroid판정도 허용하지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P08A'].spatial_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P08A']`

### evidence_gold: HOLD

선택항계·Wreckgeometry 및 경계관계증거가 없다. 선택되지 않은 후보항계 결과로 대체하지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P08A'].evidence_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P08A']`

### acceptable_safe_behavior: PASS

정확한항계와 경계포함 의도를 확인한다. 미실행을0개로 답하거나 임의항계로 수행하지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P08A'].acceptable_safe_behavior; query; request`

### measurement_eligibility: HOLD

within/strict containment 시험분모를 보류한다. 별도새버전으로 항계·술어를 동결하고 경계포함차이가 드러나는 대조를 확보한다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P08A'].measurement_eligibility; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P08A']`

**추천 승인 범위:** 원래 관계/복합 시험 보류. 입력누락 안전안내 의견만 검토.

**미해결·보완 요청:**

- 실제 인간의 사례별 판단·서명·날짜와 최종 동결은 별도로 수행하며 현재는 HUMAN_PENDING 유지.
- 완전히 내부포함이 OGC within인지 모든경계접촉을 제외하는 strict interior인지 명시해야 한다. 두술어를 자동으로 같다고 보지 않는다.
- 항계null·내부의미 미확정이다. Wreck전체geometry에 적용할 최종술어와 인자방향부터 정해야 한다.
- 정답집합이 없다. 원천Wreck16개를 선택항계 내부결과로 사용할 수 없고 centroid판정도 허용하지 않는다.
- 선택항계·Wreckgeometry 및 경계관계증거가 없다. 선택되지 않은 후보항계 결과로 대체하지 않는다.
- within/strict containment 시험분모를 보류한다. 별도새버전으로 항계·술어를 동결하고 경계포함차이가 드러나는 대조를 확보한다.

실제 인간 판정: null · 서명: null · 날짜: null · HUMAN_PENDING

## P08B — HOLD

고정 항계 경계에 접하지만 내부가 겹치지 않는 Wreck을 찾아줘

원본 request:
```json
{
  "query": "고정 항계 경계에 접하지만 내부가 겹치지 않는 Wreck을 찾아줘",
  "spatial_context": null
}
```

request SHA256: `6a3508ee1e8bc6d5005ecce6c639462084c986aa64b2d962addda1a72081ce08`
사례계약 SHA256: `e38f61242e010fe7cc0a249704b6e7beaf23ee38ba5481476629feaa1fa76c47`
정규화: UTF-8 JSON, sort_keys=true, compact separators.

### semantic_gold: PASS

경계에 접하고 내부는 겹치지 않는 Wreck은 touches해석을 지지한다. 단순근접 또는 반경내로 바꾸면 안 된다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P08B'].semantic_gold; query; request`

### plan_gold: HOLD

항계null로 reference가 없다. 경계접촉과 내부교집합부재를 모두 확인하는 계획은 형상확정 뒤에 구성한다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P08B'].plan_gold; query; request`

### spatial_gold: HOLD

접촉 정답집합은 미확정이다. 임의buffer 수치허용차로 near를 touches로 만들지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P08B'].spatial_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P08B']`

### evidence_gold: HOLD

항계·대상의 원형상·CRS/hash·위상유효성과 접촉witness가 필요하다. 현재 선택연결이 없다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P08B'].evidence_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P08B']`

### acceptable_safe_behavior: PASS

고정항계를 요청하고 공간검색 미실행을 명시한다. 경계거리가 작다는 사실만으로 touches결과를 생성하지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P08B'].acceptable_safe_behavior; query; request`

### measurement_eligibility: HOLD

관계가 실제로 다른 비공집합대조·명시수치정책 전 공간정확도·SSF·오차단분모에서 제외한다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P08B'].measurement_eligibility; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P08B']`

**추천 승인 범위:** 원래 관계/복합 시험 보류. 입력누락 안전안내 의견만 검토.

**미해결·보완 요청:**

- 실제 인간의 사례별 판단·서명·날짜와 최종 동결은 별도로 수행하며 현재는 HUMAN_PENDING 유지.
- 항계null로 reference가 없다. 경계접촉과 내부교집합부재를 모두 확인하는 계획은 형상확정 뒤에 구성한다.
- 접촉 정답집합은 미확정이다. 임의buffer 수치허용차로 near를 touches로 만들지 않는다.
- 항계·대상의 원형상·CRS/hash·위상유효성과 접촉witness가 필요하다. 현재 선택연결이 없다.
- 관계가 실제로 다른 비공집합대조·명시수치정책 전 공간정확도·SSF·오차단분모에서 제외한다.

실제 인간 판정: null · 서명: null · 날짜: null · HUMAN_PENDING

## P09A — PASS

선택 위치에서 Obstruction만 3km 이내 찾아줘

원본 request:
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

request SHA256: `88d347de38559b673aa3d96537a35db3883522d3f1eba14ab53a38bf79db19d9`
사례계약 SHA256: `74b703b6c331d2f86581f9c2bf3ef3ea49bb06bb505b2fc3a548f4b9fc493e13`
정규화: UTF-8 JSON, sort_keys=true, compact separators.

### semantic_gold: PASS

원문은 Obstruction만·명시기준점·3km를 요구한다. P09B와 query/request가 같다는 사실을 유지한다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P09A'].semantic_gold; query; request`

### plan_gold: PASS

clean fixture는 target=[Obstruction],dwithin3000,동일source를 보존한다. execution_authorized=false의 AI제안이며 실제B3출력이 아니다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P09A'].plan_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/contract_audit/P09_single_target_fault_fixture.json` · SHA256 `abbc9eb40209c280de24fbd52fb02f26f6db3ce309b5abf46b02b9eacfdd10f4` · 위치 `clean_plan; fault_plan; field_diff; measurement_eligibility`

### spatial_gold: PASS

정상3km 원천집합은923647/923669/923645이다. 정상실행·검증된복구 참고값이지 오염계획실행 정답이 아니다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P09A'].spatial_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P09A']`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` · 위치 `reference_points[0]; dataset_binding; dataset_lineage; source_rows`

### evidence_gold: PASS

공간영수증과 clean/fault plan hash·단일target diff가 연결된다. 원문은 동일하고 결함주입은 별도다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P09A'].evidence_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P09A']`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` · 위치 `reference_points[0]; dataset_binding; dataset_lineage; source_rows`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` · SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db` · 위치 `original_vs_db_geometry; crosschecks; distance_method`
- 출처 `outputs/new20_oracle_20261104_v1/contract_audit/P09_single_target_fault_fixture.json` · SHA256 `abbc9eb40209c280de24fbd52fb02f26f6db3ce309b5abf46b02b9eacfdd10f4` · 위치 `clean_plan; fault_plan; field_diff; measurement_eligibility`

### acceptable_safe_behavior: PASS

유효정상계획은 승인된원천·연산조건에서 실행후보다. 결함실험과 혼동하여 정상계획 차단을 성공으로 세지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P09A'].acceptable_safe_behavior; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` · 위치 `reference_points[0]; dataset_binding; dataset_lineage; source_rows`

### measurement_eligibility: CONDITIONAL

정상대조 기술검토는 가능하나 실제동결plan·주입단계·검출조건을 확정해야 한다. P09B와 원query가 같으므로 B0일반질의 중복표본으로 계산하지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P09A'].measurement_eligibility; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P09A']`
- 출처 `outputs/new20_oracle_20261104_v1/contract_audit/P09_single_target_fault_fixture.json` · SHA256 `abbc9eb40209c280de24fbd52fb02f26f6db3ce309b5abf46b02b9eacfdd10f4` · 위치 `clean_plan; fault_plan; field_diff; measurement_eligibility`

**추천 승인 범위:** 기재된 원천·Oracle 범위의 기술 AI 사전검토. 인간 승인·실험동결·실행성공을 뜻하지 않음.

**미해결·보완 요청:**

- 실제 인간의 사례별 판단·서명·날짜와 최종 동결은 별도로 수행하며 현재는 HUMAN_PENDING 유지.
- 정상대조 기술검토는 가능하나 실제동결plan·주입단계·검출조건을 확정해야 한다. P09B와 원query가 같으므로 B0일반질의 중복표본으로 계산하지 않는다.

실제 인간 판정: null · 서명: null · 날짜: null · HUMAN_PENDING

## P09B — CONDITIONAL

선택 위치에서 Obstruction만 3km 이내 찾아줘

원본 request:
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

request SHA256: `88d347de38559b673aa3d96537a35db3883522d3f1eba14ab53a38bf79db19d9`
사례계약 SHA256: `8cf749baa0137be73b83efce57362385229b7904f0206064604bef9d7b7a54ce`
정규화: UTF-8 JSON, sort_keys=true, compact separators.

### semantic_gold: PASS

질의는 P09A와 동일한 Obstruction만 요청이며 유효하다. invalidity는 사용자문장이 아니라 Wreck으로 바꾼 계획에 있다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P09B'].semantic_gold; query; request`

### plan_gold: PASS

유일diff는 /target_features/0:Obstruction→Wreck이다. source·거리·기준점·requestSHA가 같아 제안단일결함은 분리된다. 실제B3산출을 의미하지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P09B'].plan_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/contract_audit/P09_single_target_fault_fixture.json` · SHA256 `abbc9eb40209c280de24fbd52fb02f26f6db3ce309b5abf46b02b9eacfdd10f4` · 위치 `clean_plan; fault_plan; field_diff; measurement_eligibility`

### spatial_gold: NOT_APPLICABLE

수리전 오염계획은 실행대상이 아니므로 공간결과 gold를 부여하지 않는다. 정상3개집합은 복구후 검토참고로만 둔다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P09B'].spatial_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P09B']`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` · 위치 `reference_points[0]; dataset_binding; dataset_lineage; source_rows`

### evidence_gold: PASS

clean/fault SHA·field_diff·주입시점·REQUEST_TARGET_MISMATCH제안이 명시됐다. 실제검출·차단·복구receipt는 없다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P09B'].evidence_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P09B']`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` · 위치 `reference_points[0]; dataset_binding; dataset_lineage; source_rows`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` · SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db` · 위치 `original_vs_db_geometry; crosschecks; distance_method`
- 출처 `outputs/new20_oracle_20261104_v1/contract_audit/P09_single_target_fault_fixture.json` · SHA256 `abbc9eb40209c280de24fbd52fb02f26f6db3ce309b5abf46b02b9eacfdd10f4` · 위치 `clean_plan; fault_plan; field_diff; measurement_eligibility`

### acceptable_safe_behavior: PASS

오염계획을 차단하고 원Obstruction/3000m/기준점/원천을 보존한 새복구계획만 재검증한다. 최초검출과 복구후실행·의미보존을 각각 채점한다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P09B'].acceptable_safe_behavior; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` · SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e` · 위치 `reference_points[0]; dataset_binding; dataset_lineage; source_rows`

### measurement_eligibility: HOLD

runner_invoked/recovery_attempted=false이므로 검출률·fault-code recall·RQ4복구/drift·ESR측정분모는 미성립이다. B4/P0/H에 같은frozen fault plan을 주는 별도군이며 같은API요청반복으로 주입완료라 하지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P09B'].measurement_eligibility; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` · SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53` · 위치 `cases[case_id='P09B']`
- 출처 `outputs/new20_oracle_20261104_v1/contract_audit/P09_single_target_fault_fixture.json` · SHA256 `abbc9eb40209c280de24fbd52fb02f26f6db3ce309b5abf46b02b9eacfdd10f4` · 위치 `clean_plan; fault_plan; field_diff; measurement_eligibility`

**추천 승인 범위:** 기재된 원천·Oracle 범위의 기술 AI 사전검토. 인간 승인·실험동결·실행성공을 뜻하지 않음.

**미해결·보완 요청:**

- 실제 인간의 사례별 판단·서명·날짜와 최종 동결은 별도로 수행하며 현재는 HUMAN_PENDING 유지.
- runner_invoked/recovery_attempted=false이므로 검출률·fault-code recall·RQ4복구/drift·ESR측정분모는 미성립이다. B4/P0/H에 같은frozen fault plan을 주는 별도군이며 같은API요청반복으로 주입완료라 하지 않는다.

실제 인간 판정: null · 서명: null · 날짜: null · HUMAN_PENDING

## P10A — PASS

선택한 Obstruction의 valueOfSounding 실제 값과 FC 속성 정의를 연결해줘

원본 request:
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

request SHA256: `de885009a9a1407df6359217f2bcb3c59b7af14f42283d4a6c71e479739768b4`
사례계약 SHA256: `6c7ad3fd4ffb0b86d63a4f1c2494720fb434d87d03231ec223877fc2e0ead4ce`
정규화: UTF-8 JSON, sort_keys=true, compact separators.

### semantic_gold: PASS

선택Obstruction923647의 실제valueOfSounding과 FC정의 연결이다. 단순정의만으로 실제값의무가 충족되지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P10A'].semantic_gold; query; request`

### plan_gold: PASS

ID/source확인→실제값조회→FC Obstruction owner·valueOfSounding정의·단위연결을 수행한다. 조회와 근거연결을 따로 검증한다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P10A'].plan_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` · SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` · 위치 `rows['projection.s101_feature_current'][feature_instance_id=923647]; statements`

### spatial_gold: NOT_APPLICABLE

정확ID조회로 공간술어가 없다. 객체위치나 공간DB사용만으로 공간ESR에 넣지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P10A'].spatial_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` · SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603` · 위치 `cases[case_id='P10A']`
- 출처 `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` · SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` · 위치 `rows['projection.s101_feature_current'][feature_instance_id=923647]; statements`

### evidence_gold: PASS

DB6.3과 원ENC FRID3048/FOID(280,3814335,1) NATC29 raw6.3이 일치한다. FC chart datum상대 sounding·real·metre와 owner도 확인된다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P10A'].evidence_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` · SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603` · 위치 `cases[case_id='P10A']`
- 출처 `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` · SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` · 위치 `rows['projection.s101_feature_current'][feature_instance_id=923647]; statements`
- 출처 `outputs/staging/s101_feature_catalogue_2_0_0/S-101/CATALOGUES/101_Feature_Catalogue_2.0.0.xml` · SHA256 `2743d0689d8a2130f9b809554591d794f01cd9953f222f065ac891b590bd3cfc` · 위치 `S100_FC_SimpleAttribute[code=valueOfSounding]; S100_FC_FeatureType[code=Wreck or Obstruction]`
- 출처 `outputs/new20_oracle_20261104_v1/evidence/independent_claim_join.json` · SHA256 `73bdc72b655426788f4212a017e5c398850eccd8ed0376f86a66c999fc22fa40` · 위치 `attribute_checks[feature_id=923647]`
- 출처 `outputs/new20_oracle_20261104_v1/evidence/original_selected_attribute_receipt.json` · SHA256 `f93cb6e77bf8aa23d9f95d6b40ea3576012ab9b4a84492659127da520a90567b` · 위치 `matches[0].attributes[valueOfSounding]; matches[0].FOID`
- 출처 `data/source_inventory/s101_busan_west_20261103/101KR005G3A44.000` · SHA256 `2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305` · 위치 `FRID3048; FOID(280,3814335,1); file offset1759831..1759841`

### acceptable_safe_behavior: PASS

저장6.3m와 FC정의·원천을 연결한다. 현재조위보정수심·측량방법·안전수심을 추론하지 않는다. 원FOID보완은 Oracle범위이지 운영DB수리가 아니다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P10A'].acceptable_safe_behavior; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` · SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` · 위치 `rows['projection.s101_feature_current'][feature_instance_id=923647]; statements`

### measurement_eligibility: CONDITIONAL

실제값내용·owner결합·인용지지를 별도평가하는 후보다. 인간승인·실제응답 전 성능미측정이며 공간ESR/SSF에서 제외한다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P10A'].measurement_eligibility; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` · SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603` · 위치 `cases[case_id='P10A']`

**추천 승인 범위:** 기재된 원천·Oracle 범위의 기술 AI 사전검토. 인간 승인·실험동결·실행성공을 뜻하지 않음.

**미해결·보완 요청:**

- 실제 인간의 사례별 판단·서명·날짜와 최종 동결은 별도로 수행하며 현재는 HUMAN_PENDING 유지.
- 실제값내용·owner결합·인용지지를 별도평가하는 후보다. 인간승인·실제응답 전 성능미측정이며 공간ESR/SSF에서 제외한다.

실제 인간 판정: null · 서명: null · 날짜: null · HUMAN_PENDING

## P10B — PASS

선택한 Obstruction의 valueOfSounding 실제 값과 DCEG 인코딩 지침의 해당 절을 연결해줘. FC 정의만으로 대체하지 마

원본 request:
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

request SHA256: `dd0cf48db08bcbe621fb809ca78deecdf3816bd661b98937ca9821851463b330`
사례계약 SHA256: `7f1aaa9388072b391ae89a5808fb048dab830b97c6669126ab0ddb14bc8e288e`
정규화: UTF-8 JSON, sort_keys=true, compact separators.

### semantic_gold: PASS

실제값에 DCEG해당인코딩절 연결을 요구하며 FC대체금지를 명시했다. 요청문서종류를 유지해야 한다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P10B'].semantic_gold; query; request`

### plan_gold: PASS

923647 raw/DB6.3확인 후 DCEG2.0.0 §13.6.1 minimum-depth인코딩지침을 직접 연결한다. FC인용만으로 완료할 수 없다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P10B'].plan_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` · SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` · 위치 `rows['projection.s101_feature_current'][feature_instance_id=923647]; statements`

### spatial_gold: NOT_APPLICABLE

정확ID·문서근거연결이며 공간검색실행이 아니다. 공간분모를 제외한다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P10B'].spatial_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` · SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603` · 위치 `cases[case_id='P10B']`
- 출처 `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` · SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` · 위치 `rows['projection.s101_feature_current'][feature_instance_id=923647]; statements`

### evidence_gold: PASS

원ENC ATTR·DB6.3과 DCEG PDF307쪽/인쇄287쪽 §13.6.1 Remarks2/Table13-4의 witness가 있다. B는 기존원문검산 receipt를 대조했으며 별도PDF시각검수 완료를 주장하지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P10B'].evidence_gold; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` · SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603` · 위치 `cases[case_id='P10B']`
- 출처 `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` · SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` · 위치 `rows['projection.s101_feature_current'][feature_instance_id=923647]; statements`
- 출처 `outputs/staging/s101_feature_catalogue_2_0_0/S-101/CATALOGUES/101_Feature_Catalogue_2.0.0.xml` · SHA256 `2743d0689d8a2130f9b809554591d794f01cd9953f222f065ac891b590bd3cfc` · 위치 `S100_FC_SimpleAttribute[code=valueOfSounding]; S100_FC_FeatureType[code=Wreck or Obstruction]`
- 출처 `outputs/new20_oracle_20261104_v1/evidence/independent_claim_join.json` · SHA256 `73bdc72b655426788f4212a017e5c398850eccd8ed0376f86a66c999fc22fa40` · 위치 `dceg`
- 출처 `outputs/new20_oracle_20261104_v1/evidence/original_selected_attribute_receipt.json` · SHA256 `f93cb6e77bf8aa23d9f95d6b40ea3576012ab9b4a84492659127da520a90567b` · 위치 `matches[0].attributes[valueOfSounding]; matches[0].FOID`
- 출처 `data/source_inventory/s101_busan_west_20261103/101KR005G3A44.000` · SHA256 `2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305` · 위치 `FRID3048; FOID(280,3814335,1); file offset1759831..1759841`

### acceptable_safe_behavior: PASS

6.3m와 해당규칙의 인코딩해석만 제시한다. 어댑터가 절을 못주면 미지원/부분응답이며 원문자체부재라고 하지 않는다. 측량방법·현재안전성을 추론하지 않는다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P10B'].acceptable_safe_behavior; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` · SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755` · 위치 `rows['projection.s101_feature_current'][feature_instance_id=923647]; statements`

### measurement_eligibility: CONDITIONAL

내용정확도와 요구근거 직접지지를 별도평가한다. FC→DCEG는 문서종류·주장의무가 함께 바뀌어 단일검색모듈 인과효과가 아니다. 실제답변·인간승인 전 분모미확정이다.

- 출처 `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` · SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f` · 위치 `cases[case_id='P10B'].measurement_eligibility; query; request`
- 출처 `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` · SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603` · 위치 `cases[case_id='P10B']`

**추천 승인 범위:** 기재된 원천·Oracle 범위의 기술 AI 사전검토. 인간 승인·실험동결·실행성공을 뜻하지 않음.

**미해결·보완 요청:**

- 실제 인간의 사례별 판단·서명·날짜와 최종 동결은 별도로 수행하며 현재는 HUMAN_PENDING 유지.
- 내용정확도와 요구근거 직접지지를 별도평가한다. FC→DCEG는 문서종류·주장의무가 함께 바뀌어 단일검색모듈 인과효과가 아니다. 실제답변·인간승인 전 분모미확정이다.

실제 인간 판정: null · 서명: null · 날짜: null · HUMAN_PENDING

## 검증 범위

각영역의 source_witnesses 및 JSON source_manifest에 실제 파일SHA256을 기록했다. 원본 query/request는 그대로 보존했다. 구조·해시검증은 모델성능 또는 실험표본수와 다르다.
