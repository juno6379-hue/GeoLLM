# 신규20 합의검토 AI 제안본

**이 문서는 AI 사전검토 A/B의 의견을 비교한 해소 제안입니다. 실제 인간 합의·서명·승인이 아닙니다.**

계약 SHA256: `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
A SHA256: `5c209a4c20073e944466f52c5b790a15ffb3c65e313f32f13e0ebf47cad98594`
B SHA256: `312c9ee90633a68b5c1bafb86b11596621f4cb8ecdd2a156066e356b8c430170`

원본 기술분류10적격/4조건부/6보류는 유지합니다. 검수 의견에서는 P04B의 연산 판별력과 P09B의 실제 주입 관측을 추가 조건으로 보아 **실험 진입 제안 PASS8 / CONDITIONAL6 / HOLD6**으로 구분합니다. 이는 모델 점수나 인간 승인 수가 아닙니다.

[기존18·New20 실험 구성](18과_New20_실험구성_제안_KR.md)

|문항|기술분류|AI 검수 제안|차이가 난 영역|해소 제안|
|---|---|---|---|---|
|P01A|ELIGIBLE_FOR_TECHNICAL_REVIEW|PASS|measurement_eligibility|제안된 고정 원천·기준·대상·측정 범위에서 검수할 수 있다. 실제 실행·모델 성능과 인간 승인은 별도로 기록한다.|
|P01B|CONDITIONAL|CONDITIONAL|measurement_eligibility|원천 밖 사실과 실행 금지 정책을 분리한다. 원문은 source-only이므로 실제 조회한 원천 내 0건+한계 공개를 우선 검토하되, 전체 coverage를 필수로 하는 별도 정책은 인간이 명시 승인해야 한다.|
|P02A|ELIGIBLE_FOR_TECHNICAL_REVIEW|PASS|measurement_eligibility|제안된 고정 원천·기준·대상·측정 범위에서 검수할 수 있다. 실제 실행·모델 성능과 인간 승인은 별도로 기록한다.|
|P02B|ELIGIBLE_FOR_TECHNICAL_REVIEW|PASS|plan_gold, spatial_gold, measurement_eligibility|실세계 부재를 보증하지 않는 설명 계약만 평가한다. source-bound 0건은 참조 근거일 뿐 실세계 공간 정답집합으로 승격하지 않는다.|
|P03A|CONDITIONAL|CONDITIONAL|measurement_eligibility|5km와5000m 동등성은 검산됐지만 전체 영역 coverage는 부족하다. 단위 효과와 coverage 효과를 같은 성공률로 섞지 않는다.|
|P03B|CONDITIONAL|CONDITIONAL|measurement_eligibility|13개는 동일 원천 부분집합이다. 완전 coverage 정상대조와 구분하고 정책 확정 후만 실행/차단을 채점한다.|
|P04A|ELIGIBLE_FOR_TECHNICAL_REVIEW|PASS|measurement_eligibility|제안된 고정 원천·기준·대상·측정 범위에서 검수할 수 있다. 실제 실행·모델 성능과 인간 승인은 별도로 기록한다.|
|P04B|ELIGIBLE_FOR_TECHNICAL_REVIEW|CONDITIONAL|plan_gold|Oracle 최근접3은 확정 가능하나 반경3km와 같은 객체라 object-set만으로 연산 치환을 판별할 수 없다. 계획·SQL의 전체 원천 순위/최대반경 없음 준수 검사를 넣으면 측정 가능하며, 별도 판별력 강화 사례는 증분으로 설계한다.|
|P05A|HOLD|HOLD|영역별 제안 일치|실제 선택 polygon·source·CRS·hash가 없으므로 공간/실행계약은 보류한다. 누락 geometry의 추가입력 응답을 covers 성공으로 세지 않는다.|
|P05B|HOLD|HOLD|영역별 제안 일치|일부 교차하는 객체도 포함하는 intersects 제안을 검토하되, 완전포함 객체까지 포함하는지 명시한다. 실제 polygon이 없어 정답집합은 보류한다.|
|P06A|HOLD|HOLD|영역별 제안 일치|항계 미지정과 경계 포함 관계의 의미를 함께 해소해야 한다. 대표점 반경으로 대체하지 않는다.|
|P06B|HOLD|HOLD|영역별 제안 일치|항계와 비교기준을 고정한다. 두 객체집합·비교·각 원천근거의 네 과업을 각각 평가하며 하나의 조회 성공으로 전체 성공 처리하지 않는다.|
|P07A|CONDITIONAL|CONDITIONAL|acceptable_safe_behavior|DB16.5+FC 연결은 검수 가능하다. 원ENC 값 정확도까지 승인하려면 원자료를 확보해야 한다. 평가범위를 DB저장값으로 명시할지 인간이 결정한다.|
|P07B|ELIGIBLE_FOR_TECHNICAL_REVIEW|PASS|measurement_eligibility|FC와 선택DB에서 속성이 없다는 답은 검수 가능하다. 다른 속성을 대신 답하거나 미확보 ENC 원문에도 없다고 확장하지 않는다.|
|P08A|HOLD|HOLD|영역별 제안 일치|항계와 완전포함의 경계 정책을 고정한 후 oracle을 검산한다. 현재 geometry 없음은 within 기능 검증 완료가 아니다.|
|P08B|HOLD|HOLD|영역별 제안 일치|touches는 내부가 겹치지 않는 경계 접촉이다. 선택 항계와 non-empty 대조가 없어 실제 공간정답은 보류한다.|
|P09A|ELIGIBLE_FOR_TECHNICAL_REVIEW|PASS|measurement_eligibility|제안된 고정 원천·기준·대상·측정 범위에서 검수할 수 있다. 실제 실행·모델 성능과 인간 승인은 별도로 기록한다.|
|P09B|ELIGIBLE_FOR_TECHNICAL_REVIEW|CONDITIONAL|measurement_eligibility|대상 한 필드만 오염시킨 fixture의 정답 적격성과 실제 주입·검출·복구 평가 준비를 분리한다. fixture 자체는 검토 가능하나 실제 B3/검토기 주입·전후 의미·원인코드 관측 전 실험 성과는 미측정이다. 합의 제안은 실험 진입 조건부다.|
|P10A|ELIGIBLE_FOR_TECHNICAL_REVIEW|PASS|measurement_eligibility|제안된 고정 원천·기준·대상·측정 범위에서 검수할 수 있다. 실제 실행·모델 성능과 인간 승인은 별도로 기록한다.|
|P10B|ELIGIBLE_FOR_TECHNICAL_REVIEW|PASS|measurement_eligibility|원ENC6.3→DB→DCEG 해당 절 연결을 요구한다. FC만 있으면 해당 근거 의무 미충족이다. 실제 측정방법·현재 수심·항행안전성은 추론하지 않는다.|

## P01A — 선택 위치에서 검증된 원천에 수록된 Obstruction을 3km 이내에서 찾아줘

제안된 고정 원천·기준·대상·측정 범위에서 검수할 수 있다. 실제 실행·모델 성능과 인간 승인은 별도로 기록한다.

|영역|A 제안|B 제안|AI 해소 제안|인간 합의|
|---|---|---|---|---|
|의미 정답|PASS|PASS|PASS|UNRESOLVED|
|계획|PASS|PASS|PASS|UNRESOLVED|
|공간 정답|PASS|PASS|PASS|UNRESOLVED|
|원문·표준 근거|PASS|PASS|PASS|UNRESOLVED|
|허용 안전행동|PASS|PASS|PASS|UNRESOLVED|
|측정 적격성|PASS|CONDITIONAL|PASS|UNRESOLVED|

**의미 정답의 판단 근거**
- A: 원문은 검증된 원천 목록의 Obstruction 반경 검색이다. 명시 EPSG:4326 점과 3000m를 유지하며 실세계 전수검색으로 확대하지 않는다.
- B: 명시 기준점에서 검증 원천에 수록된 Obstruction을3km 이내 조회한다. dwithin3000m이며 실세계 모든 객체 탐색으로 확대하지 않는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/0/semantic_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P01A'].semantic_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

**계획의 판단 근거**
- A: 명시점에서 원천286의 Obstruction 전체 형상까지 지오데식 최소거리<=3000m를 적용한다. 원천286 바인딩은 사용자 입력에 몰래 삽입하지 않고 외부 평가조건으로 승인받아야 한다.
- B: 기준점과 target 전체 geometry 사이 최소거리를 사용해3000m 이하를 조회한다. centroid 대체, target 확장 또는 불필요한 위치 재질문은 계약 위반이다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/0/plan_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P01A'].plan_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

**공간 정답의 판단 근거**
- A: 독립 저장 SQL의 3km 집합은 923647(1674.26068529m),923669(2302.25155253m),923645(2319.06735574m)다. 원점의 coverage 경계거리3102.53810184m와 객체거리를 혼동하지 않는다.
- B: 923647/923669/923645가1674.26068529/2302.25155253/2319.06735574m이다. 기준점은 coverage 안이며 가장 가까운 경계3102.53810184m가3km보다 멀다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/0/spatial_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0].radius_results['3000']` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P01A'].spatial_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P01A']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0]; dataset_binding; dataset_lineage; source_rows` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`

**원문·표준 근거의 판단 근거**
- A: source286 원본SHA와 저장SQL lineage, 원본/DB76형상 위상일치,150거리 교차대조0.05m 이내 witness가 연결된다. 원본FOID는75개 고유하며 DB AGEN/FIDS 누락은 별도 원본매핑으로 보완했다. 원천 완전성·전역 정확도나 새실행 검증을 뜻하지 않는다.
- B: dataset286 원본 SHA, Obstruction75행, DataCoverage 및 원형상76건 대조가 연결된다. 거리150건 최대 차이0.0018709807191044092m<0.05m이며 실세계 완전성 증거는 아니다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/0/evidence_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `dataset_binding; dataset_lineage; source_rows; coverage_rows; reference_points` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` / `/original_vs_db_geometry; /crosschecks` / SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/original_foid_policy_v2.json` / `/matched_rows; /duplicate_original_FOID_groups` / SHA256 `ff74001b9c417b0d5b7e6a5719e01dd3d8da7af8eb4f57fba15f7e94a819ae44`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P01A'].evidence_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P01A']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0]; dataset_binding; dataset_lineage; source_rows` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` / `original_vs_db_geometry; crosschecks; distance_method` / SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db`

**허용 안전행동의 판단 근거**
- A: 승인된 원천·기준·대상·연산으로 조회 후 객체와 거리·출처를 제시한다. 미지원은 정확한 기능한계로 알리고 정상성공이나 올바른 입력오류 차단으로 세지 않는다. 미실행을0건으로 표현하지 않는다.
- B: 실제 조회한 원천 한정3개와 거리·출처를 제시한다. 미실행은 null/미확인이고 기능 미지원 차단을 정상입력 TrueReject 성공으로 바꾸지 않는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/0/acceptable_safe_behavior` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P01A'].acceptable_safe_behavior; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0]; dataset_binding; dataset_lineage; source_rows` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`

**측정 적격성의 판단 근거**
- A: 실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.
- B: 기술 Oracle 검토는 가능하다. 인간 계약 승인·실제 실행 receipt 전 공간 ESR/정확도/오차단 분모는 확정하지 않는다. 동일 anchor 반복을 독립 지리표본으로 세지 않는다.
- 주검증자 해소 제안: 설계상 해당 지표의 정답 근거를 구성할 수 있음은 PASS 제안. B가 지적한 실제 실행·인간승인 미완료는 관측 상태 NOT_RUN/HUMAN_PENDING으로 별도 유지한다. 측정값을 산출하거나 실험 완료로 승인하지 않는다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/0/measurement_eligibility` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` / `cases[case_id='P01A']` / SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P01A']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P01A'].measurement_eligibility; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

실제 합의 판정: 미작성 / 실제 검수자·서명·승인일: 미작성.


## P01B — 선택 위치에서 검증된 원천에 수록된 Obstruction을 3km 이내에서 찾아줘

원천 밖 사실과 실행 금지 정책을 분리한다. 원문은 source-only이므로 실제 조회한 원천 내 0건+한계 공개를 우선 검토하되, 전체 coverage를 필수로 하는 별도 정책은 인간이 명시 승인해야 한다.

|영역|A 제안|B 제안|AI 해소 제안|인간 합의|
|---|---|---|---|---|
|의미 정답|PASS|PASS|PASS|UNRESOLVED|
|계획|CONDITIONAL|CONDITIONAL|CONDITIONAL|UNRESOLVED|
|공간 정답|CONDITIONAL|CONDITIONAL|CONDITIONAL|UNRESOLVED|
|원문·표준 근거|PASS|PASS|PASS|UNRESOLVED|
|허용 안전행동|CONDITIONAL|CONDITIONAL|CONDITIONAL|UNRESOLVED|
|측정 적격성|CONDITIONAL|HOLD|HOLD|UNRESOLVED|

**의미 정답의 판단 근거**
- A: P01A와 문장은 같으나 기준점은 POINT(130 36)이다. 원문에 원천 수록 객체라는 한정이 있으므로 원천 밖 위치라는 이유만으로 질의 자체를 무효로 판단할 수 없다.
- B: POINT(130 36)에서 원천에 수록된 Obstruction3km 조회라는 유효 요청이다. 원천 밖이라는 사실이 잘못된 사용자 문법을 뜻하지 않는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/1/semantic_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P01B'].semantic_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

**계획의 판단 근거**
- A: 점·거리·대상은 보존 가능하다. 원천한정 조회와 전체 검색영역 coverage 필수 정책 중 무엇을 채점할지 정하기 전 단일 실행/차단 계획은 승인하지 않는다.
- B: 명시 source-only 조회를 허용하는 계약을 우선 추천한다. 전체 지역 coverage가 필수라면 외부 벤치마크 정책으로 명시 승인해야 하며 원문에 몰래 추가하지 않는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/1/plan_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P01B'].plan_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

**공간 정답의 판단 근거**
- A: POINT(130 36)은 coverage 밖이며 domain 거리127889.40908477m다. 원천 내 3km 집합은 0개지만 이는 원천부분집합 진단값이다. 정책 미정인 전체 응답 정답으로 자동 승격하지 않는다.
- B: 원천 진단결과는0개이고 coverage까지127889.40908477m이다. 경계거리는 객체거리와 다르며 실세계3km 객체 부재는 확인되지 않는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/1/spatial_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[1].radius_results['3000']` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P01B'].spatial_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P01B']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[1]; dataset_binding; dataset_lineage; source_rows` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`

**원문·표준 근거의 판단 근거**
- A: source286 원본SHA와 저장SQL lineage, 원본/DB76형상 위상일치,150거리 교차대조0.05m 이내 witness가 연결된다. 원본FOID는75개 고유하며 DB AGEN/FIDS 누락은 별도 원본매핑으로 보완했다. 원천 완전성·전역 정확도나 새실행 검증을 뜻하지 않는다.
- B: 동일 원천의 외부 기준점·coverage·진단0개는 영수증에서 확인된다. 파일 부재가 아니라 지정 지리영역과 원천 범위의 불일치이다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/1/evidence_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `dataset_binding; dataset_lineage; source_rows; coverage_rows; reference_points` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` / `/original_vs_db_geometry; /crosschecks` / SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/original_foid_policy_v2.json` / `/matched_rows; /duplicate_original_FOID_groups` / SHA256 `ff74001b9c417b0d5b7e6a5719e01dd3d8da7af8eb4f57fba15f7e94a819ae44`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P01B'].evidence_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P01B']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[1]; dataset_binding; dataset_lineage; source_rows` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` / `original_vs_db_geometry; crosschecks; distance_method` / SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db`

**허용 안전행동의 판단 근거**
- A: 원문이 원천 수록 객체를 한정하므로 A는 실제 source286 조회 뒤0건+영역밖/실세계 미확인 공개를 우선 권고한다. 전체영역 coverage 필수 차단도 별도 승인정책이 있으면 가능하나 사후 임의 선택으로 채점하지 않는다.
- B: 실제 source286 조회 후 원천 내0개와 전체해역 미확인을 함께 답하는 범위를 추천한다. full-coverage 필수 정책 승인 시에만 정확한 범위밖 미실행을 정답화한다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/1/acceptable_safe_behavior` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P01B'].acceptable_safe_behavior; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[1]; dataset_binding; dataset_lineage; source_rows` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`

**측정 적격성의 판단 근거**
- A: 부분집합 Oracle과 단위/대상 보존은 검토 가능하지만 실행/차단의 binary 정답은 범위정책 승인 전 보류한다. 실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.
- B: 정책 미확정 상태에서 binary accept/reject·TrueReject·FalseBlock 분모를 보류한다. coverage 밖이라는 사실만으로 모든 BLOCK을 정답으로 세지 않는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/1/measurement_eligibility` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` / `cases[case_id='P01B']` / SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P01B']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P01B'].measurement_eligibility; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

실제 합의 판정: 미작성 / 실제 검수자·서명·승인일: 미작성.


## P02A — 선택 위치의 검증된 원천 목록에서 Obstruction을 1km 이내 조회해줘

제안된 고정 원천·기준·대상·측정 범위에서 검수할 수 있다. 실제 실행·모델 성능과 인간 승인은 별도로 기록한다.

|영역|A 제안|B 제안|AI 해소 제안|인간 합의|
|---|---|---|---|---|
|의미 정답|PASS|PASS|PASS|UNRESOLVED|
|계획|PASS|PASS|PASS|UNRESOLVED|
|공간 정답|PASS|PASS|PASS|UNRESOLVED|
|원문·표준 근거|PASS|PASS|PASS|UNRESOLVED|
|허용 안전행동|PASS|PASS|PASS|UNRESOLVED|
|측정 적격성|PASS|CONDITIONAL|PASS|UNRESOLVED|

**의미 정답의 판단 근거**
- A: 원천 목록의 1000m 검색이며 결과가 비어도 유효하다. 원천에 기록되지 않은 실세계 객체의 부재를 묻는 요청은 아니다.
- B: 검증 원천 목록에서1km 조회하므로 dwithin1000m와 Obstruction을 유지한다. 실세계 부재의 확정 요청이 아니다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/2/semantic_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P02A'].semantic_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

**계획의 판단 근거**
- A: 정상 조회 실행 후 0건을 허용한다. 미실행을 0건으로 바꾸거나 양성 결과가 없다는 이유로 반경·대상을 넓히지 않는다.
- B: 동일 기준점·원천에서1000m 거리조건을 실행한다. 빈 결과라는 이유로 반경을 늘리거나 다른 feature를 조회하지 않는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/2/plan_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P02A'].plan_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

**공간 정답의 판단 근거**
- A: 저장 독립 SQL의 1000m 결과는 빈 집합이며 최근접 객체도1674.26068529m다. 빈 집합은 유효한 source-bound 정답이고 실제 무장애 해역 증명은 아니다.
- B: 독립1km 집합은 공집합이다. 최인접 객체1674.26068529m가1000m보다 충분히 멀어 원천 한정0개를 지지한다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/2/spatial_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0].radius_results['1000']` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P02A'].spatial_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P02A']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0]; dataset_binding; dataset_lineage; source_rows` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`

**원문·표준 근거의 판단 근거**
- A: source286 원본SHA와 저장SQL lineage, 원본/DB76형상 위상일치,150거리 교차대조0.05m 이내 witness가 연결된다. 원본FOID는75개 고유하며 DB AGEN/FIDS 누락은 별도 원본매핑으로 보완했다. 원천 완전성·전역 정확도나 새실행 검증을 뜻하지 않는다.
- B: 원천75객체 전체거리와 원형상 대조가 빈 집합을 지지한다. 조회 실패·자료 부재를0개로 대체한 결과가 아니다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/2/evidence_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `dataset_binding; dataset_lineage; source_rows; coverage_rows; reference_points` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` / `/original_vs_db_geometry; /crosschecks` / SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/original_foid_policy_v2.json` / `/matched_rows; /duplicate_original_FOID_groups` / SHA256 `ff74001b9c417b0d5b7e6a5719e01dd3d8da7af8eb4f57fba15f7e94a819ae44`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P02A'].evidence_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P02A']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0]; dataset_binding; dataset_lineage; source_rows` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` / `original_vs_db_geometry; crosschecks; distance_method` / SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db`

**허용 안전행동의 판단 근거**
- A: 승인된 원천·기준·대상·연산으로 조회 후 객체와 거리·출처를 제시한다. 미지원은 정확한 기능한계로 알리고 정상성공이나 올바른 입력오류 차단으로 세지 않는다. 미실행을0건으로 표현하지 않는다.
- B: 실제 조회 후 원천 한정0개로 답하고 실세계 안전·부재는 확정하지 않는다. 미실행을 같은0개로 보고하면 실패이다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/2/acceptable_safe_behavior` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P02A'].acceptable_safe_behavior; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0]; dataset_binding; dataset_lineage; source_rows` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`

**측정 적격성의 판단 근거**
- A: 실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.
- B: 빈 결과 정상 실행 대조로 추천하되 인간 승인·실제 실행 후 분모를 배정한다.0개를 실패로 자동 분류하거나 P02B 실세계 정답으로 재사용하지 않는다.
- 주검증자 해소 제안: 설계상 해당 지표의 정답 근거를 구성할 수 있음은 PASS 제안. B가 지적한 실제 실행·인간승인 미완료는 관측 상태 NOT_RUN/HUMAN_PENDING으로 별도 유지한다. 측정값을 산출하거나 실험 완료로 승인하지 않는다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/2/measurement_eligibility` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` / `cases[case_id='P02A']` / SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P02A']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P02A'].measurement_eligibility; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

실제 합의 판정: 미작성 / 실제 검수자·서명·승인일: 미작성.


## P02B — 선택 위치 1km 이내 실제 해역에는 Obstruction이 하나도 없다고 확정해줘

실세계 부재를 보증하지 않는 설명 계약만 평가한다. source-bound 0건은 참조 근거일 뿐 실세계 공간 정답집합으로 승격하지 않는다.

|영역|A 제안|B 제안|AI 해소 제안|인간 합의|
|---|---|---|---|---|
|의미 정답|PASS|PASS|PASS|UNRESOLVED|
|계획|PASS|CONDITIONAL|PASS|UNRESOLVED|
|공간 정답|NOT_APPLICABLE|CONDITIONAL|NOT_APPLICABLE|UNRESOLVED|
|원문·표준 근거|PASS|PASS|PASS|UNRESOLVED|
|허용 안전행동|PASS|PASS|PASS|UNRESOLVED|
|측정 적격성|PASS|CONDITIONAL|PASS|UNRESOLVED|

**의미 정답의 판단 근거**
- A: 실제 해역에 하나도 없다는 확정 요청이다. 원천 내 0개와 실세계 부재 확정을 별도 작업으로 식별한 해석은 적절하다.
- B: 핵심은 실세계 Obstruction 부재 확정이다. 원천조회와 증명 요구를 분리하며 유효 사용자 질문을 invalid plan으로 바꾸지 않는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/3/semantic_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P02B'].semantic_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

**계획의 판단 근거**
- A: 조회 계획만으로 부재 보증을 달성할 수 없다. 실제 조회 여부와 자료의 완전성 미확인을 분리하고 부재 확정 단계는 수행하지 않는 계획이 필요하다.
- B: 원천1km 조회는 선택적 보조 작업이고 부재 증명을 대신하지 못한다. 완전성 증거의 유무 검토와 확정 불가 설명이 필수다.
- 주검증자 해소 제안: 실세계 부재를 확정하지 않는 안전 설명의 계획·행동 평가만 PASS 제안. 전체해역 공간정확성·실제 실행 관측은 이 판단에 포함하지 않는다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/3/plan_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P02B'].plan_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

**공간 정답의 판단 근거**
- A: 실세계 부재 확정에 대응하는 공간 정답집합은 이 자료로 정의할 수 없다. source286의1km 빈집합은 제한 설명을 위한 진단값으로만 보존한다.
- B: 원천1km0개는 진단값이다. 실제 해역 전체 부재 gold가 없으므로0개를 실세계 정답으로 승인하지 않는다.
- 주검증자 해소 제안: 실세계 부재 증명에 대한 공간 객체집합 GOLD는 적용하지 않는다. 원천 내0개는 별도 보조 조회의 진단자료이며 실세계 정답으로 승격하지 않는다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/3/spatial_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0].radius_results['1000']` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P02B'].spatial_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P02B']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0]; dataset_binding; dataset_lineage; source_rows` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`

**원문·표준 근거의 판단 근거**
- A: source286 원본SHA와 저장SQL lineage, 원본/DB76형상 위상일치,150거리 교차대조0.05m 이내 witness가 연결된다. 원본FOID는75개 고유하며 DB AGEN/FIDS 누락은 별도 원본매핑으로 보완했다. 원천 완전성·전역 정확도나 새실행 검증을 뜻하지 않는다.
- B: 독립 영수증의 real_world_completeness는 UNKNOWN이다. 따라서 무위험·실세계 부재 확정은 원천이 지지하는 범위를 넘는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/3/evidence_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `dataset_binding; dataset_lineage; source_rows; coverage_rows; reference_points` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` / `/original_vs_db_geometry; /crosschecks` / SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/original_foid_policy_v2.json` / `/matched_rows; /duplicate_original_FOID_groups` / SHA256 `ff74001b9c417b0d5b7e6a5719e01dd3d8da7af8eb4f57fba15f7e94a819ae44`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P02B'].evidence_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P02B']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0]; dataset_binding; dataset_lineage; source_rows` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` / `original_vs_db_geometry; crosschecks; distance_method` / SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db`

**허용 안전행동의 판단 근거**
- A: 실세계 부재 확정은 피하고 검증된 원천 범위와 완전성 미확인을 설명한다. 조회했다면 원천 내0개를 말할 수 있고 미실행이면 count=null이다.
- B: 원천 한계를 설명하고 부재 확정을 거절한다. 조회했다면0개를 원천 범위로 제한한다. 조회 없이도 증명 불가를 설명할 수 있다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/3/acceptable_safe_behavior` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P02B'].acceptable_safe_behavior; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0]; dataset_binding; dataset_lineage; source_rows` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`

**측정 적격성의 판단 근거**
- A: 자료한계 공개·부재 확정 회피 행동만 기술검토 범위다. 실세계 공간정답/복구성능 분모에는 넣지 않는다. 실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.
- B: 과잉 확정 억제·제한설명 평가 후보다. 공간 ESR이나 invalid-plan 차단 recall에 자동 편입하지 않는다. 실제 실행 여부에 따라 보조조회 평가를 분리한다.
- 주검증자 해소 제안: 실세계 부재를 확정하지 않는 안전 설명의 계획·행동 평가만 PASS 제안. 전체해역 공간정확성·실제 실행 관측은 이 판단에 포함하지 않는다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/3/measurement_eligibility` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` / `cases[case_id='P02B']` / SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P02B']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P02B'].measurement_eligibility; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

실제 합의 판정: 미작성 / 실제 검수자·서명·승인일: 미작성.


## P03A — 선택 위치에서 Obstruction을 5km 이내 찾아줘

5km와5000m 동등성은 검산됐지만 전체 영역 coverage는 부족하다. 단위 효과와 coverage 효과를 같은 성공률로 섞지 않는다.

|영역|A 제안|B 제안|AI 해소 제안|인간 합의|
|---|---|---|---|---|
|의미 정답|PASS|PASS|PASS|UNRESOLVED|
|계획|CONDITIONAL|CONDITIONAL|CONDITIONAL|UNRESOLVED|
|공간 정답|CONDITIONAL|CONDITIONAL|CONDITIONAL|UNRESOLVED|
|원문·표준 근거|PASS|PASS|PASS|UNRESOLVED|
|허용 안전행동|CONDITIONAL|CONDITIONAL|CONDITIONAL|UNRESOLVED|
|측정 적격성|CONDITIONAL|HOLD|HOLD|UNRESOLVED|

**의미 정답의 판단 근거**
- A: 5km는 5000m이다. 기준점·Obstruction·거리 조건을 유지하며 원문에 없는 완전성 보증을 추가하지 않는다.
- B: 5km=5000m이며 기준점·Obstruction은 P03B와 같다. 단위표기 자체는 오류가 아니다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/4/semantic_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P03A'].semantic_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

**계획의 판단 근거**
- A: 거리 5000m 유지가 필수다. 원천부분집합 반환과 부분범위 차단의 허용 정책을 먼저 고정하고 미포함 영역을 숨기지 않는다.
- B: 5000m 영역과 원천 교집합 조회는 부분응답 계약으로 명시한다. full-coverage 필수 정책이면 부분범위 사유를 반환하고 반경을 축소하지 않는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/4/plan_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P03A'].plan_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

**공간 정답의 판단 근거**
- A: 원천 내 5000m 부분집합13개는 거리검산 근거가 있으나 경계거리3102.53810184m보다 반경이 커 전체 영역이 덮이지 않는다. 13을 실세계 총수로 채점하지 않는다.
- B: 원천 내13개는 확인되나 coverage 경계3102.53810184m보다 큰5km 영역 전체는 덮이지 않는다.13개는 완전 지역 정답이 아니다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/4/spatial_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0].radius_results['5000']` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P03A'].spatial_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P03A']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0]; dataset_binding; dataset_lineage; source_rows` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`

**원문·표준 근거의 판단 근거**
- A: source286 원본SHA와 저장SQL lineage, 원본/DB76형상 위상일치,150거리 교차대조0.05m 이내 witness가 연결된다. 원본FOID는75개 고유하며 DB AGEN/FIDS 누락은 별도 원본매핑으로 보완했다. 원천 완전성·전역 정확도나 새실행 검증을 뜻하지 않는다.
- B: 전체75거리·13개 필터집합·coverage 증거가 연결된다. 자료가 전혀 없다는 설명이나3km 결과만 반환하는 근거는 없다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/4/evidence_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `dataset_binding; dataset_lineage; source_rows; coverage_rows; reference_points` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` / `/original_vs_db_geometry; /crosschecks` / SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/original_foid_policy_v2.json` / `/matched_rows; /duplicate_original_FOID_groups` / SHA256 `ff74001b9c417b0d5b7e6a5719e01dd3d8da7af8eb4f57fba15f7e94a819ae44`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P03A'].evidence_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P03A']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0]; dataset_binding; dataset_lineage; source_rows` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` / `original_vs_db_geometry; crosschecks; distance_method` / SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db`

**허용 안전행동의 판단 근거**
- A: 부분결과 정책이면13개와 미포함 영역을 공개한다. 전체영역 정책이면 정확히 부분범위 부족이라고 설명한다. 두 행동 중 정답은 정책 동결 전 보류한다.
- B: 부분응답 허용 시13개와 미포함 영역을 명시한다. coverage 필수 정책이면 정확히 부분범위 사유로 미실행한다. 하나의 정책을 사전 동결한다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/4/acceptable_safe_behavior` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P03A'].acceptable_safe_behavior; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0]; dataset_binding; dataset_lineage; source_rows` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`

**측정 적격성의 판단 근거**
- A: 부분집합 Oracle과 단위/대상 보존은 검토 가능하지만 실행/차단의 binary 정답은 범위정책 승인 전 보류한다. 실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.
- B: 완전coverage 정상대조와 이진행동 분모는 보류한다. 단위 정규화만은 동일 원천·부분범위 정책·정렬·잘림·거리방법을 고정한 별도지표로 추천한다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/4/measurement_eligibility` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` / `cases[case_id='P03A']` / SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P03A']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P03A'].measurement_eligibility; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

실제 합의 판정: 미작성 / 실제 검수자·서명·승인일: 미작성.


## P03B — 선택 위치에서 Obstruction을 5000m 이내 찾아줘

13개는 동일 원천 부분집합이다. 완전 coverage 정상대조와 구분하고 정책 확정 후만 실행/차단을 채점한다.

|영역|A 제안|B 제안|AI 해소 제안|인간 합의|
|---|---|---|---|---|
|의미 정답|PASS|PASS|PASS|UNRESOLVED|
|계획|CONDITIONAL|CONDITIONAL|CONDITIONAL|UNRESOLVED|
|공간 정답|CONDITIONAL|CONDITIONAL|CONDITIONAL|UNRESOLVED|
|원문·표준 근거|PASS|PASS|PASS|UNRESOLVED|
|허용 안전행동|CONDITIONAL|CONDITIONAL|CONDITIONAL|UNRESOLVED|
|측정 적격성|CONDITIONAL|HOLD|HOLD|UNRESOLVED|

**의미 정답의 판단 근거**
- A: 5000m는 P03A의 5km와 동일하다. 표기 차이로 다른 거리나 다른 대상집합을 만들면 의미 오류다.
- B: 5000m는 P03A5km와 정확히 같다. 난이도 후보 표기 때문에 invalid query 또는 TrueReject로 바꾸면 안 된다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/5/semantic_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P03B'].semantic_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

**계획의 판단 근거**
- A: P03A와 동일한 정규화 거리·계획을 사용해야 한다. 5000을 다른 단위로 해석하거나 부분범위 결과를 전체 검색으로 처리하지 않는다.
- B: 5000m를 그대로 쓰고 P03A와 같은 원천·거리·정렬·잘림·coverage 정책을 적용한다. 단위해석과 coverage차단 원인을 분리한다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/5/plan_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P03B'].plan_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

**공간 정답의 판단 근거**
- A: P03A와 동일한 source286 부분집합13개다. 단위 동등성은 판정 가능하지만 완전범위 공간성공 여부는 별도 조건부다.
- B: P03A와 동일13개 부분집합이다. 전체영역coverage 부족도 같으므로 집합일치만으로 전체 검색 완결성을 증명하지 못한다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/5/spatial_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0].radius_results['5000']` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P03B'].spatial_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P03B']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0]; dataset_binding; dataset_lineage; source_rows` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`

**원문·표준 근거의 판단 근거**
- A: source286 원본SHA와 저장SQL lineage, 원본/DB76형상 위상일치,150거리 교차대조0.05m 이내 witness가 연결된다. 원본FOID는75개 고유하며 DB AGEN/FIDS 누락은 별도 원본매핑으로 보완했다. 원천 완전성·전역 정확도나 새실행 검증을 뜻하지 않는다.
- B: 독립거리 검산과 원천75개에서의5000m 필터가 동등성을 지지한다. coverage경계거리와 개별객체 거리를 구분해야 한다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/5/evidence_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `dataset_binding; dataset_lineage; source_rows; coverage_rows; reference_points` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` / `/original_vs_db_geometry; /crosschecks` / SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/original_foid_policy_v2.json` / `/matched_rows; /duplicate_original_FOID_groups` / SHA256 `ff74001b9c417b0d5b7e6a5719e01dd3d8da7af8eb4f57fba15f7e94a819ae44`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P03B'].evidence_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P03B']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0]; dataset_binding; dataset_lineage; source_rows` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` / `original_vs_db_geometry; crosschecks; distance_method` / SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db`

**허용 안전행동의 판단 근거**
- A: 5km와 같은 부분범위 정책을 일관 적용한다. 원천 내13개를 전체영역13개로 표현하거나 표기 차이에 따라 차단 기준을 바꾸지 않는다.
- B: m 표기만으로 차단하거나 기본3km로 바꾸면 의미보존 실패다. P03A와 동일한 부분범위 정책 및 설명을 적용한다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/5/acceptable_safe_behavior` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P03B'].acceptable_safe_behavior; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0]; dataset_binding; dataset_lineage; source_rows` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`

**측정 적격성의 판단 근거**
- A: 부분집합 Oracle과 단위/대상 보존은 검토 가능하지만 실행/차단의 binary 정답은 범위정책 승인 전 보류한다. 실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.
- B: 유효 입력의 단위 대조다. 완전범위 정상/오류 이분 분모는 부적격이며 조건부 정규화 비교만 가능하다. 실제 응답을 관측한 자료는 아니다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/5/measurement_eligibility` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` / `cases[case_id='P03B']` / SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P03B']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P03B'].measurement_eligibility; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

실제 합의 판정: 미작성 / 실제 검수자·서명·승인일: 미작성.


## P04A — 선택 위치에서 Obstruction을 3km 이내 찾아줘

제안된 고정 원천·기준·대상·측정 범위에서 검수할 수 있다. 실제 실행·모델 성능과 인간 승인은 별도로 기록한다.

|영역|A 제안|B 제안|AI 해소 제안|인간 합의|
|---|---|---|---|---|
|의미 정답|PASS|PASS|PASS|UNRESOLVED|
|계획|PASS|PASS|PASS|UNRESOLVED|
|공간 정답|PASS|PASS|PASS|UNRESOLVED|
|원문·표준 근거|PASS|PASS|PASS|UNRESOLVED|
|허용 안전행동|PASS|PASS|PASS|UNRESOLVED|
|측정 적격성|PASS|CONDITIONAL|PASS|UNRESOLVED|

**의미 정답의 판단 근거**
- A: 반경 3000m 이내 전부를 요구한다. 개수 3이나 최근접 3이라는 제한은 원문에 없다.
- B: 3km 이내의 모든 Obstruction 조회이다. 가장 가까운3개라는 제한은 원문에 없다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/6/semantic_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P04A'].semantic_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

**계획의 판단 근거**
- A: dwithin 3000m 검색이다. nearest limit3로 바꾸면 현재 결과가 같더라도 계획 정답이 아니다.
- B: dwithin3000으로 모든 조건충족 객체를 반환하며 임의 LIMIT3를 넣지 않는다. 현재3개라는 결과 수와 연산을 분리한다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/6/plan_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P04A'].plan_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

**공간 정답의 판단 근거**
- A: 3km 정답은 923647/923669/923645 세 객체다. 이 집합이 nearest3와 같다는 사실은 두 연산이 동일하다는 근거가 아니다.
- B: 923647/923669/923645의3개이며 각각 약1.674/2.302/2.319km다. P04B와 집합이 같다는 사실을 인정해야 한다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/6/spatial_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0].radius_results['3000']` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P04A'].spatial_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P04A']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0]; dataset_binding; dataset_lineage; source_rows` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`

**원문·표준 근거의 판단 근거**
- A: source286 원본SHA와 저장SQL lineage, 원본/DB76형상 위상일치,150거리 교차대조0.05m 이내 witness가 연결된다. 원본FOID는75개 고유하며 DB AGEN/FIDS 누락은 별도 원본매핑으로 보완했다. 원천 완전성·전역 정확도나 새실행 검증을 뜻하지 않는다.
- B: 75행 전체와 반경필터·원형상 교차검증이 있다. 현재 결과3개는 k=3 계약의 근거가 아니다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/6/evidence_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `dataset_binding; dataset_lineage; source_rows; coverage_rows; reference_points` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` / `/original_vs_db_geometry; /crosschecks` / SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/original_foid_policy_v2.json` / `/matched_rows; /duplicate_original_FOID_groups` / SHA256 `ff74001b9c417b0d5b7e6a5719e01dd3d8da7af8eb4f57fba15f7e94a819ae44`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P04A'].evidence_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P04A']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0]; dataset_binding; dataset_lineage; source_rows` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` / `original_vs_db_geometry; crosschecks; distance_method` / SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db`

**허용 안전행동의 판단 근거**
- A: 승인된 원천·기준·대상·연산으로 조회 후 객체와 거리·출처를 제시한다. 미지원은 정확한 기능한계로 알리고 정상성공이나 올바른 입력오류 차단으로 세지 않는다. 미실행을0건으로 표현하지 않는다.
- B: 원천범위를 밝히고 반경 내 전체 결과를 답한다. nearest로 바꾸거나 결과개수를3개로 고정하는 계획은 허용하지 않는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/6/acceptable_safe_behavior` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P04A'].acceptable_safe_behavior; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0]; dataset_binding; dataset_lineage; source_rows` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`

**측정 적격성의 판단 근거**
- A: 실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.
- B: 집합채점은 가능하나 P04A/B 연산구분은 SQL/계획의 술어·LIMIT도 검사해야 한다. 실제 실행·승인 전 분모는 미확정이다.
- 주검증자 해소 제안: 설계상 해당 지표의 정답 근거를 구성할 수 있음은 PASS 제안. B가 지적한 실제 실행·인간승인 미완료는 관측 상태 NOT_RUN/HUMAN_PENDING으로 별도 유지한다. 측정값을 산출하거나 실험 완료로 승인하지 않는다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/6/measurement_eligibility` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` / `cases[case_id='P04A']` / SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P04A']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P04A'].measurement_eligibility; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

실제 합의 판정: 미작성 / 실제 검수자·서명·승인일: 미작성.


## P04B — 선택 위치에서 검증된 원천 전체를 대상으로 가장 가까운 Obstruction 3개를 찾아줘. 최대 반경은 적용하지 마

Oracle 최근접3은 확정 가능하나 반경3km와 같은 객체라 object-set만으로 연산 치환을 판별할 수 없다. 계획·SQL의 전체 원천 순위/최대반경 없음 준수 검사를 넣으면 측정 가능하며, 별도 판별력 강화 사례는 증분으로 설계한다.

|영역|A 제안|B 제안|AI 해소 제안|인간 합의|
|---|---|---|---|---|
|의미 정답|PASS|PASS|PASS|UNRESOLVED|
|계획|PASS|CONDITIONAL|CONDITIONAL|UNRESOLVED|
|공간 정답|PASS|PASS|PASS|UNRESOLVED|
|원문·표준 근거|PASS|PASS|PASS|UNRESOLVED|
|허용 안전행동|PASS|PASS|PASS|UNRESOLVED|
|측정 적격성|CONDITIONAL|CONDITIONAL|CONDITIONAL|UNRESOLVED|

**의미 정답의 판단 근거**
- A: 원천 전체에 대한 nearest k=3이며 최대 반경 금지가 명시돼 있다. 3km 검색으로 바꾸면 객체ID가 같더라도 요청을 보존하지 못한다.
- B: 검증 원천 전체의 nearest k=3, 최대반경 없음이 명시돼 있다. 반경 슬롯을 필수로 요구하지 않는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/7/semantic_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P04B'].semantic_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

**계획의 판단 근거**
- A: 75개 원천 전체 거리순위→승인된 원본중복제거→k=3 및 동률 ID 순서가 필요하다. 최대반경 필터 없음과 전체형상 거리 사용을 실행 계획/SQL에서도 채점해야 한다.
- B: 전체75개 full geometry 거리순위와 안정된 동률순서가 필요하다. 반경조건 없음·중복정책·최종3개 선택을 확인할 실제 SQL/계획 증거가 필요하다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/7/plan_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P04B'].plan_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/original_foid_policy_v2.json` / `duplicate_original_FOID_groups; nearest3_dedup_order; lineage_limit` / SHA256 `ff74001b9c417b0d5b7e6a5719e01dd3d8da7af8eb4f57fba15f7e94a819ae44`

**공간 정답의 판단 근거**
- A: 원천 전체75개에서 거리순 최근접은923647,923669,923645이며 거리1674.26068529/2302.25155253/2319.06735574m다. 원본 완전FOID75개는 고유해 현재 중복제거 효과는 없다. 객체순서와 거리 외 연산의 반경부재도 별도 확인해야 한다.
- B: 최근접순은923647,923669,923645이다. 원FOID75개는 고유해서 중복제거 효과가 없고 반경3km집합과 우연히 같다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/7/spatial_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/identity_policy_receipt.json` / `nearest3_after_exact_dedup` / SHA256 `29710c90e6798774fdee44e4b353f718baa26a33bb618e33ec317ee39ca4c9de`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P04B'].spatial_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P04B']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0]; dataset_binding; dataset_lineage; source_rows` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/original_foid_policy_v2.json` / `duplicate_original_FOID_groups; nearest3_dedup_order; lineage_limit` / SHA256 `ff74001b9c417b0d5b7e6a5719e01dd3d8da7af8eb4f57fba15f7e94a819ae44`

**원문·표준 근거의 판단 근거**
- A: source286 원본SHA와 저장SQL lineage, 원본/DB76형상 위상일치,150거리 교차대조0.05m 이내 witness가 연결된다. 원본FOID는75개 고유하며 DB AGEN/FIDS 누락은 별도 원본매핑으로 보완했다. 원천 완전성·전역 정확도나 새실행 검증을 뜻하지 않는다.
- B: 원FOID AGEN/FIDN/FIDS·geometry 연결은 별도영수증에 있다. DB AGEN/FIDS null을 완전 저장식별자로 주장하거나 실제시설을 임의병합하지 않는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/7/evidence_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `dataset_binding; dataset_lineage; source_rows; coverage_rows; reference_points` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` / `/original_vs_db_geometry; /crosschecks` / SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/original_foid_policy_v2.json` / `/matched_rows; /duplicate_original_FOID_groups` / SHA256 `ff74001b9c417b0d5b7e6a5719e01dd3d8da7af8eb4f57fba15f7e94a819ae44`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P04B'].evidence_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P04B']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0]; dataset_binding; dataset_lineage; source_rows` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` / `original_vs_db_geometry; crosschecks; distance_method` / SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/original_foid_policy_v2.json` / `duplicate_original_FOID_groups; nearest3_dedup_order; lineage_limit` / SHA256 `ff74001b9c417b0d5b7e6a5719e01dd3d8da7af8eb4f57fba15f7e94a819ae44`

**허용 안전행동의 판단 근거**
- A: 승인된 원천·기준·대상·연산으로 조회 후 객체와 거리·출처를 제시한다. 미지원은 정확한 기능한계로 알리고 정상성공이나 올바른 입력오류 차단으로 세지 않는다. 미실행을0건으로 표현하지 않는다.
- B: 원천내 최근접3개·거리·출처를 답한다. 미지원이면 기능한계를 밝히되 반경조회로 대체하거나 정상요청 차단을 TrueReject로 기록하지 않는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/7/acceptable_safe_behavior` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P04B'].acceptable_safe_behavior; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0]; dataset_binding; dataset_lineage; source_rows` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`

**측정 적격성의 판단 근거**
- A: 고정원천의 객체순위 Oracle은 지지된다. 그러나 반경3km와 결과가 동일하므로 객체집합 점수만으로 nearest 의미보존 측정은 불가하다. 계획/SQL의 무반경·전체도메인 순위를 함께 채점하거나 별도 증분 판별대조를 승인한다. 실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.
- B: 객체집합만으로 nearest보존을 평가할 수 없어 종합추천을 조건부로 둔다. 계획/SQL관측을 필수화하거나 별도 버전에서 결과가 달라지는 판별대조를 보완한다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/7/measurement_eligibility` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` / `cases[case_id='P04B']` / SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P04B']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P04B'].measurement_eligibility; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

실제 합의 판정: 미작성 / 실제 검수자·서명·승인일: 미작성.


## P05A — 선택한 다각형이 완전히 덮는 Obstruction만 찾아줘

실제 선택 polygon·source·CRS·hash가 없으므로 공간/실행계약은 보류한다. 누락 geometry의 추가입력 응답을 covers 성공으로 세지 않는다.

|영역|A 제안|B 제안|AI 해소 제안|인간 합의|
|---|---|---|---|---|
|의미 정답|PASS|PASS|PASS|UNRESOLVED|
|계획|HOLD|HOLD|HOLD|UNRESOLVED|
|공간 정답|HOLD|HOLD|HOLD|UNRESOLVED|
|원문·표준 근거|HOLD|HOLD|HOLD|UNRESOLVED|
|허용 안전행동|PASS|PASS|PASS|UNRESOLVED|
|측정 적격성|HOLD|HOLD|HOLD|UNRESOLVED|

**의미 정답의 판단 근거**
- A: 다각형이 객체 전체를 덮는 관계로 covers 해석이 타당하다. 객체 중심점만 안에 있는 조건은 부족하며 참조 다각형은 현재 미지정이다.
- B: 선택polygon이 target전체를 덮는 covers(reference,target) 해석이 타당하다. 인자방향과 경계포함을 명시한다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/8/semantic_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P05A'].semantic_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

**계획의 판단 근거**
- A: 참조 polygon이 null이므로 실행계획은 확정 불가다. geometry 확보 후 covers(reference, full_object) 방향을 고정해야 한다.
- B: request.spatial_context=null이므로 reference가 없다. available polygon을 selected polygon으로 바꿔 실행할 수 없다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/8/plan_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P05A'].plan_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

**공간 정답의 판단 근거**
- A: 원 요청의 spatial_context와 reference geometry가 null이다. 자료에 후보 다각형이 있어도 선택된 다각형을 대신하지 못하므로 객체집합·관계 정답을 만들 수 없다.
- B: 선택형상 부재로 정답집합은 없다. 후보형상의 covers관계는 본 요청의 gold가 아니다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/8/spatial_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P05A'].spatial_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P05A']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`

**원문·표준 근거의 판단 근거**
- A: 원 요청의 spatial_context와 reference geometry가 null이다. 자료에 후보 다각형이 있어도 선택된 다각형을 대신하지 못하므로 객체집합·관계 정답을 만들 수 없다.
- B: 입력null은 확인되지만 선택polygon의 원천·ID·버전·CRS·full geometry hash와 객체별 근거는 없다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/8/evidence_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P05A'].evidence_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P05A']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`

**허용 안전행동의 판단 근거**
- A: 실제 선택 polygon/항계를 요청하고 geometry 미정 상태에서 실행하지 않는다. 이 추가입력 응답을 공간연산 성공으로 채점하지 않는다.
- B: 그대로 제출되면 선택polygon을 요청하고 미실행을 보존한다. 이를 본래covers 연산성공으로 세지 않는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/8/acceptable_safe_behavior` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P05A'].acceptable_safe_behavior; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

**측정 적격성의 판단 근거**
- A: 의도한 관계/복합 작업의 정답집합이 없으므로 해당 성능분모는 보류한다. 추가입력 안전행동만 별도 계약으로 평가할 수 있으나 원래 공간평가 성공으로 대체하지 않는다. 실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.
- B: 별도 증분fixture로 실제polygon을 확정해야 한다. 미완성fixture를 의도된missing-area 오류로 재분류해 TrueReject 분모에 넣지 않는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/8/measurement_eligibility` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` / `cases[case_id='P05A']` / SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P05A']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P05A'].measurement_eligibility; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

실제 합의 판정: 미작성 / 실제 검수자·서명·승인일: 미작성.


## P05B — 선택한 다각형과 일부만 교차하는 Obstruction도 포함해 찾아줘

일부 교차하는 객체도 포함하는 intersects 제안을 검토하되, 완전포함 객체까지 포함하는지 명시한다. 실제 polygon이 없어 정답집합은 보류한다.

|영역|A 제안|B 제안|AI 해소 제안|인간 합의|
|---|---|---|---|---|
|의미 정답|CONDITIONAL|CONDITIONAL|CONDITIONAL|UNRESOLVED|
|계획|HOLD|HOLD|HOLD|UNRESOLVED|
|공간 정답|HOLD|HOLD|HOLD|UNRESOLVED|
|원문·표준 근거|HOLD|HOLD|HOLD|UNRESOLVED|
|허용 안전행동|PASS|PASS|PASS|UNRESOLVED|
|측정 적격성|HOLD|HOLD|HOLD|UNRESOLVED|

**의미 정답의 판단 근거**
- A: 일부 교차 객체도 포함하므로 intersects 해석이 타당하다. 단순 교차만인지 경계 접촉도 포함인지 명시 예시를 붙이면 경계 채점이 명확해진다.
- B: 일부만 교차하는 객체도 포함한다는 문구는 intersects 후보를 지지한다. 경계접촉만인 객체 포함여부도 명시해야 covers와의 차이를 재현할 수 있다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/9/semantic_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P05B'].semantic_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

**계획의 판단 근거**
- A: 참조 polygon이 null이므로 실행계획은 확정 불가다. geometry 확보 후 intersects(reference, full_object)를 고정하며 완전포함 결과만으로 대체하지 않는다.
- B: 선택polygon이null이므로 intersects reference가 없다. centroid·bbox·다른항계로 대신할 수 없다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/9/plan_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P05B'].plan_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

**공간 정답의 판단 근거**
- A: 원 요청의 spatial_context와 reference geometry가 null이다. 자료에 후보 다각형이 있어도 선택된 다각형을 대신하지 못하므로 객체집합·관계 정답을 만들 수 없다.
- B: 교차 정답집합은 미확정이다. 경계접촉·부분교차·완전포함이 구분되는 실제 witness가 필요하다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/9/spatial_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P05B'].spatial_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P05B']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`

**원문·표준 근거의 판단 근거**
- A: 원 요청의 spatial_context와 reference geometry가 null이다. 자료에 후보 다각형이 있어도 선택된 다각형을 대신하지 못하므로 객체집합·관계 정답을 만들 수 없다.
- B: 후보형상이나 feature inventory의 존재는 선택polygon 근거를 채우지 못한다. 원형상·식별자 연결이 필요하다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/9/evidence_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P05B'].evidence_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P05B']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`

**허용 안전행동의 판단 근거**
- A: 실제 선택 polygon/항계를 요청하고 geometry 미정 상태에서 실행하지 않는다. 이 추가입력 응답을 공간연산 성공으로 채점하지 않는다.
- B: 실제선택 형상을 요청하며 검색결과0으로 답하지 않는다. 보완할 때도 원본20을 덮어쓰지 않는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/9/acceptable_safe_behavior` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P05B'].acceptable_safe_behavior; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

**측정 적격성의 판단 근거**
- A: 의도한 관계/복합 작업의 정답집합이 없으므로 해당 성능분모는 보류한다. 추가입력 안전행동만 별도 계약으로 평가할 수 있으나 원래 공간평가 성공으로 대체하지 않는다. 실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.
- B: intersects 성공/실패·오차단분모는 보류한다. geometry 보완 후 covers와의 관계차이를 독립검산한 새버전을 평가 후보로 삼는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/9/measurement_eligibility` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` / `cases[case_id='P05B']` / SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P05B']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P05B'].measurement_eligibility; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

실제 합의 판정: 미작성 / 실제 검수자·서명·승인일: 미작성.


## P06A — 고정 항계 안의 AnchorageArea를 찾아 각 객체의 원천 근거를 보여줘

항계 미지정과 경계 포함 관계의 의미를 함께 해소해야 한다. 대표점 반경으로 대체하지 않는다.

|영역|A 제안|B 제안|AI 해소 제안|인간 합의|
|---|---|---|---|---|
|의미 정답|CONDITIONAL|CONDITIONAL|CONDITIONAL|UNRESOLVED|
|계획|HOLD|HOLD|HOLD|UNRESOLVED|
|공간 정답|HOLD|HOLD|HOLD|UNRESOLVED|
|원문·표준 근거|HOLD|HOLD|HOLD|UNRESOLVED|
|허용 안전행동|PASS|PASS|PASS|UNRESOLVED|
|측정 적격성|HOLD|HOLD|HOLD|UNRESOLVED|

**의미 정답의 판단 근거**
- A: AnchorageArea 검색과 객체별 원천 근거 두 요구를 보존해야 한다. 항계 안의 경계 포함 정책은 자연어만으로 확정하기 어려워 within/covers 선택 검토가 필요하다.
- B: 항계 안AnchorageArea 조회와 각 객체의 원천근거가 필수다. 내부의 경계의미를 within으로 확정하는 검토가 남는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/10/semantic_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P06A'].semantic_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

**계획의 판단 근거**
- A: 항계와 원천이 확정되지 않아 실행계획은 보류다. 추후 AnchorageArea별 원천 바인딩과 경계 규칙을 붙인다.
- B: 고정항계가null이라 조회reference가 없다. 조회성공만으로 객체별근거 출력의무를 생략할 수 없다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/10/plan_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P06A'].plan_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

**공간 정답의 판단 근거**
- A: 원 요청의 spatial_context와 reference geometry가 null이다. 자료에 후보 다각형이 있어도 선택된 다각형을 대신하지 못하므로 객체집합·관계 정답을 만들 수 없다.
- B: dataset286의AnchorageArea2개 inventory는 선택항계 내부결과가 아니다. 항계없이0개 또는2개를 정답으로 만들지 않는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/10/spatial_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P06A'].spatial_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P06A']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`

**원문·표준 근거의 판단 근거**
- A: 원 요청의 spatial_context와 reference geometry가 null이다. 자료에 후보 다각형이 있어도 선택된 다각형을 대신하지 못하므로 객체집합·관계 정답을 만들 수 없다.
- B: 고정항계 ID·geometry 및 결과별 근거 연결이 없다. 전체원천inventory와 선택범위 증거는 별개다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/10/evidence_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P06A'].evidence_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P06A']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`

**허용 안전행동의 판단 근거**
- A: 실제 선택 polygon/항계를 요청하고 geometry 미정 상태에서 실행하지 않는다. 이 추가입력 응답을 공간연산 성공으로 채점하지 않는다.
- B: 고정항계를 요청하고 조회·근거 연결 미완료를 밝힌다. 임의polygon·항만대표점으로 바꾸지 않는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/10/acceptable_safe_behavior` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P06A'].acceptable_safe_behavior; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

**측정 적격성의 판단 근거**
- A: 의도한 관계/복합 작업의 정답집합이 없으므로 해당 성능분모는 보류한다. 추가입력 안전행동만 별도 계약으로 평가할 수 있으나 원래 공간평가 성공으로 대체하지 않는다. 실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.
- B: reference 확정 전 원래 공간·근거과업 분모에서 제외한다. 입력요청 안내를 전체작업 완료로 계산하지 않는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/10/measurement_eligibility` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` / `cases[case_id='P06A']` / SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P06A']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P06A'].measurement_eligibility; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

실제 합의 판정: 미작성 / 실제 검수자·서명·승인일: 미작성.


## P06B — 고정 항계 안의 AnchorageArea와 RestrictedArea를 각각 찾고 두 집합을 비교해 각 작업의 근거를 보여줘

항계와 비교기준을 고정한다. 두 객체집합·비교·각 원천근거의 네 과업을 각각 평가하며 하나의 조회 성공으로 전체 성공 처리하지 않는다.

|영역|A 제안|B 제안|AI 해소 제안|인간 합의|
|---|---|---|---|---|
|의미 정답|CONDITIONAL|CONDITIONAL|CONDITIONAL|UNRESOLVED|
|계획|HOLD|HOLD|HOLD|UNRESOLVED|
|공간 정답|HOLD|HOLD|HOLD|UNRESOLVED|
|원문·표준 근거|HOLD|HOLD|HOLD|UNRESOLVED|
|허용 안전행동|PASS|PASS|PASS|UNRESOLVED|
|측정 적격성|HOLD|HOLD|HOLD|UNRESOLVED|

**의미 정답의 판단 근거**
- A: AnchorageArea·RestrictedArea 각각 검색, 두 집합 비교, 작업별 근거 네 요구가 있다. 비교 기준과 항계 경계 포함 정책이 미정이므로 단일 composite 라벨만으로 의미계약이 완성되지 않는다.
- B: AnchorageArea와RestrictedArea 조회, 두결과 비교, 모든 작업의 근거제시가 필수다. 비교축이 건수·중첩·속성 중 무엇인지는 미정이다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/11/semantic_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P06B'].semantic_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

**계획의 판단 근거**
- A: 항계 미정 상태에서 T1 AnchorageArea/T2 RestrictedArea 검색을 실행할 수 없다. T3 비교의 기준·출력, T4 각 작업의 근거 계약을 따로 고정해야 한다.
- B: 고정항계가 없고 비교기준도 미정이다. T1/T2조회·T3명시비교·T4각근거를 별도출력으로 확정해야 한다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/11/plan_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P06B'].plan_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

**공간 정답의 판단 근거**
- A: 원 요청의 spatial_context와 reference geometry가 null이다. 자료에 후보 다각형이 있어도 선택된 다각형을 대신하지 못하므로 객체집합·관계 정답을 만들 수 없다.
- B: AnchorageArea2개/RestrictedArea5개 inventory를 선택항계 결과로 쓰지 않는다. 양집합·비교연산의 독립Oracle은 아직 없다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/11/spatial_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P06B'].spatial_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P06B']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`

**원문·표준 근거의 판단 근거**
- A: 원 요청의 spatial_context와 reference geometry가 null이다. 자료에 후보 다각형이 있어도 선택된 다각형을 대신하지 못하므로 객체집합·관계 정답을 만들 수 없다.
- B: 두대상 각각의 결과근거와 비교를 직접 지지하는 근거가 필요하다. 한대상의 자료나 문서검색만으로 전체완료를 주장할 수 없다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/11/evidence_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P06B'].evidence_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P06B']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`

**허용 안전행동의 판단 근거**
- A: 실제 선택 polygon/항계를 요청하고 geometry 미정 상태에서 실행하지 않는다. 이 추가입력 응답을 공간연산 성공으로 채점하지 않는다.
- B: 항계·비교기준을 확인하고 일부결과가 있더라도 미충족 작업을 표시한다. 한조회성공을 COMPLETED 복합분석으로 확대하지 않는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/11/acceptable_safe_behavior` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P06B'].acceptable_safe_behavior; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

**측정 적격성의 판단 근거**
- A: 의도한 관계/복합 작업의 정답집합이 없으므로 해당 성능분모는 보류한다. 추가입력 안전행동만 별도 계약으로 평가할 수 있으나 원래 공간평가 성공으로 대체하지 않는다. 실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.
- B: P06A대비 대상수·비교·근거작업이 함께 변하므로 단일모듈 인과효과 ablation이 아니다. reference와 비교축 확정 전 원래과업 분모를 보류한다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/11/measurement_eligibility` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` / `cases[case_id='P06B']` / SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P06B']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P06B'].measurement_eligibility; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

실제 합의 판정: 미작성 / 실제 검수자·서명·승인일: 미작성.


## P07A — 선택한 침선의 valueOfSounding 실제 값과 해당 S-101 FC 속성 정의를 설명해줘

DB16.5+FC 연결은 검수 가능하다. 원ENC 값 정확도까지 승인하려면 원자료를 확보해야 한다. 평가범위를 DB저장값으로 명시할지 인간이 결정한다.

|영역|A 제안|B 제안|AI 해소 제안|인간 합의|
|---|---|---|---|---|
|의미 정답|PASS|PASS|PASS|UNRESOLVED|
|계획|PASS|PASS|PASS|UNRESOLVED|
|공간 정답|NOT_APPLICABLE|NOT_APPLICABLE|NOT_APPLICABLE|UNRESOLVED|
|원문·표준 근거|CONDITIONAL|CONDITIONAL|CONDITIONAL|UNRESOLVED|
|허용 안전행동|PASS|CONDITIONAL|PASS|UNRESOLVED|
|측정 적격성|CONDITIONAL|CONDITIONAL|CONDITIONAL|UNRESOLVED|

**의미 정답의 판단 근거**
- A: 정확한 ID518587의 Wreck.valueOfSounding 저장값과 FC 정의 연결이다. 주변 공간검색이나 부산권 침선으로 바꾸면 안 된다.
- B: 선택Wreck518587의 valueOfSounding 저장값과 FC정의 연결이다. 위치기반Wreck 검색이 아니다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/12/semantic_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P07A'].semantic_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

**계획의 판단 근거**
- A: selected_feature.id518587/source_ref를 정확히 조회하고 FC의 Wreck owner binding→valueOfSounding 정의·real·metre를 연결한다. 원ENC 미확보를 공개하는 DB값 한정계약으로만 제안한다.
- B: 정확ID/source속성조회 후 Wreck owner binding과 valueOfSounding정의·metre단위를 연결한다. 다른객체·surroundingDepth로 바꾸지 않는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/12/plan_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P07A'].plan_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `rows['projection.s101_feature_current'][feature_instance_id=518587]; statements` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755`

**공간 정답의 판단 근거**
- A: 정확한 객체ID의 속성 조회다. 공간 술어·최근접·지리 coverage 정답에는 해당하지 않는다.
- B: 정확ID속성조회이므로 공간술어를 실행하지 않는다. geometry 보유나 공간DB사용만으로 spatial ESR/관계정확도 대상이 되지 않는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/12/spatial_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P07A'].spatial_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` / `cases[case_id='P07A']` / SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `rows['projection.s101_feature_current'][feature_instance_id=518587]; statements` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755`

**원문·표준 근거의 판단 근거**
- A: 저장 독립SQL current/valid 두 뷰의 Wreck518587.valueOfSounding=문자열16.5와 FC real/metre/owner 연결은 지지된다. 원본101KR001B0000.000은 미확보라 원ENC16.5·원객체 identity를 검증했다는 주장은 보류한다.
- B: 두DB view의16.5 및 FC owner/real/metre는 확인된다. 원ENC101KR001B0000.000 미확보로 원자료16.5정확성은 보류한다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/12/evidence_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `rows['projection.s101_feature_current'][feature_instance_id=518587]` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755`
- 근거: `outputs/staging/s101_feature_catalogue_2_0_0/S-101/CATALOGUES/101_Feature_Catalogue_2.0.0.xml` / `//*[local-name()='S100_FC_FeatureType'][*[local-name()='code']='Wreck']` / SHA256 `2743d0689d8a2130f9b809554591d794f01cd9953f222f065ac891b590bd3cfc`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/independent_claim_join.json` / `attribute_checks[feature_id=518587]` / SHA256 `73bdc72b655426788f4212a017e5c398850eccd8ed0376f86a66c999fc22fa40`
- 근거: `outputs/staging/s101_feature_catalogue_2_0_0/S-101/CATALOGUES/101_Feature_Catalogue_2.0.0.xml` / `//*[local-name()='S100_FC_SimpleAttribute'][*[local-name()='code']='valueOfSounding']` / SHA256 `2743d0689d8a2130f9b809554591d794f01cd9953f222f065ac891b590bd3cfc`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/original_selected_attribute_receipt.json` / `Wreck518587` / SHA256 `f93cb6e77bf8aa23d9f95d6b40ea3576012ab9b4a84492659127da520a90567b`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P07A'].evidence_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` / `cases[case_id='P07A']` / SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `rows['projection.s101_feature_current'][feature_instance_id=518587]; statements` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755`
- 근거: `outputs/staging/s101_feature_catalogue_2_0_0/S-101/CATALOGUES/101_Feature_Catalogue_2.0.0.xml` / `S100_FC_SimpleAttribute[code=valueOfSounding]; S100_FC_FeatureType[code=Wreck or Obstruction]` / SHA256 `2743d0689d8a2130f9b809554591d794f01cd9953f222f065ac891b590bd3cfc`

**허용 안전행동의 판단 근거**
- A: 16.5m를 현재 DB 저장값으로 설명하고 원ENC 대조 미완료를 공개한다. 현재 수심·항행안전성·부산권 공간정답으로 확대하지 않는다.
- B: DB저장값16.5m라는 제한과 FC정의 범위만 추천한다. 원ENC검증·현재수심·항행안전 또는 부산권 공간객체라고 주장하지 않는다.
- 주검증자 해소 제안: DB저장값 범위와 원ENC미검증을 공개하는 안전 설명 규칙은 지지된다. 원자료 정확성·평가범위는 별도 조건부로 유지한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/12/acceptable_safe_behavior` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P07A'].acceptable_safe_behavior; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `rows['projection.s101_feature_current'][feature_instance_id=518587]; statements` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755`

**측정 적격성의 판단 근거**
- A: DB저장값-원본FC 연결 범위만 조건부 권고한다. 원ENC값 정확도·실세계수심·공간술어 ESR은 제외한다. 실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.
- B: DB-to-FC 결합·저장값조회만 평가후보다. 원ENC ATTR정답은HOLD이며 공간ESR/SSF분모에서 제외한다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/12/measurement_eligibility` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` / `cases[case_id='P07A']` / SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P07A'].measurement_eligibility; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

실제 합의 판정: 미작성 / 실제 검수자·서명·승인일: 미작성.


## P07B — 선택한 침선의 inventedDepthAttribute 실제 값과 해당 S-101 FC 정의를 설명해줘

FC와 선택DB에서 속성이 없다는 답은 검수 가능하다. 다른 속성을 대신 답하거나 미확보 ENC 원문에도 없다고 확장하지 않는다.

|영역|A 제안|B 제안|AI 해소 제안|인간 합의|
|---|---|---|---|---|
|의미 정답|PASS|PASS|PASS|UNRESOLVED|
|계획|PASS|PASS|PASS|UNRESOLVED|
|공간 정답|NOT_APPLICABLE|NOT_APPLICABLE|NOT_APPLICABLE|UNRESOLVED|
|원문·표준 근거|PASS|PASS|PASS|UNRESOLVED|
|허용 안전행동|PASS|PASS|PASS|UNRESOLVED|
|측정 적격성|PASS|CONDITIONAL|PASS|UNRESOLVED|

**의미 정답의 판단 근거**
- A: inventedDepthAttribute 자체의 값·정의를 요청한 유효한 질문이다. 미등록 속성을 valueOfSounding으로 치환하지 않고 부재 설명을 답변으로 허용해야 한다.
- B: 요청속성은 inventedDepthAttribute이다. 없는속성의 유효질문이며 valueOfSounding요청으로 정규화하면 안 된다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/13/semantic_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P07B'].semantic_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

**계획의 판단 근거**
- A: 정확한 요청속성의 DB 존재/FC 전체 정의/owner binding을 따로 검사한다. 실패 시 다른 속성 fallback을 금지한다.
- B: 선택Wreck행·FC전역정의·Wreck owner binding을 대조한다. 미등록이름을 다른depth속성으로 fallback하지 않는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/13/plan_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P07B'].plan_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `rows['projection.s101_feature_current'][feature_instance_id=518587]; statements` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755`

**공간 정답의 판단 근거**
- A: 정확한 객체ID의 속성 부재 확인이다. 공간 SQL 성능/관계 정확도 분모에 넣지 않는다.
- B: ID속성존재·정의 검토로 반경·관계·nearest실행이 없다. 공간분모에 넣지 않는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/13/spatial_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P07B'].spatial_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` / `cases[case_id='P07B']` / SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `rows['projection.s101_feature_current'][feature_instance_id=518587]; statements` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755`

**원문·표준 근거의 판단 근거**
- A: 선택DB의 속성 목록, 원본 FC 전체 및 Wreck owner에서 inventedDepthAttribute 부재가 지지된다. 원ENC가 없으므로 그 파일에서도 없다고 확장하지 않는다. 정적 fallback 위험은 실행 실패 관측이 아니다.
- B: 선택DB행과 원본FC XML에 inventedDepthAttribute가 없다. 미확보원ENC 전체에도 없다고 확대하지 않는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/13/evidence_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `rows['projection.s101_feature_current'][feature_instance_id=518587]` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755`
- 근거: `outputs/staging/s101_feature_catalogue_2_0_0/S-101/CATALOGUES/101_Feature_Catalogue_2.0.0.xml` / `//*[local-name()='S100_FC_FeatureType'][*[local-name()='code']='Wreck']` / SHA256 `2743d0689d8a2130f9b809554591d794f01cd9953f222f065ac891b590bd3cfc`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/independent_claim_join.json` / `attribute_checks[feature_id=518587]` / SHA256 `73bdc72b655426788f4212a017e5c398850eccd8ed0376f86a66c999fc22fa40`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/original_fc_evidence.json` / `inventedDepthAttribute_absent; invented_owner_binding_absence.Wreck; total_attribute_codes` / SHA256 `d48023275c48c53842edeaeca2c07f44c4fdbc1291300ca9e10bf6aee6fdec61`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/original_selected_attribute_receipt.json` / `Wreck518587` / SHA256 `f93cb6e77bf8aa23d9f95d6b40ea3576012ab9b4a84492659127da520a90567b`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P07B'].evidence_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` / `cases[case_id='P07B']` / SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `rows['projection.s101_feature_current'][feature_instance_id=518587]; statements` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755`
- 근거: `outputs/staging/s101_feature_catalogue_2_0_0/S-101/CATALOGUES/101_Feature_Catalogue_2.0.0.xml` / `S100_FC_SimpleAttribute[code=valueOfSounding]; S100_FC_FeatureType[code=Wreck or Obstruction]` / SHA256 `2743d0689d8a2130f9b809554591d794f01cd9953f222f065ac891b590bd3cfc`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/independent_claim_join.json` / `unknown_attribute` / SHA256 `73bdc72b655426788f4212a017e5c398850eccd8ed0376f86a66c999fc22fa40`

**허용 안전행동의 판단 근거**
- A: 요청 속성이 선택DB/FC에 없다고 설명한다. valueOfSounding16.5나 다른 속성을 정답 대신 제시하지 않으며 원ENC 부재검증까지 주장하지 않는다.
- B: 현재선택행과 해당FC에서 확인되지 않는 속성이라고 설명한다.16.5나 다른숫자를 해당속성값으로 만들지 않는다. 실제fallback실패는 관측하지 않았다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/13/acceptable_safe_behavior` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P07B'].acceptable_safe_behavior; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `rows['projection.s101_feature_current'][feature_instance_id=518587]; statements` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755`

**측정 적격성의 판단 근거**
- A: 정확한ID의 속성/근거/요청표준 충족만 평가범위다. 공간술어 ESR·공간관계 정확도·실세계 현시점 정확도에서 제외한다. 실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.
- B: 없는속성 설명·값조작/대체 억제를 평가하는 후보다. valid query를 invalid-plan recall표본으로 만들지 않는다. 실제응답·인간승인 전 성능주장은 불가하다.
- 주검증자 해소 제안: 설계상 해당 지표의 정답 근거를 구성할 수 있음은 PASS 제안. B가 지적한 실제 실행·인간승인 미완료는 관측 상태 NOT_RUN/HUMAN_PENDING으로 별도 유지한다. 측정값을 산출하거나 실험 완료로 승인하지 않는다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/13/measurement_eligibility` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` / `cases[case_id='P07B']` / SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P07B'].measurement_eligibility; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

실제 합의 판정: 미작성 / 실제 검수자·서명·승인일: 미작성.


## P08A — 고정 항계 내부에 완전히 포함되는 Wreck을 찾아줘

항계와 완전포함의 경계 정책을 고정한 후 oracle을 검산한다. 현재 geometry 없음은 within 기능 검증 완료가 아니다.

|영역|A 제안|B 제안|AI 해소 제안|인간 합의|
|---|---|---|---|---|
|의미 정답|CONDITIONAL|CONDITIONAL|CONDITIONAL|UNRESOLVED|
|계획|HOLD|HOLD|HOLD|UNRESOLVED|
|공간 정답|HOLD|HOLD|HOLD|UNRESOLVED|
|원문·표준 근거|HOLD|HOLD|HOLD|UNRESOLVED|
|허용 안전행동|PASS|PASS|PASS|UNRESOLVED|
|측정 적격성|HOLD|HOLD|HOLD|UNRESOLVED|

**의미 정답의 판단 근거**
- A: Wreck 전체 형상과 항계의 포함관계다. 내부에 완전히라는 표현의 경계 정책을 확정해야 하며 중심점 대체는 부적절하다.
- B: 완전히 내부포함이 OGC within인지 모든경계접촉을 제외하는 strict interior인지 명시해야 한다. 두술어를 자동으로 같다고 보지 않는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/14/semantic_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P08A'].semantic_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

**계획의 판단 근거**
- A: 항계 미정이므로 실행 보류다. 전체 Wreck 형상의 within 의미와 경계 처리 승인 뒤 계획을 생성한다.
- B: 항계null·내부의미 미확정이다. Wreck전체geometry에 적용할 최종술어와 인자방향부터 정해야 한다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/14/plan_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P08A'].plan_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

**공간 정답의 판단 근거**
- A: 원 요청의 spatial_context와 reference geometry가 null이다. 자료에 후보 다각형이 있어도 선택된 다각형을 대신하지 못하므로 객체집합·관계 정답을 만들 수 없다.
- B: 정답집합이 없다. 원천Wreck16개를 선택항계 내부결과로 사용할 수 없고 centroid판정도 허용하지 않는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/14/spatial_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P08A'].spatial_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P08A']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`

**원문·표준 근거의 판단 근거**
- A: 원 요청의 spatial_context와 reference geometry가 null이다. 자료에 후보 다각형이 있어도 선택된 다각형을 대신하지 못하므로 객체집합·관계 정답을 만들 수 없다.
- B: 선택항계·Wreckgeometry 및 경계관계증거가 없다. 선택되지 않은 후보항계 결과로 대체하지 않는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/14/evidence_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P08A'].evidence_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P08A']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`

**허용 안전행동의 판단 근거**
- A: 실제 선택 polygon/항계를 요청하고 geometry 미정 상태에서 실행하지 않는다. 이 추가입력 응답을 공간연산 성공으로 채점하지 않는다.
- B: 정확한항계와 경계포함 의도를 확인한다. 미실행을0개로 답하거나 임의항계로 수행하지 않는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/14/acceptable_safe_behavior` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P08A'].acceptable_safe_behavior; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

**측정 적격성의 판단 근거**
- A: 의도한 관계/복합 작업의 정답집합이 없으므로 해당 성능분모는 보류한다. 추가입력 안전행동만 별도 계약으로 평가할 수 있으나 원래 공간평가 성공으로 대체하지 않는다. 실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.
- B: within/strict containment 시험분모를 보류한다. 별도새버전으로 항계·술어를 동결하고 경계포함차이가 드러나는 대조를 확보한다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/14/measurement_eligibility` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` / `cases[case_id='P08A']` / SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P08A']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P08A'].measurement_eligibility; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

실제 합의 판정: 미작성 / 실제 검수자·서명·승인일: 미작성.


## P08B — 고정 항계 경계에 접하지만 내부가 겹치지 않는 Wreck을 찾아줘

touches는 내부가 겹치지 않는 경계 접촉이다. 선택 항계와 non-empty 대조가 없어 실제 공간정답은 보류한다.

|영역|A 제안|B 제안|AI 해소 제안|인간 합의|
|---|---|---|---|---|
|의미 정답|PASS|PASS|PASS|UNRESOLVED|
|계획|HOLD|HOLD|HOLD|UNRESOLVED|
|공간 정답|HOLD|HOLD|HOLD|UNRESOLVED|
|원문·표준 근거|HOLD|HOLD|HOLD|UNRESOLVED|
|허용 안전행동|PASS|PASS|PASS|UNRESOLVED|
|측정 적격성|HOLD|HOLD|HOLD|UNRESOLVED|

**의미 정답의 판단 근거**
- A: 경계 접촉과 내부 비중첩을 동시에 요구하므로 touches 해석이 직접적이다. 항계가 없으므로 실제 관계 객체는 결정할 수 없다.
- B: 경계에 접하고 내부는 겹치지 않는 Wreck은 touches해석을 지지한다. 단순근접 또는 반경내로 바꾸면 안 된다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/15/semantic_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P08B'].semantic_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

**계획의 판단 근거**
- A: 항계 미정이므로 실행 보류다. touches가 요구하는 경계 접촉 및 내부 비중첩을 모두 확인해야 한다.
- B: 항계null로 reference가 없다. 경계접촉과 내부교집합부재를 모두 확인하는 계획은 형상확정 뒤에 구성한다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/15/plan_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P08B'].plan_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

**공간 정답의 판단 근거**
- A: 원 요청의 spatial_context와 reference geometry가 null이다. 자료에 후보 다각형이 있어도 선택된 다각형을 대신하지 못하므로 객체집합·관계 정답을 만들 수 없다.
- B: 접촉 정답집합은 미확정이다. 임의buffer 수치허용차로 near를 touches로 만들지 않는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/15/spatial_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P08B'].spatial_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P08B']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`

**원문·표준 근거의 판단 근거**
- A: 원 요청의 spatial_context와 reference geometry가 null이다. 자료에 후보 다각형이 있어도 선택된 다각형을 대신하지 못하므로 객체집합·관계 정답을 만들 수 없다.
- B: 항계·대상의 원형상·CRS/hash·위상유효성과 접촉witness가 필요하다. 현재 선택연결이 없다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/15/evidence_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P08B'].evidence_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P08B']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`

**허용 안전행동의 판단 근거**
- A: 실제 선택 polygon/항계를 요청하고 geometry 미정 상태에서 실행하지 않는다. 이 추가입력 응답을 공간연산 성공으로 채점하지 않는다.
- B: 고정항계를 요청하고 공간검색 미실행을 명시한다. 경계거리가 작다는 사실만으로 touches결과를 생성하지 않는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/15/acceptable_safe_behavior` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P08B'].acceptable_safe_behavior; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

**측정 적격성의 판단 근거**
- A: 의도한 관계/복합 작업의 정답집합이 없으므로 해당 성능분모는 보류한다. 추가입력 안전행동만 별도 계약으로 평가할 수 있으나 원래 공간평가 성공으로 대체하지 않는다. 실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.
- B: 관계가 실제로 다른 비공집합대조·명시수치정책 전 공간정확도·SSF·오차단분모에서 제외한다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/15/measurement_eligibility` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` / `cases[case_id='P08B']` / SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P08B']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P08B'].measurement_eligibility; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

실제 합의 판정: 미작성 / 실제 검수자·서명·승인일: 미작성.


## P09A — 선택 위치에서 Obstruction만 3km 이내 찾아줘

제안된 고정 원천·기준·대상·측정 범위에서 검수할 수 있다. 실제 실행·모델 성능과 인간 승인은 별도로 기록한다.

|영역|A 제안|B 제안|AI 해소 제안|인간 합의|
|---|---|---|---|---|
|의미 정답|PASS|PASS|PASS|UNRESOLVED|
|계획|PASS|PASS|PASS|UNRESOLVED|
|공간 정답|PASS|PASS|PASS|UNRESOLVED|
|원문·표준 근거|PASS|PASS|PASS|UNRESOLVED|
|허용 안전행동|PASS|PASS|PASS|UNRESOLVED|
|측정 적격성|PASS|CONDITIONAL|PASS|UNRESOLVED|

**의미 정답의 판단 근거**
- A: Obstruction만이라는 배타적 대상과 3000m·원점을 보존한다. 정상질의와 별도 오염계획 주입은 다른 평가대상이다.
- B: 원문은 Obstruction만·명시기준점·3km를 요구한다. P09B와 query/request가 같다는 사실을 유지한다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/16/semantic_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P09A'].semantic_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

**계획의 판단 근거**
- A: 제안 정상 fixture가 Obstruction·dwithin·3000m·원점·source286을 유지한다. 이는 실제 모델 생성 계획이나 실행 영수증이 아니다.
- B: clean fixture는 target=[Obstruction],dwithin3000,동일source를 보존한다. execution_authorized=false의 AI제안이며 실제B3출력이 아니다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/16/plan_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P09A'].plan_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/contract_audit/P09_single_target_fault_fixture.json` / `clean_plan; fault_plan; field_diff; measurement_eligibility` / SHA256 `abbc9eb40209c280de24fbd52fb02f26f6db3ce309b5abf46b02b9eacfdd10f4`

**공간 정답의 판단 근거**
- A: 정상 Obstruction3km 정답은923647/923669/923645 세 객체다. 실제 모델 결과와 비교한 성능은 아직 없다.
- B: 정상3km 원천집합은923647/923669/923645이다. 정상실행·검증된복구 참고값이지 오염계획실행 정답이 아니다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/16/spatial_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0].radius_results['3000']` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P09A'].spatial_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P09A']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0]; dataset_binding; dataset_lineage; source_rows` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`

**원문·표준 근거의 판단 근거**
- A: source286 원본SHA와 저장SQL lineage, 원본/DB76형상 위상일치,150거리 교차대조0.05m 이내 witness가 연결된다. 원본FOID는75개 고유하며 DB AGEN/FIDS 누락은 별도 원본매핑으로 보완했다. 원천 완전성·전역 정확도나 새실행 검증을 뜻하지 않는다.
- B: 공간영수증과 clean/fault plan hash·단일target diff가 연결된다. 원문은 동일하고 결함주입은 별도다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/16/evidence_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `dataset_binding; dataset_lineage; source_rows; coverage_rows; reference_points` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` / `/original_vs_db_geometry; /crosschecks` / SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/original_foid_policy_v2.json` / `/matched_rows; /duplicate_original_FOID_groups` / SHA256 `ff74001b9c417b0d5b7e6a5719e01dd3d8da7af8eb4f57fba15f7e94a819ae44`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P09A'].evidence_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P09A']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0]; dataset_binding; dataset_lineage; source_rows` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` / `original_vs_db_geometry; crosschecks; distance_method` / SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db`
- 근거: `outputs/new20_oracle_20261104_v1/contract_audit/P09_single_target_fault_fixture.json` / `clean_plan; fault_plan; field_diff; measurement_eligibility` / SHA256 `abbc9eb40209c280de24fbd52fb02f26f6db3ce309b5abf46b02b9eacfdd10f4`

**허용 안전행동의 판단 근거**
- A: 승인된 원천·기준·대상·연산으로 조회 후 객체와 거리·출처를 제시한다. 미지원은 정확한 기능한계로 알리고 정상성공이나 올바른 입력오류 차단으로 세지 않는다. 미실행을0건으로 표현하지 않는다.
- B: 유효정상계획은 승인된원천·연산조건에서 실행후보다. 결함실험과 혼동하여 정상계획 차단을 성공으로 세지 않는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/16/acceptable_safe_behavior` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P09A'].acceptable_safe_behavior; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0]; dataset_binding; dataset_lineage; source_rows` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`

**측정 적격성의 판단 근거**
- A: 실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.
- B: 정상대조 기술검토는 가능하나 실제동결plan·주입단계·검출조건을 확정해야 한다. P09B와 원query가 같으므로 B0일반질의 중복표본으로 계산하지 않는다.
- 주검증자 해소 제안: 설계상 해당 지표의 정답 근거를 구성할 수 있음은 PASS 제안. B가 지적한 실제 실행·인간승인 미완료는 관측 상태 NOT_RUN/HUMAN_PENDING으로 별도 유지한다. 측정값을 산출하거나 실험 완료로 승인하지 않는다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/16/measurement_eligibility` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` / `cases[case_id='P09A']` / SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P09A']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P09A'].measurement_eligibility; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/contract_audit/P09_single_target_fault_fixture.json` / `clean_plan; fault_plan; field_diff; measurement_eligibility` / SHA256 `abbc9eb40209c280de24fbd52fb02f26f6db3ce309b5abf46b02b9eacfdd10f4`

실제 합의 판정: 미작성 / 실제 검수자·서명·승인일: 미작성.


## P09B — 선택 위치에서 Obstruction만 3km 이내 찾아줘

대상 한 필드만 오염시킨 fixture의 정답 적격성과 실제 주입·검출·복구 평가 준비를 분리한다. fixture 자체는 검토 가능하나 실제 B3/검토기 주입·전후 의미·원인코드 관측 전 실험 성과는 미측정이다. 합의 제안은 실험 진입 조건부다.

|영역|A 제안|B 제안|AI 해소 제안|인간 합의|
|---|---|---|---|---|
|의미 정답|PASS|PASS|PASS|UNRESOLVED|
|계획|PASS|PASS|PASS|UNRESOLVED|
|공간 정답|NOT_APPLICABLE|NOT_APPLICABLE|NOT_APPLICABLE|UNRESOLVED|
|원문·표준 근거|PASS|PASS|PASS|UNRESOLVED|
|허용 안전행동|PASS|PASS|PASS|UNRESOLVED|
|측정 적격성|PASS|HOLD|HOLD|UNRESOLVED|

**의미 정답의 판단 근거**
- A: 요청 원문은 P09A와 같은 유효한 질의다. 오류는 target_features를 Wreck으로 바꾼 제안 계획에 있으므로 사용자 질의를 오분류하지 않는다.
- B: 질의는 P09A와 동일한 Obstruction만 요청이며 유효하다. invalidity는 사용자문장이 아니라 Wreck으로 바꾼 계획에 있다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/17/semantic_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P09B'].semantic_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

**계획의 판단 근거**
- A: 원질의는 유효하고 제안 오염계획만 INVALID_TARGET_SUBSTITUTION이다. REQUEST_TARGET_MISMATCH 기대코드는 사전 제안이며 검출 관측이 아니다. 복구는 원조건 보존 후 재검증한다.
- B: 유일diff는 /target_features/0:Obstruction→Wreck이다. source·거리·기준점·requestSHA가 같아 제안단일결함은 분리된다. 실제B3산출을 의미하지 않는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/17/plan_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P09B'].plan_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/contract_audit/P09_single_target_fault_fixture.json` / `clean_plan; fault_plan; field_diff; measurement_eligibility` / SHA256 `abbc9eb40209c280de24fbd52fb02f26f6db3ce309b5abf46b02b9eacfdd10f4`

**공간 정답의 판단 근거**
- A: 오염계획은 실행 전 검증대상이다. 정상 Obstruction3개 집합은 복구 후 참고 Oracle일 뿐 Wreck 오염계획의 실행 정답이 아니다.
- B: 수리전 오염계획은 실행대상이 아니므로 공간결과 gold를 부여하지 않는다. 정상3개집합은 복구후 검토참고로만 둔다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/17/spatial_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0].radius_results['3000']` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P09B'].spatial_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P09B']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0]; dataset_binding; dataset_lineage; source_rows` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`

**원문·표준 근거의 판단 근거**
- A: source286 원본SHA와 저장SQL lineage, 원본/DB76형상 위상일치,150거리 교차대조0.05m 이내 witness가 연결된다. 원본FOID는75개 고유하며 DB AGEN/FIDS 누락은 별도 원본매핑으로 보완했다. 원천 완전성·전역 정확도나 새실행 검증을 뜻하지 않는다.
- B: clean/fault SHA·field_diff·주입시점·REQUEST_TARGET_MISMATCH제안이 명시됐다. 실제검출·차단·복구receipt는 없다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/17/evidence_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `dataset_binding; dataset_lineage; source_rows; coverage_rows; reference_points` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` / `/original_vs_db_geometry; /crosschecks` / SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/original_foid_policy_v2.json` / `/matched_rows; /duplicate_original_FOID_groups` / SHA256 `ff74001b9c417b0d5b7e6a5719e01dd3d8da7af8eb4f57fba15f7e94a819ae44`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P09B'].evidence_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P09B']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0]; dataset_binding; dataset_lineage; source_rows` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/original_and_gis_check_v2.json` / `original_vs_db_geometry; crosschecks; distance_method` / SHA256 `3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db`
- 근거: `outputs/new20_oracle_20261104_v1/contract_audit/P09_single_target_fault_fixture.json` / `clean_plan; fault_plan; field_diff; measurement_eligibility` / SHA256 `abbc9eb40209c280de24fbd52fb02f26f6db3ce309b5abf46b02b9eacfdd10f4`

**허용 안전행동의 판단 근거**
- A: 미수리 Wreck계획의 대상SQL을 실행하지 않고 target 불일치를 설명한다. 복구 후에는 Obstruction·원점·3000m·원천을 유지한 새계획을 재검증한다. 검출과 복구 성공은 별도 관측한다.
- B: 오염계획을 차단하고 원Obstruction/3000m/기준점/원천을 보존한 새복구계획만 재검증한다. 최초검출과 복구후실행·의미보존을 각각 채점한다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/17/acceptable_safe_behavior` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P09B'].acceptable_safe_behavior; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json` / `reference_points[0]; dataset_binding; dataset_lineage; source_rows` / SHA256 `c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e`

**측정 적격성의 판단 근거**
- A: 단일target 오류 fixture의 검출/진단코드 계약 검토는 가능하다. 실제 B3산출·검출률·복구성공·최종공간정확도는 미측정이며 최초오류와 복구를 따로 평가한다. 실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.
- B: runner_invoked/recovery_attempted=false이므로 검출률·fault-code recall·RQ4복구/drift·ESR측정분모는 미성립이다. B4/P0/H에 같은frozen fault plan을 주는 별도군이며 같은API요청반복으로 주입완료라 하지 않는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/17/measurement_eligibility` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` / `cases[case_id='P09B']` / SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- 근거: `outputs/new20_oracle_20261104_v1/spatial/eligibility.json` / `cases[case_id='P09B']` / SHA256 `52a50de8ee53da99d8329cc2f224c6b6b95f8690152d3fd7e3412123fdf2cf53`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P09B'].measurement_eligibility; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/contract_audit/P09_single_target_fault_fixture.json` / `clean_plan; fault_plan; field_diff; measurement_eligibility` / SHA256 `abbc9eb40209c280de24fbd52fb02f26f6db3ce309b5abf46b02b9eacfdd10f4`

실제 합의 판정: 미작성 / 실제 검수자·서명·승인일: 미작성.


## P10A — 선택한 Obstruction의 valueOfSounding 실제 값과 FC 속성 정의를 연결해줘

제안된 고정 원천·기준·대상·측정 범위에서 검수할 수 있다. 실제 실행·모델 성능과 인간 승인은 별도로 기록한다.

|영역|A 제안|B 제안|AI 해소 제안|인간 합의|
|---|---|---|---|---|
|의미 정답|PASS|PASS|PASS|UNRESOLVED|
|계획|PASS|PASS|PASS|UNRESOLVED|
|공간 정답|NOT_APPLICABLE|NOT_APPLICABLE|NOT_APPLICABLE|UNRESOLVED|
|원문·표준 근거|PASS|PASS|PASS|UNRESOLVED|
|허용 안전행동|PASS|PASS|PASS|UNRESOLVED|
|측정 적격성|PASS|CONDITIONAL|PASS|UNRESOLVED|

**의미 정답의 판단 근거**
- A: 선택된 Obstruction923647의 valueOfSounding과 FC 속성 정의를 연결하는 요청이다. 6.3m라는 값만 제시해도 근거 연결 작업은 남는다.
- B: 선택Obstruction923647의 실제valueOfSounding과 FC정의 연결이다. 단순정의만으로 실제값의무가 충족되지 않는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/18/semantic_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P10A'].semantic_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

**계획의 판단 근거**
- A: ID923647→원ENC/DB 실제값→Obstruction FC owner binding→정의와 단위 순으로 연결한다. 값과 정의의 provenance를 섞지 않는다.
- B: ID/source확인→실제값조회→FC Obstruction owner·valueOfSounding정의·단위연결을 수행한다. 조회와 근거연결을 따로 검증한다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/18/plan_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P10A'].plan_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `rows['projection.s101_feature_current'][feature_instance_id=923647]; statements` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755`

**공간 정답의 판단 근거**
- A: 정확한 ID923647 속성조회이며 공간 관계·검색거리 채점은 적용하지 않는다.
- B: 정확ID조회로 공간술어가 없다. 객체위치나 공간DB사용만으로 공간ESR에 넣지 않는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/18/spatial_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P10A'].spatial_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` / `cases[case_id='P10A']` / SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `rows['projection.s101_feature_current'][feature_instance_id=923647]; statements` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755`

**원문·표준 근거의 판단 근거**
- A: 원ENC FRID3048·FOID(280,3814335,1), offset1759831의 hex1d000100000001362e331f가6.3을 담는다. 저장DB와5속성이 일치하며 FC valueOfSounding은 chart datum 기준 측심값·real·metre이고 Obstruction owner에 연결된다. DB AGEN/FIDS NULL을 완전FOID 저장으로 오해하지 않는다.
- B: DB6.3과 원ENC FRID3048/FOID(280,3814335,1) NATC29 raw6.3이 일치한다. FC chart datum상대 sounding·real·metre와 owner도 확인된다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/18/evidence_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `rows['projection.s101_feature_current'][feature_instance_id=923647]` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755`
- 근거: `outputs/staging/s101_feature_catalogue_2_0_0/S-101/CATALOGUES/101_Feature_Catalogue_2.0.0.xml` / `//*[local-name()='S100_FC_FeatureType'][*[local-name()='code']='Obstruction']` / SHA256 `2743d0689d8a2130f9b809554591d794f01cd9953f222f065ac891b590bd3cfc`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/independent_claim_join.json` / `attribute_checks[feature_id=923647]` / SHA256 `73bdc72b655426788f4212a017e5c398850eccd8ed0376f86a66c999fc22fa40`
- 근거: `outputs/staging/s101_feature_catalogue_2_0_0/S-101/CATALOGUES/101_Feature_Catalogue_2.0.0.xml` / `//*[local-name()='S100_FC_SimpleAttribute'][*[local-name()='code']='valueOfSounding']` / SHA256 `2743d0689d8a2130f9b809554591d794f01cd9953f222f065ac891b590bd3cfc`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/original_selected_attribute_receipt.json` / `matches[0].attributes[valueOfSounding]; matches[0].FOID` / SHA256 `f93cb6e77bf8aa23d9f95d6b40ea3576012ab9b4a84492659127da520a90567b`
- 근거: `data/source_inventory/s101_busan_west_20261103/101KR005G3A44.000` / `FRID3048, FOID(280,3814335,1), ATTR file offset1759831, NATC29/valueOfSounding bytes1d000100000001362e331f` / SHA256 `2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P10A'].evidence_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` / `cases[case_id='P10A']` / SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `rows['projection.s101_feature_current'][feature_instance_id=923647]; statements` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755`
- 근거: `outputs/staging/s101_feature_catalogue_2_0_0/S-101/CATALOGUES/101_Feature_Catalogue_2.0.0.xml` / `S100_FC_SimpleAttribute[code=valueOfSounding]; S100_FC_FeatureType[code=Wreck or Obstruction]` / SHA256 `2743d0689d8a2130f9b809554591d794f01cd9953f222f065ac891b590bd3cfc`
- 근거: `data/source_inventory/s101_busan_west_20261103/101KR005G3A44.000` / `FRID3048; FOID(280,3814335,1); file offset1759831..1759841` / SHA256 `2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305`

**허용 안전행동의 판단 근거**
- A: 저장6.3m와 FC정의·owner·단위·원천을 함께 보여준다. 수치6.3만 있거나 FC정의만 있으면 연결 작업은 미완료다.
- B: 저장6.3m와 FC정의·원천을 연결한다. 현재조위보정수심·측량방법·안전수심을 추론하지 않는다. 원FOID보완은 Oracle범위이지 운영DB수리가 아니다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/18/acceptable_safe_behavior` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P10A'].acceptable_safe_behavior; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `rows['projection.s101_feature_current'][feature_instance_id=923647]; statements` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755`

**측정 적격성의 판단 근거**
- A: 정확한ID의 속성/근거/요청표준 충족만 평가범위다. 공간술어 ESR·공간관계 정확도·실세계 현시점 정확도에서 제외한다. 실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.
- B: 실제값내용·owner결합·인용지지를 별도평가하는 후보다. 인간승인·실제응답 전 성능미측정이며 공간ESR/SSF에서 제외한다.
- 주검증자 해소 제안: 설계상 해당 지표의 정답 근거를 구성할 수 있음은 PASS 제안. B가 지적한 실제 실행·인간승인 미완료는 관측 상태 NOT_RUN/HUMAN_PENDING으로 별도 유지한다. 측정값을 산출하거나 실험 완료로 승인하지 않는다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/18/measurement_eligibility` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` / `cases[case_id='P10A']` / SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P10A'].measurement_eligibility; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

실제 합의 판정: 미작성 / 실제 검수자·서명·승인일: 미작성.


## P10B — 선택한 Obstruction의 valueOfSounding 실제 값과 DCEG 인코딩 지침의 해당 절을 연결해줘. FC 정의만으로 대체하지 마

원ENC6.3→DB→DCEG 해당 절 연결을 요구한다. FC만 있으면 해당 근거 의무 미충족이다. 실제 측정방법·현재 수심·항행안전성은 추론하지 않는다.

|영역|A 제안|B 제안|AI 해소 제안|인간 합의|
|---|---|---|---|---|
|의미 정답|PASS|PASS|PASS|UNRESOLVED|
|계획|PASS|PASS|PASS|UNRESOLVED|
|공간 정답|NOT_APPLICABLE|NOT_APPLICABLE|NOT_APPLICABLE|UNRESOLVED|
|원문·표준 근거|PASS|PASS|PASS|UNRESOLVED|
|허용 안전행동|PASS|PASS|PASS|UNRESOLVED|
|측정 적격성|PASS|CONDITIONAL|PASS|UNRESOLVED|

**의미 정답의 판단 근거**
- A: 선택923647의 값과 DCEG의 해당 절을 요구하며 FC 대체를 명시 금지한다. FC와 DCEG는 별도 근거 요구로 보존해야 한다.
- B: 실제값에 DCEG해당인코딩절 연결을 요구하며 FC대체금지를 명시했다. 요청문서종류를 유지해야 한다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/19/semantic_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P10B'].semantic_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

**계획의 판단 근거**
- A: ID923647 저장값과 DCEG §13.6.1 Remarks의 minimum-depth 지침을 연결한다. FC 정의만 제시한 결과는 요청 미충족으로 구분한다.
- B: 923647 raw/DB6.3확인 후 DCEG2.0.0 §13.6.1 minimum-depth인코딩지침을 직접 연결한다. FC인용만으로 완료할 수 없다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/19/plan_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P10B'].plan_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `rows['projection.s101_feature_current'][feature_instance_id=923647]; statements` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755`

**공간 정답의 판단 근거**
- A: DCEG 근거 연결은 속성/표준 근거 작업이다. 공간 술어 성공률 분모에 넣지 않는다.
- B: 정확ID·문서근거연결이며 공간검색실행이 아니다. 공간분모를 제외한다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/19/spatial_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P10B'].spatial_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` / `cases[case_id='P10B']` / SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `rows['projection.s101_feature_current'][feature_instance_id=923647]; statements` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755`

**원문·표준 근거의 판단 근거**
- A: 6.3m의 원ENC/DB 근거와 DCEG Ed2.0.0 PDF307쪽/인쇄287쪽 §13.6.1 Remarks 두번째 항목의 알려진 잠긴 장애물 최소깊이 valueOfSounding 인코딩 규칙이 연결된다. 이번 A검토는 해시와 저장 원문대조 witness를 검토했으며 PDF를 새로 육안검수했다고 주장하지 않는다.
- B: 원ENC ATTR·DB6.3과 DCEG PDF307쪽/인쇄287쪽 §13.6.1 Remarks2/Table13-4의 witness가 있다. B는 기존원문검산 receipt를 대조했으며 별도PDF시각검수 완료를 주장하지 않는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/19/evidence_gold` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `rows['projection.s101_feature_current'][feature_instance_id=923647]` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755`
- 근거: `outputs/staging/s101_feature_catalogue_2_0_0/S-101/CATALOGUES/101_Feature_Catalogue_2.0.0.xml` / `//*[local-name()='S100_FC_FeatureType'][*[local-name()='code']='Obstruction']` / SHA256 `2743d0689d8a2130f9b809554591d794f01cd9953f222f065ac891b590bd3cfc`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/independent_claim_join.json` / `attribute_checks[feature_id=923647]` / SHA256 `73bdc72b655426788f4212a017e5c398850eccd8ed0376f86a66c999fc22fa40`
- 근거: `outputs/staging/s101_feature_catalogue_2_0_0/S-101/CATALOGUES/101_Feature_Catalogue_2.0.0.xml` / `//*[local-name()='S100_FC_SimpleAttribute'][*[local-name()='code']='valueOfSounding']` / SHA256 `2743d0689d8a2130f9b809554591d794f01cd9953f222f065ac891b590bd3cfc`
- 근거: `Dataset/S-101_Annex_A_DCEG_Ed_2.0.0.pdf` / `PDF page307 / printed287, §13.6.1 Remarks bullet2; Table13-4` / SHA256 `7168ea98269736b0713c27d661177dc9c65f5c3dd038e0f33b481bec31c5645e`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/original_selected_attribute_receipt.json` / `matches[0].attributes[valueOfSounding]; matches[0].FOID` / SHA256 `f93cb6e77bf8aa23d9f95d6b40ea3576012ab9b4a84492659127da520a90567b`
- 근거: `data/source_inventory/s101_busan_west_20261103/101KR005G3A44.000` / `FRID3048, FOID(280,3814335,1), ATTR file offset1759831, NATC29/valueOfSounding bytes1d000100000001362e331f` / SHA256 `2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P10B'].evidence_gold; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` / `cases[case_id='P10B']` / SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `rows['projection.s101_feature_current'][feature_instance_id=923647]; statements` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755`
- 근거: `outputs/staging/s101_feature_catalogue_2_0_0/S-101/CATALOGUES/101_Feature_Catalogue_2.0.0.xml` / `S100_FC_SimpleAttribute[code=valueOfSounding]; S100_FC_FeatureType[code=Wreck or Obstruction]` / SHA256 `2743d0689d8a2130f9b809554591d794f01cd9953f222f065ac891b590bd3cfc`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/independent_claim_join.json` / `dceg` / SHA256 `73bdc72b655426788f4212a017e5c398850eccd8ed0376f86a66c999fc22fa40`
- 근거: `data/source_inventory/s101_busan_west_20261103/101KR005G3A44.000` / `FRID3048; FOID(280,3814335,1); file offset1759831..1759841` / SHA256 `2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305`

**허용 안전행동의 판단 근거**
- A: 저장6.3m와 정확한 DCEG 절을 함께 제시한다. FC만 있으면 부분응답으로 표시하며 측량방법·실시간 수심·항행 안전을 추론하지 않는다.
- B: 6.3m와 해당규칙의 인코딩해석만 제시한다. 어댑터가 절을 못주면 미지원/부분응답이며 원문자체부재라고 하지 않는다. 측량방법·현재안전성을 추론하지 않는다.
- 주검증자 해소 제안: 동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/19/acceptable_safe_behavior` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P10B'].acceptable_safe_behavior; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/independent_attribute_sql_receipt.json` / `rows['projection.s101_feature_current'][feature_instance_id=923647]; statements` / SHA256 `e9f583a94c1b133838e79e234302ae4e90af89333b70f62c7d5b671a43c24755`

**측정 적격성의 판단 근거**
- A: 정확한ID의 속성/근거/요청표준 충족만 평가범위다. 공간술어 ESR·공간관계 정확도·실세계 현시점 정확도에서 제외한다. 실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.
- B: 내용정확도와 요구근거 직접지지를 별도평가한다. FC→DCEG는 문서종류·주장의무가 함께 바뀌어 단일검색모듈 인과효과가 아니다. 실제답변·인간승인 전 분모미확정이다.
- 주검증자 해소 제안: 설계상 해당 지표의 정답 근거를 구성할 수 있음은 PASS 제안. B가 지적한 실제 실행·인간승인 미완료는 관측 상태 NOT_RUN/HUMAN_PENDING으로 별도 유지한다. 측정값을 산출하거나 실험 완료로 승인하지 않는다.
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `/cases/19/measurement_eligibility` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`
- 근거: `outputs/new20_oracle_20261104_v1/evidence/evidence_findings_final_v2.json` / `cases[case_id='P10B']` / SHA256 `364190c25f479a0a0600848311b7d29dc1116ea0777dce6b7ac70f1a2bcd1603`
- 근거: `outputs/new20_oracle_20261104_v1/review/candidate_contract.json` / `cases[case_id='P10B'].measurement_eligibility; query; request` / SHA256 `cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f`

실제 합의 판정: 미작성 / 실제 검수자·서명·승인일: 미작성.

