# RQ 전체 Development K1 v2 실행 인계

## 실행 전 상태

2026-11-04 v1은 625/757 관측과 별도 SQL 진단 8건을 수집한 뒤 중단됐다. `without_native_validator/PILOT_Q2_02`의 GRAPH_ERROR/OSError와 관측 불완전 때문에 기존 ablation 완료 gate가 거부했다. 1492개 원본 파일과 lock의 SHA는 `outputs/rq_complete_failure_20261105_v1/preserved_run_hashes.json`에 보존했다. 원본 실패를 제외하거나 완료로 승격하지 않는다.

원 raw에는 errno/stack이 없어 과거 예외를 정확히 복원했다고 주장하지 않는다. 마지막 SQL 3개의 해시와 Data Discovery 경로를 대조했고, 같은 함수의 readonly 상태파일 쓰기에서 EROFS를 오프라인 재현했다. 별개로 subprocess 결과·예외 객체 생성만으로 외부 실행을 기록하는 관측기 오탐을 재현했다.

## 수정 범위

추가 실제 진단: probe v2와 상위 스택을 기록한 probe v3 모두 18문항을 수집했다. 파일 쓰기 OSError는 사라졌으나 Q2_02의 실제 child 호출 때문에 완료 gate는 FAIL을 유지했다. v3의 두 untruncated 스택은 `openai._base_client.get_platform → platform.platform → processor/from_subprocess → subprocess.check_output/run`을 가리킨다. LangChain/LangSmith의 별도 재현과 달리 실제 직접 caller는 OpenAI 호환 SDK다. 이 두 진단의 원본과 실패는 보존한다.

새 연구 worker는 원 SDK의 OS metadata 함수를 문항 전 초기화 단계에서 호출하고 원 반환값과 stdlib 캐시를 유지한다. setup latency/process/이미지·의존성 해시를 별도 영수증에 기록하며 graph warmup 비용에 포함한다. 질의 지연은 이 초기화 이후의 지연임을 명시한다. 모델·답안·검색·DB 캐시를 이 조치로 예열하지 않으며 문항 중 subprocess가 재발하면 기존 unknown/완료 gate 실패를 유지한다. 아직 이 추가 초기화 수정의 실제 18문항 재검증 전이므로 정식 v2 실행 승인을 통과한 것으로 표시하지 않는다.

- 운영 소스와 기존 GOLD v2, 신규 개발 계약, 홀드아웃 문항은 변경하지 않는다.
- 연구 observer는 실제 프로세스 실행 시도를 계속 불완전 관측으로 처리하고, 결과·예외 객체 생성만으로 발생하는 오탐을 제거한다.
- 연구 worker는 두 파생 상태 파일만 실행별 복사본에 쓰게 한다. 기존 verified KG 파일의 지정된 `touch(exist_ok=True)`는 내용·mtime을 보존하는 명시적 no-op으로 기록한다. 원본 KG·코드·상위 디렉터리 쓰기를 허용하지 않는다.
- 세 파일의 초기 바이트를 snapshot source pin에 포함해 프로파일 간 초기 상태가 달라지면 거부한다. 내용의 권위나 의미 정확성 승인과는 무관하다.
- GRAPH_ERROR에는 오류 번호·제한된 파일/함수/행 정보를 추가한다. 메시지·locals·SQL/HTTP 인자·접속정보는 저장하지 않으며, 진단기 오류가 원래 실행 오류를 가리지 않게 한다.

전체 연구 회귀 799 passed / 1 skipped와 이후 초기 상태 pin 관련 32개 회귀가 통과했다. 두 집합은 중복이 있으므로 합산하지 않는다. 실제 Linux filesystem-only probe는 양성 3개·부정 7개를 통과했고 원본 해시가 유지됐다. 실제 18문항 native-removal 진단은 `runs/rq_repair_native_probe_20261105_v2`에서 별도로 진행한다. 진단 통과 전 정식 v2를 시작하지 않는다.

## 저장 위치

D 드라이브는 FAT32이고 여유 공간이 약 2.3GB여서 큰 새 snapshot은 별도로 저장한다. E 드라이브 디렉터리 확인만으로 Docker 파일 접근을 입증하지 못해 첫 진단은 질의 처리 전 실패했다. `runs/rq_repair_native_probe_20261105_v1`은 보존했다. C의 실제 canary 파일을 readonly leaf mount하여 내용 일치를 확인했으며, E에서 생성한 진단 snapshot 7개 파일은 C에 동일 바이트로 복사했다.

- 진단 snapshot: `C:/Marine_GeoLLM_ResearchSnapshots/20261105_rq_complete_v2/probe_v1`
- 정식 기존18 snapshot: `C:/Marine_GeoLLM_ResearchSnapshots/20261105_rq_complete_v2/legacy_v2`
- 정식 신규19 snapshot: `C:/Marine_GeoLLM_ResearchSnapshots/20261105_rq_complete_v2/new19_v2`
- 정식 실행 예정: `research/marine_geollm_scie/runs/20261105_rq_complete_k1_v2`
- 후처리: `outputs/rq_complete_20261105_v2`

후처리 snapshot 읽기는 위의 지정된 C 저장소만 별도 허용한다. 입력·라벨·출력 경로의 workspace 제한과 holdout 거부는 유지한다.

## 정식 재실행 계약

실행 코드를 수정했으므로 기존 관측을 재사용하지 않고 전체를 새로 수집한다. 측정 의미·분모·질의·GOLD·모델·토큰/시간 예산은 `rq_complete_execution_20261104_v1.json`을 유지한다.

1. 기존18 × 8방법 = 144, 확장69 × B4/P0/H = 207, 별도 SQL 진단8.
2. 신규19 × 8방법 = 152.
3. 표현부록16 × B1/B2 = 32.
4. 제한된 구성요소 제거 6설정 × (18+19) = 222.
5. 총757 관측의 raw·source·공유계획·공유검토·P0 lossless·완료 gate 검증.
6. 새 원문 주석·AI 결과검토·독립 AI 교차검토·Table9–14 보고. 이전 주석과 새 답변 인간 라벨을 재사용하지 않는다.

18문항 수정 진단, filesystem probe, P09B proposed-plan 보충은 757에 합산하지 않는다. P09B의 기존 실제 B3 계획은 공간검색 전제가 미충족이었다. 새 실제 B3를 먼저 검증하고, 전제가 다시 부족하면 정식 복구 비교는 미실행으로 남긴다. 제안 계획 보충을 정식 B3 결과로 대체하지 않는다.

## 유지할 해석 제한

- v1의 QEC 병합 제거 지점은 기존18 전건 NOT_REACHED였다. 재실행도 도달하지 않으면 기여도 0이 아니라 효과 식별 불가다.
- Validator 제거는 FC 특수 binding 생성과 결합되어 있다. 순수 오류검사만의 효과로 해석하지 않는다.
- 저장된 embedding의 최초 생성 모델 digest는 과거 자료로 입증되지 않았다. 이번 query 모델 digest와 corpus/vector 바이트 동결과 구분한다.
- 새 답변의 독립 인간 의미 채점, K5, 최종 동결 후 holdout은 별도 단계다. K1 수집/AI 판정을 인간 정확도 또는 전체 시스템 완성으로 표시하지 않는다.
- 실행 중 소스·모델·예산·입력·GOLD 변경, 중복 worker, 추가 모델/운영 API 호출 금지. 사용자 중단 요청이 오면 즉시 중단하고 임의 재개하지 않는다.
