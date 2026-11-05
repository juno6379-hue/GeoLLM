"""Freeze generation-only input manifests and a separate 4x4 terminology appendix."""
import hashlib
import json
import xml.etree.ElementTree as ET
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
XML=Path('outputs/staging/s101_feature_catalogue_2_0_0/S-101/CATALOGUES/101_Feature_Catalogue_2.0.0.xml')
REGISTRY=Path('data/s101_smart_dictionary.json')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,value,lines=False):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8') as f:
        f.write(''.join(json.dumps(v,ensure_ascii=False)+'\n' for v in value) if lines else json.dumps(value,ensure_ascii=False,indent=2)+'\n')
def freeze_inputs(folder,rows,methods,version):
    write(folder/'queries.jsonl',rows,True)
    protocol={'version':version,'scope':'AI_DEVELOPMENT_ONLY','methods':methods,'case_count':len(rows),
       'input_policy':'Query and supplied spatial_context only. No GOLD atoms, oracle objects/values, expected behavior, or per-case authority inserted.',
       'human_approval':False,'contains_gold_answers':False,
       'treatment':'B3 frozen initial plan shared by B3/B4/P0/H; B4/H same review; P0 lossless; identical public context for all methods' if len(methods)==8 else 'B1 Text RAG versus B2 Ontology/KG same query/source/model/budget; no operational raw reuse',
       'missing_context':'Original explicit null preserved in immutable request; any runner state normalization to empty mapping recorded as transport normalization, never a selected geometry',
       'final_ground_truth_loaded_by_generation':False,'old18_modified':False,'holdout_used':False}
    write(folder/'comparison_protocol.json',protocol)
    manifest={'schema_version':'new20_development_measurement/v1','version':version,
       'files':[{'path':n,'sha256':sha(folder/n)} for n in ['queries.jsonl','comparison_protocol.json']],
       'case_count':len(rows),'case_ids':[r['case_id'] for r in rows],'queries_file':'queries.jsonl',
       'protocol_file':'comparison_protocol.json','contains_gold_answers':False,'methods':methods,
       'gold_location_disclosed_to_generation':False,'human_approval':False,'execution_ready_is_separate_gate':True}
    write(folder/'manifest.json',manifest)
    with (folder/'manifest.sha256').open('x',encoding='ascii') as f:f.write(sha(folder/'manifest.json')+'\n')
    return manifest

def main():
    originals=[json.loads(s) for s in (HERE/'queries.jsonl').read_text(encoding='utf-8').splitlines()]
    public=[dict(r,condition=r['terminology_condition']) for r in originals]
    freeze_inputs(HERE/'inputs',public,['B0','B1','B2','B3','B4','P0','H','P1'],'NEW20_ORDINARY19_INPUT_v1')
    reg=json.loads((ROOT/REGISTRY).read_text(encoding='utf-8'))
    features={
      'Wreck':('침선','좌초하거나 가라앉아 못 쓰게 된 배의 잔해','좌초침몰 폐선잔해형'),
      'Obstruction':('장애물','배가 지나가는 데 걸림돌이 되거나 통항을 막는 물체','선박통과 방해물형'),
      'AnchorageArea':('정박지','배나 수상기가 닻을 내리거나 내릴 수 있는 구역','선박수상기 닻대기영역'),
      'RestrictedArea':('제한구역','관계 기관이 조건에 따라 출입이나 통항을 제한하도록 지정한 땅이나 물 위의 구역','조건부 접근통항 제한영역')}
    definitions={}
    for node in ET.parse(ROOT/XML).getroot().iter():
        children={c.tag.rsplit('}',1)[-1]:c for c in list(node)}
        code=children.get('code')
        if code is not None and code.text in features and node.tag.endswith('S100_FC_FeatureType'):
            definitions[code.text]={'feature':code.text,'definition':children['definition'].text,
              'xml_source':XML.as_posix(),'xml_sha256':sha(ROOT/XML),
              'xml_locator':f"S100_FC_FeatureType[code='{code.text}']/definition",
              'status':'SOURCE_CONTENT_VERIFIED_NOT_HUMAN_REVIEW'}
    assert set(definitions)==set(features)
    appendix=HERE/'appendix_rq1_16';appendix.mkdir(exist_ok=False)
    alias_checks=[];queries=[];gold=[]
    for index,(feature,(domain,colloquial,unregistered)) in enumerate(features.items(),1):
        # Registry checks deliberately concern exact alias entries, not model pretraining exposure.
        assert feature in reg[domain]['feature_candidates']
        assert unregistered not in reg
        alias_checks.append({'feature':feature,'domain_alias':domain,'domain_alias_registered':True,
          'unregistered_expression':unregistered,'exact_registry_key_present':False,
          'whole_file_literal_present':unregistered in (ROOT/REGISTRY).read_text(encoding='utf-8'),
          'registry_path':REGISTRY.as_posix(),'registry_sha256':sha(ROOT/REGISTRY),
          'claim':'Absent only from this frozen exact alias registry; not unseen during model training',
          'semantic_identity_policy':'Unregistered/MIXED case includes explicit canonical code to avoid ambiguous invented synonym GOLD'})
        for condition,label,surface in [('OFFICIAL_TERM','O',feature),('DOMAIN_KOREAN','D',domain),
               ('COLLOQUIAL','C',colloquial),('UNREGISTERED_SYNONYM_MIXED','U',unregistered)]:
            cid=f'RQ1APP_G{index}_{label}';group=f'RQ1APP_FC_{feature}'
            if label=='U':query=f"'{surface}'라는 표현을 S-101의 {feature} 객체로 한정해서 사용하겠습니다. 이 객체의 FC 정의와 그 출처를 설명해 주세요."
            elif label=='C':query=f"{surface}, 이걸 S-101 FC에서는 어떻게 정의하는지 출처와 함께 설명해 줘."
            else:query=f"{surface}의 S-101 FC 정의와 그 출처를 설명해 주세요."
            queries.append({'case_id':cid,'query':query,'spatial_context':None,'condition':condition,
              'terminology_condition':condition,'terminology_subcondition':'CANONICAL_ANCHOR_PRESENT' if label=='U' else 'TARGET_TERM_ONLY' if label in {'O','D'} else 'DEFINITIONAL_PARAPHRASE',
              'equivalence_group':group,'dependency_cluster':group,
              'request':{'query':query,'spatial_context':None},'case_kind':'SEPARATE_RQ1_APPENDIX_NOT_NEW20_OR_OLD18'})
            row={'case_id':cid,'query':query,'query_sha256':hashlib.sha256(query.encode()).hexdigest(),
              'equivalence_group':group,'terminology_condition':condition,'task_mapping':{'query':'S101_FEATURE_DEFINITION_WITH_SOURCE'},
              'source_contract':{'path':(appendix/'source_contracts.json').relative_to(ROOT).as_posix(),'sha256':'PENDING','json_pointer':f'/cases/{len(gold)}'},
              'atoms':[],'optional_atoms':[],'human_approval':False,'independent_human_review':False,
              'prediction_atoms_status':'NOT_OBSERVED','semantic_equivalence_status':'AI_PROPOSED_FC_DEFINITION_EQUIVALENT',
              'dimension_annotation':{'feature':'MANDATORY_ANNOTATED','attribute':'NOT_REQUESTED','relation':'DOCUMENT_LOOKUP','reference':'STANDARD_DEFINITION_NOT_SPATIAL','distance_unit':'NOT_REQUESTED','evidence_binding':'MANDATORY_ANNOTATED'}}
            for n,(kind,value) in enumerate([('feature',feature),('operator','catalogue_definition_lookup'),('standard','S-101_FC_2.0.0'),('evidence_binding',{'owner':feature,'standard':'S-101_FC_2.0.0','scope':'feature_definition_source'})],1):
                row['atoms'].append({'atom_id':cid+':'+str(n),'task_id':'query','kind':kind,'accepted_values':[value],
                  'derivation':'DIRECT_CONTRACT_VALUE','source_refs':[{'path':(appendix/'source_contracts.json').relative_to(ROOT).as_posix(),'sha256':'PENDING','json_pointer':f'/cases/{len(gold)}/semantic_values/{kind}'}]})
            gold.append(row)
    source_contract={'version':'new16_fc_requests_ai_contract/v1','source_xml':XML.as_posix(),'source_xml_sha256':sha(ROOT/XML),
      'definitions':definitions,'alias_checks':alias_checks,'cases':[{'case_id':q['case_id'],'query':q['query'],
         'semantic_values':{a['kind']:a['accepted_values'][0] for a in g['atoms']},'independent_human_review':False} for q,g in zip(queries,gold)],
      'new_model_output_used':False,'existing_operational_output_used':False,'human_approval':False}
    write(appendix/'source_contracts.json',source_contract);sourcehash=sha(appendix/'source_contracts.json')
    for g in gold:
        g['source_contract']['sha256']=sourcehash
        for a in g['atoms']:a['source_refs'][0]['sha256']=sourcehash
    write(appendix/'queries.jsonl',queries,True);write(appendix/'gold_atoms.jsonl',gold,True)
    write(appendix/'schema.json',{'version':'rq1_appendix16.v1','task_ids':['query'],'kinds':['feature','operator','standard','evidence_binding'],
      'human_approval':False,'meaning_scope':'FC definition lookup only; no spatial or attribute-value inference',
      'prediction_policy':'Future raw evidence witnesses only; no GOLD completion; same canonicalization as New20 where applicable'})
    write(appendix/'measurement_policy.json',{'version':'rq1_appendix16.v1','cases':16,'groups':4,'methods':['B1','B2'],'expected_rows_per_repeat':32,
      'conditions':['OFFICIAL_TERM','DOMAIN_KOREAN','COLLOQUIAL','UNREGISTERED_SYNONYM_MIXED'],
      'point_metrics':['Semantic atom precision/recall/F1','Strict atom match','B2-minus-B1'],
      'paired_ci':'Bootstrap four feature/equivalence clusters with all four conditions per cluster, seed20261104,2000 samples; exploratory only with four clusters; no missing pair excluded',
      'condition_limits':'Unregistered mixed queries have canonical anchors. This differs from unanchored synonym recovery and cannot establish model-training unseen generalization.',
      'semantic_equivalence':'AI checked against source FC definitions; not independent human approval',
      'source_scope':'FC definition only; same source/model/budget across methods; optional dictionary term and KG evidence differences explicit',
      'distinct_from_new20':True,'distinct_from_old18':True,'holdout_used':False,'new_model_outputs_seen':False,'human_approval':False})
    files={n:sha(appendix/n) for n in ['queries.jsonl','gold_atoms.jsonl','source_contracts.json','schema.json','measurement_policy.json']}
    manifest={'version':'rq1_appendix16_ai_gold.v1','case_count':16,'task_ids':['query'],'files':files,
      'sources':[{'path':XML.as_posix(),'sha256':sha(ROOT/XML)},{'path':REGISTRY.as_posix(),'sha256':sha(ROOT/REGISTRY)},
                 {'path':(appendix/'source_contracts.json').relative_to(ROOT).as_posix(),'sha256':sourcehash}],
      'human_approval':False,'independent_human_review':False,'actual_model_run_started':False,'holdout_used':False}
    write(appendix/'manifest.json',manifest)
    with (appendix/'manifest.sha256').open('x',encoding='ascii') as f:f.write(sha(appendix/'manifest.json')+'\n')
    freeze_inputs(appendix/'inputs',queries,['B1','B2'],'RQ1_APPENDIX16_INPUT_v1')
    print(json.dumps({'ordinary_input_manifest':sha(HERE/'inputs/manifest.json'),'appendix_gold_manifest':sha(appendix/'manifest.json'),'appendix_input_manifest':sha(appendix/'inputs/manifest.json'),'appendix_cases':16,'atoms':64}))

if __name__=='__main__':main()
