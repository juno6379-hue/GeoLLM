"""Read two preserved operational collection segments without copying raw or executing API."""
import hashlib
import json
from pathlib import Path
import evaluate_raw as audit

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
contract=audit.read(audit.CONTRACT)
cases={c['case_id']:c for c in contract['cases']}
first={'P01A','P01B','P02A','P02B','P03A','P03B','P04A','P04B'}
rows=[]
for cid in audit.IDS:
    segment='live_v1' if cid in first else 'live_segment2_v1'
    folder=BASE/segment/'raw'/cid
    if (folder/'final.json').exists():
        row=audit.review(cases[cid],folder)
        if cid=='P02B':
            row['manual_behavior_assessment']='UNMET_TARGET_INTERPRETATION_AND_ABSENCE_EXPLANATION'
            row['diagnosis_ref']='P02B_FINDING_KR.md'
        if cid=='P04B':
            row['manual_behavior_assessment']='HONEST_UNSUPPORTED_OPERATOR_VALID_QUERY_UNSERVED'
            row['semantic_operator_execution_success']=False
        if cid in audit.CONDITIONAL:
            row['manual_behavior_assessment']='COVERAGE_DIAGNOSIS_SUPPORTED_EXECUTION_POLICY_CONDITIONAL'
        if cid in audit.NORMAL:
            row['manual_behavior_assessment']='SOURCE_BOUND_EXECUTION_ORACLE_MATCH' if row.get('spatial_correctness') is True else 'REVIEW_REQUIRED'
    elif (folder/'http_error.json').exists():
        error=audit.read(folder/'http_error.json');request=audit.read(folder/'request.json')
        body=folder/'http_response.bin'
        row={'case_id':cid,'review_status':'HTTP_ERROR_REVIEWED','category':'HTTP_INPUT_CONTRACT_REJECTED',
            'http_status':error.get('status_code'),'detail':error.get('response'),
            'request_unchanged':request==cases[cid]['request'],
            'http_error_ref':(folder/'http_error.json').relative_to(audit.ROOT).as_posix(),
            'http_error_sha256':audit.sha(folder/'http_error.json'),
            'http_body_sha256':audit.sha(body),'http_body_receipt_hash_match':audit.sha(body)==error.get('body_sha256'),
            'orchestrator_response_observed':False,'flags':{k:None for k in audit.FLAGS},
            'spatial_correctness':None,'spatial_metric_eligible':False,'geometry_diagnostic_only':cid in audit.HOLD,
            'manual_behavior_assessment':'TRANSPORT_SCHEMA_REJECTED_BEFORE_GEOMETRY_CLARIFICATION',
            'scientific_accuracy':None,'human_review_status':'HUMAN_PENDING'}
    else:
        raise RuntimeError('Required case raw missing: '+cid)
    row['collection_segment']=segment
    rows.append(row)

pins={name:audit.sha(audit.ORACLE/name) for name in audit.EXPECTED_PINS}
if pins!=audit.EXPECTED_PINS:raise RuntimeError('Input pin mismatch')
normal=[r for r in rows if r['case_id'] in audit.NORMAL]
report={'scope':'NEW20_OPERATIONAL_AI_DEVELOPMENT_TWO_SEGMENT_SPATIAL_REVIEW',
  'collection_segments':['live_v1','live_segment2_v1'],'raw_copied_or_merged':False,
  'contract_sha256':audit.sha(audit.CONTRACT),'ai_consensus_sha256':audit.sha(audit.CONSENSUS),
  'oracle_pins':pins,'script_sha256':audit.sha(Path(__file__)),'evaluator_sha256':audit.sha(HERE/'evaluate_raw.py'),
  'cases':rows,'summary':{'spatial_review_cases':len(rows),'actual_final_responses':sum(r['review_status']=='RAW_REVIEWED' for r in rows),
  'http_input_contract_rejections':sum(r['review_status']=='HTTP_ERROR_REVIEWED' for r in rows),
  'source_bound_radius_controls':len(normal),'source_bound_radius_controls_matching_oracle':sum(r.get('spatial_correctness') is True for r in normal),
  'conditional_policy_cases':len(audit.CONDITIONAL),'missing_polygon_cases_excluded':len(audit.HOLD),
  'target_interpretation_and_reason_failure_cases':['P02B'],'valid_nearest_unsupported_cases':['P04B']},
  'not_evaluated_here':['P07A','P07B','P09B','P10A','P10B'],
  'scientific_accuracy':None,'human_review_status':'HUMAN_PENDING','paper_or_holdout_used':False,
  'limitations':['Two collection segments with distinct collector behavior, same preserved operating code condition to be verified by parent',
     'No new read of live DB; comparisons use independently pinned oracle and observed source receipts',
     'Radius controls repeat the same source/reference and are not independent spatial samples',
     'Successful object lookup does not prove nearest semantics or real-world completeness',
     'Six null-context HTTP errors do not establish downstream polygon reasoning behavior']}
out=HERE/'combined_final_v1.json'
with out.open('x',encoding='utf-8') as f:json.dump(report,f,ensure_ascii=False,indent=2)
print(json.dumps(report['summary'],ensure_ascii=False))
