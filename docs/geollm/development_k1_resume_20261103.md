# K1 재개: 운영 오류 수리와 연구 재동결

2026-11-03 사용자가 중단한 작업의 재개를 승인했다. 연구 감사, 운영 검색 대상 전달, 운영 PDF 임베딩을 세 에이전트에 분담하고 부모가 교차검증과 통합 검사를 수행했다. 홀드아웃 본문은 열람하거나 실행하지 않았다.

## 원인과 조치

| 구분 | 실제 원인 | 조치·범위 |
|---|---|---|
| 중단 로그 | 사용자 종료 때 worker exit137·proxy 연결 종료 | 자발적 모델 실패로 재분류하지 않음. 기존 raw4/18과 영수증 보존 |
| 연구 재현성 | 실제 소비하는 legacy FC JSON 및 원본 FC XML이 동결 목록에서 빠짐 | JSON·XML·신규 언급 receipt를 명시적으로 pin. 누락·외부경로·SHA 불일치 차단 |
| 문서 검색 대상 | 등대 명칭이 제품명 S-101로 대체돼 generic 검색 | 원문 subject·FC 후보·제품을 분리해 전달. generic Light를 임의의 실제 FC 코드로 교체하지 않음 |
| 코드 namespace | legacy Wreck159와 frozen 원천 Wreck101의 숫자 체계 불일치 | 개념 resolver 숫자는 진단용 후보로 한정. 원천에 바인딩된 executor의 코드는 유지. 공식 radius 경로가 잘못 실행됐다는 기존 증거와 혼동하지 않음 |
| DB 접속 오류 | 호스트5433의 인증 오류 메시지 CP949를 UTF-8로 읽으며 UnicodeDecodeError | 명시 target·인증 실패의 안전한 안내. 운영 database 이름 검사·CAS·archive 유지, 자동 endpoint 전환/재적재 없음 |
| PDF 지명 언급 단절 | 새 청크 ID로 교체된 뒤 old ID 기반 지식 edge가 이어지지 않음 | 독립 이름 목록·새 본문 exact span·원본/쪽/내용 hash 검증된 관계만 별도 receipt로 연결. 기존 graph 파일은 보존 |
| 운영 배포 원본 경로 | 컨테이너에 Dataset 마운트가 없어 실제 PDF SHA 검증 불가 | Dataset 읽기 전용 마운트 추가. 원본 검증 gate 유지, 실패 원본과 수정 후 응답 별도 보존 |

## 확인한 임베딩 범위

운영의 신규 PDF 2,215개는 모두 ACTIVE, 이전 2,215개는 SUPERSEDED다. 신규 벡터는 1,024차원과 고정 bge-m3 digest를 사용하며 적용 영수증과 현재 행/벡터가 일치했다. 43개 PDF의 1,421쪽에서 2,215개 span을 다시 추출해 불일치 0개를 확인했다. 부산항 입구 semantic 검색은 신규 PDF 4개를 반환했다. 이 검증에는 Qwen 설명 정확도나 좌표의 실제 객체 일치까지 포함되지 않는다.

기존 언급 후보 2,119개 가운데 826개를 397개 신규 청크에 연결했다. 1,285개는 독립 이름 목록에서 확인되지 않았고 8개는 신규 본문 exact span을 확인하지 못해 보류했다. 보류 이름 전체가 잘못된 지명이라는 뜻은 아니다. 복구한 연결도 `retrieval_only`, `coordinate_authority=false`이며 실제 공간 객체 식별을 승인하지 않는다. 이미지·geometry 연결과 전체 Dataset 완전성은 별도 남은 일이다.

운영 PDF 새 ID와 연구 frozen corpus ID의 교집합은 0개다. 연구에는 교체 전 PDF 2,215개를 포함한 기존 23,215개 chunk를 유지한다. 이번 K1은 동일 연구 데이터에서 코드·계약을 비교하며 운영 PDF 개선 효과를 측정한 실험으로 해석하지 않는다.

## 검증 자료

- `outputs/k1_resume_independent_20261103_v1`: 중단 원본35·CSV6·당시소스337·GOLD·운영/연구 분리 감사.
- `outputs/k1_resume_audit_20261103_v1`: 원본4개 원인 대조, 새 source pin, 독립 운영 diff 검토, 부모 테스트 로그.
- `outputs/embedding_resume_audit_20261103_v1`: 실제 DB·PDF43·lexical/semantic·접속 오류 및 새 언급 연결 검증.
- `outputs/document_target_authority_live_20261103_v1`: 운영 서버 재기동 뒤 대표·부정 SSE 검증.

부모 최종 통합 **741개 테스트 통과**(167.21초). 앞선 연구640·운영 대상128·임베딩85·독립 운영24·동결31 검사는 범위가 겹치므로 합산하지 않는다. 운영 API9건 및 Dataset ro 배포 후 대표3건은 transport 오류0·서비스 소스변경0이다. Q4는 11건 실행, 선택영역 누락은 네 실행 flags false, 명시 POINT의 Wreck1km는 code101·독립 SQL0건(최근접1081.288m)을 확인했다. 배포 후 부산항 입구 신규PDF3·지명연결3도 원문 검증에 통과했다. [운영 검증](document_target_authority_20261103.md)과 연구 결과는 구분한다. 연구 결과 UI는 Development K1 진행 경로와 확장 fault 경로를 인식하도록 보완했고 관련 17개 테스트가 통과했다. 완료 인용 대상 v6와 새 진행 상태는 분리한다.

## 새 실행과 남은 단계

[새 동결 실행계약](../../research/marine_geollm_scie/protocol/development_k1_resume_20261103_KR.md)을 따른다. 운영 ca75a90·연구 ba335c9를 별도 커밋한 뒤 2026-11-03 14:55 KST에 새 `20261103_development_k1_rq_v2`를 시작했다(실제 supervisor9832, launcher17688). snapshot `outputs/scie_development_k1_rq_20261103_v2`에서 실제 연구 DB6관계 재추출·SHA 일치와 342개 소스 동결을 확인했다. profiles·RQ3계약·실제 SQL진단8도 exit0이다. 현재 P1부터 기본144·확장207을 새로 수집하며 전체 비교는 미완료다. v1에 이어 쓰지 않는다. `status.json`과 실제 PID·단계 로그를 대조한다.

수집 뒤 새 B1/B2 답변36개를 AI 주석하고 frozen finalizer를 통과해야 K1 완료다. 이전 raw·AI 주석·인간 채점을 재사용하지 않는다. K5, ablation, 새 답변의 독립 인간 의미 정확도, 최종 untouched holdout은 별도 후속이다. 운영 등대의 generic FC 연결·DCEG의 정확한 객체/속성 근거는 충분하지 않으면 PARTIAL로 남기며 이를 성공으로 바꾸지 않는다.
