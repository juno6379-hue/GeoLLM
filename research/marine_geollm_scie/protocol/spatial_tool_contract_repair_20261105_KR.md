# 공간 과업과 문헌 도구의 분리 — 연구용 수정·검증

2026-11-05. 기존 `20261105_rq_complete_k1_v2`의 raw/점수/GOLD는 변경하지 않았다. 운영 그래프와 홀드아웃을 수정하거나 모델·DB·API를 호출하지 않았다.

## 확인한 원인

- 신규 P09A의 B3는 이미 `dwithin`, `radius_m=3000`, `Obstruction`을 추출했으나 `catalogue.search` 하나만 호출했다. 네 공간 실행 필드는 false였다. 따라서 단순한 의도 인식 실패뿐 아니라 계획의 도구 선택 실패다.
- 기존 연구 출력 변환기는 호출한 도구들이 모두 `TOOL_RETURNED`이면 전체 본문에 `COMPLETED`를 표시했다. FC 문헌 조회의 완료와 공간 과업 완료가 분리되지 않았다. 원래 공간 점수와 실행 관측은 그대로 실패/미실행이며 표시 상태를 성공 증거로 사용하면 안 된다.
- FC의 분류·허용 속성값은 실제 위치의 객체·수심·안전성 근거가 아니다. 기존 B3 지시에는 이러한 도구 결과의 의미 차이가 충분히 구체적으로 쓰여 있지 않았다.

## 변경

1. `typed_tool_plan_v3` 지시에서 클래스 정의, 원문 발췌, 기준 후보, 공간 객체, 선택 객체의 실제 속성값을 분리했다. 공간 요청에는 `spatial.query`, 정의에는 `catalogue.search`, 선택 객체 속성에는 `features.lookup`을 설명한다. 최근접은 임의 반경으로, 폴리곤은 중심점으로 바꾸지 않도록 명시했다. B3 초기 생성과 B4/H 공유 검토에 같은 지시가 들어간다.
2. `catalogue.search` 영수증은 `CATALOGUE_SCHEMA_ONLY`, `spatial_predicate_execution=false`, `instance_values_provided=false`를 명시한다. 실제 원문 레코드는 그대로 반환한다.
3. 연구 출력 변환기는 원질의의 명시적 공간 요청 또는 계획의 선언된 공간 술어를 공간 호출과 대조한다. 문헌만 실행한 경우 `REQUESTED_SPATIAL_TASK_NOT_EXECUTED`와 `PARTIAL`을 표시한다. 실제 공간 호출로 교체하거나 계획·원문 답변·Validator 결정을 바꾸지 않는다.
4. 호출과 영수증의 수·tool ID가 다르면 부분 실패로 표시하고 영수증을 다른 도구의 결과로 재배정하지 않는다.

B0/B1/B2의 입력 근거 구성과 no-tools 조건은 변경하지 않았다. 새 생성 비교는 prompt/소스 버전이 달라졌으므로 새 동결 run이 필요하다. 이번 수정은 모델의 공간 도구 선택률 개선을 실제로 측정한 결과가 아니다.

## 검증

- 신규 원질의/도구/영수증 검사와 기존 typed schema, shared review, executor, runtime, New20 도구 테스트를 함께 실행: 최초 **91 passed**, 정의 검색과 공간 검색의 추가 대조 4건을 포함한 연구 검사는 **95건**이다. 모델·DB는 fixture이며 이 수치는 실제 실험 관측이 아니다.
- 기존 raw를 읽기만 한 별도 재현: 기존18·신규19의 저장된 paired observation **136행**, 명시 공간도구 누락 86행. 이 중 기존 표시 `COMPLETED`에서 새 진단 `PARTIAL`이 되는 행은 33개다. 초기 계획 무효로 paired 파일이 없는 12행을 검산 완료로 포함하지 않았다. 원문 답변 및 136개 원본 SHA 불변을 확인했다.
- P09A B3 원문 `Obstruction found within 3km of the specified location.`은 보존하고, 공간도구 미실행을 별도 오류로 표시한다.
- 감사 파일: `outputs/spatial_tool_contract_repair_20261105_v1/{actual_replay_summary,actual_replay_rows,old_raw_pins}.json`.

## 한계와 다음 단계

이 검사는 명시적인 공간 과업의 도구 누락을 발견하는 한정된 진단이다. 올바른 geometry 선택, 복합 과업 전체 충족, 거리/술어 의미의 정확성, source coverage와 실제 객체 정답을 대신하지 않는다. 공간 호출이 있다는 이유로 의미 정확도를 true로 만들지 않는다. 실제 B3 생성·실행 성공 여부는 운영 수정 및 새 연구 동결 후 모델을 다시 실행해 검증해야 한다.

## 운영 수정과의 분리

같은 세션에서 운영 `spatial_task_contract.py`의 최근접 개수·명시 반경, `within`/`covers`/`touches`/`intersects`, 선택 폴리곤, 복합 대상·비교 의무를 별도로 검증·수정했다. 운영 실행기의 SQL 관측과 원천 검증은 운영 테스트에서 검사하며, 기존 연구 결과를 새 코드 결과로 바꾸지 않는다. Lighthouse는 단독 시설 개념으로 표시하고 부산청 항로표지 원천 정책에 연결하며 S-101 등화 클래스로 자동 치환하지 않는다. 혼합 시설/S-101 대상, 다중 후보 원어, 미지원 문헌·사진 하위과업은 조용히 누락하지 않는다.

운영 독립 검증 파일은 `tests/unit/test_spatial_task_contract.py`, `test_spatial_task_source_policy.py`, `test_spatial_task_route_intercept.py`, `test_navigation_aid_source_identity_audit.py`이다. 이들 역시 DB·HTTP·모델을 호출하지 않는 fixture 검증이며 실제 API 검증은 주 실행자의 별도 운영 로그로 확인한다.

최종 관련 10개 파일 통합 실행은 **186 passed, 7 warnings (55.43초)**였다. 경고는 기존 multipart 및 utcnow 사용 중단 예고다. 앞선 91/137/65/81/83 검사와 중복되므로 합산하지 않는다. 원천 선택·coverage 기존 회귀를 포함한 별도 115건도 통과했으나 이 통합 실행과 일부 중복된다.
