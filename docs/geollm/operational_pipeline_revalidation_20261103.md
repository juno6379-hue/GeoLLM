# 운영 질의 전체 경로 재검증 — 2026-11-03

## 범위와 현재 상태

사용자 요청에 따라 질의 → 정규화 → 오케스트레이터 의도/실행계획 → 공간·문맥 에이전트 → ExecutionValidator → 실제 도구/SQL → 답변·근거·지도까지 새로 검증한다. 논문 K1과 자동후속은 사용자 중단 상태를 유지한다. 홀드아웃을 열람하거나 사용하지 않는다.

현재 UI 예시와 기존 운영 질의를 중복 제거한 116개, 항만 후보 선택 후속 1개, 문맥 회귀 신규 9개를 합쳐 **126건**이다. 모든 가능한 자연어 표현을 검증했다는 의미는 아니다. 질의 출처와 조건은 `outputs/operational_pipeline_revalidation_20261103_v1/catalogue/all_cases.jsonl`에 고정했다.

실제 수집 경로는 `outputs/operational_pipeline_revalidation_20261103_v1/run_v1`이다. `status.json`이 실제 진행 상태이며, `COLLECTED_PENDING_PIPELINE_REVIEW`도 수집 완료일 뿐 의미 검증 완료가 아니다. 미응답/미계측을 성공으로 채우지 않는다. 원본 요청·SSE wire·파싱 이벤트·최종 답변·규칙/Qwen/융합 비교 응답을 각각 보존한다.

## 역할과 검증 기준

- 주 검증자: 운영 구현, 원본·DB 검증, 배포 일치, 실제 API 실행, 최종 통합 검토.
- 질의 목록/구조 에이전트: 126건 목록·검사계약, 수집기 실패 재현, raw 구조 검사. 모의 수집기 9항목과 구조 평가기 8회귀 통과.
- 공간 독립 감사 에이전트: 원천 선택·inventory·물리 코드·SQL 범위와 실제 실행 흔적 검토. 별도 116회귀 통과.
- 문맥 감사 에이전트: 필수 작업·본문·근거·부분 응답 일치, 누락된 출력 설명 보완과 원문 검토.

부모의 최종 통합 회귀는 **271 passed, 5 dependency/deprecation warnings**다. 개별 에이전트 테스트 수를 여기에 더하지 않는다. 운영 컨테이너의 핵심 5파일 SHA가 호스트와 동일함을 `deployed_hashes.json`에 기록했다. 각 질의의 shadow 비교가 종료된 후 다음 질의를 보내 모델 대기열 포화를 줄인다. 이것은 일반 사용자 동시 부하 시험이 아니다.

안전 차단이 맞는지와 사용자 요청을 완료했는지를 분리한다. 원천 내 0건과 실세계 부재, 성공한 SQL과 공간 정답, 근거 첨부와 실제 본문 근거 사용도 분리한다. 객체 정답이 없는 질의의 정확성을 임의 확정하지 않는다.

## 운영 수정: 장소에 종속되지 않는 S-101 원천 선택

선택 좌표·반경·대상을 이용해 요청 영역 전체를 덮는 **등록·검증 가능한 원천 셀**을 찾는다. 원본 SHA, 원본 DataCoverage 재구성, inventory와 계약 일치를 확인하고, 실행 직전 동일 읽기 전용 DB 트랜잭션에서 원천·객체·속성·geometry·물리 코드를 다시 검증한다. 최종 실행 권한은 ExecutionValidator에 남는다.

코드에 부산항 이름이나 사용자 좌표를 분기 조건으로 넣지 않았다. 다른 지역의 검증된 셀을 registry에 추가하면 같은 선택 경로를 사용한다. 모의 다른 지역·복수 원천에서도 코드 변경 없이 선택됨을 테스트했다. 현재 새 등록 셀은 Obstruction 반경 조회만 허용하며 이를 전국 원천 자동 승인이나 모든 feature 지원으로 표현하지 않는다.

새 원천은 `101KR005G3A44.000`(dataset_id=286), 원본 SHA `2769732a1ba1b0c89a16bd65caa9e48dc7d3c0466c50520238e989e0da220305`이다. 원본 FOID와 실제 DB 75개 Obstruction 및 geometry를 75/75 대조했고 원본 DataCoverage/CRS를 확인했다. raw ATTR 전체 디코딩에 따른 속성 의미 검증 완료는 아니다. 최종 live verifier도 75행 VERIFIED다.

선택된 소형선항만 대표점 `POINT(128.9226361111128 35.02796666666533)`의 3km 독립 PostGIS 결과:

| 객체 ID | 원형 검색 기준 최소 지오데식 거리 |
|---|---:|
| 923647 | 1,674.26068529m |
| 923669 | 2,302.25155253m |
| 923645 | 2,319.06735574m |

이 원천을 연결한 실제 API 예비검증에서는 위 3개와 지도 3개가 반환됐다. 뒤이은 코드/물리 매핑 보강 후 전체 재실행은 현재 run의 OP0117에서 다시 확인한다. 과거 7.06km는 기존 다른 셀의 **경계까지 거리**이며 Obstruction까지 거리가 아니다. 당시 미실행을 “3km 내 없음”으로 바꾸지 않는다.

## 독립 감사에서 발견해 수정한 결함

1. 허용 코드로 SQL을 먼저 필터링해 잘못된 물리 객체 코드가 빈 매핑으로 숨을 수 있었다. 실제 대상 이름의 전체 코드 매핑을 검사하고 누락·비허용 코드를 차단한다. 허용 코드 대안 전부의 현존을 요구하지 않아 정상 데이터 오차단도 방지한다.
2. 코드 매핑 SQL과 공간 SQL이 서로 다른 원천 범위를 볼 수 있었다. v3는 둘 다 서버가 고정한 동일 dataset_id로 제한한다. 반경과 영역 경로의 중복 검사도 보완했다.
3. 원본 파일이 없거나 손상된 작은 셀이 정상 후보를 가릴 수 있었다. 선택 단계에서 원본 SHA와 DataCoverage까지 확인해 해당 후보를 제외한다.
4. 이미 PARTIAL인 답변은 필수 출력 누락 설명을 붙이지 않았다. 원래 원인·본문·근거를 보존하면서 미충족 작업을 설명한다. 공간 실행 자체의 성공 상태는 답변 완결성과 분리한다.

## 남은 제한과 다음 검사

- 단일 셀이 요청의 보수적 외접영역 전체를 덮어야 한다. 여러 셀 합성, 원은 포함되지만 외접영역이 벗어나는 경우, 선택 후 live inventory 실패 시 다른 셀로 자동 재시도는 미지원이다.
- 초기 OP0001–OP0003에서 위치+반경 안내/비실행은 일치했다. 다만 semantic prior가 ‘입구’의 ‘구’를 행정구역 후보 신호로 잘못 잡았다. 현재 경로 선택에는 영향이 없으며 수집 원본 보존 후 별도 후보 품질 보완 대상으로 남긴다.
- FC 객체 속성값과 정의의 실제 연결, 문헌 원문 의미 지지, 모든 지명·좌표 권위 검증은 단순 evidence 존재 검사로 완료 처리하지 않는다.
- 초기 단계 계측에서 미확정 좌표를 `0,0`으로 만드는 표시 결함과 Intent/Context·바인딩 상태 설명 누락을 발견했다. 즉시 지명 경로의 trace는 사라진 것이 아니라 `final_result.debug_trace`에 있는 전달 위치 차이였다. `context_audit/repair_candidate/`의 분리 후보는 에이전트와 부모 각각 20회귀를 통과했지만 **운영 미적용**이다. 현재 수집 종료 후 새 검증 경로로 적용한다.
- 초기 Qwen shadow에는 명사구를 위치로 오인하거나 명시 반경을 빠뜨리는 해석 오류가 남아 있다. 현재 운영 실행 권한과 분리된 후보 평가이며, 비교 완료를 의미 정확성 통과로 표시하지 않는다. 사례별 원문·영향은 `query_audit/`에서 별도 판독한다.
- 126건 수집 → 구조/공간/문맥 교차검토 → 실패·오차단·미지원·미계측 분리 → 코드 결함 재현/수정 → 변경 영향에 따른 새 검증 순서다. 실행 중 운영 소스를 바꾸거나 같은 수집 경로를 덮어쓰지 않는다.
- 연구 K1 원본에 운영 수정 결과를 이어 쓰지 않는다. 향후 연구 재개는 별도 승인과 새 동결 조건이 필요하다.

## 재현

```powershell
.venv/Scripts/python.exe -u -X utf8 scripts/run_operational_pipeline_validation.py --cases outputs/operational_pipeline_revalidation_20261103_v1/catalogue/all_cases.jsonl --output <존재하지않는새운영run경로>
.venv/Scripts/python.exe -X utf8 outputs/operational_pipeline_revalidation_20261103_v1/catalogue/evaluate_structure.py --run <운영run경로> --output <새구조감사경로>
.venv/Scripts/python.exe -X utf8 outputs/operational_pipeline_revalidation_20261103_v1/context_audit/evaluate_context.py --raw-dir <운영run경로>/raw --output <새문맥감사.json> --label OPERATIONAL_RAW
```

원본 대조: `outputs/obstruction_source_20261103_v1/verification.json`, `live_verifier_final.json`, `live/`. 독립 감사: `outputs/operational_pipeline_revalidation_20261103_v1/spatial_audit/`와 `context_audit/`. 대형 raw·실행 로그는 소스 커밋과 구분한다. 새 push 요청은 없어 원격에 자동 푸시하지 않는다.

입력·계약과 읽기 전용 감사기의 Git 관리 사본은 `tests/operational/pipeline_20261103/`에 있다. 원래 outputs 계약·현재 수집본은 그대로 보존한다. 에이전트들은 수집 중 새 raw를 배치 단위로 검토하며, 전체 수집 및 최종 교차검증 완료 여부는 실제 status와 감사 결과로 확인해야 한다.
