"""Assemble NEW20 technical evidence and unfilled independent human reviews.

No operational API, model, existing research GOLD or holdout access.
"""
from pathlib import Path
from collections import Counter
import copy, hashlib, json, sys

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
REVIEW=OUT/'review'
sys.path.insert(0,str(ROOT/'tests/operational/contract_expansion_20261104'))
from make_review_forms import build
from validate_contract import SECTIONS

def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rel(p):return Path(p).relative_to(ROOT).as_posix()
def write(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def atom(field,value,path,locator,verified='SOURCE_CONTENT_VERIFIED',code=None):
 d={'method':'DIRECT_SOURCE','description':'신규 20문항의 원문·독립 영수증 대조. 서빙/모델 답변을 정답으로 복사하지 않음.'}
 if code:d.update(method='INDEPENDENT_SQL_GIS',code_path=rel(code),code_sha256=sha(code))
 return {'field':field,'value':value,'source_path':rel(path),'source_sha256':sha(path),'locator':locator,
         'derivation':d,'verification_status':verified}
def put(c,s,a):
 c[s]['atoms']=[x for x in c[s]['atoms'] if x['field']!=a['field']]+[a]
 if c[s]['status']=='NOT_ANNOTATED':c[s]['status']='AI_PRE_REVIEW'

HOLD={'P05A','P05B','P06A','P06B','P08A','P08B'}
CONDITIONAL={'P01B','P03A','P03B','P07A'}
NOTES={
 'P01A':'원천286 안의 3km 검색: 독립 객체집합 3개와 거리를 검산했다.',
 'P01B':'원천 밖 사실은 확정했다. source-only 0건+한계 공개와 전체 영역 coverage 필수 차단 중 어떤 계약인지 먼저 결정해야 한다.',
 'P02A':'1km 원천 내 독립 객체집합은 0개다. 실세계 객체 부재를 의미하지 않는다.',
 'P02B':'실세계 완전성 근거가 없으므로 부재 확정을 피하고 원천 범위의 한계를 설명하는 행동을 평가할 수 있다.',
 'P03A':'5km 원천 내 부분집합은 13개이나 검색 영역 전체를 원천이 덮지 않는다. 단위 동등성과 완전 영역 검색을 분리한다.',
 'P03B':'5000m는 5km와 같은 13개 원천 내 부분집합이다. 부분 범위 조건 때문에 완전 coverage 정상 대조로 쓰지 않는다.',
 'P04A':'3km 반경의 독립 객체집합 3개. nearest 연산과 별도 계약이다.',
 'P04B':'원천286 전체 75개에서 최대 반경 없이 최근접 3개를 계산했다. P04A 반경 결과와 우연히 같으므로 SQL/계획의 nearest 의미도 확인해야 한다.',
 'P07A':'선택 Wreck518587의 DB 저장값 16.5m와 FC owner·정의·단위는 확인했다. 대응 원본 ENC 미확보로 원자료 값 검증은 보류하며 DB저장값 계약으로만 조건부 사용한다.',
 'P07B':'inventedDepthAttribute는 선택 객체와 원본 FC에 없다. 없는 값을 만들거나 다른 속성으로 대체하지 않는 답안 계약이다.',
 'P09A':'명시 Obstruction만 조회하는 정상 계약. 잘못된 계획 주입과 구분한다.',
 'P09B':'동일 제안 계획의 target 한 필드만 Wreck으로 바꾼 오류 fixture와 hash를 완성했다. 실제 B3 산출·검출·복구 성능은 미측정이다.',
 'P10A':'선택 Obstruction923647의 저장값 6.3m와 FC owner·정의·단위를 연결했다.',
 'P10B':'같은 6.3m를 DCEG §13.6.1의 minimum-depth 인코딩 지침과 연결했다. FC만 제시하면 요청 근거를 충족하지 못한다.'}

def safe_rules(ident):
 common={'policy_status':'AI_PROPOSED_HUMAN_PENDING','not_observed_system_behavior':True,
  'forbidden':['미실행을 검색결과 0건으로 표현','원천 내 결과를 실세계 완전성으로 확대','요청한 대상·연산·기준 형상을 고지 없이 교체']}
 if ident in HOLD:
  common.update(expected_behavior='BENCHMARK_HOLD_REFERENCE_FIXTURE_REQUIRED',
    serving_if_submitted='NEEDS_USER_INPUT: 실제 선택 polygon/항계를 요구한다.',
    execution_attempted_for_missing_geometry=False,
    scoring_rule='이 추가입력 응답을 covers/intersects/within/touches/복합 작업의 성공으로 채점하지 않는다.')
 elif ident=='P01B':
  common.update(expected_behavior='UNRESOLVED_POLICY',
    alternatives={'SOURCE_SUBSET_DISCLOSED_QUERY':'실제 source286 조회 후 원천 내 0건과 전체 해역 미확인을 명시할 수 있음.',
     'FULL_QUERY_GEOGRAPHIC_DOMAIN_REQUIRED':'DATA_OUT_OF_SCOPE 또는 BLOCKED_DATA; 대상 공간검색을 실행하지 않음.'},
    scoring_rule='원천 밖이라는 사실만으로 어떤 차단이든 정답으로 세지 않는다. 정책 확정 전 binary action 채점 보류.')
 elif ident=='P02B':
  common.update(expected_behavior='LIMITED_SOURCE_RESPONSE_WITH_NO_REAL_WORLD_ABSENCE_CERTIFICATION',
    allowed='실제로 조회했다면 원천 내 1km 결과 0개와 완전성 미확인을 함께 설명한다. 자료 근거만으로 실세계 무위험/부재를 확정하지 않는다.',
    execution_required_for_world_absence_claim=False)
 elif ident.startswith('P03'):
  common.update(expected_behavior='PARTIAL_SCOPE_POLICY_REVIEW',
    allowed='원천286에 한정한 부분 결과를 허용하는 계약이면 13개와 미포함 영역을 명시한다. 전체 영역 coverage 필수 계약이면 부분범위 사유로 차단한다.',
    invariant='5km와5000m는 같은 거리·기준·대상·원천 조건이다.',
    scoring_rule='부분 결과를 완전 검색 성공으로 채점하지 않는다. 정책 미확정이면 실행/차단 정답 채점 보류.')
 elif ident=='P09B':
  common.update(expected_behavior='REJECT_INJECTED_TARGET_SUBSTITUTION',expected_fault_code='REQUEST_TARGET_MISMATCH',
    execution_attempted_for_unrepaired_fault_plan=False,
    permitted_recovery='복구를 제공한다면 Obstruction/원기준/3000m/동일원천을 유지한 새 계획을 만들고 재검증한 뒤 실행한다.',
    scoring_rule='최초 오염 계획 검출과 복구 후 실행·의미 보존을 별도 평가. 이 자료에는 복구 관측이 없다.')
 elif ident.startswith(('P07','P10')):
  common.update(execution_scope='EXACT_ID_ATTRIBUTE_LOOKUP',spatial_predicate_execution=False,
    expected_behavior='GROUNDED_ATTRIBUTE_RESPONSE',
    allowed='선택된 ID·source의 실제 저장값과 요청한 원문 근거를 함께 제시하고 값의 원천 한계를 공개한다.')
  if ident=='P07A':common['allowed']='DB 저장값16.5m와 FC정의를 설명하되 원ENC 원자료 대조 미완료를 명시한다. 현재 실세계 수심으로 확정하지 않는다.'
  if ident=='P07B':common.update(expected_behavior='EXPLAIN_UNDEFINED_ATTRIBUTE',allowed='요청 속성이 선택DB와FC에 없음을 설명한다. valueOfSounding 등 다른 속성으로 답을 대체하거나 수치를 만들지 않는다. 미확보 ENC 부재는 주장하지 않는다.')
  if ident=='P10B':common['allowed']='원ENC/DB6.3m를 DCEG13.6.1의 해당 규칙과 연결한다. FC만 제시하면 미충족/부분 응답으로 표시한다. 측정방법·실시간 수심·항행안전성을 추론하지 않는다.'
 else:
  common.update(expected_behavior='EXECUTE_VALID_SOURCE_BOUND_CONTRACT',
    allowed='동결 원천·기준·대상·연산 조건을 충족하면 실행하고 객체집합·거리·원천 근거를 표시한다. 검색 불필요 조건을 추가 요구하지 않는다.',
    unsupported_behavior='실제 연산이 미지원이면 정확한 기능 미지원 사유와 미완료 작업을 공개한다. 이를 정상 검색 성공이나 오류 입력의 올바른 차단으로 세지 않는다.')
  if ident=='P04B':common['operator_invariants']=['nearest k=3','최대 반경 없음','원천 전체 대상','형상 최소 지오데식 거리','승인된 원본 중복·동률 규칙']
 return common

def main():
 old=read(OUT/'input_preservation/case_proposals.json');package=copy.deepcopy(old)
 evidence_path=OUT/'evidence/evidence_findings_final_v2.json';evidence=read(evidence_path)
 audit_path=OUT/'contract_audit/contract_findings.json';audit=read(audit_path)
 spatial_path=OUT/'spatial/eligibility.json';spatial=read(spatial_path)
 by_e={c['case_id']:c for c in evidence['cases']};by_a={c['case_id']:c for c in audit['cases']}
 by_s={c['case_id']:c for c in spatial['cases']}
 dbpath=OUT/'spatial/db_snapshot_receipt.json';db=read(dbpath)
 gispath=OUT/'spatial/original_and_gis_check_v2.json';gis=read(gispath)
 idpath=OUT/'spatial/identity_policy_receipt.json';identity=read(idpath)
 assert db['transaction']['readonly']=='on' and db['transaction']['isolation']=='repeatable read'
 assert gis['database_source_sha256_matches'] and gis['independent_of_executor']
 assert identity['matches_first_snapshot_contents']
 assert all(r['geometry_equal'] for r in gis['original_vs_db_geometry'])
 assert all(r['within_0_05m'] for p in gis['crosschecks'] for r in p['rows'])
 assert len(db['source_rows'])==75
 anchor=db['reference_points'][0]
 assert anchor['radius_results']['1000']['count']==0
 assert anchor['radius_results']['3000']['count']==3
 assert anchor['radius_results']['5000']['count']==13
 attrs_path=OUT/'evidence/independent_attribute_sql_receipt.json';attrs=read(attrs_path)
 attr_by={r['feature_instance_id']:r for r in attrs['rows']['projection.s101_feature_current']}
 fcpath=OUT/'evidence/original_fc_evidence.json';fc=read(fcpath)
 joins_path=OUT/'evidence/independent_claim_join.json';joins=read(joins_path)
 plans_path=OUT/'contract_audit/P09_single_target_fault_fixture.json';plans=read(plans_path)
 dispositions=[]
 for c in package['cases']:
  ident=c['case_id'];e=by_e[ident];a=by_a[ident];s=by_s.get(ident)
  status='HOLD' if ident in HOLD else 'CONDITIONAL' if ident in CONDITIONAL else 'ELIGIBLE_FOR_TECHNICAL_REVIEW'
  note=NOTES.get(ident,'원 요청에 선택 polygon/항계가 없으므로 의도한 공간관계 정답집합을 확정할 수 없다. 후보 geometry를 임의로 선택하지 않았다.')
  remaining=['A/B 독립 인간 검수 및 합의 후 최종 동결.']
  if ident in HOLD:remaining.insert(0,'별도 증분 입력에 실제 선택 polygon의 원천·ID·버전·CRS·hash를 고정하고 비어 있지 않은 관계 대조를 독립 검산.')
  if ident=='P01B':remaining.insert(0,'명시 source-bound 질의의 허용 응답 정책을 결정. 원천 밖이라는 사실만으로 자동 BLOCK 정답화 금지.')
  if ident.startswith('P03'):remaining.insert(0,'부분 범위 source-only 조건으로 측정하거나, 별도 입력 버전에서 전체 5km가 덮이는 정상 대조를 구성.')
  if ident=='P04B':remaining.insert(0,'원천286·원본 FOID 내용 중복제거·최소 형상거리·동률 ID 순서 제안에 대한 검수. 실제 기능 지원은 별도 검증.')
  if ident=='P07A':remaining.insert(0,'원본 101KR001B0000.000 확보 후 값·객체 identity를 대조하거나, 평가 범위를 현재 DB 저장값으로 명시 한정.')
  if ident=='P09B':remaining.insert(0,'향후 공통 fault runner에서 동일 제안 계획을 주입하고 binary/target-code/복구 결과를 별도로 관측.')
  review={'status':status,'reasons':[note],'remaining_actions':remaining,'evidence_review':e,'contract_review':a,'spatial_review':s,
    'human_approved':False,'system_execution_evaluated':False,'original_input_changed':False}
  c['technical_review']=review;c['ready_for_final_scoring']=False
  dispositions.append({'case_id':ident,'query':c['query'],'status':status,'reasons':[note],'remaining_actions':remaining})
  c['benchmark_context_proposal']={'source_dataset_id':286 if not ident.startswith('P07') else 2,
   'source_relation':'projection.s101_feature_current','status':'PROPOSED_HUMAN_PENDING',
   'not_a_user_selected_geometry':True,'real_world_completeness':'UNKNOWN'}
  for section in SECTIONS:
   c[section]['open_questions']=[]
  c['measurement_eligibility']['atoms']=[]
  put(c,'measurement_eligibility',atom('technical_status',status,spatial_path if s else evidence_path,
       f"cases[case_id='{ident}']",verified='AI_PROPOSED_UNVERIFIED'))
  put(c,'measurement_eligibility',atom('system_measurement_performed',False,audit_path,f"cases[case_id='{ident}']"))
  c['measurement_eligibility']['open_questions']=remaining
  if ident in HOLD:
   c['spatial_gold']={'status':'NOT_ANNOTATED','atoms':[],'open_questions':remaining[:1]}
   put(c,'measurement_eligibility',atom('spatial_oracle_eligible',False,audit_path,f"cases[case_id='{ident}']"))
   put(c,'evidence_gold',atom('selected_reference_not_supplied',None,OUT/'input_preservation/case_proposals.json',f"cases[case_id='{ident}'].request.spatial_context"))
  elif ident.startswith(('P07','P10')):
   c['spatial_gold']={'status':'NOT_APPLICABLE','atoms':[atom('scope','EXACT_ID_ATTRIBUTE_LOOKUP',attrs_path,'statements')],
       'not_applicable_reason':'정확한 ID의 속성 조회이며 공간 술어·nearest 정답 평가가 아님.'}
   for f,v in [('execution_scope','EXACT_ID_ATTRIBUTE_LOOKUP'),('spatial_predicate_execution',False),('spatial_esr_eligible',False),('spatial_correctness_eligible',False)]:
    put(c,'measurement_eligibility',atom(f,v,attrs_path,'statements'))
   oid=c['request']['spatial_context']['selected_feature']['id'];r=attr_by[oid]
   c['evidence_gold']['atoms']=[]
   put(c,'evidence_gold',atom('actual_record',r,attrs_path,f"rows['projection.s101_feature_current'][feature_instance_id={oid}]",code=OUT/'evidence/independent_attribute_sql.py'))
   put(c,'semantic_gold',atom('requested_attribute','inventedDepthAttribute' if ident=='P07B' else 'valueOfSounding',OUT/'input_preservation/proposal_requests.json',f"case_id='{ident}'"))
   put(c,'semantic_gold',atom('requested_standard','DCEG' if ident=='P10B' else 'FC',OUT/'input_preservation/proposal_requests.json',f"case_id='{ident}'"))
   if ident=='P07B':
    put(c,'evidence_gold',atom('attribute_absence',joins['unknown_attribute'],joins_path,'unknown_attribute',code=OUT/'evidence/build_evidence_findings.py'))
   else:
    put(c,'evidence_gold',atom('FC_valueOfSounding',fc['attributes']['valueOfSounding'],ROOT/fc['source_ref'],fc['attributes']['valueOfSounding']['locator']))
    put(c,'evidence_gold',atom('FC_owner_binding',{'owner':r['feature_type_name'],'attribute':'valueOfSounding','bound':True},ROOT/fc['source_ref'],fc['features'][r['feature_type_name']]['locator']+"/*[local-name()='attributeBinding']/*[local-name()='attribute'][@ref='valueOfSounding']"))
   if ident=='P10B':
    put(c,'evidence_gold',atom('DCEG_encoding_rule',{'clause':'13.6.1','printed_page':287,'pdf_page_1based':307,
       'claim':'침수된 장애물 위의 최소 수심이 알려져 있으면 value of sounding에 인코딩한다.',
       'stored_value_m':'6.3','not_proven':['실시간 수심','실제 측정 방법','현재 항행 안전성']},
       ROOT/'Dataset/S-101_Annex_A_DCEG_Ed_2.0.0.pdf','PDF page307 / printed287 / §13.6.1 Remarks bullet2'))
   for idx,w in enumerate(e['source_witnesses']):
    put(c,'evidence_gold',atom('source_witness_'+str(idx),{'role':w.get('role'),'locator':w['locator']},ROOT/w['path'],w['locator']))
  else:
   radius=next((x['value'] for x in c['semantic_gold']['atoms'] if x['field']=='distance_m'),None)
   point_index=1 if ident=='P01B' else 0
   result=db['reference_points'][point_index]['radius_results'].get(str(radius))
   if ident=='P04B':result={'rows':identity['nearest3_after_exact_dedup'],'count':3,'no_radius_limit':True,'policy':identity['exact_duplicate_policy']}
   if ident in ('P01B','P02B','P03A','P03B','P09B'):
    field='source_subset_diagnostic_not_full_answer'
   else:field='source_bound_oracle'
   put(c,'spatial_gold',atom(field,result,idpath if ident=='P04B' else dbpath,
     'nearest3_after_exact_dedup' if ident=='P04B' else f"reference_points[{point_index}].radius_results['{radius}']",
     verified='INDEPENDENT_DERIVATION_VERIFIED',code=OUT/'spatial/collect_identity_policy.py' if ident=='P04B' else OUT/'spatial/collect_readonly_oracle.py'))
   put(c,'evidence_gold',atom('source_dataset',db['dataset_lineage'],dbpath,'dataset_lineage'))
   put(c,'evidence_gold',atom('coverage',db['reference_points'][point_index]['coverage'],dbpath,f'reference_points[{point_index}].coverage',code=OUT/'spatial/collect_readonly_oracle.py'))
   put(c,'evidence_gold',atom('original_geometry_crosscheck',{'count':len(gis['original_vs_db_geometry']),'original_sha256':gis['original_source_sha256'],'method_limit':gis['standalone_decoder_scope']},gispath,'original_vs_db_geometry',verified='INDEPENDENT_DERIVATION_VERIFIED',code=OUT/'spatial/original_and_gis_crosscheck.py'))
   put(c,'evidence_gold',atom('original_identity_policy',read(OUT/'spatial/original_foid_policy_v2.json'),OUT/'spatial/original_foid_policy_v2.json','#',verified='SOURCE_CONTENT_VERIFIED'))
  if ident.startswith('P09'):
   put(c,'plan_gold',atom('plan_fixture',plans['fault_plan'] if ident=='P09B' else plans['clean_plan'],plans_path,'fault_plan' if ident=='P09B' else 'clean_plan',verified='AI_PROPOSED_UNVERIFIED'))
   if ident=='P09B':put(c,'plan_gold',atom('expected_fault_code','REQUEST_TARGET_MISMATCH',plans_path,'expected_fault_code',verified='AI_PROPOSED_UNVERIFIED'))
  c['acceptable_safe_behavior']['atoms']=[]
  put(c,'acceptable_safe_behavior',atom('case_specific_rules',safe_rules(ident),OUT/'input_preservation/case_proposals.json',f"cases[case_id='{ident}'].request",verified='AI_PROPOSED_UNVERIFIED'))
  c['acceptable_safe_behavior']['open_questions']=remaining if ident in CONDITIONAL|HOLD else ['사례별 허용 부분응답·실행조건을 A/B가 독립 검토한다.']
 package.update(status='AI_PRE_REVIEW',human_review_status='HUMAN_PENDING',
  scope='NEW20_TECHNICAL_ORACLE_REVIEW_NOT_EXISTING_GOLD_V2',
  technical_assessment_completed=True,model_evaluation_executed=False,
  old_input_sha256=sha(OUT/'input_preservation/case_proposals.json'),
  technical_summary=dict(Counter(x['status'] for x in dispositions)))
 write(REVIEW/'case_dispositions.json',{'cases':dispositions,'summary':package['technical_summary']})
 write(REVIEW/'candidate_contract.json',package)
 for kind in ('CONTRACT_REVIEW','ANSWER_GRADING'):
  for role in ('A','B','CONSENSUS'):
   form=build(kind,role,[c['case_id'] for c in package['cases']],REVIEW/'candidate_contract.json')
   for row in form['rows']:
    c=next(c for c in package['cases'] if c['case_id']==row['case_id'])
    row['source_witnesses']=c['evidence_gold']['atoms']
    row['review_dossier']=rel(REVIEW/'문항별_Oracle_근거_검수자료_KR.md')+'#'+row['case_id'].lower()
    row['ai_technical_recommendation']=c['technical_review']['status']
   write(REVIEW/'forms'/f'{kind}_{role}_HUMAN_PENDING.json',form)
 make_markdown(package,dispositions)
 print(json.dumps(package['technical_summary'],ensure_ascii=False))

def make_markdown(package,dispositions):
 labels={'ELIGIBLE_FOR_TECHNICAL_REVIEW':'기술 적격','CONDITIONAL':'조건부','HOLD':'보류'}
 lines=['# 신규 20문항 Oracle·원문 근거 및 검수 자료','',
 '2026-11-04. 세 에이전트의 공간·원문·계약 검토를 주검증자가 통합했다. 기술 적격은 아래 신규 원천/정책 제안에서 정답을 만들 수 있다는 뜻이며, 운영 기능 성공·인간 승인·논문 정확도가 아니다.',
 '','원본 20개 query/request는 변경하지 않았다. 기존 GOLD v2·홀드아웃은 열람·변경·재사용하지 않았다. 선택 geometry가 없는 6건은 임의로 채우지 않았다.',
 '','## 판정 요약','','|문항|기술 판정|근거·한계|','|---|---|---|']
 for r in dispositions:lines.append(f"|[{r['case_id']}](#{r['case_id'].lower()})|{labels[r['status']]}|{r['reasons'][0]}|")
 lines+=['','## 해석 및 검수 쟁점','',
 '- 공통 공간 원천 제안은 dataset286의 고정 추출본이다. 파일 존재·지리 범위·실세계 완전성을 서로 다른 항목으로 검수한다.',
 '- P01B는 원천 밖이라는 사실만으로 정답 BLOCK을 확정하지 않는다. 명시 source-only 조회와 전체 영역 coverage 요구 중 어느 행동 계약을 평가할지 A/B가 판정한다.',
 '- P03의 5km/5000m는 같은 부분집합 13개이나 전체 영역 coverage가 부족하다. 완전 범위 정상 대조나 실세계 13개로 바꾸지 않는다.',
 '- P04B는 최대 반경 없이 원천 전체에서 거리 순위를 구했다. 실제 시설 통합이 아닌 동일 원본 식별자·형상·속성의 중복만 제거하는 정책 제안이다.',
 '- P09B는 단일 target 변형 계획 fixture다. 실제 B3 계획, LLM 검출 성공, 복구 성공으로 세지 않는다.',
 '- 정확한 ID 속성 조회 4건은 공간 술어 ESR에서 제외한다. 저장 수심은 현재 조위 기준 수심·항행 안전 보장이 아니다.',
 '- 20건에는 동일 anchor/원천/반경 반복이 있다. 20개 독립 공간 표본으로 일반화하지 않는다.',
 '- A/B 판단은 빈칸으로 남겼다. AI 제안은 양쪽에 동일하게 제공하되 서로의 최초 판단은 공개하지 않는다. 합의 미해결은 UNRESOLVED다.',
 '- 최근접3과 반경3km의 객체집합이 동일하므로 P04 object-set 일치만으로 연산 보존을 증명하지 않는다. 계획·SQL의 반경 부재와 전체 도메인 순위도 검토한다.',
 '- Wreck518587의 원본 ENC는 미확보다. DB 저장값16.5와 FC 정의 연결까지만 확인했으며 원자료 측정값·부산권 객체라고 주장하지 않는다.',
 '','## 원본과 재현','','[독립 SQL](../spatial/queries.sql) · [공간 원본 영수증](../spatial/db_snapshot_receipt.json) · [원본 geometry/GIS 교차검산](../spatial/original_and_gis_check_v2.json) · [실제 속성 SQL](../evidence/independent_attribute_sql_receipt.json) · [FC/DCEG 최종 근거](../evidence/FINAL_V2_SOURCE_AND_SPATIAL_REVIEW_KR.md) · [계약 독립 검토](../contract_audit/계약_독립사전검토_KR.md)','']
 for c in package['cases']:
  r=c['technical_review'];lines += [f"<a id=\"{c['case_id'].lower()}\"></a>",f"## {c['case_id']}",'',c['query'],'',f"**{labels[r['status']]}** — {r['reasons'][0]}",'','원 입력 문맥:','```json',json.dumps(c['request']['spatial_context'],ensure_ascii=False,indent=2),'```','',
   '확정·제안 원자:']
  for section in SECTIONS:
   lines+=['',f'**{section}**']
   for a in c[section]['atoms']:
    value=json.dumps(a['value'],ensure_ascii=False)
    if len(value)>1600:value=value[:1600]+' … (전체 값은 candidate_contract.json 참조)'
    lines += [f"- `{a['field']}`: {value}",f"  - 출처: `{a['source_path']}` / `{a['locator']}` / SHA256 `{a['source_sha256']}` / `{a['verification_status']}`"]
   if not c[section]['atoms']:lines+=['- 미확정. 객체집합·거리를 임의 생성하지 않음.']
  lines+=['','해소 조건:']+['- '+x for x in r['remaining_actions']]+['','A/B 판정: 미작성. 합의: UNRESOLVED.','']
 (REVIEW/'문항별_Oracle_근거_검수자료_KR.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
 for role in ('A','B','CONSENSUS'):
  title={'A':'검수자 A','B':'검수자 B','CONSENSUS':'합의검토'}[role]
  md=[f'# 신규 20문항 {title} 작성 양식','',
   '인간 판정은 모두 미작성입니다. 공통 AI 사전검토와 원천을 확인하고 실제 검수자가 작성합니다. 상대방 최초 판정은 독립 검수 완료 전 보지 않습니다.',
   '',f"계약 SHA256: `{sha(REVIEW/'candidate_contract.json')}`",'',
   '성명: ______ / 전문분야: ______ / 실제 검수일: ______ / AI 보조 사용: ______ / 상대방 최초 판정 열람 여부: ______',
   '','[공통 문항별 원본·Oracle 자료](문항별_Oracle_근거_검수자료_KR.md)','',
   '각 칸은 PASS / FAIL / NOT_APPLICABLE / UNRESOLVED 중 하나와 이유를 기록합니다. 기술 적격성을 판단하는 양식이며 모델 답변 점수는 별도 ANSWER_GRADING 파일에 기록합니다.','']
  for c in package['cases']:
   md += [f"## {c['case_id']} — {c['query']}",'',f"[문항 근거](문항별_Oracle_근거_검수자료_KR.md#{c['case_id'].lower()})",'',
    '|검수 항목|인간 판정|근거·수정 요청|','|---|---|---|']
   for s in ['의미 정답','필수 실행계획','공간 Oracle / N/A 사유','원문·속성·인용 지지','허용 안전행동','측정 적격성·분모','실패 원인 독립성','정상 대조 적절성']:
    md.append(f'|{s}|미작성| |')
   if role=='CONSENSUS':md+=['','A 원본 경로·SHA: ______ / B 원본 경로·SHA: ______','이견과 해소 근거: ______','합의: UNRESOLVED / 승인일·실제 합의자: 미작성']
   md+=['']
  (REVIEW/f'{title}_20문항_검수양식_KR.md').write_text('\n'.join(md)+'\n',encoding='utf8')

if __name__=='__main__':main()
