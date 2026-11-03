# 운영 범위 차단 설명 보완

2026-11-03 사용자가 오류 수정을 재개했다. 재개 범위는 운영 안내 보완이며 K1·자동 후속 점검은 PAUSED 상태를 유지한다.

## 수정 내용

`부산항 obstruction 3km`에서 소형선항만 부산항 대표점을 선택한 뒤 범위 검증 미완료로 차단되는 응답에, 원천 경계와 객체 거리를 구분하는 설명을 추가했다. ExecutionValidator의 실행 승인과 원천 등록은 변경하지 않았다.

- 선택점: EPSG:4326 `(128.9226361111128, 35.02796666666533)`. TB_SAILER 378행 NAME=부산항, 원본 EPSG:5179 변환과 일치한다. 항만 입구가 아닌 대표점이다.
- 현재 등록된 참고 cell `101KR005G3B33.000`의 경계까지 약 7.06km다. 이 값은 Obstruction 최근접 거리가 아니다.
- 이 원천 범위는 선택점 3km 영역과 겹치지 않는다. 등록 inventory target도 Wreck뿐이며 Obstruction 등록은 미완료다.
- 검색 미실행은 count=null/object_presence=UNKNOWN/nearest_object_distance_m=null로 유지한다. 실제 SELECT 후 얻은 원천 내 0건과 구분한다.

표시용 거리는 서버 registry의 manifest SHA 및 원본 cell SHA·DataCoverage topology를 검증한 뒤, WGS84 국소 접평면 근사로 계산한다. 진단은 기준점 주변 1도 이내 원천에 한정하며 공간 실행 승인·실세계 완전성·객체 거리 oracle에 사용하지 않는다. 원천 누락·변조·잘못된 geometry에서는 수치를 생성하지 않는다. DB/모델 추가 호출은 없다. 선택점·반경·실행 계약을 수정하지 않는다.

## 검증

- 최종 관련 회귀: **180 passed**. 기준점 누락, 다른 CRS, 변경된 원천, 범위 안 지점, 차단 결과의 null 건수, 일반 gate와 반경 실행 경로를 확인했다. Shapely resolution 인자 경고 4건이 남아 있으며 기능 실패는 아니다.
- backend 재시작 후 실제 SSE 3건: 후보 요청 NEEDS_CLARIFICATION → 사용자와 같은 후보 선택 BLOCKED 및 새 설명 → 정상 Wreck1km COMPLETED/원천 내 0건.
- 선택 후 기준점은 WKT 공백 정규화만 있으며 좌표는 정확히 같았다. `CONFIRMED_SELECTION`, `distance_m=3000`, `target_features=[Obstruction]`, 물리 코드102가 유지됐다. 공간 실행 네 flags는 모두 false다. 선택값 유실로 단정했던 가능성은 이 새 요청에서 재현되지 않았다.
- 원본과 검사: `outputs/obstruction_resume_audit_20261103_v1/live_explanation/`. 최초 API 시도는 backend 초기화 중 RemoteDisconnected였다. 기동 완료 후 위 3건을 검증했다. 최초 검사기의 WKT 문자열 공백 비교 실패는 정확한 geometry 비교로 보완했으며 서비스 좌표 오류가 아니었다.
- 참고 독립 점검: 원래 WGS84 AEQD 진단도 약7060m로 일치했다(`selected_point_scope_check.json`). 이 거리를 객체 존재의 근거로 바꾸지 않는다.

## 남은 작업 및 연구 분리

선택 지점을 포함하는 다른 실제 S-101 cell과 Obstruction inventory를 찾아 원천·범위를 검증하고 등록하는 작업은 미완료다. 전체 Dataset에 그 지역 자료가 없다고 결론내리지 않는다. 과거 화면이 선택 전 기록을 계속 표시했는지는 이번 API 검증으로 단정하지 않는다.

K1 v2는 사용자 중단 원본이다(P1 18행, comparison31행, 확장0). 자동 후속도 PAUSED이며 재개하지 않았다. 이번 운영 코드 변경으로 다음 연구 실행은 새 source 동결이 필요하고, 중단 원본에 이어 쓰거나 과거 점수를 바꾸지 않는다. 홀드아웃 사용 없음. 새 push 요청이 없어 로컬 커밋만 한다.
