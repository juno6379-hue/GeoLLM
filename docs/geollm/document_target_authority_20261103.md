# 문서 주제 전달과 실행 코드 권위 분리 — 운영 검증 인계

2026-11-03. 운영 수정과 Development K1 연구 재실행을 분리한다. 아래 수치는 운영 회귀 점검이며 논문 정확도·인간 검수 결과가 아니다. 기존 연구 run, GOLD, 홀드아웃은 수정하지 않았다.

## 원인과 수정

`graph.py`의 fast standard RAG가 한정된 표준 이름만 `target_objects`에 담아 원문 주제인 등대 대신 S-101을 `target_term`에 넣었다. `catalogue_document.document_targets()`가 원문 주제, 실제 FC 후보, 제품명을 분리하고 graph가 주제를 보존하도록 수정했다. canonical 후보도 원문에 나타난 경우에만 문서 주제로 반영한다.

`catalogue_document.py`는 여러 FC 후보를 문서 설명으로 제시하고, 미등록 후보를 숨기지 않고 PARTIAL로 남긴다. 공간 조회와 속성 설명의 복합 요구를 FC 정의만으로 완료하지 않는다. 원문 FC 파일/해시 및 ExecutionValidator 승인 조건을 유지했다. 파일 누락·파손은 후보를 만들지 않는 안전한 결과로 처리한다.

`FeatureResolver`의 legacy 숫자 코드를 실행 슬롯으로 전달하던 경로도 분리했다. 로컬 목록의 Wreck 159와 실제 운영/연구 projection의 Wreck 101은 같은 숫자 namespace라고 볼 수 없다. 개념 resolver는 `nftc_codes=[]`, `UNBOUND_SOURCE_NAMESPACE`를 반환하고 숫자 후보는 진단에만 남긴다. graph merge는 이전 세션의 `resolved_nftc_codes`도 자동 승격하지 않는다. 실제 source-bound radius 경로는 원천에서 검증한 feature/code를 별도로 바인딩한다. 알려진 후보와 미등록 후보가 섞이면 알려진 하나를 자동 선택하지 않는다.

이 수정은 등대를 LightAllAround로 바꾸거나 GOLD 답안을 주입하지 않는다. threshold·모델 예산·연구 데이터는 변경하지 않았다. `등화→Light`라는 기존 사전 연결은 실제 FC 코드에 없어서 의미 해석 미완료로 남는다.

## 단위·독립 검증

담당 통합 회귀 **128개 통과**. 독립 감사 **24개**, 부모 최종 통합 **741개**는 포함되는 테스트가 있어 합산하지 않는다. 독립 검토가 찾은 두 문제(미등록 후보 축소, catalogue 누락 예외)를 보완한 뒤 재현·회귀를 다시 통과했다.

```powershell
.venv\Scripts\python.exe -m pytest tests/unit/test_document_subject_and_numeric_authority.py tests/unit/test_catalogue_document_and_spatial_contracts.py tests/unit/test_s101_radius_execution.py -q --disable-warnings
.venv\Scripts\python.exe -X utf8 outputs/document_target_authority_live_20261103_v1/verify.py
```

## 실제 서비스 9개 질의

backend 재시작 후 직렬 SSE 9건을 수집했다. HTTP/SSE transport 오류 0건, 수집 중 services 소스 SHA 변경 0개다.

|질의|관측 결과|
|---|---|
|등대 S-101 유형·정의|target_term=등대 유지, PARTIAL / grounded_term_explanation 미충족. Light Vessel 등 검색에 그쳐 의미 설명 미완료.|
|등대 색상·허용값|target_term=등대 유지, PARTIAL. Safe Water Beacon 검색을 등대 정답으로 처리하지 않음.|
|선석 정의|Berth/HarbourFacility 정의, 미등록 MooringWarpingFacility 공개. PARTIAL, 공간 NOT_RUN.|
|침선 S-101 정의|실제 FC Wreck 정의, COMPLETED, 공간 NOT_RUN.|
|독도 5km 해양지명|COMPLETED, 11건. 네 공간 실행 flag true.|
|명시 POINT 기준 침선 1km|COMPLETED, 원천 0건. target_features=[Wreck], nftc_codes=[101]. 네 공간 실행 flag 및 execution_succeeded true.|
|선택영역 없는 Wreck 교차|NEEDS_CLARIFICATION/AOI_REQUIRED. 네 공간 실행 flag false, count=null.|
|Wreck 정의+DCEG 근거|FC 정의만 제공, dceg_source_evidence 미충족 공개. PARTIAL.|
|등대+Wreck 정의|Wreck 설명과 미등록 Light 후보 공개. PARTIAL.|

네 flag는 execution_attempted, execution_started, tool_called, sql_executed다. 명시 POINT 사례의 계측은 `orchestrator_v2.query_execution_context.provenance.spatial_execution`에 있다. 단순 API 200이나 Validator readiness만을 실행 성공으로 세지 않았다.

## 침선 0건 독립 SQL 검산

검증 harness의 명시적 시험 입력은 POINT(129.075 35.075), EPSG:4326, 반경1,000m다. **사용자가 이 좌표를 제공한 것으로 기록하지 않으며, 부산항 입구의 공식 지명 좌표 해결 정확성을 검증한 것도 아니다.**

운영 backend의 S101_DB_URL을 사용해 `current_database()=gbhd_s101`과 READ ONLY를 확인하고 REPEATABLE READ에서 별도 SQL을 실행했다. SSE와 같은 snapshot `15745:15745:`였다. 운영 `projection.s101_feature_current`의 Wreck code101은 4,339건이고 1km 내 0건, 가장 가까운 geometry는 1,081.28823902m였다. code159 행은 없었다. 따라서 이 0건은 legacy 159 사용으로 생긴 허위 0건이 아니다. 원천 내 결과이며 실세계 부재를 보증하지 않는다. 연구 snapshot의 Wreck 172건과 운영 4,339건을 합치지 않는다.

## 원본·재현·배포

- 원문 SSE/최종 JSON/SHA: `outputs/document_target_authority_live_20261103_v1/raw`, `manifest.json`.
- 자동 계약 확인: 같은 폴더 `verify.py`, `verification.json`(PASS).
- 독립 SQL·정확한 문자열 SHA·결과: `independent_count.py/json`.
- 독립 리뷰: `outputs/k1_resume_audit_20261103_v1/independent_operational_review_KR.md`.
- 임베딩 담당이 원문 검증에서 Dataset 컨테이너 마운트 누락을 발견했다. Docker compose에 Dataset read-only 마운트를 추가하여 backend만 재생성했다. 원래 9개 답변은 보존하고 배포 후 대표 3개를 `outputs/document_target_authority_postmount_20261103_v1`에 별도 수집했다. 운영 서비스 소스 바이트는 동일하다.
- 배포 후 3건도 통과: 독도 11건 및 네 실행 flag true, 선택영역 누락 및 네 flag false, 침선 FC 정의 COMPLETED/공간 NOT_RUN. transport 오류 0건. `verify.py`가 전후 모든 services 소스 SHA 동일성, 원문 SHA, 실제 `/app/Dataset` mount의 RW=false를 대조하며 `verification.json`에 기록한다.

## 남은 제한과 다음 순서

등대의 FC/DCEG 의미 연결과 검색 적합성은 미완료다. PARTIAL은 정상적인 미충족 보고이지 등대 답변 성공이 아니다. 최초 9건 요청 지연은 7.680~60.837초였다. 담당자가 이전 컨테이너 로그에서 Qwen semantic prior의 `timed out` 1회를 관측했으나(2026-11-03T05:42:10.862255Z) 원문 로그 파일은 보존하지 않았다. 이를 재현 검증된 현재 timeout 빈도나 논문 결과로 합산하지 않는다. raw의 `timeout_seconds=2.5`는 설정값이며 실패 증거가 아니다. 이 회귀가 모든 generic legacy spatial capability의 가용성이나 지명 좌표 정확성을 증명하지 않는다.

새 Development K1은 최종 운영·연구 소스를 새로 동결한 뒤 전체 비교를 수행한다. 이전 답변을 새 실행에 재사용하지 않고, 등대의 남은 부분완료도 실패 관측에서 제외하지 않는다. 운영 PDF 교체와 연구의 기존 frozen corpus는 별개이므로 새 연구가 최신 운영 PDF 성능까지 평가한다고 주장하지 않는다.
