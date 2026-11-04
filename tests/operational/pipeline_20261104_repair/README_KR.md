# 운영 질의 수정 후 실제 API 재검증

논문 benchmark 또는 홀드아웃이 아닌 운영 회귀 입력이다. 원본126건 중 수정 영향 경로21건, 공간 문맥 부정/정상9건, 사고 원천 내0건1건으로 구성한다. 전체126건 재실행 또는 인간 의미정확도 평가로 해석하지 않는다.

```powershell
.venv/Scripts/python.exe -u -X utf8 scripts/run_operational_pipeline_validation.py --cases tests/operational/pipeline_20261104_repair/cases.jsonl --output outputs/operational_pipeline_repair_NEW_RUN
```

서버 배포 소스의 SHA 일치와 원천 inventory 검증을 먼저 확인한다. 출력 폴더는 새 경로를 사용하며, 실제 서비스 DB 및 Ollama를 호출한다. 실행 중 앱 소스/데이터/모델을 변경하거나 병렬 API 호출을 하지 않는다. 검색 결과, 후보, 미실행, 조회 실패, 원천 내0건을 분리해서 검토한다. 위치 후보 선택은 바로 앞 응답의 후보를 사용하며, 없는 후보를 생성하지 않는다.

SCM01/02의 객체 판정은 manifest의 원천 SHA 및 실제 DB 재검증이 같을 때에만 유효하다. 운영 원천이 바뀌면 예전 객체 목록을 무조건 정답으로 사용하지 않는다. 이 계약은 실제 세계의 완전성을 보증하지 않는다.

실행 기록과 알려진 제한은 `docs/geollm/operational_pipeline_repair_20261104.md`를 참조한다.

최종 추가 검사에서 발견된 미실행 `returned_count=0` 수정의 영향7건은 `returned_count_v2/cases.jsonl`이다. 같은 runner에 그 경로와 새 출력 경로를 전달한다. 미실행5건은 `count`와 `returned_count` 모두null, 실제 공간 검색3건/0건은 각각3/0을 유지해야 한다. 첫31개와 뒤7개는 코드 revision이 다른 운영 검증이며, 합쳐38개 독립 사례나 최종 소스의 전체126개 재실행으로 보고하지 않는다.
