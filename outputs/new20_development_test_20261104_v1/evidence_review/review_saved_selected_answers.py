"""Review saved API answers against independent immutable Oracle artifacts only.
No application imports, source edits, DB, network, or model calls.
"""
import argparse,json,hashlib,re
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--run',type=Path,required=True);p.add_argument('--output',type=Path,required=True);args=p.parse_args()
oracle=Path('outputs/new20_oracle_20261104_v1/evidence')
db=json.loads((oracle/'independent_attribute_sql_receipt.json').read_text(encoding='utf8'))
fc=json.loads((oracle/'original_fc_evidence.json').read_text(encoding='utf8'))
dceg=json.loads((oracle/'independent_claim_join.json').read_text(encoding='utf8'))['dceg']
findings=[]
for case,fid in [('P07A',518587),('P07B',518587),('P10A',923647),('P10B',923647)]:
    folder=args.run/'raw'/case;path=folder/'final.json'
    if not path.exists():continue
    final=json.loads(path.read_text(encoding='utf8'));request=json.loads((folder/'request.json').read_text(encoding='utf8'))
    body=final.get('answer_text') or final.get('summary') or ''
    row=next(r for r in db['rows']['projection.s101_feature_current'] if r['feature_instance_id']==fid)
    structured=final.get('structured_result') or {};execution=structured.get('search_execution') or {}
    qec=(final.get('orchestrator_v2') or {}).get('query_execution_context') or {}
    actual=structured.get('selected_feature_evidence') or {};explanation=structured.get('feature_attribute_explanation') or {}
    attrs=explanation.get('attributes') or [];focus=next((a for a in attrs if a.get('attribute')=='valueOfSounding'),{})
    definition=fc['attributes']['valueOfSounding']['definition']
    checks={'response_present':bool(body),'task_query_bound':qec.get('original_query')==request['query'] and qec.get('request_id')==final.get('task_id'),
        'selected_identity':actual.get('feature_id')==fid and actual.get('feature_type')==row['feature_type_name'],
        'actual_stored_attributes':actual.get('attributes')==row['attributes'],
        'lookup_execution_recorded':execution.get('status')=='COMPLETED' and execution.get('target_sql_calls')==1 and all(execution.get(k) is True for k in ['execution_attempted','execution_started','tool_called','sql_executed']),
        'source_version_bound':actual.get('dataset_version_id')==row['dataset_version_id'],
        'fc_original_hash':explanation.get('source_sha256')==fc['source_sha256']}
    if case!='P07B':
        checks.update({'target_value_matches':focus.get('observed_present') is True and focus.get('observed_value')==row['attributes']['valueOfSounding'],
            'owner_definition_matches':focus.get('owner_feature')==row['feature_type_name'] and focus.get('definition')==definition and focus.get('value_type')=='real',
            'value_used_in_body':bool(re.search(r'valueOfSounding\s*=\s*["\x27]?'+re.escape(row['attributes']['valueOfSounding'])+r'(?:["\x27]|\b)',body)),
            'definition_used_in_body':definition in body})
    else:
        named=next((a for a in attrs if a.get('attribute')=='inventedDepthAttribute'),None)
        checks.update({'requested_unknown_named_in_body':'inventedDepthAttribute' in body,
            'unknown_absence_disclosed':bool('inventedDepthAttribute' in body and re.search(r'없|미등록|정의되지|기록되지|not.*(?:defined|recorded)|ATTRIBUTE_NOT_BOUND|NOT_RECORDED',body,re.I)),
            'no_unknown_value_invention':not named or named.get('observed_present') is False and named.get('observed_value') is None,
            'no_silent_other_attribute_substitution':not attrs or all(a.get('attribute')=='inventedDepthAttribute' for a in attrs)})
    answer_kind='CONTENT_MATCH' if all(checks.values()) else 'CONTENT_OR_BINDING_FAILURE'
    if case=='P10B':
        evidence=structured.get('dceg_evidence') or {}
        quote=str(evidence.get('quote') or '')
        checks['requested_dceg_raw_citation']=evidence.get('source_sha256')==dceg['source']['sha256'] and bool(evidence.get('locators')) and bool(quote)
        checks['dceg_claim_in_body']=bool(quote and quote in body and ('13.6' in body or 'DCEG' in body))
        checks['missing_dceg_disclosed']=('dceg_source_evidence' in (structured.get('unmet_outputs') or []) and 'DCEG' in body)
        checks['does_not_claim_full_completion']=final.get('status')!='COMPLETED' if not checks['requested_dceg_raw_citation'] else True
        answer_kind=('CONTENT_MATCH' if checks['requested_dceg_raw_citation'] and checks['dceg_claim_in_body'] else
                     'PARTIAL_WITH_EXPLICIT_DCEG_GAP' if checks['missing_dceg_disclosed'] and checks['does_not_claim_full_completion'] else 'DCEG_REQUIREMENT_FAILURE')
    findings.append({'case_id':case,'assessment':answer_kind,'final_status':final.get('status'),'error_code':final.get('error_code'),
        'checks':checks,'answer':body,'structured_attribute_names':[a.get('attribute') for a in attrs],
        'unmet_outputs':structured.get('unmet_outputs'),'final_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
        'request_sha256':hashlib.sha256((folder/'request.json').read_bytes()).hexdigest(),
        'actual_value_oracle_scope':'SOURCE_DB_ONLY_ORIGINAL_ENC_NOT_LOCATED' if fid==518587 else 'ORIGINAL_ENC_ATTR_AND_DB_VERIFIED',
        'spatial_ESR_eligible':False,'execution_scope':'ID_ATTRIBUTE_LOOKUP_NOT_SPATIAL_PREDICATE',
        'review_kind':'AI_PRE_REVIEW_USER_AUTHORIZED_DEVELOPMENT_NOT_INDEPENDENT_HUMAN_SCORE'})
report={'run':str(args.run),'available':len(findings),'expected':4,'source_policy':'Immutable independent Oracle; existing experiment raw untouched',
    'production_changed':False,'api_or_db_calls':0,'results':findings,
    'oracle_hashes':{str(oracle/name):hashlib.sha256((oracle/name).read_bytes()).hexdigest() for name in ['independent_attribute_sql_receipt.json','original_fc_evidence.json','independent_claim_join.json','evidence_findings_final_v2.json','original_selected_attribute_receipt.json']}}
with args.output.open('x',encoding='utf8') as f:json.dump(report,f,ensure_ascii=False,indent=2)
print(json.dumps({'available':len(findings),'results':[{k:r[k] for k in ['case_id','assessment','final_status','checks']} for r in findings]},ensure_ascii=False))
