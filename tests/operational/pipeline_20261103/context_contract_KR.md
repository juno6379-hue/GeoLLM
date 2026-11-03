# 운영 문맥·문헌·최종답변 연결 검증계약

2026-11-03. 운영 재검증 전용. 논문·홀드아웃을 열람하거나 호출하지 않았다. 아래 이전 관측은 새 실서비스 통과 수에 포함하지 않는다.

## 판정 단위

질의 원문 → 요청 대상·필수 작업 → 선택 경로·실행계약 → 문서/객체 실제 조회 → 출처 연결 → 최종 본문 → 누락 사유를 각각 확인한다. 문서 청크 수, source 존재, 인용 목록, 모델 설명은 답변 정확성의 대체값이 아니다. 요청한 지명에 대한 문헌 존재와 해당 지점의 공간 객체·대표점·입구 좌표는 별도 판정한다.

| 요청 유형 | 필수 증거 | 완료로 볼 수 없는 대체물 |
|---|---|---|
| FC 정의 | 요청한 주제 유지, 실제 FC code/definition, edition, 원본/parsed SHA, locator, 본문의 정의 | 제품명 S-101만 설명, 관련 LightVessel 문서를 등대의 유일 정답으로 사용 |
| FC 속성 | owner→attribute binding, 해당 owner 허용 코드·다중도, 정의/원문 locator | 전역 enum 전체를 특정 owner 허용값으로 표시 |
| DCEG | FC와 구별되는 DCEG 원문, SHA, 위치, 인용 구간 | FC 정의만으로 DCEG 요청 완료 |
| 항만 문헌 | 요청 항만·소주제, 원문 본문과 source/chunk/page/section/SHA 연결, 본문 발췌 | 항만 목록이나 청크 건수만 제시, 별도 coastal_evidence 목록만 첨부 |
| 항만 정보·사진 | 정보 필드의 원문 연결, 손상/잘림 표시, 사진 파일 SHA·실재 여부·reference, 촬영 대상 미확인 표시 | 누락된 사진을 생성·대체, 관광지 사진을 해당 항만 전경이라고 단정, 대표점을 입구로 승격 |
| 공간 조회+속성 설명 | 실제 실행 객체 ID 및 값 → FC owner/attribute/enum/source 연결; 각각 완료 여부 | FC 속성 정의만으로 실제 객체 속성 설명 완료 |
| 복합 요청 | 모든 요청 대상별 실행 결과·출처; 완료·미완료·추가입력 이유 분리 | Wreck 한 종류만 실행하고 등대+Wreck 전체 완료 |
| 적재·좌표 처리 이력 | 정확한 요청 원천, receipt/source hash/변환 단계/CRS, 현재 상태와 조회 시각 | knowledge.document_chunks의 존재를 공간 적재 또는 좌표 검증 완료로 표현 |
| 지도 선택 객체 | 선택 객체 ID·source·actual attributes와 설명 연결 | 색깔이나 질문만 보고 객체 추측 |

## 코드로 확인한 본문 활용 구분

1. `services/orchestrator/dataset_answer.py:128`: source_passages의 quote를 본문에 직접 삽입한다. 이 경로는 단순 근거 뒤첨부가 아니다. 다만 `source_passages_only`, PARTIAL이며 종합 설명·현행성·좌표 권위를 보장하지 않는다.
2. `services/orchestrator/catalogue_document.py:150`: FC 정의를 실제 본문에 넣고 153행에서 source/locator를 붙인다. `unresolved_subjects`를 숨기지 않는다. DCEG는 별도 의무다.
3. `services/orchestrator/router.py:1015`: graph 종료 후 `coastal_evidence`를 부착한다. 그 문서를 최종 본문 작성에 사용했다는 증거는 아니다. 즉 sidecar 문서 발견만으로 문맥 에이전트 답변 활용 완료를 세지 않는다.
4. `services/orchestrator/graph.py:4463`: 적재 질문 경로는 검색된 청크·원천 목록을 본문에 요약한다. 4561행 이후 PARTIAL 및 공간 적재 미검증을 명시한다. 실제 요청한 변환·정제 이력은 추가 receipt가 필요하다.
5. `services/orchestrator/harbour_evidence.py:34`: 정보 필드 손상·DBF 잘림을 표시한다. 60행 사진은 로컬 파일 존재/해시와 depiction_verified=false를 구분한다. 항만 대표점은 입구가 아니다.

## 발견 및 제한

- 기존 PARTIAL 응답은 `request_obligations.py:audit_outputs`의 COMPLETED 한정 분기 때문에 UNMET를 기록해도 본문에 작업별 부족 사유를 붙이지 않았다. 이전 운영 raw 92(바다갈라짐 ZIP 좌표 보완 이력)에서 재현된다. 별도 허용 수정으로 PARTIAL에도 안내를 추가하고 기존 원문/근거/error_code 및 실제 공간 성공 상태를 보존했다. 새 실제 API 검증은 부모 실행기 결과를 기다린다.
- 같은 함수의 `feature_attribute_explanation` 검사에는 source_ref/feature_type/attributes/explanation의 존재만 요구된다. 실제 object ID·속성값·FC hash/locator가 없어도 EVIDENCE_PRESENT_REVIEW_REQUIRED가 된다. 이는 의미 정확성을 증명하지 못한다. 이번 범위에서는 변경하지 않았다. 기존 `tests/unit/test_composite_attribute_obligations.py::test_structured_cited_explanation_is_present_but_still_requires_review`가 이 약한 입력을 명시적으로 허용한다.
- DCEG verifier는 현재 로컬 txt/md exact line 인용만 검증하며 PDF/page 근거는 미지원이다. DCEG 자료 부재와 검증 방식 미지원을 구분해야 한다.
- 전체 지명·좌표/실제 객체 의미 연결 및 정보 사진의 묘사 대상은 이번 자동 구조검사로 완료하지 않는다.

## 이전 운영 116건 구조감사

`prior_structural_audit.json`: raw 116건, 원본별 SHA 보존. DCEG 없이 완료 1건(raw59), PARTIAL 누락 작업 구조적 설명 없음 1건(raw92). sidecar 문서 23건은 **본문 미활용 실패로 단정하지 않고 수동 claim-source 검토 필요**로 표시했다. source_passages_only 3건은 본문 발췌 경로이며 종합 의미 정확도는 미측정이다. raw59의 DCEG 누락은 이후 수정이 문서화되어 있어 새 회귀에서 다시 확인해야 한다.

## 새 raw에 적용

```powershell
.venv/Scripts/python.exe -X utf8 outputs/operational_pipeline_revalidation_20261103_v1/context_audit/evaluate_context.py --raw-dir <새 raw 폴더> --output <새 감사 JSON> --label NEW_OPERATIONAL_RAW
```

API·모델·DB를 호출하지 않고 raw만 읽는다. `semantic_accuracy=null`, `claim_support_accuracy=null`은 유지된다. 새 raw를 읽어도 이 감사기 자체가 실서비스를 호출한 것은 아니므로 `new_live_verification=false`이다. 최종 상태·도구 실행은 부모의 실제 실행 기록과 결합해 판정한다.
