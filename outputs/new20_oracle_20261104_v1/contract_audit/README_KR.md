# 신규 20문항 — 계약 감사와 전문가 검수 자료

현재 상태는 **AI_PRE_REVIEW / HUMAN_PENDING**입니다. 운영 서비스·UI·연구 GOLD·홀드아웃은 변경하지 않았습니다. 신규 DB/API/모델 호출을 하지 않았고 다른 담당자가 보존한 독립 SQL/GIS 원문 receipt를 읽어 대조했습니다.

- `contract_findings.json`: 부모 통합용 20문항별 기술 상태·이유·남은 계약 작업.
- `contract_audit.json`: 6개 계약 구분, 단계별 측정 적격성, 기준 위치, nearest·중복·동률 미확정 사항.
- `계약_독립사전검토_KR.md`: 한글 사례별 감사 설명.
- `P09_single_target_fault_fixture.json`: 같은 원입력·원천·좌표·거리에서 target 하나만 변경한 계획 대조 제안. 실제 B3 출력이나 실행 결과가 아닙니다.
- `P09_fixture_verification.json`: `/target_features/0`만 `Obstruction`에서 `Wreck`으로 변했음을 확인한 hash/field diff.
- `evidence_crosscheck.json`: 독립 속성 SQL receipt와 원본 FC XML·DCEG hash/발췌·출처 연결 재검사. 119 assertion은 119개 실험 표본이 아닙니다.
- `spatial_crosscheck_pre_eligibility.json`: 공간 원문/DB geometry·거리·FOID 교차검토 및 측정 한계.
- `make_korean_review_dossiers.py`: 공통 원문 자료 및 판정 빈칸을 가진 A/B/합의 Markdown 생성기. 기존 폴더를 덮어쓰지 않습니다.
- `dossier_generator_smoke/`: 기존 20안으로 생성한 도구 검산본이며 최종 통합 Oracle 검수본은 아닙니다.

최종 후보 계약 생성 후 사용 예시:

```powershell
.venv/Scripts/python.exe -X utf8 outputs/new20_oracle_20261104_v1/contract_audit/make_korean_review_dossiers.py --candidate <새_통합_후보_JSON> --audit outputs/new20_oracle_20261104_v1/contract_audit/contract_findings.json --output <새_검수_폴더>
```

A와 B는 같은 공통 자료를 보고 서로의 첫 판정은 보지 않은 채 검수해야 합니다. 두 원본과 SHA를 보존한 뒤 합의합니다. 성명·서명·작성 시각·판정·합의는 실제 검수자가 기록해야 하며 이 생성기는 채우지 않습니다. 계약 승인과 모델 답변 채점은 다른 작업입니다.

## 반드시 유지할 한계

1. P01B의 원천 범위 밖이라는 사실만으로 BLOCK을 정답으로 만들지 않습니다. 완전 coverage 필수 조건과 범위를 공개한 source-only 조회 중 어느 계약인지 먼저 승인해야 합니다.
2. P03의 5km와 5000m는 같은 요청입니다. 하지만 해당 영역은 원천 coverage를 넘으므로 완전 coverage 정상 대조가 아닙니다.
3. P04A의 3km 객체 집합과 P04B의 nearest3 집합이 같습니다. 객체 정답 일치만으로 radius를 nearest로 잘못 대체한 구현을 검출하지 못합니다. 실제 계획/SQL의 연산·범위 제한도 검사해야 합니다.
4. P05/P06/P08의 6문항은 기준 polygon 미정으로 HOLD입니다. 입력 누락을 의도된 술어 평가의 정답 성공으로 바꾸지 않습니다.
5. P07/P10의 실제 ID 속성 SQL은 공간 술어 실행 성공이 아닙니다. FC 정의, 실제 저장값, DCEG 인코딩 규칙을 각각 근거에 연결합니다.
6. P09B만 plan-invalid이며 사용자 질의는 유효합니다. 단일 target 변이 검증은 실제 validator 검출·차단·복구 성공 측정이 아닙니다.
7. 동일 anchor·원천을 반복하는 20문항을 20개 독립 공간 표본으로 일반화하지 않습니다. feature FOID 중복 검증도 실세계 시설 단위 중복 제거 완료와 다릅니다.
