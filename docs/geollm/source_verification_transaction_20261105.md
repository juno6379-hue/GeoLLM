# 원천 검증 SQL 오류 격리

## 확인한 결함

새 동결 후보의 legacy native probe에서 정상 nearest/composite 두 사례가 차단됐다. 복합 요청의 다음 과업에는 `InFailedSqlTransaction`이 나타났다. 원천 검증 예외를 반환 값으로 바꾸면서 트랜잭션을 복구하지 않았고, 뒤이은 schema 검사 오류를 relation 없음으로 표현했다. 원본에서 최초 SQL 예외는 유실돼 당시 최초 원인을 timeout으로 확정하지 않는다.

독립 Oracle 객체 비교는 보존된 결과 재검산에서 불일치가 없었지만, 뒤의 실제 DB 6관계 재추출은 240초 timeout이었다. 이 Oracle는 완료 gate 미통과다. native 외부 실행기의 240초 timeout 이후 실제 작업은 결과를 남겼으나 결과 자체가 4/6 통과였으므로 timeout만 문제였다고 결론내리지 않는다. 진단·재현 원본은 `E:/Marine_GeoLLM_ResearchRuns/20261105_priority_v2/preparation`에 보존했다.

## 운영 변경

- 공통 `verification_transaction.py`가 빌린 연결의 검증 구간에 고유 savepoint를 둔다. 실패 시 해당 구간만 되돌린다. 외부 작업을 commit/rollback하지 않는다.
- autocommit과 이미 실패한 트랜잭션을 구분한다. 기존 INERROR는 임의 복구하지 않는다. cleanup 오류가 있어도 최초 오류를 보존한다.
- 세 corpus verifier는 PostgreSQL 예외를 숨기지 않고 보호된 adapter 경계에 전달한다. 파일·해시·값 불일치는 기존 검증 실패로 유지한다.
- schema 검사 장애는 존재 여부 미확인(`exists=null`) 및 `SOURCE_INSPECTION_FAILED`로 표현한다. 실제 없는 관계와 구분한다.
- QEC provenance에 안전한 예외 종류·SQLSTATE·단계를 보존한다. 실패한 원천은 계속 차단한다. coverage 승인이나 SQL/model timeout 완화는 없다.

## 연구 변경

연구 `graph_source_scope.py`도 같은 guard를 사용한다. snapshot 검증 및 native 검증 실패 원인을 `research_source_checks`에 남긴다. 기존 freeze_v1/K1 준비 원본과 모델 개발 probe를 보존하고 freeze_v2/k1_v2를 새로 준비한다. 실제 모델 probe는 생성8/8·검토5/5 형식 계약을 통과했지만, 공간 요청의 문서 도구 선택과 잘못된 정상 판정은 남았다. 이 모델 오류를 자동 교정하거나 성공으로 집계하지 않는다.

## 검증

담당자 운영 회귀168개와 전용17개, 연구 관련39개가 통과했다(중복 합산 금지). 주검증자의 실제 PostgreSQL 시험은 4건 통과했다: division-by-zero 22012 및 statement timeout 57014 이후 다음 정상 SELECT 성공, 기존 INERROR 유지, autocommit 오류 후 정상 SELECT. 모두 읽기 전용이며 모델 호출/원천 쓰기는 없다.

실제 DB 기록: `E:/Marine_GeoLLM_ResearchRuns/20261105_priority_v2/preparation_v2/actual_transaction_probe.json`. 이후 전체 연구 회귀, 운영 SSE, 독립 Oracle와 순차 native source probe 결과를 확인한 뒤 새 K1에 진입한다. 원천 SQL 검증 비용 자체의 최적화나 최초 지연 원인 확정은 이번 오류 격리와 다른 과제다.

최종 확인: 전체 연구1065통과/1skip, 독립Oracle2개PASS, native legacy/New19각6/6 PASS. 기존 legacy4/6 및timeout은보존했다. 운영SSE도선택영역1/Q4 11정상, 영역누락·범위밖차단을확인했다. 복합Obstruction1완료/Wreck범위밖은PARTIAL로남겼다. 새`priority_v2/k1_v2`를15:57KST시작했으며K5는새K1검토전미실행이다. raw경로는최신로드맵에기록했다.
