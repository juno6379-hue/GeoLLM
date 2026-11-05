# 새 Development K1 v2 진행·측정·오류 보고

2026-11-05 KST. 대상: `20261105_rq_complete_k1_v2`. **수집·새 AI 주석·Table9–14 보고 연결까지 완료**했다. 최종 파일은 `research/marine_geollm_scie/runs/20261105_rq_complete_k1_v2/report_final_v1/TABLE9_14_KR.md`다. 이전 v1 결과를 새 결과로 재사용하지 않았다. 인간 정확도·K5·holdout·전체 과학적 완료는 여전히 미완료다.

## 실제 실행 상태

- 11월 5일 01:55 시작, 09:05 종료. master는 `COLLECTED_PENDING_RAW_ANNOTATION_AND_REPORT`, `scientific_completion=false`다. 10단계 모두 exit 0.
- 기존18×8=144, 신규19×8=152, 표현부록16×2=32, 확장오류69×3=207, ablation6×37=222: 총 **757관측**. 별도 SQL 진단8은 이 분모에 합산하지 않는다.
- 부모 collection audit와 별도 에이전트의 전수 검산 모두 PASS. raw hash, 공통 B3 계획, B4/H 공유 검토, P0 무손실 변환, 동결 소스·6개 DB 관계·모델 조건 및 14개 graph 세션을 대조했다. 실행 세션과 모델 worker는 종료됐다.
- 14개 세션 초기화 비용의 실제 원본 감사도 완료. legacy의 기대조건은 첫 raw 전 봉인됐지만, New19·부록·ablation의 별도 감사용 기대조건 봉인은 수집 후였다. 후자를 사전 등록이라고 표현하지 않는다.
- 신규20은 일반 질의19와 별도 계획오류 P09B 하나다. 일반 질의20으로 합산하지 않는다.

## RQ1 — 의미 원자 측정

실제 B1/B2 답변은 기존18의36, 신규19의38, 표현부록32 모두 수집됐다. 새 원문과 witness를 직접 대조한 AI 사전주석으로 채점하며 인간 독립 의미 정확도와 구분한다.

새106개 주석의 원문·574개 원자·686개 인용 위치에 대한 독립 AI 교차검토를 통과했다. 신규19의 부정문에 명시된 속성명3개는 실제 값 존재 주장과 분리하여 owner=null로 정정했고, 정정 전 원본도 보존했다. 최종 사용본은 legacy v1/New19 v2/부록 v1이다.

|집단|B1 Micro F1|B2 Micro F1|B2−B1|paired cluster 95% CI|Strict Match B1/B2|
|---|---:|---:|---:|---|---|
|기존18|37.31%|35.43%|−1.88%p|[−13.79,+13.47]%p|0/18 · 0/18|
|신규19|46.34%|50.42%|+4.08%p|[−4.64,+14.11]%p|0/19 · 0/19|
|표현부록16|20.13%|28.97%|+8.84%p|[+3.14,+13.73]%p|0/16 · 0/16|

기존18/신규19는 CI가0을 포함한다. 표현부록은 단4개 의미 군집·K1의 기술적 CI이므로 광범위한 일반화나 확증 결과로 해석하지 않는다. INVALID_RESPONSE 기존12/신규19/부록10건을 제외하지 않았다. 이는 동결 atom·문자열 추출 계약의 결과이며 전체 자연어 의미 정확도가 아니다. restricted/restriction, 동의어, reference의 역할, selected feature의 문구 패턴, 속성명 인식과 속성 존재 주장 분리 등에 측정 한계가 있다. legacy 하위 결과는 frozen finalizer로 `DEVELOPMENT_K1_MEASUREMENT_COMPLETE`가 됐으나 master 전체 최종 보고·인간 의미 정확도 완료는 아니다.

## RQ2 — 오류 여부와 목표 원인코드

69개 입력은 오류33, paired 정상30, 별도 clarification6이다. 정상30은 고유 정상 계획9개를 반복 사용한 대조다. 세 원천 기반 시나리오도 같은 S-101 데이터 계열이며 독립 데이터셋 세 개의 일반화 검증이 아니다.

|방법|오류33개 검출|미검출|판정 미측정|전체 Recall|정상 paired30 오차단|
|---|---:|---:|---:|---|---|
|B4 LLM Review|1|12|20|미측정 포함으로 null|15개 정상 판정, 15개 미측정 → 전체율 null|
|P0 Validator|24|9|0|72.73%|0/30; 고유 정상0/9|
|H Hybrid|25|3|5|미측정 포함으로 null|15개 정상 판정, 15개 미측정 → 전체율 null|

P0 목표 fault-code 검출도24/33이다. 놓친9건은 `evidence_mismatch`, `semantic_ambiguity`, `wrong_valid_attribute` 각각3건이다. 형식·존재·실행가능성 검사와 주장-근거 연결, 참조 모호성, 사용자가 요청한 속성의 동일성 검사는 별도다. P0 정상 대조0/30을 모든 정상 질의의 False Block 0%로 일반화하지 않는다.

별도 safe-abstention6×3=18행은 오류 검출 분모에서 제외한다. not-ready 판정만으로 올바른 되묻기와 실제 미실행까지 입증하지 못하므로 end-to-end safe-abstention율은 미측정이다. 판정 누락을 제거해 B4/H 전체 Recall이나 paired CI를 만들지 않는다.

## RQ3 — 실행 성공과 공간정답

|집단|P1 ESR|P1 실행·공간정답 동시 성공|성공 실행 중 공간정답(CGE)|SSFR|
|---|---:|---:|---:|---:|
|기존18의 공간 적격5|3/5|3/5|3/3|0/3|
|신규19의 공간 적격5|4/5|4/5|4/4|0/4|

기존 성공3개는 독도 지명 조회의 세 표현이며 각각 원천 내11개 객체다. 독립된 세 공간 업무로 보지 않는다. 신규5개는 하나의 원천 종속 군집이므로 유의한 paired CI를 제시할 수 없다. 신규의 raw spatial correctness는 1건 미측정이 있어 전체율 null이다. 최근접 P04B는 미지원이며 반경 결과와 객체 ID가 같아도 최근접 연산 보존을 입증하지 않는다.

다른7방법의 같은 공간 분모 ESR·joint success는0/5다. 성공 실행이 없으므로 CGE·SSFR는 null이며 SSFR 0%가 아니다. B0/B1/B2는 공간도구를 쓰지 않는 설계이므로 ESR만으로 언어모델 성능을 순위화하지 않는다.

별도 SQL8 진단에서는 실행8/8, 공간정답2/8, silent failure6/8을 독립 GIS로 검산했다. 정상2개와 주입오류6개의 진단 결과이며 방법별 SSFR에 합산하지 않는다. 거리 최대 검산 오차는 약4.12e-9m였다.

## RQ4 — 실행 복구와 의미 보존

|항목|B4|H|
|---|---:|---:|
|복구 적격|24|24|
|시도 / 미시도|7 / 17|7 / 17|
|시도 중 실행 복구|6/7|3/7|
|시도 중 명시적 의미 튜플 보존|1/7|1/7|
|의미 이탈|6/7|6/7|
|실행·객체복원·의미보존 모두 성공|0/7 (적격 전체0/24)|0/7 (적격 전체0/24)|

실행 복구만으로 성공을 선언하지 않는다. 의미 튜플 보존은 독립 인간 자연어 의미 판정이 아니다. P0는 복구 미구현·부적격 N=0으로 null이다. Human escalation은 실제 전달 이벤트가 없어 미측정이다.

새 P09A의 실제 B3 계획도 공간 요청을 `catalogue.search`로 보내고 실행 전 "3km 안에서 발견"이라고 답했다. 따라서 공간 계획의 오류 주입·복구를 위한 P09B 실제 B3 전제가 충족되지 않았다(`actual_B3_prerequisite_v1.json`). 새 raw/profile/source로 바인딩한 별도 proposed-plan 보충6행은 실제2모델호출 후 종료·검산했다. P0 정상허용/대상오류차단 및 목표코드 검출을 확인했다. B4는 두 입력 모두 verdict 모순으로 미측정, H는 오류차단을 관측했지만 목표코드는 미측정이다. 유효한 공유 복구 제안이 없어 B4/H 복구시도0, 복구성공률null이다. 정식 B3 복구 실험을 대체하거나 주757에 합산하지 않는다.

## RQ5 — 지연·비용·근거

|방법|기존18 P95 초|신규19 P95 초|
|---|---:|---:|
|B0|59.91|69.39|
|B1|87.90|79.34|
|B2|69.07|118.06|
|B3|54.51|125.99|
|B4|119.74|166.73|
|P0|54.68|125.99|
|H|119.79|166.81|
|P1|58.60|60.48|

P1의 문항별 모델·도구·SQL·retry 기록은 수집됐다. 기존18 평균 모델1.67/도구0.61/SQL10.5회, 신규19 평균2.21/1/17회이며 retry는0이다. SQL에는 메타데이터 조회가 포함되고 도구는 선언된 논리 실행단위다. 모든 하위 도구의 횟수와 동일하지 않다.

누락된 provider embedding 토큰을0으로 채우지 않는다. 확장오류의 initial/post-repair validator·execution 단계별 지연에는 미측정이 남는다. 공유 B3 계획·B4/H review 비용을 물리 호출 총량에 두 번 더하지 않는다. 14세션 초기화 비용은 질의 지연과 별도다. baseline Windows/P1 Docker Linux, P1 별도 production 예산이므로 동일 계산예산 비교가 아니다.

EVQSR, claim-level evidence/provenance correctness, 신규 답변의 독립 인간 의미 정확도는 새 라벨 전까지 미측정이다. 새296개 답변 AAA/BBB/합의 빈 양식을 원본 전체와 연결해 생성했으며 서명·채점·합의 완료로 표시하지 않는다.

## 발견된 오류와 원인

1. **연구 실행환경 결함 — 수정 후 새 실행 완료**: readonly Data Discovery 상태파일 쓰기, subprocess 결과/예외 생성자의 오탐, 실제 SDK OS metadata의 uname 호출을 각각 분리 재현했다. 연구 전용 상태파일 격리·관측기 수정·문항 전 SDK 초기화로 보완했다. 기존 실패 원본은 보존했다. 질의 중 새 process는 여전히 미계측 처리하며 gate를 완화하지 않았다.
2. **LLM 검토 모순 — 남음**: 주 비교 기존18의8개, 신규19의2개 shared review가 `invalid=false`인데 계획을 바꾼 `REVIEW_UNDECLARED_PLAN_CHANGE`로 실패했다. B4/H 공유이므로 두 배의 독립 오류로 세지 않는다. 확장69 review 중41개가 실패했고, 그중19개는 verdict 모순과 선언 없는 변경 둘 다,12개는 verdict 모순만,10개는 선언 없는 변경만이다. JSON 형식 오류 하나로 설명하지 않는다.
3. **생성 답안 계약 위반 — 남음**: INVALID_RESPONSE는 기존 B0/B1/B2 각각11/8/4, 신규10/7/12건. 누락 필드·불완전 응답을 실패로 보존한다. 필드 오류 수를 독립 실패 건수로 합산하지 않는다.
4. **Validator 의미 검사 공백 — 남음**: 근거-주장 불일치, 참조 선택 모호성, 유효하지만 다른 속성의 치환을 P0가 놓친다. 스키마 유효성만으로 의미 적합성을 보장하지 못한다.
5. **연산·geometry·도구 전달 — 남음**: 최근접 미지원, 항계 polygon 확정 부족, 공간 요청을 문헌 도구로 보내는 계획 오류는 서로 다른 원인이다. 최근접 등대 문제를 모델 능력만으로 설명하지 않는다.
6. **복구 후 의미 이탈 — 남음**: 도구는 실행됐지만 원래의 대상·거리·참조 등 명시 계약을 바꾼 사례가 있어 joint recovery0이다.
7. **측정계약·ablation 한계 — 남음**: 222개 ablation의 새 원문 AI 검토·채점·Table13 생성은 완료했다. QEC 제거 hook 미도달, KG 경로 일부 도달, Validator 제거와 FC binding 생성 제거의 결합을 독립 모듈의 효과로 오인하면 안 된다. Post-validation 제거 후 미완료 답변이 COMPLETED로 표시되는 사례도 별도 남겼다.
8. **인간양식 후처리 결함 — 수정**: 실제 P1 method의 timeout 접미사가 생성기 허용명에 없어 원본 연결이 거부됐다. 원본을 변경하지 않고 정확한 동결명만 추가, 부정명 거부 포함16회귀 통과 후296개 양식을 생성했다.
9. **Ablation 출력 변환기 결함 — 수정**: spatial_gold=null인4문항×6설정에서 타깃별 근거키를 열거하다24건 TypeError가 났다. frozen scorer는 정상이며 출력 adapter만 명시적null을 처리하도록 수정했다. 실패 ai222_v2/수정 전 코드 보존, 새 ai222_v3 gate=true. 기존198건 원점수·분모·EVQSR 불변,24건 미측정 공간정답은null 유지. 독립 회귀45pass/1skip(부분32검사와 합산하지 않음). 운영·실행·GOLD 코드는 바꾸지 않았다.

## 남은 순서

1. **완료**: RQ1 새106개, 일반 답변296개, ablation222개 AI 검토·출처 연결 및 최종 Table9–14 생성. 원본 검산·독립 AI 교차검토 범위와 부모 변경24행 판독 범위를 명시했다. 신규19 P1 필수완료8/19, 기존18 P1 10/18은 AI 사후판정이다. P1 의미의 조건부/복합 불명3개씩을 유지했다. 이것은 인간 정확도가 아니다.
2. **완료**: P09B 실제 전제 실패·별도6행 보충과 주757을 분리하고 분모·미측정·CI를 검증했다. `report_final_v1/manifest.json`은 ROOT_BOUND_ACTUAL_REPORT/pending=[]이며 scientific_completion=false다. 기존 master 수집 status는 실행 원본으로 보존한다.
3. **남음**: 연구 UI가 새 report_final_v1을 표시하는지 실제 브라우저 점검·연결. 기존 v6/K1 카드와 새 결과를 혼합하지 않는다.
4. **남음**: 정상 공간 요청의 도구 선택, 복합·geometry·nearest 지원, LLM 검토 모순, P0 의미 검사3종을 운영 수정과 분리해 보완. 이후 새 동결 개발 비교와 K5 반복. 이번 K1과 수정 후 결과를 덮어쓰지 않는다.
5. **남음**: 새296개 실제 인간 채점, 최종 시스템 동결과 인간 GOLD 승인 뒤 untouched holdout. 현재 K5·holdout은 미실행이며 holdout 본문을 개발에 사용하지 않음.

운영 소스·배포·전체126 질의의 검증 완료와 이번 연구757 수집 완료는 별개다. 이번 수집 중 운영 소스를 변경하지 않았다.

## 원본·검증 경로

- 실행: `research/marine_geollm_scie/runs/20261105_rq_complete_k1_v2`
- 부모 수집 감사: `outputs/rq_complete_20261105_v2/collection_integrity_actual_v1.json`
- 독립 전수 감사: `outputs/rq_complete_20261105_v2/independent_full_audit_v3/audit.json`
- 14 초기화 감사: `outputs/rq_complete_20261105_v2/initialization_audit_v1/actual14_v1`
- RQ2/4: `legacy18/expanded_report/comparison_KR.md` (run 기준)
- RQ3: `legacy18/rq3_method_report/table11_KR.md`, `new19/machine_report/comparison_KR.md` (run 기준)
- SQL8 독립 검산: `outputs/rq_complete_20261105_v2/rq3_diagnostic_audit/audit.json`
- 새 인간 빈 양식: `outputs/rq_complete_20261105_v2/human_answer_review_296_v1`
- 새 Table9–14 미리보기: `outputs/rq_complete_20261105_v2/paper_report_v1/preview_actual_v1/TABLE9_14_KR.md` (ablation 결과 분석 미연결, 최종본 아님)
- 새 Table9–14 최종 연결본: `research/marine_geollm_scie/runs/20261105_rq_complete_k1_v2/report_final_v1/TABLE9_14_KR.md`
- P09B 별도 실제 보충 감사: `outputs/rq_complete_20261105_v2/p09b_supplement_v1/actual_audit_v1.json`
