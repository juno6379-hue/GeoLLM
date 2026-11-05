# 우선순위 보완 이후 개발 K5 반복 실행 계약

이 문서는 새 K1 전체 수집을 통과한 **동일 코드·모델·예산·원천·질의**로 수행하는 별도 K5 계획이다. 기존 K1 결과를 덮거나 K5 첫 회로 재사용하지 않는다. 이 문서 작성은 실험 실행이나 인간 채점 완료를 의미하지 않는다.

## 반복 범위와 분모

| 집단 | 한 회 | K5 | 목적 |
|---|---:|---:|---|
| 기존18 + 신규19, 8방법 | 296 | 1,480 | 동일 입력의 방법 비교 |
| 확장 오류·복구69 × B4/P0/H | 207 | 1,035 | 오류 검출·원인 검출·복구 의미 보존 |
| 별도 RQ1 부록16 × B1/B2 | 32 | 160 | 용어 조건 비교 |
| 기존18 + 신규19, 6개 ablation | 222 | 1,110 | 모듈 제거와 실제 도달 경로 비교 |
| 합계 | 757 | 3,785 | 서로 다른 집단을 하나의 정확도 분모로 합치지 않음 |
| 독립 SQL 실행 진단 | 8 | 40 | 별도 진단; 모델 관측 합계에 포함하지 않음 |

K1 757개는 위 K5 3,785개에 포함하지 않는다. 각 반복은 새 모델 응답·도구 실행·원문 파일을 생성한다. 실패·형식 오류·시간 초과도 관측에서 제거하지 않는다. 이전에 완료되지 않은 구성요소 제거 hook은 여전히 미도달로 기록하며 효과 0으로 바꾸지 않는다.

## 동결과 실행

- 신규 K1의 생성 profile, 입력, snapshot manifest를 그대로 참조한다. 답안 없는 profile인지, 모든 집단의 모델 digest·seed·온도·예산이 동일한지 검증한다.
- seed와 모델 옵션은 K1 동결값을 유지한다. 이것은 서로 다른 무작위 seed 5개 실험이 아니다. 각 반복은 새 프로세스와 새 출력으로 수행하며 출력·지연 변동성을 측정한다.
- 반복과 방법은 직렬 실행한다. 고정 순서·캐시·시간대 영향을 제한으로 공개한다. 모델 자원 경쟁을 피하며 다른 운영 질의를 함께 실행하지 않는다.
- 매 단계 전후 원천 snapshot 파일·동결 코드·profile·입력·계약 및 보존 K1 파일 hash를 확인한다. 모델 digest도 실제 실행 전후 확인한다.
- 원본 B3 계획 공유, B4/H 검토 공유, P0 무손실 변환, 실제 P1 기록과 8방법 원문 hash를 완료 gate에서 검증한다.
- 비정상 종료·중단·gate 실패는 원본과 lock을 보존한다. 자동 재시도·기존 폴더 이어쓰기·gate 우회는 없다. 실제 자식 PID 및 worker/proxy 부재 확인 후 새 조건의 실행 여부를 결정한다.

출력 위치는 사용자 지정 **E:** 드라이브를 사용한다. 기존 C:/D: 원본은 보존한다.

```powershell
.venv\Scripts\python.exe -m research.marine_geollm_scie.runners.repeat_priority_study `
  --k1 E:/Marine_GeoLLM_ResearchRuns/<새_K1> `
  --output E:/Marine_GeoLLM_ResearchRuns/<새_K5>

# offline 준비와 완료 gate 검증을 마친 뒤 실행
.venv\Scripts\python.exe -m research.marine_geollm_scie.runners.repeat_priority_study `
  --output E:/Marine_GeoLLM_ResearchRuns/<새_K5> --execute
```

snapshot은 `E:/Marine_GeoLLM_ResearchSnapshots/`의 신규 동결 manifest를 참조한다. 저장 위치 변경이 모델·원천 내용을 바꾸어서는 안 된다.

## K1과 K5의 공통 실행 엔진

`repeat_priority_study.collect_once(config, destination, stage_runner)`는 한 회 757개 + SQL8의 12개 단계를 구성한다. 호출자가 전체 실행 lock·자식 PID·로그·중단 처리를 소유한다. `stage_runner(name,module,args)`는 비정상 종료 시 예외를 발생시켜야 한다. 공통 엔진은 단계 전후 동결 검증과 마지막 실제 파일 완료 검증을 수행한다.

config의 `cohorts.legacy18`, `cohorts.new19`, `cohorts.appendix16`에는 각각 `case_ids`, `baseline_profile`, `model_profile`, `snapshot`, `inputs`, `benchmark`가 필요하다. 그 밖에 `faults`, `measurement_contract`, `rq3_contract`, `frozen_hashes`가 필요하다. K5에는 `k1_artifact_hashes`를 추가해 K1 보존도 검증한다.

출력은 `legacy18`/`new19`의 `graph`, `comparison`; `legacy18/expanded_faults`, `expanded_report`, `rq3_diagnostics`; `rq1_appendix16/comparison`; `ablation_legacy18`, `ablation_new19`이다. 각 K5 반복은 `repeat_1`부터 `repeat_5`까지 분리한다. 하위 실행기의 기존 `repeat=0`은 원문에 그대로 남기고 상위 반복 번호를 별도 키로 사용한다.

## 수집 완료와 논문 측정 완료의 구분

수집 완료 상태는 `COLLECTED_PENDING_FRESH_ANNOTATION_AND_PAIRED_REPORT`이다. `repeat_collection_summary.json`은 3,785개 관측·40개 별도 진단·296개 문항/방법 쌍의 5회 상태와 답변 변동을 보고한다. 답변 문자열 일치는 의미 정확도나 공간 정확도가 아니다.

다음 단계가 별도로 필요하다.

1. 새 B1/B2 원문마다 RQ1 prediction atom을 검토한다. K1/과거 응답 주석을 그대로 복사하지 않는다.
2. 원문과 Oracle에 연결한 실행·공간·의미·근거 점수로 RQ1~RQ5와 ablation을 집계한다. 미측정은 null을 유지한다.
3. 반복 관측을 독립 문항처럼 취급하지 않고, 질의 dependency/equivalence cluster 단위 paired CI와 반복 변동성을 구분한다.
4. 신규 K1 296개 답변의 실제 A/B·합의 채점은 별도 제출 자료로 처리한다. 빈 양식·AI 제안·K5 수집으로 인간 채점을 완료 처리하지 않는다.
5. 최종 시스템 동결 및 인간 GOLD 승인 후에만 untouched holdout을 최초 평가한다. 이 실행기는 holdout 경로를 읽기 전에 거부한다.

운영 DB의 원천 승인·시설 통합·UI 개선과 이 연구 반복 조건을 혼합하지 않는다. 코드 변경이 생기면 새 전체 K1 및 새로운 K5 동결 조건이 필요하다.

## 확장69 계약의 새 원천 연결

새 legacy 연구 DB에 항만·등대 원천 객체를 추가하면 projection 전체 행수/hash가 달라진다. 기존 확장69의 snapshot bridge를 완화하지 않는다. `derive_expanded_fault_contract`를 사용해 별도 계약 폴더를 만든다.

1. 기존 69개 질의·문맥·initial/clean plan·오류 라벨을 그대로 보존한다.
2. 새 profile에 명시한 DB에서 독립 READ ONLY SQL로 WRECK_A/B/C Oracle를 재계산한다. 실행기 SQL 생성 경로를 사용하지 않는다.
3. 기존 객체집합 4/5/4개, geometry 원문/hash, 속성, 거리를 대조한다. Point는 pyproj WGS84 거리로 추가 검산한다. WRECK_B의 Polygon 객체1153266은 중심점으로 바꾸지 않고 geodesic 경계 세분화·국소 AEQD 투영에서 여유 5cm 이상인 내부 포함을 검산한다. 경계 근처·외부 polygon 거리 등 지원하지 않는 검산은 명시 보류한다.
4. 공간 정답이 바뀌면 `BLOCKED_ORACLE_CHANGED`로 종료한다. 기존 정답을 새로운 결과로 자동 변경하지 않는다.
5. 독립 정답을 확인한 후에만 별도 native clean-plan 검증을 한다. native 실행 실패는 `BLOCKED_NATIVE_CLEAN_CONTROL`이며 Oracle 오류와 구분한다. clarification fixture의 미실행은 실제 모델의 올바른 되묻기 성능으로 해석하지 않는다.
6. 동일 원본 정답과 정상 실행 검증을 통과해야 새 manifest가 `READY_FOR_FROZEN_MODEL_RUN`이 된다. 이후 K1의 `contract.json.faults`에 이 새 폴더를 고정한다. K5는 이 실제 경로/hash를 상속하며 기존 확장69 폴더로 돌아가지 않는다.

새 계약 생성 자체는 모델 실험 결과가 아니며 `model_calls=0`이다. 기존 계약·GOLD·실험 원본·holdout은 변경하지 않는다.
