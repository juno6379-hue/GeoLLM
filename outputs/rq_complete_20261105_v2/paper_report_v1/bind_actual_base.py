"""Pin new-run measured results; leave unfinished outcome/ablation analysis pending."""
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'outputs/rq_complete_20261105_v2'
RUN=ROOT/'research/marine_geollm_scie/runs/20261105_rq_complete_k1_v2'
HERE=Path(__file__).resolve().parent

def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def new(p,x):
    with p.open('x',encoding='utf-8') as f:json.dump(x,f,ensure_ascii=False,indent=2)

def main():
    audit=OUT/'independent_full_audit_v3/audit.json'
    a=read(audit)
    assert a['status']=='INDEPENDENT_COLLECTION_AND_FIXED_CONTRACT_METRICS_VERIFIED' and a['total']==757 and a['separate_sql']==8
    raw=read(OUT/'collection_integrity_actual_v1.json')
    completion={}
    for key,n in {'legacy18':144,'new19':152,'appendix16':32,'expanded_faults':207,'ablation':222}.items():
        c=raw['cohorts'][key]
        assert c['complete'] is True and c['actual_observations']==n
        completion[key]={'run_id':RUN.name,'complete':True,'actual_observations':n,'raw_hashes_verified':True,
                         'independent_audit_path':str(audit),'independent_audit_sha256':sha(audit),
                         'scientific_completion':False,'human_accuracy_claim':False}
    new(HERE/'completion_actual_v1.json',completion)
    indep=OUT/'independent_rq1_annotation_audit_v1/final_review_v2.json'
    assert read(indep)['status']=='FRESH106_AI_ANNOTATION_INDEPENDENT_REVIEW_PASS'
    annotations={}
    for cohort,count,folder,rev in [('legacy18',36,'legacy_rq1_review_v1','v1'),('new19',38,'new19_rq1_review_v1','v2'),('appendix16',32,'appendix16_rq1_review_v1','v1')]:
        p=OUT/folder/f'reviews_COMPLETE_{rev}.jsonl'
        assert len([l for l in p.read_text(encoding='utf-8').splitlines() if l.strip()])==count
        annotations[cohort]={'run_id':RUN.name,'complete':True,'review_count':count,'raw_files_verified':count,
            'witnesses_verified':True,'old_reviews_reused':False,'reviews_path':str(p),'reviews_sha256':sha(p),
            'independent_audit_path':str(indep),'independent_audit_sha256':sha(indep),'human_review_complete':False}
        new(HERE/f'annotation_{cohort}_actual_v1.json',annotations[cohort])
    b=read(HERE/'bindings_PENDING_v1.json')
    def bind(role,p,pointer=''):
        b['artifacts'][role]={'status':'ROOT_VERIFIED_ACTUAL','path':str(p),'sha256':sha(p)}
        if pointer:b['artifacts'][role]['json_pointer']=pointer
    base=RUN/'legacy18/report_final_v1'
    for role,name in {'legacy18.manifest':'manifest.json','legacy18.rq1':'rq1/condition_comparison.json',
                      'legacy18.rq3':'rq3_methods/rq3_methods.json','legacy18.rq5':'rq5/rq5_report.json',
                      'faults':'fault_reverification/summary.json'}.items():bind(role,base/name)
    bind('new19.manifest',RUN/'new19/machine_report/manifest.json')
    bind('new19.rq3',RUN/'new19/machine_report/summary.json')
    bind('new19.rq5',RUN/'new19/machine_report/summary.json','/rq5')
    bind('new19.rq1',OUT/'new19_rq1_review_v1/measurement_v2/condition_comparison.json')
    bind('new19.rq1_status',OUT/'new19_rq1_review_v1/measurement_v2/status.json')
    bind('appendix16.manifest',RUN/'rq1_appendix16/comparison/manifest.json')
    bind('appendix16.rq1',OUT/'appendix16_rq1_review_v1/measurement_v1/condition_comparison.json')
    bind('appendix16.rq1_status',OUT/'appendix16_rq1_review_v1/measurement_v1/status.json')
    bind('initialization.summary',OUT/'initialization_audit_v1/actual14_v1/summary.json')
    bind('completion',HERE/'completion_actual_v1.json')
    for cohort in annotations:bind('annotation.'+cohort,HERE/f'annotation_{cohort}_actual_v1.json')
    bind('supplement.p09b_actual_B3_prerequisite',OUT/'p09b_supplement_v1/actual_B3_prerequisite_v1.json')
    b['approval']={'approved':False,'authority':None}
    b['notes']=['Fresh raw and annotation bindings verified. Ablation outcome scoring and new answer AI review pending; this is not a final report binding.']
    new(HERE/'bindings_actual_base_v1.json',b)
    print(json.dumps({'bound_roles':sum(x['status']!='PENDING' for x in b['artifacts'].values()),'final_approved':False}))

if __name__=='__main__':main()
