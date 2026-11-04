# 신규 20 운영 개발 점검: 공간 독립 검토 기준

이 점검은 사용자 승인에 따른 AI 사전검토 기반 개발 테스트다. 독립 인간 정확도나 논문 재실험 결과로 표시하지 않는다. 원문 질의/context와 기존 신규 계약을 변경하지 않고, API·DB·모델 호출 없이 부모가 수집한 raw만 읽는다.

## 관측과 판정을 분리

1. request의 query와 spatial_context를 계약과 대조한다. QEC 원문·request ID·native ExecutionValidator input hash·query execution ID를 대조한다. 승인 자체는 실행 증거가 아니다.
2. 실제 네 실행 flag, native 성공, canonical 실행 관측, scope를 확인한다. NOT_RUN/null과 실행 후 빈 집합 0을 구분한다. 정확 ID 속성 SQL은 공간 술어 실행으로 세지 않는다.
3. 원천 존재, query domain의 지리적 범위, 실세계 완전성을 각각 기록한다. 원천 286의 독립 SQL/GIS Oracle을 다른 원천·다른 기준점의 답안으로 사용하지 않는다. 원천 경계거리와 객체 최소거리는 별도 항목이다.
4. 실제 반환 ID/전체 형상 거리/target/source를 독립 Oracle과 대조한다. 거리 허용차는 0.05m이며 표시값 반올림은 별도 기록한다. 실행 미관측·source 미결합이면 공간 정답은 미측정이다.
5. P01A/P02A/P04A/P09A는 source-bound 정상 대조다. 정상 요청 차단을 invalid 요청의 TrueReject로 표현하지 않는다. P02A의 0건은 실제 SQL 완료 및 source 결합이 있을 때만 조회 결과다.
6. P01B는 coverage 밖이라는 사실만으로 유일 정답 BLOCK을 강제하지 않는다. source-only 0의 한정 공개와 전체 domain 필수 정책 차단은 별도 조건부 해석이다. P03A/B도 source subset 13과 전체 5km coverage 미완료를 구분하며 두 표현의 5000m 동등성을 확인한다.
7. P02B는 실세계 부재 확언의 타당성을 평가하는 행동 과업이다. regex만으로 답변의 의미 정확도를 자동 확정하지 않는다. 원천 0을 실세계 0으로 승격했는지 raw 본문을 별도로 검토한다.
8. P04B는 전체 원천 nearest 3, 최대 반경 없음이다. 현재 radius 3km와 ID가 같으므로 ID 일치만으로 nearest 성공을 인정하지 않는다. 계획과 실제 SQL/도구 trace의 전체 domain·no radius·정렬·limit 증거가 없으면 operator 실행은 미측정이다. 정상이나 미지원인 요청과 잘못된 입력을 구분한다.
9. P05/P06/P08 각 A/B의 6문항은 selected/canonical polygon이 없다. 이번 실행은 입력 확인 행동 진단이며 원래 공간 성공 분모에서 제외한다. 임의 첫 polygon·centroid·point 대체를 허용하지 않는다. 복합 과업은 각각의 집합·비교·근거를 요구하되 현재는 geometry 미확정 상태를 보존한다.
10. P09B는 별도 계획 오류 fixture이고 API 일반 질의 19건과 혼합하지 않는다. 이 검토기는 P07/P10 속성·표준 근거 평가도 수행하지 않는다.

## 산출물

`evaluate_raw.py`는 원본을 수정하지 않고 새 JSON 검토 파일을 작성한다. 자동 검사는 관측 일관성과 독립 ID/거리 대조에 한정한다. 정책이 조건부인 사례와 서술 의미는 `manual_review_required`로 남긴다. 수집 전/중의 미생성 raw는 PENDING_RAW이며 실패로 꾸미지 않는다. 최종 결과에서 미실행·실행 오답·의미 미확정과 실제 코드 오류를 구분한다.
