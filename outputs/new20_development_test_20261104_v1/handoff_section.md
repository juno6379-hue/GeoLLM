## 2026-11-04 New20 AI 사전검토 기준 실제 개발 테스트 완료 — 오류 보존

- 사용자 승인에 따라 인간승인으로 승격하지 않고 New20 일반19요청+P09B계획오류1을 테스트했다. 운영소스/모델/입력불변, 기존Oracle115파일 SHA불변. 기존18/GOLDv2/홀드아웃 미사용·미변경, 연구K1 PAUSED/126전체미완료 유지.
- outputs/new20_development_test_20261104_v1: 첫 live_v1은8응답후P05A HTTP422로STOPPED 원본보존. 동일운영소스의live_segment2_v1에서나머지11수집. 고유19/물리20(P05A오류재수집)/최종응답13·4226. 두segment를하나의논문frozen run으로표시하지않음. 수집기HTTP422보존만보완했으며원request변경없음. accepted13 shadow모두COMPLETED, 의미정확도아님.
- 정상반경4(P01A/P02A/P04A/P09A) 원천286/실제SQL/ID/거리Oracle일치(3/0/3/3). 선택속성P07A16.5 DB_ONLY+FC/P10A6.3 원ENC+FC 본문연결일치. 선택ID조회는spatialESR아님.
- 발견P0: P05/06/08 6건의spatial_context:null이HTTP422(생략None은허용하는dict=None스키마불일치); P07B미등록inventedDepthAttribute가다른4속성으로치환되며COMPLETED(SemanticDrift/FalseCompletion); P02B Obstruction이의조사이누락/중복_alias_present정의로target=[]·UNSUPPORTED_TARGET. 실제부재확언요청설명부족은별도원인.
- 미완료/조건부: P04B정상nearest는UNSUPPORTED_OPERATOR(반경치환방지/기능미완성). P01B밖/P03부분범위source-only허용정책조건부3건. P10B원문DCEG존재하나runtime연결미완료/PARTIAL명시. 전체20정확도단일합산금지.
- P09실제validator진단: 제안fixture의target오류검출과별도로실제P09A QEC/캡처metadata재생시cleanREADY, target만Wreck변형하면옛승인무효/REQUEST_TARGET_MISMATCH+DATA_COVERAGE_UNVERIFIED차단. 새DB/모델/SQL실행없음, B3/P0논문대조아님.
- 실행관측표시v3배포hash/원천75검증후수집. 부모통합578pass/3fail/1skip의3fail은새미관측receipt기대값누락; 테스트보완47pass. bridge30/UI28과중복합산안함. 실제API정상4건receipt확인, 브라우저렌더링재검증아님.
- [실측보고](../../outputs/new20_development_test_20261104_v1/RESULTS_KR.md), [실행설계](new20_development_test_20261104.md). 다음은입력nullable→미등록속성보존/출력의무→영문조사+부재주장구분의운영수정·회귀·새수집. 기존raw덮지않고원문/정책한계유지. 이번수집도중운영의미결함은수정하지않았으며새push요청없어push하지않음.

