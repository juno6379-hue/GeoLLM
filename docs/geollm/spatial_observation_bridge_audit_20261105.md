# 공간 실행 관측 연결 수정·독립 검증

## 수정한 결함

- 새 공간 과업 실행기는 하위 QEC의 `feature_search_by_area`/`nearest_feature`를 실행하지만, 상위 응답은 `spatial_task_sequence`였다. 기존 표시 변환기가 이 둘을 단일 요청의 연산 불일치로 판단해 실제 완료된 SQL을 `OBSERVATION_MISMATCH`로 표시했다.
- 기존 해양지명 반경 실행 경로는 11개 객체를 반환해도 원질의와 native SQL 관측 영수증을 남기지 않았다. 결과 개수로 SQL 실행을 추정하지 않고 실행 시점에 실제 관측을 남기도록 수정했다.
- 출력 의무 검사는 과거 `per_target_execution` 형식과 상위 QEC만 읽었다. 새 복합 경로의 하위 과업별 완료·0건 결과가 검증돼도 전체 미완료로 오판할 수 있었다.

## 새 공간 과업 연결

`execution_observation.py`의 별도 sequence 분기는 하위 QEC의 ExecutionValidator 승인 서명, 요청 ID·원질의·연산·대상, 실행 ID, native/응답 네 실행 플래그, 검증된 원천 binding, 실제 반환 객체 ID·원천·건수 및 GeoJSON/표면 정보를 대조한다. 상위에 `PER_SUBTASK` 관측을 투영하며 개별 READY를 전체 READY로 바꾸지 않는다.

차단 과업은 네 플래그 false와 count null을 유지한다. 전송 실패의 `execution_started`/`sql_executed` null은 false나 true로 바꾸지 않는다. 일부 완료는 PARTIAL이고, 전체 건수는 미확정으로 남긴다. SSE의 상위/structured 관측과 실제 하위 영수증을 함께 보존한다.

출력 의무 검사는 이 관측 검사를 통과한 완료 과업만 인정한다. 0건 결과도 실제 SQL 영수증이 있어야 한다. 지도 출력은 실제 결과와 동일한 GeoJSON/반환 건수를 가진 레이어가 있어야 한다. 기존 형식의 임의 성공 필드만으로 새 과업의 완료를 승인할 수 없다.

## 해양지명 경로 연결

`fast_requested_spatial_layer_execute_node`의 실제 SQL 실행에 `_execute_stage`를 적용했다. 질의·plan/snapshot 기반 실행 ID, 객체별 실행/결과 ID, 원천 binding과 각 SQL 관측을 보존한다. `COUNT(*) OVER()`로 원천 내 전체 일치 건수와 반환 건수를 구분한다. 원천 내 일치 건수는 실세계 완전성의 측정값이 아니다.

Gazetteer는 S-101 dataset ID를 만들어 붙이지 않는다. native full-CSV identity 검증 영수증, 고정 원본 해시, 원행 식별자·지명으로 계산한 source ID, 원문 provenance/CRS/encoding, 동일 실행 ID를 확인하는 별도 원천 분기를 사용한다.

## 검증

- sequence/기존 observation bridge/해양지명 transaction: **67 passed**.
- 기존 출력 의무·복합 속성·부분 응답: **41 passed**.
- 신규 Gazetteer 원문 identity와 sequence: **43 passed**.
- 이전 단계 연구·운영 통합: **186 passed**.

위 실행들은 중복 테스트를 포함하므로 합산하지 않는다. 모든 독립 검증은 fixture 및 로컬 원본 읽기만 사용하며 DB·모델·API 호출은 하지 않았다. 실제 API 검증은 주 실행자가 별도로 수행한다. 기존 연구 raw/GOLD/홀드아웃을 변경하거나 이 수정 결과로 덮어쓰지 않았다.

관측 연결의 통과는 객체 geometry·공간 정답·본문의 독립 의미 정확도를 증명하지 않는다. 새 모델 비교, 반복 실험과 독립 인간 채점은 별도의 동결 조건과 결과로 기록해야 한다.
