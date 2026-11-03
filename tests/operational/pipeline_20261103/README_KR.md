# 운영 질의 전체 파이프라인 검사 계약 — 2026-11-03

이 폴더는 현재 운영 UI와 사용자 회귀를 위한 입력·검사 계약·구조감사기를 Git에서 관리한다. 논문 실험, 홀드아웃, 독립 인간 정답지는 포함하지 않는다. 저장된 운영 응답이나 모델 원문도 포함하지 않는다.

## 입력과 파일

- `all_cases.jsonl`: 전체 126케이스. 초기 질의 125개와 후보 선택 후속 1개다.
- `cases.jsonl`: 보존한 기본 117케이스. 초기 116개와 후속 OP0117 한 개다.
- `initial_cases.jsonl`, `followups.jsonl`: 기본 입력의 초기/후속 분리본.
- `supplement_cases.jsonl`: 문맥 검토 14개 중 기존 질의 5개를 제외한 신규 9개(OP0118~OP0126).
- `dependencies/context_regression_cases.json`: 문맥 검토 14개의 원래 질문·검사 요구. 모델 응답이 아니다.
- `check_contract.json`: 각 검사 항목과 UNKNOWN/미실행/가용성 판정 원칙.
- `manifest.json`: 원래 생성 시점의 입력·출력 SHA와 문항수. 원본 바이트를 유지하므로 경로는 원래 outputs 위치를 가리킨다.
- `copy_manifest.json`: 이번 Git 관리 위치로의 동일 바이트 복사와 SHA 증명.
- `evaluate_structure.py`, `test_structure_evaluator.py`: 원본을 변경하지 않는 구조감사기와 12개 모의 회귀.

원래 `outputs/operational_pipeline_revalidation_20261103_v1/catalogue`의 대응 파일과 바이트가 같다. 기본 117개와 실행 중 동결 입력/계약은 수정하지 않았다. 생성기는 출력 경로와 로컬 원천 영수증에 결합되어 있어 복사하지 않았다. 실행 중인 worker에는 기존 동결 입력 경로를 그대로 사용한다.

## 의존성과 재현 한계

`manifest.json`의 입력 SHA에는 당시 UI HTML, 과거 UI 100/전체 116질의 목록, 소형선항만 선택점의 독립 운영 SQL 검증 영수증이 들어 있다. UI는 저장소 소스로 관리하며, 원래 파일의 당시 SHA와 현재 파일이 같다고 추정하지 않는다. 과거 응답 원문이나 원천 Dataset/DB 자료는 이 폴더에 복사하지 않았다. 전체 질의 문구는 여기에 보존된 카탈로그에서 확인할 수 있다.

OP0117의 객체 ID·거리 검사는 **원천 한정 조건부 운영 Oracle**다. 원본 source receipt SHA와 실제 source/DB identity를 별도로 확인해야 사용할 수 있다. 해당 로컬 증거가 없거나 현재 원천과 달라졌다면 UNKNOWN/재검증 필요로 둔다. 카탈로그에 적힌 3개 객체를 임의의 영구 정답이나 실세계 전체 목록으로 사용하지 않는다. 평가기는 객체 정확도를 자동 PASS하지 않는다.

## 모의 회귀 실행

저장소 루트에서:

```powershell
python -m unittest discover -s tests/operational/pipeline_20261103 -p test_structure_evaluator.py -v
```

테스트는 API·DB·모델을 호출하지 않는다. 미관측 flags, 문자열 false, 비실행 0건, 완료/실행 모순, 반경·대상 변경, 객체 정확도 미확정, 미응답 분모, 전체 건수와 반환 페이지 분리를 검증한다.

## 수집된 원본의 구조감사

새 raw run의 `cases.jsonl`과 `raw/OPxxxx/{request,final,comparison}.json`을 읽는다. output은 아직 존재하지 않는 새 경로여야 한다. 실행 중간 감사는 중간 상태이며 미수집 사례는 NOT_OBSERVED다.

```powershell
python tests/operational/pipeline_20261103/evaluate_structure.py --run outputs/<새_운영_run> --output outputs/<새_구조감사>
```

`structural_checks.jsonl`과 `summary.json`을 생성한다. 원본을 덮어쓰지 않고 네트워크 요청도 하지 않는다. 구조 PASS는 해당 계측 항목의 일치만 뜻한다. 의미 정확성, 객체 정답, 원문 근거 지지, 복합 과업 완결성을 뜻하지 않는다. 기본적으로 이러한 항목은 UNKNOWN이고 별도 검토가 필요하다. BLOCKED 역시 자동 정답이 아니며 서비스 가용성 상태와 안전 중단을 구분한다.

## 구조감사기 v2 추가 검증

`structured_result.search_execution`의 실제 실행 계측을 알려진 공간/입력확인 연산에 한하여 읽는다. 명시 metadata scope는 제외하고 문자열 false를 실제 false로 바꾸지 않는다. 기존8개에 원래 structured 계측·metadata scope·문자열flags·비공간연산 제외4개를 추가해 총12회귀를 통과했다. 최초 복사 증명은 copy_manifest.json에 그대로 보존하며 현재 평가기 SHA는 evaluator_revision_manifest.json을 따른다. 이전 평가기와8회귀 원본은 evaluator_revisions에 보존했다. 기존 raw와 과거 감사 출력은 변경하지 않았다.
