# 최종 v2 — 원 ENC 속성 대조 및 공간 Oracle 교차검토

기존 evidence_findings.json·보고서는 보존했다. **최종 통합에는 `evidence_findings_final_v2.json`을 사용한다.** 20문항 근거 범위 판정은 적격4 / 부분10 / 보류6이며 53개 출처 path/hash를 검산했다. 독립 인간 검수는 여전히 HUMAN_PENDING이다.

## 원 ENC까지 확인한 것과 DB만 확인한 것

- **Obstruction923647/source286:** 원 ENC SHA가 DB source SHA와 일치한다. 원본 FRID3048, FOID(280,3814335,1)를 확인했다. ISO8211 DDR의 ATTR 형식 `(3b12,b11,A)`와 원본 ATCS 사전을 직접 해독하여 file offset1759831의 `valueOfSounding=6.3` 바이트를 확인했다. 원본 속성5개가 DB 실제값과 모두 같았다. 운영 파서·실행기의 파생 설명은 사용하지 않았다. 자세한 바이트/locator는 `original_selected_attribute_receipt.json`이다.
- **Wreck518587/source2:** DB에서 valueOfSounding16.5는 확인했고 FC 정의·owner binding도 원본 XML에서 확인했다. 그러나 원 ENC `101KR001B0000.000`은 현재 운영 저장소의 직접 파일명 검색에서 찾지 못했다. DB source URI는 다른 기기의 경로이며 아카이브 내부까지 없다고 단정하지 않는다. 따라서 원 ENC16.5 대조는 **SOURCE_DB_ONLY**로 남긴다.
- P07A는 DB→FC 연결 하위평가에는 적격이지만 원문 값의 정확성까지 포함하는 평가에서는 PARTIAL이다. P07B는 미등록 속성이 FC에 없고 선택 DB 객체에도 없음을 설명하는 범위에만 적격이다. 원 ENC의 속성 부재까지 확인했다고 주장하지 않는다.
- Wreck518587의 선택 DB 좌표는120.9334738,40.2734271이다. 이 ID 기반 속성 문항을 부산권 공간 대조군으로 설명하지 않는다.

## 공간 담당 산출물 독립 교차검토

`cross_spatial_review.json`: **PASS_WITH_LIMITATIONS**. 운영 API·모델·추가 DB 호출 없이 공간 담당자의 SQL·원천 receipt·독립 원문 복원 코드와 GIS 결과를 검토했다.

- SQL은 read-only/repeatable-read이며 실제 statement/parameter가 보존됐다. 실행기 응답이나 과거 실험 결과를 정답으로 복사하지 않는다.
- 원본75개 Obstruction과 DataCoverage1개가 DB geometry에 각각 유일하게 대응한다. 이는 `Shapely.equals`의 **위상적 동일성**이며 WKB바이트 또는 좌표열 순서까지 동일하다는 주장은 아니다.
- 원본 완전 FOID75개는 모두 다르다. DB의 AGEN/FIDS 누락을 완전 식별자로 간주하지 않았다. 이 표본에서는 exact duplicate 제거가 결과를 바꾸지 않으며 실세계 동일시설 병합은 검증한 바 없다.
- centroid를 쓰지 않고 원 geometry 전체에 PostGIS geography 거리와 pyproj geodesic 링 거리를 적용했다. 두 기준점×75객체=150쌍의 최대 관측 차이는 **0.001871m**, 합의 검사 tolerance0.05m 이내다.
- 25m edge sampling의 nearest-vertex 오차 상한12.5m와 실제0.05m 수치 일치 검사는 다른 의미다. 현재1/3/5km 임계값까지의 최소 여유는31.056m이며 이 표본에서 sampling 오차보다 크다. 모든 지구상 polygon에 대한 일반 정확도 보증으로 확대하지 않는다.
- dataset286은 제안된 외부 benchmark 조건이다. 사용자 요청에 이미 승인됐다고 넣지 않았고, reference polygon이 없는6문항에도 후보 polygon을 자동 배정하지 않았다. source coverage와 전체 query domain, 실제 세계 완전성은 구분된다.

현재 코드·산출물 hash는 교차검토 파일에 고정했다. 이전 모든 receipt에 당시 producer script hash가 들어간 것은 아니므로 역사적 코드 동결 이력의 한계도 기록했다. 운영 원본·연구·홀드아웃을 수정하지 않았다.
