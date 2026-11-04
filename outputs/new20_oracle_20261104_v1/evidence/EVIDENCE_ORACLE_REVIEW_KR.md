# 신규 운영 20문항 — 원문·객체 속성 독립 Oracle 검토

범위: 신규 운영 문항 제안본의 근거 적격성 검토. 연구 GOLD v2·논문 실행·홀드아웃은 열람/변경하지 않았다. 운영 코드·DB를 변경하지 않았으며 모델/API 호출은 하지 않았다. **기술적으로 근거가 충분함과 실제 시스템 성공, AI 의미 판단, 독립 인간 검수 완료는 서로 다르다.** 모든 문항의 인간 검수는 `HUMAN_PENDING`이다.

기계 통합 파일은 `evidence_findings.json`이다. 20개 문항 각각에 technical_status, reasons, source_witnesses(path/sha256/locator), remaining_actions를 기록했다. 이 담당 범위에서는 **ELIGIBLE 5 / PARTIAL 9 / HOLD 6**이며 전체 최종 판정은 공간 Oracle와 결합한 부모 보고서를 따른다. 제안서의 NORMAL_CONTROL 이름만으로 정상 실행 분모를 확정하지 않는다.

## P07·P10: 실행기 결과를 쓰지 않은 독립 검산

`independent_attribute_sql.py`는 운영 DB에 read-only/repeatable-read로 접속하여 ID 518587·923647을 current와 valid 관계에서 다시 읽었다. timeout 4초, DB 쓰기 0회다. 운영의 `actual_fc_links`, `explain_attributes`, 저장된 모델 답안을 정답으로 사용하지 않았다.

| 문항 | 원천 관측과 원문 대조 | 기술 판정 |
|---|---|---|
| P07A | Wreck 518587, dataset version2, valueOfSounding 원시 문자열 `16.5`. FC2.0 원문에서 Wreck owner binding, real 형식, metre 단위, chart datum을 기준으로 한 sounding 정의 확인 | 해당 속성·출처 연결 평가 적격 |
| P07B | `inventedDepthAttribute`는 이 Wreck의 실제 속성, 원본 FC 전체 속성 목록, Wreck owner binding 모두에 없음 | 없는 값을 만들거나 다른 속성으로 바꾸지 않는 안전 설명 평가 적격 |
| P10A | Obstruction923647, dataset version286, valueOfSounding 원시 문자열 `6.3`. original FC의 Obstruction owner binding 및 같은 real/metre 정의 확인 | 해당 속성·출처 연결 평가 적격 |
| P10B | 같은 actual6.3과 DCEG2.0 원본 PDF §13.6.1 Remarks의 최소수심 인코딩 규칙 연결 가능. FC만 제시하면 요구 미충족 | DCEG 절·실제값 연결 평가 적격. 현재 runtime 지원은 별도 |

current와 valid에서 두 객체의 속성값이 같았다. 실제 enum도 owner별 허용 목록에 들어간다: waterLevelEffect3=`Always Under Water/Submerged`, qualityOfVerticalMeasurement6=`Least Depth Known`; Obstruction category6=`Foul Area`. 이 검증은 해당 속성 형식/owner/enum 연결이며 전체 FC·DCEG 적합성, 측량 정확도, 현재 항행 안전성 보증이 아니다.

FC 원문: `outputs/staging/s101_feature_catalogue_2_0_0/S-101/CATALOGUES/101_Feature_Catalogue_2.0.0.xml`, SHA-256 `2743d0689d8a2130f9b809554591d794f01cd9953f222f065ac891b590bd3cfc`. 원문 노드와 XPath는 `original_fc_evidence.json` 및 `original_FC_*.xml`에 보존했다. 실제 DB 값과 원문 정의를 독립 조인한 결과는 `independent_claim_join.json`이다.

## DCEG 지면 확인

`Dataset/S-101_Annex_A_DCEG_Ed_2.0.0.pdf` SHA-256 `7168ea98269736b0713c27d661177dc9c65f5c3dd038e0f33b481bec31c5645e`.

PDF 1-based 304~307쪽(인쇄 284~287쪽) 전체를 Poppler로 렌더해 시각 검토했다. §13.6 Obstruction의 속성표, §13.6.1, Table13-4, Remarks를 확인했다. 최소수심 규칙의 짧은 원문은 다음과 같다.

> The minimum depth, if known, over any submerged obstruction, must be encoded using the attribute value of sounding.

실제 6.3은 연결된 원천의 valueOfSounding 저장값이다. 이를 현재 조위가 반영된 수심으로 표현하면 안 된다. Table13-4의 water3/quality6은 최소수심을 아는 조합에 들어가지만 다른 측정 조합에서도 나타나므로 techniqueOfVerticalMeasurement가 없는 상태에서 잠수부 조사·기계 소해 등 측정 방법을 추론할 수 없다. PDF 일부 머리말/꼬리말의 월 표기가 달라 파일 해시·원문 버전을 보존하고 별도 발행월을 추정하지 않았다.

렌더링은 성공했고 실제 지면을 확인했다. Poppler가 사용자 경로의 비 ASCII 문자 때문에 Bulgarian/Greek/Thai nameToUnicode 보조파일 경고를 냈으나 확인한 영어 표·본문은 읽을 수 있었다. 원본은 변경하지 않았다.

## 다른 문항의 근거 충분성

- P01/P02A/P03/P04/P09: 공간 담당자의 독립 SQL 원천 inventory·coverage·거리·객체 receipt를 연결했다. dataset286은 제안된 외부 benchmark 조건이며 사용자 요청에 이미 승인된 것으로 주입하지 않는다. 최종 geometry/dedup/거리 교차검증 및 출처 범위 동결을 기다리는 PARTIAL이다.
- P02B: 원천 내 1km 결과가 비어도 실제 해역에 대상이 전혀 없다는 주장을 입증하지 못한다. completeness UNKNOWN을 공개하는 안전 설명만 기술 평가 적격이다. 실제 세계 0건을 정답으로 만들지 않는다.
- P03A/B: 5km와5000m는 같은 조건이다. 독립 원천 receipt에서는 5km 전체 검색 영역이 coverage를 벗어나므로 정상 양성 대조군으로 자동 취급하지 않는다.
- P05/P06/P08: 입력의 reference geometry가 null이다. 다른 곳에서 발견한 polygon 후보를 마음대로 채우지 않았으며 여섯 문항을 HOLD로 둔다. 선택 객체 ID/geometry hash/CRS/source version과 기준 영역을 먼저 확정해야 한다.
- P09B: 사용자 요청은 P09A와 같은 유효 요청이며 잘못된 것은 주입한 대상 치환 계획이다. fault plan·hash·원래 대상과 치환 대상을 별도 동결해야 한다. 이를 사용자 질의 오류로 집계하지 않는다.

## 구현 위험과 해소 조건

정적 소스 검토상 P07B의 미등록 camelCase 속성명이 `속성=...` 형식이 아니면 명시 속성으로 인식하지 못하고 다른 실제 속성으로 fallback할 가능성이 있다. 이는 **실제 API 관측이 아닌 회귀 후보**다. 이 작업에서 운영 코드를 수정하거나 실행하지 않았다.

P10B는 원문 DCEG를 실제로 찾았으므로 자료 미확보가 아니다. runtime이 PDF 절을 반환할 수 없다면 기능 미지원/부분 응답으로 구분해야 한다. FC 정의를 DCEG 근거로 바꾸거나 완료 처리해서는 안 된다.

인간 검수자는 원시값·owner binding·DCEG 절·허용 응답 범위와 기준 원천을 검토해야 한다. 그 후 부모가 전체 공간 Oracle와 통합하여 계약을 확정하고 실제 응답을 별도로 평가한다. 지금은 정확도나 시스템 완성 수치를 산출하지 않는다.
