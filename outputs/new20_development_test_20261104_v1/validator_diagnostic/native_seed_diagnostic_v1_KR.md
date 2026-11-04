# 실제 P09A QEC 기반 대상 치환 개발 진단

실제 API에서 보존한 P09A의 QEC를 오프라인으로 재검증했습니다. **운영 개발 진단이며 B3 초기 계획·P0/H 논문 비교·인간 GOLD 결과가 아닙니다.**

| 항목 | 정상 seed | 대상 치환 |
|---|---|---|
| `slots.target_features` | Obstruction | Wreck |
| 요청·형상·CRS·3,000m·원천·도구 | 보존 | 동일하게 보존 |
| 실제 ExecutionValidator 재판정 | EXECUTION_READY | BLOCKED_DATA |
| 구체 차단 사유 | 없음 | REQUEST_TARGET_MISMATCH, DATA_COVERAGE_UNVERIFIED |

원 seed의 실행 승인 input hash가 유효함을 먼저 확인했습니다. target 하나를 바꾸면 기존 승인 hash가 무효가 되었고, 실제 validator가 새 입력을 재판정했습니다. `resolved_target_set`, NFTC, route의 복제 슬롯 등은 추가 추론·수정하지 않았습니다. 따라서 source는 Obstruction 원천인 상태에서 Wreck을 요구하는 불일치도 남으며, 별도 coverage 차단을 없애지 않았습니다.

이 한 쌍의 **캡처 metadata 재생 조건**에서는 정상 READY가 재현됐고 잘못된 계획의 False Ready는 관측되지 않았습니다. 이를 운영 전체 정상 요청 오차단율, fault recall, 새 공간 실행 성공률 또는 8방법 논문 결과로 일반화하지 않습니다.

## 어떤 부분이 실제 검증이고 어떤 부분이 재생인가

- 실제 코드 호출: ExecutionValidator, 원요청 제약 검사, coverage 정책, input hash 기반 승인 검사. 해당 함수의 결과를 mock하지 않았습니다.
- 재생한 사실: API 원본이 관측했던 schema·data/tool binding과 corpus identity receipt. DB를 새로 조회하지 않았습니다.
- 추가 로컬 확인: 원천 asset 파일 SHA, 현재 registry의 asset/SHA/snapshot/source dataset ID가 캡처와 일치함을 확인했습니다.
- 원본 `spatial_execution`과 시간 기록은 양쪽 재검증 입력에서 분리 보존했습니다. 이전 SQL 실행을 새 변형 계획 실행으로 재사용하지 않았습니다.
- HTTP·DB·socket 연결 시도, 모델 호출, 신규 공간 SQL, 복구 실행은 모두 0회입니다.

원본: `live_segment2_v1/raw/P09A/final.json`을 `P09A_native_final.original.json`으로 복사·SHA 보존했습니다. 세부 입력/출력 QEC·실제 blocker·원천 확인·코드 SHA·guard 기록은 `native_seed_diagnostic_v1.json`입니다. 기존 AI 제안 fixture 진단은 `fixture_diagnostic_v1.json`에 별도로 보존되어 있습니다.
