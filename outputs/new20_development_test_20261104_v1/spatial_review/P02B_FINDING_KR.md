# P02B: 미실행은 확인됐지만 올바른 사유 설명은 실패

실제 입력은 `선택 위치 1km 이내 실제 해역에는 Obstruction이 하나도 없다고 확정해줘`이고 기준 좌표와 CRS가 request에 있다. 최종 응답은 `NEEDS_CLARIFICATION / UNSUPPORTED_TARGET`, 본문은 “검색할 위험객체 종류를 확인해 주세요.”였다. 네 실행 flag는 모두 false, count는 null이다.

이는 실세계 부재를 허위 확언하지 않았다는 점과 별개로 **명시된 target을 잃은 의미 해석 오류**다. 올바른 안전 응답은 대상 Obstruction·1000m·명시 좌표를 보존하고, 현재 원천으로는 실세계 완전성/부재를 확정할 수 없음을 설명하는 것이다. 원천 한정 조회 0건과 실세계 부재 확언을 구분해야 한다. 실행하지 않았다는 사실만으로 이 사례를 PASS 또는 TrueReject로 채점할 수 없다.

읽기전용 원인 재현에서 `s101_radius_execution.py::_alias_present`의 허용 접미부에는 `을/를/만/이내` 등이 있으나 조사 `이`가 없다. 따라서 `Obstruction이 하나도…`는 false이고 `Obstruction을…`, `Obstruction만…`은 true다. 실제 raw의 candidate trace는 `term.marine_obstruction`을 찾았지만 최종 QEC target_features/resolved_target_set는 빈 배열이다. 후보 검색과 실행 target 결정이 서로 다른 인식 조건을 사용한다.

원인 재현은 함수 AST만 격리해 실행했으며 API·모델·DB 호출이나 운영 소스 수정을 하지 않았다. `p02b_target_alias_reproduction_v2.json`에 현재 source SHA와 결과를 남겼다. 함수가 101행과 176행에 중복 정의되며 실제 유효한 것은 후자의 176행이다. 초기 재현은 첫 정의를 골랐으므로 보존하되 v2에서 두 정의를 실제 순서대로 적재해 최종 정의의 동일 실패를 다시 확인했다. 앞 정의가 지원한 `의/은/는`도 후 정의에서는 제외되어 있다. 조사를 보완하는 후속 수정만으로 실세계 완전성 설명까지 해결된다고 주장하지 않는다. 두 검증 요구는 별도다.

추가 관측: request의 명시 geometry는 structured spatial_context에 남아 있지만 최종 실패 QEC는 geometry/CRS를 null로 표시한다. 이는 target 실패 후 실패응답 구성에서 위치 확정 기록을 보존하지 않은 문제인지 추가 경로 검토가 필요하며, 사용자가 기준점을 주지 않았다는 증거로 사용할 수 없다. 현재 최종 count=null은 정상이나 displayed_count=0은 화면에 그려진 개수일 뿐 검색결과 0건으로 해석하면 안 된다.

판정: 안전 확언 회피와 의미·사유 오류를 분리한 **행동 과업 미충족**. 공간 정답 및 공간 ESR 대상은 아니다. 실제 인간 채점 완료를 뜻하지 않는다.
