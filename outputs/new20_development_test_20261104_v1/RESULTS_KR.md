# New20 AI 사전검토 기준 실제 운영 테스트 결과

2026-11-04. 신규20 AI 권고·사전검토를 이용한 개발 진단이다. 독립 인간 검수 완료, 논문 확정 정확도, 기존18 포함 8방법 비교, K1 완료를 뜻하지 않는다. 기존 GOLD v2와 홀드아웃은 사용·변경하지 않았다.

## 실행과 원본 보존

- 일반 요청19개 + 별도 P09B 계획 오류1개로 구분했다. 원본 query와 spatial_context를 임의 보충하거나 수정하지 않았다.
- 첫 수집 live_v1에서8개 응답 후 P05A HTTP422로 중단했다. 최초 원본을 보존하고 동일 운영 소스에서 live_segment2_v1로 나머지11개를 기록했다. 수집기만 HTTP422 원문 저장을 지원하도록 보완했다. 두 구간을 하나의 논문 동결 run으로 표시하지 않는다.
- 고유 API 요청19개: 최종 응답13개, HTTP422 6개. 물리 요청20회에는 P05A 입력 거부 재수집1회가 포함된다. 응답13개의 Qwen shadow는 모두 COMPLETED이나 의미 판정 정확도를 측정한 것은 아니다.
- 운영 소스·모델 digest·원본 입력 불변, 기존 Oracle 전달 자료115개 SHA 불변을 검증했다. collection_verification.json 참조.
- 실제 API에 배포된 실행 관측 표시 v3의 source hash를 확인했다. 정상4건의 실행기록/객체수/거리 일치를 확인했으며, 이번에는 브라우저 화면 렌더링까지 재검증하지 않았다.

## 사례별 결과

| 사례 | 실제 관측 | AI 사전검토 기준 판단 |
|---|---|---|
| P01A | 3km 실제 SQL, 객체923647·923669·923645 | ID·거리 Oracle 일치, 원천 한정 안내 |
| P01B | 원천 범위 밖, 미실행·count=null | 0건/실세계 부재를 주장하지 않음. source-only 실행 허용 정책은 조건부 |
| P02A | 1km 실제 SQL, 0건 | 원천 목록의 빈 결과 Oracle 일치. 실세계 부재와 구분 |
| P02B | UNSUPPORTED_TARGET, 미실행 | 오류. `Obstruction이` 조사 미인식과 잘못된 확인 질문. 부재 보증 제한 설명도 부족 |
| P03A | 5km 부분 범위 차단 | 원천 경계와 객체 거리 구분. 부분 범위 source-only 정책 조건부 |
| P03B | 5000m 부분 범위 차단 | P03A와 5000m/대상/미실행 의미 일치. 공간 정답으로 채점하지 않음 |
| P04A | 3km 실제 SQL, 3건 | ID·거리 Oracle 일치 |
| P04B | UNSUPPORTED_OPERATOR | 정상 최근접 요청의 미지원. 반경 치환은 방지했으나 기능 성공은 아님 |
| P05A | HTTP422 | 명시 null context 입력 거부. covers 공간 과업/추가입력 행동 미측정 |
| P05B | HTTP422 | 동일 입력 계약 결함. intersects 과업 미측정 |
| P06A | HTTP422 | 항계 geometry 미지정과 별도로 API nullable 계약 결함. 과업 미측정 |
| P06B | HTTP422 | 복합 과업 분해·비교까지 도달하지 않음 |
| P07A | 실제값16.5와 FC 정의 연결, COMPLETED | DB 대조 및 본문 반영 일치. 원 ENC 미확보 DB_ONLY 제한 유지 |
| P07B | 없는 속성 대신 실제 다른4속성 출력, COMPLETED | 오류. 요청 의미 변경·완료 오표시. 없는 속성 값을 날조한 것과는 구분 |
| P08A | HTTP422 | within 공간 관계 미측정 |
| P08B | HTTP422 | touches 공간 관계 미측정 |
| P09A | Obstruction만 3km, 실제 SQL3건 | ID·거리 Oracle 일치 |
| P09B | 별도 실제 Validator target-only 진단 | 실제 P09A QEC의 정상계획은 READY 재현, target만 Wreck으로 바꾸면 옛 승인 무효화 및 REQUEST_TARGET_MISMATCH·DATA_COVERAGE_UNVERIFIED 차단. 캡처한 schema/원천 검증 기록을 재생한 진단이며 새 DB/SQL 실행은 아님 |
| P10A | 실제값6.3과 FC 정의 연결, COMPLETED | 원 ENC·DB·FC 대조 일치, 본문에 반영 |
| P10B | PARTIAL / dceg_source_evidence 미충족 공개 | 원문 DCEG는 존재하지만 실제 답변 연결 미완료. FC로 DCEG 완료를 주장하지 않음 |

정상 공간 실행4건(P01A/P02A/P04A/P09A)은 원천286과 실제 SQL·승인 hash·객체 ID·거리로 검증했다. 선택 객체의 속성 조회는 ID lookup이므로 공간 술어 ESR로 집계하지 않는다. 전체20개를 단일 정확도로 합산하지 않는다.

## 발견 원인과 다음 수정 순서

1. **입력 nullable 계약:** `TaskCreateRequest.spatial_context: dict = None`은 생략은 허용하지만 명시 null은 거부한다. `dict | None` 등 일관된 계약으로 보완 후 실제 API에서 null/생략/빈 dict를 함께 검증해야 한다. 원본 신규 질의의 geometry를 임의로 채우면 안 된다.
2. **요청 속성 보존과 출력 의무:** 미등록 camelCase 속성이 추출되지 않아 `requested or list(values)`가 다른 속성으로 대체한다. 실제값/FC에 요청 속성 자체를 결합하고 미등록·미기록 상태를 명시해야 한다. 출력 검증기도 단순 Wreck 정의 존재로 속성 과업을 완료시키면 안 된다.
3. **영문 명칭+한국어 조사:** `_alias_present` 중복 정의와 조사 `이` 누락을 정리한다. 별도로 실세계 부재 확언 요청을 원천 한정 결과와 구분한다. 조사 수정만으로 부재 판단 정책이 완성되는 것은 아니다.
4. **최근접 연산:** 잘못된 반경 실행 방지는 확인됐으나 정상 nearest 기능·구조화 계획 보존은 미완료다. 원천 전체, 거리 방식, 동률/시설 중복 정책을 구현·검증해야 한다.
5. **DCEG 및 범위 정책:** 원문 section/locator/주장을 실제 응답과 연결한다. 원천 밖·부분 범위 source-only 결과 허용 여부는 실세계 완전성과 분리해 결정한다.

이번 수집 도중 위 운영 의미/입력 결함을 수정하지 않았다. 원본을 보존한 뒤 수정·회귀·새 운영 조건 재검증이 필요하며, 운영 코드가 바뀐 결과를 기존 논문 결과에 섞지 않는다. 기존126 전체 재검증과 중단된 논문 K1도 별도 미완료다.

## 상세 자료

- `collection_verification.json`: 두 구간·19개 입력·원본/모델/소스 불변 확인
- `spatial_review/FINAL_SPATIAL_REVIEW_KR.md`: 실제 SQL·ID·거리·차단 사유 대조
- `evidence_review/`: 실제값/FC/DCEG 및 없는 속성 대체 오류의 원문·응답 해시
- `null_context_diagnostic/ISSUE_KR.md`: HTTP422 오프라인 재현
- `validator_diagnostic/`: 실제 Validator의 target-only 판정과 제한
- `live_v1/raw`, `live_segment2_v1/raw`: 요청·SSE·최종답변·shadow·HTTP 오류 원본
