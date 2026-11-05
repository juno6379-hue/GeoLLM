"""Actual isolated spatial execution smoke checks; no LLM or holdout access."""
import json
from pathlib import Path
from .binding_snapshot import verify_files
from .graph_source_scope import install


def main():
    folder=Path('/research_snapshot')
    snapshot=json.loads((folder/'snapshot_manifest.json').read_text())
    verify_files(snapshot,folder);installation=install(snapshot,folder)
    from services.orchestrator.spatial_task_execution import execute_spatial_task
    base={'geometry':'POINT(128.922636 35.027967)','crs':'EPSG:4326','base_location':'명시 좌표'}
    polygon={'geometry':'POLYGON((128.9 35.02,128.94 35.02,128.94 35.05,128.9 35.05,128.9 35.02))','crs':'EPSG:4326'}
    cases=[('nearest','주어진 기준점에서 가장 가까운 Obstruction 3개를 찾아줘',base,True),
           ('area','선택한 영역과 교차하는 Obstruction을 찾아줘',polygon,True),
           ('composite','주어진 기준점 2km 이내 AnchorageArea와 RestrictedArea를 각각 찾아 비교해줘',base,True),
           ('outside','주어진 기준점에서 가장 가까운 Obstruction 3개를 찾아줘',dict(base,geometry='POINT(131.87 37.24)'),False),
           ('missing_area','선택한 영역과 교차하는 Obstruction을 찾아줘',{},False),
           ('navigation','부산청 항로표지 원천 목록 내의 가장 가까운 등대 3개를 찾아줘',base,True)]
    results=[]
    for name,query,context,expected in cases:
        result=execute_spatial_task({'query':query,'task_id':'priority-source-probe-'+name,'spatial_context':context})
        executed=bool(result and result.get('search_execution',{}).get('sql_executed') is True)
        observed=(result or {}).get('structured_result',{})
        passed=result is not None and executed==expected
        if expected:passed=passed and result.get('status')=='COMPLETED' and all(s.get('status')=='COMPLETED' for s in observed.get('subtasks',[]))
        else:passed=passed and all((result or {}).get('search_execution',{}).get(k) is False for k in ('execution_attempted','execution_started','tool_called','sql_executed'))
        results.append({'case':name,'query':query,'input_geometry':context,'expected_execution':expected,'passed':passed,'result':result})
    payload={'status':'PASS' if all(r['passed'] for r in results) else 'FAIL','installation':installation,'model_calls':0,'holdout_used':False,'cases':results}
    Path('/out/priority_source_probe.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2,default=str),encoding='utf8')
    print(json.dumps({'status':payload['status'],'cases':[{'case':r['case'],'passed':r['passed'],'status':(r['result'] or {}).get('status')} for r in results]}))
    raise SystemExit(0 if payload['status']=='PASS' else 1)


if __name__=='__main__':main()
