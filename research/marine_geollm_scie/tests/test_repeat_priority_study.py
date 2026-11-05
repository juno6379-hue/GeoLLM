import json
from pathlib import Path

import pytest

from research.marine_geollm_scie.runners import repeat_priority_study as runner
from research.marine_geollm_scie.tests.test_k5_readiness_review import write_engineering_review


def add_reviewed_k1_fixture(config, tmp_path, monkeypatch):
    """Keep real review validation while isolating model/DB collection work."""
    k1 = tmp_path/'k1'; k1.mkdir()
    runner.write(k1/'contract.json', {'version': 'priority_full_development_k1.v1'})
    evidence = k1/'fixture_observations.jsonl'
    evidence.write_text('{"case_id":"fixture","status":"MODEL_ERROR"}\n')
    collection = {'artifact_hashes': {str(evidence): runner.sha(evidence)}}
    review, record = write_engineering_review(k1, collection, evidence)
    config.update(k1=str(k1), k1_artifact_hashes=collection['artifact_hashes'],
        k1_engineering_review={'path': str(review), 'sha256': runner.sha(review), 'scope': record['scope']},
        frozen_hashes={str(p): runner.sha(p) for p in (review, evidence, k1/'contract.json')})
    monkeypatch.setattr(runner, 'verify_collection', lambda run, _: collection
                        if run == k1 else pytest.fail('Unexpected source K1'))


def test_exact_full_cohort_keeps_failures_and_rejects_duplicates():
    data=[{'case_id':'A','method':m,'status':'MODEL_ERROR'} for m in runner.METHODS]
    runner.membership(data,['A'],runner.METHODS)
    with pytest.raises(ValueError): runner.membership(data[:-1],['A'],runner.METHODS)
    with pytest.raises(ValueError): runner.membership(data+[data[0]],['A'],runner.METHODS)
    with pytest.raises(ValueError): runner.membership(data,['A','A'],runner.METHODS)


def test_holdout_rejected_before_file_read():
    with pytest.raises(ValueError,match='holdout'):
        runner.read('unused_holdout_directory/not_present.json')


def configuration(tmp_path):
    c=dict(version=runner.VERSION,repeats=5,expected_per_repeat=runner.EXPECTED,k1_included=False,
           cohorts={},faults='faults',measurement_contract='measurement',rq3_contract='rq3')
    for name,size in [('legacy18',18),('new19',19),('appendix16',16)]:
        c['cohorts'][name]={'case_ids':[f'{name}_{i}' for i in range(size)],
            **{key:str(tmp_path/name/key) for key in ('baseline_profile','model_profile','snapshot','inputs','benchmark')}}
    return c


def test_stage_schedule_fresh_full_scope_no_profile_or_seed_rewrite(tmp_path,monkeypatch):
    c=configuration(tmp_path)
    monkeypatch.setattr(runner,'sha',lambda p:'a'*64)
    stages=runner.stages(c,tmp_path/'external_run')
    assert len(stages)==12
    assert sum(module.endswith('.launch_model_graph') for _,module,_ in stages)==2
    assert sum(module.endswith('.eight_method_runner') for _,module,_ in stages)==2
    assert sum(module.endswith('.controlled_ablation') for _,module,_ in stages)==2
    assert any(module.endswith('.supplemental_rq1_runner') for _,module,_ in stages)
    assert any(module.endswith('.rq3_execution_faults') for _,module,_ in stages)
    assert all('--seed' not in args for _,_,args in stages)
    for _,_,args in stages:
        assert '--output' in args
        assert Path(args[args.index('--output')+1]).is_relative_to(tmp_path/'external_run')


def test_aggregate_1480_new_main_rows_and_does_not_claim_accuracy(tmp_path,monkeypatch):
    c=configuration(tmp_path)
    for repeat in range(1,6):
        for cohort in ('legacy18','new19'):
            p=tmp_path/f'repeat_{repeat}'/cohort/'comparison'
            p.mkdir(parents=True)
            data=[dict(case_id=cid,method=method,status='MODEL_ERROR' if repeat==5 else 'COMPLETED',
                emitted_answer='same' if repeat<5 else 'different',raw_artifact_sha256='a'*64)
                for cid in c['cohorts'][cohort]['case_ids'] for method in runner.METHODS]
            (p/'observations.jsonl').write_text('\n'.join(json.dumps(row) for row in data),encoding='utf8')
    monkeypatch.setattr(runner,'verify_collection',lambda *_:dict(total_observations=757))
    summary=runner.aggregate(tmp_path,c)
    assert summary['observed_total']==3785 and summary['main_observations']==1480
    assert summary['fault_recovery_observations']==1035 and summary['ablation_observations']==1110
    assert summary['appendix_observations']==160 and summary['sql_diagnostics']==40
    assert len(summary['repeat_variability'])==296
    assert all(item['distinct_answers']==2 for item in summary['repeat_variability'])
    assert summary['accuracy'] is None and summary['scientific_completion'] is False


def test_failed_execution_preserves_lock_and_does_not_restart(tmp_path,monkeypatch):
    from research.marine_geollm_scie.runners import repeat_experiment
    c=configuration(tmp_path);out=tmp_path/'run';out.mkdir()
    add_reviewed_k1_fixture(c, tmp_path, monkeypatch)
    (tmp_path/'outputs').mkdir()
    runner.write(out/'contract.json',c)
    runner.write(out/'status.json',dict(status='PREPARED_NOT_EXECUTED',
        contract_sha256=runner.sha(out/'contract.json'),completed_repeats=[]))
    monkeypatch.setattr(runner,'ROOT',tmp_path)
    monkeypatch.setattr(runner,'check_frozen',lambda _:None)
    monkeypatch.setattr(repeat_experiment,'require_no_active_research',lambda:None)
    monkeypatch.setattr(repeat_experiment,'require_models',lambda _:None)
    def failed(*args): raise RuntimeError('reproduced fixture failure')
    monkeypatch.setattr(runner,'stages',failed)
    with pytest.raises(RuntimeError,match='fixture failure'): runner.execute(out)
    state=runner.read(out/'status.json')
    assert state['status']=='STOPPED_PRESERVED_REQUIRES_REVIEW'
    assert state['automatic_restart_allowed'] is False
    assert all((tmp_path/'outputs'/name).exists() for name in
               ('rq_complete_active.lock','eight_comparison_active.lock','scie_repeat_active.lock'))
    with pytest.raises(ValueError,match='No resume'): runner.execute(out)


def test_second_lock_conflict_does_not_remove_foreign_lock(tmp_path,monkeypatch):
    c=configuration(tmp_path);out=tmp_path/'run';out.mkdir()
    add_reviewed_k1_fixture(c, tmp_path, monkeypatch)
    locks=tmp_path/'outputs';locks.mkdir()
    foreign=locks/'eight_comparison_active.lock';foreign.write_text('foreign')
    runner.write(out/'contract.json',c)
    runner.write(out/'status.json',dict(status='PREPARED_NOT_EXECUTED',
        contract_sha256=runner.sha(out/'contract.json'),completed_repeats=[]))
    monkeypatch.setattr(runner,'ROOT',tmp_path)
    monkeypatch.setattr(runner,'check_frozen',lambda _:None)
    with pytest.raises(FileExistsError): runner.execute(out)
    assert foreign.read_text()=='foreign'
    assert not (locks/'rq_complete_active.lock').exists()


def test_k1_cannot_be_counted_as_first_repeat(tmp_path):
    c=configuration(tmp_path);c['k1_included']=True
    runner.write(tmp_path/'contract.json',c)
    runner.write(tmp_path/'status.json',dict(status='PREPARED_NOT_EXECUTED',
        contract_sha256=runner.sha(tmp_path/'contract.json'),completed_repeats=[]))
    with pytest.raises(ValueError,match='full K5'):runner.execute(tmp_path)


def test_shared_k1_k5_engine_checks_before_after_and_verifies_gate(tmp_path,monkeypatch):
    events=[]
    monkeypatch.setattr(runner,'stages',lambda *_:[('one','module.one',['a']),('two','module.two',['b'])])
    monkeypatch.setattr(runner,'check_frozen',lambda _:events.append('check'))
    monkeypatch.setattr(runner,'verify_collection',lambda *_:dict(total_observations=757,sql_diagnostics=8))
    gate=runner.collect_once({},tmp_path,lambda name,module,args:events.append(name))
    assert events==['check','one','check','check','two','check']
    assert gate['total_observations']==757
    assert runner.read(tmp_path/'collection_gate.json')==gate


def test_shared_engine_does_not_continue_after_child_failure(tmp_path,monkeypatch):
    events=[]
    monkeypatch.setattr(runner,'stages',lambda *_:[('one','module.one',[]),('two','module.two',[])])
    monkeypatch.setattr(runner,'check_frozen',lambda _:None)
    def stage(name,*_):
        events.append(name)
        raise RuntimeError('failed')
    with pytest.raises(RuntimeError):runner.collect_once({},tmp_path,stage)
    assert events==['one']
    assert not (tmp_path/'collection_gate.json').exists()


def test_k5_uses_actual_k1_derived_fault_contract_not_old_constant(tmp_path,monkeypatch):
    k1=tmp_path/'k1';k1.mkdir()
    old=tmp_path/'benchmark18';old.mkdir();runner.write(old/'manifest.json',{})
    new=tmp_path/'benchmark19';new.mkdir();runner.write(new/'manifest.json',{})
    (new/'inputs').mkdir();(new/'appendix_rq1_16/inputs').mkdir(parents=True)
    measurement=tmp_path/'measurement.json';runner.write(measurement,{})
    faults=tmp_path/'new_derived_faults';faults.mkdir();runner.write(faults/'manifest.json',{})
    rq3=k1/'legacy18/rq3_contract';rq3.mkdir(parents=True);runner.write(rq3/'manifest.json',{})
    config={'version':'priority_full_development_k1.v1','faults':str(faults.resolve()),
        'measurement_contract':str(measurement.resolve()),'rq3_contract':str(rq3.resolve()),
        'cohorts':{},'frozen_hashes':{}}
    for name,relative,benchmark,size in [('legacy18','legacy18',old,18),('new19','new19',new/'inputs',19),
                                        ('appendix16','rq1_appendix16',new/'appendix_rq1_16/inputs',16)]:
        p=k1/relative/'profiles';p.mkdir(parents=True)
        snapshot=tmp_path/(name+'_snapshot.json');runner.write(snapshot,{})
        pin={'path':str(snapshot.resolve()),'sha256':runner.sha(snapshot)}
        common={'contains_gold_answers':False,'snapshot_manifest':pin}
        baseline=dict(common,model='model',model_digest='digest',temperature=0,seed=42,context_tokens=4096,
                      generation_budget_per_condition={'max':768})
        model=dict(common,model_digests={'model':'digest'})
        runner.write(p/'baseline_profile.json',baseline);runner.write(p/'model_profile.json',model)
        ids=[f'{name}{i}' for i in range(size)]
        inputs=p/'common_inputs.jsonl';inputs.write_text('\n'.join(json.dumps({'case_id':cid}) for cid in ids))
        config['cohorts'][name]=dict(case_ids=ids,baseline_profile=str((p/'baseline_profile.json').resolve()),
            model_profile=str((p/'model_profile.json').resolve()),snapshot=str(snapshot.resolve()),
            inputs=str(inputs.resolve()),benchmark=str(benchmark.resolve()))
    runner.write(k1/'contract.json',config)
    runner.write(k1/'status.json',{'status':'COLLECTED_PENDING_RAW_ANNOTATION_AND_REPORT',
                                  'contract_sha256':runner.sha(k1/'contract.json')})
    monkeypatch.setattr(runner,'OLD',old);monkeypatch.setattr(runner,'NEW',new)
    monkeypatch.setattr(runner,'FAULTS',tmp_path/'obsolete_DO_NOT_READ')
    monkeypatch.setattr(runner,'check_frozen',lambda _:None)
    evidence=k1/'fixture_observations.jsonl';evidence.write_text('{"status":"MODEL_ERROR"}\n')
    collection={'artifact_hashes':{str(evidence):runner.sha(evidence)}}
    review,_=write_engineering_review(k1,collection,evidence)
    monkeypatch.setattr(runner,'verify_collection',lambda *_:collection)
    result=runner.prepare(k1,tmp_path/'k5')
    assert result['faults']==str(faults.resolve())
    assert str(faults/'manifest.json') in result['frozen_hashes']
    assert not any('obsolete_DO_NOT_READ' in name for name in result['frozen_hashes'])
    assert result['k1_engineering_review']['sha256']==runner.sha(review)
    assert result['frozen_hashes'][str(evidence)]==runner.sha(evidence)
