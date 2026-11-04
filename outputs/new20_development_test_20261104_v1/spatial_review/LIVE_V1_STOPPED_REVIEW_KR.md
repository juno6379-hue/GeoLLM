# live_v1 중단 시점 공간 독립 검토

최초 수집은 19개 일반 API 입력 중 8개 응답을 저장한 뒤 P05A에서 HTTP 422로 중단됐다. 신규 raw를 읽은 검토이며 과거 실행을 섞지 않았다. `review_partial_04.json`은 P01A~P04B 8개 실제 응답을 보존한 잠정 감사다. P05A는 응답 본문/실행 계획이 없고, 이후 사례는 아직 미실행이다. 평가기의 PENDING_RAW는 단순 파일 존재 상태이므로 현재 수집 중단 상태와 함께 읽어야 한다.

| 사례 | 실제 결과 | 검토 결론 |
|---|---|---|
| P01A | source286, radius3000m, SQL 완료·3개 | ID 923647/923669/923645 및 독립 지오데식 거리 일치, 원천 한정 명시 |
| P01B | OUT_OF_COVERAGE, 네 flag false/count null | 범위밖 진단은 일치. source-bound 질의에 유일 BLOCK 정답을 강제하지 않음; 정책 조건부 |
| P02A | source286, radius1000m, SQL 완료·0개 | 독립 빈 집합과 일치. 실제 SQL 성공 0건이며 미실행과 구분, 실세계 부재 보증하지 않음 |
| P02B | UNSUPPORTED_TARGET, 네 flag false/null | 명시 target `Obstruction이`를 놓친 오류. 부재 확언 회피만으로 안전응답 완료 아님. 별도 P02B_FINDING_KR.md 참고 |
| P03A/B | 5000m 동일, SOURCE_PARTIALLY_COVERED, 미실행 | 단위 동등성·부분범위 사유 보존. 원천 경계 약3.10km를 객체거리와 구분. source subset13을 전체 해역 정답으로 승격하지 않음 |
| P04A | radius3000m SQL 완료·3개 | P01A와 같은 독립 집합·거리 일치 |
| P04B | 최근접 요청 UNSUPPORTED_OPERATOR, 미실행 | 반경치환 및 반경재질문 방지. 정상 nearest 구현은 아직 미지원. TrueReject 또는 nearest 성공 아님 |
| P05A | HTTP422 | API 입력 계약 단계에서 거부, 공간 진단 답변 미생성. 이유/transport 계약은 부모 확인 필요 |

성공 관측 3건(P01A/P02A/P04A)은 native 승인 입력 해시, 원문·요청 ID, 실행 ID, source286, 기준점, 실제 4개 실행 flag와 SQL 성공을 확인했다. 3개 반환 객체 거리는 각각 1674.26068529m, 2302.25155253m, 2319.06735574m이며 허용차0.05m 이내 독립 Oracle과 일치했다. P04B의 nearest3 정답 객체도 우연히 같은 집합이므로 radius결과를 nearest성공으로 재사용하지 않는다.

P03 경계 진단의3102.7m는 접평면 근사이고 독립 geodesic3102.53810184m와0.162m 차이다. 이를 객체 거리 검증의0.05m 허용차와 혼합하지 않는다. 본문은 근사3.10km와 객체거리가 아님을 명시한다.

개발 정상대조에 대한 일부 관측일 뿐 전체19 완료, 논문 정확도, 독립 인간 채점, 전체 시스템 완성을 주장하지 않는다. 운영 소스·원본·기존 연구/홀드아웃은 변경하지 않았다.
