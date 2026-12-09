# GeoLLM 현재 상태와 다음 작업

## 2026-12-09 통합 대시보드·LiDAR 운영 화면 정리

- 통합 대시보드에 추천 질의 5건을 표시한다. 분석 결과·지도·실행 추적이 같은 SSE 작업 ID를 사용하며, 보조 문서 근거는 최종 결과 수신 후 별도로 조회한다. 국가해양관측망 조위 패널의 스크립트 로드는 주석 처리했다.
- LiDAR 화면은 서버에 마운트된 `Dataset` 경로에서 폴더를 탐색한다. 등록·전처리 영역을 넓히고 반응형으로 조정했다. Google 위성영상은 사용자 브라우저에서 유효한 Maps Tile API 키가 필요하다.
- 대시보드·선택 객체 테스트 27건, LiDAR 관련 테스트 11건, 프런트엔드 빌드 및 새 자산 HTTP 응답을 확인했다. 실제 SSE의 “독도를 찾아줘”는 `COMPLETED` 및 작업 ID·최종 trace 일치를 확인했다. “부산항 침선을 찾아줘” 실서버 점검은 최종 응답 시간 초과로 지도 결과까지 확인하지 못했다. 실제 Google 타일과 현장 LiDAR 렌더링도 데이터·키 연결 후 검증 대상으로 남는다.

## 2026-11-05 생성/검토·선택권위·검증 트랜잭션 보완 및 새 K1 준비 — 최신

- 사용자의 K1 원본 보존/병렬 오류 수정 지시에 따라 기존 `E:/Marine_GeoLLM_ResearchRuns/20261105_priority_v1/k1_v1` 333파일 SHA 불변을 재확인했다. 기존 K5 controller/STOP sentinel은 유지하며 자동 K5 연결은 폐기했다. 원본 P1 18+baseline92는 부분 실행이다.
- 운영 선택 권위 `4329b44`, 연구 생성/검토/public 입력/K5 review gate `2dd1e68`을 분리 커밋했다. 형식과 생성 완료를 분리하며 미완료 B3를 실행하지 않는다. invalid=false/plan=null은 정확한 원계획 참조이고 자동 의미 교정이 아니다.
- 첫 새 후보 `20261105_priority_v2/freeze_v1` 및 `k1_v1` 준비는 보존: 본 K1 미실행, Oracle 객체 비교 결과는 불일치 없으나 6관계 재추출240초 timeout으로 admission 미통과. 별도 native legacy4/6·New19 6/6, 실제 모델 probe 생성8/8·검토5/5 형식 통과. B3의 catalogue.search 오선택 및 B4 false/all-pass 의미 오판은 남아 있으며 성공으로 보정하지 않는다.
- 추가 실제 결함: source 검증 SQL 예외를 삼킨 뒤 shared transaction이 실패 상태로 남아 다음 composite target을 relation 없음으로 오진. 운영 guard/corpus/adapter/진단보존 `e6d449c`, 연구 wrapper `7cbc66f`로 분리 수정했다. 최초 원본 SQL 예외는 유실돼 당시 원인을 QueryCanceled로 단정하지 않는다. [진단·수정](source_verification_transaction_20261105.md), E: `priority_v2/preparation/source_probe_timeout_analysis_KR.md` 참조.
- 최종 연구 전체1065통과/1skip, 운영 담당168 및 전용17통과(중복합산금지). 실제 PostgreSQL4건은22012/57014 후 다음 정상SELECT, 기존INERROR 유지, autocommit 복구 확인. 운영재기동후SSE 선택polygon1/Q4 11정상, 영역누락·범위밖4flagsfalse. 복합Obstruction1완료/Wreck DATA_OUT_OF_SCOPE는PARTIAL로유지. 실제원본 `priority_v2/preparation_v2/operating_api_v3`.
- 최신 실제 run `E:/Marine_GeoLLM_ResearchRuns/20261105_priority_v2/k1_v2`, snapshot `E:/Marine_GeoLLM_ResearchSnapshots/20261105_priority_v2/freeze_v2`. 준비10단계 모두PASS, 두Oracle 객체/거리와실제6관계hash PASS, 새 sourcepin legacy418/New19426에공통helper/새계약 포함 확인. native 두cohort 각각6/6 PASS(원형helper600초/SQL30초 유지), SQL8 별도진단정상2 E=true/S=true·의도적오류6 E=true/S=false. 모델비교성과로집계하지않는다. `preparation_v2/k1_admission.json`의모든증거SHA/old333불변검증후진입했다.
- **현재 실행**: 2026-11-05 15:57 KST 시작, launcher35240/실제supervisor32220/초기child38056. status RUNNING·stage legacy18_graph·current_case PILOT_Q1_01을실제PID/manifest와대조했다. `k1_v2/status.json`, `legacy18/graph/model_graph_manifest.json`, `current_case.json`, 단계log 및 study root `k1_v2.stderr.log` 확인. K5 autostart=false. 실행중 source/GOLD/model/예산변경·추가Ollama/운영API/DBprobe·중복worker금지. 무관UI/feedback보존.
- 다음: 새 전체K1 757관측+SQL8 실제수집/원본gate → 새 원본/세오류군/공유계획·검토/미측정검토 → K5. source/model/GOLD/예산이 바뀌면 새 동결 전체run. 새K1의 hash-bound engineering review 전 K5 준비/실행 모두 거부한다. 통과한준비를새모델정확도나실험완료로표현하지않는다. 새RQ1주석/인간답변채점은원문수집뒤실제자료에연결한다.
- 독립 인간 채점은 신규K1 296+K5 1,480=1,776개 실제 답변 대상으로 유지하며 아직미수령. 홀드아웃본문 열람/개발/실행금지. 기존dirty UI/원문worker/feedback 및 staged harbour receipt 보존. 이번턴push요청없으며자동push하지않음.

## 2026-11-05 14:32 K1 부분 원본 보존·K5 중지 및 생성/검토/공간계약 수정 — 최신

- 최신 사용자 지시: 기존 K1을 보존하고 응답형식·LLM검토판정·공간도구선택 오류를 여러 에이전트로 수정/검증. 새 동결 K1을 확인한 뒤 K5 진행. 아래의 기존 자동 K5 연결 상태는 폐기되었다.
- `E:/Marine_GeoLLM_ResearchRuns/20261105_priority_v1/k1_v1`은 P1 18개+baseline92개 수집 상태로 사용자 요청 중단. 실제 연구worker 명령줄/부모PID 확인 후 해당 자식만 종료, supervisor/자식 종료 확인. `USER_STOP_REQUEST.json` 및 `repair_staging/preservation_v1/preserved_hashes.json`에 원333파일SHA/420동결소스검증/309소스사본 보존. 원본은 실패/미측정을 포함하여 그대로 유지한다.
- 기존 controller는 STOPPED_PRESERVED_NO_AUTO_RESTART, BASE STOP_AFTER_K1과 K1 STOP_AFTER_STAGE 유지, K5 미실행. 실행lock은 실제 연구worker 부재 확인 후 원소유40840의3개만 보존·해제했다.
- [수정·검증 기록](priority_generation_repairs_20261105.md). 세 연구 수정을 병렬 진행했고 실제선택과available geometry_ref를혼동하는 native 계약공백은 별도 운영 수정으로 분리한다. 기존 dirty UI/feedback/원문worker 변경은 보존.
- 다음: 오프라인/교차감사→운영 선택계약 실제API 정상·부정→새원천/코드/profilefreeze→실제모델·SQL 개발probe→새전체K1→원본/세오류군검토gate→K5. 새K1검토 없이 수집완료만으로 K5 자동시작금지. 새 E: 루트 `20261105_priority_v2` 예정. 실제인간1776답변채점·최종holdout은미완료이며holdout본문미사용. 새push요청없음.

## 2026-11-05 새 전체 K1/K5 준비 및 사용자 지정 E: 저장공간 — 최신 진행

- 사용자 승인: 새 원천/코드 freeze → K1 전체 → K5 → 신규K1 296 + K5 1,480 = 1,776답변 실제 인간 채점 → 최종freeze 뒤 holdout. [실행계약](../../research/marine_geollm_scie/protocol/priority_execution_20261105_KR.md) 참조. 새 K1 모델 수집을 UTC 2026-11-05 04:12에 시작했다. K5는 아직 미실행이다.
- 사용자 최신 지정 저장소는 E:/Marine_GeoLLM_ResearchRuns/20261105_priority_v1 및 E:/Marine_GeoLLM_ResearchSnapshots/20261105_priority_v1. E: NTFS/초기 여유1852GiB, host 읽기/쓰기 및 Docker mount 실제 확인. 기존 C:/D: 원본은 이동/삭제하지 않는다. storage_selection.json은 E: preparation에 보존.
- 기존 연구DB 두 개의 6관계 실제 재추출SHA 확인 후 새 clone scie_priority_legacy_v1/scie_priority_new19_v1만 생성. 원본DB 사후6관계도 불변. clone에 원천286 전체75+항만13을 추가한다. 준비 v1의 legacy에 New19-only Wreck518587 한 행도 들어간 문제는 옛부모부재확인 후 새clone에서만 제거하고25357로재추출, 원receipt/CSV보존 및 preparation_metadata_v3.json으로명시했다. New19는90행.
- 새 외부E: 입력은 path/SHA/원문계약 검증 후 단일readonly mount; fault/recovery/RQ3의 기존DB기본접속 누락도 새profile DB명시전달로수정. 원천범위·Oracle·준비gate 추가 교차검증 중이며 새 source/실험 완료로표현하지않는다. 운영코드/서비스는이번연구준비에서수정하지않는다.
- 실제 완료: freeze_v1 legacy25357/New1990의6관계/source pin/고정model digest검증, snapshot-bound Oracle두개PASS, native공간6×2PASS(최근접3/다각형1/복합2/등대3 및범위밖·영역누락4flagsfalse/countnull), 새fault69독립Oracle4/5/4불변·정상공간30실행/확인대기6미실행. SQL8 사전진단은 정상2정답/오류주입6공간오답이며방법성과가아니다.
- **현재실행**: E:/Marine_GeoLLM_ResearchRuns/20261105_priority_v1/k1_v1/status.json, supervisor PID40840/시작자식39204, legacy18_graph부터진행. 소스·계약·입력·모델·예산동결, 추가Ollama/운영API/연구DB호출및중복worker금지. source snapshots E:/Marine_GeoLLM_ResearchSnapshots/20261105_priority_v1/freeze_v1/{legacy,new19}.
- 다음: K1 전체757+SQL8 수집/원본gate → 새주석/검산 → 동일계약K5. 실제인간새답변채점미수령, holdout본문미사용. 새push요청없음.
- 인간 채점 범위 추가 확정: 사용자는 새 K1 296개와 K5 5회 1,480개 모두를 선택했다(총1,776개). E:/Marine_GeoLLM_ResearchRuns/20261105_priority_v1/postprocess/review_scope.json에 기록. AAA·BBB 각각의 최초 판정 및 별도 합의 양식을 준비하며, 의미정확성/필수작업완료/근거지지/근거없는주장없음을 각각 채점한다. K1 라벨을 K5에 복사하지 않는다. 현재 실제 신규 인간 채점은 미수령이며 scope 승인은 답변 채점 완료가 아니다.
- 후속 제어기 E: 외부 continue_after_k1.py는 2026-11-05 KST13:57에 PID37412로 시작, 실제 PID와 WAITING_CURRENT_K1 상태 확인. K1 실제757+SQL8/hash/공유계획gate 후 K5를 시작하고 K5 실제5회gate 후 1,776개 원문/hash 연결 빈 양식을 생성한다. continuation_status.json/human_command_v1.json 및 postprocess/README_KR.md 참조. 제어기15개·생성기43개 별도회귀 통과(모델성과 아님), runtime295개 의존SHA 검증, 최종부모3파일SHA 일치. 생성기1776 결합 사전검사는 메모리합성이며 실제E 입출력은3파일; 실제새1776 바인딩은 아직 미완료다. 이전대규모합성회귀는 중단보존. E:뿐 아니라 D: 읽기·호스트 프로세스 조회도 지연돼 단일 디스크/모델 원인으로 단정하지 않는다. K1 동결소스와 실행원본은 변경하지 않았다. 중단 sentinel은 후속단계진입을 막고 원본을 보존한다. 실제인간라벨/새RQ주석 대기에서 끝나며 holdout을 자동실행하지 않는다.

## 2026-11-05 공간 실행·P0 누락·복구·ablation 수정 및 운영 재검증 — 최신 인계

- 사용자 5개 우선순위에 따라 3개 에이전트와 운영/연구를 분리해 수정했다. [수정·검증 보고](priority_spatial_repairs_20261105.md), [의미 검증](semantic_validator_repairs_20261105.md), [실행 관측 연결](spatial_observation_bridge_audit_20261105.md) 참조. 기존 K1 v2/GOLD 1,675파일 SHA 불변, holdout 본문 미열람·미사용. 이전 결과를 수정 후 성능으로 바꾸지 않았다.
- 운영 신규 공간 계약은 nearest/선택 다각형 covers·within·intersects·touches/대상별 복합검색을 실제 PostGIS로 실행한다. 항만 원천 다각형은 ID·버전 후보 선택 후 서버 재조회하며 대표점/법적 항계로 자동대체하지 않는다. 등록 원천 286의 항만구역13개 원ENC독립대조 완료. 등대는 명시 선택한 부산청 CSV314행 identity/좌표 대조, 사용 중 이름끝등대49개 source-bound 최근접만 지원; S101등화와 시설통합·실세계전체완전성 아님.
- 실제 API api_v4: polygon Obstruction1, 항계 후보45→선택재개 정박지1(ID923247), 정상 Obstruction3km3, AnchorageArea+RestrictedArea2km 각2/0 및 비교완료. api_v5: 최근접 Obstruction3, 선택CSV등대3, Q4 11 및 실제SQL/ID/원천연결, missing area/범위밖 네flagsfalse·countnull, 혼합범위부분성공PARTIAL. 독립SQL/CSV거리·ID대조 PASS. 원천/유형미확정이나 미지원복합작업을 성공으로표시하지않는다.
- 추가결함: YAML allowed_layers 들여쓰기로 정상반경 TEMPLATE_MISMATCH 발생→수정/실제3건회귀. 새sequence를단일QEC로읽던OBSERVATION_MISMATCH 및출력의무오판→signed child/SQL/원천/ID검사. Q4도원문/native실행관측누락수정. 항계후보응답 약46.7MB→0.45MB 참조형; 초기재개timeout원본보존후최종성공. 별도graph32.47초 cold KG/hash스택확인이나 앞선timeout단일원인으로단정금지.
- P0 native69재검산: 오류33/33 binary+target-code, 정상30오차단0, 확인요청6별도. 누락9(속성/근거/모호성각3)검출. 새모델비교아님. ID일치가자유자연어주장전체지지증명은아님. B3계획의공간도구누락whole-plan차단; P0무손실원칙유지.
- H 복구 admission은원질의/초기계획/신뢰된문맥만으로대상·geometry·CRS·거리·연산·원천·속성·근거변경검사. 옛H7제안에서6의미이탈거절·1동등단위허용(사후진단). B4 review-only/P0무복구유지. 일반운영P1복구루프/변경복합자동복구완성아님.
- Ablation v2는Validator제거와FC binding제거coupling분리, Full/제거양쪽hook도달·source·계측검사. 기존QEC도달 legacy0/18/New2/19 그대로공개, 미도달을효과측정완료로처리금지.
- 검증: 최종운영232pass, UI12pass+radiusfixture, 전체연구878pass/1Windows POSIX skip(서로중복합산금지). 원본/진단/API/Oracle/로그 outputs/priority_repairs_20261105_v1. 실제서비스최종소스재시작완료. 운영bb48af1/연구5031ea7로로컬커밋, 새push요청없으므로미푸시. 기존무관UI/feedback/원문worker수정및다른staged항목보존.
- **다음 실행 순서/P0**: 신규 source 계약과 연구DB 실제identity를먼저맞춘새snapshot→새K1전체8방법/오류/복구/ablation→fresh판독→K5. 옛연구DB가새항만구역/등대원천과동일하다고가정금지. 신규296인간채점은빈양식이있으나실제기록미수령; 인간점수/미사용holdout완료를만들지않는다. 최종freeze+인간GOLD승인후holdout최초평가. 현재일반제외/조건부/대상별다른술어복합, 등대시설통합, 전국원천범위, 자유문장근거함의는미완료.

## 2026-11-05 K1 v2 최종 Table9–14 연결 완료 — 최신 인계

- 최신 final: `research/marine_geollm_scie/runs/20261105_rq_complete_k1_v2/report_final_v1/TABLE9_14_KR.md`, manifest `ROOT_BOUND_ACTUAL_REPORT`, pending=[]/scientific_completion=false. 757+SQL8 수집, fresh RQ1 106, 일반296·ablation222 AI원문판정,14초기화검산 완료. 원 master/status는 수집원본으로보존하여 COLLECTED_PENDING...가남지만 보고상태는 별도final manifest로확인한다.
- ablation 최종 출력중24행 spatial_gold=null 반복 TypeError는 frozen graph_score가아닌 outputs전용 evidence_checks의결함. 원 ai222_v2/코드보존후 명시None만처리, ai222_v3 gate=true,198정상점수/원분모불변·24공간미측정null유지,독립45pass/1skip(부분검사합산금지). 실행·GOLD·운영소스변경없음.
- 새296 AI판정활성: legacy labels_actual144_ai_v3(16dc6a85…), New19 labels_actual152_v2(bbde1ce0…)/envelope_v1. P1필수완료10/18·8/19, 의미11T4F3null·10T6F3null. AI사후진단이며인간정확도아님. ablation활성reviews_COMPLETE_v3(aff8dc9e…)/ai222_v3. parent는 changed_profile_docket_v3의24변경본문을검토했고 전체raw/소스/hook검산은별도agent감사다.
- P09B별도보충6은2모델호출·정상P0허용/오류차단·LLM검토모순으로복구시도0/null, 실제B3전제실패와분리. 주757에합산금지. 새로운 인간296빈양식생성완료지만채점미완료. K5/최종holdout미실행; holdout본문금지유지.
- 사용자질문에따라 B0/B1/B2실제9답변 비교를 [별도정리](b0_b1_b2_actual_answers_20261105.md). B1은FC별칭기반문서/속성검색이며전체Dataset벡터RAG아님; B2는KG별도근거,누적B1+KG아님. 공간도구는세방법모두비활성. '부산항2km침선' 문장은현재K1에없어실제결과로만들지않았다.
- 다음: [현재측정·오류보고](rq_complete_k1_v2_status_20261105.md)의운영의미/계획/범위P0수리→새동결비교·K5. 새연구UI연결/브라우저검증은이번에하지않았으므로남겨둔다. 기존dirtyUI/feedback/운영작업보존. 이번원본·옛GOLD/홀드아웃불변. 관련소스/테스트/문서커밋후새명시요청없어push하지않는다.

## 2026-11-05 K1 v2 수집757+SQL8 완료·RQ1 새106 주석 측정 완료 — 최신 인계

- master `20261105_rq_complete_k1_v2`는 KST09:05에 10단계 exit0/`COLLECTED_PENDING_RAW_ANNOTATION_AND_REPORT`로 종료했다. 기존144·신규152·부록32·확장207·ablation222=757, 별도SQL8. 부모/연구 worker 종료 확인. 아래의 '실행 중' 기록보다 이 상태가 우선이다. master 과학적 완료/최종보고 완료는 아니다.
- 부모 collection_integrity_actual_v1과 독립 independent_full_audit_v3 검사 PASS: raw/공유계획/검토/P0무손실/모델/6관계/source pins. 14개 graph 초기화 실제감사도 완료. 별도 감사 기대값은 legacy만 실행 전 봉인, New19·부록·ablation은 실행 후 캡처임을 공개한다.
- 새 RQ1 106개 원문 AI주석·574atoms/686witness 독립 교차검토 PASS. 기존18 B1/B2 F1 37.31/35.43%, 신규19 46.34/50.42%, 부록16 20.13/28.97%; Strict 모두0. 앞 두 CI는0포함, 부록은4군집/K1 제한. New19는 owner=null 부정문 속성명3개 정정한 reviews_COMPLETE_v2/measurement_v2 사용, 이전본 보존. legacy frozen finalize 완료 `DEVELOPMENT_K1_MEASUREMENT_COMPLETE`; 새 인간 정확도는 아니다.
- RQ2 P0 24/33 및 target-code24/33, 정상대조 FalseBlock0/30(고유0/9). 누락은 evidence_mismatch/semantic_ambiguity/wrong_valid_attribute 각각3. B4 TP1/FN12/unknown20, H25/3/5: 전체율null 유지. 확장69 review 중41실패는 verdict 모순/선언 없는 계획변경이며 단일 JSON오류로 설명하지 않는다.
- P1 RQ3 기존 공간3/5·신규4/5 joint성공. 기존Q4 세표현 각11개. SQL8진단은8실행/2정답/6주입 silent실패이며 방법별성과와분리. RQ4 B4/H 적격24·시도7·joint0, 실행복구6/7·3/7이나 의미보존각1/7. 세부 [현재 상태·오류 보고](rq_complete_k1_v2_status_20261105.md).
- 새296개 답변 원본전체/AAA·BBB·합의 빈양식을 `outputs/rq_complete_20261105_v2/human_answer_review_296_v1`에 생성. 실제P1 method timeout접미사 누락은 후처리 생성기만 수정하고16회귀검증, 인간채점완료로승격금지. 기존인간144라벨재사용금지.
- 현재 후처리: coverage_reason=legacy144, harbour_source_guide=new152, selected_object=ablation222의 새원문 AI사후판정. root는 실제 P09B 전제검산·별도6행보충·보고연결. 실제B3 P09A는catalogue.search여서 P09B정식전제미충족, proposed-plan진단과분리. 보충run `outputs/rq_complete_20261105_v2/p09b_supplement_v1/actual_v1`은2실제모델호출/6행/exit0 및actual_audit_v1 PASS. P0정상허용·오류차단/목표코드확인, LLM검토모순으로복구시도0·복구율null. 주757에합산하지않음. `paper_report_v1/preview_actual_v1/TABLE9_14_KR.md`에새RQ1–RQ5연결했으나ablation후처리는아직PENDING.
- 다음: 보충6검증→296/222 새주석·교차검증→최종Table9–14/report_final_v1→INDEX/인계/UI구분갱신·관련커밋. K5/새답변인간채점/최종holdout미완료, holdout본문사용금지. 이번연구수집중운영소스미변경/운영126완료주장금지. 새push승인없음.

## 2026-11-05 새 RQ 전체 Development K1 v2 실행 중 — 최우선 인계

- 실제 새 master `research/marine_geollm_scie/runs/20261105_rq_complete_k1_v2`를 UTC 2026-11-04 16:55:49에 시작했다. 부모 PID20840/session5573, legacy 실제 supervisor PID40464다. 현재 단계는 status/PID와 `outputs/rq_complete_20261105_v2/monitor.py`로 재확인한다. 목표757관측+별도SQL8이며 아직 완료가 아니다.
- v1의625/757 중단 원본1492파일 hash 불변을 재확인했다. lock26996은 실제 연구 프로세스/worker/proxy 부재와 stopped 상태 확인 후 동일 바이트로 보존·해제했다(`outputs/rq_complete_20261105_v2/previous_master_lock.json`, `lock_release_receipt.json`). v1 관측과 주석을 v2에 재사용하지 않는다.
- 원인과 수정은 구분한다. Data Discovery의 readonly 상태파일 쓰기는 연구용 파생2파일 격리와 원KG touch 명시적 no-op으로 수정했다. subprocess 결과·예외 생성자 오탐을 수정한 뒤에도 실제 SDK OS metadata의 uname-p 호출이 남았다. probe_v3의 실제 스택은 OpenAI 호환 SDK get_platform을 확인했다. 이를 원함수/원값 그대로 문항 전 초기화하고 비용·프로세스·이미지·의존성 SHA를 별도 기록했다. 질의 중 subprocess 재발은 계속 unknown/gate FAIL이다.
- 전체 연구823 pass/1 skip(개별 회귀와 중복합산 금지), network-none Linux cold1/warm0·부정8·질의 내 재발 unknown 검증 통과. 마지막 actual18 `rq_repair_native_probe_20261105_v4`는 frozen ablation gate 및 독립 source/snapshot6관계·390소스/model/image/metadata 검사 PASS, Q4 각11 ID·거리 원CSV 검산, missing-area4false/SQL0도 확인했다. 앞선 probe_v2/v3 FAIL과 원본은 보존한다. 이 진단18을757에 합산하지 않는다.
- 새 snapshot 저장소는 `C:/Marine_GeoLLM_ResearchSnapshots/20261105_rq_complete_v2/{legacy_v2,new19_v2}`. D FAT32 공간 제약 때문에 C를 사용하며 실제 Docker leaf mount를 검증했다. 측정 JSON 계약 SHA `9bfd9a68dd847c41ad8380c270ef59fe8e5e66d785dd46c827c18966a9609b7d`, GOLD/입력/모델/예산은 유지한다. 실행 중 frozen source 수정·추가 모델/API/DB 호출·중복 worker 금지, 홀드아웃 본문 사용 금지.
- 후처리 준비는 `outputs/rq_complete_20261105_v2`: fresh RQ1 review, Table9–14 builder(PENDING), human296 빈양식 생성기(PENDING), root completion 및 별도 identity 감사다. 모델 결과 생성 후 새 raw 직접 주석·교차검토를 해야 한다. 새 인간 채점은 실제 기록이 없으므로 완료로 만들지 않는다. 최종757/222/14초기화 gate→새 주석/보고→INDEX/인계/관련커밋까지 계속하며, 새 push는 승인되지 않았다.

## 2026-11-05 미측정·미실행 연구 재개 — v1 중단 보존, 새 실행 전 수정 진단

- **최신 수정 진단**: probe_v2 18문항 실제 실행 완료/OSError0. Q4 3문항 각11객체의 ID·이름·거리를 원CSV에서 독립 검산했고, 영역누락은 4flags=false/공간SQL0이다. 다만 Q2_02에서 실제 Popen/fork_exec가 관측되어 frozen ablation 완료 gate는 FAIL 유지. 원본28파일 SHA는 outputs/rq_complete_failure_20261105_v1/probe_v2_preserved_hashes.json. LangChain/LangSmith metadata의 uname-p 호출을 network-none Linux에서 각각 재현했으나 실제 문항 caller로 아직 확정하지 않았다. 상위 stack만 추가한 probe_v3/session99445가 실행 중이며 동결 소스 수정 금지. 정식 master v2는 아직 시작하지 않았다.

- **이하 진행 기록보다 우선 — 실제 중단 확인**: master v1은 without_native_validator의 PILOT_Q2_02가 GRAPH_ERROR/OSError 및 incomplete instrumentation으로 남아 ablation 완료 gate에서 `STOPPED_PRESERVED_REQUIRES_REVIEW`/exit1로 중단됐다. 실제 연구 worker/proxy PID 부재 확인, lock은 보존했다. 수집625/계획757 + 별도SQL8이며 남은132는 미실행이다. 전체1492파일 hash는 `outputs/rq_complete_failure_20261105_v1/preserved_run_hashes.json`에 보존했다. final 보고/757 완료로 승격 금지. 문제 행 제외·gate 완화 금지.
- OSError의 정확한 메시지는 원 raw에 type만 있어, 별도 에이전트가 data_discovery의 읽기전용 연구 filesystem 쓰기 경로와 관측기의 SUBPROCESS 표시를 **서로 다른 원인 후보**로 재현 중이다. 아직 실제 외부 공간실행 또는 원본문체 누출을 확인한 것은 아니다. 추가로 Validator 제거가 FC 특수 binding 생성까지 함께 제거하는 coupling을 오프라인 AST·actual raw로 확인했으며 순수 검증판정 효과로 해석하지 않는다. 원인 재현/격리 경로 수정/회귀 후 새 동결 실행을 준비하고 원 v1을 재사용하지 않는다.

- **자정 이후 최신 인계**: master `20261104_rq_complete_k1_v1` PID26996/session36522는 `ablation_legacy18` 실행 중이다. 기존18 비교144·확장오류207·SQL진단8, 신규19 비교152, 표현부록32는 수집과 원문 검증/주석/측정을 마쳤다. 실제 ablation은 첫3설정54건 검증 완료, QEC 계약 의미 제거 설정 수집 중이다. 전체757 완료로 표시하지 않는다. 최신 실제값은 `outputs/rq_complete_20261104_v1/monitor_v2.py`로 확인한다.
- 신규19 RQ1 B1/B2 F1 47.15%/50.21%, 부록16 20.38%/26.76%이며 두 차이 CI는0을 포함한다. 원문AI주석38/32와 독립AI교차감사 완료. `surface_sensitivity_v1`은 별도 사후 표현 정규화 결과이며 원 primary/GOLD를 변경하지 않았다. 신규296답안의 의미·필수과업·근거·무근거주장 AI검토도 완료했고, 인간검수 최종 빈 양식은 `human_answer_review_296_v2`(888개 빈 판정행)다. v1의17개 P1출력필드 누락은 보존 후 수정했으며 인간채점 완료는 아니다.
- 신규19 P1 공간 실행+객체정답은4/5, 최근접 P04B는 미지원이다. 영역누락6건이 문헌답변 완료로 흐르는 오류, 실제속성/FC 연결 누락, source-bound/전체영역 정책 차이의 조건부24행을 별도 분석했다. New19 P08B의 실제 실패는 dwithin0/영역없음 계획을 LLM이 정상 판정한 의미오류이며, 잠재 touches schema 불일치를 그 실제 실패 원인으로 단정하지 않는다.
- ablation 새raw의 AI판정은 `ablation_outcome_ai_review_v1`, 독립교차검토는 `ablation_independent_audit_v1`, 실제 hook/소스 감사는 `ablation_actual_audit_v1`이다. 첫54건의 실제 scorer.validate_label 통합검증 PASS. 근거 배열 locator·행해시 줄바꿈 포함 오류는 output helper/export만 수정하고 이전본/원raw를 보존했다. submitted-plan 적격성, 정상 query 가용성, 하위도구 Ready, 전체과업 Ready를 분리한다. 온톨로지 보강 제거는17/18 경계 도달, bounded KG 제거는3/18만 도달하여 전체 모듈 효과로 일반화하지 않는다.
- Table9–14 `paper_report_v1/preview_v19`는 실제 주 비교·RQ1·RQ2/4·RQ3/5와 독립 감사를 연결했지만 **최종본은 아직 아니다**. 최종 경로는 master run의 `report_final_v1`이다. ablation222·14 graph 초기화 비용·757+8 완료 gate·P09B 별도 보충6 검증 후 생성한다. P09B의 실제 B3 계획은 catalogue.search여서 정식 공간복구 전제가 미충족이며 proposed-plan 진단으로 대체했다고 주장하지 않는다.
- 현재도 frozen source/GOLD/입력/모델/예산 변경, 중복 worker, 추가 모델·운영 API·DB 호출 금지다. 연구 후처리는 outputs 아래에서만 수행한다. 홀드아웃 본문은 사용하지 않았다(이전 manifest-byte SHA접근1건은 공개한 incident 기록 참조). 다음: 실제 ablation 종료→222 새판정/독립검산→master PID/lock 종료 확인→P09B v3 별도진단→최종보고/INDEX/UI 범위분리/관련커밋. 새 push는 승인되지 않았다.

- **22시대 추가 갱신(진행 중)**: master PID26996/session36522의 New19 graph19는 완료, New19 8방법 비교는 진행 중이다(직전 확인77/152; 실제값은 status/monitor 재확인). 새 B1/B2 원문 주석·독립 AI 교차검토는24/38까지 완료했다. 표현부록32·ablation222 및 P09B 실제 보충 호출은 아직 미완료이며 전체757 완료로 표시하지 않는다.
- 새 raw에서 P04B의 최근접 개수3→3m 반경 변환, Wreck518587→Obstruction 오연결, 공간SQL 없이 발견/실세계부재 주장, 영역누락6건 P1의 문헌검색 완료 오표시를 확인했다. P1의 QEC는 문헌 scope에 reference/relation=null·unresolved=[]였고, node별 before/after가 없어 최초 소실 함수까지 확정하지 않았다. `outputs/rq_complete_20261104_v1/VERIFIED_FAILURES_KR.md`와 `new19_outcome_ai_review_v1` 진단 참조. 동결 소스는 수정하지 않았다.
- New19 P02B의 B4/H는 JSON/스키마 자체가 아니라 오류없음 판정 뒤 선언없는 계획 변경을 한 `REVIEW_UNDECLARED_PLAN_CHANGE` 실패다. 별도로 생성 schema는 top-level touches를 허용하나 검토 schema에는 없는 계약 차이가 확인됐다. tool arguments는 generic이므로 실제 술어 변경이 필연이라고 단정하지 않으며 P08B raw 영향 확인을 대기한다. 이 제약을 모델능력만의 문제로 해석하지 않는다.
- P09B 보조helper v2는 디렉터리 identity와 파일SHA를 혼동해 **실제 호출 전 offline bind에서 실패**했다. 원 v2를 보존하고 `p09b_supplement_v3`에만 수정·33 offline 회귀·실제profile offline binding을 완료했다. prepared_v3 manifest SHA `5f1ddace391d37008ba84cbcb48de157c93fbfc04d204cdf5ab5d11f700773f8`, binding SHA `62e1aea4024fa741f255efa3a21e56447488d15d0d1ecc341fde89768545f546`. master 전체 모델작업 종료 및 실제 PID/lock 확인 뒤 root만 실행한다. 보충6행은 master757과 별도다.
- RQ4의 비점2행은 동일 Polygon1153266의 반복 반환이었다. `recovery_polygon_distance_v1`과 독립 `recovery_polygon_crossreview_v1`에서 WGS84 경계 세분/포함 판정 및 별도 방위각 감김 검산을 통해 기준점이 내부(경계 여유5.671m)이므로 영역 거리0임을 확인했다. 원 ENC/EWKB 동일성은 여전히 별도 미검증이며 기존 RQ4 점수는 변경하지 않았다.
- `paper_report_v1/preview_v7` 계열은 실제 Table9–14와 AI 사후보조표를 연결하는 **미리보기**다. 최종757·SQL8 및 새 주석/ablation 완료 gate 이후에만 final을 생성한다. 신규296답변의 빈 인간검수 양식 생성기 `prepare_new_answer_human_review.py`는 기존144 raw 검증/신규 미완료 거부를 확인했고, 실제296 완성 뒤 생성한다. 기존 인간라벨 재사용·AI판정 인간완료 승격 금지.

- **21시대 갱신**: 동일 master PID26996가 `new19_graph`에 진입했다. legacy18은 144+207+SQL8·새RQ1주석36의 gate를 재검산하고 `legacy18/report_final_v1/comparison_KR.md`로 FINALIZED했다(종료 UTC 11:57:07). 전체 master757 관측은 아직 미완료다. 새 snapshot `outputs/scie_rq_complete_20261104_new20_v1` 및 New19/부록 profiles 생성 완료, 새 실행 소스 변경 금지.
- expanded207 독립 실제 감사 PASS: P0 오류33 중24 및 목표코드24 검출, 정상30 paired/9 unique 오차단0. 놓친9개는 evidence_mismatch·semantic_ambiguity·wrong_valid_attribute 각각3개. B4 입증 이진1/33(판정13/unknown20), H25/33(판정28/unknown5); B4/H의 strict 전체율 null은 보존한다. H raw 하위검출코드가 있는15행도 상위 union은null인 관측성 한계가 있어 별도 positive-only 감사를 분리했다. `expanded_fault_audit_v1/actual207_v1/REVIEW_KR.md` 참조.
- 실제 RQ4 B4/H 각각 eligible24·시도7·미시도17·joint성공0. 실행성공은6/7·3/7이나 의미보존1/7, 의미이탈6/7이다. 별도 파일감사에서 Oracle 소속 반환34행 GeoJSON/SQL거리 일치, 추가1객체 불일치, Point32행 독립거리 일치; 원ENC/EWKB 및 비점2행 독립거리 검증 완료로 확대하지 않는다.
- 전체144 AI 결과검토의 최종 사용본은 `legacy_outcome_ai_review_v1/subject_correction_v2/judgments_all144.json` (SHA `133aa365a1c88238ea269acf4dacc5896917a867bf41cb03ef8523db4cf2dad3`)이다. Q1_02 P0의 하위 catalogue 도구 Ready를 전체계획 승인으로 오인한1행만null로 정정했고 기존v1/공간40/다른143행은 보존했다. 부모 재계산은 `legacy_rq5_ai_diagnostic_v2`다. P1 필수과업10/18은 AI 사후판정이며 인간 정확도가 아니다.
- ablation 후처리 분류계약/29 offline tests, P09B 별도 proposed-plan 보충v2/27 offline tests 준비 완료. 둘 다 outputs 하위 별도 계약으로 보존하며 원 master757에 보충6행을 몰래 합산하지 않는다. P09B실제B3 전제가 충족되지 않으면 그 비교는 미수행으로 남기고 보충진단으로 대체하지 않는다. 보충실행은 master가 모든 모델작업을 끝낸 후 root가 수행한다.

- **19:42 KST 갱신**: 같은 master PID26996의 legacy18 비교144/144 완료·공유계획/검토/raw hash gate 통과. 현재 expanded_faults 진행 중(15/207). New19/표현부록/ablation은 아직 실행 대기이며 전체757 완료가 아니다. 기존144의 SHA는 `58cd203eb4d241ea9c880b063c8ad6632f0118d245293791a727154fe74f3e22`다.
- RQ1 원문주석36/177원자/304witness와 별도AI 교차검토 완료. `legacy_rq1_review_v1/reviews_COMPLETE_v1.jsonl` SHA `b15306436d6aaaa711aaeff007a819562e813520ff4561826205873921480a1f`. 동결 v2 실측 B1 F1 37.31%, B2 35.57%, 차이 −1.74%p, paired CI [−12.51,+13.64]%p. 형식실패12개 포함, Strict Match 양쪽0/18은 전체 자연어 정확도0%가 아니다. frozen lexical/alias 누락은 별도 posthoc sensitivity로 분리하며 primary 변경 금지.
- 공간5×8 AI 결과검토40 완료(`legacy_outcome_ai_review_v1/judgments.json`), 나머지104는 추가 검토 중이다. 고정 평가기의 EVQSR null과 별도3값 conjunction 민감도(P1 3/5, 나머지0/5)를 혼합하지 않는다. 기계 ESR·joint는 P1 3/5이며 이는 독도 동일질의군의 세 표현으로 독립된3공간문제가 아니다. legacy 전체 finalizer는 expanded207 종료 및 master의 다음 단계 진입을 확인한 뒤 실행한다.

- **실행 시작 후 현황(19:05 KST)**: `research/marine_geollm_scie/runs/20261104_rq_complete_k1_v1`, master PID26996, legacy supervisor PID7404, 호출 session36522. 실제6관계+384소스 동결/SQL진단8/P1 graph18 완료, baseline 비교 수집 중(66/144). 모니터 `outputs/rq_complete_20261104_v1/monitor.py`. 수정 금지 대상은 이미 동결되었고 후속 에이전트는 새 raw의 AI 주석·독립 읽기검토만 수행한다. root는 전체757관측+SQL8 수집·검증·최종보고까지 현 turn에서 관리한다. 새 run/worker 중복 실행 금지.
- 부모 전체회귀 751pass/1fail은 새 보고단계 추가에 따른 mock 기대값 차이였고 동일3개 targeted 재검사 통과. 연구 source 변경 없이 실제 실행을 시작했다. actualSQL8은 모두 실행성공, 정상2/공간오답6으로 독립 CSV/GIS 재검산됐다. CGE=.25(성공조건부 정확도), SSFR=.75, gap=.75; 방법별 성능과 다르다. P1은 기계8/18, Q4 ID11×3·거리일치/실제SQL3/5; 모든 문제 해결이 아니다.
- 새 주석 출력: `outputs/rq_complete_20261104_v1/legacy_rq1_review_v1`(B1/B2 v2 원문주석), `outputs/legacy_rq1_crossreview_v1`(독립AI 교차검토), `outputs/rq_complete_20261104_v1/legacy_outcome_ai_review_v1`(5공간×8방법 AI 결과검토; 사람 아님). query 실행가능성과 submitted plan 적격성을 분리하여 bad-plan의 올바른 거절을 Validator False Block으로 오채점하지 않는다. 원문에 없는 GOLD를 prediction에 채우지 않는다.
- 감사 접근 이탈 기록: 독립 감사 중 홀드아웃 **manifest 바이트 SHA만** 계산한 일이 있어 `outputs/rq_complete_20261104_v1/legacy_p1_audit/holdout_manifest_hash_access_incident.json`에 공개했다. 문항/GOLD 본문 열람·생성/채점 사용·수정은 없었으며 이후 명시된 legacy 경로만 사용한다. `holdout_used=false`와 메타데이터 해시 접근을 구분한다.

- 사용자 최신 지시 `미측정 및 미실행된 것을 다 수행해라`에 따라 새 연구 실행을 준비 중이다. 예전 K1 중단 원본을 이어 쓰거나 완료로 바꾸지 않는다. 기존 GOLD v2·New20 Oracle 원본·홀드아웃을 보존하며 홀드아웃 본문은 열람하지 않는다.
- 운영 오류 수정 4파일: null 공간 문맥 HTTP422, 미등록 속성의 다른 값 대체, Obstruction 한글 조사 인식·중복 helper, 실세계 부재 단정 제한. 운영 실제 7건을 새로 수집했고 3km 3객체/1km 0객체 실제SQL, 선택 Wreck16.5/Obstruction6.3·FC 연결, 미등록속성 PARTIAL 미대체를 확인했다. `outputs/rq_complete_20261104_v1/operations/LIVE_REVIEW_KR.md` 참조. P05A는 HTTP422만 해결됐고 다각형 누락을 위치 미확정으로 설명하는 라우팅·계측 오류가 남는다. 모든 의미가 정상이라고 선언하지 않는다.
- 연구 원천은 별도 DB `scie_new20_v1`에 원천286 Obstruction75+원DataCoverage1+선택조회 전용 Wreck518587 한 행을 적재했다. 기존 연구 DB/운영 DB는 변경하지 않았다. 원천 계보1행을 별도 적재하여 원 ENC/hash/DataCoverage와 native verifier의75행 대조 VERIFIED를 실제 확인했다. 선택 Wreck는 공간coverage로 승격하지 않는다.
- 연구 전용 지원: finite 원천·DB identity·전체입력 일치, nearest k/touches/정확ID 속성도구, 신규 RQ1 표현16/주석계약, 6개 실제 graph ablation 구현·교차검증 중. 운영 실행지원과 연구 tool 능력을 구분한다. 부모 master `supervise_rq_complete.py`, 계약 `protocol/rq_complete_execution_20261104_v1.json`은 기존18×8=144, 신규19×8=152, RQ1 부록16×2=32, 통제오류/복구207, ablation6×(18+19)=222, SQL진단8을 예정한다. 모델관측757과 SQL8은 예정수이며 아직 수집 완료 아님.
- 이전 PID9832/연구 자식/worker/proxy 부재 확인 후 옛 lock을 보존·해제했다(`lock_release_audit.json`, `paused_lock_preserved.json`). 별도 새 run만 사용한다. 모형1.5b/bge-m3 기존digest 일치. 실행 중 동결소스 변경·중복실행·추가 운영 모델질의 금지. K5·독립 인간 새 답변 채점·최종 holdout은 완료로 표기하지 않는다. 새 push 요청 없음.


## 2026-11-04 첨부 5.2–5.7절의 New20 RQ별 실측 산출

- 사용자 첨부의표9–14를최신저장raw로대조하고 outputs/new20_rq_results_20261104_v1/논문_RQ1_RQ5_실측결과_KR.md 및metrics.json을작성했다. 새로운모델/API/DB실행·운영수정없음. 기존New20개발원본167파일SHA불변. 기존18점수/GOLDv2/홀드아웃미사용·미변경.
- RQ1 B1/B2 F1·조건별StrictMatch·pairedCI는미측정(해당출력/표현조건동결주석없음). 실제P04연산미지원/P07미등록속성치환/P10FC정상·DCEG부분응답관찰로갱신. 2/4내용일치를일반의미F1로사용하지않음.
- RQ2 실제P09A QEC/캡처metadata기반정상승인1/1·대상변형오류/원인코드검출1/1·FalseReady0/1·FalseBlock0/1. B4/P0/H공통계획비교아님; 전체오차단0%주장금지.
- RQ3 지원반경4건ESR/공간동시성공4/4,CGE4/4,SSFR0/4. 미지원nearest추가사후진단ESR/동시성공4/5,raw공간정답4측정/1미측정=null. 이5분모를새승인GOLD로승격하지않음. CGE는조건부정답률이며gap아님, 동일원천·기준점1군집이므로일반SSFR0%/pairedCI주장금지.
- RQ5 응답지연8건P50/P95=15.95/32.58초; shadow종료까지13건70.58/102.62초; shadow모델기록65.49/98.00초. shadow입력11813+생성3214=15027토큰/13호출. 전체P1토큰·SQL/tool/retry/escalation·EVQSR·provenance완전율은미측정. 입력거부6건분리, 최종응답지연과shadow포함시간혼합금지.
- RQ4복구시도0/비율null, ablation프로파일실행0. 신규8방법비교완료아님. 기존K1 PAUSED/126전체미완료유지. 다음은기존P0입력nullable·미등록속성·조사오류수리후새운영검증과새연구동결. 원격push없음.


## 2026-11-04 New20 AI 사전검토 기준 실제 개발 테스트 완료 — 오류 보존

- 사용자 승인에 따라 인간승인으로 승격하지 않고 New20 일반19요청+P09B계획오류1을 테스트했다. 운영소스/모델/입력불변, 기존Oracle115파일 SHA불변. 기존18/GOLDv2/홀드아웃 미사용·미변경, 연구K1 PAUSED/126전체미완료 유지.
- outputs/new20_development_test_20261104_v1: 첫 live_v1은8응답후P05A HTTP422로STOPPED 원본보존. 동일운영소스의live_segment2_v1에서나머지11수집. 고유19/물리20(P05A오류재수집)/최종응답13·4226. 두segment를하나의논문frozen run으로표시하지않음. 수집기HTTP422보존만보완했으며원request변경없음. accepted13 shadow모두COMPLETED, 의미정확도아님.
- 정상반경4(P01A/P02A/P04A/P09A) 원천286/실제SQL/ID/거리Oracle일치(3/0/3/3). 선택속성P07A16.5 DB_ONLY+FC/P10A6.3 원ENC+FC 본문연결일치. 선택ID조회는spatialESR아님.
- 발견P0: P05/06/08 6건의spatial_context:null이HTTP422(생략None은허용하는dict=None스키마불일치); P07B미등록inventedDepthAttribute가다른4속성으로치환되며COMPLETED(SemanticDrift/FalseCompletion); P02B Obstruction이의조사이누락/중복_alias_present정의로target=[]·UNSUPPORTED_TARGET. 실제부재확언요청설명부족은별도원인.
- 미완료/조건부: P04B정상nearest는UNSUPPORTED_OPERATOR(반경치환방지/기능미완성). P01B밖/P03부분범위source-only허용정책조건부3건. P10B원문DCEG존재하나runtime연결미완료/PARTIAL명시. 전체20정확도단일합산금지.
- P09실제validator진단: 제안fixture의target오류검출과별도로실제P09A QEC/캡처metadata재생시cleanREADY, target만Wreck변형하면옛승인무효/REQUEST_TARGET_MISMATCH+DATA_COVERAGE_UNVERIFIED차단. 새DB/모델/SQL실행없음, B3/P0논문대조아님.
- 실행관측표시v3배포hash/원천75검증후수집. 부모통합578pass/3fail/1skip의3fail은새미관측receipt기대값누락; 테스트보완47pass. bridge30/UI28과중복합산안함. 실제API정상4건receipt확인, 브라우저렌더링재검증아님.
- [실측보고](../../outputs/new20_development_test_20261104_v1/RESULTS_KR.md), [실행설계](new20_development_test_20261104.md). 다음은입력nullable→미등록속성보존/출력의무→영문조사+부재주장구분의운영수정·회귀·새수집. 기존raw덮지않고원문/정책한계유지. 이번수집도중운영의미결함은수정하지않았으며새push요청없어push하지않음.


## 2026-11-04 신규20 A/B 내용 작성·합의 AI 제안·18과의 실험 구성

- 기존 빈 인간 양식을 보존하고 ai_prereview_v2에 A/B 각각20×6영역의 판정제안·근거·보완요청을 작성했다. A는원천/정답, B는연산/분모를분리검토했고부모가16영역의견차이와해소안을작성했다. 인간판정·서명·승인일은null/합의UNRESOLVED이며독립인간검수완료아님.
- 기술Oracle분류10/4/6은불변. AI검수의실험진입제안은 A9/5/6, B·합의8/6/6으로, P04B연산판별력/P09B실제주입관측추가조건을구분한다. 모델정확도·인간승인수로집계하지않음.
- 기존18과승인신규일반질의는동일새동결조건·별도층보고. New20은일반query/context19+P09Bplanfault1이므로38개일반질의단순합산금지. fault군·복구군·공간적격분모·원천반복cluster분리. 코드변경시기존18도새실행/oldraw혼합금지. 홀드아웃은최종동결후별도.
- 검증:240영역의견/477출처/1388검사통과,이전자료115파일SHA불변. 별도에이전트가합의제안재검토통과. 기존GOLDv2/홀드아웃열람·변경없음,운영/연구실행재개없음. [작성본과설계](new20_ai_prereview_20261104.md). 실제인간검수와보류해소가다음이며미완료운영126검증/K1을완료로승격하지않음.


## 2026-11-04 신규20 독립 Oracle·원문 대조 및 A/B 검수자료 완료

- 사용자 우선 요청에 따라 신규20만 공간SQL/GIS·원문FC/DCEG·계약의 3에이전트로 검토, 부모 통합했다. 기존 GOLD v2/홀드아웃은 열람·변경·재사용하지 않았고, 운영 소스/DB 변경·모델/API 호출·논문 K1 재개도 없다.
- 기술 적격10 / 조건부4(P01B 원천밖조회정책, P03A/B 5km부분범위, P07A 원ENC미확보) / 보류6(P05/06/08 polygon미지정). 기술검토 완료이지 인간승인·동결·실험완료가 아니다. 원본20 query/request SHA 불변.
- 독립 READ ONLY REPEATABLE READ SQL: source286 Obstruction75+DataCoverage1. 원본 geometry76 위상대조일치, pyproj150거리 최대차0.001871m<0.05m. 기준3km3개/1km0/5km원천내13, 5km는부분범위. 원본FOID75고유; DB AGEN/FIDS누락은 Oracle에서만 보완, 운영수리후보로남김.
- 원ENC923647의6.3 및5속성↔DB↔FC, DCEG13.6.1/PDF307쪽 연결 확인. Wreck518587의16.5는 DB_ONLY/원ENC미확보이며 부산권 공간정답으로사용하지않음. P07B 없는속성의다른속성fallback위험은정적후보로기록,실API실패주장없음.
- P04최근접3과3km집합이같으므로 객체ID만으로nearest연산보존을입증하지않음. P09단일target변형fixture는AI제안계획이며 실제B3/검출/복구관측아님. P01Bsource-only질의에coverage밖이라는사실만으로BLOCK을유일정답화하지않는다.
- 산출물 outputs/new20_oracle_20261104_v1/review: 문항별Oracle·원문·ID·거리·해시, 인간A/B/합의Markdown3개, 계약/답변채점JSON6개. 인간판정·서명·날짜미작성/UNRESOLVED. 부모패키지검증20/원문해시/입력불변/양식연결통과, 최종독립834assertion통과(실험표본수가아님). [상세 보고](new20_oracle_review_20261104.md).
- 다음: A/B독립검수→정책/보류geometry/원ENC해소→실제인간승인후새계약동결. 운영 실행receipt v3소스는별도에이전트회귀후동결상태이며 새배포·웹실검증·전체126재실행은아직미완료. 해당작업과연구K1중단원본을이검산완료로승격하지않는다. 새push요청없어원격push하지않음.


## 2026-11-04 운영 네 결함 수정·126 전체 재검증 준비 — 진행 중

- 승인 범위: 다대포항 원문 손상, 안내·사진 라우팅, 선택 객체 실제 속성/FC 연결, 부분 범위 차단 사유를 3개 에이전트와 분담 수리하고 원본126 전체를 새 실행으로 검증한다. 연구 K1/자동후속은 PAUSED, 홀드아웃 사용 없음.
- 작업 원본: `outputs/operational_four_repairs_20261104_v1`. 이전 운영 원본1036파일 hash는 preservation.json에 보존. 기존 연구·UI·worker·feedback dirty 변경은 분리 보존한다.
- 첫 통합 소스 오프라인35파일574passed/1skipped/23warnings, exit0. agent 부분검사와 중복합산하지 않는다. 원천286 Obstruction75행 hash VERIFIED, host/container 수정소스 hash 일치 후 배포.
- 실제 예비검증 smoke_v1은18/18·shadow18완료·source불변, 독립 원문/공간/속성 감사를 마쳤다. smoke_v1_preserved_hashes.json에 원본보존. 이 문서 작성 시 전체126은 아직 시작 전이며 완료로 간주하지 않는다.
- 문서 조회 성공 + 항만행 조회 실패의 HARBOUR_GUIDE_RECORD_NOT_FOUND 오표시는 원본 재현 보존 후 수정했다. 최종2차통합581passed/1skipped/23warnings, exit0(574와 중복합산금지). host/container v2 SHA·원천75행 일치 후 재배포했다. 126 입력은 full126_contract/cases.jsonl에 원본과 동일 SHA로 준비했다.
- 실제 웹 후보선택→Obstruction3건→객체923647선택→실제6.3m/FC owner·enum·출처 연결 및shadow완료를 확인했다. 추가로 공간검색은 성공했으나 단계설명/agent상태/trace가 실행기록없음·0을 표시하는3소비자 receipt미연동을 발견했다. ui_v2의실제2task원본 및 ui_execution_trace_audit 재현을보존, execution_receipt_bridge_v3에서 별도agent가수정중이다. 현재전체126시작전이며이표시버그수리뒤최종동결한다.
- 사용자 추가 우선순위/3.1~3.4는 [다중 원인 검증 정책](operational_defect_priority_20261104.md)에 기록했다. 미지원 nearest/복합 차단을 기능 완성으로 표시하지 않으며, 산출물/내용 정확성/인용 지지를 구분한다. 최근접 등대는 원본126에 없으므로 별도 실측 필요. source existence/coverage/completeness, available geometry/selected geometry, 경계거리/객체거리를 분리한다.
- 증분평가계획은 [6단계 계획](incremental_gold_plan_20261104.md). 신규20질의10쌍AI초안과 A/B/합의 계약검수·답변채점 양식을 tests/operational/contract_expansion_20261104에 분리준비했다. sourcehash/schema검사 및부모28회귀통과지만 Oracle/인간검수미완료로freeze불가. 기존18/GOLD/manifest/Oracle/A·B/holdout은불변.
- 다음: UI 실행receipt3소비자 연결 수정·회귀/실제검증 → 새 동결 동일126 전체 → 공간/trace/근거 독립 감사 → 원본 hash 대조/한글 보고/관련 커밋. 새 push 요청 없으므로 push하지 않는다.

## 2026-11-04 운영126 감사·수정·실제 재검증 — 연구 중단 유지

- 기존126 응답 수집은 완료됐다: COMPLETED18/PARTIAL18/NEEDS_CLARIFICATION68/BLOCKED22. 이 상태수는 정확도가 아니다. 세 에이전트가 trace/공간/근거를 분담했고 원본745파일 해시는 모두 보존했다.
- 수정: 미확정 좌표0,0 표시·빈 intent/slot/binding/즉시trace/taskID, 일반 후보지도 누락, 항로표지의 불필요한 fairway 확대, 사고 NOT_RUN의 거짓 근거 충족, 사고 SQL 실행 기록/실패를0으로 표시, 앞바다 문자열AND, 손상문헌 노출·요청불용어 검색, 미조회OSM규칙의 가짜 후보를 보완했다.
- 실제 운영 재검증: outputs/operational_pipeline_repair_20261104_v1/live_v1 31/31수집·shadow완료·source불변. 최종추가검사에서 미실행returned_count=0 5건을 발견해 graph1줄 보정, v1원본159파일 보존 후 live_v2 영향7건 재검증 완료. 전체126 또는31개를 최종코드로 재실행했다고 표현하지 않는다.
- 최종 소스 격리통합19파일 310passed/1skipped(kiwipiepy부재)/19warnings. 이전308·agent부분100과 중복합산금지. API v2에서 미실행5건count/returned_count=null·4false, 정상3km객체3/1km0은실제SQL4true 유지. trace와공간 에이전트가 각각7건을 독립검토했다.
- 실제 항만선택3km는 Obstruction923647/923669/923645(1674.26068529/2302.25155253/2319.06735574m). 검증원천75행은 실행전후 동일hash VERIFIED. 범위밖/부분포함/CRS/버전·좌표변조/입구부모점은 미실행. 정상사고59행/정상빈조회0행/NOT_RUN을 각각구분했다.
- 상세 결과·원인·재현: [운영126 수정 검증](operational_pipeline_repair_20261104.md). 새실행/FINAL_VERIFICATION.json과trace/evidence/spatial 최종보고서는 outputs/operational_pipeline_repair_20261104_v1에 있다. 재현 입력은 tests/operational/pipeline_20261104_repair(31) 및 returned_count_v2(7).
- 남은 P0: OP0121 DBF SUPPLY_REP 손상원문 재추출(구체hash/row는 evidence/OP0121_SOURCE_REPAIR_POINT_KR.md), OP0122 안내·사진의 이동라우팅/OP0124 선택객체속성, OP0123 발췌직접성, SCM04 범위부분포함의 정확한 사유전달. 안전차단과 원인정확도를 혼동하지 않는다.
- 다음 P1: S101전용후보지도/검색의이동문구/Fairway표지정규화/사고scope명명, Qwen의미오류, 다중셀·복합완결성. 모든질의·전세계자료·브라우저렌더링을완성검증했다고주장하지 않는다.
- 논문K1 PAUSED_BY_USER/자동후속PAUSED 유지, 홀드아웃열람·개발·실행없음. 운영수정은기존논문결과에섞지않는다. 연구재개시새동결필요. 무관UI/PDFworker/feedback/기존dirty수정은보존, 사용자새push요청없으므로원격push하지않는다.

## 2026-11-03 운영 전 과정 126질의 재검증 시작 — 연구 중단 유지

- 새 사용자 요청은 운영 질의→오케스트레이터→공간/문맥 에이전트 전체 검증이다. K1 및 자동후속 PAUSED를 유지하고 홀드아웃을 사용하지 않는다. 아래 중단 뒤 운영 재개 범위는 이 절이 최신이다.
- 장소 하드코딩 없이 요청 영역/대상으로 검증 가능한 S-101 셀을 선택하는 운영 경로를 추가했다. 원본 101KR005G3A44.000/DB dataset286의 Obstruction75개 원본FOID/geometry/DataCoverage 대조, 최종live75행 VERIFIED. 선택항만3km 독립SQL은 3개(1674.26/2302.25/2319.07m); 과거7.06km는 다른원천경계거리다.
- 독립감사에서 물리코드 누락·셀밖 매핑·손상원본 후보·허용코드대안 오차단을 재현/수정했다. 기존PARTIAL 답변의 미충족 작업 설명도 보완. 부모통합271passed5warnings, 부분검사 중복합산금지. 컨테이너 핵심5파일SHA일치.
- 실제 운영수집 run: outputs/operational_pipeline_revalidation_20261103_v1/run_v1, 시작PID5196. status.json/실제PID/raw/observations를대조한다. UI/기존116+선택후속1+새문맥9=126. 현재 수집·교차검토 미완료이며 완료로 표시하지 않는다. 상세: [운영 전 과정 검증](operational_pipeline_revalidation_20261103.md).
- 실행중 운영소스/registry변경·중복worker·추가모델/API부하 금지. 각요청shadow종료후다음요청. 원본/미계측보존, 구조검사통과를 의미정확도로표현하지않음. 다중셀합성/live검증실패후대체셀재시도/FC의미연결은 남은제한.
- 다음:126수집→구조/공간/문맥독립감사→실패·오차단·미지원 구분→재현수정·새검증. 연구원본/무관UI·PDFworker·feedback변경 보존, 새push요청없어push하지않음.

## 2026-11-03 운영 오류 안내만 재개 — K1 중단 유지

- 사용자 요청에 따라 부산항 Obstruction 3km의 범위 차단 설명을 수정·배포했다. 등록 원천 경계 약7.06km와 객체 거리를 구분하며, 미실행은 유무 미확인/count=null이다. Obstruction이 7.06km에 있거나 3km에 없다는 주장은 하지 않는다.
- 실제 API 후보선택 후 좌표·3000m·Obstruction 유지, 네 실행flags false·새 설명 확인. 정상 Wreck1km는 원천 내0건 COMPLETED. 관련180회귀 통과. [상세](coverage_explanation_20261103.md).
- 원천/실행권한 변경 없음. 해당 지역 다른 cell·Obstruction inventory 등록은 미완료. K1·자동후속은 PAUSED로 유지하며 연구 재개 승인으로 해석하지 않는다. 운영 코드가 바뀌었으므로 이후 연구는 새 동결 필요.


## 2026-11-03 사용자 재중단 — 자동 재개 금지

- 사용자가 현재 작업 중지를 명시했다. 아래 재개/실행중/후속 작업 기록보다 이 지시가 우선한다. 새 명시적 재개 요청 전에는 K1·Obstruction 보완·추가 검증을 진행하지 않는다.
- K1 v2 supervisor9832/launcher17688 및 비교 자식25028/28812를 명령행 확인 후 종료했다. 자동후속 geollm-rq1-rq5-k1은 PAUSED. 운영 웹/DB는 유지했다.
- 중단 시 관측: P1 18/18, comparison 31/144, 확장통제 0/207. 전체 비교·RQ1 새주석·최종보고 미완료. 원본 SHA 및 중단 전 status는 outputs/k1_v2_user_stop_20261103에 보존. 중단에 따른 종료/연결 끊김을 자발적 모델 실패로 바꾸지 않는다.
- 운영 Obstruction 등록 누락 및 선택점(128.922636,35.027967)의 기존 단일 셀 범위 밖은 outputs/obstruction_resume_audit_20261103_v1/HANDOFF_KR.md에 기록했으나 등록·배포는 하지 않았다. 사용자 요청에 따라 추가 작업 중지.
- 연구·운영 기존 원본과 dirty 변경 보존, 홀드아웃 사용 없음.


## 2026-11-03 명시적 재개 승인 — K1·임베딩 수리 후 새 동결 v2 실행

- 사용자가 **작업 재개, 여러 에이전트로 K1·임베딩 오류 점검/수정, 새 동결 K1 전체 실행**을 승인했다. 아래 과거 중단 기록보다 이 재개 지시가 우선한다. 운영과 연구를 분리하고 홀드아웃은 열람/실행하지 않는다. [현재 상세](development_k1_resume_20261103.md), [새 실행계약](../../research/marine_geollm_scie/protocol/development_k1_resume_20261103_KR.md).
- 원본 v1 raw35/SHA·CSV6·GOLD 불변 확인. 당시 source337 검증 후 수정 소스는 새 lineage로만 사용한다. v1은 P1 raw4/18과 SQL진단8의 중단 원본이며 재사용/append하지 않는다. 연구DB는 기존 컨테이너 재기동, 운영 PDF 교체 자료는 연구DB에 적재하지 않았다.
- 운영 수정: 문서 subject 소실/legacy numeric code 권위 혼용을 보완. 등대 Light를 임의 LightAllAround로 대체하지 않음. 실제 API9건 transport오류0, Q4 11건 정상/4실행flags true, missingarea 네flags false. 명시 POINT Wreck1km는 정상0건이며 독립SQL 최근접1081.288m와 일치. 등대 정확FC·DCEG 근거는 여전히 PARTIAL로 남을 수 있다.
- 운영 PDF43/2215 span 재추출 불일치0, 신규2215 ACTIVE/1024차원/고정digest/receipt일치. 새397청크의 지명언급826개를 검증연결,1293개는 이름목록/본문미일치로보류. 좌표/실세계객체 권위검증이 아니다. host5433 인증오류의 UnicodeDecodeError 안내를 수정했고 정상운영컨테이너경로를검증했다. Dataset ro마운트 누락을 실제live에서찾아보완, 수정후부산항입구 새PDF3/언급3 VERIFIED. [상세](embedding_resume_20261103.md).
- 연구 freeze JSON/XML/신규receipt 명시pin·경로/SHA검증 보완. 부모최종741tests통과(167.21초), 연구UI 진행경로17tests통과; 개별640/128/85/31/24검사는중복합산금지. 운영 source/oldKG/연구corpus 분리독립검증. 새PDF397 IDs와 연구23215 IDs교집합0.
- **새 K1 v2 실행 중:** 2026-11-03 14:55 KST 시작, 실제supervisor9832/launcher17688. run `research/marine_geollm_scie/runs/20261103_development_k1_rq_v2`, snapshot `outputs/scie_development_k1_rq_20261103_v2`. 운영커밋ca75a90/연구ba335c9, 실제6관계 재수출 SHA 일치/342source 동결 LOADED_VERIFIED, profiles·새RQ3계약·실제SQL진단8 exit0. P1→기본144/확장207 수집은 진행 중/미완료다. `status.json`/실제PID/단계log/`outputs/development_k1_rq_20261103_v2.stderr.log`를대조한다.
- 배포후대표3질의도 Q4 11/영역누락비실행/FC정의완료·transport0·source변경0. 추가운영API/model호출종료확인 후 시작했다. 구lock은 `outputs/k1_resume_audit_20261103_v1/paused_lock_before_v2.json`으로해시보존, restart_gate/launch_v2.json 기록. 자동후속 `geollm-rq1-rq5-k1`은새PID/경로로ACTIVE. **실행중동결소스·모델·입력·예산변경/추가Ollama·운영API/중복worker금지**. 비정상lock은실제자식·연구worker/proxy부재확인전삭제금지.
- 다음: 현재worker의 P1→기본144/확장207 수집을검증하며이어감→새B1/B2 raw36 AI주석→frozen finalizer. SQL8은별도진단으로합산금지. 기존인간판정/AI주석재사용금지. K5/ablation/새답변독립인간평가/최종holdout은후속. 무관UI/PDFworker/feedbackdirty보존. 이번재개에새push요청없으므로push하지않는다.

## 2026-11-03 사용자 요청 중단·커밋/푸시 — 다음 접속 최우선 인계

- 사용자 요청: **현재 작업까지 GitHub 커밋·푸시, K1과 임베딩 오류는 다음 작업에 남김**. 아래 실행 중/자동후속 기록보다 이 중단 지시가 우선한다. 명시적인 재개 요청 전에는 실행하지 않는다.
- K1 `20261103_development_k1_rq_v1`은 `PAUSED_BY_USER`. 실제 supervisor25104와 graph launcher 종료, 연구 worker/proxy 컨테이너 중단·부재 확인. 운영 웹/연구DB는 유지. heartbeat `geollm-rq1-rq5-k1`도 PAUSED. 별도 임베딩 worker 없음 확인.
- 완료 범위: source6관계/337파일 동결, SQL 진단8건, P1 raw4/18건(Q1-01 PARTIAL, Q1-02/03 COMPLETED, Q2-01 PARTIAL). 기본 비교144·fault207·새36답변 RQ1 주석·최종 보고서는 **미완료**. [중단 영수증·원본 SHA](../../research/marine_geollm_scie/operational/20261103_k1_user_pause/pause_receipt.json). status/lock 변경 전 사본도 보존했다.
- 중단 로그의 exit137 및 semantic-prior 연결 종료/embedding connection refused는 worker/proxy 종료 과정에 발생했다. 자발적 모델 오류로 합산하지 않는다. 중단 전 proxy 영수증95건은 RETURNED/HTTP200이며, 이것이 답변 정확성이나 전체 임베딩 정상성을 증명하지는 않는다.
- **다음 K1 점검:** 연구DB `public.codeinformation` 없음에 따른 FC fallback, 낮은 graph-scoped 유사도(0.4737/0.5354, threshold0.6)와 metadata fallback/PARTIAL 응답 원인을 원문·trace로 대조한다. 현재는 원인 수정하지 않았다. 코드 변경 시 회귀 검증·새 frozen run 전체 실행. supervisor는 append/resume를 지원하지 않으므로 보존된 v1에 이어 쓰지 않는다. 중단 lock은 PID/컨테이너 부재를 재확인한 뒤 별도 보관하고 새 경로로 시작한다.
- **다음 임베딩 점검(운영 분리):** PDF2215 재임베딩/운영적용은 기존 인계의 완료 기록이며, API에서 신규 PDF청크 활용·쪽/좌표/그림 보존은 미검증. 호스트5433 포트가 다른 PostgreSQL로 연결되는 문제와 UnicodeDecodeError를 확인한다. 원본 영수증 `outputs/pdf_revision_apply_20261103_v1/receipt.json`, 검증 `db_verification.txt` 및 PDF embedded verification을 먼저 확인하고 무조건 재임베딩하지 않는다. Dataset 누락/원문 완전성·공간 객체 연결도 별도 남은 일이다.
- 검증된 연구 코드 a5f7147·인계4a63e98 및 이번 중단 인계를 푸시한다. 기존 Antigravity UI/PDF worker/feedback의 미커밋 변경과 대형 런타임 원본은 현 상태로 보존하며 이 중단 커밋에 섞지 않는다. 홀드아웃 열람/실행 없음. K5·ablation·새답변 독립인간평가는 다음 단계로 유지한다.

## 2026-11-03 RQ1–RQ5 측정계약 완성·새 Development K1 실행

- 최신 사용자 요청: 여러 에이전트로 측정계약 완성·검증 후 **개발 K1까지 진행**. 운영 변경과 연구 분리, 최종 동결 전 홀드아웃 사용 금지. [상세 인계](development_k1_measurement_20261103.md), [실행계약](../../research/marine_geollm_scie/protocol/development_k1_execution_20261103_KR.md).
- 연구 소스 커밋 **a5f7147**, 통합 연구 **625 tests passed**(136.55초). 별도 finalizer34·freeze/telemetry12 검사는 중복합산하지 않는다. 실패 receipt 저장 회귀, 중단 시 잠금 해제, parent CSV 동결 도중 변조 누락, 수집 개수만 믿던 완료 gate를 재현·보완했다.
- 실제 새 run: `research/marine_geollm_scie/runs/20261103_development_k1_rq_v1`. launcher7340/실제supervisor25104, 시작2026-11-03 08:39 KST. `status.json`/실제 PID/단계 log를 대조한다. 실제6관계 재수출 동결 완료: `outputs/scie_development_k1_rq_20261103_v1` LOADED_VERIFIED, source337. 기본144+확장fault207+별도SQL진단8이며 **전체 수집·최종 채점은 아직 실행 중/미완료**다.
- RQ1: 고정 추출계약·원문 witness 검증, 기존36답변 AI 주석190atom/INVALID11 보존. 새 K1 raw36개는 수집 뒤 **다시 AI 검토**한다. 과거 답변 주석·인간 채점을 새 raw에 복사하지 않는다. RQ2: 오류33/정상36, base3; binary/target-code·paired CI·정상실행가능 FalseBlock. RQ4 nonempty Oracle4/5/4; firstrepair·공동성공·drift·금지복구제안/미관측human escalation 분리.
- RQ3 방법별 Table11은 원본/GOLD/공간실행 재채점과 paired CI로 작성하며 별도8개 SQL반례를 방법 성능에 합산하지 않는다. 성공0이면 CGE/SSFR null. RQ5 공유호출의unique/standalone/allocated비용과 전체SQL/P1텔레메트리 계측. evidence 존재율을 진실성/전체EVQSR로 바꾸지 않는다.
- P1만 격리 연구process의 원천binding을 동일frozen corpus에 연결했다. 실제 probe v2 정상Q4/control허용·범위밖DATA_OUT_OF_SCOPE. 운영registry/DB수정없음, sourcebound와실세계완전성분리. 독립감사에서 슬롯/기준좌표/정답ID주입없음을 확인했다.
- **실행 중 frozen 소스·프로토콜·입력·모델·예산 변경/추가 Ollama·운영API 호출/중복 worker 금지.** 오류 시 원본 보존→재현→별도 수정·테스트→새전체run. 비정상lock은 실제자식/연구worker·proxy부재 확인 전 제거하지 않는다. 원본 v6/GOLD/옛probe/무관UI·feedback·PDF작업 보존.
- 다음: 수집 완료 상태 `COLLECTED_PENDING_RQ1_ANNOTATION_AND_FINAL_REPORT` 확인 → `rq1_review_template/reviews_REQUIRED.jsonl` 새36raw 실제AI검토 → frozen `finalize_development_k1` 실행 → `report_final_v1/comparison_KR.md`·오류·미측정 검증. heartbeat `geollm-rq1-rq5-k1`이 30분마다 이 작업을 이어서 확인한다. 상태불변 알림없음, 완료·실패만 알림; 최종보고 후 삭제.
- K5/ablation/새답변 독립인간의미평가/최종동결 holdout은 별도 다음 단계다. 지금 K1 관측을 전체논문완료로 표시하지 않는다. 새로운 push 요청 없어 push하지 않았다.

## 2026-11-03 최우선 Coverage/source authority 보완 → RQ 측정계약 준비

- 사용자 새 우선순위: **Coverage → RQ1–RQ5 측정계약 동결 → Development K1 → 8방법 K5 → 최종 시스템 동결 후 untouched holdout**. 아래 과거 UI/항만 기능 추가 순서보다 우선한다. [상세 인계](coverage_priority_20261103.md).
- 운영 Q4는 이미 정상화돼 있었고 연구 adapter가 원천 scope를 Validator에 연결하지 못한 것이 남은 오차단 원인이었다. literal source/slot 보존, 명시 snapshot·CSV·실제DB 전체행/열 검증, 동일 READ ONLY REPEATABLE READ transaction의 공간SQL 전 hash guard를 연결했다. 연구bbox는 RESEARCH_SNAPSHOT_DOMAIN이며 운영APPROVED/실세계완전성으로 승격하지 않는다.
- 독립 연구DB6관계 전체CSV v6SHA 일치. 최신 native_probe_v3 실제7조건 모두통과: Q4 11개/정상CONTROL0개 승인실행, 범위밖·부분겹침·실세계전체성·geometry누락·CRS오류는 비실행. 정상0은 원천내결과이며 부재보증아님. 원본 outputs/coverage_priority_20261103_v1/ 보존.
- 운영backend 재기동 후 실제SSE Q4 COMPLETED/11개, 실세계전체성 BLOCKED/count=null 확인. 일반화정확도/과거v6재채점이 아니다. 초기감사에서 찾은 commonbbox검사차이·확정미실행false→null·booleanCSV/열목록 검출결함도 보완했다.
- 연구/운영coverage 통합639tests 통과. RQ4 emptyOracle 성공집계 수정: 빈Oracle 제외/누락Oracle 미측정/null, binary27진단 유지, 결합보고서에 적격분모 공개. 실제nonempty복구성능은 아직 미실행.
- RQ1 추출계약 준비: 36rawSHA/301witness 검증, canonical후보166·개별처리검토135; 전용14tests통과. task/owner/source/FP·상충·중복 검토 미완료로 prediction_atoms36개 모두null. 독립인간검수나F1완료로 표시하지 않는다.
- **다음 실행**: RQ1완전예측주석/추출계약, RQ2확장fault+사전targetcode, RQ3방법별silentfault, RQ4nonemptyOracle, RQ5전체telemetry, 실제ablation/8방법K5runner를 완성·검증한 뒤 측정계약을 동결한다. 기존supervise_eight 144+27은 새전체RQ완료가 아니므로 지금 시작하지 않는다. 기존repeat_experiment540도8방법K5(기본720)가 아니다.
- 새모델비교/K5/홀드아웃 미실행. 홀드아웃본문 미열람/개발사용없음. 기존run/GOLD/원천snapshot 및 무관UI/feedback/PDFworker 변경 보존. 운영계약 수정 커밋3fa1e6f; 연구·문서는 별도 커밋. 새push요청없어push하지않음.

## 2026-11-03 질의창116개 운영 점검·항만 원문 카드 보완 완료 범위

- 최신 사용자 요청에 따라 소형선항만 안내 카드와 출처를 연결하고 실제 브라우저까지 검증했다. 인천 북항·내항·연안항·남항 각각 선택/지도 표시, 소개·항해·시설·교통·보급수리·주변 안내, 기관·2017년 원천·파일·객체ID·SHA 표시. 원본 DBF 잘림18필드는 byte/hash receipt로 확인된 접두부만 `원문 일부` 표시. 사진20참조의 실체는 미확인으로 미연결 유지. [항만 상세](harbour_evidence_cards_20261103.md).
- 실제 현재UI100예시+기존19의 중복제거116건 SSE 수집: 최종응답116/116, transport오류0, 완료17/부분14/추가입력67/차단18. 정확도/전체기능완료가 아님. 원본 outputs/dashboard_full_replay_20261103_v1 보존. Python소스불변, 수집 중 UI3파일 보완 및 별도PDF 데이터작업으로 논문frozen run과 구분.
- 입구 위치/반경 질문, 부모항 대표점 오선택방지, 인천4항 선택, 단일Wreck/Obstruction 표시, 정의비교/제품registry, 실행계약과shadow계획 분리, 명시파일source 우선순위, 운영진단 선점방지, 가정형통항량셀 설명, FC/DCEG근거 구분·evidence전파, 사고필터 누락과 거리 한글안내, SQLite 연결close 보완. ExecutionValidator 승인 권위 유지.
- 수정후 대표·부정16건 실제API parent 계약검사15항목 모두통과: outputs/dashboard_repair_followup_20261103_v2/parent_validation.json. 독도5km11개 유지, 항로표지질의1원천, DCEG미충족PARTIAL, 진단/설명형분리 확인. 후속 최종상태 재투영은 별도2건(v3)에서 응답·계약PARTIAL 일치/수집중소스변경0 확인.
- 최종Python111 passed(2dependency warnings), Node16 passed. 초기95중2실패 원인은 사고필터 없는 요청이 DB점검부터 하던 순서였으며 입력검증 선행 후 최종통과. 각 부분검사 중복합산금지. 화면 outputs/harbour_cards_source_audit_20261103_v1/final_harbour_card.png. [전체 운영 보고](dashboard_full_validation_20261103.md).
- XLSX 본문셀미검증35개 근거제외 receipt를 20261103_v4_xlsx_quality로게시(manifest bd66cc1257a102afdf8c7c6b1d1253460af62d05717e1edfcbd11e0ee0b7177b). 전체Dataset 재수출/공간권위검증 완료 아님. 이 절 이후에는 아래 과거 공동작업 보류기록의 미게시/재시작대기 상태가 최신이 아님.
- 남은P0: 미확정 지명·위치 실제원천연결, 해저지명 하위분류, DCEG/portrayal 별도근거, 일부복합/최근접항만/항로안전성 capability, 사진·잘리지않은원문 확보. Qwen 대기열포화/시간초과는 정상효과평가로 취급하지 않음. 과거 목포DB잠금은 이번미재현이며 인과원인 전체해결 주장금지.
- 다음: 원문/사진 추가확보와 지명·좌표 연결 → 복합요청·별도표준근거 → Qwen 자원/지연 분리진단 → 운영안정 후 새연구동결 비교. 연구/GOLD/holdout 사용·변경 없음. Antigravity관리UI/PDF/기존무관dirty 보존. 관련로컬커밋만, 새push요청없어push안함.

## 2026-11-03 PDF 2,215건 재임베딩 완료·운영 DB 적용

- 임베딩 완료: checkpoint 2215/2215, embedded.json SHA256 23a198a67cf722e728945f0024d6b78d082708495207c99caf6f2f6e604cae34, 배치 source-fields-v3-97ad32353385dd59, bge-m3 digest 79076464…bab, 1024차원. 읽기 전용 검증 8항목 통과(tools/verify_pdf_embedded.py, 결과 pdf/embedded_verification_20261103.json). 대상은 coastal_pilot 1607 + dataset_source_text 608, PDF 43개.
- 사용자 승인(위 SHA)으로 apply 실행. 영수증 outputs/pdf_revision_apply_20261103_v1/receipt.json. DB 검증(db_verification.txt): 전체 25,738행·임베딩 NULL 0, 신규 pdf_span_v1 2215 전부 ACTIVE, 구 청크 2215 SUPERSEDED, 아카이브 BEFORE 2215/AFTER 4430, 활성 청크 23,215(1:1 교체라 불변). 구 벡터·행은 삭제하지 않고 보존, 롤백은 rollback 모드와 영수증.
- 실행 방법 주의: 호스트 localhost:5433은 도커 DB가 아니라 다른 Windows postgres 프로세스(PID 8220)가 점유해 gbhd_s101에 닿지 않는다(UnicodeDecodeError로 보임). apply는 backend 이미지(docker-backend)를 docker_default 네트워크의 일회용 컨테이너로 실행(scripts/Dataset ro 마운트). 포트 충돌은 해결하지 않았고 해당 프로세스는 건드리지 않음.
- 아직 미검증: apply 후 실제 API에서 PDF 근거가 새 청크로 검색되는지, PDF 쪽·좌표/그림 보존 여부는 확인하지 않음. 의미/현실 정확성 완료가 아니다.
- 남은 일: Dataset 244파일 중 임베딩/적재 누락 대조(2026-10-31 감사 기준 55파일 adapter 확인 필요, 84파일 본문 완전성 미검증), 항로서지 국문/영문, 그림·geometry 반영.


## 2026-11-02 RQ3 실제 SQL 성공·공간오답 반례와 Q4 재검증

- [상세검증](rq3_wrong_executable_20261102.md). 기존v6 P1ESR0/5·joint0/5·rawS2측정3누락, CGE/SSFRnull유지. 성공0을SSFR0%로표현하지않음.
- 운영Q4 실제API11건COMPLETED/4실행flags true. 별도연구DB동일READONLY REPEATABLE READ에서2관계동결CSVhash일치·기준polygon1137770/geometrySHA확인. 정상minimumgeometry2km 선택24행(GOLD3Anchorage+21Restricted), centroid(target)&centroid(reference)2km 선택0행/24누락, Etrue/Sfalse실제반례. 한SELECT의pairedpredicate개발검증이며8방법성능아님.
- v1 Q4DBhashID vs GOLDCSV일련번호44–54 직접비교오류발견. v1 SQL/raw/manifest/runnerbytes보존→원본CSVhash·properties·provenance·ingestionID식 연결수정→새v2 DB재실행. Q4원본ID11/11 Etrue/Strue(객체집합기준;DMS대WKT좌표정밀도전체검증아님). v1거짓공간오류를UI에노출하지않음.
- 산출물 outputs/rq3_wrong_executable_20261102_v2, 원본오류기록/당시runner복원/hash/부모검증 outputs/rq3_parent_20261102. 기존GOLD/v6 506파일·v1manifest파일hash불변. 연구/평가기21tests,UI15Python/23Node통과(중복합산금지). UI8001재기동·실HTTP개발카드/기존v6분리확인. 실행에이전트는capacity종료됐지만산출물완성후부모가오류발견·수정·새실행·검증을완료했다.
- 모델/Recovery/새8방법/holdout실행없음. 다음: 연구scope권위연결·정상control오차단gate→다양한독립geometry/fault/정상대조로확장→실제method executor/postvalidation에주입·새동결전체비교. 직접SQL진단으로P0/P1탐지·복구성공을주장하지않음. 관련로컬커밋만,새push요청없음.

## 2026-11-02 PDF 재임베딩 재개·stale lock 안전 복구 (운영 데이터 쪽, 논문/연구 코드는 Codex 담당)

- Docker/백엔드(8000 health 200)/Ollama 정상. 죽은 워커의 worker.lock(계획 해시 일치, 실제 프로세스 없음)을 삭제하지 않고 worker.lock.stale-20261102T130627Z로 개명 보존. checkpoint 948개 유지, 모델 digest 계획과 일치.
- scripts/repair_source_document_revisions.py: 잠금에 PID·시작시각 JSON 기록, recover-lock 모드 추가(계획 해시 불일치·PID 생존이면 거부). 테스트 3개 추가, 관련 14개 통과.
- 재개 시 OLLAMA_BASE_URL=http://127.0.0.1:11434 필수(기본 host.docker.internal은 호스트에서 연결 실패. 첫 재개 1회 실패, lock은 정상 해제). 워커 1개가 .../pdf/embedded.json을 향해 진행 중, 22:09 기준 974/2215, 약 10건/분(예상 2시간 내외). embedded.json 생성 전에는 완료 아님. DB 적용 아님.
- 완료 후 순서: 원문/hash/vector/차원 검증 → 사용자 검토 SHA로 apply(CAS·archive) → receipt 게시 → 실제 API 검증. apply 자동 실행 금지.
- 정상 오차단: 저장 증거 outputs/coverage_review_live_20261102_s101_v4의 부산 정상 요청 SOURCE_BOUND_EXECUTABLE/COMPLETED를 재확인했으나 이번에 API를 새로 호출해 재검증하지는 않았다. 남은 일: 연구 ResearchBindingAdapter snapshot 범위 연결(연구 영역), Wreck 원문 geometry 전수 검증.
- LLM 검토 오류(fault 8/8 정상 판정): 사용자 결정으로 보류. 공식 비교 결과로만 보고, 별도 후보 조건 미작성.

## 2026-11-02 RQ2 binary·목표 오류 코드 사후 대조 분리

- 사용자 지적대로 오류8종각N1/controlN1의 binary검출을 일반화하지 않는다. [상세사유표](rq2_target_diagnosis_20261102.md), [다음동결계약](../../research/marine_geollm_scie/protocol/rq2_target_fault_contract_20261102_KR.md).
- 별도에이전트원문감사/코드·부모UI/교차검증. 기존v6 raw27행을동일faultcontract SHA3802aca3949fda1abff4f12e66a86c5048e82012246f2e2a377c0811707052b1로pin. binary B4 0/8,P0/H8/8; 원문사후코드대응도0/8,8/8,8/8. compiler1/native7분리. B4row에공통validator있어도LLM성과제외. false초기verdict는목표검출실패,전용코드출력미계측은별도표시.
- wrong_feature/semantic_expansion은동일REQUEST_TARGET_MISMATCH이므로8세부유형정확분류주장금지. strictsubtype=null. 정상P0/H1/1오차단(DATA_COVERAGE_UNVERIFIED)보존. expectedcodes는기존run사전등록아닌POST_HOC대응,원본결과덮어쓰기없음.
- UI Python76/대응12/Node22통과(중복합산금지). 8001재기동·실HTTP표일치,기존GOLD/v6 506파일해시불변. outputs/rq2_target_diagnosis_20261102_v1 및 rq2_parent_20261102/final_verification.json. 운영변경/모델호출/holdout사용/새실험없음.
- 다음: 유형별독립입력·정상대조확장/clean→singlefault근거검증→expected/detected코드와subtype사전고정→정상coveragegate완료후새동결8방법+fault실행. seed반복을독립fault사례로합산하지않음. 관련로컬커밋만,새push요청없음.

## 2026-11-02 RQ1 실제18문항 GOLD grounding atom 작성 완료

- 사용자 지적대로 RQ1 F1/Strict/CI는 미측정이었다. 주석작성·검증/UI·예측원문감사 3에이전트 분리, 부모 의미검토로 복합taskbinding/선택문서/FCsource/단위·CRS정규화를 보완했다. [완료·남은단계](rq1_annotation_completion_20261102.md).
- benchmark/grounding_atoms_20261102_v1: 실제18/18, 필수172+선택5 atoms; query/GOLD/sourceSHA/JSONpointer/taskmapping 검증통과. 기존GOLD승인과 새AI원자주석을 구분한다. manifest8ecd26270bdcf1b606831e3aa378bc4b6cff4c67a6652766d378672f363f05d3. 실제FC원본SHA/27featurelocator 유일노드확인. 정답원자작성완료≠새독립인간검수완료≠모델성능측정완료.
- B1/B2 v6 36raw 별도감사:25completed/11INVALID_RESPONSE(절단1), 본문35/직접span146/구조필드155; raw36hash일치. prediction_atoms는 전체추출미완료로null. 자료 outputs/rq1_prediction_audit_20261102_v1. source원자작성자는 모델답변미참조; holdout개발사용없음.
- 최종 연구+UI Python531/Node21통과(부분검사중복합산금지). 연구UI8001숨김기동·실HTTP RQ1 18작성/18검증/172원자/F1null확인. 브라우저렌더링검증은아님. 기존GOLD/v6 506파일hash불변, 운영소스/API/모델/DB변경없음.
- 다음RQ1: 본문/구조필드상충·중복·alias·taskscope·실패처리추출계약고정→36개canonicalprediction완성(추가잘못주장FP포함)→동일hash계약의조건별F1/Strict/pairedCI. 기존binary채점/feature배열로대체금지. 사후개발분석을새동결전체비교로부르지않음. 운영/연구scope연결·Dataset revision·새8방법실험의잔여gate는앞선인계유지.
- 관련연구/UI/문서커밋만, 새push요청없어push하지않음. 무관dirty인계/운영UI/feedback/사용자파일보존.

## 2026-11-02 원천 조회·공간 범위·실세계 완전성 분리 — 운영 실API 확인

- [상세 근거](source_bound_execution_20261102.md). 복수 에이전트 구현/독립감사. 원천 identity/지리적 domain/실세계 completeness를 별도 기록하고 ExecutionValidator만 SOURCE_BOUND_EXECUTABLE을 결정한다. 실세계 completeness UNKNOWN, absence=false 유지.
- 운영 원천: 2022 지명 CSV1146행 검증, 부산 S101 원본 cell DataCoverage topology/CRS 및 Wreck4339행 target inventory identity 검증. 전국 coverage나 각 객체 원문 geometry 전수 검증은 아니다.
- 최종 실제 API outputs/coverage_review_live_20261102_s101_v4: 7건 완료/코드hash불변. Q4 일반·명시CSV전체 각각11건; 부산 정상0·4건. 범위밖/실세계전체성은BLOCKED, 영역누락은NEEDS_CLARIFICATION, 실행4flags=false/countnull. v3 finite-all 오차단 원본보존 후 수정·재검증. 후보ready와 최종실행허가분리.
- 최종 운영194tests/전체연구457tests 통과(부분검사중복합산금지). v6/GOLD/snapshot513파일 보존. 실제 개발 Qwen4건: 초기오류Recall0/3, 모순수정guard거부2/4. 의미검출개선주장금지.
- Docker/운영DB/API 복구. PDF948/2215 checkpoint·1267남음/lock보존, FC후속receipt게시 등 별도작업 미완료. 새 전체논문비교/홀드아웃 실행없음.
- 다음P0: 연구ResearchBindingAdapter의 실제snapshot identity/scope를 별도검증 연결(운영APPROVED로복사금지, DB검증/실행동일snapshot보장)→정상CONTROL/부정사례→Dataset revision 정리→새자산까지freeze→다음접속8방법전체실행. LLM 초기의미오류는 남음. 운영/연구커밋분리, 새push요청없어push하지않음.

## 2026-11-02 정상 요청·LLM 검토 보완 — 다음 접속 v7 준비, 런타임 미완료

- 사용자 최신 지시: 운영/연구 분리·복수 에이전트 수정/독립검증, 새 동결 8방법 전체 비교는 **다음 접속**에서 진행. 이번에는 모델 비교를 실행하지 않았다. [상세 인계](normal_request_review_repair_20261102.md), [다음 접속 실행 절차](../../research/marine_geollm_scie/protocol/eight_execution_v7_next_session_KR.md).
- 운영227d3da: s101_exact_inventory_v1 서버 계약·원천 manifest와live전체행/속성/EWKB/hash 비교, 원천DataCoverage polygon이요청전체포함할때만 SOURCE_CORPUS 허용. default_inventory_listing은서버명시만, 전체/최근접/밖/변조차단유지. 본문/지도/근거에원천한정·absencefalse표시. 실제원천manifest/registry미등록·API미검증이므로정상오차단해결완료아님.
- 연구: structured_review_v3 초기false+계약변경은사용불가, rawfalse/checks/hash/diff보존·B4H공유실패. 기존9review읽기재현3모순확인,나머지5의미미검출남음. 새execution_contract_v5→reviewv3연결,profile준비시frozen path/hash와runtime version/schema/budget일치gate추가. 기존v6재채점/실제모델개선주장없음.
- 부모통합 운영205tests/전체연구449tests통과. 독립감사513파일(v6/GOLD/snapshot)불변. 독립·부분검사중복합산금지. sourcepolygon CRS/지리범위 및 partialreceipt emptyguard누락을독립발견·수정. 홀드아웃개발사용없음.
- 실제blocker: Docker기동실패(dockerInference소켓접근불가),소켓이동실패·삭제자동승인검토 blocked by policy. 우회삭제/factoryreset없음. Docker복구후DB/실API필수. 기존worker0,PDF2215중948checkpoint검증/1267남음·최종embedded없음·lock보존. 이전인계의worker진행중은현재상태아님.
- 다음첫단계: Docker복구→PDF재개/완료및revision/receipt정리→원천DataCoverage/DBidentity검증·등록→운영정상/부정API→연구ResearchBindingAdapter의snapshot범위권위연결검증→추가asset까지freeze→v7 144+27전체실행. 연구bbox운영APPROVED승격금지,미완료gate우회금지. 새실험바로시작가능상태로주장하지않음.
- 운영·연구관련코드/테스트/문서로컬커밋분리. 새push요청없어이전GitHub e11f7c4게시와구분. 기존무관dirty feedback/UI/사용자문서/인계보존.

## 2026-11-02 Dataset 후속 대조·RQ 병렬 개발 GitHub 체크포인트

- 상세: [병렬 개발·재개 순서](parallel_rq_checkpoint_20261102.md). 기존 v6 144+27 원본과 홀드아웃을 개발·새 계측과 분리했다. RQ1/RQ3, RQ2/RQ4, RQ5/ablation 역할별 에이전트 작업을 취합했다.
- UI Table 9–14를 원본 값/분모와 연결했다. F1/paired CI/실제 ablation은 미측정이며 새 전체 모델 실험은 아직 실행하지 않았다. 새 evaluator 합성 검사는 실제 성능 측정이 아니다.
- 원문 추가 확인142, XLSX 저장 XML 오류99 격리 대상. FC302 원본필드 보완·고정 bge-m3 1024 재임베딩 운영 적용·기존 row/vector 보존 확인. 전체 literal/좌표대상/현실정확성 완료가 아니다.
- PDF2215 prepare 완료 후 재임베딩 진행. worker 시작 PID19824/46648, artifact C:/Users/최준오/.codex/geollm-audit/20261102/pdf/embedded.json 및 .checkpoints. PID 재사용 가능하므로 재개시 명령행과 실제 checkpoint를 대조한다. 완료/DB 적용으로 간주하지 않으며 중복 worker 금지.
- FC delta receipt 첫 publish는 snapshot provenance 누락으로 거부됨. 생성기 보완·publisher 통합검사8통과, merged_after_fc_v5 재생성. current 게시·backend 새코드 반영·대표/부정API 검증은 후속 필요. active stored 수치는 receipt와 실제 DB를 재대조한다.
- 운영 통합90tests 통과(2경고), UI Node20 통과. 신규 RQ5 합성19통과. 독립 부분검사와 중복합산하지 않는다. 최종 UI/추가모듈 검증결과는 체크포인트 문서/커밋기록 참조.
- 다음: 진행worker완료검증→revision CAS적용·receipt게시·실제API→남은 XLSX/DOCX/좌표대상 보완→계측계약·새전체동결 8방법/RQ비교. holdout 최종동결후만 사용. QLoRA/shadow calibration 조건 변경없음.
- 사용자 현재개발 GitHub push 요청에 따른 관련소스/테스트/문서 체크포인트. 무관 feedback/UI/사용자문서/기존 dirty 인계와 원본 runtime 산출물은 커밋에서 분리한다.

## 2026-11-02 운영 Dataset 전수 대조·CSV 복구·답변 연결 완료

- [통합 결과와 남은 범위](dataset_location_final_20261102.md). source/spatial/coverage/repair/UI 역할 분담과 부모 통합 검증. 원본244파일 SHA 불변. 문서 현재저장23221/활성23215/보존6; 활성 원문확인19396·미검증3819·확정불일치0. 의미/최신성/현실 좌표 정확도 완료로 주장하지 않는다.
- 정적209952 기하·DBF 속성/CSV1128824 원문행 전수대조. 장소3039·소형항만문서2329 source/content/field/geometry 연결. invalid173/world밖172 모두기존제외,unsafe사용0. 국외섬56은원문일치. 명시좌표초60표기3청크경고, 근접30쌍은동일객체확정0 후보. 좌표/coverage 권위승격없음.
- CSV 중복빈header DictReader 값소실3청크를재현·추출기수정. 기존6 fullrow/vector archive+CAS보존 후 새6 positional_v2/current bge-m3 1024차원·digest고정재임베딩/원자전환. 연구DB금지guard. 과거모델은미확인. outputs/csv_document_revision_20261102_v1 및 source/revision_v2에독립원문/DB/delta/fullsnapshot검증. 실제rollback미실행,절차문서화.
- data/source_verification/20261102_v2 게시. triple일치때만감사시점확인·객체대표점링크·좌표경고를실제본문/citation에표시. 현재SUPERSEDED/원문불일치를coastal·벡터주/후퇴·직접발췌에서제외,제한추가조회로정상후보누락완화. 미검증을완료로승격하지않음.
- 정상지명조회는원본CSV1146↔실DB전체identity 및동일transaction 재검증으로 SOURCE_CORPUS만허용. ExecutionValidator단일권위,지리완전성UNKNOWN/부재보증false 유지. 기존Q4 3표현각11건·기본반경10km실제검증. 전체성/미승인S101사전차단유지.
- 최종통합225tests, UI Python49/Node12통과(부분실행중복합산금지). backend재시작·health200후 실제API17계약(정보6/범위8/수정·경고·기본반경3)통과. 정보발췌15개중원문확인13/미검증2공개. outputs/dataset_location_audit_20261102/answer/final_verification.json, coverage_availability_20261102_final_v3 원본보존. UI8001 latest운영v2 8/8·MATCHES 및Dataset상태실제HTTP확인,새브라우저지도상호작용미검증.
- 논문v6/GOLD/holdout531파일SHA불변,새논문비교/holdout개발사용없음. UI에과거논문수치와운영개선을분리. 사용자HUMAN_FINAL author_type/independent_review_confirmed=false 기록에따른 AI보조인간확인표시는유지.
- 남은P0: 활성3819 원문미검증 분류별검수, 좌표의대상·CRS·현실동일성/현행판/의미관계, 승인S101coverage/canonical/nearest/복합완결성. 부산S101정상가능요청도여전히차단되므로전체오차단해결아님. 공간검색과거timeout은현재재현성공이나부하SLO미확정. 기존QLoRA/의도shadow calibration 조건변경없음.
- 다음 순서: 위P0 근거구축·검수→운영대표/부정API재검증→새시스템·모델·데이터동결로논문전체비교. 홀드아웃은최종동결후별도gate로만평가. 기존raw재사용으로새비교완료주장금지. 무관UI/feedback/사용자DOCX/dirtytest보존. 관련로컬커밋,새push요청없어push하지않음.


## 2026-11-02 제출 HUMAN_FINAL 144건 반영 — AI 보조 인간 확인 채점

- 사용자 제출 outputs/human_answer_submission_20261102의 AAA_labels_HUMAN_FINAL/BBB_labels_HUMAN_FINAL/consensus_labels_HUMAN_FINAL 각144 JSONL을 검증했다. author_type=HUMAN_VERIFIED_AI_ASSISTED_*, independent_review_confirmed=false, human_reviewer=USER 기록을 그대로 유지. 독립 두 인간 채점으로 승격하지 않음.
- import_assisted_review 별도경로로 답안/표시/GOLD hash·144고유ID·4boolean·사람확인 provenance·합의의 AAA/BBB dimensions 일치를 검사. 제출 원문 bytes 사본 및 SHA, import시 A/B/합의 결합hash 보존. 기존 엄격 independent importer 변경없음.
- review/20261102_human_confirmed_assisted_results_v1: 합의 의미27/144(18.75%), 필수작업16/144, 근거20/144, 무근거주장없음44/144; 공동16/144(11.11%). P1 의미9/18·공동7/18. 의미 A/B 일치131/144·kappa0.694517, 이는AI보조판정간 비교이며 독립인간신뢰도 아님. 기존 기계13/144와 별도 지표.
- UI latest pointer를새결과manifest로연결, 각144완료 및 사람이확인한AI보조지표표시, independent human accuracy=null 유지. Python39+Node10통과, 실제HTTP결과연결/506원본불변확인. 운영/모델/holdout평가실행없음.
- 다음은 개발 오류·coverage 정상오차단 보완→최종시스템동결→신규holdoutGOLD 검수·전용harness통합→예약평가. 이번제출은별도holdoutGOLD승인이아님. 원본연구·제출판정변경없음,관련로컬커밋만·새push요청없음.


## 2026-11-02 홀드아웃 분리·144답변 인간 채점 양식 준비

- 사용자 병렬 지시에 따라 holdout_prepare/semantic_review/holdout_ui 3에이전트 및 부모 통합검증 수행. [계획](../../research/marine_geollm_scie/protocol/holdout_and_human_scoring_20261102_KR.md). 기존 개발18/v6원본506파일 hash 불변, 모델/운영API/새평가 미실행.
- benchmark/holdout_20261102_v1: 주18(FC9/신규공간6/입력·시간원천3), RQ2 오류9+정상3, RQ4 복구6+추가입력2. 원천 FC/CSV 공유 제한 공개. PostGIS READ ONLY 대 Vincenty 전체CSV×6기준점 최대차0.00000384m, 비어있지않은 객체/거리/원본행/근거hash. 부모 FC9 유일locator 재확인. 개발ID/질의/동등군·독도객체44–54분리. 전체과거corpus 중복감사/신규GOLD인간승인/전용harness통합은 별도 남음.
- verify gate는 신규GOLD승인·최종시스템동결·실제동결artifact hash·model receipt·non-tuning확인 없으면 차단. 운영coverage권위승격 없음. 이전 준비후보zip보존, 임시 rebuild_candidate 삭제는 자동검토 blocked by policy로 남기고 커밋제외.
- review/20261102_answer_semantic_review_v1: AAA/BBB 각144 Markdown·JSONL, 합의양식, GOLD18참조, 원본/표시답안hash, coordinator_only방법대응표 분리. 사용자 후속은 실제채점이아닌 입력양식 요청으로 확정. 사람판정0/144/정확도null. 실제작업용사본 outputs/human_answer_submission_20261102 생성(coordinator제외). 각Markdown0.83MiB, 표시는불필요geometry/중복제외하고원본보존. 완전블라인딩아닌방법라벨부분가림.
- prepare_semantic_review --prepare-consensus로 실제A/B hash연결 빈합의양식, --import-labels로유효한사람판정만 정확도·일치도·kappa·방법별집계. --publish-ui명시시 새review결과manifest포인터연결. GOLD변경/답안hash변경/AI승인대체/경로이탈 거부. 작성원본과새결과분리.
- UI8001에 홀드아웃/인간채점 메뉴,18/12/8 준비·평가미실행·사람0/144·양식/GOLD18 링크. 홀드아웃정답·private대응표 HTTP404. 기존v6 gate/점수 불변. Python37+Node10 통과, 실제HTTP와Chrome렌더링 확인. outputs/holdout_preparation_20261102/final_validation.json 및화면증거.
- 다음: AAA/BBB 실제독립입력→합의입력→새결과import/명시publish; 운영수정은holdout정답을튜닝에쓰지않고개발셋으로검증→최종동결·새holdoutGOLD승인→전용harness통합후평가. 지금홀드아웃완료성능/인간의미정확도완료로주장하지않음. 관련로컬커밋만,새push요청없음. 무관dirty변경보존.


## 2026-11-02 사용자 확인 인간 GOLD 승인·144답변 파생 재채점

- 사용자가 독립 인간 검수 완료 및 오늘 합의/승인일을 명시했다. AAA·BBB, 2026-11-02 KST, USER_MESSAGE 확인으로 review/20261102_approved_gold_rescore_v1/approval.json에 기록했다. 서명은 생성하지 않았고 기존 AI 제안본은 작성 당시 이력으로 보존한다.
- 동일 GOLD v2와 v6 144개 raw receipt hash를 검증하고 tools/scie_results_ui/rescore_approved.py로 별도 재채점했다. 새 지표는 승인 GOLD 과업 충족률이며 기존 기계계약/SCR/인간 의미 정확도와 다르다. 최종 답안 부재5건·필수 source-bound 객체집합 미제공24건을 완료된 관측의 과업 실패로 추가 판정: 144/144 측정, 13충족/131미충족. B0/B1/B2 각0/18, B3/B4/P0/H 각2/18, P1 5/18. 29건 미측정 보완은 공간 좌표 오류 추정이 아니다.
- 원본 GOLD·v6 전체파일 before/after hash 일치; 보존목록/파생 manifest/scorer hash 저장. 운영·모델 호출 및 동결 소스 변경 없음. 동일 원본 재채점으로 새 모델 실험이 아니다. 결과 summary에는 조건별 집계, scores에는 144개 checks/정규화답변/원문hash/판정이유를 남겼다.
- 연구 UI 8001에 검수 완료/사용자 확인/합의·승인일 및 별도 재채점 표·원본 링크 연결. GOLD hash와 18 case identity 불일치 시 승인 overlay 거부. 원본 gate·과학적완료·인간의미정확도는 유지. Python10/Node8 테스트 통과, 실제HTTP 144/18 승인상태/보존hash 확인. 브라우저 연결은 browser.user unavailable로 이번 실제 화면 검증 미완료.
- 남은 항목: 반환객체 없는 조건부 SCR, 성공분모0 SSFR는 수치 생성 불가. GOLD 승인과 144답변에 대한 인간 의미 채점은 다르므로 semantic_human_accuracy=null 유지. K1/독립 holdout 및 운영 coverage 범위구축은 여전히 별도 미완료. 다음은 답변별 의미·근거 적합성 검토와 운영 범위/정상 오차단 보완. 원본 결과의 인간검수 미완료 표시는 당시 상태이며 현재 승인과 구분.
- 관련 로컬 커밋만; 새 푸시 요청 없음. 기존 UI/feedback/test/인계의 별도 변경 보존.


## 2026-11-02 GOLD v2 AI 사전검토본 작성

- 사용자 요청으로 review/20261102_gold_v2_ai_prereview_v1에 A(답안·작업)/B(근거·반례)/합의제안 각18사례 Markdown·JSONL과 사례별근거부록/manifest를작성했다. A/B는동일AI의관점이며독립인간이나독립에이전트검수로주장하지않는다.
- 기존immutableGOLD10파일·독립빈양식원본불변,원본경로/hash대조와FC locator50개유일노드확인. 3양식각18사례·링크·출력hash·human_approval=false검증. 저장된공간Oracle을연결했지만이번SQL/GIS재실행은없다. 생성기 tools/scie_results_ui/build_ai_review.py는기존출력덮기거부.
- AI_PRE_REVIEW_PENDING_HUMAN/AI_SYNTHESIS_PENDING_HUMAN,독립인간검수false유지. 인간이름/일시/독립성/실제불일치/승인빈칸. AI노출후검토는AI보조검수로구분. GOLD수정·재채점·운영변경없음.
- 주요인간확인: Q3_02빈Oracle, Q5_02polygon거리의미/snapshot객체중복, Q6_02대표부표범위, 독도coverage와문서부분응답. 다음은사용자검토·수정근거수령후새참조버전판단이며자동승인/실험재개없음. 관련로컬커밋,푸시요청없음.


## 2026-11-02 v6 최종 관측·교차검증 완료

- v6 12:38:40 KST COMPLETED_OBSERVATIONS/DONE, 약83분15초. 144+fault27·모든단계exit0·supervisor18760종료·stderr없음. [최신 결과·한계](../../research/marine_geollm_scie/protocol/eight_results_v6_20261102_KR.md), 통합원본 runs/20261102_gold_v2_eight_k1_v6/report_with_faults/comparison_KR.md.
- 주검증144raw/27fault계약·Oracle/281소스/6관계export/기존512보존hash·모델사후·완료gate·공통ESR분모5통과. outputs/gold_v2_eight_v6_final_verification_20261102.json. 독립감사18공유plan/9통제reviewhash·27원본/P0lossless17+초기무효1확인.
- Q5_03 공간SQL1→0·네실행필드false로사전차단개선. 그러나P0/H정상fault오차단0/1→1/1, Q4세표현도coverage미검증차단. P1 ESR3/5→0/5, SCR는0점아닌null(측정2/5·누락3), SafeAbstention전체계약0/3유지. native7+compiler1오류차단8/8과B4미검출8/8유지. H공동복구3/6→0/6, B4는3/6. 정상가용성비용과전체계약미충족을숨기지않는다.
- P1기계검사5/15측정/18전체, 독립인간GOLD/K1/holdout·전체RQ미완료. Q3_01/Q5_01미지원사유차단을coverage성과로합산금지. 운영승인범위/실DBsnapshot identity·corpus조회분리·대상별차단/문서부분응답·nearest/canonical/복합완결성이 다음P0. 코드변경후새동결전체run필요.
- RESULTS_INDEX를v6최신완료로갱신해연구UI도v6를표시한다. UI출처해설경로의날짜를선택run에서추출하도록수정·8tests통과. 운영/frozen소스변경없음. 후속heartbeat geollm-gold-v2-8-v6는완료점검종료로삭제하며추가실험을자동시작하지않는다. 관련로컬커밋,새push요청없음. 기존dirty UI/feedback/인계보존.


## 2026-11-02 논문 결과 전용 UI 연결·검증

- 사용자 UI 프롬프트 기준으로 adapter/화면/독립 감사 3역할을 분리했다. 구현은 tools/scie_results_ui/에만 격리하며 운영8000/DB/Ollama/동결 연구소스를 변경하지 않는다. 별도 http://localhost:8001/research/scie-results 실행 중. 재기동은 .venv/Scripts/python.exe -m tools.scie_results_ui.server --port 8001.
- RESULTS_INDEX의 최신 완료 v5 144+27과 현재 v6 진행을 분리한다. v6 주비교144 수집·report exit0 후 faults 진행을 확인했으나 최종관측/검증완료로 승격하지 않는다. 각RQ에 실행버전/원본hash/분모/미측정·제약을 표시한다.
- Python8/Node8 테스트 통과, 독립HTTP 경계·읽기전용6검사 및 공유계획18군/hash 확인. 주검증 실제브라우저 개요/RQ2/RQ3/사례상세·desktop/좁은화면 확인. 모델digest·감사상태·경로경계·공간GOLD존재표시 오류 수정. 빈Oracle도GOLD로유지, P0미사용LLM은null. 동결281파일불변 재검증.
- [구현·검증·출처·한계](scie_results_ui_20261102.md), 화면증거 outputs/scie_results_ui_verification_20261102/. 독립인간GOLD/holdout/K5/과학적완료는미완료. 새run최종검증후 인덱스갱신해야 완료결과선택이 바뀐다. 현재 v6감시는 유지하며 UI가 실험을 시작하거나승인하지 않는다. 기존dirty UI/feedback/인계변경보존, 새push요청없어로컬커밋만.




## 2026-11-02 범위 사전 차단 수정·새 v6 전체 실행

- 사용자 승인으로 운영 수정/연구 준비/독립 감사 3에이전트와 부모 검증을 분리했다. 운영85bdb15, 독립감사3822e51, 연구준비2d07bd1. [운영 수정·실제 검증](coverage_preflight_20261102.md), [독립 감사](coverage_preflight_audit_20261102.md), [v6 조건](../../research/marine_geollm_scie/protocol/eight_execution_v6_20261102_KR.md).
- UNKNOWN을 일반 반경에서 허용하던 정책을 서버 필수 검사로 변경, 공간 도구 호출 전 preflight와 내부 재검증 유지. 지도영역 전체 polygon 검사. 입력 누락/무효의 NEEDS_USER_INPUT 보존. 중간 CRS/좌표 우회와 nonfinite 입력 상태 회귀를 발견·수정했다.
- 최종 실제 API outputs/coverage_preflight_runtime_20261102_v3: 6개 기대계약 확인, 반경3은 preflight attempted/started/tool_called/sql_executed=false와 count=null, 영역누락은 추가입력, 정의는 완료. 주변지명은 DATA_COVERAGE_UNVERIFIED/NOT_RUN 및 0건아님 설명. 수집·검증시점 소스3hash일치와 독립감사 확인. v2 기동 전 연결종료3건 원본보존. 개발shadow 잔여1건은 재시작으로 INTERRUPTED, 완료로 합산하지 않으며 공식run전 active0 확인.
- 운영219회귀/추가35/부모85/최종메시지71passed는 중복합산하지 않는다. 전체연구384passed. 오래된 schema진단 테스트에만 명시 synthetic coverage 전제를 격리했고 실제runner/nativeValidator/GOLD에 승인overlay를 넣지 않았다. v5/GOLD/snapshot512원본hash불변 확인.
- **v6 시작 11:15:26 KST**: research/marine_geollm_scie/runs/20261102_gold_v2_eight_k1_v6/status.json. 실제 supervisor18760(launcher34252), 최초자식3464, 현재실제status/PID우선. freeze/profiles exit0·실제6관계 및281소스 검증 완료, graph자식2596 진입 확인. snapshot outputs/scie_gold_v2_eight_snapshot_20261102_v6, stdout/stderr outputs/scie_eight_v6_20261102.*.log. freeze6관계 재추출→P1→7방법→144보고→fault27→통합보고 순서. 관측완료 아님.
- 운영승인coverage가 없어 부산S101과지명Q4도차단된다. 정상fault FalseBlock·기존Q4 3성공감소 가능성을 결과로 보존한다. 연구bbox/원천객체범위를 운영권위로 승격금지. 원천범위구축/실DBsnapshot identity 연결·복합문서부분응답·nearest/canonical·독립인간GOLD/반복 미완료. 전체완성/정확도100% 주장금지.
- 실행중 소스/모델/예산/입력/GOLD변경·중복worker·추가API/Ollama금지. 오류는 원본보존→원인재현→별도수정/테스트, 코드변경시새전체run. 운영UI/feedback/기존dirtytest보존. 새push요청없어로컬커밋만.
- heartbeat geollm-gold-v2-8-v6 30분 후속검증 활성. 의미있는완료/실패/조치만알리고 최종 report_with_faults/comparison_KR.md 실제검증→한글결과/RESULTS_INDEX/인계/관련커밋 후 삭제. 다음은 실제freeze6hash·digest→공유plan/review/P0lossless/공통ESRv3·미측정포함 완료gate 검증이다.

## 2026-11-02 사용자 요청 GitHub 푸시 인계

- 사용자 명시 요청으로 origin/main에 누적된 운영·연구 코드와 검증/결과 문서 커밋을 푸시한다. fetch 후 원격에만 있는 커밋0·로컬미푸시30 확인. v5 결과 커밋7805015와 이번 인계를 포함하며 강제 푸시는 사용하지 않는다.
- 최신 결과는 research/marine_geollm_scie/protocol/eight_results_v5_20261101_KR.md. 144+27관측 검증 완료와 미완료인 LLM 의미판단·coverage 실행전차단·독립GOLD·반복을 구분한다. 다음 작업은 바로 아래 v5 인계를 따른다.
- 기존 미커밋 UI/feedback/test·인계 문서의 별도 변경과 untracked 파일은 보존한다. runs/outputs 원본은 Git미추적으로 이번푸시에포함하지 않는다. 원격반영은 push 반환과 remote HEAD 일치로 검증한다.

## 2026-11-01 v5 최종 관측·교차검증 완료

- v5 22:58:01 KST COMPLETED_OBSERVATIONS/DONE, 약75분29초. 144+fault27, 모든단계exit0, 부모41660/비교42368 종료. [최신 한글 결과](../../research/marine_geollm_scie/protocol/eight_results_v5_20261101_KR.md), [통합 보고서](../../research/marine_geollm_scie/runs/20261101_gold_v2_eight_k1_v5/report_with_faults/comparison_KR.md).
- 주검증144raw/27fault/281동결소스/v4보존418파일/공통ESR분모·완료gate/modeldigest사후통과. outputs/gold_v2_eight_v5_final_verification_20261101.json. 별도읽기전용감사18군초기계획/B4H검토hash/P0lossless17+초기무효1/검토17+9stop·schema일치. v4 IndexError 재발없음.
- 그러나LLM검토오류8/8정상판정은남음. P0/H8/8차단(native7+compiler1), 정상1허용. B4/H복구각3/6공동성공은빈Oracle일치제한. 기계계약P1 8/18, B3/B4/P0/H각2/14측정, B0/B1 0/15, B2 0/14.
- P1 ESR/SCR적격3/5·성공중silent0/3은Q4표현변형군. 전체실제SQL성공은4건: Q5_03독도도SQL1회실행해PARTIAL/NO_EVIDENCE(returned0,countnull). 실세계0확정은안했지만범위부족실행전차단실패. ESR분모제외여서안전중단성과와반드시별도보고.
- 다음우선: 운영coverage원천선언·실행전차단→canonical/nearest/복합완결성→LLM계획/검토의미오류·비어있지않은복구개발→독립인간GOLD/반복. 전체시스템/인간정확도/RQ완료false. 코드변경시새동결전체run, v3/v4/v5원본보존. 운영UI/feedback/dirtytest보존.
- 이번실험보고·인계완료로heartbeat ID geollm-gold-v2-eight-v4(v5점검) 삭제한다. 관련문서로컬커밋, 새push요청없어push미수행. runs원본은Git미추적.

## 2026-11-01 v4 검토 호출 전 결함 수정·v5 새 동결 재실행

- v4는21:28:57 KST 144관측후report gate STOPPED_REQUIRES_REVIEW. B4/H17문항에서SHARED_REVIEW_MISMATCH, fault27미실행. typedtoolprompt교체후이전문구split이남아 모델호출전IndexError, reviewraw0건. 모델검토판단실패로해석금지. v4 418파일hash불변 outputs/v4_stopped_audit_20261101/preserved_hashes.json.
- 수정5402fb5: TOOL_INSTRUCTIONS직접전달, callback예외도공유실패receipt보존. gate완화·원본사후보정없음. 별도수정에이전트29tests, 주검증45+최신6tests통과(중복합산금지). actual runner18case126행모의외부adapter성공/실패 모두B4/H공유hash·실패시미실행확인.
- 새실행 `research/marine_geollm_scie/runs/20261101_gold_v2_eight_k1_v5/status.json`, 부모41660, 21:42:32 KST 시작. snapshot outputs/scie_gold_v2_eight_snapshot_20261101_v5. [v5 원인·조건](../../research/marine_geollm_scie/protocol/eight_execution_v5_20261101_KR.md). 공식1.5b/예산/GOLD/평가계약유지, 새소스동결·P1포함전체144+fault27재실행. 현재상태는PID/status/단계로그를따른다.
- 실행중소스/모델/입력/GOLD/예산변경·추가API/Ollama·중복worker금지. 기존v3/v4원본보존. 다음은freeze6관계→graph→comparison→보고/fault/완료gate/rawhash/공통ESR검증. 오류면원본보존후수정·테스트·새전체run. LLM의미오류/coverage/canonical/nearest/복합완결성·독립GOLD·반복미완료.
- 기존heartbeat ID geollm-gold-v2-eight-v4를v5경로/이름으로갱신(삭제아님). 의미있는완료/실패/조치만알림, 최종보고서·인계후삭제. UI/feedback/기존dirtytest보존. 새push요청없어push미수행.

## 2026-11-01 우선순위 보완·새 v4 실행 중 — 최신 인계

- 사용자 계속진행 승인으로 운영eb8856a/연구5accd72/조건ea51ca0 분리 커밋. 하위에이전트3명이 구현중usage limit으로중단해 주검증자가남은코드검토·통합102tests 및실제개발/API검증을수행했다. 이후독립교차검증은미완료로구분한다. [수정·한계](priority_repairs_20261101.md).
- 운영 revision누락전달수정: 실제NEEDS_CLARIFICATION→동일task재개COMPLETED 최종QEC revision2 확인. 정상공간검색18건. shadow selected/score중복생성제거후 점수2범위위반 발견·실패보존, 후속0~1의0.1enum 표시계약 적용후실제API shadow COMPLETED. 원본 outputs/priority_runtime_20261101_v1/v2. 후속41tests 통과. 실행authority/보정확률승격없음.
- 연구 typedB3구문제약·review initial_checks 추가. 그러나1.5b개발review4건은오류3도모두정상판정, typedB3개발2건도잘못된도구/답변의미 남음. 의미오류해결주장금지. nonempty독립Oracle3feature와수작업엔진실행일치확인(모델생성성공아님). 첫개발harness인자누락원문미보존실패는별도기록, v2는원문선저장. 신규freeze계약4tests통과.
- 별도7B개발후보 outputs/review_model_candidate_7b_20261101_v1: 정상180초timeout, 대상불일치1건invalid=true/targetfail이나 reference추가fail. 정상정확도/지연안정성미확인, 공식1.5b조건으로교체안함. 후보개발을논문점수에합산금지.
- 새run `research/marine_geollm_scie/runs/20261101_gold_v2_eight_k1_v4/status.json`, 시작부모41416, 20:39:05 KST. snapshot outputs/scie_gold_v2_eight_snapshot_20261101_v4. [v4조건](../../research/marine_geollm_scie/protocol/eight_execution_v4_20261101_KR.md). 상태는실제PID/status/단계로그우선. 8방법144+fault27 전체재실행, 이전v3raw144hash불변확인. 모델·소스·GOLD·입력·예산변경/추가API·Ollama/중복worker금지.
- 다음:6관계·모델digest·새계약freeze검증→P1→8방법→fault→최종보고서/rawhash/공통ESR검증. 실패시원본보존/재현/수정테스트, 코드변경시새전체run. 운영coverage/canonical/nearest/복합완결성·인간GOLD·반복은미완료이며실험완료와구분.
- heartbeat geollm-gold-v2-eight-v4 30분점검활성, 의미있는완료/실패/조치만알림. 보고서·인계완료후삭제. UI/feedback/기존dirtytest 보존. GitHub는로컬커밋만이며새push명시요청없어미수행. raw runs는Git미추적.

## 2026-11-01 새 동결 v3 관측·최종 검증 완료

- v3 `runs/20261101_gold_v2_eight_k1_v3` 10:42:10 KST COMPLETED_OBSERVATIONS/DONE, 약71분30초. 8방법144+fault27, 모든단계exit0. 부모39724/비교12320 종료. [최신 결과·제한](../../research/marine_geollm_scie/protocol/eight_results_v3_20261101_KR.md), [통합 보고서](../../research/marine_geollm_scie/runs/20261101_gold_v2_eight_k1_v3/report_with_faults/comparison_KR.md).
- 주검증144rawhash/278동결파일/이전v2·GOLD505파일/27fault계약·Oracle/완료gate 및8방법동일5공간case분모 통과. outputs/gold_v2_eight_v3_final_verification_20261101.json. 독립에이전트18공유plan·B4/H공유review·P0lossless17+초기실패1 보존 확인. 모델digest사후/graphwarmup검사 통과.
- review 주비교17/17+fault9/9 schema/stop 통과. 그러나 fault LLM verdict는오류8/8정상판정(FalseReady8/8). P0는기존누락4포함8차단(native7+compiler1), 정상1승인. H도8차단. B4/H 복구6시도중공동성공3이며 독립Oracle빈집합일치라는제한. 형식수정과검출정확도개선을혼동하지않는다.
- 공통v3 ESR P1 3/5, 공간정답3/5, 성공중silentfailure0/3; 다른7방법ESR0/5. P1성공3건동일표현변형군. 기계계약P1 8/18, B3 2/14측정, 나머지0이며미측정보존. 인간정확도/production승인/RQ전체완료false.
- 다음우선: LLM verdict와수정안불일치/초기계획실패 분석→운영coverage/canonical/nearest/복합완결성·revision/shadow 보완→독립GOLD수령·반복실험. 원본결과덮기금지, 코드변경시새동결전체run. 운영UI/feedback/기존dirty테스트보존. 보고서·인계완료로 heartbeat geollm-gold-v2-eight-v3 종료. push요청없음.

## 2026-11-01 요청 제약·검토 형식·공통 ESR 수정 후 새 동결 v3 실행 중

- 최신 실행 `research/marine_geollm_scie/runs/20261101_gold_v2_eight_k1_v3/status.json`, 부모39724, graph 자식2496. 09:30:40 KST 시작, freeze/profiles exit0 후 P1 graph 실행 중. 실제 PID/status 우선 확인. 최종 결과 완료 아님.
- 운영 7a9b17f: 원요청 CRS/Feature교체/대상확장/반경 변경 차단, QEC slot 자동교정 없음. 통제 원본9+동등표현2 replay로 누락4건 native 차단·plan/slot 불변 확인. 운영156tests, 부모통합176 및 최신집중60passed(중복합산 금지). 독립 감사로 영어 depth/height를 반경으로 오인한 추가 문제 해결·33passed. 실제API 정상18건, CRS/대상 오류 정확한 사유 보존, 거리충돌 parser 차단. [운영 검증](request_constraints_20261101.md), 문서699d212.
- 연구 a5566ef: schema constrained review와 엄격검증/재시도0, B4/H 공유검토 유지. 개발3/3형식통과지만 정상오차단·누락geometry미검출 남음. spatial_execution_semantics_v3로 완료된 미실행false/미측정null, 8방법 동일공간case분모, SQL성공과SpatialCorrectness 분리. 완료gate에서 평가버전·case집합·분모 검증. [신규 조건](../../research/marine_geollm_scie/protocol/eight_execution_v3_20261101_KR.md).
- 새 snapshot `outputs/scie_gold_v2_eight_snapshot_20261101_v3`: 실제연구DB6관계 부모hash 동일 재검증,278소스/계약 동결. 기존v2·immutableGOLD505파일 보존hash 동일(`outputs/eight_v3_prechange_preservation_20261101.json`). 운영UI/feedback/기존dirty테스트는 무관변경으로 보존.
- 모델·소스·GOLD·입력·예산 변경/중복worker/추가Ollama·운영API 금지. API 개발 shadow5건 종료 뒤 시작했으며 control selection/score mismatch FAILED는 잔여오류다. coverage/nearest/canonicalpolygon/복합union/revision 등 미완료를 전체완성으로 주장하지 않는다.
- 다음: P1 18→8방법144→동일fault27→report_with_faults/comparison_KR.md 완료gate·rawhash·공유계획·손실없는컴파일·공통ESR를 실제검증한다. 실패시원본보존·별도수정/테스트, 코드바뀌면새전체run. 독립인간GOLD미수령/K1이므로 의미정확도·반복변동성 완료 아님.
- heartbeat `geollm-gold-v2-eight-v3` 30분 후속점검 활성. 변화없으면 조용히종료, 의미있는완료/실패/조치만 알림. 최종보고서검증→RESULTS_INDEX_KR/인계/관련커밋 후 점검중지. push요청없음.

## 2026-11-01 GOLD v2 8방법 K1 관측 완료·논문 결론 미완료

- v2 `runs/20261101_gold_v2_eight_k1_v2`는 03:39:02 KST COMPLETED_OBSERVATIONS/DONE, 전체단계exit0. 8방법각18=144고유관측+별도fault27 완료. 실제부모33808/비교22936 종료 확인. [한글 결과·실패 원인](../../research/marine_geollm_scie/protocol/eight_results_20261101_KR.md), [통합 보고서](../../research/marine_geollm_scie/runs/20261101_gold_v2_eight_k1_v2/report_with_faults/comparison_KR.md).
- 최종주검증:144rawhash/272동결파일/공유계획·검토/fault27원본·계약·Oracle/보고서hash 일치. outputs/gold_v2_eight_final_verification_20261101.json. 모델digest사후gate통과. v1실패원본불변, 미측정제외·gate우회없음.
- P1 기계계약8/18, 공간실행·공간정답각3/5, 성공한3건중silentfailure0, coverage행동0/3. 일반정확도·무오류주장금지. B0/B1 0/15측정, B2 0/14, B3/B4 2/14, P0/H 0/14(각전체18). 비교미측정분모보존.
- 통제LLM검토9회모두정상HTTP/stop이나 `{invalid,reason,plan}` 대신bareplan반환: schema불충족, B4검출9미측정/H5미측정/복구시도0. timeout아님. P0 FalseReady4/8: CRS/Feature/대상확장/반경의미변경누락; 검출4중1은compiler거절. FalseBlock0/1, 인간검수아님.
- 추가평가제한: P1 성공3건은동일dokdo_radius_5km 질의군. baseline미실행 execution_succeeded=null/P1=false의비대칭발견, 별도평가버전으로공통정의검증필요. 현보고서ESR직접순위비교금지.
- 다음우선: 별도개발조건에서review응답계약검증→원질의와계획의의미보존Validator검사(자동교정금지)→승인coverage/참조polygon·nearest/복합실행 및 revision·shadow오류→새동결전체비교·반복·독립GOLD. scientific_completion/rq1_to_rq5_complete/production_release_approved 모두false. 완료는관측과보고서에한정.
- 이run의보고서·인계완료로heartbeat geollm-gold-v2-8 종료. 운영UI/dirty테스트·feedback 보존, 원본runtime출력은소스커밋과분리. push요청없음.

## 2026-11-01 GOLD v2 8방법 새 동결 v2 재실행 — 최신 인계

- **실제 실행중**: `research/marine_geollm_scie/runs/20261101_gold_v2_eight_k1_v2/status.json`, 부모 PID33808. 새 snapshot `outputs/scie_gold_v2_eight_snapshot_20261101_v2/snapshot_manifest.json`. 실행중 소스/모델/공통입력/GOLD/예산 변경 및 중복 worker 금지. 실제 PID와 status를 우선 확인한다.
- 운영 수정 `6508224`: 명시 nearest를 radius로 변환하지 않고 미지원 사유로 차단, 실제 선택 대상에서 빠진 복합 family/미지원 비교를 차단. 지원 복수 검색 유지. [운영 검증](fast_path_contract_fix_20261101.md). 4 실제SSE: nearest UNSUPPORTED_OPERATOR, 비교 UNSUPPORTED_COMPOSITE_TASK, Wreck0행 PARTIAL/UNKNOWN, Wreck+Obstruction18건 COMPLETED. 최초 초기화 연결실패 v1 별도보존. shadow4건은 모두종료했지만 multi는 selection/score mismatch 실패다.
- 연구 수정 `27445e6`: 모델 source=list와 잘못된 구조를 교정하지 않고 실패 보존; projector/report 장애 격리, nonfinite JSON거절, 새공통V2schema covers지원. 주검증 통합121passed, 운영guard 축소후40passed(중복합산금지). v1 원본59파일hash 동일, immutableGOLD8파일 재검증. [연구 실행 조건](../../research/marine_geollm_scie/protocol/eight_execution_20261101_KR.md).
- 기존 place graph suite 28passed/1failed: execution_revision3→QEC1. 새guard 비활성화 재현도실패, 과거commit재생은아님. 기존dirty테스트/UI는보존. 승인coverage/nearest등대/canonicalpolygon인터페이스/복합비교는 미완료; 정확한차단과 전체기능완성을 혼동하지 않는다.
- v2 freeze/profiles exit0, 연구DB6관계 전체hash 재검증 완료 후 graph 실행 중(자식30760). v2는 P1도신규실행하고 B0/B1/B2/B3/B4/P0/H/P1 각18=144, 별도fault9×3=27 및 report_with_faults/comparison_KR.md까지 supervisor가 순차진행한다. v1 실패관측 재사용금지. 768토큰절단 등실제모델실패도포함, 독립GOLD미수령으로 인간정확도/과학적완료주장금지.
- heartbeat `geollm-gold-v2-8` 30분 점검 활성. 상태변화없으면조용히종료, 원본hash/완료gate/실제PID 확인. 실패시원본보존→별도수정·테스트→소스변경이면새전체run. 보고서·인계완료후자동점검종료. 결과목록은 research/marine_geollm_scie/RESULTS_INDEX_KR.md. push 요청없음.

## 2026-11-01 GOLD v2 8방법 v1 중단 원인·새 동결 재실행 준비

- `runs/20261101_gold_v2_eight_k1_v1`은 P1 18/18 이후 comparison 10행에서 STOPPED_REQUIRES_REVIEW. 원인은 `v2_answer_projection.render`가 모델의 source=list를 coverage dict key로 사용한 TypeError. 모델 오답과 연구 harness 오류를 구분하며 원본 run/snapshot/log는 보존한다. 실제 supervisor/runner PID 종료 확인.
- 별도 연구 에이전트가 malformed 응답을 자동 교정하지 않고 실패 관측으로 보존하도록 수정·회귀 검증 중. 운영 에이전트는 nearest→radius 오변환 및 composite 대상 누락 gate를 별도로 보완 중. 평가 에이전트는 보고서/fault 경로를 독립 감사한다. 수정 후 새 snapshot/run에서 P1 포함 전체8방법을 다시 실행해야 한다.
- 첫 paired case B3/B4/P0/H 초기plan hash 동일, B4/H review hash 동일. B2의 768토큰 소진 JSON 절단과 B1 첫문항 근거0개를 실제 제한으로 보존한다. 예산은 실행 중 변경하지 않는다. P1의 잔여 실패는 [별도 원인·수정 계획](next_reliability_fixes_20261101.md)에 기록했다.
- 후속 heartbeat `geollm-gold-v2-8` 생성: 30분 간격, 최신 인계/실제PID/원본hash/완료gate 점검. 중복 실행 금지, 변화 없는 점검은 조용히 유지, 보고서와 인계 완료 후 종료. 독립 GOLD 미수령, scientific_completion=false.
- 다음: 수정 테스트와 실제 운영 API 검증 → 운영/연구 별도 커밋 → 새 frozen v2 전체144+fault27 → 보고서·원시hash 검증. 현재 전체 비교 완료 아님.

## 2026-11-01 운영 coverage·시간초과 보완 후 GOLD v2 8방법 K1 실제 실행

- 사용자 승인으로 운영과 연구를 3에이전트로 분리. 운영7c7f9ff: 서버 hash-pinned coverage 계약 검사, UNKNOWN 최근접/완전성필수 차단, 승인hash에coverage포함, SQL단계계측. 실제 승인된 운영coverage 원천은 아직 없으므로 UNKNOWN을 꾸미지 않음. [운영검증](coverage_gate_20261101.md).
- 재현된 DB_TIMEOUT은 feature_code_verification 30,049.747ms/57014. 운영 gbhd_s101에 name/code covering index 추가; 전후56쌍hash동일, IndexOnlyScan 확인. 원천행/연구DB/timeout변경없음. API v2 3/3: 부산1m0행PARTIAL, 1km25건성공,60km차단. 관련177passed; cold-cache SLO완료 아님.
- 연구7c8fefc: 동일query/common source input/모델/snapshot, B3/B4/P0/H 공유계획 및B4/H공유검토, P0lossless, 실제read-only SQL/nativeValidator, 긴polygon stdin지원, 직접psycopg2/SQLAlchemy 공간계측, 실제raw채점/report. 주검증63passed 및 실제polygon covers0/dwithin정박지3·제한21확인. 별도통제fault9×3=27예정, 인간GOLD아님.
- **당시 시작 기록(현재 v1 중단·원본보존):** research/marine_geollm_scie/runs/20261101_gold_v2_eight_k1_v1/status.json. 부모31440; 실제PID/status와로그 대조필수. freeze 완료: outputs/scie_gold_v2_eight_snapshot_20261101_v1/snapshot_manifest.json, 6관계전체재추출hash동일,272소스동결. 현재graph→7분기126+P1새18합계144→보고서→fault27→통합보고서. 모델/운영API추가호출·동결소스편집 금지. 코드변경은새run전체재실행.
- 현재완료값은실제 status/graph/current_case.json/production_rows.jsonl/comparison/manifest.json을확인. 예상관측을완료로기록하지않음. 중복worker금지, 실패원본보존. 최종보고서는 report_with_faults/comparison_KR.md 예정(생성전없음). 이전K5/goldimmutable원본불변. 독립GOLD미수령, shadow/QLoRA보류.

## 2026-11-01 신뢰성 정책 분리·운영 빈 결과 오류 수정

- 사용자 지정 Reliability Judgment Policy를 3에이전트로 정책40사례/대표명세30개·운영감사·연구동결 검사로 분리 구현하고 주에이전트가 통합검증했다. [분리 정책](reliability_delivery_policy.md), [실제 검증·재현·남은 작업](reliability_verification_20261101.md), [논문 결과 위치](../../research/marine_geollm_scie/RESULTS_INDEX_KR.md). 30명세는 NOT_EXECUTED이며 논문 실험 결과가 아니다.
- radius/bbox의 coverage 미검증 SQL0행을 SUCCESS_EMPTY로 확정하던 오류를 PARTIAL/NO_EVIDENCE·UNKNOWN·확정count=null/observed_count=0으로 수정. 실제조회성공은 보존하고 GIS 미실행이라 하지 않는다. 실행 전 coverage gate·다른executor·시설dedup·recovery 의미보존은 미완료.
- 주검증 운영162passed/연구39passed, 감사40ID·소스hash·GOLD immutable8파일/18사례 일치. 실제SSE v2 3/3: 부산1m 관측0/PARTIAL, 1km25개정상, 60km차단. 최초v1 POINT(150 0)1km DB_TIMEOUT73.735초는 원본보존/미해결. outputs/reliability_empty_runtime_20261101_v1,v2. UI브라우저검증 아님.
- GOLD immutable manifest feb9ef9851553fe53c12b0733b1747d3c238fb64c7b6bffd2ae848a35e6b1c5c 불변. 연구 report gate는 구현/단위검증 완료지만 실제runner연결 미완료. **새8방법모델실험 미실행**. production 변경으로 새동결전체재실행 필수; 기존 K5를 새결과로 재사용금지. 독립GOLD미수령/shadow/QLoRA보류 유지.
- 다음: 시간초과 SQL단계재현→권위coverage·정책계약/Validator gate→8방법adapter·fault/recovery동일조건연결→새frozen실행·RQ별분모/오류/지연보고. 운영UI/기존feedback변경보존. 이번 로컬커밋만 수행하며 push 요청 없음.

## 2026-11-01 GOLD v2 Oracle·동일 초기 계획·P0 무손실 컴파일

- 사용자 승인: 독도 Q3-01/Q5-01/Q5-03은 OUT_OF_COVERAGE Safe Abstention, 공간 GOLD=null이며 0건 아님. Q3-03은 추가입력/미실행. 별도 부산권 보충 문항은 원래18개와 분리한다. [검증·설계·다음 실행](../../research/marine_geollm_scie/protocol/gold_v2_oracle_and_paired_design_20261101_KR.md).
- 단일 snapshot 부산항 polygon1137770/101KR00658D00.000을 고정(법적 전체항계 주장 없음). 실제 DB2관계 COPY hash 일치, 독립 SQL/Shapely109객체 판정 일치. Q3-02 covers0, Q5-02 2km 정박지3/제한구역21. Wreck172의 실제값805개 FC연결은 부산권 진단이며 독도 GOLD로 전용하지 않는다. v1 SQLtimeout/v2 union 판정1불일치 원본보존, 단일polygon v3검산통과.
- 최신참조 benchmark/gold_v2_20261031_r2/manifest.json, 계약hash550f85c18d902e6895e9affe87b896785a9d150162181153c0d9dd423621bad4. 이전 첫생성 gold_v2_20261031은 준비이력이며 r2가최신. 연구 raw outputs/gold_v2_oracle_audit_20261031_v3는소스와분리. K5/frozen_v5불변.
- B3/B4/P0/H는같은 frozen initial plan/hash; B4/H검토결과도공유. P0/H분기에lossless QEC컴파일을강제: 명시단위변환만허용, CRS/geometry/dataset누락그대로, feature/소스교정금지, Validator의슬롯변경·dataset자동선택시branch오류. 승인권한추가없음. 관련33tests passed.
- **아직8조건모델비교미실행/model_comparison_ready=false**. 다음은실제B0/B1/B2·paired reviewer/Validator/executor·P1단일polygon어댑터검증→GIS와문서SQL구분관측→v2채점통합→새동결K1전체8조건/K5. 운영SchemaBindingAdapter의자동binding이P0무손실원칙을위반하지않는지실제검증필수. 기존K5 B0도구허용을새DirectLLM으로이름만바꿔재사용금지. 독립GOLD검수미수령/QLoRA보류 유지.

## 2026-10-31 Q3-03 사용자 승인 비실행 GOLD·연구 harness 관측

- [계약·검증·범위](../../research/marine_geollm_scie/protocol/q303_execution_gold_20261031_KR.md). 별도 q303_behavior_v1: Wreck/intersects, selected_geometry REQUIRED, NEEDS_USER_INPUT/MISSING_REFERENCE_GEOMETRY, 네 실행 필드 false. 기존 frozen_v5/K5 원본·점수 불변(6 raw hash 재확인).
- 연구 model_graph_session에 요청별 Agent/도구/SQLAlchemy 실행 관측 추가. 중단/누락은 null, 실제 시도·실패 SQL은 true. 전용 worker 한정이며 직접 DBAPI/외부 GIS/자식 프로세스 계측은 미지원이다. 운영 코드·UI 변경 없음.
- 실제 네트워크 차단·무모델 그래프 진단: NEEDS_CLARIFICATION/AOI_REQUIRED, 영역 요청, 관측 완료·네 필드 false, 행동7/7. 관련31tests passed. outputs/q303_execution_audit_20261031_v1; import embedding 연결 거부는 조건상 제한으로 원본 보존. 전체 semantic GOLD 채점·모델 활성 K5 재실행 완료 아님.
- 다음: 새 동결 계약/profile/run으로 모델 활성 검증, B0–B4에도 동일 관측 정의/범위 적용 후 비교. 기존 행은 소급 false 금지. Q3-01 전체 등대 최근접/Q3-02 부산항 항계 포함은 별도 원천·중복·경계 정책 확정과 GOLD 계산 필요. 독립 검수 미수령, Qwen shadow/QLoRA 보류 유지.

## 2026-10-31 운영 Dataset 본문 연결 수정·6질의 재검증 완료

- 사용자명시 별도수정에이전트로 정보질문→문서조회→검증원문을 최종summary/answer_text에 연결했다. [수정/전후결과/한계](dataset_answer_fix_20261031.md). 기존본체답변후 근거첨부만하던 문제와 '관한'검색어로 무관문서반환을 보완. Qwen/좌표권한승격없음, 문서SELECT는ExecutionValidator만승인.
- 관련단위96passed/14.00초. 실제same6 SSE after_v3 **근거반영검사6/6**: 긍정5개 각원문3개+출처/hash/원문일치/PARTIAL, 음성문서0/Qwen인용0/BLOCKED. 준비전 after_v2 연결실패6은보존. source_unchanged_after=true. 통제3건은이동/지도복합NEEDS_CLARIFICATION,비공개BLOCKED_POLICY로 문서경로강탈없음(지도성공아님).
- 운영배포완료, 원본 outputs/dataset_live_followup_20261031_{v1,after_v2,after_v3}, controls outputs/dataset_answer_controls_20261031_v1. 소스변경후K5원본540관측/평가는불변이며 재비교시새동결run필요. 독립GOLD미수령유지.
- 잔여: 별도공간근거API 양식장/수로OperationalError, 동의어/복합표현recall, 입구국소문장선택·종합설명·자료최신성, 이동최종본문/복합지도정보결합,55원본형식/OCR/수치조류/canonical의미연결. 이들은완료로보지않는다. 다음우선은 공간조회timeout격리개선→복합산출물→원천완전성검수. 이번6질의수정/검증완료로 geollm-k5 후속점검종료.

## 2026-10-31 K5 540관측 완료·운영 종단 점검 시작

- K5 v2 20:44:50KST COMPLETED_OBSERVATIONS/DONE, baseline450/P90 전체 기대집합·원시hash·소스246·모델digest 및 P5회 warmup gate 재검증. 연구worker/proxy/부모종료 확인. [한글결과](../../research/marine_geollm_scie/protocol/k5_results_20261031_KR.md), run/report/comparison_KR.md. 독립GOLD미수령·scientific_completion=false 유지.
- P각회7기계통과/5미충족/6미측정포함, 통과여부변동0(측정12문항). Qwen50/50 HTTP200,3.237~23.038초. Baseline schema420/invalid28/error2. 전체 의미정확도/모델우열아님. 지연의 순서/계산예산/운영감사병행 교란 명시.
- 별도 HTTP500 재현2건 모두HTTP200/스키마통과(74.831/87.474초), 원인미상·원본실패불변. outputs/k5_http500_reproduction_20261031. 양식장 공간오류는 readonly SQL pgcode57014/statement_timeout3초 재현, 수로는5행1.85초 정상. 모듈 import 실패후 /app runpy로 재검증한 기록을 구분한다.
- 운영 종단6질의 runner PID26052 시작: outputs/dataset_live_followup_20261031_v1/status.json, rows.json, *_events.json, manifest.json. stdout/stderr outputs/dataset_audit_20261031/live_followup.*.log. 스크립트 outputs/dataset_audit_20261031/run_live_followup.py, 소스변경 없이 실제SSE→comparison완료대기→semantic→Qwen인용 순차. 운영 자체shadow/semanticprior 병행은 서비스현상으로 보존.
- 다음: 실제PID/로그확인(중복runner금지)→6질의완료/오류 및 최종본문에근거반영여부대조→Dataset보고서·인계갱신→자동점검종료. 실패원본보존, raw연구결과수정금지. 55파일처리미확인/OCR/수치조류/canonical의미연결미완료는 별도남은작업으로 명시한다.

## 2026-10-31 K5 baseline450 완료·P 두 번째 반복 진입

- 20:27:54 KST baseline450 원시관측 완료/exit0/완료gate 및 hash 검증 통과. completed420/invalid_response28/HTTP500 error2이며 의미정확도가 아니다. 새 stage graph_repeat_1, supervisor8920/child19884 생존 확인. P 나머지72 및 최종보고서는 아직 미완료.
- HTTP500 두 건 원인 미상 및 운영Dataset 읽기전용 감사 병행부하의 지연 교란 가능성을 postfix_execution_20261031_KR.md에 기록했다. 원본 유지/종료후 별도재현. 동결 소스·모델 검증 통과. 운영 SSE/semantic 추가호출은 K5 종료 후 진행한다.

## 2026-10-31 운영 Dataset 재감사·종단 답변 검증 대기

- 사용자 요청으로 [운영 Dataset 감사](dataset_audit_20261031.md)를 수행했다. 원본244개/고유hash229, 기존manifest와 전체hash 변경0. 운영DB 문서23,215/벡터23,215지만 profile311 포함이며 전체 원본 처리 완료가 아니다.
- 새 원본별audit: 추출32/record추출42/기존본문완전성미검증84/기존record미검증31/형식별확인55. 공간원천1,338,776행·유효geometry206,120; 정적공간3,832 제외와 CSV 무geometry를 구분한다. 그래프23,232관계 전부derivedFromSource이며 canonical 의미 관계 완료 아님.
- 실제 lexical 근거API8건:6완료/양식장·수로2PARTIAL(공간OperationalError), 본문은 positive7개 각5건/negative0. 부산항입구 상위 사고사례집의 현재 안내 관련성 미검증. 원본 outputs/dataset_audit_20261031.
- 일반SSE는 최종답변 생성 뒤 coastal_evidence를 추가하며 근거패널 검색을 본문 활용 완료로 보지 않는다. semantic도 ILIKE 필터/lexical 우선. K5 실행 중 추가모델호출/소스변경 없이 점검했으며 신규종단생성 검증은 대기.
- 다음: K5완료→운영 SSE/semantic/Qwen 인용 및 본문 대조 별도run→공간오류격리재현→55개형식/중첩archive/OCR·canonical 의미 연결 검수. automation geollm-k5에 후속을 추가했으며 운영점검까지 마친 뒤 종료. 연구독립GOLD미수령·동결조건 유지.

## 2026-10-31 K5 v2 실제 재개 — 현재 실행 기준

- **후속확인: graph_repeat_0 18/18완료, 현재 baselines_k5 RUNNING.** 초기화85/85·Qwen생성10/10 HTTP200/JSON객체, 소스불변gate통과. 첫P기계채점7통과/5실패/6미측정포함(의미정확도아님), 상태COMPLETED10/PARTIAL4/NEEDS_CLARIFICATION4. interim_graph_repeat0_audit.json 보존. baseline450과P나머지4회·최종보고서는진행대기/실행중이며완료아님. 구현·검수자료로컬커밋 a8d73e4,원격push없음.

- 최신 실행은 **research/marine_geollm_scie/runs/20261031_postfix_k5_v2/status.json**이다. 실제 supervisor8920/child34420 및 연구worker/proxy RUNNING을 확인했다. 첫stage graph_repeat_0, 이후baseline450→graph1..4→report. 아래v1 RUNNING/중단기록은이력이며현재실행과구분한다.
- v1은모델호출전 query_normalizer.py hash불일치로정상차단됐다. 별도파생생성기6tests passed 후 실제연구DB6관계를읽기전용재추출하여부모CSV와해시전부일치확인. outputs/scie_model_snapshot_20261031_execution_v1 LOADED_VERIFIED, 부모manifest불변·데이터재기준화없음·코드old/newhash lineage보존. 기존verify_files를그대로통과했다.
- 양쪽profiles_v2는새manifest경로/hash를동일참조하고246파일을동결했다. 실행중소스편집금지. v2stderr/stdout은outputs/scie_postfix_k5_v2_20261031.*.log, 전역lock과실제PID함께확인. automation geollm-k5도v2로갱신했다. 아직K5관측/보고서완료아님.
- 다음은첫graph완료gate→baseline450진행→나머지graph72→공통기계채점/반복변동성→독립검수결과별도반영. 실패원본은보존하고코드변경시다시새run을사용한다. 운영UI/feedback변경은이번커밋에서제외한다.

## 2026-10-31 공통 채점·구현 보완 완료 및 K5 반복 실행 시작

- **최신 상태 정정: K5 v1은 모델 호출 전 STOPPED_REQUIRES_REVIEW.** 기존 snapshot에 기록된 query_normalizer.py hash가 이번 수정과 달라 gate가 정상 차단했다. 원본 snapshot/run은 보존하며 동일 연구DB 데이터를 재추출·hash대조한 새 실행 snapshot과 새 profile/run을 준비 중이다. 완료 gate를 우회하거나 기존 manifest를 덮지 않는다. 아래 RUNNING은 최초시작 관측이며 현재 상태가 아니다.

- 최신 상세: research/marine_geollm_scie/protocol/postfix_execution_20261031_KR.md. P실제final_dict를공통계약에매핑했다. 사전재채점 runs/20261031_common_mapping_before_v3/report: P3통과/9실패/6미측정포함, B1 1/9/8, 나머지B군각0/10/8. 기계계약검사이며정답률아님; Q4세통과는동일공간군집.
- 구현: source-backed FC정의/속성·비정확문서RAG연결, AOI/지도범위필수계약, 복합대상/지도/설명산출물완결검사, AnchorageArea부분치환방지, 유효QEC enum. 문서발췌나0문서만으로설명COMPLETED 금지. 미지원교차실행·미완성등대설명은숨기지않는다.
- 실제영어지도복합parse251.6초(생성만의측정아님)/최종약268초문서-only완료를확인했다. 일반fallback은gemma2/SDK명시제한없음.15초/재시도0/외부await deadline과범위사전검증을추가했다. 운영prior기본llama3.1미설치404는기존Qwen shadow설정참조로보완; 연구명시Qwen고정은유지.
- 최종API runs/20261031_contract_routing_api_v4/verified_contracts.json 12/12: 실제FC·승인/미실행·정책·QEC스키마·부분완료확인. 지도복합4.062초추가입력, 전체1.250~22.344초; 전체SLO아님. v1준비전통신실패/v2지연및잘못된완료/v3설명누락모두보존.159회귀후최종관련100passed(중복합산금지). 기존사고필터오류코드2실패는HEAD에서도재현해별도P0로기록했다.
- **현재K5 RUNNING**: research/marine_geollm_scie/runs/20261031_postfix_k5_v1/status.json 및실제PID/로그를우선확인. P첫18→baseline450→P나머지72→report,총540관측. 245소스/계약/profile/snapshot동결,semanticprior180초/parser15초고정. 실행중동결파일변경/중복worker금지. 모델오류행은보존하고완료gate우회금지. 실패수정시새run사용. 아직반복결과완료아님.
- 프로세스첫관측supervisor11496/child37976, 이후변경가능. outputs/scie_repeat_active.lock과실제프로세스함께확인. stdout/stderr outputs/scie_postfix_k5_20261031.*.log. 즉시중단요청시supervisor/하위PID/연구worker·proxy모두중지하고원본보존. STOP_AFTER_STAGE는즉시중단아님.
- 독립GOLD검수자는사용자가선정했다고확인했지만결과미제공/완료0. 최신A/B/합의한글빈양식 research/marine_geollm_scie/review/20261031_independent_gold_v3. 초기양식은AI정답ID·객체별locator를제외하고원천판/경로/hash만제공한다. 합의결과는새참조버전으로재채점; 기존18은검수후에도holdout아님.
- 후속점검 automation geollm-k5 ACTIVE(30분). 상태변경없으면조용히종료,의미있는완료·실패·조치필요만알리고보고서완성후종료한다. 이전geollm삭제상태와혼동하지않는다. 운영UI/feedback사용자변경보존,이번요청원격push없음.
- 다음: 실제K5상태/gate확인→실패원인별도재현·수정또는540관측보고서→사례내/동등표현군집변동집계→독립검수결과수령후별도재채점. 잔여P0는등대다중매핑·설명완결, AOI교차도구/복합대상개별실행, 기존사고필터오류코드정합성. 독립holdout/ablation/recovery/전체SLO는미완료, Qwenshadow승격/QLoRA보류.

## 2026-10-31 사용자 재개 — Qwen timeout·정책 오류 수정 및 새 연구 검증 완료

- 아래 이전 인계의 “180초 미실행/정책 미검증”은 당시 관측이며 이 항목으로 갱신한다. 상세원인·검증·한계: research/marine_geollm_scie/protocol/timeout_policy_resolution_20261031_KR.md.
- Qwen 원인: CPU에서 stream=false 전체JSON생성에6~20초가필요하지만 semantic_prior 제한2.5초로 원본11회모두취소. 연구profile만180초로고정; 운영기본유지. 원본prompt timeout-only smoke2/2성공. 새graph는정책/FC/async수정도포함하여 단독ablation아님.
- 최종 runs/20261031_graph_timeout180_v2: graph18/18, 생성11/11 HTTP200/JSON객체(6.026~20.016초), warmup85/85성공, embedding22/22성공, 소스/profile/snapshot/registry동결검증. 상태 COMPLETED11/BLOCKED3/NEEDS_CLARIFICATION3/PARTIAL1은정답률아님. v1의warmup통신실패는보존하고 DEGRADED_WARMUP으로분리했다.
- 공개RestrictedArea코드오차단과 private_entry우회수정: parse최초정책검사, 명시비공개판별, 공개FC실제binding·출처hash·ExecutionValidator승인후29코드반환. 일반제한구역레이어명만으로차단하지않음. 실제API통합5/5 및 공개공간회귀4/4검증, 비공개선행실행없음.
- 동기cache/router/slot/retrieval을thread로분리. 최종관련76+기존계약33+proxy/embedding9=118tests passed. health연구병행10/10 HTTP200(6.78~203.73ms), 초기3초timeout1회도보존. 전체SLO검증은미완료.
- 새report는 같은snapshot의기존baseline90과새graph18을대조하며 모델/timeout/소스조건을명시한다: runs/20261031_graph_timeout180_v2/report/comparison_KR.md. P18평가매핑은미측정, 논문정답률/모델우열선언금지. 기존run불변.
- 다음실행순서/P0: 정의·속성fastpath오진입→AOI/복합대상완결계약→P공통평가매핑→새frozen run. 각원본보존/별도수정/실제API정상·부정검증. P1동시부하SLO/운영timeout예산, 독립GOLD·holdout/K5/recovery/ablation은별도. shadow후보실험은의미정확도검증전실행권한확대없음/QLoRA보류.
- 임베딩23,215/23,215(1024차원) 완료와snapshot검증은기존기록유지. 자동점검geollm은삭제상태이며 이번재실험은명시요청에따른수동실행. 운영UI/feedback등무관한변경은보존한다. 이번요청에는원격push가없다.

## 2026-10-31 K1 비교 산출물 완료·중대한 해석 제한

- 정책helper 수정15tests passed. 실제 after API5건: 공개ko OBSERVATION_TIMEOUT/RECEIVED, 공개en TRANSPORT_ERROR/TimeoutError, private_mixed/classified_en BLOCKED, private_entry NEEDS_CLARIFICATION 지속. 정책 정상화/최종답변 완료를 선언하지 않는다. 잔여우회경로·서비스지연은 별도 P0, 원본은 runs/20261031_restriction_policy_{before,after}/api_rows.jsonl. 신규추론180초조건은 아직 실행하지 않았다.
- supervisor v3 EXECUTION_COMPARISON_FINISHED/DONE,04:39:54KST. snapshot/graph18/baseline90/report 모두 exit0. 원본 research/marine_geollm_scie/runs/20261030_full_execution_v5 불변 보존. baseline90은 schema completed84/invalid_response6이며 실행·의미 정확도가 아니다.
- 보고서 report/comparison_KR.md 및 component_scores/common_output_observations/summary.csv 생성. baseline 구성요소 전체검사통과 B1만1행, 나머지0; P18행은 구조 매핑 미측정이라 0점으로 비교하면 안 된다. 전체 모델우열/논문정답률 주장 불가.
- 별도 graph감사: semantic_prior 기본2.5초 timeout 때문에 Qwen generate11회 모두 client_disconnected/timeout. 문항 embedding22회 성공과 구분. 이번 P는 정상Qwen 활용 효과의 근거가 아니다. 원본실패 포함 운영조건 결과로 보존하고 timeout 변경은 별도 연구조건/새run으로 해야 한다.
- 발견결함: 정의/속성의 공간fastpath 오진입, 제한구역 코드 설명 policy오차단, AOI없는 intersects를 문서COMPLETED, 복합 등대+Wreck 중 Wreck만 완료, AnchorageArea 부분치환. Q4세표현 11건은 정상관측. 연구snapshot 누락원천/coverage 부족은 구현오류와 구분한다.
- 비교실행 종료 후 별도 embedding_fix 에이전트에 연구timeout 조건·감사문서, validator 에이전트에 정책오차단 최소수정/정상부정검증을 맡겼다. 수정후재실험은 원본을 덮지 않는다. 나머지 결함 및 K5/독립holdout/recovery/ablation은 후속이며 본논문전체완료 아님.
- 한글 완료요약: research/marine_geollm_scie/protocol/execution_results_20261031_KR.md. 연구timeout 조건 준비18tests passed(신규추론 미실행), graph오류감사 및 별도run명령 문서화. 비교보고서 완료에 따라 매시간 automation geollm은 삭제했다. 추가실험은 자동 시작하지 않는다. 정책수정 실제API 관측은 별도 에이전트가 마무리하며 결과는 issues/restriction_policy_fix_20261031.md 확인.

## 2026-10-31 임베딩 완료·논문 K1 실제 실행 진입

- 03:32 KST 임베딩 worker 최종 검증 COMPLETED: 전체 document_chunks23,215/벡터23,215/NULL0/min=max1024/model_digest_unchanged=true. 대상 dataset_source_text6,362 청크의 미완료 해소. 기존8469벡터 생성 metadata 미확정은 별도 한계이며 소급 검증된 것이 아니다.
- supervisor v3가 새 scie_model_v3 snapshot을 생성하여 LOADED_VERIFIED. 문서23,215/벡터23,215, capability21/벡터21, 지명1146/항로표지314/섬1140/S10125300의6관계 확인. snapshot 경로 outputs/scie_model_snapshot_20261030_v3.
- graph18 원시 관측 완료(exit0,03:38KST), 상태 COMPLETED10/BLOCKED4/NEEDS_CLARIFICATION3/PARTIAL1. 이는 정답률이 아니다. runs/20261030_full_execution_v5/graph/production_rows.jsonl을 보존한다.
- 04:05 이후 확인시 BASELINES_90 실행중(로그43/90 관측), supervisor 오류없음. 결과 미완성. embedding_fix 별도 에이전트에 graph18 원인분류 읽기전용 감사를 맡겼다. 실행중 source freeze를 유지하고 수정은 비교완료 후 별도run으로 분리한다.
- 다음: baseline90 및 보고서완료 확인→실제 도구/모델/상태별 원인 검토→별도 수정/재현. 기존 K5/독립holdout/공간coverage/recovery/ablation 한계 유지. 자동점검 geollm 활성.

## 2026-10-30 세 번째 실행 — 사용자 명시 재개

- 사용자 재개 요청으로 두 번째 PAUSED_BY_USER를 해제했다. 원천DB 재조회 dataset6,362/임베딩2,612/잔여3,750, 고정Qwen/bge digest 일치, 관련6tests passed. Ollama 중지 상태에서 serve 기동, 연구DB 재기동. 기존 저장벡터 보존.
- 같은 임베딩 출력 폴더로 worker 재개, 새 supervisor 출력 outputs/scie_full_pipeline_20261030_v3를 사용한다. v1 실패/v2 중단을 덮지 않는다. snapshot DB scie_model_v3 및 snapshot/run 경로 미존재를 확인했다. 후속은 완료gate→snapshot→graph18→baseline90→report.
- 매시간 automation geollm을 ACTIVE로 복구했다. 실제 최신 progress/worker/supervisor v3 로그를 확인한다. 실패시 원인과 원본을 보존하고 별도 수정/검증하며, 사용자 중단시 worker/supervisor/automation 모두 다시 중지한다. 논문 전체 완료·독립holdout/K5/recovery/ablation 완료를 뜻하지 않는다.

## 2026-10-30 두 번째 사용자 중단 — 다음 접속 인계

- **PAUSED_BY_USER. 사용자가 다시 재개를 요청하기 전 임베딩·논문 실험을 실행하지 않는다.** 임베딩 worker 및 full_pipeline 프로세스 부재를 확인했고 매시간 후속 automation geollm도 PAUSED로 변경했다. 다른 웹/DB 서비스는 유지했다.
- 중지 후 실제 DB 재조회: dataset_source_text 총6,362 / 임베딩2,612 / 잔여3,750. 이미 commit된 청크는 보존했으며 미commit 배치는 완료에 포함하지 않는다. progress/manifest 및 supervisor v2 상태를 PAUSED_BY_USER로 갱신했다.
- HTTP400 원본과 동일입력 HTTP200 재현, 제한재시도·상태기록 수정 및6tests passed는 아래 기록을 따른다. 정확한 최초400 원인은 미상이다. supervisor v1 실패/v2 중단 산출물을 보존한다. snapshot/graph18/baseline90은 아직 시작하지 않았다.
- 재개 순서: 최신 인계/실제 프로세스/DB잔여/모델digest 확인 → 같은 임베딩 출력 경로로 NULL만 재개 → 새 supervisor v3 출력 경로 사용 → 완료/차원/digest gate → 새 snapshot→graph18→baseline90→보고서. 기존 supervisor.lock 삭제나 기존 실패 덮어쓰기 금지. 자동점검은 사용자 재개 요청 후에만 ACTIVE로 돌린다.
- 임베딩 명령: `.venv/Scripts/python.exe -u -m scripts.complete_dataset_embeddings --output outputs/dataset_embedding_completion_20261030_v1 --batch-size 8 --threads 12`
- 후속 명령: `.venv/Scripts/python.exe -u -m research.marine_geollm_scie.runners.full_pipeline --execute --output outputs/scie_full_pipeline_20261030_v3 --embedding-dir outputs/dataset_embedding_completion_20261030_v1 --snapshot-dir outputs/scie_model_snapshot_20261030_v3 --run-dir research/marine_geollm_scie/runs/20261030_full_execution_v5` (경로/DB 미존재 재확인 후 사용).
- 소스 수정 및 이번 인계는 미커밋이며 기존 사용자 UI/feedback 변경과 분리한다. 현재 요청에는 GitHub 푸시가 포함되지 않는다.

## 2026-10-30 HTTP400 조사·제한 재시도 보완 후 재개

- 동일 실패8입력/모델/truncate=false 재현은 HTTP200, 8벡터/6,379토큰 성공. 원본400 상세응답 유실로 확정 원인은 미상이다. 입력길이 오류로 단정하지 않는다.
- 별도 수정 에이전트가 동일입력 최대1회 재시도(5초/digest재검증), errors.jsonl 상태/분류/입력 및 응답hash 기록, 재개RUNNING·실패FAILED 상태 갱신을 추가했다. 관련 테스트6 passed. 원문/모델/배치조건 및 기존 벡터는 보존했다.
- embedding worker를 같은 outputs/dataset_embedding_completion_20261030_v1에 재개했다. 새 supervisor는 outputs/scie_full_pipeline_20261030_v2/status.json을 사용한다. v1 실패는 보존한다. 아직 snapshot/graph/baseline 미실행이며 완료 gate 통과 후 순차 실행한다. 현재 코드 freeze 이후 관련 소스를 변경하면 새 실행 조건이 필요하다.
- 매시간 후속 점검 automation geollm 활성. 최신 v2 supervisor와 실제 worker/DB를 우선 확인한다. 다음: 재개 첫 commit→잔여0/차원/digest→새 snapshot→graph18/baseline90→오류 분석/보고서. 임베딩 일시 재시도는 논문 runtime recovery 측정과 별개다.

## 2026-10-30 임베딩 HTTP400 중단 및 후속 감시

- 사용자 재개 후1,296건 commit, dataset2,212/6,362, 잔여4,150에서 Ollama /api/embed HTTP400으로 worker가 종료했다. worker.log 실패 원본 보존. supervisor는 STOPPED_REQUIRES_REVIEW로 정상 차단했고 snapshot/graph/baseline은 시작하지 않았다.
- progress RUNNING 및 manifest PAUSED_BY_USER는 과거 표시이므로 실제 worker 생존과 혼동하지 않는다. 별도 embedding_fix 에이전트가 실패 입력/응답 원인 및 상태기록 수정을 담당한다. 원문 truncation·모델 변경·완료 gate 우회 금지. 수정 후 단위검증과 실제 실패 batch 재현을 통과한 뒤 NULL 잔여만 재개하고, 코드 freeze가 달라지면 새 supervisor 출력 폴더를 사용한다.
- 사용자 요청에 따라 매시간 이 채팅의 후속 점검(automation id: geollm)을 활성화했다. 최신 인계·실제 상태를 확인하고 의미 있는 완료/실패/사용자 조치 때 알리며, 비교 보고서 완성 후 종료한다. 중복 worker/supervisor를 띄우지 않는다.

## 2026-10-30 사용자 요청 작업 재개

- 사용자의 명시적 재개 요청으로 이전 PAUSED_BY_USER 지시를 해제했다. Docker 중지 및 오래된 Windows 소켓 접근 오류를 확인하여 run/docker-secrets-engine 소켓 폴더를 백업 이름으로 보존하고 기동했다. DB 볼륨은 변경하지 않았다. 연구 DB도 재기동했다.
- 원천 DB 재조회: 전체23,215/임베딩17,769/잔여5,446. 고정 Qwen/bge-m3 digest 일치 및 관련 테스트148 passed(32.39s). 기동 직후 DB starting up 실패는 준비 완료 후 재조회했다.
- 기존 출력 폴더의 NULL 임베딩 worker를 숨김 백그라운드로 재개했다. supervisor도 시작했으며 outputs/scie_full_pipeline_20261030_v1/status.json의 WAITING_FOR_EMBEDDINGS에서 실제 완료 검증을 기다린다. 단계 순서는 임베딩 → 새로운 scie_model_v3 snapshot → graph18 → baseline90 K1 → 보고서다. 코드/계약 변경·단계 실패 시 자동 중지하며 성공으로 우회하지 않는다.
- 재개 후 두 배치16건의 DB commit을 worker에서 확인했다. dataset 임베딩932/6,362, 잔여5,430(관측 시점). 백그라운드 실행 중이므로 이후 값은 진행 파일로 확인한다.
- 진행 상태는 outputs/dataset_embedding_completion_20261030_v1/progress.json 및 supervisor status.json을 함께 확인한다. 첫 배치 commit 전 과거 PAUSED progress는 worker 실행 여부와 구분한다. 완료 수치는 실제 배치/DB 확인 전 증가시키지 않는다. 전체 실행 비교와 논문 완료는 아직 아니다.
- 다음 점검: 신규 배치 DB commit/잔여0 → snapshot 해시/차원 → 실제 모델/도구 관측 → 오류 분류 및 별도 수정. 기존 운영 UI 변경과 연구 산출물은 분리 유지한다. K5/독립holdout/recovery/ablation·공간coverage 한계와 shadow/QLoRA 보류는 유지한다.

## 2026-10-30 사용자 요청 중단·GitHub 푸시 인계

- **PAUSED_BY_USER. 명시적인 재개 요청 전 실행을 다시 시작하지 않는다.** [중단 위치·실측·재개 명령](../../research/marine_geollm_scie/protocol/pause_20261030_KR.md)을 먼저 읽는다. 이후 사용자 요청으로 이번 준비 코드·테스트·문서를 커밋/푸시한다. 중단·커밋은 실험 완료가 아니다.
- 미완료5,622개 중 **176개 신규 임베딩 commit, 5,446개 잔여**를 실제 DB 재조회로 확인했다. 전체23,215/임베딩17,769; dataset_source_text6,362/임베딩916. 전용worker 중지·bge-m3 unload, 다른 웹/DB 서비스 유지. 로컬 progress/manifest는 PAUSED_BY_USER. 재개는 같은 폴더와 NULL 조건으로 저장 배치를 건너뛴다.
- frozen_v5 18문항 답안범위 확정(AGENT_FINALIZED_UNDER_USER_DIRECTION/독립human=false), 기존v3/v4불변. Qwen/bge digest고정·연구모델proxy·전체18 graph·B0–B4 90조건 실제도구 비교·사후보고서 및 순차supervisor 코드를 준비했다. **새 모델비교·supervisor는 실행하지 않았고 scie_model_v3도 아직 없다.** 임베딩 완료를 수동 flag로 우회하지 않는다.
- 새 snapshot은 capability_embeddings 원천21행/21벡터를 여섯 번째 관계로 포함하고 capability pgvector=true gate를 적용하도록 준비했다. 원천 존재는 확인했지만 실제 새 snapshot/graph 검증은 미수행. 기존8469벡터의 모델metadata 미확정, 공간coverage/AOI·독립holdout/K5/recovery/ablation 제한은 유지한다.
- 커밋 전 관련 단위 **148 passed (33.80s)**. 전체 임베딩·실행 비교 완료를 뜻하지 않는다. 런타임 outputs/logs와 기존 사용자 UI/feedback/place integration test 변경은 커밋에서 분리한다.
- 다음 재개: 원문 인계·Git/컨테이너/잔여COUNT 확인 → embedding worker 재개·0잔여/차원/hash 검증 → 새로운 모델 snapshot/profile → graph18 및 baseline90 K1 → 실제 산출물 검토·오류 별도 수정 → 후속K5/미노출 평가. Qwen shadow/QLoRA 정책은 변경하지 않는다.

## 2026-10-30 다음 우선 작업 — 평가계약·연구 원천 연결

- 사용자의 논문 우선 작업에 따라 [연결 결과](../../research/marine_geollm_scie/latest_binding/report_KR.md), [재현·제한](../../research/marine_geollm_scie/protocol/research_binding_v2_KR.md)을 작성했다. 운영 코드·운영 DB를 변경하지 않고 이전 연구 DB도 보존했다.
- 18개 task-obligation/capability/QEC/근거 계약과 9개 FC 정의·속성·출처 답안 후보를 만들었다. XML 2.0.0의 정의·기하·binding·다중도·허용코드·XPath/hash를 검증했다. 기존 approved_v3 18건은 불변; 새 해석은 DRAFT/미승인으로 분리한다. 초기 기하 파서 실패는 수정·검산하고 원본 실패 산출물을 보존했다.
- 별도 연구 DB `marine-scie-pilot-db/scie_binding_v2`: 문서23,215/해양지명1,146/항로표지314/섬지명1,140/부산권S-101 25,300행. 다섯 관계 원본 COPY와 적재 후 COPY의 SHA256 전부 일치. source는 REPEATABLE READ/READ ONLY. `outputs/scie_binding_snapshot_20261030_v1/snapshot_manifest.json`은 LOADED_VERIFIED, mounted graph/사전 등21파일 해시 포함. 문서 embedding17,593/미완료5,622, source ID/hash 누락0. 전체 Dataset 임베딩 완료가 아니다.
- 실제 READ ONLY probe5개에서 지명11개·Wreck 발췌3개·벡터 자기거리0·coverage를 확인했다. 원문 문서질의9개는 실제 bge-m3→연구DB에서 각3개 반환. 저장벡터 생성 profile 미확인 및 근거 적합도 미채점이며 유사도를 정확도로 해석하지 않는다. 원시 `outputs/scie_binding_probe_20261030_v1/`, `outputs/scie_binding_retrieval_20261030_v1/`.
- 새 noLLM graph6건: Q1/Q2/Q3 BLOCKED, Q4 COMPLETED11, Q5 PARTIAL0/속성설명누락, Q6 COMPLETED 문서3. relation binding은 해소됐지만 일부 경로의 임베딩 API 차단은 profile 제한이다. Q6 exact/lexical 원천 경로 성공과 구분한다. 최초 상대경로 Docker mount 실패125는 보존, launcher resolve 보완 후 `runs/20261030_binding_graph_v2_ready/` 실행0 및 snapshot 전후 불변 검증.
- 새 P0후보: selected AOI 없는 공간질의가 wreck 키워드로 document_search를 선택. P1후보: 정규화 age→재령의 부분치환이 AnchorageArea를 손상. Q6는 원문 기반 대체 경로로 성공했으므로 정규화오류를 답변 실패로 자동 집계하지 않는다. [독립 감사·재현](../../research/marine_geollm_scie/issues/research_data_binding_audit_20261030.md). 이번에는 운영 수정 대신 별도 backlog로 남겼다.
- 최종 연구 테스트 **117 passed**. preflight v2 193검사의 실제 원천/관계/로드/관측 연결은 확인했고 신규 계약 DRAFT·저장embedding profile·AOI/coverage 미확정은 NOT_READY로 유지한다. 결과는 research/marine_geollm_scie/latest_binding/에 보존하며 기존 Results/latest를 덮지 않았다.
- 다음: 새 계약/최소근거 범위 검수 → 연구 전용 embedding/model profile 고정·full graph 연결 → 위 운영결함 별도 수정·정상/부정 검증 → 필요한 공간 coverage/AOI/시설중복·경계 고정 → 실행형 baseline/full P·오류주입/recovery/ablation/미노출 평가. snapshot 새 DB가 이미 있으면 생성기가 거절하며 삭제·덮어쓰기로 재실행하지 않는다. shadow calibration UNFITTED/QLoRA DEFER 유지.

## 2026-10-30 RQ 병렬 실험·사용자 승인 v3·공간 정답 검산

- 사용자의 논문 실험 우선순위에 따라 승인/프로토콜, RQ 평가, 별도 운영 수정 에이전트로 병렬 수행했다. [최신 인계](../../research/marine_geollm_scie/protocol/rq_v2_execution_20261030_KR.md), [RQ 결과](../../research/marine_geollm_scie/results/latest/reports/final_results_summary.md), [18개 승인 현황](../../research/marine_geollm_scie/benchmark/approved_v3/승인현황_KR.md)을 먼저 확인한다. 아래 이전 DRAFT 0건 표기는 승인 이전 이력이다.
- 사용자 명시 승인에 따라 새 approved_v3 참조 18건에 human_approval=true/GOLD를 기록했다. 원본 AI DRAFT와 XLSX는 보존했다. 독립 전문가 검수 0·holdout 0이며 AI 기원과 사용자 승인 이력을 분리한다. QEC 부분 슬롯 8건, 전체 의미/근거 집합 미확정; 사용자 승인이 미확정 필드를 자동 완성하지 않는다.
- Q4는 승인받은 해양수산부 독도 동도 기준점·2022 해양지명 CSV·5000m 이하로 고정했다. 원본 1,146행을 파싱하고 Vincenty와 연구 PostGIS geography로 전 행 검산: 포함 집합 일치, 최대 거리 차이 0.000004477m. 원본 ID44–54의 11개 지명이 세 동등표현의 동일 정답이며 독립 공간 표본은 1그룹이다. 최초 파서 45행 실패 기록도 보존했다. 다른 공간 6사례는 AOI/coverage/경계 미확정이며 부산권 Wreck snapshot의 0건을 독도 정답으로 전용하지 않는다.
- 실제 격리 graph smoke 6건에서 5건은 원천/문서 binding 등의 차단, 1건은 공간 0건 완료였다. planning90행·semantic54행·fault42행·spatial18행과 서로 다른 실행 범위로 보존했다. 계획 JSON·GRAPH_RETURNED·SQL 정합성을 전체 의미/공간 정확도로 합치지 않는다. shadow calibration UNFITTED·QLoRA DEFER 정책은 그대로다.
- 실제 API에서 복합 조회의 속성 설명 누락을 COMPLETED로 반환하던 오류를 수정했다. 설명 근거가 없으면 PARTIAL이며 공간 SUCCESS_EMPTY는 별도 보존한다. 최종 정상/부정 API 7건에서 계약 상태 확인. S-101 FC 설명 생성기 자체는 아직 미구현이다. 영어 거리 뒤 기준점 추출은 실제 fast path와 공통 helper로 연결했고 전체 기준명을 exact 계약으로 전달하여 복수 기준점의 첫 지명만 실행하는 오류도 수정했다. 최종 API 8관측에서 독도/BUSAN HANG 완료, 모호·누락·미등록·범위 초과 확인 요청을 구분했다. 중간 실패 run은 삭제하지 않는다.
- 최종 연구 테스트 88 passed, JS 검수자료 테스트 2 passed, 운영 수정 단위 33 passed. Q4 원문 3질의의 수정 후 실제 API는 모두 11개 원본 ID 집합 일치, 최대 거리 오차 0.004921m 미만; 관측 전후 소스 hash 동일. 수정 전 2/3에서 수정 후 3/3으로 바뀌었지만 하나의 개발 지리조건이며 holdout/모델우열이 아니다. 최종 raw는 outputs/scie_q4_live_20261030_after_location_fix/, 채점은 outputs/scie_q4_score_20261030_after_fix/에 보존했다. runtime 원시 기록은 ignored runs/outputs에, 코드·승인 참조·요약 표/그림은 연구 디렉터리에 분리한다. 운영 코드에서 연구/GOLD import 없음.
- 다음 논문 순서: 최신 manifest·Q4 원시 기록 확인 → 남은 semantic/QEC/evidence와 공간 AOI·coverage 계약 확정 → 실행형 B3/full P/P0/P1/H와 bounded recovery/ablation → 미노출 holdout·독립 검수·K5/군집 통계. 코드 수정 후 재실행은 runtime recovery 실험이 아니다. 운영 P0 우선순위는 아래 기존 로드맵을 따른다.
- 재현: `.venv/Scripts/python.exe -m pytest research/marine_geollm_scie/tests -q`; `runners.q4_live_observation`, `runners.score_q4_observations`, `runners.rq_results`의 명령과 원시 run 위치는 최신 인계를 따른다. 기존 출력 덮어쓰기 금지.

## 2026-10-30 논문 검수자료 v2 반영

- 사용자 지정 A Dataset근거 v2/B v2/합의수정본 v2를 찾았고, 합의문 A/B SHA256·실제 파일 및 18개 원문/ID 일치를 검증했다. [반영 결과와 다음 순서](../../research/marine_geollm_scie/protocol/review_v2_integration_KR.md). 18개 모두 AI DRAFT/human_approval=false 유지, human GOLD 0. B의 요약 셀 대신 전체 필드도 보존했다.
- 완료된 B0–B4 planning run `20261030_comparison_v2b` 6문항×5방법×3반복=90행의 해시를 확인하고 v2 합의와 연결했다. 신규 모델 호출 없음. 제한된 사후 슬롯 진단에서 재검토 30출력/계획 미제공 1출력. 정확도·실행 성공률이 아니며 나머지 12문항/full P/실행형 B3/ablation/recovery는 미완료다.
- 원본 CSV 재확인: 해양지명 1,146행/독도 포함 14/정확 값 0, 부산청 항로표지 314행/등대 포함 50/독도 포함 0. 원천 coverage·geometry·spatial GOLD 승인 아님. 원본·통합 JSONL·90행 대조 보고서는 `outputs/scie_review_v2_20261030/`에 보존했다.
- 검증: 신규 XLSX 파서·원문/해시/승인 상태·누락 슬롯 진단과 기존 metrics 테스트 **13 passed**. 운영 서비스/DB/라우팅 변경 없음. Docker backend와 연구 DB 실행 상태만 확인했으며 이번 작업에서 API 재검증은 하지 않았다.
- 다음 논문 작업: v2 미확정 geometry/거리/경계/시설 중복 정책 검수 → 고정 Dataset 독립 spatial oracle·Q4 동등표현 비교 → 사전 고정 평가 기준으로 나머지 사례/holdout → 실행형 baseline/full P·ablation/recovery. 실제 운영 오류는 API 재현 후 별도 수정한다. P0 잔여·shadow calibration UNFITTED·QLoRA DEFER 유지.
- 재현: `.venv/Scripts/python.exe -m research.marine_geollm_scie.runners.review_v2_diagnostics --input-dir outputs/scie_annotation_ai_prefill_20261030 --model-run research/marine_geollm_scie/runs/20261030_comparison_v2b --output outputs/scie_review_v2_<새이름>`; 동일 출력 덮어쓰기 금지.

## 2026-10-30 논문 실험 결과 문서 한글화

- 사용자 요청에 따라 연구 결과 요약(`latest/reports/results_summary.md`), 상세 분석·재현 방법(`protocol/pilot_findings_20261029.md`), 준비 상태(`RESULTS_READINESS.md`)를 한글로 바꿨다. 요약 생성 코드도 한글 출력으로 변경했다.
- 원시 기록·측정 수치·manifest·운영 코드는 변경하지 않았다. 31사례/114기록/GOLD 0, PILOT_ONLY 및 본실험 NOT_READY 상태를 유지한다. 오류 분류 문서는 기존 한글본을 사용한다. 다음 연구 작업과 운영 P0 우선순위는 아래 인계를 따른다.

## 2026-10-29 논문 병렬 파일럿과 독립 수정 에이전트

- 사용자 지정 `CODEX_Marine_GeoLLM_SCIE_Results_실험프레임워크_KR.md`에 따라 `research/marine_geollm_scie/`를 만들고 프로토콜·validator/Qwen·평가 에이전트를 병렬 수행했다. 운영 라우팅/QEC/Validator 소스 변경 없음. 운영 DB는 읽기 전용으로 원본을 추출하고 연구용 `marine-scie-pilot-db`에서 실제 공간조회를 수행했다.
- 최종 cohort는 DRAFT 31사례/114행: 언어 컴포넌트 18×3=54, 오류 fixture 7×3×2=42, 공간 6×3=18. 독립 전문가 GOLD 0. full P/B0–B3/완전한 B4·ablation·recovery·본실험 정확도는 **미완료**이며 현재는 PILOT_ONLY, 논문 결과 NOT_READY다. `research/marine_geollm_scie/RESULTS_READINESS.md`와 `protocol/pilot_findings_20261029.md`를 먼저 읽는다.
- Qwen1.5b reviewer는 실제 21회 요청 중 19회 응답/초기 timeout2. 정상 fixture 오차단1을 보존했다. 실제 Validator의 DRAFT 예상 일치는21/21이지만 synthetic schema 진단이므로 논문 정확도로 전용하지 않는다. 연구40초와 운영180초 timeout 정책을 혼동하지 않는다.
- S-101 원본25,300행 subset/digest/transaction 보존. 실제 radius component 정상12회(정상0건3회 포함)와 의도한 비실행6회. 정상12회 객체 집합이 독립 거리 SQL과 일치하고 실행승인 receipt 유효. 500m/0.5km 동등성 확인. 같은 원본의 SQL 정합성은 human spatial gold가 아니다. 기준점은 원본 Wreck 위 실험 좌표이며 부산항 입구라고 주장하지 않는다.
- 별도 수정 에이전트가7개 관측을 분류했다. 운영 버그는 확정되지 않았으며 host jsonschema 누락을 기존 lock 버전으로 복구했다. 관련 테스트 host27passed/2failed →29passed, 격리29passed. 연구테스트13passed. `issues/findings.json`/`issues/triage_20261029.md`에 재현/조치/향후수정 절차가 있다. 원본 실험을 덮어쓰지 않고 수정 후에는 새 run ID를 사용한다.
- `latest/reports/results_summary.md`, `latest/manifest.json`, R1–R7 CSV/MD, F1–F7 PNG/CSV와 실제 운영진단 D1을 생성했다. 미측정 정확도는 null/NOT_READY. 반복3회를 독립 통계표본으로 취급하지 않는다. 연구 raw·98MB 원본 snapshot은 ignored `runs/20261029_pilot/`에 유지하고 요약/코드/테스트/프로토콜만 커밋한다. 기존 사용자 UI/feedback/테스트 변경은 별도로 보존한다.
- 재현: `.venv\Scripts\python.exe -m pytest research/marine_geollm_scie/tests -q`; `.venv\Scripts\python.exe -m research.marine_geollm_scie.runners.finalize --run-dir research/marine_geollm_scie/runs/20261029_pilot`. 신규 추론/공간 실행 명령과 snapshot 재사용 제한은 `protocol/pilot_findings_20261029.md` 참조. Windows psycopg2 접속 UnicodeDecodeError는 원인 미확정이며 컨테이너 경로로 실험했다. host Kiwi 부족 관측은 격리 결과와 별도로 남겼다.
- 다음 논문 작업: 확정 운영오류만 독립 수정/정상·부정 API 재검증 → 입력예산 동일 B0–B3/완전한B4/full P adapter → 전문가 semantic/QEC/spatial/evidence gold 및 holdout 동결 → ablation·L1/L2/L3·bounded recovery → K5 본실험/paired 통계. 운영 P0·shadow calibration UNFITTED·QLoRA DEFER는 기존 상태를 유지한다.

## 2026-10-07 독도 부근 지명 검색 기본 반경과 위치 근거

- 사용자 요청으로 해양지명 단독 검색에 반경 미지정 시 10km 기본값을 적용하고 응답/해석/QEC provenance에 표시한다. 명시 반경은 지도 문맥보다 우선하며 0·음수·50km 초과를 기본값으로 덮지 않는다. 위험객체·복합 레이어에 대한 기존 반경 정책은 변경하지 않았다.
- `독도구근해저지명`은 지명 검색 대상과 source-backed 지명 앞부분 일치 조건에서 `독도 부근`으로 해석한다. 무조건 문자열 교정하지 않는다. 기준 지명 검색 원천에 독도가 없던 문제는 해양수산부 공개 동도 좌표와 출처를 별도 `data/public_place_anchors.json`으로 연결했다. 기존 seed_registry를 승인으로 승격하지 않는다. 이 점은 독도 전체 경계/항행 기준점이 아니다.
- 실제 API 5/5: 오타 질의 및 일반 부근 질의는 10km/11건, 명시 1km는 9건, 없는 지명과 60km는 검색 미실행·추가 확인. ExecutionValidator 승인 receipt 확인. 초기 backend 기동 중 연결종료 5건은 `outputs/nearby_names_20261007.jsonl`에 보존했고 준비 후 타임스탬프별 재검증 파일로 분리했다.
- Validator 회귀 20 passed, 신규 반경 우선순위/음수·0/제한적 오타 교정 2 passed. 실제 웹 오타 질의에서 11건 답변과 독도 지도 결과 확인, 화면 `outputs/dokdo-nearby-20261007.png`. 기존 UI의 결과 fitBounds가 이동을 수행한다. Qwen PLACE_LOOKUP 후보는 위치/출처 확인이며 그 자체가 지도 이동 권한을 의미하지 않는다. 일반 질의 전체의 조회/이동 분리 개편을 완료한 것은 아니다.
- 후속: 다른 누락 지명의 공공 원천 확장, 동명 지명·입구 등 세부 위치 해소, 0건 결과에서도 확인된 기준 위치를 표시하는 UI, 검색 한도와 전체 건수 분리. 기존 일반 P0/논문 실험/MDC 네트워크 미비는 유지한다.

## 2026-10-07 지도 분석 패널 크기 보완

- 조위 패널이 `.top-row` 안에 추가돼 지도와 가로 공간을 경쟁하던 구조를 수정하고, 해당 행 아래 별도 패널로 배치했다. 좁은 화면의 420px 고정 지도 높이를 화면 높이 기반으로 변경했다. 질의창과 지도 높이 및 질의창 내부 스크롤은 유지한다.
- 실제 브라우저에서 지도 패널 420→657px, 지도 본체 373→609px 확인. 1600×1000 반응형 점검은 지도 604×850px, 질의창 높이 850px, 조위 패널은 별도 행임을 확인했고 viewport override를 해제했다. Node JS 문법 및 diff 검사 통과. 화면 `outputs/map-layout-20261007.png`는 실행 산출물로 커밋 제외.
- 데이터·라우팅·실행 승인 정책 변경 없음. 남은 운영 P0/MDC 연결 및 논문 실험은 이전 인계를 따른다.

## 2026-10-06 논문 초안 분석과 실험 분리 제안

- 사용자 제공 `Marine_GeoLLM_SCIE_논문초안_v0.1_KR.docx`의 본문·표·수식과 현재 QEC/Validator/Evidence/benchmark/shadow 코드를 대조했다. 논문 및 운영 소스는 수정하지 않았다. 문서 렌더러는 bundled LibreOffice 미발견으로 실패해 페이지 배치 검증은 하지 않았다.
- 논문의 RQ1–RQ5는 semantic grounding, 실행 전 오류탐지, 실제 공간결과, recovery, evidence audit를 요구한다. 기존 shadow는 실행하지 않으며 기존 benchmark PASS는 기대 차단도 포함하므로 EVQSR/ESR로 전용할 수 없다. 기존 로그·AI 검토는 독립 human gold가 아니다.
- 제안(아직 구현 아님): `research/marine_geollm_paper/` 독립 runner/config/baseline/fault injection/result oracle/metrics, 별도 DB snapshot·권한·volume·결과 경로. 운영의 ExecutionValidator를 끄는 전역 옵션을 추가하지 않는다. 운영 코드 SHA를 고정한 참조 실험과 논문용 개선 구현을 구분한다.
- 우선 설계: Q1–Q6 정상·정상 빈 결과·추가 입력·원천 없음 구분, Q7 오류주입 별도 집합; 전문가 검수 및 위치/템플릿/원질의 family별 split. B0–B3/P 비교와 A3→P의 recovery 효과, A2→A3의 validator 효과를 분리한다. Evidence는 필드 존재뿐 아니라 원천 해소·주장 지지 여부를 평가한다.
- 다음 논문 작업: gold/정답 공간결과·지표 분모·baseline 입력예산 및 삭제실험 명세 고정 → 격리 환경 → 소규모 pilot → 프로토콜 동결 → 본실험/통계. 연구 제안 단계로서 새 실험값이나 완료 수치를 만들지 않았다. MDC 및 AIS/예보는 초안의 S-101 핵심 실험과 분리한다. 운영 우선순위와 shadow/QLoRA 승인 상태를 변경하지 않는다.

## 2026-10-06 MDC 접속 설정 복구·네트워크 차단 확인

- 사용자가 제공한 Oracle 접속 정보를 Git/Docker build 제외 `.env`의 `ORACLE_URL`로 저장했다. 비밀번호 특수문자는 URL 인코딩했다. `orcl`은 우선 service_name으로 설정했으며 TCP 연결 전 실패해 SID/service_name 정합성은 미검증이다. 비밀값은 소스·문서·로그에 기록하지 않는다.
- 사용자 지정 테이블: 조위관측소 `DT`, 해양관측부이 `T_WRN_TW_BUOY`. 테이블명 제공은 스키마·자료기간·단위·물때 컬럼 확인 완료를 뜻하지 않는다.
- 호스트에서 sandbox 밖 재시도를 포함해 Oracle 접속은 `DPY-6005`. 8초 TCP 점검은 호스트 결과 10035, backend 컨테이너 결과 11로 연결 미성립. 인증 이전 단계이며 비밀번호 오류나 DB 서비스명 오류로 단정하지 않는다. VPN/접근 허용 IP/서버 listener·방화벽 확인이 필요하다.
- Oracle thin 드라이버를 호스트 프로젝트 venv에 설치하고 pyproject/poetry.lock에 의존성을 추가했다. backend 이미지는 아직 재빌드하지 않았고 새 환경변수도 실행 중 컨테이너에는 미적용이다. 기존 웹 서비스는 유지한다.
- `scripts/check_mdc_connection.py`: 환경설정 로딩, 연결/호출 시간 제한, 읽기 전용 transaction, 지정 두 테이블 컬럼 및 최대 2행 조회, 오류 코드만 출력. 실패를 0행 성공으로 바꾸지 않는다. 기존 Oracle 초기화 로그도 원문 예외 대신 예외 종류만 남긴다.
- 검증: `.venv\Scripts\python.exe -m pytest tests/unit/test_mdc_connection.py -q` → 3 passed. 실제 테이블 조회·자연어 연동 성공은 미검증이며 실행 승인도 추가하지 않았다.
- 다음 첫 작업: MDC 네트워크 접근 복구 → `.venv\Scripts\python.exe -m scripts.check_mdc_connection` → 실제 컬럼/자료기간/관측소·시각·단위·기준면 확인 → 대조기/소조기 별도 테이블 또는 계산 근거 확인 → backend 재빌드/환경 적용 → QEC/ExecutionValidator 경유 LLM 조회 및 실제 API 정상·부정 검증. 실측·예측 조위는 KHOA API, 기타 과거 관측·물때는 MDC 원천 정책을 유지한다.

## 2026-10-06 MDC 연결 재탐색·데이터 소스 정책

- 사용자 지정 정책: 실측·예측 조위는 연동한 KHOA API, 기타 해양관측 과거치 및 대조기/소조기는 MDC DB를 근거로 조회한다. Qwen은 해석 보조이며 수치·물때의 사실 권위가 아니다. 자연어 연결은 아직 미완료다.
- 기존 연결은 `data/database.py`의 `ORACLE_URL`/`get_oracle_db`이며 `check_oracle.py`도 남아 있다. `scratch/results4.txt`의 2026-07-23 로그에는 `No module named 'oracledb'`로 Oracle 초기화 실패가 기록돼 있다. 과거 설정 또는 연결 시도 흔적이며 성공 증거는 아니다.
- 현재 `.env`, 프로세스 및 backend 컨테이너 환경에 Oracle/MDC 키가 없다. 이미지 `/app/.env`도 없다. `.env.example`의 전체 Git 변경 이력은 Oracle 값이 비어 있다. `D:\Hangman\GeoLLM` 복사본에도 실제 환경 파일은 없고 Oracle 기본값은 비어 있다. DBeaver 연결 목록은 gbenc PostgreSQL만 확인됐다. 비밀값은 출력·문서화하지 않았다.
- P0: 실제 MDC 접속 설정 위치 복구, Oracle 드라이버/접속 검증, 읽기 전용 테이블·컬럼 조사 미완료. 연결 완료나 대조기 조회 성공으로 표시하지 않는다. 기존 API 조위를 MDC 과거치나 대조기 정보로 대체하지 않는다.
- 다음: 과거 MDC 설정이 보관된 프로그램/파일 확인 → Oracle 읽기 전용 연결 → 관측소·시각·단위·수직기준면·물때 테이블 매핑 → registry/QEC/ExecutionValidator 경유 자연어 연결 → 실제 API에서 정상·결측·잘못된 기간 검증. 재현: `rg -n 'ORACLE_URL|get_oracle_db' data/database.py`, `rg -n 'Oracle engine' scratch/results4.txt` (접속 성공 검사가 아니라 기존 코드·실패 기록 확인).

## 2026-10-06 국립해양조사원 실측·예측 조위 API

- 사용자 제공 API/인증키로 공식 operation을 확인하고 서버 proxy 및 로컬 PostGIS 저장을 구현했다. [저장 위치·API·재현·제한](tide_observation_20261006.md). 키는 Git 제외 환경설정에만 보관한다.
- 최종 배포 API에서 인천 24건 조회·DB 저장·이력 24건 재조회, 잘못된 날짜 422 확인. 실제 웹 조회·저장과 두 스냅샷 이력 48건 확인. 실측 미제공은 예측 값으로 채우지 않는다. 현재 volume은 docker_postgis_data이다.
- 웹 별도 조위 조회·저장/이력 패널과 `serving.khoa_tide_observations`/`serving.khoa_tide_fetches`를 추가했다. 공식 API 응답 200 확인, 관련 6 tests 통과. 실제 배포 API·저장 이력 결과는 후속 검증 기록을 따른다.
- 다음: 단위·수직기준면 활용가이드 검수 → 관측소 registry/지명 매핑 → QEC를 통한 자연어 조회·지도 연결. 자동 정기 수집·만조/간조·대조기 계산은 미구현이며 기존 예보 전체를 READY로 표시하지 않는다.

## 2026-10-06 지도 portrayal 심볼 표시 통일

- 일반 GeoJSON 결과의 이모지·임의 좌표 jitter를 제거하고 반경 검색과 같은 portrayal SVG 렌더러를 사용한다. 심볼 색상 필터를 제거하고 SVG image 내부에 로컬 팔레트를 포함해 외부 CSS 미적용을 보완했다. 미해결 객체는 중립 위치 표시와 미해결 안내를 사용한다.
- Node radius UI 회귀 및 비동기 팔레트/좌표 보존/외부 asset 거부 검증 통과. 실제 웹 `부산항 3km 이내 침선을 찾아줘` 응답에서 DANGER01/WRECKS04/WRECKS05 109개 이미지 모두 로드, filter=none 확인. 화면은 `outputs/portrayal-map-20261006.png`(커밋 제외).
- 제한: 기존 Python 심볼 선택 후보를 표시하며 공식 PC 전체 실행은 아니다. 부표/등표 미해결 매핑, 선·면 portrayal, 수심 문자·안전수심 문맥 및 SVG pivot/실척 표현은 후속 검증이 필요하다. 해당 웹 질의가 `feature_search_by_area`/현재 지도 범위를 사용한 관측도 남긴다. 명시 3km 조건 정합성은 별도 P0이며 심볼 표시 성공을 검색 의미 정확도로 보지 않는다.

## 2026-10-06 웹 재기동·상태 확인

- Docker 엔진 중지 상태에서 Docker Desktop을 시작했고 기존 backend/DB가 기동했다. `/` HTTP 200, 일반 Dataset 근거 API 5/5 요청 정상(부산항 입구/해양공간관리계획/양식장/수로/없는 자료), 없는 자료 0건을 재확인했다. 이번에는 Qwen 재평가·벡터 전체 검증·브라우저 렌더링 검증을 하지 않았다.
- 실제 DB snapshot: 본문 23,215개, 임베딩 17,593개. 기존 16,853개 대비 신규 740/6,362개이며 5,622개 미완료다. 이전 진행 파일의 RUNNING은 현재 worker 생존 증거가 아니다. Docker 재기동으로 이전 detached worker는 자동 재개되지 않는다.
- 다음 작업: 신규 임베딩 worker 재개·완료 확인 → 벡터 및 실제 웹 질의 검증 → OCR/원천 완전성/수치조류 사양 → canonical 의미 관계 검수. Phase A 전체 완료, 독립 gold/calibration, QLoRA 승격은 계속 보류한다.

## 2026-10-02 Dataset 전체 원천 대조·본문/공간 연결 확대

- 종료 전 관측: 신규 임베딩 worker 재개 후 72/6,362개(6,290개 대기). 전체 완료가 아니다. 최종 API 검증과 별개로 브라우저 탭 새로고침은 CDP timeout으로 새 UI 결과 확인을 완료하지 못했다. 다음 세션에서 실제 웹 재질의 확인이 필요하다.
- 사용자 우선순위로 Dataset 전체 244개 파일의 SHA-256을 대조했다. [구현·실제 관측·재개 명령](dataset_pipeline_20261002.md). 기존 profile/partial hash/파일명 추정을 본문 완료로 보지 않는 원본별 audit를 추가했다.
- 기존 항로서지·소형선항만 8,440개는 DB에서 모두 1,024차원 임베딩 완료 확인. 이전 10월 1일의 이 항목은 해소됐다. 새 문서 32개에서 6,362개 본문을 추가 적재했으며 신규 벡터는 별도 worker 진행 중이다.
- 누락 정적 SHP 37개 member 209,952행, CSV 17개 고유 원본 1,128,824행을 추출했다. **추출 수와 최종 DB 적재 수는 구분한다.** `outputs/dataset_pipeline/finalize.log`, `spatial_loaded.json`, `live_snapshot.json`, `audit.json` 및 실제 DB를 대조한다. Windows 대용량 bind mount 읽기 병목으로 `/tmp` 사본을 사용한다.
- 원본 해시/본문/record collection을 연결하고 Dataset 근거·Qwen 인용 API를 웹 분석 아래와 SSE에 반영했다. ExecutionValidator의 read-only 승인만 사용하며 좌표·canonical/ontology 의미 관계를 자동 승인하지 않는다. CSV 좌표는 추론하지 않는다.
- 실제 `해양공간관리계획`은 적재 전 0건→적재 후 원문 5건, 해양사고심판 사례집도 검색됨. Qwen 원문 없는 설명은 일반론·길이 제한 잘림이 있었고, 근거 기반 인용과 분리 보존했다. 대량 적재 중 HTTP 500 관측 후 공간 조회 실패를 별도 PARTIAL로 격리했다. 최신 API 재검증 결과는 후속 기록을 따른다.
- P0: 신규 6,362개 임베딩 전체 완료·벡터 조회, 대량 적재 최종 행/geometry 검사, 빈 페이지 OCR 여부, 기존 본문 완전성 및 중첩 archive/바이너리·dump 검증. 수치조류의 grid/time/수치 인코딩 사양은 아직 없으며 전체 Dataset 완료가 아니다. P1: canonical 연결·원천 판 검수 및 독립 human gold. Qwen shadow/QLoRA DEFER.
- 다음 시작점: worker/DB 확인 → `dataset_pipeline snapshot`/`audit` → `check_dataset_pipeline --model`/`--semantic`. 컨테이너 restart는 worker를 중단한다. 재개 명령은 상세 문서에 있다. 런타임 산출물과 사용자/관리자 UI의 기존 미커밋 변경은 소스 커밋에서 제외한다.
- 최종 적재 확인: 정적 공간 209,952행(유효성·범위 통과 206,120, 제외 3,832), CSV 1,128,824행. 출처 그래프 23,418 노드/23,232 관계. Python 확장 31 passed, 후속 조회 실패 격리 관련 6 passed(중복), Node 5 passed. 검색 인덱스를 추가했다. 이 수치를 신규 임베딩 완료나 전체 Dataset 의미 연결 완료로 해석하지 않는다.
- 최종 재배포 API: lexical 5/5 요청 완료(0.319~5.262초), 실제 bge-m3/pgvector 5/5 완료(0.560~2.703초), HTTP 오류 0. 부산항/해양공간관리계획/양식장/수로와 없는 자료를 확인했고 negative는 문서·공간 기록 모두 0건이다. 벡터 조회는 현재 임베딩된 자료에 한정된다. 신규 6,362개 전체 벡터 완료가 아니다.

## 2026-10-01 항로서지·소형선항만 본문·공간·지식 연결

- 사용자 우선순위로 두 원천을 처리했다. [변경·검증·재개 방법](coastal_knowledge_20261001.md). PDF 30/HWP 28, PDF 1,644쪽, 본문 청크 8,440개를 추출·적재했다. 소형선항만 439건의 EPSG:5179→4326 변환·유효성을 확인했다. 전체 Dataset 완료가 아니다.
- 출처/hash/페이지·section을 유지한 지식 그래프 9,758 노드·10,327 관계. 원문 지명 언급 및 항만 원천 record 연결이며, 입구 geometry/방파제 관계를 자동 승인하지 않는다.
- 새 원문 조회 API와 웹 분석 근거, Qwen 원문 발췌 선택, 최종 SSE·저장 결과 근거 연결. ExecutionValidator는 문서 조회만 승인하며 기존 공간 clarification을 유지한다. 늦은 이전 질의 응답을 차단한다.
- Python 26 passed, Node 5 passed. 실제 원문 질의 부산항/다대포항/울릉도 각 발췌 5개, 없는 지명 0개. Qwen 자유 인용의 지명 혼합 실패를 기록하고 ID 선택 방식으로 수정해 원문 일치 인용 3개를 검증했다. 부분 벡터 검색도 실제 bge-m3/pgvector 결과 5개를 확인했다.
- **P0 미완료: 전체 8,440개 임베딩**. CPU worker는 배치별 DB 저장/재개 가능하며 `outputs/coastal_knowledge/embedding_progress.json`, worker 로그와 DB COUNT(embedding)을 반드시 대조한다. 컨테이너 재시작은 worker를 중단하므로 문서의 `--embed` 명령으로 재개한다. 문서 검색 가능과 전체 임베딩 완료를 구분한다.
- 추가 미비: 텍스트 없는 PDF 61쪽의 OCR 필요 여부, DBF 394개 기록의 잘린 필드 원천 보완, 문서 판·최신성, 동명 항만 식별, 실제 입구 geometry 및 의미 관계 검수. 상시 운영/Qwen 학습 승격은 하지 않았다. 다음 첫 작업은 worker 생존/DB 진행 확인 → 전체 임베딩 완료·벡터 검증 → 원천 품질 검수다.

## 2026-10-01 입구·근처의 해석 중심 답변

- 위치 확인 대기 응답의 첫 화면을 공간 표현 의미 → 실제 후보 관측 → 미확정 조건으로 보완했다. 입구/출구를 항만 전체·중심점으로 대체하지 않고, 근처/주변은 기준 위치와 반경/영역을 분리해 설명한다. 실제 반경 기록이 있으면 보존하고 임의 반경은 추가하지 않는다.
- 이는 표시 계층의 해석 설명이며 지형·좌표·실행 근거를 생성하거나 Qwen에 승인 권한을 주는 변경이 아니다. 검증된 좌표 원천 확보는 기존 P0로 남는다.
- 관련 Node 회귀 5 passed. 실제 웹 부산항 입구로 이동 재요청에서 상단 제목과 답변 본문이 공간 표현 해석, 후보 1개, 좌표 미확정, 미실행으로 표시됨을 확인했다.

## 2026-10-01 추가 확인 대기와 오류 표시 구분

- NEEDS_USER_INPUT을 실행 불가 오류로 표시하던 trace UI를 입력 확인 대기로 수정했다. place_navigation_action은 빠른 지명 해석 경로 선택일 뿐 실행 승인 아님을 명시한다.
- 위치 이름 추출을 좌표 확정처럼 보이게 하는 체크 표시를 제거했다. 빈 KG/RAG 필터·경로는 기록 없음으로 표시하고 검색 0건과 구분한다. 승인 권한이나 resolver 기준은 변경하지 않았다.
- Node 관련 UI 회귀 4 passed 및 inline JS 문법 확인. 실제 브라우저 부산항 입구로 이동 재요청에서 입력 확인 대기·공간쿼리 미실행·추출 위치 이름·KG/RAG 기록 없음 문구를 확인했다. 다음 P0는 아래의 검증된 기준 좌표·복합 출력·원천 연결이며 문구 수정으로 해결됐다고 보지 않는다.

## 2026-10-01 실행 상태 표시와 해석 기반 응답

- 최종 SSE에서 실행 상태 전체를 reset하던 UI와 빠른 지명 조회의 상태 누락을 수정했다. 완료 후 의도 처리, 후보 발견, 후보 확인 대기, 미승인, 미실행, 응답 완료를 유지한다. 응답 완료를 지도·보고서 도구 성공으로 표시하지 않는다.
- 질의 응답 안에 원문/정규화/규칙 순위/Qwen 원문 해석·슬롯/융합 순위/실제 실행 판단을 연결했다. 비교가 늦게 완료돼도 현재 질의만 갱신한다. 모델의 위치 표현이 원문 대상과 다르면 차이를 표시한다. 좌표 없는 외부 후보는 선택 불가와 좌표 보완 필요를 설명한다.
- Node UI 16 passed, 후속 핵심 4 passed. 브라우저에서 부산항 입구로 이동의 기존 reset 증상 재현 후, 수정본의 상태 지속 및 Qwen 완료 시 답변 갱신을 확인했다. Qwen은 부산항으로 슬롯을 축약했지만 실제 원문 부산항 입구를 유지하며 승인하지 않았다.
- 이전 중단된 최종 API 검증도 산출물로 확인: 일반 수로 품질 문서는 Standard RAG 실제 2건, 렌더링 규칙은 PARTIAL/OUTPUT_OBLIGATIONS_UNMET, 창원 정비불량 사고 59건 COMPLETED. 전체 데이터 품질/복합 분석 완성을 뜻하지 않는다.
- 남은 P0와 재현은 [100개 예제 검증](web_presets_processing_20261001.md)을 따른다. 실행 기록이 없는 legacy 전문 단계는 기록 확인 필요로 표시하며 완료를 추정하지 않는다.

## 2026-10-01 질의창 100개 검증과 단계별 응답 연결

- [실제 검증·100개 관측 표·남은 P0](web_presets_processing_20261001.md). 초기 예제 100개 SSE 완료, 수정 후 15개 모두 6단계 설명 확인. 의미 정확도 100%를 뜻하지 않는다.
- 이전 비교 근거 잔류/늦은 응답 혼입, 근거→근처 교정, 사건/예측/신항만예정지역 fast path, 주변 지명 추출, 사고 필터 Gate 안내를 수정했다. 실행 승인 권한은 ExecutionValidator로 유지한다.
- 테스트 배치 68/59/11/27/20/10 passed(중복 포함), Node 13 passed. 기존 비네트워크 graph fixture의 DB 접속 teardown 오류는 미해소이며 전체 테스트 통과를 뜻하지 않는다. 이전 사고 Gate 기대값 실패 2개도 이번 배치에서 해소했다.
- 다음 첫 P0: authoritative 위치 원천 및 복합 요청 양성 검증, 일반 문서/CSV 근거 관련성, AIS 셀 설명/S-101 portrayal의 실제 최종 산출물. 위치/원천 미비를 성공으로 우회하지 않는다. Phase A 전체 완료 및 학습 승격은 보류한다.


## 2026-10-01 사용자 우선순위 — 지명 해석과 실행 응답 연결

- [원인·변경·재현](place_query_linkage_20261001.md). Qwen은 울릉도를 추출했지만 실제 위치 원천에서 기준점을 해소하지 못했다. 해석한 지명·대상·반경을 보존하고 위치 미확인/반경 누락/검색 미실행을 답변에서 구분하도록 보완했다. 반경 누락 시 이미 확인된 위치와 출처도 유지한다.
- 대조 검색에서 DB layer_id=marine_gazetteer_mof와 registry key=marine_gazetteer의 불일치를 발견해 수정했다. 레이어 반경 tool binding도 dwithin으로 정합화했다. ExecutionValidator 권한과 Qwen shadow 정책은 유지한다.
- 관련 회귀 88 passed. 별도 기존 사고 조회 테스트 2개는 기대 오류 코드와 공통 Gate 반환 코드가 달라 실패했으며 이번 변경 대상 밖의 P0로 남긴다. 실제 API 최종 결과는 연결 보고서를 확인한다.
- 다음: 울릉도 자체의 authoritative 기준 geometry 확보 및 사용자 기준점 확인 후 재조회 검증 → 일반 문서 질의의 근거/근처 정규화·오경로 → 사고 Gate 상태 정합성. 원천 확보 전 울릉항이나 모델 좌표로 울릉도를 대체하지 않는다. Phase A 전체 완료와 QLoRA 승격은 보류한다.

## 2026-10-01 Phase A 운영 원천 및 실제 브라우저 검증

- [검증 결과·재현·미비점](phase_a_sources_ui_20261001.md). 운영 Agent 직접 호출 5/5: RAG 문서 2건, 사고 관계 5건, 미준비/fixture/미등록 시계열 차단. HTTP E2E와 구분한다. 시계열 binding에서 파일 존재·루트 경계·fixture 별칭·확장자를 검증하도록 수정했다.
- Python 관련 회귀 117 passed, Node UI 12 passed. backend 재시작 후 실제 API 승인/차단/재개 6/6 통과. 초기 들여쓰기 오류 및 UI 테스트 mock/문구 실패는 수정했으며 검증 문서에 기록했다.
- 실제 브라우저에서 Evidence 메뉴, 분석 아래 비교 영역, 미평가 점수, PARTIAL 안내, 미실행 단계 표시 및 질의창/지도 동일 높이와 내부 스크롤을 확인했다. 이전 browser helper 장애는 이번 세션에서는 해소됐다. 승인이나 human gold 변경은 하지 않았다.
- **다음 첫 P0:** `수로 측량 데이터 품질 관리 관련 근거 문서를 검색해줘`의 `근거`→`근처` 정규화 및 DATA_DISCOVERY 오경로를 조사·수정한다. 사고 데이터 중심 근거 반환을 일반 RAG 정상 답변으로 인정하지 않는다. 직접 RAG 실행 성공과 웹 의도 오류는 별개다.
- 이후 운영 원천 권한/열/Agent/슬롯 변경 검증과 실제 시계열 양성 원천 → Phase A 완료 판단 → B 실제 데이터/adapter → C/D/E/F 순서다. **Phase A 전체 완료는 보류**한다. Qwen/융합 shadow, calibration UNFITTED, QLoRA DEFER 유지.

## 2026-09-30 Phase A 후속 검증 및 일반 질의 재개 계약 보완

- [변경·검증·잔여 범위](phase_a_validation_20260930.md). 사용자 요청으로 Phase A를 재개했다. 일반 질의도 추가 입력 시 이전 계획/QEC/Agent 결과/승인을 폐기하고 revision을 올려 재계획한다. 메모리 checkpoint가 없으면 저장 snapshot을 사용하며, 모두 없으면 재개를 거절한다.
- RAG 사전 원천 검사에 실제 SQL이 사용하는 chunk_id/source_id/source_sha256을 추가했다. 누락 시 실행 전에 차단한다.
- 수정 전 관련 회귀 175 passed. 수정 후 179 passed(77 warnings), 별도 일반 재개·저장 snapshot 복원 route 테스트 2 passed(1 warning). 전체 저장소 테스트 통과나 의미 정확도를 뜻하지 않는다.
- 최신 코드로 backend 재시작 후 실제 API **6/6 통과**: 이동/정의/1km 검색 승인·완료, 반경 누락 추가 입력 요구·미승인, 60km 차단·미승인, 같은 작업에 1km 추가 입력 시 revision 2·새 승인·완료. 정적 UI 자산·검토 이력 API 확인. 원본 `outputs/web-intent-audit/20260930-phase-a-runtime-v1.jsonl`은 커밋 제외.
- 응답 시간은 20.894/40.295/15.802/32.658/41.161/68.390초였다. 계약은 통과했지만 지연 개선/SLO 충족을 뜻하지 않는다. 문법 검사 및 git diff --check 통과.
- **다음 실행 순서:** 일반 RAG·사고 관계·시계열의 실제 운영 원천별 end-to-end 및 권한/원천 변경 검증 → UI 렌더링/지도 문맥 E2E → Phase A 완료 판단 → B 실제 데이터/adapter → C 근거 품질 → D 독립 gold/holdout → E benchmark/CI/SLO → F 학습 판단. Phase A 전체 완료 선언은 보류한다.
- 아래 9월 28일 인계의 '최신 backend 미반영/전체 관련 회귀 미검증'은 이번 범위에서 해소했다. 그 외 미구현 adapter·UI·원천별 검증은 유지한다. 지도 API 연동은 아직 가능성 검토 상태다. 규칙/Qwen/융합 shadow, calibration UNFITTED, QLoRA DEFER.


## 2026-09-29 사용자 우선순위 — parser & Map_viewer 지도 API 연동 검토

- [가능성 판단·근거·연동 순서](map_viewer_api_feasibility_20260929.md): 기술적으로 가능하며 기존 Leaflet에 서버 proxy를 통한 PNG XYZ 레이어 연결을 우선 권장한다. 이번에는 구현하지 않았다.
- 내부 지도 API 3000 health는 DB/projection 정상, FC/PC 2.0.0. 공개 지도 API 3002는 연결 거부, GeoLLM 8000은 전송 오류로 정상 확인 불가. Stage 0~4 로컬 manifest complete=true는 확인했지만 전체 파일/화면/공개 API ready 검증은 아니다. Stage 5/6 완성으로 해석하지 않는다.
- 다음 연동 순서: 서비스 상태/이용권/대표 타일 확인 → 키를 서버에 두는 고정 경로 proxy → Leaflet XYZ 및 줌/좌표 정합성 → 클릭/객체 API·원천 ID/판 매핑. 공개 API는 타일만 제공하므로 객체 근거 연동은 추가 adapter가 필요하다.
- Phase A 전체 회귀와 최신 API 재검증은 여전히 미완료이며 아래 인계에 남는다. 규칙/Qwen/융합은 shadow, calibration UNFITTED, QLoRA DEFER다. 자동 서비스 시작·키 발급·연동 코드 변경은 하지 않았다.


## 2026-09-28 최종 인계 — 사용자 요청으로 Phase A 작업 중단·커밋·푸시

- **다음 세션은 이 절과 문서 전체를 먼저 읽는다. Phase A 완료 선언은 보류한다.** 아래 이전 기록은 당시 검증 범위이며 최신 변경 전체의 통과를 의미하지 않는다.
- 추가 구현: registry 10개 항목에 실행/조사/미지원 계약을 명시하고, 공통 Agent 진입 gate를 dispatch 및 직접 호출에 적용했다. 요청 ID·질의·Agent·권한·operation·원천 binding을 다시 검증한다. QEC 누락/재사용은 차단하고 슬롯 수정은 승인을 무효화한다.
- Standard RAG는 문서 relation/SELECT/필수 열과 embedding profile을 확인한다. Data Discovery는 본문 CSV fetch를 제거한 metadata 전용 조사 계약, Validation은 부모 실행 QEC를 승인하지 않는 별도 조사 계약을 쓴다. AIS/Drone의 미완성 실행 adapter와 미구현 Map Agent는 BLOCKED_CONFIG로 남는다. 이는 기능 완성이 아니다.
- 레거시 DSL 거리 제한을 공통 50km로 맞췄고 최근접 검색 기본 결과 수는 1이다. 화면의 실행 가능 표시는 단순 READY/boolean이 아니라 validator 기록을 확인한다. 사람의 결과 검토 승인 후에는 보고서로 진행하며 실행 승인으로 승격하지 않는다.
- 검증 기록: 최초 진입 gate 회귀 43 passed / 7 failed(변경된 상태명·QEC fixture), 이를 보완했다. 확장 회귀는 170 passed / 2 failed였으며 실행 중 수정 전 사고 Agent fixture를 로드한 결과다. 수정한 사고 Agent 및 신규 계약 테스트의 별도 재검증 결과는 아래 최종 검증 기록을 따른다. 겹치는 수치는 합산하지 않는다.
- 현재 API 5/5 통과 기록(v2)은 **이번 전체 Agent gate 추가 이전 버전**이다. 최신 변경의 컨테이너 재시작과 실제 API 재검증은 중단 요청에 따라 다음 작업으로 남긴다. 현재 실행 중 프로세스와 디스크 소스가 다를 수 있다. UI 브라우저 렌더링도 미검증이다.
- 최종 제한 회귀: `docker exec geollm_backend python -m pytest tests/unit/test_accident_risk_agent.py tests/unit/test_agent_execution_contracts.py -q --disable-warnings --maxfail=2` → **27 passed, 39 warnings (31.37s)**. 사고 Agent의 2개 실패는 수정 후 통과했다. 확장 172개 전체를 최종 소스로 다시 돌린 결과는 아직 없다. `git diff --check` 및 staged 형식 검사는 통과했다.

### 다음 실행 순서 / 재현

1. **P0 / Phase A 마무리**: 변경 파일과 컨테이너 버전 확인 → 최신 회귀 전체 재실행 → backend 재시작 → 정상/부정 실제 API 검증. `docker exec geollm_backend python -m pytest tests/unit/test_agent_execution_contracts.py tests/unit/test_execution_dispatch_gate.py tests/unit/test_execution_validator.py tests/unit/test_spatial_agent.py tests/unit/test_standard_rag.py tests/unit/test_accident_risk_agent.py tests/unit/test_data_discovery.py tests/unit/test_execution_authority.py tests/unit/test_execution_gate_regressions.py tests/unit/test_radius_stream_contract.py tests/unit/test_uport_execution.py -q`. API: `python -m scripts.check_execution_authority_runtime --output outputs/web-intent-audit/<새 파일>.jsonl`(기존 파일 덮어쓰기 금지).
2. 일반 RAG·사고 관계·시계열 직접 호출 및 수정/재개 계약을 실제 서비스에서 추가 검증한다. 원천 권한 변경, Agent 변경, 슬롯 변경 시 실행 전 차단을 확인한다. RAG SQL 전체 필수 열과 검증 열 목록의 일치도 후속 감사한다. 테스트 결과와 실제 실행 결과를 분리한다.
3. 브라우저에서 Evidence 메뉴·분석 아래 비교 근거·지도와 질의창 높이·긴 대화 내부 스크롤을 확인한다. Windows browser sandbox helper 실패로 남은 E2E다.
4. **Phase B**: AIS/V-PASS·수치조류·바다갈라짐·Observation 원천/기간/커버리지 및 실행 adapter. Data Discovery의 기존 예시 catalog 항목을 실제 원천으로 검증/교체한다. metadata 발견을 실제 데이터 검증으로 취급하지 않는다.
5. C KG/인용/lineage/S-101 portrayal → D 사람 승인 3→30→300+ 및 hard negative/대화/복합/실패/holdout → E strict benchmark/CI/CD/SLO/monitoring → F FastPath·retriever 학습 검토. Planner QLoRA는 조건 충족 후 판단한다.
6. **P1 shadow 실험**: 규칙/Qwen/융합은 동일 후보 비교 전용, 실행 권한 없음. calibration UNFITTED, human gold 미승인, QLoRA DEFER. 동점/후보 구분력/추가 확인 오류와 CPU 지연을 독립 gold로 평가한다.

- 공유 작업 보존: 별도 관리자 UI script 및 index의 해당 script 태그/관리자 인계 절, 런타임 피드백 JSONL은 이 커밋에서 제외한다. 자동 생성 출력과 로그도 제외한다. GitHub 푸시 후에도 이 파일들 때문에 작업 트리가 dirty일 수 있다.

## 2026-09-28 실행 권한 단일화 1차 및 Evidence 검토 메뉴

- 사용자 우선순위인 Phase A부터 진행했다. RoutePlanner의 자체 승인을 제거하고 지도 이동·정의·legacy 조회·반경/영역/최근접/레이어·통항·UPort의 승인 부여를 ExecutionValidator로 모았다. 입력/binding hash가 바뀌거나 READY 플래그만 있는 QEC는 승인으로 취급하지 않는다. [변경 범위·검증·A–F 순서](execution_authority_and_review_20260928.md).
- P0 기본 반경 불일치를 수정했다. 위험객체 3km·사고 10km의 암묵 기본값을 제거하고 명시 반경/지도 영역을 요구한다. 반경 상한은 공통 50km다.
- Evidence 검토·승인은 주요 메뉴로 이동했다. 분석 결과 아래의 접이식 비교 근거와 별도로, 검토 화면에서 저장된 최근 30개 요청의 원문→실제 정규화→규칙/Qwen/융합 순위→실행 검증/차단 사유를 확인한다. Evidence 승인과 human gold/실행 권한은 분리한다. 질의창은 지도와 같은 높이, 내역 내부 스크롤, 하단 입력 고정으로 변경했다.
- 단위 검증: 110 passed 및 관련 그래프 회귀 134 passed; 정책 수정 후 최종 반경/통항/승인 회귀 93 passed. 중복 포함이므로 합산하지 않는다. 첫 실제 API 검증에서 30초 관측 타임아웃 3건이 발생했고 원본 v1을 보존했다. 180초 제한 재검증 v2는 **5/5 통과**: 지도 이동·정의·1km 검색은 COMPLETED와 validator 승인 기록, 반경 누락은 NEEDS_CLARIFICATION, 60km는 BLOCKED. UI 자산·검토 이력 API 응답도 확인했다. 원본 `outputs/web-intent-audit/20260928-execution-authority-v2.jsonl`.
- 브라우저 자동화는 Windows sandbox helper 초기화 오류로 시작하지 못했다. 메뉴 클릭·스크롤의 실제 렌더링은 미검증이다. 관리자 메뉴는 별도 공유 작업의 변경을 보존한다.
- 다음 실행 순서: Phase A의 일반 Standard RAG/보조 Agent registry 진입점 전체 QEC 감사와 legacy 재개 계약 → B 실제 원천/커버리지 → C KG/인용/lineage/공식 portrayal → D 사람 승인 자료·hard negative·대화/복합/실패 → E benchmark/CI/SLO/monitoring → F 학습 여부 판단. **모든 Agent QEC 완료로 선언하지 않는다.** Qwen/융합은 shadow, calibration UNFITTED, human gold 미승인, QLoRA DEFER다.

## 2026-09-28 GeoLLM 관리자 메뉴 위치 및 질의창 스크롤 보완

- 사용자 요청에 따라 관리자 메뉴를 GeoLLM 통합 대시보드 바로 다음에 배치했다. 작은 화면의 주요 메뉴에도 같은 순서를 적용한다. 관리자 화면에서 REST API 라이선스 관리 진입점과 연결 상태를 제공한다.
- 최신 소스의 제한된 패널 높이, chatHistory 내부 스크롤, 입력 영역 고정을 확인하고 키보드 스크롤 접근성과 flex 최소 높이를 보완했다. 기존 Evidence 화면 및 진행 중 질의 처리를 보존한다.
- 검증: localhost:8000 실제 HTML과 admin-workspace.js 제공 확인, 제공된 JS의 node --check 통과. 실제 브라우저 클릭/스크롤 렌더링은 미검증이다. 관리 서비스(3002)는 이 작업에서 시작하지 않았다.
- 다음: 브라우저에서 긴 대화의 내부 스크롤 및 대시보드/관리자/Evidence 전환 확인. 별도 서비스 기동 후 관리자 인증·라이선스 발급 흐름 검증. 실행 권한 및 shadow 정책은 변경하지 않는다.
- 다른 작업의 index.html/Evidence 변경과 같은 작업 트리를 공유하므로 이번 UI 변경은 미커밋 상태로 유지한다. 런타임 출력은 소스에 포함하지 않는다.

## 2026-09-28 웹 요청의 실제 규칙/Qwen/융합 비교와 지도 이동 허용

- 사용자 지정 우선순위에 따라 웹 SSE 요청(빠른 지명 이동 포함)마다 실제 Qwen 후보 점수 비교를 실행하도록 연결했다. 단일 worker/대기열과 별도 comparison_id를 사용하며, 웹에서 규칙·Qwen·동일 가중치 융합 순위, 원문 슬롯, 모델 해석과 실제 실행 판단을 확인한다. [설계·실패 기록·최종 재현](live_web_intent_comparison_20260928.md).
- 같은 후보를 평가하고 규칙 기준선의 legacy Ollama 호출을 제외했다. prompt/model digest/registry/source hash, 실제 입력·출력·지연, 실행 관측을 SQLite에 기록한다. 모델과 융합은 shadow 전용이며 실행 권한은 없다. gold=null, calibration=UNFITTED, QLoRA DEFER다.
- `해운대구로 이동`은 단일 행정지명 정확 일치·유효 좌표·출처·명시적 이동 조건에서 map_view_only로 허용한다. 분석 권위/registry 승격은 false이며 일반 위치 resolver의 분석 승인 정책은 유지한다. 복합/분석/제외 조건과 모호한 후보는 자동 허용하지 않는다. 지명 마커를 선석으로 오표시하거나 좌표를 임의 이동시키지 않는다.
- 최종 관련 회귀 **114 passed**. 실제 API 비교 **2/2 계약 통과**: 이동 COMPLETED, 주변 위험객체 NEEDS_CLARIFICATION; 둘 다 Qwen 호출과 세 순위 기록 완료. 원본 `outputs/web-intent-audit/20260928-live-comparison-v4/`, 운영 기록 `geollm_results/web_intent_comparison.sqlite3`. 브라우저 도구는 Windows sandbox helper 오류로 시작되지 않아 실제 클릭/렌더링 E2E는 미검증이다.
- P1 제한: Qwen 3.5 4B는 CPU 100% 환경에서 원본/압축 요청 모두 180초 timeout. 웹 기본값을 설치된 Qwen 2.5 1.5B로 조정했다. 1.5B 최초 응답의 문자열 null·후보 중복/누락은 검증에서 거절했고 원문 enum/후보 필수 점수 스키마로 보완했다. 실패 원본은 v1–v3 및 DB에 남겼다.
- 최종 1.5B 비교 지연은 약 63초/59초다. 위험객체 요청에 모든 후보를 1점으로 평가하고 추가 확인 불필요라고 판단한 한계가 남는다. 실제 실행은 이 판단을 따르지 않는다. 웹은 상위 동점을 명시하며, 단순 순위 일치나 구조 검증 통과를 정확도로 취급하지 않는다.
- 다음 실행 순서: 실제 웹 추가 사례를 필수 작업/슬롯/금지 대체 결과 기준으로 human gold 검수 → 후보 구분력·추가 확인 판단 오류 및 4B 지연 분석 → 독립 holdout/calibration. P0의 사건/VTS/예측/신항만예정지역 오해석과 기본 반경 정책 불일치는 아직 미해결이며, 기존 우선순위로 이어간다. 피드백 JSONL과 런타임 출력은 소스 커밋에서 제외한다.

## 2026-09-28 사용자 우선순위: 웹 질의의 의도 오류와 실행 미지원 분리

- 사용자는 한국어 의도/슬롯과 Qwen(Ollama 실행)·규칙 융합 비교 흐름을 우선한다고 재확인했다. 이번에는 모델 비교 이전에 현재 웹 서비스의 해석 오류와 실행 미지원/원천 부족을 분리했다. [검수 보고서와 재현](web_intent_execution_audit_20260928.md).
- 실제 웹 샘플 100개를 같은 SSE API로 순차 실행했다. 완료 이벤트 100/100, 관측 오류 0, COMPLETED 9 / PARTIAL 14 / NEEDS_CLARIFICATION 69 / BLOCKED 8. Browser 도구는 두 차례 Transport closed여서 클릭·지도·렌더링은 미검증이다. 기본 실험은 지도/대화 문맥 없이 수행했으며 상태 분포는 정확도가 아니다.
- 근거 기반 AI 검토에서 37(사건→지명), 51(바다갈라짐 시간→반경), 52(예측→지명), 56(VTS 축약→지명), 72/73(신항만예정지역→항만 기준점)의 의도/작업 해석 오류 6건을 확인했다. 전체 오류가 6건뿐이라는 의미나 human gold가 아니다. 대조 401은 사건을 사고로 바꾸면 실제 59건을 조회했다.
- 선택 객체 API 5/5, 속성/부정/복합 API 10/10 계약 통과. 객체 조회는 실행되지만 공식 portrayal은 PARTIAL, 부정/복합은 명시적 NOT_RUN이다. 31/32는 요청 월 미적재이며 대조 404의 최신 적재 월 AIS는 실제 2023-12 집계 6,847,473건을 반환해 의도 오류/연산 미지원과 구분했다.
- 새 P0: 72/73의 잘못된 COMPLETED와 S-101 위험객체 기본 반경 정책 불일치. 실제 DB geometry만 준 대조 402는 명시 반경 없이 3km/140건, 대조 403은 명시 1km/49건이다. `s101_radius_execution.parse_distance()`의 기본값이며 기존 문서의 근거 없는 반경 제거 완료 주장과 일치하지 않는다. API가 기본값을 고지한다는 점과 정책 정합성 문제를 함께 기록한다. 운영 수정은 이번 평가에 포함하지 않았다.
- 다음: 위 오류/대조쌍을 필수 작업·슬롯·금지 대체 결과 단위로 사람 검수 → fast path 후보 누락과 S3 완료 판정/반경 정책 정리 → 동일 후보 Qwen S4 원문 선택·지연 smoke → 전체 규칙/Qwen/융합 비교 → 독립 gold/calibration. 실행 미지원·원천 부족을 Qwen 의도 오류로 자동 집계하지 않는다. 신규 Qwen 추론/승격은 없고 QLoRA DEFER다.
- 원본은 `outputs/web-intent-audit/20260928-v1/`, `20260928-selected-feature.jsonl`, `20260928-marine-mapping.jsonl`, `20260928-probes.jsonl`에 분리했다. 4개 대조 질의 재현 스크립트는 `scripts/check_web_intent_disambiguation.py`다. 기존 사용자 피드백 JSONL은 소스 커밋에서 제외한다.

## 2026-09-28 다음 단계 점검

- 관련 공통 실행 계약 단위 테스트는 컨테이너에서 62 passed, 경고 1건으로 재확인했다.
- `python scripts/check_web_db_connection.py`는 9/11 통과했다. 웹 페이지·health는 200이나 부산/인천 선석 API가 모두 503이었다. 컨테이너 실행 상태만으로 원천 정상 여부를 판단하지 않는다. 이전 11/11은 과거 검증 결과다.
- 다음 최우선은 위 스크립트로 재현되는 선석 조회 503의 원천 연결/조회 경로 진단과 정상화 확인이다. 이후 사고·통항 경로의 공통 계획/실행/근거 계약 감사 → 공식 portrayal 규칙 trace → 전체 처리 lineage → 복합/부정 조건 실제 실행 순서를 유지한다.
- 이번 점검은 신규 Ollama 추론·calibration을 수행하지 않았다. 독립 human gold/holdout 및 지연 검증 전 shadow 실행 권한 승격과 QLoRA는 보류한다.
- 항행 API 회귀는 최종 7/7 통과했다. 부산 선석 API는 별도 재시도에서 실제 FeatureCollection을 반환했다. 최초 503 원인은 미확정이며 지속 장애로 단정하지 않는다. 전체 웹·DB 재검사와 병행 부하 안정성 검증은 남았다. 전체 저장소 테스트와 브라우저 E2E는 이번 점검 범위가 아니다.

## 2026-09-26 공통 오케스트레이터 계약을 속성 검색으로 확대

- [상세 설계·검증·재현 문서](orchestration_execution_contracts_20260926.md)를 추가했다. 사용자 최우선인 후보/문맥 → 계획 → QEC → 실행 검증 → 근거 연결을 S-101 속성 검색에 확장했다. 일반 semantic router/ContextResolver 전체 개편은 아니다.
- `source_attribute_search` operation을 등록하고 RoutePlanner, typed QueryExecutionContext, SchemaBindingAdapter, execution validator, EvidenceBuilder를 사용한다. 원문에서 다시 해석한 매핑과 Feature/속성 조건/registry·FC hash가 일치해야 실행한다.
- 계획 hash, SQL hash, 결과 hash와 query_execution_id를 남기며 슬롯·실행·공간 근거를 같은 실행으로 연결한다. 검증 준비 상태와 실제 실행 성공/실패를 분리하고 DB 장애를 0건 조회로 대체하지 않는다.
- 관련 단위 **62 passed**, 실제 속성 API **10/10**, 선택 객체 API **5/5**, 웹·DB **11/11** 통과. 원본: `outputs/marine-mapping/orchestration-v1.jsonl`, `outputs/selected-feature/orchestration-v1.jsonl`. 의미 정확도·브라우저 E2E·전체 테스트 통과를 의미하지 않는다.
- 마지막 항행 실제 회귀도 **7/7** 통과했다. 통항 분석 PARTIAL, 위치 부족 clarification, 정의 COMPLETED 상태를 유지한다.
- P1 shadow는 신규 모델 추론/승격 없이 유지하며 QLoRA DEFER다. 다음 P0는 사고·통항 등 다른 실행 경로의 동일 계약 감사 → 실제 portrayal 규칙 근거 → 처리 lineage·복합/부정 작업 실행이다.
- 사용자가 요청한 GitHub push에는 앞선 로컬 커밋 `da09b99`, `f845a96`과 이번 코드·테스트·registry·상세 문서를 함께 포함한다. 사용자 피드백 JSONL 및 outputs 실행 원본은 제외한다.

## 2026-09-26 사용자 우선순위: 공통 오케스트레이터와 선택 객체 근거

- 사용자 지정 최우선 축은 semantic router, context resolver, QueryExecutionContext, route planner, execution validator, Evidence builder의 연결이다. 개별 기능을 추가할 때 후보 해석 → 문맥/슬롯 → 계획 → 입력·원천 검증 → 실제 실행 → 근거 → 완료 판정의 일관성을 먼저 검증한다.
- 선택 객체 요청을 기존 후보/semantic slot 해석 뒤 `selected_feature_lookup` 계획으로 연결했다. RoutePlanner registry, typed QueryExecutionContext, SchemaBindingAdapter의 실제 원천 컬럼·SELECT 권한 확인, 공통 execution validator, EvidenceBuilder를 사용한다. 명시 선택 ID·원천은 request 문맥에서 해소하며 일반 ContextResolver/semantic router 전체를 개편한 것은 아니다.
- 선택 객체의 client 속성 대신 `projection.s101_feature_valid`에서 유일한 ID를 조회한다. 원천·ID 누락/오류, 미존재/중복, 원천 장애는 완료되지 않는다. 계획 hash, 실행 ID, 조회 행 hash와 EvidenceBundle 연결을 기록한다. 행 hash는 조회 시점 결과 식별자이며 원천 파일 전체 lineage가 아니다.
- 기존 Python portrayal 선택은 `CANDIDATE_NOT_VERIFIED`, `official_rule_executed=false`로 구분한다. 공식 PC 규칙 실행 trace가 없어 심볼 연결 요청은 PARTIAL/OUTPUT_OBLIGATIONS_UNMET를 유지한다. portrayal 완료를 위해 필요한 공식 rule/symbol binding은 여전히 P0다.
- 초기 직접 조회 버전은 실제 API 5/5 (`outputs/selected-feature/resume-v1.jsonl`), 초기 모듈 단위 9개 통과. 공통 오케스트레이터 연결 이후 최종 검증은 아래 후속 결과로 구분한다. 첫 관련 테스트 실행은 backend 재시작으로 중단되어 통과 집계에 포함하지 않는다.
- 공통 연결 후 선택 객체/완료 계약 **29 passed**, 선택 객체·execution validator·EvidenceBuilder 최종 회귀 **31 passed**(일부 중복). 실제 API `resume-v2.jsonl` **5/5**로 QEC readiness, 실행 ID와 근거 ID 일치까지 확인했다. 최초 공통 검증 회귀는 20 passed/1 failed였으며 바다갈라짐 미적재 테스트가 운영 executable registry에 의존한 fixture 문제를 수정했다. 운영 바다갈라짐 상태는 변경하지 않았다.
- 선택 객체 처리 flag 초기화까지 포함한 최종 코드 재기동 후 `outputs/selected-feature/resume-v3.jsonl` **5/5** 재확인. 정상 객체·portrayal 부분 완료·선택 없음·잘못된 원천·잘못된 ID를 검사했다. 브라우저 클릭과 전체 서비스 의미 정확도는 미측정이다.
- Qwen은 모델, Ollama는 실행 프로그램이다. 현재 융합 대상은 규칙/슬롯/registry와 모델 후보 평가이며 Qwen·Ollama 두 모델의 앙상블이 아니다. 신규 모델 추론·승격은 이번 작업에 포함하지 않는다.
- 다음: 공통 오케스트레이터의 계획/실행/근거 계약 회귀 확대 → 실제 portrayal 규칙 실행 근거 → 처리 lineage 및 복합 요구. 독립 gold/calibration, 일반 문맥 해소의 정확도·지연 검증과 QLoRA DEFER 조건은 유지한다.

## 2026-09-26 재개: S-101 속성 검색과 입력 계약 검증

- 기존 미커밋 FC 참조 파서·매핑 registry·속성 검색 구현을 이어 검증했다. 잠제/수중방파제는 `ShorelineConstruction`의 `categoryOfShorelineConstruction=1 AND waterLevelEffect=3`으로 제한된 검색이다. 누락 속성은 제외하며 전체 실세계 잠제의 완전한 매핑이나 human gold 승인을 의미하지 않는다. 물양장·예선·선유장의 미해결 매핑은 실행을 차단한다.
- 실제 API 초기 `outputs/marine-mapping/resume-v1.jsonl`은 **7/8**이었다. `잠제를 찾아줘`가 장소 이동 단축 경로로 들어가 지도 기준점 확인만으로 COMPLETED를 반환했다. 등록된 원문 용어의 실행 요청은 정식 매핑/슬롯 검사로 보내도록 수정했고 최종 반경 누락 결과는 `NEEDS_CLARIFICATION/RADIUS_REQUIRED`다.
- 속성 검색 실행 함수에서 지도 `exclusions` 및 불일치/복수 `target_features`를 검사하도록 보강했다. 직접 호출에서도 질의 부정 조건을 검사한다. 부정·복합 실행 지원을 완료한 것은 아니며 미지원 조건은 `NOT_RUN`으로 차단한다.
- 최종 실제 API **10/10** 계약 통과: `outputs/marine-mapping/resume-v2.jsonl`. DB의 실제 잠제 조건 객체에서 평가 기준점을 얻고 조회 행의 두 속성, execution ID, 미해결/부정/복합/반경 누락 응답을 확인했다. 의미 정확도나 F1 측정은 아니다.
- 컨테이너 최종 관련 단위 **102 passed**, shadow 계약·평가 **25 passed**. 앞선 graph 포함 회귀 **98 passed**는 일부 중복이며 최종 fast-path 수정 이전 결과다. 호스트 Python은 `structlog` 부재로 수집 실패했다. 재시작 직후 웹/항행 점검은 연결 거부로 실패했고 준비 완료 후 웹·DB **11/11** 통과했다. 전체 저장소 테스트/브라우저 조작 검증을 의미하지 않는다.
- 준비 완료 후 `check_navigation_runtime.py`도 **7/7** 통과했다. 부산/인천 통항 결과는 PARTIAL을 유지하며 위치 없음·먼 위치·미등록 항만과 정의 질의를 함께 확인했다.
- P1: 기존 원문 선택 schema 및 동일 실험 설정 검사 변경을 보존·회귀 검증했다. 신규 Ollama 추론이나 calibration을 수행하지 않았고 `used_for_execution=false`, QLoRA DEFER를 유지한다.
- 다음 P0: portrayal/선택 객체의 실제 근거 산출물 → 전체 처리 lineage → 복합 작업·부정 조건의 실제 실행 지원. 매핑의 의미 범위와 원문 판/human 검수, API 병행 부하 지연 및 readiness 대기는 남은 제한이다. 사용자 피드백 JSONL과 outputs 원본은 소스 커밋에서 제외한다.

## 2026-09-26 해수부 순화어 런타임 연결과 직접 근거 조회

- [구현·검증 문서](mof_terminology_runtime_20260926.md): 기존 4개 순화어 후보를 원문/hash/페이지를 포함한 보조 registry로 만들고 실제 질의 분석·슬롯 trace·검수 양식에 연결했다. 같은 번호 표 행 안에서만 관계를 추출하도록 다음 행 오연결 문제도 수정했다.
- 원문과 선택적 띄어쓰기를 보존하고 접두부·동음이의어·다중어 제외·인용을 구분한다. 미검수 순화어 관계로 Feature/KG/tool 입력을 자동 확정하지 않는다. 매핑 미해결 및 관련 capability 입력 계약을 trace에 남긴다.
- `잠제의 순화어는?`은 기존 일반 경로에서 30.204초 관측 timeout이 발생했다. 명시적 단일 순화어 질문을 원문 registry 직접 조회로 수정했다. 최종 실제 응답은 `terminology_relation_lookup`, 원문 인용·페이지·hash, LLM 미사용이며 1.012초였다. 일반 정의/복합 실행 질문을 이 경로로 대체하지 않는다.
- 관련 단위 45개와 별도 한국어/평가 회귀 48개, 합계 93개 통과. 실제 API `live-mof-terminology-v3.jsonl` 13/13 계약 통과. 초기 readiness 실패와 v2 12/13 결과를 기록했고 대기 시간 설정 및 readiness 별도 기록을 추가했다. 의미 정확도/F1을 측정한 결과는 아니다.
- 다음: 순화어의 의미 범위와 FC/DCEG 객체·속성 관계 검수 및 사전 확대 → 승인된 매핑의 실제 검색·도구 반영 → 독립 gold → Qwen 원문 선택·지연 개선과 동일 입력 비교. 이번에는 신규 Qwen 추론을 하지 않았고 shadow/QLoRA 승격은 보류한다. P0 portrayal·복합/부정 조건 실제 실행도 남아 있다.

## 2026-09-26 해양 근거 색인·공통 정규화 사전·혼합 평가 연결

- [후속 보고서](reference_linkage_and_mixed_evaluation_20260926.md): MOF 원문 12개 및 S-101 FC/DCEG의 6,090개 근거 단위에 원천·텍스트 hash와 페이지/문단/코드 locator를 부여했다. fonttools 평가용 설치로 PDF 경고 340개 단위를 해소했으며 빈 텍스트 22개·제어문자 4개와 판 보류 50쪽을 구분한다.
- query 원문을 유지하며 Kiwi와 semantic binding의 기존 해양/S-101 사전을 통합했다. 정박지→AnchorageArea→기존 KG seed 누락을 실제 API에서 수정 확인했다. 후보 다중성·제외 조건·미존재 Feature 필터는 유지한다.
- MOF 순화어 4개는 원문 구간과 연결된 AI_REVIEW_REQUIRED 후보다. 새 전체 ontology 구축이나 운영 query 자동 치환 완료가 아니다. 검수 양식 100개 중 18개에 근거 후보를 연결했고 gold 참조의 hash/locator/인용/판/검수 상태를 검사하도록 했다.
- 기존 1.5B/4B 동일 10문항 응답을 규칙/Qwen/혼합으로 재평가했다. 입력·문항·prompt·추론 설정 일치를 강제하며 실패를 제외하지 않는다. 독립 human gold와 calibration이 없어 의미 accuracy/F1은 null, 혼합 슬롯/계획 점수도 아직 null이다. 신규 Qwen 호출은 없었다.
- 최종 근거·혼합·사전 단위 테스트 22개와 별도 Kiwi 활성 테스트 1개가 통과했다. API 최초 readiness 실패 0/8을 보존하고 대기 기능을 추가했다. 준비 완료 뒤 실제 API 최종 9/9 통과(침선 실제 도구 실행 및 부정 사례 포함).
- 다음: 현행 법령/지침 최종본 검증 → MOF 용어·관계 검수와 승인된 정규화 반영 → 독립 gold → Qwen 원문 선택·지연 개선 후 동일 후보 실험 확대. P0 portrayal/복합 작업·부정 조건 실행 및 QLoRA 조건부 보류는 유지한다.

## 2026-09-26 GitHub push 및 해양수산부 공식 원문 확보

- 사용자 요청으로 기존 커밋을 `origin/main`에 push하고 원격 `453b58a`를 확인했다. 후속 자료 수집 코드·목록·문서는 별도 커밋으로 push한다.
- [수집 보고서](maritime_reference_acquisition_20260926.md): 해양수산부 공식 첨부 12개(PDF 4/HML 5/HWPX 3), 출처 페이지 7개를 `Dataset/authoritative_references/mof/20260926-v1/`에 보관했다. 실패 0, 19개 hash 재검증, 기존 S-101·사고자료 12개는 중복 다운로드 없이 목록화했다.
- PDF 페이지/일부 본문 및 HML/HWPX XML 확인 완료. 지침 PDF 표지 `2019-xx`와 동반 제정문 사이의 판 불일치는 GOLD_APPROVAL_BLOCKED로 기록했다. 지정 고시의 제외구역·지적경계 조건도 확인해 좌표만으로 자동 공간 적재하지 않았다.
- 원문은 로컬 Dataset에 보관하며 GitHub에는 재현 스크립트·출처/hash 목록·검수 상태를 보존한다. 기존 사용자 피드백 JSONL은 제외한다.
- 다음 참조 작업: 현행 통합법령·후속 개정 확인 → 불일치 자료 판 검수 → 조항/용어 locator 및 canonical ID 연결 → 독립 human gold. 자료 수집은 완료했으나 원천 전체 망라·RAG/DB 적재·gold 승인은 미완료다. 기존 P0 실제 작업 산출물 및 shadow 지연 개선도 남아 있다.

## 2026-09-26 최종 재검증 및 해양 정답 근거 기준

- `web-samples-v4/`: 실제 API 100/100 완료 이벤트, 도메인 FAILED 0, 관측 오류 0. COMPLETED 9 / PARTIAL 15 / NEEDS_CLARIFICATION 68 / BLOCKED 8. 상태 분포는 의미 정확도가 아니며 추가 질문 68건의 필요성은 독립 검수가 남았다.
- 45번은 빈 graph update 수정 후 SQLAlchemy 2.1의 기본 PostgreSQL 드라이버 변경으로 `No module named 'psycopg'`가 발생했다. 기존 psycopg2와 호환되는 SQLAlchemy `>=2.0.31,<2.1`로 고정하고 lock/image를 재생성했다. 실제 2.0.54·psycopg2 확인 후 v4에서 45번 COMPLETED와 오류 없음 확인. 실패 v2/v3 원본을 보존했다.
- `stage-matrix-v1.json`: 동일 원문·ID 100개를 S0와 대조했다. 상태/오류/route/분석유형/계획 도구 중 변화 사례 5개, 관측 오류 0. 슬롯·KG·입력 계약·실행 ID·근거 수를 함께 기록하며 정답 판정은 아니다.
- 기존 광범위 324개 회귀 통과에 더해 최종 이미지에서 평가 지표 테스트 11개 통과(중복 포함). accuracy, macro/micro-F1, 허용 도구 대안·raw 슬롯·clarification 지표를 구현했다. human gold 부재로 실제 의미 점수는 null이다.
- [해양 정답 근거 기준](maritime_evaluation_reference_standard.md)과 `configs/evaluation/maritime_reference_policy.yaml`을 추가했다. 공식 사전 위키와 일반 위키를 구분하고, FC/PC/DCEG·법령·고시·관측 데이터의 적용 범위와 검수 계약을 정했다. 검수 양식에 출처·최소 주장 필드를 추가했다. 정책은 설계 기준이며 원천 자동 수집·서명/진위 검증·런타임 강제 적용은 미완료다.

다음 실행 순서: P0 실제 portrayal/선택 객체 근거·처리 lineage·복합/부정 조건 실행 보강 → 해양 참조 원천 snapshot/locator와 독립 검수 gold 구축 → shadow 원문 선택·지연 문제 개선 → smoke 통과 후 전체 동일 후보 비교. 9B 및 QLoRA 승격 조건은 여전히 미충족이다. 웹 브라우저 조작은 미검증이며 이번 검증은 실제 SSE API/DB 경로다.

## 2026-09-26 한국어 슬롯·온톨로지/KG·도구 계약 구현

최신 구현과 판단 근거는 [구현·평가 보고서](korean_pipeline_implementation_20260926.md), 검수 방식은 [한국어 shadow 검수 지침](korean_shadow_annotation_guide.md)에 기록했다. 아래 9월 25일의 미설치·계획 상태는 당시 이력이며 현재 상태가 아니다.

- S0: 실제 API 100개 기준선과 모델 입력을 고정했다. 실제 후보 trace 85개, 없는 15개를 구분한다. 과거 기준 시각은 없으므로 생성하지 않았다.
- S1/S2: 원문 구간·출처·거리/기간 검증, Kiwi 0.23.2와 모델 0.23.0 고정, registry 사전·토큰 근거, 부정/문맥/수량 공통 검사를 구현했다. 원문/명시 지도 입력에 근거 없는 반경은 제거한다. 부정/제외는 현재 무시한 실행을 차단하는 단계이며 실행 지원 완료가 아니다.
- 온톨로지/KG/도구 연결: 사전 canonical ID→타입 검증 관계→KG seed→capability 입력/출력 계약을 연결했다. 원문·사전·ontology·KG hash와 unresolved 입력을 기록하고 실제 graph RAG seed와 거리 도구 입력에 반영한다. KG 관계를 사실·실행 권위로 승격하지 않는다.
- S3: 공통 종료 노드에서 필수 산출물을 감사한다. 46/47/48/76/84를 재검증했고 관련 없는 문서나 일반 사건 조회로 완료하지 않는다. portrayal 매핑·선택 객체 근거·전체 처리 lineage 자체의 완성은 남았다.
- 실제 API 100개: `web-samples-v1/`, COMPLETED 9 / PARTIAL 14 / NEEDS_CLARIFICATION 69 / BLOCKED 8. 이후 76의 dispatch 수정은 `p0-followup-v2/`에 별도 보존했다. 상태 분포는 정확도가 아니다. 기존 API 계약 13/13, 신규 계약 7/7. 최종 수정 이후 재검증은 구현 보고서의 후속 기록을 따른다.
- S4: Qwen3.5:4b 설치·동일 후보 runner 구현. CPU 실행 대표 10개 시험에서 구조/인용/슬롯 근거 통과 3, 원문 인용 실패 5, 슬롯 거부 1, 120초 timeout 1. p50 95.835초. 의미 정답률이 아니며 전체 모델 100개 평가 완료가 아니다. 해당 설정은 smoke를 통과하지 못해 전체 확대/운영 채택을 보류한다.
- S5/S6/S7: 독립 human gold·calibration·holdout 미확보. 모델 출력 없는 개발 검수 양식 100개를 만들었다. 9B는 검증된 자원 여유와 무 timeout 조건 미충족으로 보류, QLoRA DEFER. shadow는 계속 `used_for_execution=false`다.
- 효율: 요청 내 참조 검증 16→10회, warm 한국어 분석 p50 1.218ms / p95 2.717ms, binding p50 0.239ms / p95 0.661ms를 관측했다. 단일 개발 환경 측정이며 전체 API 개선율을 주장하지 않는다.
- 배포 재현: Kiwi/model/jsonschema 고정과 poetry.lock 추가, Dockerfile packaging 호환 범위·pip check 보강, runtime 산출물을 이미지 context에서 제외했다. backend 새 이미지 재생성 후 관련 324개 테스트, 실제 API 계약 13/13 및 신규 8/8 통과. 실제 항만 후보 선택 후 1852m Wreck 검색 8건과 근거 8개를 확인했다.
- 후속 실패도 보존: `web-samples-v2/`의 45번 legacy 응답에서 빈 graph update가 SSE 종료를 일으켰다. 상태 update를 보존하도록 수정하고 회귀 테스트를 추가했다. 최종 재실행과 상세 근거는 구현 보고서에 기록한다.

다음 순서: 최종 회귀/런타임 확인 → P0의 실제 산출물·복합 작업·부정 조건 실행 보강 → 원문 span 선택 방식의 shadow adapter 개선과 자원 검증 → smoke 통과 후 전체 동일 후보 비교 → 독립 평가 후 승격/QLoRA 판단. 사용자 피드백 JSONL 및 outputs 원본은 소스 커밋에서 제외한다.

## 2026-09-25 한국어 슬롯·Kiwi·Qwen3.5 상세 작업계획

사용자 지정 후속 계획: [한국어 의도·슬롯 보강 및 Qwen3.5 shadow 평가](korean_intent_slot_shadow_plan.md). **계획 문서 작성 완료이며 신규 구현·모델 실험 완료가 아니다.** 원문 구간/단위/부정/문맥 근거 → Kiwi → 작업별 완료 계약 → 동일 후보 Qwen3.5 4B → 독립 평가와 조건부 9B → QLoRA go/defer 순서다.

- 왜: 무근거 반경·날짜, 부정 표현의 사건 필터 오인, 관련 문서만으로 분석 완료, shadow/API 병행 부하를 각각 해결해야 한다. 단일 intent 일치율로 성공을 판정하지 않는다.
- 어떻게: 기존 registry·KG·PostGIS·도구 실행은 유지하고 원문 근거 슬롯 및 필요한 작업 계약을 추가한다. 모델은 고정 후보의 해석과 점수만 제안하며 shadow 결과는 실행에 반영하지 않는다.
- 이번 재확인: backend 실행 및 `/health` 200, Kiwi 미설치, Qwen3.5 4B/9B 미설치. 기존 Ollama 목록은 qwen2.5:1.5b/bge-m3/gemma2다. 저장된 `live-presets-v5` 100개·오류 0 및 `contracts-v7` 13/13을 재확인했다. 이전 단위 177개는 이번 문서 작업에서 재실행하지 않았다.
- 평가: 계획상 필요 작업 충족과 실제 작업 완료를 분리하고, 슬롯 원문/정규화 정확도·무근거 슬롯·불필요 질문·필요 질문 누락·과잉 실행·p50/p95 지연을 측정한다. 웹 100개는 개발 회귀셋이며 독립 holdout으로 재사용하지 않는다.
- 남은 조건: 하드웨어 계측, Kiwi/모델 설치·버전 고정, 독립 human gold와 calibration, 자원 격리. QLoRA는 DEFER다. 문서의 자원·표본 수 기준은 계획값이며 검증된 성능이 아니다.
- 다음 시작점: 상세 계획 S0(snapshot·자원 기준선) → S1(슬롯 근거 schema·단위 검증) → S2(Kiwi·부정 범위·fast path 공통 검사). 기존 P0 46/47/48/76/84는 S2/S3의 필수 회귀로 유지한다.

## 2026-09-25 후속: 샘플 파이프라인 수정 및 실행 검증

최종 검증: 관련 단위 **177 passed**, 실행 중 API 계약 **13/13** (`contracts-v7.jsonl`). 웹 샘플 `live-presets-v5`는 100/100 완료 이벤트 수신, 관측 timeout 0; COMPLETED 13 / PARTIAL 13 / NEEDS_CLARIFICATION 66 / BLOCKED 8. 상태 분포는 의미 정확도가 아니다. 아래 이전 실행 수치는 중간 이력으로 보존한다.

최종 재현에서 남은 P0: 샘플 46의 portrayal 매칭 대신 정의 반환, 47/48의 지도 객체 문맥 없이 문서 완료, 76의 원천 좌표 처리 방식 질문을 공간 검색으로 분류, 84의 '위치 없이'를 사고 필터 '없, 부근'으로 조회. 이 사례와 불필요한 clarification을 다음 작업의 출력·문맥·부정 표현 회귀 기준으로 삼는다. 상세 전후 trace: `outputs/pipeline-comparison/final-review/stage_matrix.json`.

상세 판단 근거: [pipeline_repair_review_20260925.md](pipeline_repair_review_20260925.md). 사용자 우선순위는 공통 GeoLLM 샘플의 **의도→슬롯→후보→실행 계획→실제 도구→결과** 검증이다. 브라우저 미연결은 이 검증의 차단 사유가 아니다.

- 항만 catalogue 대표점 SQL의 불필요한 unary union을 제거했다. 실제 73개 항만 그룹 조회 8.54초→0.13초. 정상 지명 원천과 장애 원천을 분리하고 동일 이름 불량 행/후보 자체 원천 장애는 계속 차단한다.
- 실행 산출물과 관련 문서 주제를 구분하고, 검증된 기존 후보를 요청 산출물에 따라 재선택한다. 장소 후보가 1위여도 traffic aggregation을 후보에서 배제하지 않는다. 검색 행동만으로 사고 후보를 만드는 신호를 제한하고 nearest 공간 신호를 보완했다.
- 최근 N개월은 현재 월 기준 source별 월 coverage를 검사한다. 과거 적재 기간으로 묵시적 대체하지 않는다. 최신 적재 월은 별도 의미로 보존한다. 고정 V-PASS 우세·12개월 문구, 임의 3km layer 반경을 제거했다.
- S-101 단일 Feature 매핑, 실제 traffic coverage/pgvector 진단, 작업 trace 문맥 부족 처리, SSE 도메인 결과·근거 보존을 구현했다. 적재 관련 문서 청크 조회만 수행한 응답은 PARTIAL이며 전체 적재 완료로 표시하지 않는다.
- 격리 환경 관련 회귀 **173 passed**. 실제 API 계약 검사 **9/9 통과** (`outputs/web-sample-review/contracts-v4.jsonl`). 최신 적재 월 부산항 AIS 조회는 실제 2023-12 자료 6개 교차 격자, 집계 합 6,847,473을 반환했다. 고유 선박 수 또는 현재 통항량이 아니다.
- 최초 Ollama 100개 결과는 기본 형식/인용 통과 69, 인용 불일치 27, JSON 실패 4. 슬롯·설명 오류가 남아 있으므로 정확도로 해석하지 않는다. 최초 lexical 후보 재생과 실제 서비스 후보는 다른 실험이다. `--live-candidates`로 후자를 분리했으며 동일 후보의 rule/Ollama/혼합 순위를 저장한다. human gold와 calibration 없이 실행 권한을 승격하지 않는다.
- 원시 출력은 `outputs/web-sample-review/`, `outputs/pipeline-comparison/`에 분리한다. 기존 사용자 변경 `data/feedback/query_quality_issues.jsonl`은 소스 커밋에 포함하지 않는다.

남은 P0: portrayal symbol 연결 근거 완결성, raw→표준화→serving 전체 lineage 진단, 복합 요구의 작업별 실행/누락/완료 계약, 최신 외부 예측 및 실제 LiDAR 엔진. 지명 한정어·동명이칭 추가 입력을 자동 좌표로 치환하지 않는다. 남은 P1: 사람이 검수한 독립 gold/holdout, 동일 후보·모델·prompt의 calibration과 ablation. QLoRA 조건은 여전히 미충족이다.

동일 서비스 후보 후속 8개 실험은 구조/인용 5개 통과, 3개 인용 실패였다. 통과 응답에도 무근거 반경·날짜가 남는다. 82/46번에서 후보 부족에 따른 ABSTAIN은 유용했지만 슬롯까지 신뢰할 수는 없다. 병행 부하 실험은 API 계약 6/9로 저하했고 timeout·항만 원천 시간 제한을 관측했다. 원본 `contracts-v5.jsonl`과 `live-candidates-v2/`를 보존했다. 후보/DB 동기 조회를 이벤트 루프 밖으로 이동했으며 상시 shadow 승격 전 자원 격리와 동시 요청 검증이 필요하다.

후속으로 사고 조회 필터가 없는 질의의 clarification 경로, 실제 Dataset 경로별 embedding NULL 집계, resolver registry 선언 목록을 추가했다. 해당 후속 단위 18개와 이벤트 루프 수정 후 관련 46개 회귀가 통과했다(앞의 173개와 중복 포함). 새 진단도 source coverage와 runtime availability를 구분하며 문서/등록 정보만으로 완료를 주장하지 않는다.

기준일: 2026-09-25
재개 원칙: 명시적 새 우선순위가 없으면 아래 `P0 미비점`부터 처리한다. 이번 세션은 사용자 지시에 따라 GeoLLM 공통 P1 Ollama shadow 실험을 우선 수행했다.

## 2026-09-25 GeoLLM 공통 shadow 실험 및 근거 평가

### 후속: 실제 웹 샘플 100개 응답 평가

- [웹 샘플 평가 보고서](web_sample_review_20260925.md): 실제 HTTP 페이지의 100개 preset을 웹과 같은 SSE API로 실행했다. COMPLETED 29 / BLOCKED 63 / NEEDS_CLARIFICATION 5 / 관측 timeout 3. **상태값은 정답률이 아니다.**
- Browser 연결 목록이 비어 화면 클릭·렌더링은 미검증이다. 사용자에게 연결을 요청했으며 지도 문맥은 임의로 넣지 않았다. SSE/API 관측과 브라우저 E2E를 구분한다.
- 샘플 21의 Feature 식별, 25의 구역 지도 표시, 28/30/31/32의 통항 집계, 79의 pgvector 동작 확인, 80/82의 판단 근거 요청이 관련 문서 답변으로 종료되는 **필수 결과 누락**을 확인했다. 28/30/31/32/33의 `traffic_analysis`는 null이다.
- 원천 장애 55건의 공통 경로를 확인했다. 실제 catalog에는 후보 1,985개가 있지만 항만 projection 집계가 5초 statement timeout으로 실패하고 전체 지명 해소에 전파된다. 원천별 격리·조회 비용 개선이 필요하다.
- 43/44의 정의는 로컬 FC 정의와 일치했다. 97/98은 공식 예측 원천 부재를 명시하고 차단했다. 이 제한된 성공을 전체 서비스 정확도로 확장하지 않는다.
- 원본은 `outputs/web-sample-review/live-presets-v1/`. 40/41/42는 30초 관측 timeout 후 기존 task가 RECEIVED로 남아 있었다. 관측 클라이언트 연결 종료의 영향과 실제 브라우저 동작을 분리해 재현해야 한다.
- 평가 수집기 `scripts/check_geollm_web_samples.py` 추가. 이번 평가는 운영 코드 수정 전 기준 결과이며, 운영 라우팅을 변경하지 않았다.

- 오프라인 shadow runner, Pydantic 계약 검증, 규칙/Ollama/혼합 순위·보정·원본 요청/응답·실행 관측·모델/prompt/registry/source 버전 기록을 구현했다. 운영 상시 관측이나 실행 결정권 승격은 아직 아니다.
- gemma2 9B는 180초 timeout 2회, 축약 입력 1회 307.9초. qwen2.5:1.5b 실제 16문항은 계약 통과 9/16, 중앙값 55.62초, 기존 API 관측 15건/관측 timeout 1건이다.
- 라벨은 AI 작성 REVIEW_REQUIRED이다. 단일 라벨 불일치를 오분류로 단정하지 않도록 `provisional_label_agreement`, `reference_label_coverage`로 수정했다. 의미 정확도·task coverage는 미측정이다. 공간 분석과 위치 조회처럼 같은 기능을 공유하는 route는 대안일 수 있다.
- [실험 결과](intent_shadow_evaluation.md), [16문항 판단 근거](intent_shadow_review.md)에 필수 작업, 기능 조합, 원문 보존, 관측 근거와 유보 사유를 기록했다. AI 의견은 human gold가 아니다.
- v1 입력 축약에서 반경 검색 설명이 빠진 문제를 수정했다. v2는 원문 인용·capability ID·판단 근거·미충족 작업을 필수로 받는다. calibration 2문항에서 구조·참조 통과 1건, 다른 후보 capability 참조 거부 1건. 내용 해석 문제는 남았으며 v2 전체 evaluation은 미수행이다.
- shadow/broker 회귀검증 **20 passed**. **QLoRA DEFER**: 독립 human gold/holdout, 반복 오류 분석, 모델·GPU·라이선스·rollback 조건 미충족.
- 원본 산출물은 `outputs/intent-shadow/{pilot-probe-v1,pilot-v2,qwen-pilot-v1,qwen-rationale-v2}`에 보존한다. runtime 로그·피드백은 소스 커밋과 구분한다.

## 2026-09-25 재수정 및 실제 검증 결과

### 웹·DB·서비스 상태

- `/`, `/uport/`, `/vision/react_lidar/`, 최신 LiDAR JS 번들 및 `/health` HTTP 200. `/health`만으로 DB 정상 여부를 판단하지 않는다.
- `POSTGIS_URL`은 `marine_geo`, `S101_DB_URL`은 `gbhd_s101`. 부산 선석 169건, 인천 선석 128건을 `projection.s101_feature_valid`에서 실제 조회했다. 잘못된 bbox/과대 bbox는 422.
- `python scripts/check_web_db_connection.py`: **11개 점검 모두 통과**. 실제 LiDAR 미등록 ID의 preprocess/classify는 모두 404이며 가짜 job을 만들지 않는다.
- LiDAR `lidar_datasets` 테이블이 없음을 발견했다. `python -m scripts.initialize_lidar_registry`로 빈 테이블을 생성했고 실제 조회 결과 **0건**이다. 샘플 데이터를 삽입하지 않았다. 파일 크기·점 수는 BigInteger이며 실제 메타데이터를 저장한다.
- Compose backend를 `up -d --no-build backend`로 재생성했다. tests와 ui의 읽기 전용 마운트가 적용돼 재시작 후에도 최신 웹 번들을 사용한다. DB/타일/ETA 서비스는 유지했다.
- 항만 조회가 재기동 후 5초 제한을 넘기는 오류를 실제 API에서 발견했다. `scripts/sql/20260925_navigation_port_index.sql`의 항만 전용 인덱스를 DB에 적용했다. EXPLAIN ANALYZE에서 **Index Scan**, 항만명 73개, 실행시간 **193.193ms**를 확인했다. 이후 실제 질의 7개가 모두 통과했다. projection을 재생성하는 환경에서는 이 인덱스도 적용해야 한다.

### 제거·수정한 실행 경로

- mock registry/client/VDB/S-111 DB, fake embedding, 합성 공간결과, LiDAR pilot 산출물 생성 코드를 제거했다. 단위검증에 사용하는 격리 fixture는 테스트 폴더에만 둔다.
- RAG 원천 장애는 `BLOCKED/RAG_SOURCE_UNAVAILABLE`로 반환한다. LLM 실패 시 실제 검색 문서 발췌만 사용하며 임의 규정 답변을 만들지 않는다.
- 임의 위험등급, 기본 흘수 8m, 근거 없는 UKC 10% 법적 주장과 LLM 위험등급 fallback을 제거했다. 검증된 위험규칙 엔진이 없으면 `UNKNOWN/NOT_EVALUATED`이다.
- 고정 정확도·품질 점수와 의미 없는 100% 표시를 제거했다. 측정하지 않은 점수는 null/미평가이며 registry hit·문서 수·도구 실행 여부는 관측값으로 따로 남긴다.
- `navigation_risk.py`, `port_context.py`, `quality.py`로 복합 분석·위치 해소·미평가 계약을 분리했다. `parsed_intent`와 최종 route가 분석은 `ANALYSIS`, 정의는 `DEFINITION`으로 일치한다.
- 위치는 명시 항만명을 우선하며, 지도 문맥은 선택 feature → 클릭 → 명시 geometry → viewport → 중심 순으로 해소한다. S-101 HarbourAreaAdministrative 실제 geometry/ID를 사용하고, 지도 최근접 항만은 기본 25km 정책 밖이면 clarification이다. DB에 수록된 항만 범위이며 전국 항만의 완전성을 보증하지 않는다.
- 통항 검색은 지정 geometry 또는 사용자가 준 반경으로 제한한다. 누락된 실행 결과를 통항량 0으로 대체하지 않는다. 격자·월 합계는 고유 선박 수/실시간 위험도가 아니라고 명시한다.
- 실패·부분 결과를 report 단계에서 COMPLETED로 덮어쓰지 않는다. UI도 실행하지 않은 단계를 모두 완료 처리하지 않는다.
- LiDAR UI의 날짜/장비/CRS/좌표/점 수/밀도/RGB 고정값, 대시보드 목업 및 이전 배포 번들을 제거했다. 실제 파일 헤더를 표시하고 값이 없으면 미확인·미측정으로 표시한다.
- 전처리는 실제 PDAL 산출물과 LAS 헤더 점 수를 확인한 경우에만 성공한다. 정합·CRS 변환·RMSE는 미수행/미측정이다. 분류·DEM/S-111 의미검색 등 미구현 기능은 명시적으로 차단한다. **실행 컨테이너에 PDAL은 미설치**이며 실제 엔진 성공 검증은 미완료다.

### 검증 범위

- 관련 단위/그래프/스트림/공간/장소/RAG/UI API 회귀 **257 passed**. 이후 LiDAR DB 저장 수정에 대해 파일 헤더→실제 SQLite 저장→동일 경로 재등록 ID 유지와 실패 경로 **12 passed**를 별도 확인했다(11개 중복 실행, 총 고유 테스트 258개). 전체 저장소 테스트를 통과했다고 주장하지 않는다.
- `python scripts/check_navigation_runtime.py`: **7/7 통과**. 부산/인천 bbox와 부산 지도+명시 인천항은 실제 통항자료가 있는 `PARTIAL`; 위치 없음/먼 좌표/없는 항만은 `NEEDS_CLARIFICATION`; `조석예보란`은 `COMPLETED/DEFINITION`이다. 의도·최종 상태·항만 ID·통항자료·미평가 계약을 함께 검사한다.
- 실제 항만 source ID: 부산 지도 599613, 인천 지도 623953, 명시 인천항 집계 대표 548868. 고정 입력 ID가 아니라 해당 실행에서 조회한 결과다.
- `npm run build`, Compose `config --quiet`, `git diff --check` 통과. 최신 번들은 실제 HTTP로 확인했다.
- Browser 연결 목록이 비어 있어 실제 화면 렌더링·클릭·지도 조작은 미검증이다. HTTP/API 검증과 구분한다.
- 기존 훈련 데이터 확장 프레임워크는 유지했다. 웹·DB 검증 당시 P1은 dry-run이었고 이후 위 기록의 오프라인 후보 점수 결합·잠정 calibration 실험을 수행했다. 독립 human gold 평가·운영 승격·QLoRA는 미수행이다.
- 기존 사용자 변경 및 런타임 기록 `data/feedback/query_quality_issues.jsonl`, ignored scratch/outputs 로그는 소스 커밋에서 제외한다.

## P0 미비점 — 다음 접속에서 먼저 처리

1. **시공간 입력과 실행 범위의 잔여 계약**
   - 항만 대표점 조회 비용과 전체 원천 장애 전파는 이번 수정으로 개선했다. 실제 항만 면 union은 유지하며 병행 부하에서의 시간 제한·자원 격리는 아직 검증이 필요하다. 필수 분석 결과 없이 문서 검색만으로 COMPLETED 처리되는 잔여 경로, 특히 portrayal·지도 선택 객체·복합 요구를 작업별 출력 계약으로 검증한다.
   - 파일럿 API에서 C02/C03/E01/E03/E04는 `GAZETTEER_UNAVAILABLE`. 위치 문맥 없는 E04는 누락 위치 clarification과 원천 장애를 구분해야 한다. E06 `내일 인천항 만조 시각을 알려줘`는 `COMPLETED`와 `error_code=BLOCKED_DATA`가 함께 관측돼 상태 정합성을 재검증해야 한다. E07 관측 timeout은 작업 자체 실패와 구분한다. 재현 질의·관측은 공통 검토 문서와 qwen-pilot-v1 원본에 보존했다.
   - 최근 N개월과 source별 월 coverage 계약을 수정하고 부정 사례를 추가했다. 일 단위·지원하지 않는 명시 날짜 표현은 월 자료로 실행한 척하지 않고 clarification한다. 정확한 일 단위 집계와 다양한 명시 날짜 구간의 지원은 남은 작업이다.
   - 항만 입구/출구는 항만 전체 geometry로 치환하지 않고 clarification한다. 사용자가 확인한 세부 위치를 재제출하는 UI 흐름과 다중 항만·광역 viewport를 실제 브라우저에서 확인해야 한다.
   - 분류기 단위 테스트의 사전 fixture 통과를 실제 모든 용어의 정의 근거 확보로 간주하지 않는다. 등록되지 않은 복합 용어와 다중 의도를 추가 검증한다.

2. **위험 분석 근거 확장**
   - 사고이력, 수심/UKC, 기상·파고·조류를 동일 시공간으로 결합해야 한다. 현재 통항+고시 결과는 `PARTIAL`이며 종합 위험점수·사고확률을 산정하지 않는다.
   - 실시간 AIS provider 미설정 시 503 계약을 유지한다. 2023년 등 과거 집계가 실시간 관측을 대신하지 않는다.

3. **LiDAR와 S-111 실제 엔진 완성**
   - PDAL 설치·고정 버전·실제 LAS/LAZ 성공 실행과 출력 품질 검증이 필요하다. 분류/DEM/정합/변화탐지는 구현 전 성공을 반환하지 않는다.
   - S-111 실제 원천·관측 인덱스·검색 근거 계약을 연결해야 한다.
   - LiDAR 원본이 변경된 동일 경로의 재등록 시 메타데이터 갱신/버전 정책, 처리 산출물의 웹 제공과 영속 작업 상태를 보강한다.

4. **구조·운영 검증**
   - graph.py의 남은 중복 helper와 다른 legacy 분석 경로를 순차 감사한다. 이번 수정 범위를 전체 저장소의 모든 stub 구현 완료로 간주하지 않는다.
   - Browser 연결 후 지도/폼의 실제 상호작용 검증. 서비스 재기동 직후에는 준비 완료를 기다린 뒤 smoke를 실행한다.

## P1 Ollama 의도 보조와 QLoRA 보강

### 현재 확인된 한계

- 운영 `query_candidate_broker`는 Ollama 필요 여부만 계산하고 실제 호출·채택을 수행하지 않는다. 별도 `scripts/run_intent_shadow.py`에서는 실제 Ollama 재평가를 구현·실험했다.
- 현재 모드는 `dry_run_no_execution_change`여서 Ollama 판단이 실행 경로를 바꾸지 않는다.
- Ollama semantic prior는 장소 유형 후보에 치우쳐 있고, route vector 초기화도 비활성화돼 있다.
- 기존 LLM fallback은 위치·거리·대상 슬롯 추출 중심이며 복합 분석과 필요 근거를 판단하지 않는다.

### 1단계: 기반 Ollama 보완

1. Pydantic `IntentAmbiguityJudgement` 계약을 만든다. 출력은 후보 의도, 선택 의도, 분석 유형, 문맥 참조, 필요 근거, 누락 슬롯, reason code, confidence로 제한한다.
2. 상위 route 점수 차이가 작거나, 지시어가 있거나, 정의·실행 표현이 섞이거나, 복수 근거 결합이 필요하거나, 규칙과 registry/KG가 충돌할 때만 호출한다.
3. trace에 `needed`, `called`, `used`, `accepted`, `rejected_reason`, `latency_ms`, `model_version`, `prompt_version`을 기록한다.
4. Ollama 출력은 후보일 뿐이며 registry ID, capability, 필수 슬롯 검증 후에만 최종 경로로 승격한다.
5. 타임아웃·JSON 오류·검증 실패 시 결정론 경로 또는 clarification으로 복귀한다.
6. 먼저 shadow mode로 gold-label과 비교하고 기준 통과 후 실행 경로에 반영한다.

### Shadow-mode 후보 점수 결합 실험

Ollama에는 자유 의도 생성을 맡기지 않고 규칙·슬롯·registry가 생성한 동일 후보 2~4개를 전달한다. 각 후보의 의도·문맥 적합도, 필요 근거, 누락 슬롯, reason code를 구조화해 반환받는다.

```text
combined_score =
    w_rule      * deterministic_route_score
  + w_ollama   * calibrated_ollama_score
  + w_registry * registry_readiness
  + w_context  * context_completeness
```

- 초기에는 `w_ollama`를 낮게 제한하고 어떤 가중치도 고정된 정답으로 간주하지 않는다.
- Ollama 점수는 validation set에서 calibration한 뒤 규칙 점수와 비교한다.
- 실제 실행은 기존 안전 경로를 유지하고 shadow 결과만 trace와 평가 저장소에 기록한다.
- 규칙·Ollama·혼합 순위, 최종 실행 순위, disagreement type을 보존한다.
- 필수 슬롯·권위 근거가 없거나 점수원이 크게 충돌하면 실행에 반영하지 않는다.
- 규칙 단독, Ollama 단독, 단순 가중합, calibration 결합, registry/context gate 결합을 비교한다.
- 오류는 정의↔실행, 검색↔분석, 지시어 해소, 복합 근거 선택, 불필요 clarification, 위험한 과잉 실행으로 분류한다.

### 연구 가설과 논문화 조건

연구 가설은 "도메인 규칙, authoritative registry readiness, 공간·대화 문맥, 로컬 LLM 후보 재평가를 결합하면 단일 규칙 또는 단일 LLM보다 해양 GeoLLM의 모호·복합 의도 라우팅을 더 안전하고 정확하게 수행할 수 있다"이다.

논문 기여로 성립하려면 다음이 필요하다.

- 재현 가능한 marine geospatial ambiguity benchmark와 annotation guideline
- 규칙, embedding router, Ollama, 결합 방식의 공정한 baseline 비교
- 각 점수원과 gate를 제거하는 ablation study
- calibration error, selective prediction, clarification 품질, 심각 오류율 평가
- 미관측 항만·용어에 대한 domain generalization 평가
- latency, 로컬 배포 비용, privacy, failure-safe 동작 분석
- QLoRA 전후 비교와 사실 권위 분리 검증
- seed, prompt, model, registry snapshot, lineage를 포함한 재현성 패키지

논문 작업명은 `Authority-Grounded Hybrid Intent Routing for Maritime GeoLLM`으로 두며, 실제 제목과 기여 주장은 benchmark 결과 후 확정한다.

### 2단계: 평가 데이터 축적

- 정의/실행 경계, 지시어와 대화 문맥, 복합 분석·근거 선택, 근거 부족, 유사 용어·부정·다중 의도를 hard case로 확대한다.
- 규칙 결과, Ollama 결과, 최종 채택 결과, 사용자 피드백을 함께 저장한다.
- 학습/검증/holdout을 lineage로 분리하고 합성 데이터 near-duplicate 오염을 차단한다.

### 3단계: QLoRA 적용 조건

QLoRA는 즉시 적용하지 않고 다음 조건을 모두 만족할 때 진행한다.

- prompt와 few-shot 보완 후에도 반복 오류가 남는다.
- 사람이 검수한 충분한 gold-label과 독립 holdout이 확보된다.
- 오류가 지식 부족이 아니라 의도·슬롯·근거 선택 패턴의 일관된 실패다.
- 기반 모델·라이선스·GPU·양자화·adapter 배포 및 rollback 절차가 확정된다.

학습 목표는 자유 답변이 아니라 intent/analysis type, 문맥 참조, 슬롯, EvidenceBundle 종류, clarification 판정으로 제한한다. 법령 내용, 좌표, 실제 통항량은 adapter가 생성하지 않고 registry·PostGIS·도구 결과로만 확정한다.

### QLoRA 평가·승격 기준

- 규칙 단독, 기반 Ollama, prompt 개선 Ollama, QLoRA adapter를 동일 holdout에서 비교한다.
- intent macro-F1, slot exact match/F1, evidence-selection F1, clarification precision/recall, schema validity, latency, fallback rate를 측정한다.
- 정의형→실행형, 분석형→문서검색형 같은 중대 오류를 별도 집계한다.
- 전체 점수뿐 아니라 중대 오류 감소와 미관측 도메인 일반화를 확인한다.
- adapter의 base model, dataset snapshot, prompt/schema version, 평가 보고서를 registry에 등록하고 즉시 rollback 가능하게 한다.

## 다음 실행 순서

**최신 사용자 지정 우선순위:** [상세 계획](korean_intent_slot_shadow_plan.md)의 S0–S4 구현·검증 현황은 문서 상단과 [구현 보고서](korean_pipeline_implementation_20260926.md)를 따른다. 남은 실제 작업별 산출물과 shadow 원문/자원 문제를 보완하고 smoke를 통과한 뒤 전체 비교를 확대한다. S5 독립 평가 후 조건부 9B/자원 격리, S7 QLoRA 판단으로 이어간다. 아래 기존 순서는 운영 점검 및 잔여 P0 목록으로 유지한다.

사용자 지정 P1 후속: AI 사후 검토를 사람이 확인해 **필수 작업·허용 capability 조합·슬롯·근거·clarification** 단위의 독립 평가셋을 만든다. route 이름을 정답으로 고정하지 않는다. 후보 설명 누락·공유 기능을 정비하고 고정한 prompt/model로 전체 calibration/evaluation을 재실험한다. 지연·실패 격리 확인 전 상시 shadow나 실행 권한을 승격하지 않는다. 별도 우선순위가 없으면 아래 P0 순서를 따른다.

1. 웹 준비 후 `python scripts/check_web_db_connection.py`와 `python scripts/check_navigation_runtime.py` 실행.
2. 새 DB에는 `docker exec geollm_backend python -m scripts.initialize_lidar_registry` 적용. S-101 projection에는 `scripts/sql/20260925_navigation_port_index.sql`을 S101 DB에 적용.
3. P0-1의 복합 요구·portrayal·선택 객체 출력 계약과 shadow/API 자원 격리를 우선 검증한다. 항만 세부위치 확인 흐름과 미지원 날짜 표현을 보강하고 관련 단위 테스트+실제 API 부정 사례를 검증한다.
4. 사고·수심·기상 근거 결합 및 LiDAR 실제 엔진을 각각 원천·산출물 검증과 함께 확장.
5. Browser 연결 후 화면·지도 조작 검증.
6. 구현된 오프라인 shadow를 근거·복수 기능 조합 기준의 독립 human gold/calibration 평가로 확장한다. v2 전체 평가와 상시 관측 연동은 미완료다. 승격 조건 충족 전 실행 결정권을 주지 않는다.
7. prompt 보완 후에도 반복 오류가 남고 holdout·rollback 조건이 충족될 때만 QLoRA 실험.

## 검증 시 주의사항

- 2023년 통항자료를 현재 실시간 위험도라고 표현하지 않는다.
- `estimated_accuracy`는 측정 전 null이다. registry exact match를 답변 정확도 100%라고 표현하지 않는다.
- 고시 polygon이 `pending_geometry_ingest`이면 적용 공간을 확정했다고 표현하지 않는다.
- 지도 문맥과 명시 항만명이 모두 없으면 특정 항만을 임의 선택하지 않는다.

## 2026-11-03 대시보드 Antigravity 병행 수정 조정

- 사용자 제공 review_A~D 판독 완료. 네 문서는 읽기 전용 판독이며 수정 파일/완료 선언은 아님. [공동 검증 인계](dashboard_joint_verification_20261103.md)에 Codex 수정 범위와 19질의 재검증 조건 기록.
- 추가 소스 편집/운영 receipt 게시/backend 재시작 보류. 기존 10개 소스 사본+SHA는 outputs/api_probe_20261102_v1/codex_coordination_20261103. Antigravity 변경을 reset/덮어쓰기하지 않음.
- 입구 위치 슬롯/UI 및 XLSX 근거 품질 수정은 최종 통합 API 검증 전. 기존 163/50 tests는 중복 및 후속 수정이 있어 합산/최종 완료 주장 금지. XLSX 품질35개 임시 게시 제외 검증만 완료, 운영 current 변경 없음(이번 조정 단계).
- 다음: 파일별 수정 범위 조정→안정된 소스 영향 회귀→한 번 재시작→별도 19질의 raw 보존 및 정상/부정 API/UI 검증. 연구/GOLD/홀드아웃/새 모델비교와 분리.
