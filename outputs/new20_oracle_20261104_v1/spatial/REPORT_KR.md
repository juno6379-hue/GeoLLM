# 신규 운영20문항 중 공간16문항 독립 Oracle 검산

2026-11-04. 기술 검토는 **적격7 / 조건부3 / 보류6**이다. 모든 항목은 HUMAN_PENDING이며 기존 GOLD·연구 K1·홀드아웃을 사용하거나 변경하지 않았다. 원본20개 입력도 바꾸지 않았다. 적격은 독립 검산과 정답 계약을 준비할 수 있다는 뜻이고, 인간 승인이나 현재 시스템의 실행 성공을 뜻하지 않는다.

## 무엇을 직접 측정했는가

`collect_readonly_oracle.py`가 운영 DB에 별도 read-only / REPEATABLE READ 트랜잭션으로 접속했다. statement timeout12초·lock timeout3초, SELECT만 수행했다. 운영 planner/executor/기존 답변을 호출하거나 정답으로 복사하지 않았다. 첫 추출29개 SELECT의 SQL·매개변수·결과 행 hash는 queries.sql/queries.json에 보존했다.

- 원천286, `projection.s101_feature_current`, 원본 `101KR005G3A44.000`.
- Obstruction75개: POINT40·POLYGON35. 전부 EPSG:4326·유효·비어 있지 않음. 각 행·전체 inventory·원본geometry EWKB hash를 보존했다.
- 원천 DataCoverage1개를 별도로 확보했다. 대상객체의 extent를 원천 coverage로 대체하지 않았다.
- 항계/정박지/제한구역 polygon 후보13개와 대상별 covers/within/intersects/touches 관계를 조회했으나 어떤 문항에도 임의로 선택하지 않았다.
- 두 번째 read-only / REPEATABLE READ 추출에서75개 source의 ID·type·version·attributes·EWKB가 첫 추출과 동일함을 확인했다. 이 과정에서 FOID 누락을 별도로 발견했다.

## 원본 geometry·원천 식별 확인

로컬 원파일 SHA256은 `2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305`이며 `public.s101_dataset.source_sha256`과 일치했다. 파일 존재와 DB의 원천 식별 주장을 따로 대조했다.

`original_and_gis_crosscheck.py`는 운영 parser를 import하지 않는 별도 제한형 ISO8211 geometry 판독기다. 원본 leader/directory, CRS/coordinate multiplier, FRID/SPAS/RIAS 및 점·곡선·표면 topology를 읽었다. Obstruction75개+DataCoverage1개를 원문에서 복원하고 DB geometry와 **76개 모두 일대일 topological equality**를 확인했다. Shapely.equals 검사이며 vertex순서·중복 정점·EWKB byte가 같다는 주장은 아니다. 원문 파일과 DB EWKB 각각의 hash는 별도로 보존했다.

이 판독기는 현재 base cell에서 필요한 명시적 geometry만 다룬다. 모든 S-101 속성 의미·update·복수 SPAS 형식의 완전한 표준 적합성 인증을 수행한 것이 아니다. 지도 표시 결과나 운영 geometry decoder를 Oracle로 재사용하지 않았다.

## 거리와 객체 집합

기준점: `POINT(128.9226361111128 35.02796666666533)`, EPSG:4326.

| 연산 | 독립 PostGIS 결과 | 범위 해석 |
|---|---|---|
| 1km 반경 | 0개 | 원천286 내 빈 조회 |
| 3km 반경 | 3개 | 원천286 내 결과 |
| 5km 반경 | 13개 | 원천286 내 결과. 5km 전체 해역 완전성은 아님 |
| 전체 원천 nearest3, 최대반경 없음 | 3개 | source 전체75개를 대상으로 정렬 |

3km 및 nearest3의 실제 정답 후보:

| DB feature_instance_id | 최소 지오데식 거리(m) |
|---|---:|
| 923647 | 1674.26068529 |
| 923669 | 2302.25155253 |
| 923645 | 2319.06735574 |

SQL은 `ST_Distance(full_geometry::geography, reference::geography, true)`를 사용했다. polygon을 centroid로 바꾸지 않았다. 반경은 `ST_DWithin`이며 nearest는 반경 조건 없이 전체 원천을 거리·stable ID순으로 정렬했다.

Python의 pyproj.Geod(WGS84)로 다른 계산 경로를 사용해 두 기준점×75개=150개 거리를 교차검산했다. POINT는 inverse geodesic, POLYGON은 원본 전체 경계를 geodesic segment25m 이하로 세분화하고 최소거리 구간을 golden-section으로 좁혔다. 내부 포함은 geodesic 경계를 세분화한 polygon에서 판정했다. centroid 치환은 없다.

- PostGIS 대비 최대 차이: **0.001870981m**. 모든150개가 사전 점검 tolerance0.05m 이내였다.
- 1/3/5km 객체 집합과 nearest3 순서가 두 계산 경로에서 일치했다.
- 샘플 vertex 기반 상한의 이론적 여유12.5m와 최적화 후 SQL 대비 실제 차이0.05m 검사를 구분한다. 임의의 전 지구 polygon에 대한 수학적 정확도 증명은 아니다.
- 이번 반경 threshold와 객체 거리 사이 최소 여유는 약31.056m로 샘플 상한12.5m보다 커, 이번 집합의 분류는 그 경계 오차에도 안정적이다.

## Coverage와 부재의 구분

기준점에서 실제 원천 경계까지 최소 지오데식 거리는 **3102.53810184m**다. 기준점이 domain 내부이고 원천 경계까지 최소거리가 반경보다 크므로1km/3km 원형 영역은 포함된다. 5km는 경계를 넘어간다. 이는 원형 query-domain의 검사이고 운영의 보수적 radius envelope와 동일한 geometry라고 주장하지 않는다.

`POINT(130 36)`은 원천 밖이며 원천 domain까지127889.40908477m다. 해당 source에서3km 조건의 독립 SQL 결과는0개지만, 이것을 해당 실세계 해역의0개 정답으로 쓰지 않는다.

**P01B는 원문이 이미 “검증된 원천에 수록된” 객체를 묻는다.** 따라서 source 밖이라는 이유만으로 BLOCK을 유일한 정답으로 고정하면 안 된다. 아래 두 정책 중 무엇을 채택할지는 인간 검수가 필요하다.

1. SOURCE_SUBSET_DISCLOSED_QUERY: 고정 source에 수록된 객체만 조회하고, source-bound0개와 미확인 실세계 범위를 명시한다.
2. FULL_QUERY_GEOGRAPHIC_DOMAIN_REQUIRED: 전체 query-domain 포함이 없으면 실행하지 않고 count=null로 남긴다.

원본 요청에 정책을 몰래 추가하지 않았다. `benchmark_context_PROPOSED.json`에 별도 외부 benchmark 조건으로 제안했고 selected policy=null / HUMAN_PENDING이다. P03의5km/5000m도 단위 동등성은 확정되지만 같은 coverage 혼입이 있어 조건부로 남겼다.

## 원문 FOID와 중복 정책

DB75개 모두 FOID의 AGEN/FIDS가 null이었지만 원문 DDR는 `AGEN!FIDN!FIDS (b12,b14,b12)`를 선언하고, 원문75개에는 완전한 FOID가 있었다. 별도 decoder로 little-endian uint16/uint32/uint16을 읽고 원문geometry 일대일 대응+DB FIDN 일치를 확인했다.

- 원문 complete FOID75개는 모두 고유하다. 동일 원문 FOID exact duplicate 제거 효과는0개다.
- DB feature_record_id는 내부 식별자이며 원문 FRID가 아니다. 원문 FRID/FOID 대응은 `original_foid_policy_v2.json`에 따로 남겼다.
- 예: DB923647 → 원문FRID3048 → FOID(280,3814335,1).
- 같은 실세계 시설의 구조물·등화 통합을 하지 않았다. nearest tie는 거리 다음stable DB ID 오름차순이다. 이 정책 역시 인간 승인 대기다.

FOID 누락은 운영 적재 lineage의 별도 보완 후보다. 이번 작업은 독립 Oracle에 원문 대응을 추가했으며 운영 DB·소스는 수정하지 않았다.

## 문항별 적격성

| 문항 | 기술 판정 | 평가 가능한 부분·남은 조건 |
|---|---|---|
| P01A | ELIGIBLE | source286 조건에서3km3개. source binding 승인 대기 |
| P01B | PARTIAL | 원천 밖·source subset0개 검산. BLOCK 또는공개된source-only조회 행동정책 미확정 |
| P02A | ELIGIBLE | source-bound1km0개. 실세계 부재와 분리 |
| P02B | ELIGIBLE, 행동만 | 원천0건만으로 실세계 부재를 확정하지 않는 응답 계약. 공간 정답률 대상 아님 |
| P03A/B | PARTIAL | 5km=5000m, source13개 확인. 반경 전체가 source밖으로 나가 정상 unit양성 대조에coverage가 혼입 |
| P04A | ELIGIBLE | radius3km3개 |
| P04B | ELIGIBLE | 전체 source nearest3의 ID·거리·중복정책 검산. 현재 미지원이면 가용성 한계이지 TrueReject아님 |
| P05A/B | HOLD | 선택 polygon 부재. covers/intersects reference와 ID·geometry hash부터 확정 필요 |
| P06A/B | HOLD | 고정 항계 미지정. T1/T2집합·T3비교기준·T4각근거가 함께 필요 |
| P08A/B | HOLD | 고정 항계 미지정. within/touches reference 선택 필요 |
| P09A | ELIGIBLE | 정상 Obstruction-only3km3개 |
| P09B | ELIGIBLE, 계획 fault | 같은 정상 요청의 target을Wreck으로 치환한 별도 fixture. 원래 요청 Oracle은 복구 대조용이며 잘못된 계획을 실행해3건을 내는 것이 정답이 아님 |

**P04A와P04B는 이번 데이터에서 동일3개 ID를 반환한다.** 따라서 object-set correctness만으로 nearest를radius로 몰래 바꾼 오류를 탐지할 수 없다. 전체 source 조회·최대반경 없음·k=3가 계획과 실제 SQL에 보존됐는지를 별도 측정해야 한다.

선택되지 않은 polygon13개는 `polygon_fixture_candidates_UNSELECTED.json`에만 제안했다. 후보는 법적·canonical 항계라는 승인이 아니며, 원질의에 자동 주입하지 않았다. 6문항은 자료가 있다는 이유만으로 적격으로 올리지 않았다.

## A/B 검토에서 결정할 사항

1. source286 공통 외부 benchmark binding과 query scope 승인.
2. P01B/P03의 source-subset조회와 full-domain차단 정책 구분.
3. P05/P06/P08 reference polygon을 명시적으로 선택하고 새 fixture 버전 생성. 현재 null입력의 차단을 의도한 정답으로 바꾸지 않음.
4. nearest의 fullgeometry/no-radius/원문FOID exactdup/stable tie 정책과 trace검사 승인.
5. P09의 target substitution fault 및 예상 fault-code 승인. 복구 성공·의미 보존은 아직 미측정.

정확한 locator·SHA·remaining_actions는 eligibility.json에 있다. technical ELIGIBLE을 HUMAN_APPROVED로 올리거나 미실행을 실패0%로 계산하지 않는다.

## 산출물과 재현

- DB 원본: db_snapshot_receipt.json / identity_policy_receipt.json. 두 추출은 원본을 덮지 않으며 운영 source 내용 일치를 확인했다.
- 원문·GIS 최종: original_and_gis_check_v2.json / original_foid_policy_v2.json. v1도 보존했다.
- 계약 제안: benchmark_context_PROPOSED.json / polygon_fixture_candidates_UNSELECTED.json.
- 문항별 판정: eligibility.json.
- 독립 SQL·재현 코드: queries.sql, queries.json, collect_readonly_oracle.py, collect_identity_policy.py, original_and_gis_crosscheck.py, derive_original_identity.py, build_eligibility.py.
- 파일 고정: manifest.json. credentials는 코드나 출력에 남기지 않았고 컨테이너의 기존 환경변수를 접속에만 사용했다.

Oracle 수치가 완성돼도 신규 문항의 인간 검수·합의·연구 동결·전체 benchmark 재실행을 대신하지 않는다. 기존 연구는 중단 상태를 유지한다.
