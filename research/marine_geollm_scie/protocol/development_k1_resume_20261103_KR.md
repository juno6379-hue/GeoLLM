# Development K1 재개·새 동결 조건

2026-11-03 사용자가 인계 확인, K1·운영 임베딩 오류의 병렬 점검과 수정, 새 동결 K1 전체 실행을 승인했다. 이전 사용자 중단은 재개됐지만 기존 v1 원본은 보존한다. 홀드아웃은 열람·개발·평가에 사용하지 않는다.

## 기존 원본과 재실행

`20261103_development_k1_rq_v1`은 사용자 중단 원본이다. P1 4/18행과 SQL 진단 8개만 수집했으며 기본 144행·확장 207행·최종 보고서는 없다. 중단 영수증의 35개 파일, 6개 CSV, 당시 337개 소스 및 GOLD v2를 독립 대조했다. status의 의도적인 변경은 중단 전 사본으로 검증했다. 수리 이후 코드 SHA 차이는 새 lineage에 기록한다.

worker exit137과 proxy 종료 시점의 연결 종료·connection refused는 사용자 중단 효과다. 중단 이전 95개 proxy receipt는 HTTP200이며 답변 정확성의 증거는 아니다. `public.codeinformation` 부재에 따른 로컬 FC fallback, 낮은 검색 유사도에 따른 metadata fallback, 실제 PARTIAL 사유는 따로 검토한다. 모델 실패·부분 응답을 성공으로 바꾸거나 점수 향상을 위해 threshold·예산을 낮추지 않는다.

새 실행은 `runs/20261103_development_k1_rq_v2`, snapshot은 `outputs/scie_development_k1_rq_20261103_v2`를 사용한다. 시작 전 PID·자식·연구 worker/proxy 부재를 확인한 뒤 중단 lock을 별도 보관한다. 기존 4개 답변을 재사용하거나 v1에 append하지 않는다.

## 운영 데이터와 연구 조건의 분리

운영 PDF 2,215개 교체·재임베딩은 운영 DB와 실제 검색에서 별도 검증한다. 기존 연구 corpus 23,215행에는 새 PDF ID가 0개, 이전 ID가 2,215개 들어 있다. 새 K1은 동일 frozen 연구 데이터를 유지하므로 운영 PDF 교체 효과를 비교한 실험이라고 주장하지 않는다. 최신 운영 corpus 평가에는 별도의 데이터 lineage·GOLD 영향 검토·실험 동결이 필요하다.

새 K1은 기존 부모 연구 snapshot의 실제 6관계를 재수출하고 행·열·SHA 일치를 요구한다. 연구에 없는 `codeinformation` 테이블을 추가하거나 운영 원천을 연구 권위로 승격하지 않는다. 실제 런타임이 사용하는 FC 파일을 동결 목록에 포함하고 변경 시 실패하도록 검증한다. 연구 source adapter는 source authority만 연결하며 query slot·정답 객체·좌표를 주입하지 않는다.

## 재개 전 수정 범위

운영 문서 경로에서는 사용자 명칭을 제품명보다 먼저 전달한다. `등대`의 legacy 후보 `Light`를 임의로 `LightAllAround`로 바꾸지 않으며, FC 후보가 일부만 연결되면 부족한 부분을 명시한다. 실제 FC 다중 후보의 문서 설명과 공간 객체 선택을 분리한다. 개념 resolver의 legacy 카탈로그 숫자는 선택된 DB의 코드 namespace가 아니므로 실행 필터로 전달하지 않는다. source-bound executor가 대상 원천에서 바인딩한 코드는 별도 유지한다.

연구 freeze는 legacy JSON·parsed FC JSON과 그 metadata가 가리키는 원본 XML까지 검증한다. 필수 파일 누락, workspace 외부 참조, 원천 SHA 불일치는 실패다. 고정된 출력 트리 전체를 새로 훑는 대신 실제 소비자의 명시적 입력만 포함한다. 이 동결 보완은 카탈로그 숫자의 실행 권위를 승인하는 행위가 아니다.

운영 PDF revision의 접속 오류 안내와 지명 언급 연결은 별도 운영 수정이다. 새 청크에 연결되는 근거는 원문·쪽·내용 해시를 검증하며, 지명 언급은 좌표·실제 객체 식별·권위 승인과 구분한다. 연구에는 교체 전 청크가 남으므로 운영 수정의 데이터 효과를 K1 결과에 합산하지 않는다.

운영 배포의 원본 PDF 검증을 위해 backend에 Dataset을 읽기 전용 마운트한다. 원본 파일 부재를 발견했을 때 source hash gate를 완화하지 않는다. 연구 worker는 기존 read-only repository mount와 고정 연구 DB를 그대로 사용하며, 운영의 새 PDF 링크 대상 ID는 연구 corpus와 교집합이 없다.

## 고정된 측정과 완료 gate

기존 [측정계약](development_k1_rq_contract_20261103.json)과 [실행계약](development_k1_execution_20261103_KR.md)의 방법·질의·GOLD·모델 digest·예산·오류 처리·분모를 유지한다.

- B0/B1/B2/B3/B4/P0/H/P1 × 개발 18질의 = 144관측.
- 별도 통제 69입력 × B4/P0/H = 207관측. 실제 SQL 진단 8개는 방법 성능과 합산하지 않는다.
- B3 계획 공유, B4/H 검토 공유, P0 lossless 변환과 원문 hash를 검증한다.
- 새 B1/B2 원문 36개를 고정 추출계약에 따라 다시 AI 주석한다. 이전 주석·인간 채점을 옮기지 않는다.
- source/profile/GOLD·정확한 관측 집합·동일 분모·새 주석·파생 보고서 검증 후에만 최종 완료 gate를 통과한다.

운영 수정은 운영 회귀와 실제 API의 대표·부정 사례로 확인하고 연구 코드와 별도 커밋한다. 수리 및 운영 임베딩/API 점검을 끝낸 뒤 formal K1을 시작한다. 실행 중 동결 소스·입력·모델·예산 변경, 추가 운영 API/Ollama 부하, 중복 worker를 금지한다. 이후 코드 결함이면 원본을 보존하고 새 전체 run으로 다시 실행한다.

```powershell
.venv/Scripts/python.exe -u -X utf8 -m research.marine_geollm_scie.runners.supervise_development_k1 --output research/marine_geollm_scie/runs/20261103_development_k1_rq_v2 --snapshot-output outputs/scie_development_k1_rq_20261103_v2
```

수집 완료는 `COLLECTED_PENDING_RQ1_ANNOTATION_AND_FINAL_REPORT`이다. 새 주석 검증 뒤 `finalize_development_k1`을 실행한다. K5·실제 ablation·새 답변의 독립 인간 채점·최종 untouched holdout은 별도 후속 단계이며 이번 K1 완료에 포함하지 않는다. 실제 시작 PID·검증 수치·수정 범위·남은 한계는 최신 인계와 run manifest에 기록한다.
