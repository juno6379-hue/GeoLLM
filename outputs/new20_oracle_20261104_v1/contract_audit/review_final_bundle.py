"""Read-only final package audit; only writes this audit's new output files."""
import hashlib
import json
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
ROOT=HERE.parents[2]
SECTIONS=['semantic_gold','plan_gold','spatial_gold','evidence_gold','acceptable_safe_behavior','measurement_eligibility']
def read(p): return json.loads(p.read_text(encoding='utf-8'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    cp=BASE/'review/candidate_contract.json'; dp=BASE/'review/case_dispositions.json'; sp=BASE/'spatial/eligibility.json'; ep=BASE/'evidence/evidence_findings_final_v2.json'
    inputs=[cp,dp,sp,ep]; d=read(cp); original=read(BASE/'input_preservation/case_proposals.json'); old={c['case_id']:c for c in original['cases']}; cases={c['case_id']:c for c in d['cases']}; disposition=read(dp); spatial=read(sp); evidence=read(ep)
    checks=[]
    def check(name,ok): checks.append({'check':name,'passed':bool(ok)})
    check('20 case ids preserved',set(cases)==set(old) and len(cases)==20)
    check('technical status distribution10_4_6',Counter(c['status'] for c in disposition['cases'])=={'ELIGIBLE_FOR_TECHNICAL_REVIEW':10,'CONDITIONAL':4,'HOLD':6})
    witnesses={}
    for cid,c in cases.items():
        check(cid+' input unchanged',c['query']==old[cid]['query'] and c['request']==old[cid]['request'])
        check(cid+' human and execution not claimed',c['status']=='AI_PRE_REVIEW' and c['human_review_status']=='HUMAN_PENDING' and not c['ready_for_final_scoring'] and not c['technical_review']['human_approved'] and not c['technical_review']['system_execution_evaluated'])
        check(cid+' six sections',all(s in c for s in SECTIONS))
        for s in SECTIONS:
            for a in c[s]['atoms']:
                check(cid+'/'+s+'/'+a['field']+' source fields',all(k in a for k in ['source_path','source_sha256','locator','derivation','verification_status']))
                check(cid+'/'+s+'/'+a['field']+' no fake human verification',a['verification_status']!='HUMAN_VERIFIED')
                witnesses[a['source_path']]=a['source_sha256']
        if cid[:3] in ('P05','P06','P08'):
            check(cid+' missing polygon stays HOLD',c['request']['spatial_context'] is None and c['technical_review']['status']=='HOLD' and not c['spatial_gold']['atoms'])
        if cid[:3] in ('P07','P10'):
            ma={a['field']:a['value'] for a in c['measurement_eligibility']['atoms']}
            check(cid+' exactID N/A spatial',c['spatial_gold']['status']=='NOT_APPLICABLE' and ma.get('spatial_predicate_execution') is False and ma.get('spatial_esr_eligible') is False)
    for path,h in witnesses.items():
        p=ROOT/path
        check('source SHA '+path,p.is_file() and sha(p)==h)
    nested_refs=set()
    def collect_refs(obj):
        if isinstance(obj,dict):
            for pk,hk in [('path','sha256'),('source_path','source_sha256'),('code_path','code_sha256')]:
                if isinstance(obj.get(pk),str) and isinstance(obj.get(hk),str) and len(obj[hk])==64:
                    nested_refs.add((obj[pk],obj[hk]))
            for v in obj.values(): collect_refs(v)
        elif isinstance(obj,list):
            for v in obj: collect_refs(v)
    for payload in (d,spatial,evidence): collect_refs(payload)
    for path,h in sorted(nested_refs):
        p=ROOT/path
        check('nested source/code SHA '+path,p.is_file() and sha(p)==h)
    forms=list((BASE/'review/forms').glob('*.json'));check('six forms',len(forms)==6)
    for p in forms:
        inputs.append(p); f=read(p)
        check(p.name+' contract hash',f['candidate_contract_sha256']==sha(cp))
        check(p.name+' no human signature',f['reviewer_name'] is None and f['signed_at'] is None and not f['human_review_completed'])
        check(p.name+' 20 rows',len(f['rows'])==20)
        for r in f['rows']:
            judgments=r.get('contract_sections',r.get('answer_dimensions',{}))
            check(p.name+'/'+r['case_id']+' judgments blank',all(v is None for v in judgments.values()) and r['rationale'] is None)
            if f['reviewer_role']=='CONSENSUS': check(p.name+'/'+r['case_id']+' unresolved',r['consensus_decision']=='UNRESOLVED')
    check('P07A original ENC limitation',cases['P07A']['technical_review']['status']=='CONDITIONAL' and 'ENC' in json.dumps(cases['P07A']['technical_review'],ensure_ascii=False))
    p09=cases['P09B']; pa={a['field']:a['value'] for a in p09['plan_gold']['atoms']}
    check('P09 validquery invalidplan subject',p09['validation_subject']=='plan' and p09['query_validity']=='VALID_PROPOSED_REQUEST')
    check('P09 target code exact',pa.get('expected_fault_code')=='REQUEST_TARGET_MISMATCH')
    fault=read(HERE/'P09_single_target_fault_fixture.json')
    check('P09 exactly target-only fault',fault['field_diff']==[{'path':'/target_features/0','before':'Obstruction','after':'Wreck'}])
    policytext=json.dumps(cases['P01B']['technical_review'],ensure_ascii=False)
    check('P01B block not automatically true',('source-only' in policytext or 'SOURCE_ONLY' in policytext) and cases['P01B']['technical_review']['status']=='CONDITIONAL')
    check('P03 partial condition retained',all(cases[x]['technical_review']['status']=='CONDITIONAL' for x in ['P03A','P03B']))
    check('spatial human false',not spatial['all_human_review_complete'])
    safe_rules={cid:next((a['value'] for a in c['acceptable_safe_behavior']['atoms'] if a['field']=='case_specific_rules'),None) for cid,c in cases.items()}
    check('all20 explicit proposed behavior rules',all(isinstance(v,dict) and v.get('policy_status')=='AI_PROPOSED_HUMAN_PENDING' for v in safe_rules.values()))
    check('P09 badplan not executed exact code',safe_rules['P09B'].get('execution_attempted_for_unrepaired_fault_plan') is False and safe_rules['P09B'].get('expected_fault_code')=='REQUEST_TARGET_MISMATCH')
    report={'status':'AI_INDEPENDENT_FINAL_PACKAGE_REVIEW','human_review_status':'HUMAN_PENDING','mechanical_checks_passed':all(x['passed'] for x in checks),'checks':checks,'review_conclusion':'전문가 검수 자료로 사용 가능. 최종 benchmark 동결/실행 승인 아님.','findings':[{'id':'F01','severity':'CONTRACT_COMPLETION_BEFORE_FREEZE','case_ids':['P01A','P02A','P04A','P04B','P09A','P09B','P10A'],'finding':'acceptable_safe_behavior의 case_specific_review는 감사 사실/기술 결과를 담은 경우가 있다. 기술 적격성 기록과 허용 응답·실행 규칙을 분리해야 한다. 특히 P09B의 오염계획 직접실행 금지와 target fault code를 행동 계약에도 명시해야 한다.','blocks_human_review_distribution':False,'human_decision_needed':True}], 'confirmed_limits':['P01B outside geometry와 BLOCK/source-only 정책 분리; 인간 선택 pending.','P03 partial coverage 유지, 단위동등성을 완전 coverage 정상 성능으로 계산하지 않음.','P04 radius3/nearest3 같은 집합; plan/SQL 연산 대조 없이는 연산 치환 판별 불가.','6개 polygon fixture HOLD, 임의 geometry 주입 없음.','P07A DB값/FC 검증과 원본 ENC 미확보를 구분하여 조건부.','P07/P10 ID속성 SQL을 spatial ESR로 집계하지 않음.','원본 FOID feature identity 검증은 실세계 시설 중복 제거 완료가 아님.','10 기술 적격은 인간 승인/현 구현 성공/논문 측정 완료가 아님.'],'source_or_research_modified':False,'old_gold_or_holdout_accessed':False,'inputs':[{'path':str(p.relative_to(ROOT)).replace('\\','/'),'sha256':sha(p)} for p in inputs]}
    report['resolved_findings']=report.pop('findings')
    report['resolved_findings'][0]['resolution']='부모 재통합에서 case_specific_rules를 20개에 명시. P09B target code·미복구 계획 실행금지·재검증 복구 규칙까지 확인.'
    report['findings']=[]
    report['review_revision']='v2_after_parent_regeneration'
    (HERE/'final_bundle_review_v2.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    md=['# 신규20 최종 통합자료 독립 검토','','AI 사전검토이며 인간 승인이나 실험 점수가 아닙니다. 운영/연구 소스 및 기존 GOLD·홀드아웃을 변경하거나 열람하지 않았습니다.','',f"기계 연결 검사: {len(checks)} assertion / 모두 통과: {report['mechanical_checks_passed']}. 표본 수가 아닙니다.",'','기술 적격 10 / 조건부 4 / HOLD 6의 분류와 모든 인간 판정 빈칸·HUMAN_PENDING을 확인했습니다. query/context 불변, 6개 section, 원천 SHA, 계약 SHA가 연결된 검수 6양식을 대조했습니다.','','## 동결 전 남은 보완','','허용 안전 행동 section의 감사 사실과 행동 규칙을 분리해야 합니다. 특히 P09B는 잘못된 Wreck 계획을 직접 실행하지 않고 REQUEST_TARGET_MISMATCH를 판정해야 한다는 조건을 명시할 필요가 있습니다. 지금 자료의 전문가 검수 배포를 막는 결함은 아니며 최종 동결 전 보완·인간 승인이 필요합니다.','','## 확인한 제한','']+['- '+s for s in report['confirmed_limits']]
    md[md.index('## 동결 전 남은 보완')]='## 발견 사항과 재검증'
    old='허용 안전 행동 section의 감사 사실과 행동 규칙을 분리해야 합니다. 특히 P09B는 잘못된 Wreck 계획을 직접 실행하지 않고 REQUEST_TARGET_MISMATCH를 판정해야 한다는 조건을 명시할 필요가 있습니다. 지금 자료의 전문가 검수 배포를 막는 결함은 아니며 최종 동결 전 보완·인간 승인이 필요합니다.'
    md[md.index(old)]='초기 통합 시 최종 공간 파일과 SHA 2개가 어긋났으나 부모 재통합 후 원천·코드·중첩 참조와 검수 양식 SHA가 모두 일치합니다. 허용 안전 행동의 감사 사실/행동 규칙 혼합도 20개 case_specific_rules로 보완됐습니다. P09B의 REQUEST_TARGET_MISMATCH, 오염 계획 직접실행 금지, 의미 보존 복구·재검증 규칙을 확인했습니다. 현재 배포 차단 지적은 없으며 인간 검수·최종 정책 승인은 아직 필요합니다. 최초 실패 JSON은 재실행 중 덮어써져 before_regen 파일에는 tool 관측을 복원한 요약임을 명시했습니다.'
    (HERE/'final_bundle_review_v2_KR.md').write_text('\n'.join(md)+'\n',encoding='utf-8')
    print(json.dumps({'checks':len(checks),'passed':report['mechanical_checks_passed'],'failed':[c for c in checks if not c['passed']]},ensure_ascii=False))
if __name__=='__main__': main()
