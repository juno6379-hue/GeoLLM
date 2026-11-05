"""Assemble verified new measurements. No evaluation, model or database calls."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'outputs/rq_complete_20261105_v2'
HERE=Path(__file__).resolve().parent
RUN=ROOT/'research/marine_geollm_scie/runs/20261105_rq_complete_k1_v2'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def new(p,x):
    with p.open('x',encoding='utf-8') as f:json.dump(x,f,ensure_ascii=False,indent=2)
def main():
    b=read(HERE/'bindings_actual_base_v1.json')
    def bind(role,p,pointer=''):
        b['artifacts'][role]={'status':'ROOT_VERIFIED_ACTUAL','path':str(p),'sha256':sha(p)}
        if pointer:b['artifacts'][role]['json_pointer']=pointer
    p=OUT/'ablation_measurement_v2/ai222_v3/summary.json'
    a=read(p);assert a['completion_gate'] is True and a['raw_observed']==222
    bind('ablation.summary',p)
    bind('ablation.manifest',OUT/'ablation_measurement_v2/ai222_v3/manifest.json')
    labels=OUT/'legacy_outcome_ai_review_v1/labels_actual144_ai_v3.jsonl'
    source=read(OUT/'legacy_outcome_ai_review_v1/completion_receipt_v3.json')
    assert source['status']=='AI_REVIEW_AND_INDEPENDENT_AI_CROSSREVIEW_COMPLETE'
    assert source['label_sha256']==sha(labels)
    assert source['independent_audit_sha256']==sha(Path(source['independent_audit_path']))
    rows=[json.loads(l) for l in labels.read_text(encoding='utf-8').splitlines() if l.strip()]
    assert len(rows)==len({(r['case_id'],r['method']) for r in rows})==144
    for r in rows:
        assert r['authority']=='AI_REVIEW_ONLY' and r['human_review_complete'] is False
        r['human_approval']=False
        # Do not infer query-level availability or overall plan approval from output labels.
        r['query_executable_gold']=None;r['availability_failure']=None
    envelope=HERE/'legacy144_labels_envelope_v1.json'
    new(envelope,{'human_review_complete':False,'rows':rows,'source_labels':str(labels),
                  'source_labels_sha256':sha(labels),'completion_receipt':source,
                  'availability_measurement':'NOT_ANNOTATED_NO_SUBMITTED_PLAN_OR_QUERY_INFERENCE'})
    bind('supplement.ai144_corrected_labels',envelope)
    bind('supplement.new19_AI_labels',OUT/'new19_outcome_ai_review_v1/labels_envelope_v1.json')
    bind('supplement.new19_AI_authority',OUT/'new19_outcome_ai_review_v1/authority_and_provenance.json')
    b['approval']={'approved':True,'authority':'ROOT_REVIEWED_ARTIFACT_BINDINGS',
                  'meaning':'File identities and evaluation receipts reviewed; not human GOLD approval or system release approval.'}
    b['notes']=['757 raw observations, SQL8, fresh106 atom annotations and fresh296/222 AI outcome annotations; no prior raw/labels reused.',
                'P09B proposed-plan supplement6 is separate and actual B3 prerequisite failed.',
                'Null/zero/ineligibility and AI versus human judgment remain distinct.',
                'Output adapter null-spatial-gold error fixed separately; failed ai222_v2 preserved; runtime and GOLD unchanged.']
    new(HERE/'bindings_final_actual_v1.json',b)
    print(json.dumps({'bound_roles':len(b['artifacts']),'final_artifact_binding_ready':True}))
if __name__=='__main__':main()
