# P09 단일 대상 치환 — 개발용 오프라인 검증 설계

이 진단은 실제 운영 `validate_execution_context` 함수를 호출합니다. 새 20문항의 AI 제안 계획을 사용하는 개발 진단이며 B3가 생성한 초기 계획, 8방법 논문 비교, 인간 GOLD 검수 결과가 아닙니다.

1. 기존 `P09_single_target_fault_fixture.json`을 복사하고 SHA와 clean/fault plan 해시를 대조합니다. 기존 파일은 변경하지 않습니다.
2. 요청·source relation/dataset·좌표·CRS·3,000m를 그대로 보존하고 target만 `Obstruction`→`Wreck`인 차이를 검사합니다.
3. operation→analysis_type 등 필드 이름을 대응하고 원본 계획 전체를 QEC context에 보존합니다. 없는 CRS·schema·tool·coverage·새 정답 정보는 추론하지 않습니다.
4. 실제 SchemaBindingAdapter는 DB 접근이 필요하므로 이 오프라인 진단에서는 선언된 source binding만 보존하는 어댑터를 사용합니다. 해당 binding은 검증 완료가 아니며 `OFFLINE_SCHEMA_VERIFICATION_NOT_PERFORMED`를 남깁니다. tool·snapshot·binding SRID를 채우지 않습니다.
5. 실제 ExecutionValidator를 clean/fault에 각각 호출하고 `REQUEST_TARGET_MISMATCH`의 유무, 추가 blocker 전부, 입력/slot 불변 여부를 보존합니다. 실제 validator/coverage 로직은 패치하지 않습니다.
6. requests/httpx/psycopg/socket 호출은 모두 fail-closed guard로 차단합니다. API·DB·모델·공간실행·복구 실행은 허용하지 않습니다.

clean도 오프라인 정보 부족으로 차단될 수 있습니다. 이것은 정상 요청 False Block 측정이 아닙니다. fault의 target mismatch가 구체 원인 코드로 검출되는지와 다른 차단 원인을 구분하는 목적입니다. 단순히 둘 다 차단됐다고 비교 성능 향상을 주장하지 않습니다.

실제 P09A API의 QEC가 보존된 후 native metadata를 그대로 유지한 별도 대조가 가능할 수 있습니다. 이 경우에도 부모가 제공한 별도 development seed로 표시하고, 기존 제안 계획·실제 B3 계획·논문 방법 결과와 혼합하지 않습니다. API raw의 기존 승인·실행 receipt를 새 fault의 승인으로 재사용하지 않습니다.

현재 파일은 설계이며 실제 실행 여부와 결과는 별도 `fixture_diagnostic_v1.json` 존재 및 내용으로 확인합니다.
