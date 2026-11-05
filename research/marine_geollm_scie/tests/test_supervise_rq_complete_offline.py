"""Master stage/CLI contracts and mutation stops; no child process is started."""
import hashlib
import json
import socket
import sys
from pathlib import Path
from types import ModuleType

import pytest

from research.marine_geollm_scie.runners import supervise_rq_complete as master
from research.marine_geollm_scie.runners import binding_snapshot

FLAGS={
    'supervise_development_k1':{'--output','--snapshot-output'},
    'freeze_new20_sources':{'--parent','--output'},
    'prepare_new20_profiles':{'--snapshot','--output','--study-manifest','--baseline-template','--model-template'},
    'launch_model_graph':{'--snapshot','--profile','--benchmark','--output'},
    'eight_method_runner':{'--profile','--benchmark','--inputs','--p1-rows','--output','--execute'},
    'report_new20_methods':{'--run','--contract','--output'},
    'supplemental_rq1_runner':{'--profile','--benchmark','--inputs','--output','--execute'},
    'controlled_ablation':{'--base-profile','--snapshot','--benchmark','--output','--gold-sha256','--evaluation-contract-sha256','--budget-sha256','--execute'},
}


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def forbidden(*args,**kwargs):raise AssertionError('Offline master test cannot access a network')
    monkeypatch.setattr(socket.socket,'connect',forbidden)


def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def write(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value),encoding='utf8')


def prepare(tmp_path,monkeypatch,*,mutation=None):
    protocol=json.loads(master.PROTOCOL.read_text(encoding='utf8'))
    monkeypatch.setattr(master,'ROOT',tmp_path)
    old=tmp_path/'synthetic_old';new=tmp_path/'synthetic_new'
    monkeypatch.setattr(master,'OLD',old);monkeypatch.setattr(master,'NEW',new)
    write(old/'manifest.json',{'synthetic':True});write(new/'manifest.json',{'synthetic':True})
    protocol_path=tmp_path/'protocol.json';write(protocol_path,protocol);monkeypatch.setattr(master,'PROTOCOL',protocol_path)
    (tmp_path/'outputs').mkdir()
    runtime=tmp_path/'runtime.py';runtime.write_text('fixed')
    parent_pin={'relations':[],'files':[{'path':'runtime.py','sha256':digest(runtime)}]}
    ids=[f'TEST_{i:02d}' for i in range(19)]
    (new/'inputs').mkdir()
    (new/'inputs/queries.jsonl').write_text(''.join(json.dumps({'case_id':key,'query':key})+'\n' for key in ids))
    write(new/'inputs/manifest.json',{'synthetic':True})
    write(new/'appendix_rq1_16/inputs/manifest.json',{'synthetic':True})
    checked=[]
    def verify(manifest,parent):
        checked.append(str(parent))
        for entry in manifest['files']:
            if digest(tmp_path/entry['path'])!=entry['sha256']:
                raise ValueError('Frozen source mutated')
    monkeypatch.setattr(binding_snapshot,'verify_files',verify)
    report=ModuleType('research.marine_geollm_scie.runners.report_eight');report.verify_raw=lambda *args:None
    monkeypatch.setitem(sys.modules,report.__name__,report)
    gate=ModuleType('research.marine_geollm_scie.reliability.research_release_gate')
    gate.report_gate=lambda **kwargs:{'observation_comparison_complete':len(kwargs['observations'])==152}
    monkeypatch.setitem(sys.modules,gate.__name__,gate)
    calls=[]
    class Child:
        pid=12345
        def __init__(self,command,**kwargs):
            assert kwargs['cwd']==tmp_path
            name=command[command.index('-m')+1].rsplit('.',1)[-1]
            args=command[command.index('-m')+2:]
            assert {arg for arg in args if arg.startswith('--')}==FLAGS[name]
            params={};position=0
            while position<len(args):
                key=args[position]
                if key=='--execute':params[key]=True;position+=1
                else:params[key]=args[position+1];position+=2
            calls.append((name,params))
            out=Path(params['--output']);out.mkdir(parents=True,exist_ok=True)
            if name=='supervise_development_k1':
                write(out/'status.json',{'status':'COLLECTED_PENDING_RQ1_ANNOTATION_AND_FINAL_REPORT'})
                for file in ('baseline_profile.json','model_profile.json','common_inputs.jsonl'):write(out/'profiles'/file,{'synthetic':True})
                write(Path(params['--snapshot-output'])/'snapshot_manifest.json',parent_pin)
            elif name=='freeze_new20_sources':write(out/'snapshot_manifest.json',parent_pin)
            elif name=='prepare_new20_profiles':
                for file in ('baseline_profile.json','model_profile.json','common_inputs.jsonl'):write(out/file,{'synthetic':True})
            elif name=='eight_method_runner':
                write(out/'manifest.json',{'execution_identity':{},'benchmark_sha256':'fixed'})
                rows=[{'case_id':key,'method':m} for key in ids for m in ('B0','B1','B2','B3','B4','P0','H','P1')]
                (out/'observations.jsonl').write_text(''.join(json.dumps(row)+'\n' for row in rows))
            if mutation=='source' and name=='freeze_new20_sources':runtime.write_text('mutated during child freeze')
            if mutation=='protocol' and name=='supervise_development_k1':protocol_path.write_text(protocol_path.read_text()+'\n')
        def wait(self):return 0
    monkeypatch.setattr(master.subprocess,'Popen',Child)
    return calls,checked,protocol


def test_expected_757_plus_8_and_all_child_cli_bindings(tmp_path,monkeypatch):
    calls,checked,protocol=prepare(tmp_path,monkeypatch)
    observed=sum(value.get('observations',0) for value in protocol['cohorts'].values())
    assert observed==protocol['expected_method_observations']==757
    assert protocol['cohorts']['silent_spatial_failure_diagnostics']['independent_sql_cases']==8
    result=master.run(tmp_path/'run',tmp_path/'legacy_snapshot',tmp_path/'new_snapshot')
    assert result['status']=='COLLECTED_PENDING_RAW_ANNOTATION_AND_REPORT'
    assert result['scientific_completion'] is False
    assert [name for name,params in calls]==[
        'supervise_development_k1','freeze_new20_sources','prepare_new20_profiles','prepare_new20_profiles',
        'launch_model_graph','eight_method_runner','report_new20_methods','supplemental_rq1_runner','controlled_ablation','controlled_ablation']
    assert len(checked)>=14
    assert not (tmp_path/'outputs/rq_complete_active.lock').exists()


@pytest.mark.parametrize('mutation',['source','protocol'])
def test_source_or_contract_change_stops_before_new_model_stage(tmp_path,monkeypatch,mutation):
    calls,checked,protocol=prepare(tmp_path,monkeypatch,mutation=mutation)
    with pytest.raises(ValueError):master.run(tmp_path/'run',tmp_path/'legacy_snapshot',tmp_path/'new_snapshot')
    status=json.loads((tmp_path/'run/status.json').read_text())
    assert status['status']=='STOPPED_PRESERVED_REQUIRES_REVIEW' and status['lock_retained']
    assert (tmp_path/'outputs/rq_complete_active.lock').exists()
    assert (tmp_path/'run/legacy18/status.json').exists()
    assert 'launch_model_graph' not in [name for name,params in calls]
