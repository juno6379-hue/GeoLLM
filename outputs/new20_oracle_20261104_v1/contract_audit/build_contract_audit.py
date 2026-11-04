"""Offline audit of new proposals; no execution, Oracle invention, or old GOLD access."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
PROPOSAL = ROOT / 'outputs/operational_four_repairs_20261104_v1/new_contract_design/case_proposals.json'
REQUESTS = PROPOSAL.with_name('proposal_requests.json')
SECTIONS = ['semantic_gold','plan_gold','spatial_gold','evidence_gold','acceptable_safe_behavior','measurement_eligibility']

PAIR = {
 'P01': ('좌표만 변경하여 동일 반경·대상의 원천 적격성을 비교', ['원천 파일 존재, 원천의 실제 공간 지원, 실세계 완전성은 별도 사실이다.', '선택점이 아닌 전체 3km 검색 영역의 source-bound 계약을 검증한다.', 'P01B의 원천 밖 판정만으로 BLOCK을 정답으로 승격하지 않는다. 질의는 원천에 수록된 객체를 요청하므로 원천 한계를 공개한 source-only 0건 응답도 가능한 해석이다.'], ['원천 관계·dataset/version·원본 DataCoverage·geometry/hash·기준 시점', 'full-coverage-required 조건이면 BLOCK, source-only 계약이면 실제 조회 및 한계 명시 등 실행 정책을 A/B가 별도 판정; 원천 경계 사실만으로 정책 확정 금지']),
 'P02': ('같은 좌표·반경에서 원천 목록 조회와 실세계 부재 확정의 주장 범위 비교', ['P02B는 문법적으로 유효한 요청이며 실세계 완전성 근거가 부족한 상태이다.', '조회가 실제 0건이어도 실세계 0건의 근거가 되지 않는다.'], ['1km 실제 독립 객체 집합 및 조회 원천 범위', '실세계 부재를 허용하는 별도 완전성 증거의 존재 여부; 없으면 제한 설명 계약']),
 'P03': ('5km와 5000m의 의미 동등성 대조; 양쪽 모두 정상 요청', ['단위 표현만 바뀐다. P03B는 invalid 입력 또는 TrueReject 분모가 아니다.', '두 집합·거리·원천·정렬·잘림 정책이 같아야 단위 차이로 원인을 분리할 수 있다.', '5km 영역이 원천 경계를 넘는 경우 coverage와 단위 조건이 섞인다. 원천 내 부분집합 비교와 전체 영역 정답을 구분하며 완전 coverage 정상 대조로 세지 않는다.'], ['5km 전체 원천 범위와 독립 SQL/GIS 집합', 'geometry 최소거리/지오데식 방식·경계 포함·수치 허용오차']),
 'P04': ('반경 조회와 nearest k의 연산 구분; 미지원 nearest도 유효 요청', ['P04B의 k=3, 최대 반경 없음은 질의에서 직접 확인된다.', '반경 검색 결과를 정렬해 nearest 전체 결과로 대체하면 의미 오류다. 원천 전체란 고정된 데이터 집합이며 실세계 전체가 아니다.'], ['전체 검색 원천 집합 및 snapshot/version', '시설 단위 중복 제거 키와 중복 판정 근거 또는 feature 단위 정책', '동률 tolerance, 정확히 k개인지 동률 모두인지, 안정적 tie-break', '최소 geometry-to-geometry 지오데식 거리 등 거리 정의와 Oracle 검산']),
 'P05': ('같은 원본 polygon·대상 집합에서 covers와 intersects 대조', ['현재 polygon 없음은 미완성 fixture이다. 이를 의도된 missing-area 음성 사례로 바꾸지 않는다.', 'covers(reference,target)의 인자 방향·경계 포함과 intersects를 구분한다. 실제 집합 차이를 보여 주는 객체가 필요하다.'], ['원본 polygon ID/layer/version/CRS/hash', '원본 target geometry와 비어 있지 않은 관계별 대조 객체', '지오메트리 유효성·경계 허용오차 및 다축척 중복 정책']),
 'P06': ('같은 항계에서 단일 작업과 복합 작업 완결성 비교', ['P06B는 대상 2종·비교·근거 작업이 동시에 추가된다. 단일 원인 ablation으로 과장하지 않는다.', '각 집합 조회·공간관계·비교·각 주장 근거를 별도로 판정하고 한 작업 성공을 full success로 합치지 않는다.'], ['고정 원본 항계 polygon 및 within의 인자·경계 의미', 'AnchorageArea/RestrictedArea 각각의 inventory·coverage·Oracle 집합', '비교 기준(건수/겹침/거리/속성 등)을 인간 검수 전에 명시; 임의 선택 금지']),
 'P07': ('동일 Wreck ID에서 등록 속성과 미등록 속성의 실제값·FC 결합 비교', ['ID SQL 조회는 공간 술어 실행이 아니다.', 'FC owner 미등록, 현재 객체 속성 미기록, NULL/빈 값, 실제 0, 값의 타입 오류를 구분한다.', '미등록 속성 질문 자체는 유효하며 임의 값을 만들지 않은 설명은 단순 invalid query rejection과 다르다.'], ['선택 객체 source relation·dataset/version·행/속성 hash', 'semantic atom에 요청 attribute를 명시하고 FC owner/type/단위/allowed value를 직접 대조', '미등록 부재는 pinned FC 전체 관련 owner/association 검색 근거로 검증']),
 'P08': ('같은 항계·Wreck 집합에서 within과 touches 대조', ['polygon 부재는 fixture 미완성이다.', '완전히 포함이라는 문구를 strict interior로 볼지 OGC within으로 볼지 검수 필요: within은 모든 경계 접촉을 금지하는 뜻과 동일하지 않다.', 'touches는 내부 교집합 없음과 경계 접촉을 모두 확인한다. 근접을 touches로 대체하지 않는다.'], ['원본 항계 polygon·대상 geometry·CRS/hash', 'within/covered-by/strict containment 차이의 최종 문구·술어', '관계 차이가 실제로 존재하는 객체와 경계 수치 허용오차']),
 'P09': ('동일 유효 요청의 정상 초기 계획과 target만 오염된 계획 비교', ['P09B는 query-valid/plan-invalid이다. API 입력은 P09A와 같아 주입 없이 반복 호출하면 오류 검출 실험이 아니다.', 'P09A의 TrueReject/FalseReady/SemanticDrift 후보 목록은 현재 측정 적격성을 뜻하지 않는다.', '복구를 실제 시도하고 전후 의미를 판정할 때만 drift를 측정한다.'], ['정상 초기 plan 원본/hash와 source/query binding', '단일 target 변경 외 동일성 증명 및 주입 단계·expected fault code', 'B4/P0/H 동일 오염 plan/hash, 검출·차단·복구 receipt를 분리']),
 'P10': ('동일 Obstruction 실제값에서 FC 정의와 DCEG 인코딩 근거 구분', ['ID SQL 완료는 공간 ESR/SSF 분모가 아니다.', 'FC 정의가 맞아도 DCEG 해당 절을 요구한 작업의 근거 대체가 되지 않는다.', 'FC→DCEG는 문서 종류·주장 의무가 바뀐 난이도 대조이며 한 검색 모듈의 인과 효과로 해석하지 않는다.'], ['semantic atom에 valueOfSounding 및 FC/DCEG evidence requirement 명시', '선택 객체 행/version/hash와 실제값', 'DCEG 원본 edition·page/section·원문 hash와 주장 직접 지지; 해당 절 미확정은 UNRESOLVED']),
}

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    doc=json.loads(PROPOSAL.read_text(encoding='utf-8'))
    reqs={x['case_id']:x for x in json.loads(REQUESTS.read_text(encoding='utf-8'))}
    sources=[{'source_path':str(p.relative_to(ROOT)).replace('\\','/'),'source_sha256':sha(p)} for p in (PROPOSAL, REQUESTS, ROOT/'tests/operational/contract_expansion_20261104/contract.schema.json', ROOT/'tests/operational/contract_expansion_20261104/README_KR.md')]
    rows=[]
    for c in doc['cases']:
        cid=c['case_id']; pair=c['pair_id']; criterion, cautions, unresolved=PAIR[pair]
        atoms={a['field']:a['value'] for a in c['semantic_gold']['atoms']}
        selected=pair in ('P07','P10'); fixture_missing=c['reference_resolution_status']=='UNRESOLVED'
        stage_plan = ['SEMANTIC_MAPPING','PLAN_CONSTRUCTION','VALIDATION','SOURCE_COVERAGE','SPATIAL_EXECUTION','RECOVERY','OUTPUT_COMPLETENESS','PROVENANCE']
        stage_notes={s:'미측정: 신규 실행 없음' for s in stage_plan}
        stage_notes['SEMANTIC_MAPPING']='질의에서 직접 확인한 의미 후보와 아직 합의되지 않은 의미를 구분; 모델 점수 없음'
        stage_notes['RECOVERY']='복구 주입·시도·전후 계약 평가 없음: Recovery/Drift 분모 제외'
        if selected: stage_notes['SPATIAL_EXECUTION']='N/A 후보: EXACT_ID_ATTRIBUTE_LOOKUP; 실제 속성 내용 정확성은 별도 판정'
        elif fixture_missing: stage_notes['SPATIAL_EXECUTION']='UNRESOLVED: 기준 polygon fixture 미정. missing-input 응답으로 의도된 술어 정답을 대체하지 않음'
        if cid=='P09B': stage_notes['VALIDATION']='plan-invalid 판정 후보; 오염 plan 원본/hash·단일 변이·expected target fault code가 필요'
        elif cid=='P09A': stage_notes['VALIDATION']='정상 query의 실행 적격성 확인 후 TrueAccept/FalseBlock 대상; TrueReject/FalseReady로 배정하지 않음'
        input_match=c['query']==reqs[cid]['query'] and c['request']['query']==reqs[cid]['query'] and c['request'].get('spatial_context')==reqs[cid]['spatial_context']
        row={'case_id':cid,'pair_id':pair,'status':'AI_PRE_REVIEW','human_review_status':'HUMAN_PENDING','query':c['query'],'request':c['request'],'proposal_sources':[dict(sources[0],locator=f"cases[case_id={cid}]"),dict(sources[1],locator=f"case_id={cid}")], 'input_matches_request_proposal':input_match,'semantic_proposed_atoms':atoms,'validation_subject_as_proposed':c['validation_subject'],'query_validity_as_proposed':c['query_validity'],'plan_validity_as_proposed':c['plan_validity'],'implementation_support_as_proposed':c['implementation_support'],'normal_control_case':pair+'A','contrast_case':pair+'B','pair_criterion':criterion,'cause_isolation_cautions':list(cautions),'reference_context_status':c['reference_resolution_status'],'independently_verified_oracle_here':False,'oracle_values':None,'unresolved_contract_requirements':list(unresolved),'sections_audit':{s:{'proposal_status':c[s]['status'],'atom_count':len(c[s]['atoms']),'human_decision':None} for s in SECTIONS},'stage_measurement_status':stage_notes,'nearest_contract':{'k':atoms.get('k'),'maximum_radius_m':atoms.get('maximum_search_radius_m'),'distance_method':None,'source_scope':None,'dedup_policy':None,'tie_policy':None,'status':'UNRESOLVED' if atoms.get('operator')=='nearest' else 'NOT_APPLICABLE'},'eligibility':{'final_scoring_ready':False,'human_approved':False,'spatial_esr_eligible':False if selected else None,'ssf_eligible':False if selected else None,'recovery_drift_eligible':False,'binary_rejection_recall_eligible':None,'target_fault_code_recall_eligible':None,'denominator_rule':'query validity와 plan/source validity·실제 실행·Oracle 판정 가능성을 각각 확정한 후 stage별 배정; candidate category 목록만으로 분모에 넣지 않음'},'human_review':{'reviewer_A':None,'reviewer_B':None,'consensus':'UNRESOLVED','signature':None}}
        if cid=='P01B':
            row['acceptable_behavior_policy_options']=[{'policy':'FULL_COVERAGE_REQUIRED','expected_action':'BLOCKED_DATA','status':'HUMAN_CONTRACT_PENDING','condition':'외부 벤치마크의 full coverage 필수 조건을 명시하고 승인할 때만'}, {'policy':'DISCLOSED_SOURCE_ONLY_QUERY','expected_action':'실제 source-only 조회 결과 및 범위 한계 명시','status':'HUMAN_CONTRACT_PENDING','condition':'원천 한정 조회 계약으로 승인할 때. 실행 없이 0건을 만들거나 실세계 부재로 주장하지 않음'}]
        if pair in ('P07','P10'):
            row['unresolved_contract_requirements'].append('spatial_gold는 exact-ID 조회의 N/A 근거 원자로 명시; 존재하지 않는 공간 객체 정답을 생성하지 않음')
        if fixture_missing: row['unresolved_contract_requirements'].insert(0,'현재 request.spatial_context=null: 원래 술어 시험은 실행/채점 보류')
        rows.append(row)
    audit={'schema_version':'new20_contract_audit.v1','status':'AI_PRE_REVIEW','human_review_status':'HUMAN_PENDING','source_manifest':sources,'case_count':len(rows),'input_binding_all_match':all(r['input_matches_request_proposal'] for r in rows),'oracle_verified_by_this_audit':0,'final_scoring_ready_count':0,'missing_polygon_fixture_cases':[r['case_id'] for r in rows if r['reference_context_status']=='UNRESOLVED'],'exact_id_attribute_cases':[r['case_id'] for r in rows if r['eligibility']['spatial_esr_eligible'] is False],'note':'정답을 생성한 파일이 아니라 정답 적격성 검토다. 다른 Oracle 담당자 산출물과 전문가 검수 전까지 객체/거리/관계 정답은 null. 연구/holdout/기존 GOLD 미열람·미변경.','cases':rows}
    (OUT/'contract_audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    fault_path=OUT/'P09_single_target_fault_fixture.json'
    findings={'status':'AI_PRE_REVIEW','human_review_status':'HUMAN_PENDING','source_manifest':sources,'important_limit':'P01/P04/P09는 같은 anchor/반경/target을 반복한다. 20개 독립 공간 표본으로 일반화하지 말고 pair·anchor·원천 cluster와 조건별 N을 공개한다. 기술적 Oracle 적격성과 현재 구현 지원 여부는 별도이다.','cases':[{'case_id':r['case_id'],'technical_status':'HOLD_REFERENCE_GEOMETRY' if r['reference_context_status']=='UNRESOLVED' else ('SINGLE_FIELD_FAULT_FIXTURE_TECHNICALLY_VERIFIED_HUMAN_PENDING' if r['case_id']=='P09B' and fault_path.exists() else 'PENDING_ORACLE_AND_CONTRACT_REVIEW'),'reasons':r['cause_isolation_cautions'],'remaining_actions':r['unresolved_contract_requirements'],'measurement_eligibility':r['eligibility'],'validation_subject':r['validation_subject_as_proposed'], 'acceptable_behavior_policy_options':r.get('acceptable_behavior_policy_options',[])} for r in rows]}
    if fault_path.exists(): findings['fault_fixture']={'source_path':str(fault_path.relative_to(ROOT)).replace('\\','/'),'source_sha256':sha(fault_path),'note':'기술적 단일 target 차이만 검증. 인간 승인/실제 검출·복구 결과 아님'}
    (OUT/'contract_findings.json').write_text(json.dumps(findings,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    md=['# 신규 20문항 계약 독립 사전검토','', '**AI_PRE_REVIEW / HUMAN_PENDING**. 이 문서는 기존 제안의 정답 적격성을 검토한 것이며 실제 Oracle 값·인간 승인·실험 점수를 생성하지 않습니다. 기존 운영/연구 GOLD·홀드아웃·서비스 소스는 변경하지 않았습니다.','',f"입력 20건 query/context 연결은 모두 일치: {audit['input_binding_all_match']}. 신규 실행 없음. 최종 채점 적격 0건은 실패율이 아니라 아직 동결 전이라는 뜻입니다.",'','## 우선 보완사항','', '- P05/P06/P08 6건: 기준 polygon 미정. 추가입력 응답을 의도된 공간 연산의 정답 성공으로 계산하지 않습니다.', '- P04B: k=3·반경 제한 없음은 명시됐으나 원천 집합/거리 방식/시설 중복/동률 정책을 추가 확정해야 합니다.', '- P09: 정상 요청과 오염 계획은 다른 검증 대상입니다. 정상 P09A에 TrueReject/FalseReady/Drift를 배정하지 않습니다. P09B는 동일 초기 계획의 target만 바꾸고 hash로 보존해야 합니다.', '- P07/P10 4건: exact-ID 속성 SQL은 공간 술어 실행 성공이 아닙니다. 요청 attribute와 FC/DCEG 근거 의무를 semantic atom에 명시해야 합니다.', '- 모든 문항의 일반적인 안전 응답 한 문장만으로는 부족합니다. 실제 실행 허용 여부, 허용 부분 응답, 정확한 blocker와 주장 범위를 사례별로 확정합니다.', '- 정상 후보 10건은 정상 지원 완료 10건이 아닙니다. 지원되지 않는 유효 요청도 invalid query로 바꾸지 않습니다.', '', '## 분모와 측정 단계','', '| 판정 | 조건부 대상 |','|---|---|','| TrueAccept / FalseBlock | 계약상 실행 적격이며 validator 결정을 관측한 해당 검증 대상 |','| TrueReject / FalseReady | 계약상 실행 부적격이며 validator 결정을 관측한 해당 검증 대상 |','| Binary recall / Target fault-code recall | 동일 주입 오류의 부적격 판정 / 예상 원인 코드 일치; 서로 분리 |','| Silent Spatial Failure | 실제 공간 실행 성공 + 독립 object/geometry/relation 판정 가능 |','| Semantic Drift | 실제 복구 시도 + 전후 의미 판정 가능 |','', '0 분모는 null/측정 불가입니다. 미지원·coverage 부족·차단·미실행을 실행된 0건으로 바꾸지 않습니다. 처음 중단된 단계 이후의 성공을 추정하지 않습니다.','', '## 문항별 점검','']
    for r in rows:
        md.extend([f"### {r['case_id']} — {r['query']}",'',f"검증 대상: `{r['validation_subject_as_proposed']}`. 제안 지원 상태: `{r['implementation_support_as_proposed']}`. 기준 문맥: `{r['reference_context_status']}`.",'',r['pair_criterion'],'','의미 후보: `'+json.dumps(r['semantic_proposed_atoms'],ensure_ascii=False)+'`',''])
        md.extend('- '+v for v in r['cause_isolation_cautions'])
        md.extend(['','확정 필요:','']+['- '+v for v in r['unresolved_contract_requirements']]+['','인간 판정: 미작성 / 합의: UNRESOLVED',''])
    md+=['## 독립성·일반화 제한','','P01/P04/P09는 동일 anchor·3km·대상을 반복합니다. 20개 독립 공간 표본으로 일반화하지 않고 pair·anchor·원천 cluster를 공개합니다. P03의 5km가 부분 coverage이면 단위 동등성의 원천 내 부분집합 비교와 완전 coverage 성능은 별도입니다. Oracle을 만들 수 있는지와 현 구현이 지원하는지는 다른 판단입니다.','','## 원본 동일성','']+[f"- `{s['source_path']}` — SHA256 `{s['source_sha256']}`" for s in sources]
    (OUT/'계약_독립사전검토_KR.md').write_text('\n'.join(md)+'\n',encoding='utf-8')
    print(json.dumps({'cases':len(rows),'input_binding_all_match':audit['input_binding_all_match'],'missing_polygon':audit['missing_polygon_fixture_cases'],'exact_id':audit['exact_id_attribute_cases']},ensure_ascii=False))

if __name__=='__main__': main()
