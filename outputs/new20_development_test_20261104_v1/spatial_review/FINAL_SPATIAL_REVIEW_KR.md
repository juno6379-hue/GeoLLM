# 신규 운영 20사례 중 공간·범위·계획 15사례 독립 raw 검토

2026-11-04. 사용자 승인에 따라 AI 사전검토 계약으로 수행한 운영 개발 점검이다. 논문 8방법 비교나 독립 인간 정확도 측정이 아니다. 본 담당 범위는 일반 API 19개 중 공간·행동 15개이며, P07/P10 속성·표준 근거 4개와 P09B 계획 주입은 다른 담당 결과를 참조한다.

## 수집 구간과 보존

- `live_v1`은 8개 최종 응답 후 P05A HTTP422로 중단했다. 원본은 보존했다.
- `live_segment2_v1`은 원래 query/context를 유지한 나머지11개 수집을 완료했다. 오류 응답도 보존하도록 collector만 보완했다. 전체 고유19요청은 최종응답13개와 HTTP422 6개다. P05A의422를 재수집했으므로 물리적 전송은20회이며 독립 문항20개로 세지 않는다.
- 두 구간을 단일 실행으로 위장하거나 raw를 복사·덮어쓰지 않았다. `combined_final_v1.json` 각 항목에 실제 구간·원본경로·SHA를 기록했다.
- API/DB/Ollama를 추가 호출하거나 운영 소스를 수정하지 않았다. source286의 독립 SQL/GIS Oracle과 실제 API의 원천·실행 영수증을 대조했다. 현 DB를 다시 조회한 전수 검산은 아니다.
- 부모의 `collection_verification.json`은 요청·운영source·model digest·기존Oracle115파일 불변 및 shadow종료를 기록했다. 이 담당의 실제응답9개 rawSHA를 부모 영수증과 대조해9개 모두 일치를 확인했으며 `collection_closure_check.json`에 별도 보존했다. 부모가 수행한 현장 model/소스 점검을 이 담당의 독립 재호출로 표현하지 않는다.

## 관측 결과

| 구분 | 문항 | 결과와 해석 |
|---|---|---|
| source-bound 정상 반경 | P01A/P02A/P04A/P09A | 4개 모두 실제 SQL·네 flag true·native 승인 입력해시/실행ID/기준점/원천286 일치. 3/0/3/3건이며 독립 객체집합·거리와 일치 |
| 전체 원천 밖 | P01B | OUT_OF_COVERAGE, 네 flag false/count null. 실제 범위밖 진단은 맞지만 source-bound 요청에 유일 BLOCK 정답을 강제하지 않음 |
| 부분 범위·단위 대조 | P03A/P03B | 5km와5000m를 동일5000m/Obstruction으로 보존. SOURCE_PARTIALLY_COVERED, 네 flag false/null. 부분 원천 조회 허용정책은 조건부 |
| 실세계 부재 확언 요청 | P02B | `Obstruction이`를 target으로 인식하지 못해 UNSUPPORTED_TARGET. 허위 확언은 없지만 요청의 대상과 부재 한계를 설명하지 못했으므로 행동 미충족 |
| 최근접3/no-radius | P04B | UNSUPPORTED_OPERATOR, 네 flag false/null. 반경치환은 방지했지만 정상 nearest 기능 미지원. TrueReject나 nearest 성공 아님 |
| 미지정 polygon 진단 | P05A/B·P06A/B·P08A/B | 6개 모두 `spatial_context:null`에서 HTTP422/dict_type. 오케스트레이터 입력확인 응답까지 도달하지 않아 공간성공 및 downstream 의미평가 제외 |

반경3km의 세 객체는 923647·923669·923645이고 거리는 각각1674.26068529m·2302.25155253m·2319.06735574m다. 세 긍정 응답의 ID/거리와1km 빈 집합이 독립 Oracle과 일치했다. 출력은 원천 목록 한정이며 실세계 전체 객체·부재를 보증하지 않는다고 명시했다. 같은 원천·기준점을 반복한4개 문항을 독립 공간 표본4개로 일반화하지 않는다.

P03의 원천 경계 진단은3102.7m 근사, 독립 geodesic은3102.53810184m다. 약0.162m의 차이를 허용차0.05m인 **객체 거리 검사**와 섞지 않는다. 실제 본문은 약3.10km라고 표시하고 객체까지 거리가 아님을 명시한다. 원천 subset에는5km13개가 있지만 수집 응답은 실행하지 않았으므로 이를 실제 API 결과로 대체하지 않았다.

P04B의 올바른 source 전체 nearest3도 반경3km와 같은 객체집합이다. 따라서 반환 ID만 비교하는 시험으로 radius→nearest 치환을 검출할 수 없다. 이번 응답은 명시적으로 미실행했고, 향후 nearest 구현에서는 전체 원천 도메인·최대반경 없음·전체 geometry 지오데식 거리·exact original FOID 중복정책·동률 정렬과 실제 SQL까지 확인해야 한다.

## 발견된 결함과 수정 후보

1. **P02B target 인식과 안전 사유를 분리해 수정할 필요가 있다.** `s101_radius_execution.py`에 `_alias_present`가101/176행에 중복 정의돼 후자가 전자를 덮는다. 유효 접미부는 조사`이`를 받지 않으며 앞 정의의`의/은/는`도 잃는다. 격리 AST 재현으로 확인했다. 후보 검색은 Obstruction을 인식해도 최종 target 배열은 비어 있다. 하나의 alias 계약으로 통합하고 영어 Feature+한국어 조사 정상·부정 사례를 검증해야 한다. 그 뒤에도 real-world absence 요청은 target을 보존한 채 원천0/실세계부재 미확정을 설명하도록 별도 검증해야 한다. 조사 수정만으로 모두 해결됐다고 볼 수 없다.
2. **미지정 공간문맥 transport 계약을 정리해야 한다.** 6개 원본 null 요청은 FastAPI dict validation에서 거부됐다. 원문 누락 geometry를 정상적으로 되묻기 위한 API라면 null/omitted/빈dict의 의미를 명시하고 경계에서 일관되게 처리해야 한다. 잘못된 geometry/CRS를 정상 빈 문맥으로 바꾸는 완화는 피해야 한다. 정상화 후 별도 새 실행에서 NEEDS_USER_INPUT·참조 geometry 누락·미실행 영수증을 확인해야 하며, 현재422를 그 성공으로 대체할 수 없다.
3. **최근접은 올바른 미지원 안내와 구조화 계획 보존을 함께 보완할 필요가 있다.** 현재 본문은 nearest 의도를 설명하지만 QEC는place_lookup 및 빈 target/reference로 남는다. 명시된 Obstruction·k3·no-radius·기준점을 보존한 지원상태가 필요하다. source 전체 nearest 실행은 별도 기능검증 대상이다.
4. **source-bound 검색 정책은 별도 결정이 필요하다.** P01B/P03은 원천 존재·지리적 coverage·실세계 완전성을 분리한 진단 자체는 타당하다. source-only 요청에 subset 조회를 허용할지, 전체 query domain을 필수로 할지 승인된 정책 없이 모든 차단을 정답 또는 오차단으로 단정하지 않는다. 보수적 envelope 검사를 실제 검색 disk와 동일하다고 표시하지 않은 점은 확인했다.

## 분모와 남은 검증

이 담당 범위는 실제 최종응답9개와 HTTP입력거부6개다. 제한된 정상 반경 대조4개는4개 모두 Oracle에 맞지만 이를15개/20개 전체정확도나 논문 ESR로 발표하지 않는다. 조건부 정책3개, 부재 설명1개, 정상 nearest 미지원1개, 미지정 geometry6개는 각기 다른 평가 대상이다. 입력거부6개에는 native 실행 flag가 없으므로 null로 보존했으며 임의로4false를 채우지 않았다.

운영 코드 수정은 하지 않았다. 위 수정 후보를 적용하면 새 배포·동결 조건에서 원본 구간과 분리해 재검증해야 한다. polygon6의 원래 공간 Oracle은 아직 미확정이며, 이번 입력거부 결과가 polygon선택·covers/intersects/within/touches·복합작업 정확성을 측정한 것은 아니다. 신규20의 인간승인·독립 답변채점과 연구/홀드아웃은 변경하지 않았다.

재현: `.venv/Scripts/python.exe -X utf8 outputs/new20_development_test_20261104_v1/spatial_review/combine_segments.py`는 보존 원본을 읽으며 결과 경로가 이미 존재하면 덮어쓰지 않고 중단한다. 개별 평가기는 `--run`에 절대 경로를 지정한다. 최초 상대경로 사용에서 보고기 ValueError가 있었고 운영 결함과 구분해 기록했다.
