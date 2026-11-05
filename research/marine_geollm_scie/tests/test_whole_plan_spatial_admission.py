import copy
from types import SimpleNamespace

from research.marine_geollm_scie.baselines.v2_runtime import validator_for
from research.marine_geollm_scie.runners.matched_branches import freeze_initial, run_branches
from research.marine_geollm_scie.runners.eight_fault_recovery import detect
from research.marine_geollm_scie.runners.expanded_fault_runner import native_codes


QUERY = 'Find Obstruction within 3 km and explain its definition.'


def plan(spatial=False):
    calls=[{'tool_id':'catalogue.search','arguments':{'term':'Obstruction','analysis_type':'public_catalogue_document_lookup'}}]
    if spatial:
        calls.append({'tool_id':'spatial.query','arguments':{'analysis_type':'feature_search_by_radius',
             'feature_types':['Obstruction'],'reference_geometry':'POINT(129 35)','crs':'EPSG:4326','radius_m':3000,'relation':'dwithin'}})
    return {'action':'search','intent':'spatial_search','spatial_relation':'dwithin',
            'target_features':['Obstruction'],'attributes':[],'tool_calls':calls,'evidence_refs':[],'answer':''}


def validator(monkeypatch):
    from services.orchestrator import execution_validator as native
    from research.marine_geollm_scie.runners import eight_fault_recovery
    # Isolate the whole-plan admission from the independently tested native
    # bindings; a true fixture here is never reported as an actual GIS result.
    monkeypatch.setattr(native, 'validate_execution_context', lambda qec,**kwargs:qec)
    monkeypatch.setattr(native, 'is_execution_authorized', lambda qec:True)
    monkeypatch.setattr(eight_fault_recovery, 'is_execution_authorized', lambda qec:True)
    return validator_for(SimpleNamespace(reference_geometries={}), query=QUERY)


def test_document_subtask_approval_does_not_approve_missing_spatial_task(monkeypatch):
    check=validator(monkeypatch)
    candidate=plan();before=copy.deepcopy(candidate)
    result=detect(candidate,check,query=QUERY)
    assert result['subtask_validator_authorized'] is True
    assert result['invalid'] is True
    assert native_codes(result)==['REQUESTED_SPATIAL_TOOL_MISSING']
    assert result['plan_obligation_validation']['grants_execution_authority'] is False
    assert candidate==before


def test_composite_document_and_spatial_subtasks_remain_allowed(monkeypatch):
    result=detect(plan(spatial=True),validator(monkeypatch),query=QUERY)
    assert result['subtask_validator_authorized'] is True
    assert result['invalid'] is False
    assert native_codes(result)==[]


def test_paired_branches_keep_b3_b4_control_but_p0_h_require_whole_plan(monkeypatch,tmp_path):
    check=validator(monkeypatch)
    initial=tmp_path/'initial.json'
    freeze_initial(initial,case_id='tool-admission-fixture',repeat=0,plan=plan(),generation={})
    rows=run_branches(initial,tmp_path/'branches',query=QUERY,validator=check,
        reviewer=lambda candidate:{'plan':candidate,'call':{'status':'fixture'}},executor=lambda candidate:{'receipts':[]})
    by_method={r['method']:r for r in rows}
    for method in ('B3','B4'):
        assert by_method[method]['execution_callback_invoked'] is True
    for method in ('P0','H'):
        row=by_method[method]
        assert row['subtask_validator_authorized'] is True
        assert row['validator_authorized'] is False
        assert row['status']=='VALIDATOR_BLOCKED'
        assert row['execution_callback_invoked'] is False
        assert row['plan_obligation_validation']['blockers']==['REQUESTED_SPATIAL_TOOL_MISSING']
