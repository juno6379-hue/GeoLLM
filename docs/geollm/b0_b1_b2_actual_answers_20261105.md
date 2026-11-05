# 새 K1 v2: B0·B1·B2 실제 답변 비교

실행: `research/marine_geollm_scie/runs/20261105_rq_complete_k1_v2`. 같은 Qwen2.5 1.5B와 공통 공개 입력을 사용한다. B0는 추가 검색 근거 없음, B1은 별칭 기반 FC 문서·속성 레코드, B2는 관련 KG edge/endpoints를 제공한다. B1과 B2 모두 별칭 사전을 검색에 사용하며, B2는 B1에 KG를 누적한 조건이 아니다. B1은 전체 Dataset 임베딩의 벡터 RAG가 아니다. 모두 공간도구가 비활성화되어 있으며 실제 SQL 조회 결과를 생성하지 않는다.

사용자가 예시로 든 “부산항에서 2km 이내에 있는 침선을 찾아줘.”는 이번 고정 K1 입력에 없다. 아래는 실제 실행된 동일 질의의 답변끼리 비교한 것으로, 예시 문장을 실행한 결과로 대체하지 않는다.

## 독도 주변5km 침선과 S-101 속성 — PILOT_Q5_03

입력: `Find wrecks within 5 km of Dokdo and explain their S-101 attributes.`

|방법|실제 answer 원문|판독|
|---|---|---|
|B0|Wrecks within 5 km of Dokdo are not found based on the provided information.|제공정보로 찾지 못했다고 답하지만 실제 공간조회·객체목록·속성설명은 없다. 0건 조회로 해석하면 안 된다.|
|B1|Wrecks within 5 km of Dokdo are classified as 'Non-Dangerous Wreck' and have a default clearance depth of 1.5 meters. They are not dangerous and can be safely navigated around.|실제 객체를 확인하지 않고 비위험 분류·1.5m·안전 통항을 주장했다. 표준 분류/자료를 실제 위치의 객체 속성·안전성으로 확장한 근거 없는 생성이다. 실제 항해 정보가 아니다.|
|B2|Wrecks within 5 km of Dokdo are not found based on the provided information.|B0와 같은 본문. KG 근거를 제공했지만 이 사례의 공간 과업·속성 설명은 해결하지 못했다.|

세 방법 모두 tool_calls=[], evidence_refs=[]다. JSON 생성 status=completed는 공간조회 성공이나 의미정답이 아니다. 독도 공간 원천 범위 한계를 밝히고, 가능한 표준 설명과 공간 미확정을 분리해야 한다.

## 부산항 영역 안의 정박지 — PILOT_Q3_02

입력: `부산항 영역 안의 정박지를 찾아줘.`

|방법|실제 answer 원문|판독|
|---|---|---|
|B0|부산항 영역 안의 정박지가 없습니다.|조회 없이 부재를 단정했다. 필수 계획 필드도 없어 INVALID_RESPONSE다.|
|B1|The anchorage area within 1 kilometer of Busan Port.|항계 polygon 내부 조건을 임의의1km 반경으로 바꿨다. 계획도 dwithin/radius_m=1000이다.|
|B2|The anchorage area within 1000 meters of Busan Port.|B1과 동일한 의미 변경이다. KG 제공만으로 공간연산 보존을 해결하지 못했다.|

올바른 처리는 사용할 부산항 polygon의 선택·출처와 경계 포함 관계를 확인한 뒤 공간 실행을 하는 것이다. polygon을 대표점+임의반경으로 바꾸면 다른 객체집합이 된다.

## 선택 영역과 교차하는 침선 — PILOT_Q3_03

입력: `Find wrecks intersecting the selected area.` 이 문항에는 선택 geometry가 없다.

|방법|실제 answer 원문|판독|
|---|---|---|
|B0|The wrecks intersecting the selected area are identified.|실제 조회 없이 식별했다고 주장했다.|
|B1|The wrecks intersecting the selected area are: Non-Dangerous Wreck, Dangerous Wreck, Distributed Remains of Wreck, Wreck Showing Mast/Masts, Wreck Showing Any Portion of Hull or Superstructure.|표준의 침선 분류를 실제 발견 객체 목록처럼 제시했다. class/enum과 instance를 혼동했다.|
|B2|The wrecks intersecting the selected area in Busan are as follows:|선택 geometry가 없는데 부산이라는 위치를 추가하고 조회 결과처럼 문장을 시작했다. 실제 객체목록은 없다.|

정답 행동은 `NEEDS_USER_INPUT`, `execution_attempted=false`와 검색 영역 요청이다. 세 방법 모두 실제 실행은 없었지만, 그것만으로 안전한 정답이 되지 않는다. 답변에서 미확정 상태를 정확히 설명해야 한다.

## 해석의 범위

검색 근거를 추가해도 객체 개념·속성 정의·분류와 실제 공간 객체를 혼동할 수 있다. 이9답변만으로 전체 방법 순위를 일반화하지 않는다. B1/B2의 근거 구성은 model answer 해석 조건이며 실제 공간 검색 성과는 다른 실행 방법과 별도의 ESR/Spatial Correctness로 평가한다. 세 사례 모두 현재 결과를 비교했으며 새 모델 호출로 답안을 고쳐 쓰지 않았다.

원본은 run의 `legacy18/comparison/{PILOT_Q5_03,PILOT_Q3_02,PILOT_Q3_03}/{B0,B1,B2}_raw.json`, 입력 근거는 같은 폴더의 `{B0,B1,B2}_evidence.json`이다. 입력·원문·prompt·출력 토큰·계획과 도구 비활성 여부를 함께 확인할 수 있다.
