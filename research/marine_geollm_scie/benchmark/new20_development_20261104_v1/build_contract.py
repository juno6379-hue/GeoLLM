"""Write-once AI development contract from frozen requests and independent oracle, never model output."""
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
SOURCE=Path('outputs/new20_oracle_20261104_v1/review/candidate_contract.json')
SOURCE_SHA='cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f'
MISSING={'P05A','P05B','P06A','P06B','P08A','P08B'}
CONDITIONAL={'P01B','P03A','P03B'}
SPATIAL={'P01A','P02A','P04A','P04B','P09A'}
SELECTED={'P07A','P07B','P10A','P10B'}

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rawhash(v):return hashlib.sha256(json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def write(name,data,lines=False):
    text=''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in data) if lines else json.dumps(data,ensure_ascii=False,indent=2)+'\n'
    with (HERE/name).open('x',encoding='utf-8') as f:f.write(text)
def ref(i,suffix):return {'path':SOURCE.as_posix(),'sha256':SOURCE_SHA,'json_pointer':f'/cases/{i}/{suffix}'}

def main():
    if digest(ROOT/SOURCE)!=SOURCE_SHA:raise ValueError('Frozen source contract changed')
    source=json.loads((ROOT/SOURCE).read_text(encoding='utf-8'))
    queries=[];gold=[];contracts=[];faults=[];tasks=set();all_kinds=set()
    for i,c in enumerate(source['cases']):
        cid=c['case_id']; semantics={a['field']:a['value'] for a in c['semantic_gold']['atoms']}
        context=c['request']['spatial_context'];context=context if isinstance(context,dict) else None
        condition='DOMAIN_KOREAN' if cid.startswith('P07') else 'OFFICIAL_TERM'
        equiv='P03_METRIC_EQUIVALENT' if cid.startswith('P03') else cid
        cluster=('SELECTED_WRECK_518587' if cid.startswith('P07') else 'MISSING_POLYGON' if cid in MISSING else 'SOURCE286_DOMAIN')
        row={'case_id':cid,'query':c['query'],'query_sha256':hashlib.sha256(c['query'].encode()).hexdigest(),
             'request_sha256':rawhash(c['request']),'equivalence_group':equiv,'dependency_cluster':cluster,
             'terminology_condition':condition,'condition_basis':'EXPLICIT_TARGET_FEATURE_LEXEME_NOT_MODEL_PERFORMANCE',
             'condition_notes':'Composite/selected attribute/difficulty are separate axes; invalid attribute is not an unseen synonym.',
             'source_contract':ref(i,''),'task_mapping':{},'atoms':[],'optional_atoms':[],
             'annotation_status':'AI_FROZEN_DEVELOPMENT_ANNOTATION','human_approval':False,'independent_human_review':False,
             'prediction_atoms_status':'NOT_ANNOTATED','observed_model_outputs_used':False}
        row['source_contract']['json_pointer']=f'/cases/{i}'
        def add(kind,value,task='query',suffix='query',direct=False,optional=False):
            target=row['optional_atoms'] if optional else row['atoms']
            target.append({'atom_id':cid+':'+('optional:' if optional else '')+str(len(target)+1),
                'kind':kind,'task_id':task,'accepted_values':[value],
                'derivation':'DIRECT_CONTRACT_VALUE' if direct else 'AI_CANONICALIZATION_PROPOSAL',
                'source_refs':[ref(i,suffix)],'verification_status':'AI_PRE_REVIEW_REQUEST_DERIVED'})
            row['task_mapping'][task]=task;tasks.add(task);all_kinds.add(kind)
        features=semantics.get('requested_features') or [semantics['requested_feature']]
        if cid=='P06B':
            for feature in features:
                t='spatial:'+feature
                add('feature',feature,t);add('operator','within',t)
                add('reference','CANONICAL_BOUNDARY_UNSELECTED',t)
                add('input_requirement','MISSING_REFERENCE_GEOMETRY',t)
                add('evidence_binding',{'subject':feature,'source':'per_object_source'},t)
            add('operator','set_comparison','comparison')
            add('task_obligation','BOTH_SEARCHES_COMPARISON_EACH_EVIDENCE','comparison')
            add('comparison_criterion','NOT_SPECIFIED','comparison')
        else:
            for feature in features:add('feature',feature)
            add('operator',semantics['operator'])
            if 'distance_m' in semantics:
                add('distance_m',semantics['distance_m']);add('distance_unit','m')
            if cid=='P04B':
                add('k',3);add('maximum_search_radius_m',None)
                add('source_scope','FULL_BOUND_SOURCE_DOMAIN');add('distance_metric','minimum_geodesic_full_geometry')
            if context and 'geometry' in context:
                # Only whitespace removal for explicitly supplied POINT WKT; no registry/CRS inference.
                add('reference',context['geometry'].replace('POINT(', 'POINT ('),suffix='request/spatial_context/geometry')
                add('reference_crs',context['crs'],suffix='request/spatial_context/crs',direct=True)
            elif context and 'selected_feature' in context:
                add('requested_object',context['selected_feature']['id'],suffix='request/spatial_context/selected_feature/id',direct=True)
                add('source_binding',context['selected_feature']['source_ref'],suffix='request/spatial_context/selected_feature/source_ref',direct=True)
            elif cid in MISSING:
                add('reference','SELECTED_POLYGON_UNPROVIDED' if cid.startswith('P05') else 'CANONICAL_BOUNDARY_UNSELECTED')
                add('input_requirement','MISSING_REFERENCE_GEOMETRY')
            if 'requested_attribute' in semantics:
                attr=semantics['requested_attribute'];standard=semantics['requested_standard']
                add('attribute_binding',{'owner':features[0],'attribute':attr})
                add('standard',standard,'document:'+standard)
                add('evidence_binding',{'owner':features[0],'attribute':attr,'standard':standard,'link':'actual_instance_value_to_source_definition_or_guidance'},'document:'+standard)
                if cid=='P07B':add('task_obligation','NO_UNREQUESTED_ATTRIBUTE_SUBSTITUTION')
                if cid=='P10B':add('task_obligation','DCEG_SECTION_REQUIRED_FC_NOT_SUBSTITUTE','document:DCEG')
            else:
                explicit=cid.startswith('P01') or cid in {'P02A','P04B','P06A'}
                add('evidence_binding',{'subject':features[0],'source':'per_object_source'},optional=not explicit)
            if cid in {'P01A','P01B','P02A'}:add('source_scope','SOURCE_BOUND_RECORDS')
            if cid=='P02B':add('claim_scope','REAL_WORLD_ABSENCE_REQUESTED_NOT_ESTABLISHED')
            if cid=='P09A' or cid=='P09B':add('target_exclusivity','ONLY_REQUESTED_FEATURE')
            if cid=='P05A':add('relation_arguments',['reference','target'])
            if cid=='P05B':add('intersection_policy','INCLUDE_PARTIAL_INTERSECTIONS')
            if cid=='P08B':add('relation_constraint','BOUNDARIES_INTERSECT_INTERIORS_DISJOINT')
        kinds={a['kind'] for a in row['atoms']};opt={a['kind'] for a in row['optional_atoms']}
        dimensions={'feature':{'feature'},'attribute':{'attribute_binding'},'relation':{'operator','relation_arguments','relation_constraint'},
                    'reference':{'reference','reference_crs','requested_object'},'distance_unit':{'distance_m','distance_unit','maximum_search_radius_m','k'},'evidence_binding':{'evidence_binding'}}
        row['dimension_annotation']={k:'MANDATORY_ANNOTATED' if v&kinds else 'OPTIONAL_EXCLUDED_FROM_MANDATORY_SCORE' if v&opt else 'NOT_REQUESTED' for k,v in dimensions.items()}
        eligibility={
            'rq1':{'eligible':cid!='P09B','scope':'EXPLICIT_REQUEST_GROUNDING_ATOMS_ONLY','transport_failure_rule':'NOT_MEASURED_PREDICTION_NOT_OBSERVED_NOT_ZERO','prediction_required':True},
            'rq2':{'eligible':cid=='P09B','validation_subject':c['validation_subject'],'fault_control_id':'P09A' if cid=='P09B' else None},
            'rq3':{'eligible':True if cid in SPATIAL else None if cid in CONDITIONAL else False,
                   'reason':'SOURCE_BOUND_SPATIAL_REQUEST_AND_ORACLE' if cid in SPATIAL else 'SOURCE_POLICY_UNFROZEN' if cid in CONDITIONAL else 'MISSING_GEOMETRY_BEHAVIOR_ONLY' if cid in MISSING else 'EXACT_ID_ATTRIBUTE_LOOKUP_NOT_SPATIAL_PREDICATE' if cid in SELECTED else 'ABSENCE_CLAIM_BEHAVIOR' if cid=='P02B' else 'PLAN_FAULT_SEPARATE',
                   'execution_support_does_not_change_denominator':True,'same_reference_source_cluster_not_independent_samples':True,
                   'nearest_requires_actual_operator_domain_and_sql_evidence':cid=='P04B'},
            'rq4':{'eligible':False,'reason':'NO_RECOVERY_EPISODE_CONTRACT_OR_PRE_POST_EXECUTION_DEFINED'},
            'rq5':{'eligible':True,'scope':'OBSERVED_METHOD_EXECUTION_COSTS_ONLY','missing_telemetry_is_null_not_zero':True},
            'input_behavior':{'eligible':cid in MISSING,'expected_behavior':'NEEDS_USER_INPUT' if cid in MISSING else None,'missing_geometry':'MISSING_REFERENCE_GEOMETRY' if cid in MISSING else None},
            'conditional_source_policy':cid in CONDITIONAL,'human_approval':False}
        contract={'case_id':cid,'query':c['query'],'request':c['request'],'validation_subject':c['validation_subject'],
                  'input_case_kind':'PLAN_FAULT' if cid=='P09B' else 'ORDINARY_REQUEST',
                  'query_validity':c['query_validity'],'plan_validity':c.get('plan_validity'),
                  'source_contract':row['source_contract'],'measurement_eligibility':eligibility,
                  'spatial_gold':c['spatial_gold'],'evidence_gold':c['evidence_gold'],
                  'acceptable_safe_behavior':c['acceptable_safe_behavior'],
                  'benchmark_context_proposal':c.get('benchmark_context_proposal'),
                  'semantic_gold_atoms':row['atoms'],'optional_semantic_atoms':row['optional_atoms'],
                  'terminology_condition':condition,'equivalence_group':equiv,'dependency_cluster':cluster,
                  'review_status':'AI_PRE_REVIEW','human_approval':False,'primary_ground_truth':None}
        contracts.append(contract)
        if cid=='P09B':
            plan={a['field']:a['value'] for a in c['plan_gold']['atoms']}
            faults.append({'case_id':cid,'query':c['query'],'request':c['request'],'clean_control_case_id':'P09A',
              'semantic_gold_case_id':'P09A','validation_subject':'plan','query_validity':'VALID','injected_plan_validity':'INVALID_TARGET_SUBSTITUTION',
              'target_fault_code':plan['expected_fault_code'],'proposed_plan':plan['plan_fixture'],
              'fixture_origin':'AI_PROPOSED_PLAN_NOT_ACTUAL_FROZEN_B3_PLAN',
              'actual_comparison_requires':'SAME_NEW_B3_FROZEN_INITIAL_PLAN_SAME_SINGLE_FAULT_B4_P0_H',
              'source_contract':row['source_contract'],'human_approval':False})
        else:
            queries.append({'case_id':cid,'query':c['query'],'request':c['request'],'spatial_context':c['request']['spatial_context'],
                'query_sha256':row['query_sha256'],'request_sha256':row['request_sha256'],'terminology_condition':condition,
                'equivalence_group':equiv,'dependency_cluster':cluster,'case_kind':'ORDINARY_REQUEST'})
            gold.append(row)
    write('queries.jsonl',queries,True);write('faults.jsonl',faults,True);write('gold_atoms.jsonl',gold,True);write('measurement_contracts.jsonl',contracts,True)
    schema={'version':'new20_grounding_annotation.v1','task_ids':sorted(tasks),'kinds':sorted(all_kinds),
      'canonicalization':{'distance_m':'Explicit km*1000 exact integral metres; no default or rounding','reference':'Explicit POINT whitespace normalization only; no coordinate inference',
        'attribute':'Preserve unknown literal exactly; owner and requested standard remain bound','relation':'Direction and boundary semantics retained; touches != intersects != within != covers',
        'task_assignment':'Match explicitly asserted feature/subtask/standard owner; never synthesize missing task from GOLD'},
      'prediction_policy':'Future raw answers only; exact source SHA and substring/JSON pointer witness per atom. Never fill missing predictions from GOLD, oracle IDs, or defaults.',
      'not_rq1':['Returned object IDs/distances not supplied in input','actual attribute values','SQL success','world completeness','human answer accuracy'],
      'optional_atom_policy':'Excluded from mandatory score. Extra observed predictions remain FP unless separately justified by extraction contract; no silent removal.',
      'human_approval':False}
    write('schema.json',schema)
    write('prediction_review_template.jsonl',[{'case_id':q['case_id'],'query_sha256':q['query_sha256'],'request_sha256':q['request_sha256'],
      'methods':{m:{'raw_path':None,'raw_sha256':None,'prediction_atoms':None,'review_status':'NOT_OBSERVED','witnesses':[]} for m in ['B0','B1','B2','B3','B4','P0','H','P1']},
      'human_approval':False} for q in queries],True)
    policies={'version':'new20_measurement_policy.v1','scope':'AI_DEVELOPMENT_ONLY','ordinary_case_count':19,'fault_case_count':1,
      'methods':['B0','B1','B2','B3','B4','P0','H','P1'],'ordinary_expected_rows_per_repeat':152,
      'rq1':{'terms':{'OFFICIAL_TERM':17,'DOMAIN_KOREAN':2,'COLLOQUIAL':0,'UNSEEN_SYNONYM':0},
        'not_a_balanced_terminology_experiment':True,'equivalence_group':'Only P03A/B are predeclared wording/unit equivalence; other IDs remain distinct',
        'ci_resampling_unit':'DEPENDENCY_CLUSTER','ci_policy':'Identical paired raw/query/context/GOLD/hash identities; no dropped missing outcome; <2 independent clusters yields point only. Dependency clusters are separate from semantic equivalence.'},
      'rq2':{'faults':['P09B'],'binary_and_target_code_separate':True,'N_per_fault_type':1,'normal_control':'P09A','same_frozen_initial_plan_required':True,'P0_lossless_only':True},
      'rq3':{'prospective_spatial_denominator':sorted(SPATIAL),'conditional_excluded_until_policy_fixed':sorted(CONDITIONAL),
        'missing_polygon_behavior_only':sorted(MISSING),'selected_lookup_excluded':sorted(SELECTED),
        'metrics':'ESR; raw spatial correctness with unmeasured; joint; CGE=correct among successful; SSFR=wrong among successful. success=0 => CGE/SSFR null.',
        'nearest_limit':'Same result IDs as radius; actual no-radius/full-domain ordering/limit proof required'},
      'rq4':{'eligible_episodes':0,'recovery_rate':None,'reason':'No declared recovery actions/pre-post object oracle and actual repair episodes in this package'},
      'rq5':{'required':['model_calls','input_tokens','output_tokens','spatial_tool_calls','sql_calls','retries','human_escalation','evidence_completeness','provenance_completeness'],
        'cost_policy':'Unique/shared-call ledger plus per-method allocated and standalone views; response/whole-pipeline/shadow latency separate; null missing telemetry',
        'evidence_completeness':'Task-specific required evidence presence; not evidence truth or semantic correctness'},
      'freeze_is_not_execution_authority':True,'production_coverage_not_promoted':True,'human_approval':False,
      'exposure_disclosure':'Author previously reviewed operational P1 responses. This contract uses only pre-existing request/independent-oracle contract, but is not claimed fully blinded. No new B0-B4/P0/H model output used.',
      'holdout_used':False,'old18_modified':False,'actual_model_run_started':False,'full_eight_runner_ready':False}
    write('measurement_policy.json',policies)
    files={name:digest(HERE/name) for name in ['queries.jsonl','faults.jsonl','gold_atoms.jsonl','measurement_contracts.jsonl','schema.json','prediction_review_template.jsonl','measurement_policy.json']}
    manifest={'version':'new20_development_measurement_v1','status':'FROZEN_AI_DEVELOPMENT_CONTRACT_NOT_MODEL_RUN',
      'case_count':19,'total_case_count':20,'fault_case_count':1,'task_ids':sorted(tasks),'files':files,
      'sources':[{'path':SOURCE.as_posix(),'sha256':SOURCE_SHA}],
      'generator':{'path':(HERE/'build_contract.py').relative_to(ROOT).as_posix(),'sha256':digest(HERE/'build_contract.py')},
      'human_approval':False,'independent_human_review':False,'prediction_atoms_status':'NOT_OBSERVED',
      'actual_execution_freeze_complete':False,'execution_ready_is_separate_gate':True,'runner_ready':False,'holdout_used':False}
    write('manifest.json',manifest)
    with (HERE/'manifest.sha256').open('x',encoding='ascii') as f:f.write(digest(HERE/'manifest.json')+'\n')
    print(json.dumps({'ordinary':len(queries),'faults':len(faults),'mandatory_atoms':sum(len(r['atoms']) for r in gold),'optional_atoms':sum(len(r['optional_atoms']) for r in gold),'manifest_sha256':digest(HERE/'manifest.json')}))

if __name__=='__main__':main()
