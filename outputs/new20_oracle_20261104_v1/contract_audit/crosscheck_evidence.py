"""Independent local reread of persisted receipts/original FC; no DB/API/model."""
import hashlib
import json
import xml.etree.ElementTree as ET
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
BASE=HERE.parent
def load(p): return json.loads(p.read_text(encoding='utf-8'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def local(tag): return tag.split('}')[-1]
def child(e,name): return next((x for x in e if local(x.tag)==name),None)
def text(e,name):
    x=child(e,name); return x.text.strip() if x is not None and x.text else None

def main():
    ep=BASE/'evidence'; report=load(ep/'evidence_findings.json'); join=load(ep/'independent_claim_join.json'); sql=load(ep/'independent_attribute_sql_receipt.json')
    fc=load(ep/'original_fc_evidence.json'); original=ROOT/fc['source_ref']; root=ET.fromstring(original.read_bytes())
    attrs={text(e,'code'):e for e in root.iter() if local(e.tag)=='S100_FC_SimpleAttribute'}
    features={text(e,'code'):e for e in root.iter() if local(e.tag)=='S100_FC_FeatureType'}
    bindings={owner:[sub.attrib.get('ref') for e in node.iter() if local(e.tag)=='attributeBinding' for sub in e if local(sub.tag)=='attribute'] for owner,node in features.items()}
    checks=[]
    def check(name,ok,detail=None): checks.append({'check':name,'passed':bool(ok),'detail':detail})
    check('FC original hash matches evidence',sha(original)==fc['source_sha256'])
    check('SQL collector script hash',sha(ep/'independent_attribute_sql.py')==sql['script_sha256'])
    check('SQL receipt read only and no errors',sql['transaction_read_only']=='on' and not sql['errors'])
    current=sql['rows']['projection.s101_feature_current']; valid=sql['rows']['projection.s101_feature_valid']
    check('current and valid raw attributes identical',current==valid)
    byid={r['feature_instance_id']:r for r in current}
    for claim in join['attribute_checks']:
        row=byid[claim['feature_id']]; attr=claim['attribute']; node=attrs[attr]
        check(f"raw value {claim['feature_id']} {attr}",row['attributes'][attr]==claim['raw_value'])
        check(f"owner binding {claim['owner']} {attr}",attr in bindings[claim['owner']])
        check(f"type {attr}",text(node,'valueType')==claim['value_type'])
        check(f"definition {attr}",text(node,'definition')==claim['definition'])
    check('invented attr absent original FC and selected raw row','inventedDepthAttribute' not in attrs and 'inventedDepthAttribute' not in byid[518587]['attributes'] and 'inventedDepthAttribute' not in bindings['Wreck'])
    quote=join['dceg']['quote']; quoted=' '.join(quote.split()); extracted=' '.join(' '.join((ep/f'dceg_pdf_page_{i}.txt').read_text(encoding='utf-8') for i in [304,305,306,307]).split())
    check('DCEG direct quote in saved original-page extraction',quoted in extracted)
    check('DCEG original hash',sha(ROOT/join['dceg']['source']['path'])==join['dceg']['source']['sha256'])
    for c in report['cases']:
        check(f"human pending not result {c['case_id']}",c['human_review_status']=='HUMAN_PENDING' and not c['ready_for_final_scoring'] and not c['implementation_verified'])
        if c['case_id'][:3] in ('P05','P06','P08'): check(f"missing geometry hold {c['case_id']}",c['technical_status']=='HOLD')
        for w in c['source_witnesses']:
            path=ROOT/w['path']; check(f"witness SHA {c['case_id']} {path.name}",sha(path)==w['sha256'])
    spatial=load(BASE/'spatial/db_snapshot_receipt.json'); ref=spatial['reference_points'][0]
    check('3km point inside coverage and distance to boundary above3km',ref['coverage'][0]['reference_covered'] and ref['coverage'][0]['boundary_distance_m']>3000)
    check('5km boundary crossing confound exists',ref['coverage'][0]['boundary_distance_m']<5000)
    check('same reference radius counts source-bound only',[len(ref['radius_results'][str(r)]['rows']) for r in (1000,3000,5000)]==[0,3,13])
    result={'status':'AI_TECHNICAL_CROSSCHECK_NOT_HUMAN_APPROVAL','passed':all(x['passed'] for x in checks),'checks':checks,'limitations':['No new DB/API/model calls. Persisted SQL receipt integrity/content checked; database execution authenticity not independently re-executed.','DCEG PDF hash and extracted text checked; page visual review performed by evidence author, not repeated here.','P01B BLOCK versus source-only disclosed result remains human contract decision.','Geometry/GIS independent Oracle final artifact pending spatial agent.'],'inputs':[{'path':str(p.relative_to(ROOT)).replace('\\','/'),'sha256':sha(p)} for p in (ep/'evidence_findings.json',ep/'independent_claim_join.json',ep/'independent_attribute_sql_receipt.json',BASE/'spatial/db_snapshot_receipt.json',original)]}
    (HERE/'evidence_crosscheck.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'checks':len(checks),'passed':result['passed'],'failures':[c for c in checks if not c['passed']]},ensure_ascii=False))
if __name__=='__main__': main()
