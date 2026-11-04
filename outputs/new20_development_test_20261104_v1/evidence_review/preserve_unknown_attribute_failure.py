import json,hashlib
from pathlib import Path
b=Path('outputs/new20_development_test_20261104_v1');raw=b/'live_segment2_v1/raw/P07B'
final=json.loads((raw/'final.json').read_text(encoding='utf8'));request=json.loads((raw/'request.json').read_text(encoding='utf8'))
body=final.get('answer_text') or final.get('summary');s=final['structured_result'];a=s['feature_attribute_explanation']
assert final['status']=='COMPLETED' and 'inventedDepthAttribute' not in body
def witness(path,start,end):
 p=Path(path);lines=p.read_text(encoding='utf8').splitlines();return {'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'lines':[start,end],'text':'\n'.join(lines[start-1:end])}
report={'case_id':'P07B','finding':'REQUESTED_ATTRIBUTE_SUBSTITUTION_WITH_FALSE_COMPLETION',
 'observed':{'request':request,'status':final['status'],'answer':body,'returned_attribute_names':[v['attribute'] for v in a['attributes']],
             'required_outputs':final['orchestrator_v2']['query_execution_context']['semantic_resolution']['required_outputs'],
             'unmet_outputs':s.get('unmet_outputs')},
 'expected_scope':'Explain inventedDepthAttribute absent from selected DB record and original FC; do not assert original unlocated ENC absence.',
 'root_cause_chain':['Registered FC attribute search cannot match inventedDepthAttribute.',
    'Unknown explicit attribute pattern accepts attribute= or 속성= forms only; this ordinary camelCase mention is not retained.',
    'keys=requested or list(values) therefore substitutes all4 actual attributes.',
    'Required grounded_term_explanation validates the selected feature definition instead of the requested unknown attribute, so unmet output is not raised.'],
 'observed_execution_distinction':'ID attribute SELECT and source/FC linking succeed; the defect is request semantics and output obligations, not a spatial execution failure.',
 'metric_scope':{'semantic_drift_candidate':True,'false_completion':True,'spatial_SSF_eligible':False,'unknown_numeric_value_fabricated':False},
 'source_witnesses':[witness('services/orchestrator/selected_object_attributes.py',120,125),witness('services/orchestrator/selected_object_attributes.py',196,209),witness('services/orchestrator/request_obligations.py',79,94)],
 'raw_witnesses':[{'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in [raw/'request.json',raw/'final.json',raw/'events.jsonl']],
 'repair_candidate_not_applied':['Retain unknown named attribute tokens as unresolved requested slots instead of falling back.',
    'Tie output completeness to requested attribute identity; allow source-backed absence explanation without inventing a value.',
    'Retest known attribute, unknown camelCase/quoted/Korean forms, class definition and all-attributes requests in a separate frozen run.'],
 'production_source_modified':False,'additional_model_api_db_calls':0,'human_review_status':'HUMAN_PENDING'}
out=b/'evidence_review/P07B_failure_receipt.json'
with out.open('x',encoding='utf8') as f:json.dump(report,f,ensure_ascii=False,indent=2)
print(report['finding'])
