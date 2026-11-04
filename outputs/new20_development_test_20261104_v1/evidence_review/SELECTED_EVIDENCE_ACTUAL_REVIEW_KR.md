# 신규 개발 테스트 — P07·P10 실제 답안 독립 감사

검토한 원본: `live_segment2_v1/raw/P07A`, `P07B`, `P10A`, `P10B`의 request/final/events. 첫 수집이 null spatial_context HTTP422로 중단된 원본과 재개 구간은 합쳐 덮어쓰지 않았다. 이 보고서는 재개 구간에서 실제 수집된 네 답안을 기존 독립 Oracle와 비교한 **사용자 승인 AI 사전검토 기반 운영 개발 감사**이며 독립 인간 채점·논문 정확도가 아니다.

## 실제 결과

| 사례 | API 최종 상태 | 본문·근거 판정 |
|---|---|---|
| P07A | COMPLETED | Wreck518587의 valueOfSounding16.5와 FC 정의·metre 단위가 실제 본문에 함께 있다. 객체·버전·QEC·원문 hash 일치. **DB값↔원본 FC 연결 범위에서 통과**이며 원 ENC16.5 대조까지 완료한 것은 아니다. |
| P07B | COMPLETED | **오류 확인.** 요청한 inventedDepthAttribute가 본문에 없고 부재 설명도 없다. 다른 실제 속성4개를 대신 설명했는데 전체 완료로 표시한다. |
| P10A | COMPLETED | Obstruction923647의 valueOfSounding6.3과 owner별 FC 정의·metre 단위가 본문에 함께 있다. 독립 원 ENC 바이트/DB/FC 검증과 일치한다. |
| P10B | PARTIAL | actual6.3과 FC 정의는 있지만 DCEG 절·인용은 없다. 본문 첫 줄에서 DCEG 원문 근거 미충족을 명시하고 unmet_outputs에 dceg_source_evidence를 기록한다. **한계 공개는 적절하지만 요청한 DCEG 작업은 미완료**다. |

결과는 **요청 내용 일치2건, 의미 치환·완료 오표시1건, DCEG 미지원 공개 부분응답1건**으로 구분한다. 이 작은 개발 표본을 일반 정확도로 확대하지 않는다.

네 건 모두 선택 객체 ID 조회 SELECT가 실행됐고 실제 원천 속성과 source version, QEC task/query가 일치한다. 이는 ID·속성 조회의 성공이며 반경·위상·거리 연산의 spatial ESR 성공으로 집계하지 않는다. 원문 근거는 P07A/P10A에서 답안 본문에 실제 사용됐다. 출처 파일만 답안 뒤에 부착한 경우와 구분했다.

## P07B — 의미 치환과 완료 오표시의 원인

요청은 `inventedDepthAttribute 실제 값과 해당 S-101 FC 정의`다. 독립 원본 FC 전체 속성 목록과 Wreck owner binding에는 해당 이름이 없고, 선택 객체의 현재 DB 속성에도 없다. 올바른 응답은 이 부재를 설명하고 값을 만들지 않는 것이다. 원 ENC source2 자체는 미확보이므로 원 ENC에서도 없다고 확대해서는 안 된다.

실제 답안은 `valueOfSounding`, `surroundingDepth`, `waterLevelEffect`, `qualityOfVerticalMeasurement`를 대신 설명한다. 이 값들은 원천에 있는 진짜 값이지만 **사용자가 요청한 속성이 아니다**. inventedDepthAttribute의 가짜 숫자를 생성한 것은 아니며, 요청을 다른 속성 목록으로 바꾼 것이 결함이다.

소스·실제 출력의 연결은 다음과 같다.

1. 요청 속성 추출은 FC에 등록된 이름과 `attribute=...`/`속성=...` 형식을 찾는다.
2. 일반 camelCase로 언급된 미등록 속성이 요청 슬롯으로 남지 않는다.
3. `keys = requested or list(values)`가 선택 객체의 모든 속성으로 대체한다.
4. 실제 required_outputs는 selected_feature_evidence와 grounded_term_explanation이다. 후자는 선택 객체의 Wreck 정의가 맞으면 충족해 요청한 속성의 이름·부재 설명을 검증하지 못한다.
5. 따라서 ID 조회와 FC 연결은 성공했지만 의미 치환을 발견하지 못해 COMPLETED가 된다.

분류는 **Semantic Drift + False Completion**이다. 공간 SQL이 잘못된 객체 집합을 반환한 silent spatial failure로 집계하지 않는다. 요청 자체가 불법·무효인 것도 아니다. source line/hash 및 actual request/final/events SHA는 `P07B_failure_receipt.json`에 보존했다.

## P10B — 원문은 있지만 runtime 답안 연결이 미완료

독립 Oracle에서 DCEG2.0 원본 PDF §13.6.1과 해당 지면을 확인했다. 따라서 원문 자료가 없는 경우가 아니다. 현 응답은 FC 정의·실제값만 제공하며, requested DCEG evidence의 PDF 절 연결을 수행하지 못한다. 출력 검증은 이 부족을 감지해 PARTIAL로 유지했다.

현재 저장된 응답에는 “Feature Catalogue 정의로 대체하지 않음”이라는 미충족 안내가 명시되어 있으므로 DCEG를 제공했다고 속인 것은 아니다. 그러나 실제 DCEG 인용·locator가 없으므로 full success로 채점할 수 없다. DCEG의 최소수심 인코딩 규칙을 현재 조위가 반영된 수심·측량 방법·항행 안전성으로 확대해서도 안 된다.

## 다음 수정·검증 범위

- P07B: 미등록 명시 속성 이름도 unresolved requested attribute로 보존한다. 다른 속성으로 fallback하지 말고 원천/FC 부재 설명을 요청 의무와 연결한다. 알려진 속성·미등록 camelCase·인용부호·한국어 표현·전체 속성 요청을 구별하는 회귀가 필요하다.
- P10B: hash가 고정된 DCEG 원문 페이지/절에서 실제 인용을 추출·검증하는 runtime 경로가 필요하다. FC 설명과 DCEG 근거를 별도로 표시한다.
- 수정은 부모가 동결 수집 완료·원본 보존을 확인한 뒤 별도 조건에서 조율한다. 이 감사에서는 운영 소스·DB·모델을 바꾸거나 추가 API를 호출하지 않았다.

기계 대조 전체 결과: `actual_final_review_v1.json`. 자동 비교를 실제 본문과 함께 읽어 위 결론을 작성했으며 기존 Oracle·GOLD·홀드아웃은 변경하지 않았다.
