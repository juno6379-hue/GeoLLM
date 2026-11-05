# 복구 의미 보존·Ablation 경계 보완 (개발 수정)

2026-11-05. 이 문서는 새 코드와 오프라인 검증을 설명한다. 기존
`20261105_rq_complete_k1_v2`의 관측·점수·보고서를 수정하지 않는다.
새 모델 실행, 운영 배포, 인간 검수, K5 또는 holdout 완료 기록이 아니다.

## 복구 실행 전 의미 확인

- `request_bound_recovery_semantics_v1`은 최초 계획, 원문 질의, 사용자 공간 문맥을 불변 JSON으로 캡처한다. 원문에 명시된 대상·거리·CRS·기준 geometry·속성·근거 ID로의 복원만 허용한다. 별도 clean plan, 정답 객체집합, 예상 오류 코드는 실행 허용 검사에 전달하지 않는다.
- 원천·도구·기준 geometry·공간 연산·대상·거리·속성·근거 연결이 바뀌면 사유별로 거부한다. `1 km`와 `1000 m`, 같은 좌표의 WKT 공백·소수점 표기 차이는 의미 변경으로 판정하지 않는다. 후보 계획은 자동 수정하지 않는다.
- 주 8방법의 H 검토 분기와 통제 오류 두 runner에서 실제 executor 호출 전에 적용한다. B4는 결정론 의미 검사를 추가하지 않은 LLM Review-only 대조로 유지하며, 동일 검토 원본/해시는 보존한다. P0는 계속 복구하지 않는다.
- 원래 문헌 과업이나 실행하지 않는 clarification 제안에 공간 복구 gate를 강제하지 않는다. 수정되지 않은 복합 계획도 이 단일 과업 guard로 차단하지 않는다. 변경된 복합 과업의 자동 복구는 현 guard 지원 범위 밖이다.
- 의미 보존 후처리에서 유효하지 않은 signature 두 개의 `None == None`을 성공으로 세지 않도록 수정했다. 실행 성공, Oracle 객체 복원, 의미 보존은 계속 별도 관측이다. guard 지연도 별도 기록한다.
- P1 운영에는 현재 자동 복구 루프가 없으므로, 이 수정만으로 운영 Recovery 완성을 주장하지 않는다. 본문의 자유 자연어 주장 전체에 대한 사실 검증도 아니다.

## 구성요소 제거의 경계

- 운영 `prepare_lookup_bindings`는 문서·FC 속성의 실제 원천/hash/locator·도구 binding을 구성하고 실행 승인 여부를 만들지 않는다. 연구 `without_native_validator`는 이를 공통 binding 단계로 호출하여, Validator 판정 제거와 FC 근거 생성 제거가 함께 일어나던 결합을 분리했다.
- 연구 승인 receipt는 계속 `ResearchAblationTransportOnly`이고, 운영 `ExecutionValidator` 승인으로 인정되지 않는다. 컨테이너·연구 DB·읽기 전용·모델 proxy 격리 조건은 유지한다.
- 새 프로필은 `production_graph_scoped_ablation.v2`이다. v1 프로필을 새 소스에서 묵시적으로 같은 조건으로 실행하지 않는다.
- `paired_ablation_identifiability_v1`은 Full과 제거 분기의 같은 hook·원 소스 hash·계측 완결·누출 없음·양쪽 실제 도달을 대조한다. 미도달/한쪽 경로만 도달/계측 미확정은 각각 별도 모수로 남긴다. hook 도달 자체는 성능 향상이나 독립 인과효과 점수가 아니다.
- 전체 문항의 운영 결과와 paired 도달 문항의 구성요소 효과를 분리한다. `component_effect_evaluation_ready=false`인 구성요소는 관측 수집이 끝났어도 독립 효과 측정 완료로 표시할 수 없다. 실제 도달을 만들기 위해 실험 전용 가짜 hook 호출이나 정답 주입을 추가하지 않았다.

## 보존 원본을 이용한 사후 진단

`outputs/recovery_ablation_repairs_20261105_v1/old_raw_diagnosis_v1/diagnostic.json`:

- 기존 H 복구 제안 7건에서 새 admission replay는 의미 이탈 6건 거부, 단위 동등 복원 1건 허용이었다. 새 모델의 복구 성공률이 아니다. 원 실행 결과와 RQ4 점수는 바꾸지 않았다.
- 20개 읽기 원본의 SHA가 진단 전후 일치했다. 모델/DB 호출은 0이다.
- paired hook 도달은 기존18/New19 순으로 ontology 17/19, bounded KG 3/6, QEC 0/2, Validator 13/18, post-validation 18/19다. 각 분모는18/19이고, QEC의 New19 도달은 P06A/P06B다. 과거의 모든 QEC 문항 미도달이라는 요약은 정확하지 않다.
- 이 도달 진단은 옛 Validator/FC binding coupling을 소급 해소하지 않는다. 새 프로필의 실제 그래프·답안·binding 동등성과 구성요소별 결과는 새 동결 run에서 다시 확인해야 한다.

## 검증·다음 단계

오프라인 통합 회귀는 연구 디렉터리의 `test_recovery_semantic_admission`, `test_nonempty_fault_recovery`, `test_eight_fault_recovery`, `test_expanded_fault_contract`, `test_matched_branches`, `test_ablation_identifiability`, `test_production_graph_ablation`, `test_model_graph_session_ablation`로 실행한다. 정상24개의 복구 fixture, 의미 변경, 공유 검토 불변, 실제 runner의 H executor 미호출, FC binding/hash/locator 보존 및 연구 승인 분리를 확인한다. 이 테스트의 합성 adapter 결과를 모델 실험 표본으로 집계하지 않는다.

다음은 운영·연구 통합 회귀, 새 source/profile 동결, 실제 그래프 positive/negative probe, 새 K1 전체 비교와 fresh 답안 판정이다. 그 뒤 반복 K5와 실제 인간 채점, 최종 동결 후 untouched holdout을 진행한다. 인간 판정은 AI나 실행 성공으로 대체하지 않는다.
