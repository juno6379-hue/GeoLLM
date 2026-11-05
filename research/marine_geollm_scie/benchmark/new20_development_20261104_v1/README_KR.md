# 신규 20 개발 측정계약 v1

기존20 query/request/독립Oracle를 변경하지 않고 측정 주석을 추가한 AI 개발 계약이다. 기존18과 홀드아웃은 별도이며 인간승인·서명·독립 인간 채점 완료는 아니다. 작성자는 앞서 운영 P1응답을 감사했으므로 완전 맹검 작성이라고 주장하지 않는다. 이 계약 생성은 기존 원요청과 독립 Oracle 계약만 사용했고 신규 비교모델 응답은 사용하지 않았다.

- 일반19: `queries.jsonl`; 계획오류P09B는`faults.jsonl`에 분리했다.
- RQ1 GOLD: `gold_atoms.jsonl`에 필수132/선택9 atom. feature/attribute/relation/reference/distance-unit/evidence의 적용 여부를 사례별 명시했다. 요청하지 않은 속성/거리도 없다는 이유로 주석 누락 취급하지 않는다.
- 생성 전용 입력: `inputs/manifest.json`과동폴더queries/protocol. GOLD/예상값은 modelcontext에 전달하지 않는다. source profile·모델·예산·수집코드의 전체 실행 동결은 부모의 별도단계다.
- RQ3: 정상반경4+정상nearest1을 사전 공간분모5로 명시했다. nearest 미지원은 분모에서 숨기지 않는다. 정책조건부3(P01B/P03A/B)는 미확정 분모, polygon미지정6은 입력행동, 속성4는정확ID조회, 부재확언1은행동으로구분한다.
- RQ2: P09B한유형/N1과P09A정상대조. 실제B3계획기반 동일오염·공유review·P0lossless를새로관측해야 한다. AI제안fixture를실제B3로표시하지않는다.
- RQ4: 이패키지에새로운복구episode는0개다. 복구율을0%로만들지않고null유지한다. 별도기존확장복구계약의실제실행은부모가관리한다.
- RQ5: 모델/토큰/tool/SQL/retry/escalation/evidence/provenance를요구하며누락은null이다. 선택ID조회는공간ESR이아니다.

## 별도 RQ1 표현대조 부록16

`appendix_rq1_16`은 Wreck/Obstruction/AnchorageArea/RestrictedArea의 FC정의 질의를각4표현으로구성한새개발부록이다. New20원문/기존18/홀드아웃을대체하지않는다. source XML의각Feature정의와고정smart_dictionary alias를대조했다. 16개×필수4atom=64이며 B1/B2별도32관측을계획한다.

공식어/한국업무어/구어체와 **미등록표현+공식코드앵커 MIXED**를구분한다. 마지막조건은새표현이현재고정alias registry에없는지만검증했으며모델학습미노출을뜻하지않는다. 모호한신조어를단일Feature정답으로강제하지않도록코드앵커를명시했으므로 앵커없는동의어복원능력과같은실험이라고해석할수없다. 4Feature군집의pairedCI는탐색적이며독립표본16개로가정하지않는다.

## 검증과 재현

`test_measurement_contract.py`의10검사가통과했다. 기존grounding_annotation_validation은일반19와부록16의모든source SHA/JSON pointer/정답atom/원문identity를검증했다. 예측없음은NOT_MEASURED이고관측된빈예측[]은실제0점으로구분한다. 미등록속성을valueOfSounding으로바꾼예측은FP1/FN1로검출한다.

생성기는exclusive creation으로기존파일을덮지않는다. 수정필요시새버전을만들어야한다. `manifest.sha256`는GOLD계약과공개입력각각별도다. 예측주석template은새rawSHA·witness를받기전null이며GOLD로채우지않는다.

## 기존 runner 적응 요구

기존 `freeze_v2_benchmark`는18개PILOT ID와고정8파일을검증하고, `eight_method_runner`는18/144 및P1import18을고정한다. 기존18검증을약화하지않는새cohort 분기가필요하다. 일반19기본8방법은152행이며P09Bfault1과부록32는별도다. 연구DB77행finite source의source286공간domain와selectedWreck의exactID권한은분리해야한다. nullable문맥을새polygon으로보충하지않는다.

도구계약의nearest LIMIT1/k부재·touches부재·정확ID속성lookup부재는별도연구코드수리중이다. nativeValidator의새도구미지원은승인으로우회하지않으며방법별기능제약으로보고한다. 소스/모델/스냅샷/예산과새도구interface 동결 후실행한다.
