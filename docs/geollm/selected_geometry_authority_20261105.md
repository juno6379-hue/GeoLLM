# 선택 영역 권위 검증 보완 — 운영 변경

## 원인과 변경

사용자가 선택한 영역과 사용 가능한 참조 목록은 서로 다르다. 이전 native Validator는 후보가 여러 개일 때에만 선택을 검사했고, 슬롯 밖에 바인딩된 참조 geometry는 비교하지 않았다. 독립 재현에서 선택이 없는데 모델이 참조를 지정한 경우, 실제 선택 A와 모델 참조 B가 다른 경우 모두 EXECUTION_READY가 됐다.

`semantic_request_contract.py`는 명시적인 선택 영역 요청에 후보 수와 무관하게 원요청 geometry를 요구하고, 후보의 전체 형상과 비교한다. `spatial_task_execution.py`는 resolver 실행 전 원요청을 캡처해 Validator에 전달한다. 모델 계획이나 바인딩 결과로 사용자 선택을 만들지 않는다. 연구의 B3/B4 무검증 대조 경로는 유지하고 P0/H native 검증에 적용한다.

## 실제 검증

2026-11-05 운영 backend를 재기동하고 `/health` 200 이후 SSE 요청을 검사했다. 원본은 `E:/Marine_GeoLLM_ResearchRuns/20261105_priority_v2/preparation/operating_api_v2`에 있다.

| 요청 | 확인 결과 |
|---|---|
| 선택 polygon과 교차하는 Obstruction | COMPLETED, 1개, 실제 공간도구/SQL 실행 |
| 선택 영역 누락 | MISSING_REFERENCE_GEOMETRY, 실행 관련 네 플래그 false, 건수 null |
| 선택 없이 geometry_ref만 제공 | 동일 추가 입력 요구, 공간 SQL 미실행 |
| 선택 점 기준 Obstruction 3km | COMPLETED, 3개, 실제 공간 SQL 실행 |
| 독도 5km 해양지명 | COMPLETED, 11개, 실제 공간 SQL 실행 |
| 독도 기준 현재 원천 밖 최근접 Obstruction | DATA_OUT_OF_SCOPE, 네 플래그 false, 건수 null |
| touches 정의 | PARTIAL / OUTPUT_OBLIGATIONS_UNMET; 정상 완료로 주장하지 않음 |

재기동 직후 준비 전 호출 7건의 연결 종료는 별도 `operating_api_v1`에 보존했다. 준비 확인 후 재시험과 합산하지 않는다. 선택 영역 교체 주입은 실제 API가 계획 주입을 제공하지 않으므로 native 회귀로 검증했다. 운영 관련 주검증 회귀는 107개 통과했다(`operating_regression.xml`). 담당자별 테스트와 중복 합산하지 않는다.

## 한계

명시적인 선택 영역 표현 검사이며 모든 자연어의 의미를 증명하지 않는다. 직접 native 호출에서 원요청 geometry의 CRS 누락에 대한 별도 정책 강화는 이번 수정에 포함하지 않았다. 운영 경계 resolver의 CRS 검사는 유지된다. 정의 응답의 출력 완결성은 남은 별도 문제다. 이 검증은 연구 K1 결과나 독립 인간 의미 정확도가 아니다.
