"""Actual session wiring with all external graph/DB/model interfaces replaced."""
import hashlib
import json
import socket
import sys
from types import ModuleType, SimpleNamespace

import pytest

from research.marine_geollm_scie.runners import model_graph_session as session
from research.marine_geollm_scie.runners import production_graph_ablation as adapter
from research.marine_geollm_scie.runners import study_identity
from research.marine_geollm_scie.runners.ablation_profiles import configuration


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError('Model/DB/network forbidden in session wiring test')
    monkeypatch.setattr(socket.socket, 'connect', forbidden)


def setup_session(tmp_path, monkeypatch, *, ablation=True, graph_error=False):
    events = []
    output = tmp_path/'out'; output.mkdir()
    profile = tmp_path/'profile.json'
    profile.write_text(json.dumps({'ablation': configuration('without_postvalidation')} if ablation else {}))
    snapshot = tmp_path/'snapshot.json'; snapshot.write_text('{}')
    benchmark = tmp_path/'input.jsonl'; benchmark.write_text(json.dumps({'case_id':'TEST01','query':'native case','spatial_context':{},'equivalence_group':'native-one'})+'\n')
    monkeypatch.setattr(session,'require_profile',lambda *args: events.append('require_profile'))
    from research.marine_geollm_scie.runners import discovery_status_isolation
    def install_guard():
        events.append('install_discovery_guard')
        return SimpleNamespace(restore=lambda: events.append('restore_discovery_guard'))
    monkeypatch.setattr(discovery_status_isolation, 'install_discovery_status_touch_guard', install_guard)
    from research.marine_geollm_scie.runners import runtime_metadata_initialization
    def initialize_metadata(out, *, image_id=None):
        events.append('initialize_metadata')
        receipt = {'status':'INITIALIZED', 'duration_ms':1.0}
        (out/'runtime_metadata_initialization.json').write_text(json.dumps(receipt))
        return receipt
    monkeypatch.setattr(runtime_metadata_initialization, 'initialize_runtime_metadata', initialize_metadata)
    monkeypatch.setattr(study_identity,'expected_case_count',lambda *args: 1)
    scope = ModuleType('research.marine_geollm_scie.runners.graph_source_scope')
    scope.install=lambda *args: events.append('source_scope') or {'installed':True}
    monkeypatch.setitem(sys.modules,scope.__name__,scope)
    class Graph:
        async def ainvoke(self, state, config):
            events.append('original_graph_invoked')
            assert 'thread_id' in config['configurable']
            if graph_error:
                raise ValueError('controlled raw failure')
            return {'status':'COMPLETED','task_id':state['task_id']}
    graph_module=SimpleNamespace(orchestrator_graph=Graph(),cache=SimpleNamespace(vectorstore='old answer'))
    actual_import=session.importlib.import_module
    def import_graph(name,*args,**kwargs):
        if name=='services.orchestrator.graph':
            events.append('actual_graph_import_boundary')
            return graph_module
        return actual_import(name,*args,**kwargs)
    monkeypatch.setattr(session.importlib,'import_module',import_graph)
    class Controller:
        config=configuration('without_postvalidation')
        def configure_graph(self, graph):
            assert graph is graph_module
            events.append('configure_actual_graph')
        def manifest(self):
            return {'actual_graph':'services.orchestrator.graph.build_orchestrator_graph'}
        def begin_case(self,case_id,task_id):
            events.append('begin_case'); self.case_id=case_id; self.task_id=task_id
        def attach_observer(self,observer):
            events.append('attach_observer'); self.observer=observer
        def case_receipt(self):
            events.append('case_receipt')
            assert self.observer.complete
            return {'case_id':self.case_id,'task_id':self.task_id,'configuration_id':self.config['configuration_id'],
                    'instrumentation_complete':True,'leak_free':True,'disabled_component_reached':True,
                    'module_receipts':[{'hook':'checked'}]}
    def install(profile,snapshot):
        events.append('install_ablation')
        return Controller() if profile.get('ablation') else None
    monkeypatch.setattr(adapter,'install',install)
    class Observer:
        def __init__(self,task_id): self.complete=False; self.task_id=task_id
        def __enter__(self): events.append('observer_enter'); return self
        def __exit__(self,*args): self.complete=True; events.append('observer_exit')
        def result(self): return {'observed':True}
        def telemetry(self,final): return {'final_present':final is not None}
    monkeypatch.setattr(session,'ExecutionObserver',Observer)
    # This fake coroutine does not suspend; avoid Windows event loop socketpair.
    def drive(coroutine):
        try: coroutine.send(None)
        except StopIteration as done: return done.value
        raise AssertionError('Unexpected asynchronous external operation')
    monkeypatch.setattr(session.asyncio,'run',drive)
    monkeypatch.setattr(session.signal,'SIGALRM',14,raising=False)
    monkeypatch.setattr(session.signal,'alarm',lambda *args:None,raising=False)
    monkeypatch.setattr(session.signal,'signal',lambda *args:None)
    monkeypatch.setattr(session,'observable',lambda value:value)
    monkeypatch.setattr(session,'extract_artifacts',lambda final:{'artifact_marker':True})
    return output,benchmark,profile,snapshot,events,graph_module


@pytest.mark.parametrize('graph_error',[False,True])
def test_session_ablation_receipt_covers_success_and_raw_failure(tmp_path,monkeypatch,graph_error):
    out,benchmark,profile,snapshot,events,graph=setup_session(tmp_path,monkeypatch,graph_error=graph_error)
    session.main(benchmark,out,profile,snapshot)
    row=json.loads((out/'production_rows.jsonl').read_text())
    assert row['status']==('GRAPH_ERROR' if graph_error else 'GRAPH_RETURNED')
    if graph_error:
        assert row['error_type']=='ValueError'
        assert row['error_diagnostic']['diagnostic_complete'] is True
        assert 'controlled raw failure' not in json.dumps(row)
    assert row['configuration_id']=='without_postvalidation'
    assert row['execution_kind']=='MODULE_ABLATION'
    assert row['equivalence_group']=='native-one'
    assert row['ablation_receipt']['case_id']==row['case_id']
    assert row['ablation_receipt']['task_id']==row['initial_state']['task_id']
    assert events.index('source_scope')<events.index('install_ablation')<events.index('configure_actual_graph')
    assert events.index('initialize_metadata') < events.index('source_scope') < events.index('install_ablation')
    assert events.index('initialize_metadata') < events.index('actual_graph_import_boundary')
    assert events.index('begin_case')<events.index('attach_observer')<events.index('observer_enter')
    assert events.index('observer_exit')<events.index('case_receipt')
    assert (out/'ablation_manifest.json').exists()
    assert json.loads((out/'current_case.json').read_text())['case_id']=='SESSION_COMPLETE'
    assert graph.cache.vectorstore is None
    assert events.index('require_profile') < events.index('install_discovery_guard') < events.index('source_scope')
    assert events[-1] == 'restore_discovery_guard'
    warmup=json.loads((out/'warmup.json').read_text())
    metadata=warmup['runtime_metadata_initialization']
    assert metadata['included_in_warmup_latency'] is True
    assert metadata['receipt_sha256']==hashlib.sha256((out/'runtime_metadata_initialization.json').read_bytes()).hexdigest()


def test_regular_p1_session_has_no_ablation_mutation_or_columns(tmp_path,monkeypatch):
    out,benchmark,profile,snapshot,events,graph=setup_session(tmp_path,monkeypatch,ablation=False)
    session.main(benchmark,out,profile,snapshot)
    row=json.loads((out/'production_rows.jsonl').read_text())
    assert row['status']=='GRAPH_RETURNED'
    assert row['comparison_condition']=='actual production graph with its own prompts and budgets; not planning-baseline equivalent'
    assert not {'configuration_id','execution_kind','ablation_receipt'} & row.keys()
    assert not (out/'ablation_manifest.json').exists()
    assert 'configure_actual_graph' not in events and 'attach_observer' not in events
    assert row['execution_observation']=={'observed':True}
    assert row['reliability_telemetry']=={'final_present':True}


def test_discovery_guard_restored_when_initialization_fails(tmp_path, monkeypatch):
    out, benchmark, profile, snapshot, events, graph = setup_session(tmp_path, monkeypatch)
    scope = sys.modules['research.marine_geollm_scie.runners.graph_source_scope']
    def fail(*args):
        raise RuntimeError('initialization failure')
    scope.install = fail
    with pytest.raises(RuntimeError, match='initialization failure'):
        session.main(benchmark, out, profile, snapshot)
    assert events[-1] == 'restore_discovery_guard'
    assert not (out / 'production_rows.jsonl').exists()


def test_metadata_failure_stops_before_graph_and_case_observation(tmp_path, monkeypatch):
    out, benchmark, profile, snapshot, events, graph = setup_session(tmp_path, monkeypatch)
    from research.marine_geollm_scie.runners import runtime_metadata_initialization
    def fail(*args, **kwargs):
        raise RuntimeError('metadata setup rejected')
    monkeypatch.setattr(runtime_metadata_initialization, 'initialize_runtime_metadata', fail)
    with pytest.raises(RuntimeError, match='metadata setup rejected'):
        session.main(benchmark, out, profile, snapshot)
    assert 'actual_graph_import_boundary' not in events
    assert 'observer_enter' not in events
    assert events[-1] == 'restore_discovery_guard'
    assert not (out/'production_rows.jsonl').exists()
