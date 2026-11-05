# 생성·검토·공간계약 보완 후 새 Development K1

## 원본과 실행 분리

`E:/Marine_GeoLLM_ResearchRuns/20261105_priority_v1/k1_v1`은 사용자 요청으로 중단한 부분 원본이다. P1 18행과 baseline 92행 및 333개 원본 파일 SHA를 보존했다. 이를 새 실행의 답변으로 재사용하지 않는다. 기존 K5 자동 연결은 중단했다.

새 실행 루트는 `E:/Marine_GeoLLM_ResearchRuns/20261105_priority_v2/k1_v1`, 원천 동결 루트는 `E:/Marine_GeoLLM_ResearchSnapshots/20261105_priority_v2/freeze_v1`이다. 운영 선택 영역 권위 수정은 별도 운영 커밋과 API 검증으로 기록한다. 연구는 변경된 운영 코드까지 새로 동결하여 P1을 처음부터 실행한다.

## 고정 조건

- 기존 GOLD v2 18개 및 New19 19개, RQ1 부록 16개 입력을 보존한다. 홀드아웃은 열람하거나 사용하지 않는다.
- 동일 8방법 × 37문항 = 296개, 확장 fault/recovery 69 × 3 = 207개, RQ1 부록 32개, ablation 222개, 총 757개 관측과 별도 SQL 진단 8개를 수집한다. 757은 인간 답변 채점 대상 296과 다른 분모다.
- 기존 모델 digest, seed, temperature, context 및 768 생성 토큰·180초 예산, 자동 재시도 0을 유지한다. JSON schema는 B0/B1/B2와 파서 사이에 일치시키며, B3는 typed tool schema를 사용한다.
- 생성 완료는 형식 유효성과 별도다. 완료되지 않은 B3는 계획 동결·검토·도구 실행을 하지 않는다. 미완료 원문과 네 분기 관측은 남긴다.
- B3/B4/P0/H 원계획, B4/H 검토 공유 및 P0 무손실 QEC 조건을 유지한다. `invalid=false, plan=null`만 정확한 원계획 참조다. invalid=true의 후보, 실제 계약 변경, 복구 실행을 구분한다. 모순·잘림·의미 실패를 제외하거나 자동 교정하지 않는다.
- 공개 기준점과 참조 후보는 모든 방법에 같은 답안 없는 입력으로 제공한다. 가능한 참조와 실제 사용자 선택은 다르다. GOLD 객체 ID·거리·정답집합을 생성 입력에 추가하지 않는다.
- `eight_execution_contract_v6.json`, `structured_review_v4.json`, `public_reference_inputs_v1.json`과 모든 실행 소스·실제 DB 6관계·모델·입력을 동결한다. 독립 SQL Oracle과 native 정상/부정 probe를 먼저 검증한다.

## K5 진입

K1 수집 완료만으로 K5를 시작하지 않는다. 주검증자는 새 raw/hash·공유계획·실제 도구·생성 완료 및 세 오류군을 확인하고 `k5_readiness_review.json`에 증거 SHA, 남은 모델 한계, 구현 차단 결함을 기록한다. K5의 준비와 실행 모두 이 기록을 검사한다. 구현 결함이 있으면 원본을 보존하고 수정 후 새 K1을 수행한다. 모델 실패는 숨기거나 성공으로 바꾸지 않는다.

K5는 새 K1을 반복 0으로 재사용하지 않고 5회를 새로 실행한다. 신규 K1 296 + K5 1,480 = 1,776개 답변을 AAA·BBB와 합의자가 실제로 채점해야 한다. 엔지니어링 검토, AI 사전검토 및 독립 인간 의미 정확도는 구분한다. 최종 동결·인간 승인 전 홀드아웃은 실행하지 않는다.
