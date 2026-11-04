"""Extract only request schema AST; do not import router/app or contact services."""
import ast
import hashlib
import json
from pathlib import Path
import socket
from unittest.mock import Mock,patch
import pydantic
from pydantic import BaseModel,ValidationError

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
SOURCE=ROOT/'services/orchestrator/router.py'
REQUESTS=ROOT/'outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    output=OUT/'reproduction_v1.json'
    if output.exists():raise SystemExit('Original reproduction retained; use a new version.')
    tree=ast.parse(SOURCE.read_text(encoding='utf-8-sig'),filename=str(SOURCE))
    nodes=[n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='TaskCreateRequest']
    assert len(nodes)==1
    assert all(isinstance(n,ast.AnnAssign) for n in nodes[0].body)
    node=nodes[0]
    namespace={'BaseModel':BaseModel}
    guard=Mock(side_effect=AssertionError('No network in AST request schema diagnostic'))
    with patch.object(socket.socket,'connect',guard):
        exec(compile(ast.Module(body=nodes,type_ignores=[]),str(SOURCE),'exec'),namespace)
        model=namespace['TaskCreateRequest']
        request=next(r for r in json.loads(REQUESTS.read_text(encoding='utf-8')) if r['case_id']=='P05A')
        variants={'explicit_null':{'query':request['query'],'spatial_context':None},'omitted':{'query':request['query']},'empty_object':{'query':request['query'],'spatial_context':{}}}
        rows=[]
        for name,payload in variants.items():
            try:
                parsed=model.model_validate(payload)
                rows.append({'variant':name,'payload':payload,'validated':True,'parsed_spatial_context':parsed.spatial_context,'model_fields_set':sorted(parsed.model_fields_set),'errors':[]})
            except ValidationError as exc:
                rows.append({'variant':name,'payload':payload,'validated':False,'errors':exc.errors(include_url=False)})
        assert rows[0]['validated'] is False and rows[0]['errors'][0]['type']=='dict_type'
        assert rows[1]['validated'] and rows[1]['parsed_spatial_context'] is None
        assert rows[2]['validated'] and rows[2]['parsed_spatial_context']=={}
        assert guard.call_count==0
        report={'scope':'READ_ONLY_AST_PYDANTIC_REPRODUCTION_NOT_API_EXECUTION','pydantic_version':pydantic.__version__,'source_path':str(SOURCE.relative_to(ROOT)).replace('\\','/'),'source_sha256':sha(SOURCE),'class_start_line':node.lineno,'class_source':ast.get_source_segment(SOURCE.read_text(encoding='utf-8-sig'),node),'input_source':str(REQUESTS.relative_to(ROOT)).replace('\\','/'),'input_source_sha256':sha(REQUESTS),'cases':rows,'cause':'Non-nullable annotation dict with default None. Pydantic validates an explicitly supplied None against dict and rejects it, while omitted field uses unvalidated default None. Empty dict satisfies dict annotation.','http_status_inferred_from_fastapi_validation':'422 is consistent with the observed live status; this script performs no HTTP call.','pipeline_scope':'Request-body validation precedes orchestrator, validator and spatial tool; no native GIS execution result is produced by this failure.','network_attempts':guard.call_count,'app_router_imported':False,'source_or_requests_modified':False,'proposed_fix_for_future_version':'If optional context is intentional, annotate spatial_context as dict | None = None, then separately validate supplied context content. Freeze/retest after source change; do not edit frozen request null to hide422.','followup_tests':['explicit null and omission yield same missing-reference behavior','empty dict remains accepted','wrong container type remains rejected','missing polygon yields NEEDS_USER_INPUT and spatial execution false after request parsing']}
        output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        print(json.dumps({'pydantic_version':pydantic.__version__,'variants':[{k:r[k] for k in ['variant','validated']} for r in rows],'network_attempts':guard.call_count},ensure_ascii=False))
if __name__=='__main__':main()
