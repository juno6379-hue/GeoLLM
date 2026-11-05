# 2026-11-05 응답 생성·검토·공간계약 보완

## 사용자 지시와 원본 보존

기존 K1의 원본을 보존하고 응답 형식, LLM 검토 판정 불일치, 공간도구 선택 오류를 수정한다. 새 동결 K1을 검토한 뒤 K5를 수행한다. 운영 수정과 연구 실행은 분리하고 홀드아웃은 사용하지 않는다.

- 보존 실행: `E:/Marine_GeoLLM_ResearchRuns/20261105_priority_v1/k1_v1`.
- 의도적 중단 시점: 2026-11-05 14:32 KST. P1 18개와 비교 92개를 수집한 부분 실행이며, 완료 실행이 아니다. `USER_STOP_REQUEST.json`이 사용자 요청에 따른 중단임을 기록한다. supervisor의 자식 비정상 종료 코드를 새로운 코드 결함으로 집계하지 않는다.
- 원본 333개 파일 SHA, 동결 소스 420개 SHA 검증 및 수정 전 소스 309개 보관: `repair_staging/preservation_v1/preserved_hashes.json`.
- 기존 K5 제어기는 `STOPPED_PRESERVED_NO_AUTO_RESTART`. 기존 run·GOLD·snapshot·raw·주석을 새 실행 결과로 재사용하지 않는다.
- 실제 연구 부모/자식 부재 확인 뒤 원 소유 실행 lock 세 개를 바이트 그대로 보관하고 해제했다. 기존 후속 제어기의 중단 기록과 lock은 유지한다.

## 서로 다른 원인

1. B0/B1/B2는 스키마를 프롬프트에 적었지만 provider에는 `format=json`만 전달했다. 문법적으로 유효한 JSON에서도 필수 필드 누락·자료형 불일치가 생겼다. 확인한 최초 15건은 호출 완료/정상 stop이므로 timeout이 원인이 아니다. 별도로 전송 실패를 INVALID_RESPONSE로 덮는 분류 문제를 발견했다.
2. 검토기 v3는 정상 판정에도 전체 계획 재생성을 강제했다. 보존 종료 시점에는 9개의 공유 검토에서 `REVIEW_UNDECLARED_PLAN_CHANGE`가 발생했다. `invalid=false`와 계획 변경이 모순되며, B4/H가 같은 검토를 공유하므로 이를 독립 18회 모델 호출로 세지 않는다.
3. B3의 공간질의를 `catalogue.search`로 보내는 모델 오류 외에 입력 연결 결함이 있었다. 승인 독도 기준점은 profile.anchors에 있지만 public_context와 실행기의 명시 geometry_ref 목록에 없었다. 지침만 늘리거나 P0가 누락 슬롯을 추론하게 해서는 이 결함을 해결할 수 없다.
4. 참조 목록의 geometry_ref와 사용자가 실제 선택한 영역을 구분하는 native 검사에도 공백이 있었다. 기존 운영 빠른 경로가 영역 누락을 막더라도 직접 Validator 경로의 올바른 승인을 입증하지 않는다.
5. 교차감사에서 유효 JSON이지만 토큰 한도에 도달한 B3가 실행될 수 있는 생성 완료 판정 공백을 발견했다. transport, schema_valid, generation completion을 분리하고 미완료 B3의 freeze·검토·도구 호출을 막는다. 원문과 네 분기 실패 관측은 유지한다.

## 연구 변경

- B0/B1/B2 및 RQ1 부록의 provider schema와 parser schema를 일치시킨다. 모델·768토큰 예산·재시도 0을 유지하며 timeout/error/토큰 한도 도달을 별도 기록한다.
- 검토 v4의 `invalid=false, plan=null`은 원계획의 정확한 참조이다. 원문·원계획·실효 계획 해시를 보존하며 판정을 고치거나 슬롯을 보충하지 않는다. `invalid=true`만 수정 후보를 제시한다. 모순·미선언 변경·잘림은 계속 실패로 남긴다.
- RQ4에서는 원계획 참조, 동일 계약, 답변 문구만의 변경을 복구 시도로 세지 않는다. 적격 분모, 제안, 실제 계약 변경, 실행 시도는 구분한다. 기존 결과는 재작성하지 않는다.
- 공개 참조 입력은 원천 SHA·기존 승인 연구 CRS와 동일 좌표로 검증한다. generation은 GOLD 객체·거리·결과집합을 읽지 않는다. 가능한 참조와 선택된 영역을 구분한다.
- 새 실행 계약은 `eight_execution_contract_v6.json`, 검토 계약은 `structured_review_v4.json`이다. 원래 계약 파일은 보존한다.
- K5는 수집 완료만으로 시작할 수 없다. 새 K1 원본과 해시로 연결된 세 오류군의 엔지니어링 검토, 잔여 제한, 구현 차단 결함 없음이 필요하다. 준비와 실행 양쪽에서 검토를 재검증한다. 이 기록은 인간 의미 채점이 아니다.

## 검증과 다음 단계

담당자별 오프라인 테스트와 독립 교차검증 후 주검증자가 전체 연구 회귀, native 선택 계약 정상/부정 회귀 및 실제 API, 새 동결 조건의 모델·SQL probe를 수행한다. 코드 수정이 끝나기 전에 새 모델 비교를 시작하지 않는다. 각 검사 수는 겹치므로 합산하지 않는다.

별도 실제 Qwen 개발 probe는 생성8/8·공유검토5/5의 형식 계약을 통과했다. Q4를 catalogue.search/navigation_aids로 잘못 보내고 검토에서 false/all-pass로 승인하는 의미 오류는 남았다. 이 결과는 이전 동결 후보의 개발 점검이며 새 K1 관측으로 재사용하지 않는다. 형식 성공을 정확도로 표현하지 않는다.

운영 수정은 `4329b44`로 분리 커밋했고 [실제 운영 검증](selected_geometry_authority_20261105.md)에 7개 SSE 사례를 기록했다. 정상 선택1/반경3/Q4 11개, 선택누락2와 범위밖 차단은 확인됐다. 정의 요청은 PARTIAL로 남아 있다. 운영 관련 주검증 회귀107개 통과. 연구 전체1061개 통과·1개 건너뜀 후 추가 완료 gate를 수정했으므로 최종 전체 회귀를 다시 수행한다. 중간 테스트 수를 합산하지 않는다. 기존 K1 원본333파일SHA는 재검증에서도 모두 일치했다.

새 저장공간은 `E:/Marine_GeoLLM_ResearchRuns/20261105_priority_v2`, snapshot은 `E:/Marine_GeoLLM_ResearchSnapshots/20261105_priority_v2`를 사용한다. 새 K1 296개와 이후 K5 1,480개, 총 1,776개 답변의 실제 인간 채점 범위는 유지한다. 이전 답변의 인간 라벨을 복사하지 않는다.

## 추가 검증 중 발견한 오류와 최종 진입

첫 후보 freeze_v1/k1_v1 준비 중 실제 source 검증 SQL 실패가 다음 target의 트랜잭션을 오염시키는 결함을 발견했다. Oracle DB 재추출240초 timeout과 native legacy4/6 실패 원본은 보존했다. 최초 예외 유실, 후속25P02, schema의relation없음오진을 별개로 추적했다. [별도 수정 기록](source_verification_transaction_20261105.md) 참조.

운영 수정 `e6d449c`, 연구 wrapper `7cbc66f` 이후 새 freeze_v2/k1_v2를 만들었다. 최종 연구1065통과/1skip, 실제PostgreSQL 오류격리4건, 두 독립Oracle 실제6관계 및 객체/거리검증, native각6건씩12건, SQL진단8건 모두 통과했다. 순차 실행으로 통과했지만 최초 지연 원인을 확정하거나 성능 향상을 주장하지 않는다. 운영SSE는선택영역1/Q4 11정상, 영역누락·범위밖차단, 복합Obstruction1완료/Wreck범위밖으로PARTIAL이었다.

새 K1은 2026-11-05 15:57 KST에 `E:/Marine_GeoLLM_ResearchRuns/20261105_priority_v2/k1_v2`에서 시작했다. 준비와 실제 실행은 구분한다. K5는 시작하지 않았고, 새 K1 원본에 연결한 별도 검토가 필요하다. [실행 상태](E:/Marine_GeoLLM_ResearchRuns/20261105_priority_v2/k1_v2/status.json), [진입 검증](E:/Marine_GeoLLM_ResearchRuns/20261105_priority_v2/preparation_v2/k1_admission.json)을 확인한다.
