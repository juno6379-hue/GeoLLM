# P05A 명시 null 문맥의 요청 schema 오류

실제 개발 수집은 P05A에서 HTTP 422로 중단됐습니다. `live_v1/status.json`은 완료 8건과 STOPPED 상태를 보존하고 있으며 P05A에는 요청 파일만 있습니다. 이 진단은 별도로 **router 전체를 import하지 않고 `TaskCreateRequest` 클래스 AST만 추출**해 검증했습니다.

| 요청 표현 | Pydantic 2.13.5 결과 |
|---|---|
| `spatial_context: null` | 거부: `dict_type` |
| `spatial_context` 필드 생략 | 통과: 기본값 `None` |
| `spatial_context: {}` | 통과: 빈 객체 |

원인은 `spatial_context: dict = None`입니다. 명시적으로 전달된 null은 non-nullable dict 형식에 맞지 않습니다. 생략된 필드는 기본값 None을 사용하는데 기본값 검증이 적용되지 않아 통과합니다. 이는 '기준 다각형 없음'을 해석해서 되묻는 동작에 도달하기 전의 입력 schema 불일치입니다.

오프라인 결과는 실제 FastAPI의 요청 body 검증에서 422가 발생한 관측과 일치합니다. 이 스크립트는 HTTP 요청을 보내거나 API 오류 body를 새로 수집하지 않았습니다. router/graph/공간실행도 호출하지 않았습니다. 따라서 이를 GIS 실행 실패, source coverage 차단, 올바른 NEEDS_USER_INPUT 응답, 또는 공간검색 0건으로 채점하면 안 됩니다.

다음 수정 버전에서 문맥이 선택 항목이라는 API 계약을 유지하려면 `dict | None = None`처럼 nullable 형식을 명시하는 것이 후보입니다. 이후 null·생략·{}·잘못된 컨테이너 형식과 실제 missing-polygon 경로를 함께 검증해야 합니다. 의미상 필요한 기준 geometry가 없으면 오케스트레이터는 NEEDS_USER_INPUT을 반환하고 실제 공간 실행을 하지 않아야 합니다.

현재 운영 소스와 신규 원문 요청은 변경하지 않았습니다. null을 {}로 바꾸어 현재 수집을 통과시키는 방식은 원입력을 바꾸므로 사용하지 않습니다. 첫 8건, HTTP 오류, 이후 별도 수집 구간은 부모 수집 보고서에서 구분해 보존합니다.

재현 결과와 schema/source SHA: `reproduction_v1.json`.
외부 연결 시도: 0회. 연구 GOLD·홀드아웃 미사용.
