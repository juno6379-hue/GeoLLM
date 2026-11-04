## 2026-11-04 첨부 5.2–5.7절의 New20 RQ별 실측 산출

- 사용자 첨부의표9–14를최신저장raw로대조하고 outputs/new20_rq_results_20261104_v1/논문_RQ1_RQ5_실측결과_KR.md 및metrics.json을작성했다. 새로운모델/API/DB실행·운영수정없음. 기존New20개발원본167파일SHA불변. 기존18점수/GOLDv2/홀드아웃미사용·미변경.
- RQ1 B1/B2 F1·조건별StrictMatch·pairedCI는미측정(해당출력/표현조건동결주석없음). 실제P04연산미지원/P07미등록속성치환/P10FC정상·DCEG부분응답관찰로갱신. 2/4내용일치를일반의미F1로사용하지않음.
- RQ2 실제P09A QEC/캡처metadata기반정상승인1/1·대상변형오류/원인코드검출1/1·FalseReady0/1·FalseBlock0/1. B4/P0/H공통계획비교아님; 전체오차단0%주장금지.
- RQ3 지원반경4건ESR/공간동시성공4/4,CGE4/4,SSFR0/4. 미지원nearest추가사후진단ESR/동시성공4/5,raw공간정답4측정/1미측정=null. 이5분모를새승인GOLD로승격하지않음. CGE는조건부정답률이며gap아님, 동일원천·기준점1군집이므로일반SSFR0%/pairedCI주장금지.
- RQ5 응답지연8건P50/P95=15.95/32.58초; shadow종료까지13건70.58/102.62초; shadow모델기록65.49/98.00초. shadow입력11813+생성3214=15027토큰/13호출. 전체P1토큰·SQL/tool/retry/escalation·EVQSR·provenance완전율은미측정. 입력거부6건분리, 최종응답지연과shadow포함시간혼합금지.
- RQ4복구시도0/비율null, ablation프로파일실행0. 신규8방법비교완료아님. 기존K1 PAUSED/126전체미완료유지. 다음은기존P0입력nullable·미등록속성·조사오류수리후새운영검증과새연구동결. 원격push없음.

