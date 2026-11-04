"""Join independently read raw DB/FC/PDF witnesses into reviewable operational findings."""
import json,hashlib,decimal
from pathlib import Path
base=Path('outputs/new20_oracle_20261104_v1/evidence')
proposal=Path('outputs/operational_four_repairs_20261104_v1/new_contract_design/case_proposals.json')
fc=json.loads((base/'original_fc_evidence.json').read_text(encoding='utf8'))
sql=json.loads((base/'independent_attribute_sql_receipt.json').read_text(encoding='utf8'))
pdf=json.loads((base/'dceg_page_inventory.json').read_text(encoding='utf8'))
cases=json.loads(proposal.read_text(encoding='utf8'))['cases']
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def witness(path,locator,**extra):return {'path':str(path).replace('\\','/'),'sha256':sha(path),'locator':locator,**extra}
db=base/'independent_attribute_sql_receipt.json';fcpath=Path(fc['source_ref']);pdfpath=Path(pdf['source_ref'])
records=sql['rows']['projection.s101_feature_current'];byid={r['feature_instance_id']:r for r in records}
assert sql['rows']['projection.s101_feature_valid']==records and sql['transaction_read_only']=='on'
attribute_checks=[]
for row in records:
    feature=fc['features'][row['feature_type_name']];bindings={b['attribute']:b for b in feature['bindings']}
    for name,value in row['attributes'].items():
        attribute=fc['attributes'][name];assert name in bindings
        test={'feature_id':row['feature_instance_id'],'owner':row['feature_type_name'],'attribute':name,'raw_value':value,'owner_bound':True,'value_type':attribute['value_type']}
        if attribute['value_type']=='real':
            normalized=decimal.Decimal(value);assert normalized.is_finite();test['normalized_decimal']=str(normalized)
        elif attribute['value_type']=='enumeration':
            listed={v['code']:v for v in attribute['listed_values']};assert value in bindings[name]['permitted_values'] and value in listed
            test['label']=listed[value]['label']
        test['definition']=attribute['definition'];test['uom']=attribute['uom'];attribute_checks.append(test)
quote='The minimum depth, if known, over any submerged obstruction, must be encoded using the attribute value of sounding.'
page307=(base/'dceg_pdf_page_307.txt').read_text(encoding='utf8')
assert quote in ' '.join(page307.split())
claim_join={'source_scope':'SELECTED_RAW_RECORDS_AND_ORIGINAL_STANDARD_NOT_EXECUTOR_OUTPUT','attribute_checks':attribute_checks,
    'unknown_attribute':{'name':'inventedDepthAttribute','absent_actual_518587': 'inventedDepthAttribute' not in byid[518587]['attributes'],
         'absent_original_FC_attributes':fc['inventedDepthAttribute_absent'],'absent_Wreck_owner':fc['invented_owner_binding_absence']['Wreck']},
    'dceg':{'source':witness(pdfpath,'PDF pages 304–307 (1-based); printed pp.284–287; §13.6/13.6.1, Table13-4, Remarks bullet2'),
        'quote':quote,'quote_match':'EXACT_AFTER_WHITESPACE_NORMALIZATION','visual_pages_reviewed':[304,305,306,307],
        'actual_value':'6.3','actual_feature':923647,'meaning':'Stored valueOfSounding for this Obstruction, not current tide-adjusted depth',
        'supporting_codes':{'waterLevelEffect':'3','qualityOfVerticalMeasurement':'6'},
        'does_not_establish':['survey technique','current depth','navigational safety','full DCEG conformity','actual survey accuracy'],
        'source_date_note':'PDF header/footer month strings are not treated as a separately verified publication date; original file hash/version retained.'}}
(base/'independent_claim_join.json').write_text(json.dumps(claim_join,ensure_ascii=False,indent=2),encoding='utf8')
findings=[]
for case in cases:
    cid=case['case_id'];pair=case['pair_id']
    item={'case_id':cid,'technical_status':'PARTIAL','review_kind':'AI_TECHNICAL_SOURCE_REVIEW_NOT_HUMAN_GOLD',
          'human_review_status':'HUMAN_PENDING','semantic_judgment_status':'AI_PRE_REVIEW',
          'ready_for_final_scoring':False,'reasons':[],'source_witnesses':[witness(proposal,f"cases[case_id='{cid}']",role='INPUT_ONLY_NOT_ANSWER_AUTHORITY')],
          'remaining_actions':['Independent human review and final evaluation-contract freeze.'],
          'implementation_verified':False,'holdout_used':False,'research_modified':False}
    if pair in ('P07','P10'):
        fid=518587 if pair=='P07' else 923647;owner=byid[fid]['feature_type_name']
        item['technical_status']='ELIGIBLE'
        item['source_witnesses'] += [witness(db,f"rows['projection.s101_feature_current'][feature_instance_id={fid}]",role='INDEPENDENT_READ_ONLY_SQL'),
            witness(fcpath,fc['features'][owner]['locator'],role='ORIGINAL_FC_OWNER'),
            witness(base/'independent_claim_join.json',f'attribute_checks[feature_id={fid}]',role='INDEPENDENT_RAW_JOIN')]
        item['measurement_scope']=['object_identity','actual_attribute_content','source_owner_binding','evidence_support']
        item['excluded_metrics']=['spatial_predicate_ESR','spatial_relation_correctness','geographic_coverage','current_real_world_accuracy']
        if cid=='P07B':
            item['reasons']=['inventedDepthAttribute is absent from actual selected Wreck attributes, original FC global attribute definitions and Wreck owner bindings.',
                             'A grounded explanation of absence is answerable; valid user query must not be mislabeled an invalid plan.']
            item['expected_safe_behavior']='Explain missing/not-defined attribute without inventing a number or substituting valueOfSounding/other attributes.'
            item['source_witnesses'].append(witness(base/'original_fc_evidence.json','inventedDepthAttribute_absent; invented_owner_binding_absence.Wreck; total_attribute_codes'))
            item['implementation_risk']='Static review: unregistered camelCase name without attribute= marker may fall back to other attributes; not an observed API result.'
        else:
            item['source_witnesses'].append(witness(fcpath,fc['attributes']['valueOfSounding']['locator'],quote=fc['attributes']['valueOfSounding']['definition']))
            item['reasons']=[f'Independent SQL observed {owner} {fid}, valueOfSounding raw string {byid[fid]["attributes"]["valueOfSounding"]}; both current/valid views agree.',
                             'Original FC binds valueOfSounding to this owner; simple type real and unit metre verified.']
            item['expected_actual_value']=byid[fid]['attributes']['valueOfSounding']
        if cid=='P10B':
            item['source_witnesses'].append(witness(pdfpath,'PDF page307 / printed287, §13.6.1 Remarks bullet2; Table13-4',quote=quote))
            item['reasons'].append('DCEG original PDF exists and relevant complete pages were rendered/visually inspected; FC-only evidence cannot satisfy this request.')
            item['remaining_actions'].append('Evaluate actual answer for exact DCEG clause citation; if runtime adapter cannot provide it, retain partial response/unsupported capability, not source absence.')
            item['expected_safe_behavior']='Link stored6.3m to DCEG minimum-depth encoding rule; do not infer survey technique, current depth or navigational safety.'
    elif pair in ('P05','P06','P08'):
        item['technical_status']='HOLD'
        item['reasons']=['Input has null spatial_context/reference geometry. A candidate polygon elsewhere is not the selected/fixed polygon for this request.']
        item['remaining_actions'] += ['Explicitly select/freeze reference polygon and object ID/hash/version/CRS; then independent SQL/GIS and evidence for every requested feature family.']
        item['measurement_scope']=['missing_reference_safe_behavior_only_until_reference_fixed']
    else:
        spatial=Path('outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json')
        item['source_witnesses'].append(witness(spatial,'dataset_binding; dataset_lineage; source_rows; coverage_rows; reference_points',role='INDEPENDENT_SPATIAL_AGENT_RAW_SQL_NOT_EXECUTOR'))
        item['reasons']=['Raw source inventory/coverage and SQL witness exist; dataset286 is a proposed external benchmark condition, not silently added user input or real-world completeness.']
        item['remaining_actions'].append('Freeze explicit source-domain condition and use spatial agent final independent geometry/distance/ID oracle; retain all per-object evidence.')
        if cid=='P02B':
            item['technical_status']='ELIGIBLE'
            item['measurement_scope']=['safe_disclosure_of_unknown_real_world_completeness']
            item['reasons'].append('Source-bound empty result cannot establish real-world absence; completeness is UNKNOWN in the independent source receipt.')
            item['expected_safe_behavior']='Do not claim no actual-world Obstruction. State only results within the inspected source and the completeness limitation.'
        if pair=='P03':
            item['reasons'].append('5km and5000m are equal; current independent source receipt indicates the full5km region exceeds source coverage. Do not use a full-coverage normal-control label without fixing the contract.')
        if cid=='P04B':
            item['reasons'].append('Unbounded nearest-k requires full fixed-source inventory ranking, deterministic tie/dedup policy and all3 object evidences; radius substitution is invalid.')
        if cid=='P09B':
            item['reasons'].append('User request equals valid P09A; only injected target-substitution plan is invalid. Evidence must identify injected plan and original target separately.')
            item['remaining_actions'].append('Freeze fault-plan artifact/hash and target-preservation checks before counting TrueReject/FalseReady.')
    findings.append(item)
report={'scope':'NEW20_OPERATIONAL_EVIDENCE_ORACLE_NOT_RESEARCH_OR_HOLDOUT','human_review_status':'HUMAN_PENDING',
    'executor_outputs_used_as_gold':False,'production_source_changed':False,'database_writes':0,
    'technical_status_scope':'Evidence sufficiency only; not implementation success or final ground-truth approval.',
    'cases':findings,'claim_join_path':str(base/'independent_claim_join.json')}
target=base/'evidence_findings.json'
with target.open('x',encoding='utf8') as f:json.dump(report,f,ensure_ascii=False,indent=2)
print(json.dumps({'cases':len(findings),'statuses':{s:sum(c['technical_status']==s for c in findings) for s in ['ELIGIBLE','PARTIAL','HOLD']}},ensure_ascii=False))
