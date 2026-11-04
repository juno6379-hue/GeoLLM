# 신규20 최종 통합자료 독립 검토

AI 사전검토이며 인간 승인이나 실험 점수가 아닙니다. 운영/연구 소스 및 기존 GOLD·홀드아웃을 변경하거나 열람하지 않았습니다.

기계 연결 검사: 834 assertion / 모두 통과: True. 표본 수가 아닙니다.

기술 적격 10 / 조건부 4 / HOLD 6의 분류와 모든 인간 판정 빈칸·HUMAN_PENDING을 확인했습니다. query/context 불변, 6개 section, 원천 SHA, 계약 SHA가 연결된 검수 6양식을 대조했습니다.

## 발견 사항과 재검증

초기 통합 시 최종 공간 파일과 SHA 2개가 어긋났으나 부모 재통합 후 원천·코드·중첩 참조와 검수 양식 SHA가 모두 일치합니다. 허용 안전 행동의 감사 사실/행동 규칙 혼합도 20개 case_specific_rules로 보완됐습니다. P09B의 REQUEST_TARGET_MISMATCH, 오염 계획 직접실행 금지, 의미 보존 복구·재검증 규칙을 확인했습니다. 현재 배포 차단 지적은 없으며 인간 검수·최종 정책 승인은 아직 필요합니다. 최초 실패 JSON은 재실행 중 덮어써져 before_regen 파일에는 tool 관측을 복원한 요약임을 명시했습니다.

## 확인한 제한

- P01B outside geometry와 BLOCK/source-only 정책 분리; 인간 선택 pending.
- P03 partial coverage 유지, 단위동등성을 완전 coverage 정상 성능으로 계산하지 않음.
- P04 radius3/nearest3 같은 집합; plan/SQL 연산 대조 없이는 연산 치환 판별 불가.
- 6개 polygon fixture HOLD, 임의 geometry 주입 없음.
- P07A DB값/FC 검증과 원본 ENC 미확보를 구분하여 조건부.
- P07/P10 ID속성 SQL을 spatial ESR로 집계하지 않음.
- 원본 FOID feature identity 검증은 실세계 시설 중복 제거 완료가 아님.
- 10 기술 적격은 인간 승인/현 구현 성공/논문 측정 완료가 아님.
