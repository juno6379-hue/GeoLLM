# 운영 PDF 임베딩 재개 점검 및 지명 언급 연결 보완 — 2026-11-03

## 결론과 범위

운영 DB에 적용된 PDF 43개 원문의 새 청크 2,215개는 모두 ACTIVE이며, 1,024차원 임베딩과 고정 bge-m3 digest가 일치한다. 교체 전 2,215개는 SUPERSEDED로 보존되어 있다. 원본 PDF를 다시 열어 페이지 추출문과 청크의 정확한 문자 구간을 대조한 결과 2,215개 모두 일치했다. 이번 점검으로 재임베딩하거나 다시 적재할 이유는 발견되지 않았다.

실제 발견한 결함은 세 가지다. Windows 로컬 PostgreSQL의 인증 오류가 문자 디코딩 오류로 표시되었고, PDF 청크 ID 교체 후 옛 ID에 연결된 지명 언급 간선이 새 검색 문서에 연결되지 않았다. 운영 컨테이너에는 Dataset 원본 마운트도 없었다. 접속 오류 안내를 수정하고, 엄격한 원문 검증을 통과한 지명 언급만 별도 receipt로 연결했으며 Dataset을 읽기 전용으로 연결했다. 기존 DB·노드·간선은 수정하지 않았다.

이 결과는 운영 자료 감사다. 연구 DB의 옛 frozen PDF 2,215개, GOLD, 홀드아웃, 과거 실험 원본을 교체하지 않았다. 원문 대조 성공은 실제 세계의 동일 장소·좌표·CRS 검증 완료를 뜻하지 않는다.

## 실제 DB와 원문 대조

증거 디렉터리: `outputs/embedding_resume_audit_20261103_v1/`.

| 검사 | 실제 결과 | 증거 |
|---|---:|---|
| 운영 전체 청크 | 25,738 = ACTIVE 23,215 + SUPERSEDED 2,523 | db_summary.json |
| 전체 NULL 임베딩 | 0 | db_summary.json |
| PDF 교체 배치 | 새 ACTIVE 2,215 / 옛 SUPERSEDED 2,215 | db_summary.json |
| 적용 receipt와 현재 4,430행 대조 | ID 집합 일치, 본문·metadata·벡터 불일치 0 | db_summary.json |
| 새 PDF 임베딩 | 2,215개 모두 1,024차원·동일 digest | db_summary.json |
| 본문 SHA = 임베딩 입력 SHA | 2,215/2,215 | db_summary.json |
| 페이지·source locator·문자 span | 2,215/2,215 존재 | db_summary.json |
| 원본 PDF SHA + 재추출 페이지 SHA + 정확한 span | 43 PDF / 2,215청크 통과, 실패 0 | pdf_source_verification.json |
| 숫자 문자열 보존 | 2,215/2,215 | db_summary.json |
| 보존 archive | BEFORE 2,215 / AFTER 4,430 | db_summary.json |

고정 모델 digest: `7907646426070047a77226ac3e684fbbe8410524f7b4a74d02837e43f2146bab`.
원래 apply receipt SHA: `b5dd5043be10ef1d49717d06d8221aef01ca877367ff1028780d2ef5ffc1a7dc`.
배치: `source-fields-v3-97ad32353385dd59`.

pypdf 6.18.0으로 독립 재추출했다. 일부 PDF의 object-offset 경고가 있었으나 해당 청크 span 대조는 모두 통과했다. 도표·사진·배치 전체의 시각적 정확성을 검증한 결과는 아니다. 새 청크 metadata에는 geometry/bbox/image/figure 정보가 없으며, `coordinate_authority=false`다. 모든 좌표의 실제 대상 연결이 완료됐다는 주장은 하지 않는다.

## 실제 검색 활용

수정 전 실행 중인 API에서 lexical-only 5개 질의(신포항, 주문진항, 부산항 입구, SOLAS, SEOSURA)를 실행했다. 모두 COMPLETED이며 각 5개 문서가 반환되었다. 부산항 입구에는 새 PDF 청크 3개가 포함되었고, 저장 본문·페이지와 일치했다. 나머지 질의가 반환한 다른 ACTIVE 기존 자료는 SUPERSEDED 대상과 구분했다. 증거는 `lexical_0.json`~`lexical_4.json`, `lexical_summary.json`이다.

모델 사용을 부모와 직렬 조율하여 부산항 입구 semantic 검색 1회만 추가했다. query embedding 1회, 답변 생성 0회, DB 쓰기 0회다. `source_scoped_lexical_and_vector`에서 새 PDF 청크 4개를 반환했고, similarity는 약 0.5995/0.5570/0.4906/0.4417이었다. similarity는 정답 확률이 아니다. 증거는 `semantic_api.json`, `semantic_summary.json`이다.

저장된 실제 API 문서에 신규 consumer를 직접 적용하여 실제 PDF SHA까지 검사했다. lexical 문서는 3개 지명 언급 링크, semantic 문서는 8개 링크가 VERIFIED이며 거부 0이었다(`local_mentions_consumer.json`). backend 재시작 후 live lexical 재검증은 아래 후속 기록에 별도로 남긴다. 이 절의 검색 검증만으로 최종 대화 답변이 모든 근거를 적절히 사용했다고 간주하지 않는다.

## 지명 언급 단절 원인과 보완

기존 `outputs/coastal_knowledge/edges.jsonl`의 2,119개 `mentionsPlaceName` 간선은 교체된 옛 PDF 청크 584개를 가리켰고 새 ID에 연결된 간선은 없었다. 따라서 새 본문 검색은 되지만 exact subject ID로 읽는 지명 연결은 빠졌다.

새 receipt는 원래 간선을 그대로 복사하지 않는다. 다음 조건을 모두 만족해야 한다.

1. 현재 ACTIVE 청크의 original/supersedes ID가 기존 간선의 subject와 일치한다.
2. 원본 source SHA·페이지·source locator·현재 본문 SHA가 일치한다.
3. 지명이 새 본문의 정확한 문자 구간에 실제 존재한다.
4. 독립적으로 읽은 운영 해양지명/소형선항만 이름 목록에 동일 이름이 있다.
5. 런타임에도 현재 본문·문자 구간·PDF 실파일 SHA를 다시 확인한다.

결과는 **826개 링크 / 새 청크 397개**다. **1,293개는 보류**했다: 독립 이름 목록 미일치 1,285개, 새 본문 exact span 미일치 8개. 미일치 1,285개 모두가 잘못된 지명이라는 뜻은 아니다. 미등록 실제 지명이 포함될 수 있으며, 기존 추출 결과에는 `이항로지에수록된사항` 같은 비지명 후보도 있다. 모델로 이름이나 빠진 문장을 추정하여 채우지 않았다.

receipt: `data/source_verification/pdf_mentions_20261103_v1.json`

SHA256: `fcae5f84876d72548a672c53ffdcdf8b0c06f387e6d69a32cc599f89bae69706`

범위는 `SOURCE_BOUND_LITERAL_NAME_MENTION_NOT_REAL_WORLD_OBJECT_IDENTITY`다. 모든 신규 링크는 retrieval_only/coordinate_authority=false이다. 이름 목록의 source ID는 이름 대조 근거이며, 해당 문장의 실세계 객체 ID나 좌표를 확정하지 않는다. 옛 연구 청크 ID는 consumer가 receipt/PDF 파일을 읽기 전에 NOT_APPLICABLE로 반환한다. 기존 노드·간선 파일의 SHA는 변경되지 않았다.

## 접속 오류와 수정

호스트 5433의 IPv4 listener는 Windows `postgres`, IPv6 listener는 Docker backend였다. 실제 host 인증 시 libpq가 지역화된 오류를 UTF-8로 해석하지 못해 UnicodeDecodeError를 표시했다. 해당 오류는 인증 실패이며 PDF 임베딩 손상 증거가 아니다. native PostgreSQL을 종료하거나 포트를 변경하지 않았다.

신규 `scripts/operational_source_connection.py`는 명시 PostgreSQL URL의 DB 이름과 실제 `current_database()`가 모두 `gbhd_s101`인지 확인한다. 실패는 비밀번호·사용자 정보·원본 DSN·예외 체인을 노출하지 않는 오류로 변환한다. 자동 endpoint 전환은 하지 않는다. 이 신원 검사는 DB 이름 수준이며 서버 fingerprint 검증은 아니다. 기존 apply 코드에도 DB 이름 검사와 CAS 확인이 있었으므로 무검증 apply였다고 해석하면 안 된다.

실제 host 접속은 안전한 `OPERATIONAL_DB_AUTHENTICATION_FAILED`로 반환되었다. 호스트 5433의 인증 실패 자체를 해결하거나 native PostgreSQL을 중단한 것은 아니다. 동일 helper를 현재 backend 컨테이너의 `S101_DB_URL`로 실행한 읽기 전용 검사는 `gbhd_s101 / read_only=on / serializable`을 확인했다(`connector_after.json`). 실제 사용 가능한 경로는 기존 운영 backend 환경의 `db:5432/gbhd_s101`이며, localhost5433으로 자동 우회하지 않는다. 운영 조회는 `docker exec an_geollm_postgis psql -U postgres -d gbhd_s101`의 읽기 전용 트랜잭션으로 수행했다. 인증키와 비밀번호는 보고서에 포함하지 않는다.

## 재현과 보존

오프라인 builder는 DB·네트워크·모델을 호출하지 않는다. 명시 입력 5개 SHA를 검증한 뒤 결정적으로 receipt를 생성하며, 기존 출력 파일은 덮어쓰지 않는다. 이번 실행에서 재생성 바이트 SHA가 runtime receipt와 일치했다.

```powershell
.venv/Scripts/python.exe -X utf8 scripts/build_pdf_revision_mentions.py --pins data/source_verification/pdf_mentions_20261103_v1.inputs.json --source-audit outputs/embedding_resume_audit_20261103_v1/pdf_source_verification.json --observed-rows outputs/embedding_resume_audit_20261103_v1/db_rows_without_vectors.json --source-edges outputs/coastal_knowledge/edges.jsonl --source-nodes outputs/coastal_knowledge/nodes.jsonl --name-catalogue outputs/embedding_resume_audit_20261103_v1/name_catalogue.json --output <존재하지_않는_새_파일.json>
```

최종 관련 회귀 **85 passed, 2 warnings**: revision mentions, offline builder, operational connection, CSV revision, 기존 source revision worker, coastal knowledge, dataset answer/audit. 앞선 20·32건과 중복 합산하지 않는다. byte tampering, 본문/page/source/span 변경, SUPERSEDED, 권위 승격, old research no-op, 입력 hash 변경, 출력 덮기 거부를 포함한다.

기존 다른 작업자의 `scripts/repair_source_document_revisions.py`, `tests/unit/test_source_revision_worker.py`는 작업 전후 SHA가 동일하다. 원본 nodes/edges도 동일하다(`preservation_checks.json`). 원본 PDF, 기존 apply receipt, DB, 연구 DB 및 옛 run을 변경하지 않았다.

## 후속 live 검증

첫 재시작 후 live lexical에서 부산항 입구의 새 PDF 3개는 검색됐으나 3개 모두 `SOURCE_UNAVAILABLE_OR_INVALID`였다. 컨테이너 mount 목록에 Dataset이 없었기 때문이다. 원본 `postrestart_lexical_0.json`~`1.json` 및 summary를 보존했다. 로컬에서 성공했다는 이유로 컨테이너의 원본 검증을 생략하지 않았다.

부모 승인과 다른 에이전트의 API 종료 확인 후, clean `docker/docker-compose.yml` backend volumes에 `../Dataset:/app/Dataset:ro` 한 줄을 추가했다. `docker compose -f docker/docker-compose.yml up -d --no-deps --no-build backend`로 backend만 재생성했다. 실제 mount가 `/app/Dataset`, `RW=false`임을 `dataset_mount.json`에 기록했다. 기존 9개 SSE 결과는 보존했고 변경 후 대표 SSE 재검증은 라우팅 에이전트가 별도로 수행한다. 첫 연결 시도는 애플리케이션 초기화 중 RemoteDisconnected였으며 기동 완료 후 재검증했다.

모델 호출 없는 후속 실제 API 결과(`postmount_lexical_summary.json`):

| 질의 | 검색 | 새 PDF 청크 | 새 지명 링크 | 검증 |
|---|---|---:|---:|---|
| 부산항 입구 | COMPLETED / source_scoped_lexical | 3 | 3 | VERIFIED, 거부 0, exact source/page/content/span 3/3, 좌표 권위 false |
| 다대포항 | COMPLETED / source_scoped_lexical | 0 | 0 | 다른 ACTIVE 자료 경로, 신규 PDF 링크 NOT_APPLICABLE |

원문 43개/2,215청크 및 연결 826개 receipt의 검증과 실제 검색 경로 적용은 확인했다. 그림·공간 geometry·좌표의 실제 대상 ID 전체 검증 및 모든 최종 답변의 근거 활용은 여전히 별도 과제다. 이번 보완에 재임베딩·DB 쓰기·연구 corpus 교체는 없다.
