import pytest
import yaml

from services.orchestrator.coverage_explanation import ROOT, explain_coverage_failure
from shared.schemas.agent import DataBinding, ExecutionSlots, PlanStatus, QueryExecutionContext


def request():
    return QueryExecutionContext(request_id='coverage-explanation', task_id='coverage-explanation',
        original_query='부산항 obstruction 3km', readiness=PlanStatus.BLOCKED_DATA,
        blockers=['BLOCKED_DATA: DATA_COVERAGE_UNVERIFIED'],
        slots=ExecutionSlots(location_text='부산항', crs='EPSG:4326',
            reference_geometry='POINT(128.922636 35.027967)', distance_m=3000,
            target_features=['Obstruction']),
        data_bindings=[DataBinding(dataset_id='GBENC_S101_feature',
            relation='projection.s101_feature_current', geometry_column='geometry', srid=4326)])


def test_original_boundary_distance_is_never_reported_as_an_object():
    qec = request(); before = qec.model_dump()
    text, diagnostic = explain_coverage_failure(qec, 'DATA_COVERAGE_UNVERIFIED')
    boundary, = diagnostic['registered_source_boundaries']
    assert 7050 < boundary['boundary_distance_m_approx'] < 7070
    assert boundary['query_intersects_boundary_domain'] is False
    assert boundary['target_inventory_registered'] is False
    assert diagnostic['object_count'] is None and diagnostic['nearest_object_distance_m'] is None
    assert diagnostic['execution_authorized'] is False
    assert '7.06km' in text and '이 거리는 장애물까지의 거리가 아닙니다' in text
    assert '3km' in text and '있는지 없는지는 확인하지 못했습니다' in text
    assert qec.model_dump() == before


@pytest.mark.parametrize('geometry,crs', [('POINT(0 0)','EPSG:3857'), (None,'EPSG:4326'), ('invalid','EPSG:4326')])
def test_missing_or_invalid_geometry_never_fabricates_a_distance(geometry, crs):
    qec = request(); qec.slots.reference_geometry = geometry; qec.slots.crs = crs
    text, diagnostic = explain_coverage_failure(qec, 'DATA_COVERAGE_UNVERIFIED')
    assert not diagnostic['registered_source_boundaries']
    assert '7.06' not in text and diagnostic['object_count'] is None


def test_changed_registered_asset_does_not_supply_a_boundary(tmp_path):
    registry = yaml.safe_load((ROOT/'data/spatial_layer_registry.yaml').read_text(encoding='utf8'))
    contract = registry['layers']['GBENC_S101_feature']['corpus_contract']
    asset = tmp_path/contract['source_asset']; asset.parent.mkdir(parents=True); asset.write_text('{}')
    (tmp_path/'data/spatial_layer_registry.yaml').write_text(yaml.safe_dump(registry))
    text, diagnostic = explain_coverage_failure(request(), 'DATA_COVERAGE_UNVERIFIED', root=tmp_path)
    assert not diagnostic['registered_source_boundaries'] and '7.06' not in text


def test_inside_reference_is_not_mislabelled_outside():
    qec = request(); qec.slots.reference_geometry = 'POINT(129.1 35.1)'
    text, diagnostic = explain_coverage_failure(qec, 'DATA_COVERAGE_UNVERIFIED')
    assert diagnostic['registered_source_boundaries'][0]['query_fully_in_boundary_domain'] is True
    assert '겹치지 않습니다' not in text
    assert 'Obstruction 대상도 아직 등록되지 않았습니다' in text


def test_radius_failure_surface_preserves_null_results_and_no_execution(monkeypatch):
    from services.orchestrator import s101_radius_execution as radius
    qec = request()
    monkeypatch.setattr(radius, 'prepare_radius_request', lambda state: (qec, {}, {}, {}))
    def deny(context):
        context.provenance['spatial_preflight'] = {'execution_attempted':False,'execution_started':False,'tool_called':False,'sql_executed':False}
        raise radius.RadiusProblem('BLOCKED_DATA','DATA_COVERAGE_UNVERIFIED','old generic text')
    monkeypatch.setattr(radius, '_preflight_spatial_scope', deny)
    monkeypatch.setattr(radius, '_fetch_result', lambda *args: pytest.fail('Blocked query executed'))
    result = radius.execute_radius_request({'task_id':'coverage-explanation','query':'부산항 obstruction 3km',
        'spatial_context': {'geometry':'POINT(128.922636 35.027967)','crs':'EPSG:4326','buffer_distance':3000}})
    assert '7.06km' in result['answer_text']
    assert result['structured_result']['count'] is None
    assert result['structured_result']['coverage_diagnostic']['nearest_object_distance_m'] is None
    assert not any(result['structured_result']['search_execution'].values())


def test_general_gate_uses_same_non_execution_explanation():
    from services.orchestrator.execution_validator import execution_gate_failure
    result = execution_gate_failure({'task_id':'coverage-explanation'}, request())['final_dict']
    assert '7.06km' in result['answer_text']
    assert result['structured_result']['count'] is None
    assert result['structured_result']['search_execution']['status'] == 'NOT_RUN'
