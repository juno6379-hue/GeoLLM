# 중단 K1 원인 감사와 재개 전 조치

대상은 `runs/20261103_development_k1_rq_v1`이다. 새 결과가 아니라 중단 원본에 대한 감사다. 감사 코드는 모델을 호출하지 않았으며 연구 DB에 `BEGIN READ ONLY` 조회만 수행했다. GOLD와 홀드아웃 내용은 열람·수정하지 않았다.

## 원본 보존과 관측 범위

- `outputs/k1_resume_audit_20261103_v1/original_run_hashes.json`: 원본 35개 파일 보존 해시.
- `outputs/k1_resume_audit_20261103_v1/audit_original.py`: 4개 raw, 95개 모델 HTTP receipt, frozen CSV와 실제 연구 DB 매핑을 읽는 재현 코드.
- 같은 폴더 `audit_results.json`: 원본 35개 동일 확인, raw4 및 HTTP200/RETURNED95 확인.
- 요청에 따른 종료 이후의 exit137, embedding 연결 거절, remote close는 사용자 중단과 함께 기록된 현상이다. 원래 95개 응답을 타임아웃 실패로 바꿔 세지 않는다.
- 전체 18개 또는 144개 비교 완료가 아니다. HTTP200도 의미 정확성을 뜻하지 않는다.

## 서로 다른 원인

| 현상 | 실제 근거 | 판정 |
|---|---|---|
| `public.codeinformation` 없음 | 연구 DB `to_regclass` null; graph stdout의 두 번 경고 | 격리 연구 DB에 없는 legacy 코드표를 FeatureResolver가 읽으려 함. 동일 환경 URL을 중복 시도할 수 있다. 이것만으로 두 PARTIAL의 직접 원인이라 단정하지 않음 |
| local fallback 미동결 | 원본 snapshot337 sources에 `data/s101_catalogue.json` 없음 | 실행 코드가 실제 읽는 JSON의 재현성 결함. 새 freeze에서 필수 파일로 포함하도록 수정 |
| fallback numeric namespace 불일치 | local Wreck nftc159, frozen projection/실DB Wreck101·172건; LightAllAround local nftc null/이름 `Light All Around`, 실DB167·579건 | pin만으로 올바른 매핑이 되지 않음. 운영 resolver 별도 검증 필요. 이 감사에서 mapping/authority를 교체하지 않음 |
| 등대 대상 소실 | Q1_01/Q2_01 canonical_terms에 등대, target_term은 S-101, target_features 빈 배열 | 도메인 명칭이 객체 대상 대신 전달됨. 아래 upstream 경로를 별도 운영 수정 담당에게 전달 |
| 낮은 graph scoped similarity | Q1_01=.4736699744, Q2_01=.5354373849, 기존 threshold=.6 | 해당 후보 집합에서 metadata fallback으로 전환. 임계치를 낮추거나 실패를 제외하지 않음 |
| 최종 PARTIAL | 두 사례 `OUTPUT_OBLIGATIONS_UNMET`, `grounded_term_explanation` 미충족 | 조회 문서가 있다는 이유만으로 객체·속성 답변 완성으로 올리지 않은 결과. 가드 우회 대상 아님 |

## 4개 답변별 결과

1. Q1_01 `등대의 S-101 객체 유형과 정의를 알려줘.`: PARTIAL. DCEG Light Vessel page573, page540이 반환됐으나 등대 대상과 FC 객체 정의를 명시적으로 연결하지 못했다.
2. Q1_02 `S-101에서 정박지는 어떤 객체야?`: COMPLETED. 고정 parsed FC AnchorageArea 정의/locator 경로. 이 감사는 독립 인간 정답 평가를 추가하지 않는다.
3. Q1_03 `What is a wreck in S-101?`: COMPLETED. 고정 parsed FC Wreck 정의/locator 경로. 마찬가지로 실행 응답 상태와 의미 정확도는 구분한다.
4. Q2_01 `S-101 등대의 색상 속성과 허용 값을 알려줘.`: PARTIAL. DCEG Safe Water Beacon page553(.611676), Light Sectored page489(.607894) 반환. 색상 코드 목록 일부가 있어도 등대의 정확한 FC 소유 객체·속성 연결은 확정되지 않았다.

`vdb.py`의 .6은 graph 후보 재검색 전환 기준이며, metadata fallback 결과에 같은 임계치를 다시 적용하는 구조는 아니다. .6보다 작은 근거가 나온 것만으로 임계치 우회라고 해석하지 않는다. 기존 model receipt는 벡터의 차원/해시를 보존하지만 실제 query vector를 보존하지 않으므로, 모델 호출 없는 이번 감사에서 동일 cosine 값을 재연산했다고 주장하지 않는다.

## 운영 수정 요청 경로

- `catalogue_document._resolve_catalogue_document`: `s101_features` 키를 직접 검사한다. `marine_object_dictionary`의 별칭 `등대 → 등화`를 통합해서 읽지 않는다. `s101_feature_dictionary`의 등화 후보는 generic `Light`이므로 FC에 없는 단일 객체를 발명해서 대체하면 안 된다.
- `graph.py`의 `fast_standard_rag` 분기는 target_objects를 S-100/S-101/Wreck/Obstruction/Feature Catalogue/DCEG 일부 목록에서만 추출한다. 두 질문에서는 S-101만 남는다.
- `_merge_plan_slots`는 다른 target_term/input_term이 없으면 첫 target_object를 사용하여 S-101을 RAG 대상에 전달한다. 실제 embed receipt 입력도 원문 뒤 `S-101`만 추가된 문자열이다.
- 수정은 객체/속성/표준명을 구분하고 원문 및 후보 불확실성을 보존해야 한다. FC canonical code/소유 관계를 근거로 연결하며 문서 검색 관련도나 사전 일치만으로 실행 승인을 만들지 않는다.
- FeatureResolver local numeric code를 실제 projection 코드로 바로 승격하지 않는다. 코드 namespace와 자료별 source lineage를 명시적으로 검증해야 한다.

## 이번 연구 코드 수정과 다음 실행

`freeze_comparison_sources.execution_files`는 FeatureResolver 또는 public catalogue consumer가 있으면 각각 legacy catalogue JSON/parsed FC JSON의 존재를 필수 확인하고 source manifest에 포함한다. consumer가 있는데 파일이 없으면 freeze 실패다. 이는 파일 재현성 수정이며 권위 승인이나 매핑 수정이 아니다. 재개 프로토콜 `development_k1_resume_20261103_KR.md`도 동결 목록에 포함했다.

추가 독립 감사에서 `catalogue_document`가 parsed FC의 `metadata.source`에 선언된 원본 XML을 실제 읽고 SHA256을 검증하는데, 이 XML도 기존337 source manifest에 없음을 확인했다. 새 freeze는 해당 JSON의 한 단계 참조만 따라가 XML을 pin한다. workspace 내부로 resolve되는 실파일이어야 하며 `metadata.sha256` 형식과 실제 파일 해시가 일치해야 한다. 경로 이탈·파일 누락·해시 누락/불일치는 freeze 실패다. outputs 전체를 순회하거나 홀드아웃 경로를 탐색하지 않는다.

실제 파일 검산은 `outputs/k1_resume_audit_20261103_v1/transitive_catalogue_pin.json`에 저장했다. 원본 XML은 `outputs/staging/s101_feature_catalogue_2_0_0/S-101/CATALOGUES/101_Feature_Catalogue_2.0.0.xml`, SHA256 `2743d0689d8a2130f9b809554591d794f01cd9953f222f065ac891b590bd3cfc`이며 parsed metadata와 일치한다. bounded 확인 범위인 FeatureResolver/공개 FC 속성/FC 문서 세 소비자에서 legacy JSON은 추가 외부 파일을 열지 않고, parsed JSON만 XML을 한 단계 참조한다. 나머지 alias YAML은 기존 execution_files의 data YAML 동결에 포함된다. 모든 서비스의 모든 동적 의존성 감사를 완료했다는 뜻은 아니다.

최종 회귀: `test_catalogue_runtime_freeze.py`와 `test_freeze_comparison_sources.py` **총 16개 통과**(이전9개에 중복 합산하지 않음). 테스트는 missing asset 차단, freeze 이후 JSON/XML 변경 탐지, 원본 XML 경로 이탈·누락·해시 불일치 차단을 포함한다. 실행 명령:

```powershell
.venv\Scripts\python.exe -m pytest research/marine_geollm_scie/tests/test_catalogue_runtime_freeze.py research/marine_geollm_scie/tests/test_freeze_comparison_sources.py -q
.venv\Scripts\python.exe outputs/k1_resume_audit_20261103_v1/audit_original.py
```

운영 담당의 대상 전달/매핑 수정 검증 후 부모가 새 소스 hash로 새 전체 K1을 실행한다. 기존 4개 답변을 새 run에 재사용하지 않는다. 수정 후 최소 확인 대상은 위 4개와 근거 없는 feature, spatial 혼합 질문의 실행 gate 보존이며, 모델 probe는 부모가 운영 embedding 자원과 조정해 수행한다. 고정 연구 DB에는 운영 PDF 개선분을 적재하지 않았으므로 이번 재실행을 운영 PDF embedding 개선 효과 실험이라고 표현하지 않는다.

## 신규 운영 PDF 지명 언급 연결의 동결 경계

운영 PDF revision의 새 지명 언급 receipt `data/source_verification/pdf_mentions_20261103_v1.json`도 새 소스 freeze에 포함한다. 소비자 `revision_mentions.py`의 literal 경로/SHA256 상수만 AST로 읽으며 소비자 import, DB 조회, 모델 호출을 하지 않는다. `data/source_verification` 안의 실파일이어야 하고 소비자 상수와 실해시가 일치해야 한다. 누락·변경·경로 이탈·동적/중복 상수는 freeze 실패다.

실제 receipt SHA256은 `fcae5f84876d72548a672c53ffdcdf8b0c06f387e6d69a32cc599f89bae69706`이다. 독립 검산 결과 397개 신규 청크의 826개 연결은 모두 `retrieval_only`, 좌표 권위 false다. frozen 연구 문서 23,215개 ID와 신규 subject 교집합은 0개이며, 기존 ID 전수를 adapter에 전달하면 `NOT_APPLICABLE`로 반환되어 신규 receipt/PDF를 읽지 않는다. 따라서 운영 연결 복구를 고정 연구 corpus 개선으로 표현하지 않는다.

기존 `outputs/coastal_knowledge/{edges,nodes}.jsonl` 해시는 receipt의 원본 해시와 일치하고 원래 연구 snapshot에도 pin돼 있다. observed rows/name catalogue/PDF source audit 세 artifact 해시를 모두 확인했다. 826개 연결의 원문 content/page/source/span/name witness는 보존된 observed rows와 모두 일치한다. 이 마지막 witness 검사는 PDF 바이트를 다시 해시한 검사가 아니며 source audit artifact의 해시 검증과 구분한다. 결과는 `outputs/k1_resume_audit_20261103_v1/revision_mentions_independent_pin.json`에 있다.

최종 runtime freeze 관련 **31개 회귀 통과**: catalogue16개와 기존 runtime receipt 검사 및 신규 mentions7개를 포함한 묶음이다. 앞선 16개 및 부모 연구 회귀와 중복 합산하지 않는다. 운영 소스 diff 교차검토와 별도24개 검사는 같은 출력 폴더 `independent_operational_review_KR.md`에 범위를 명시했다.
