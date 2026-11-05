# 연구 clone DB 및 E: 실행 산출물 경계

2026-11-05 사용자 승인에 따라 새 실험의 산출물은 `E:/Marine_GeoLLM_ResearchRuns` 하위에서 준비한다. 이 변경은 실행 준비 코드이며 실제 모델 비교 완료를 뜻하지 않는다.

- 기존 `scie_model_v3`, `scie_new20_v1` 기본값은 유지한다. 추가 DB는 정확히 `scie_priority_legacy_v1`, `scie_priority_new19_v1`만 허용한다. 임의 `scie_*` 접두사로 허용하지 않는다.
- profile의 `research_database`와 snapshot의 container/database가 일치해야 한다. legacy clone은 원래 18문항 계약을 사용하고, new19 clone은 answer-free 공개 study manifest가 필요하다.
- `prepare_eight_profiles`와 `prepare_new20_profiles`는 `--database`를 추가했다. clone 사용은 명시해야 한다. 원본 GOLD, 기존 DB, 기존 profile을 갱신하지 않는다.
- new19 clone은 source286의 Obstruction·AnchorageArea·RestrictedArea·HarbourAreaAdministrative, 원 DataCoverage, 별도 exact lookup 대상 518587로 구성된 90행을 요구한다. 기존 new20 DB의 77행 Obstruction 계약은 유지한다. 실제 원문·CSV 증명은 finite source 검증기가 담당한다.
- 새 model/baseline profile은 `benchmark_inputs_path`와 `benchmark_inputs_sha256`를 모두 기록한다. 외부 입력은 지정 E: 루트 하위 `common_inputs.jsonl`만 가능하며 정확한 경로와 바이트 해시가 필요하다.
- 외부 입력도 `validate_case_inputs`를 통과해야 한다. 신규 study는 원본 전체 요청 객체와 일치해야 하고, legacy18은 원본 전체 문항과 공통 reference/coverage overlay만 허용한다. 별도 해시를 붙인 per-case geometry나 GOLD 답안 추가도 거부한다.
- worker는 외부 부모 디렉터리가 아니라 단일 파일만 `/benchmark.jsonl`에 읽기 전용 mount한다. worker 초기화 전에 입력 해시를 다시 검사한다. 기존 작업공간·snapshot·profile은 읽기 전용이며 종료 시 불변 gate를 유지한다.
- DataDiscovery는 지정 E: 실행 디렉터리의 파생 상태 파일 두 개만 writable leaf mount한다. 원천 KG와 verified edge 파일은 변경하지 않는다. symlink/reparse/hardlink, holdout 경로 및 임의 외부 output은 기존과 같이 거부한다.
- fault/recovery 및 RQ3 SQL 진단도 `database_for_profile`을 전달한다. 기본 oldDB로 잘못 접속하는 경로를 제거했다. fault snapshot의 동일 데이터 gate는 유지하므로 데이터가 바뀌면 별도 새 계약·Oracle 검산이 필요하다.

검증 로그는 `E:/Marine_GeoLLM_ResearchRuns/priority_preflight_20261105/`에 보존한다. 모든 해당 테스트는 합성 파일·mock DB/모델을 사용하며, 실제 DB/모델 실행은 주 작업의 별도 동결 단계에서 수행한다.

검증 결과: 초기 관련 회귀 128개 통과, 전체 연구 suite 909개 통과·POSIX 전용 1개 skip(321.58초). 전체 suite 시작 뒤 발견한 fault/RQ3의 clone DB 전달 변경은 후속 관련 회귀 65개로 추가 검증했고, 최종 external input 경계 24개도 통과했다. 수치는 중복하므로 합산하지 않는다. 로그는 `identity_launcher_tests.log`, `full_research_tests.log`, `fault_clone_dispatch_tests.log`, `final_external_input_tests.log`이다. 이 테스트 결과를 신규 K1/K5 관측이나 인간 검수 완료로 표시하지 않는다.
