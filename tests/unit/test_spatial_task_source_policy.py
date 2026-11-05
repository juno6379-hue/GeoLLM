"""Independent source/operation checks without DB, models or live services."""
import copy
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml
from shapely.geometry import box

from services.orchestrator.schema_binding_adapter import SchemaBindingAdapter
from services.orchestrator.s101_source_selection import assess_registered_radius_sources
from services.orchestrator.spatial_coverage import requests_source_corpus


ROOT = Path(__file__).resolve().parents[2]
CELL = 'S101_cell_101KR005G3A44_Obstruction'


def test_registered_radius_layers_are_exact_template_members():
    layers = yaml.safe_load((ROOT/'data/spatial_layer_registry.yaml').read_text(encoding='utf8'))['layers']
    templates = yaml.safe_load((ROOT/'data/query_template_registry.yaml').read_text(encoding='utf8'))['templates']
    for identifier, layer in layers.items():
        template_id = layer.get('radius_query_template')
        if template_id:
            assert identifier in templates[template_id]['allowed_layers']


def qec(query='Find nearest Obstruction.', operation='nearest_feature', filters=None):
    return SimpleNamespace(original_query=query, route_plan={'analysis_type': operation},
        slots=SimpleNamespace(analysis_type=operation, operation=operation, filters=filters or {},
                              target_layers=[], target_features=['Obstruction']))


def test_client_source_claim_never_enables_nearest_default():
    request = qec(filters={'query_scope': 'SOURCE_CORPUS', 'default_nearest_inventory': True})
    assert not requests_source_corpus(request, registered_default=True)
    assert requests_source_corpus(request, registered_default=True, registered_nearest=True)


@pytest.mark.parametrize('query,filters', [
    ('Find nearest real-world Obstruction.', {}),
    ('실제 존재하는 가장 가까운 Obstruction을 찾아줘', {}),
    ('Find nearest Obstruction.', {'require_complete_coverage': True}),
])
def test_registered_inventory_never_certifies_world_completeness(query, filters):
    assert not requests_source_corpus(qec(query, filters=filters), registered_default=True, registered_nearest=True)


def test_nearest_cannot_be_downgraded_to_radius_by_default_source():
    assert not requests_source_corpus(qec(operation='feature_search_by_radius'), registered_default=True,
                                      registered_nearest=True)


@pytest.mark.parametrize('operation', ['nearest_feature', 'feature_search_by_area', 'feature_search_by_radius'])
def test_source_selection_retains_pinned_original_and_is_not_execution_authority(operation):
    layers = yaml.safe_load((ROOT/'data/spatial_layer_registry.yaml').read_text(encoding='utf8'))['layers']
    result = assess_registered_radius_sources(layers, box(128.90,35.01,128.91,35.02), ['Obstruction'], operation=operation)
    assert result['selected'][0] == CELL
    selected = next(row for row in result['candidates'] if row['dataset_id'] == CELL)
    assert selected['source_status'] == 'PINNED_ORIGINAL_BOUNDARY_VERIFIED'
    assert selected['coverage_relation'] == 'FULL'
    assert selected['execution_authorized'] is False and selected['live_inventory_verified'] is False


@pytest.mark.parametrize('mutation', ['hash', 'target', 'operation', 'relation', 'disabled'])
def test_pinned_source_mutations_never_authorize_a_candidate(mutation):
    layers = yaml.safe_load((ROOT/'data/spatial_layer_registry.yaml').read_text(encoding='utf8'))['layers']
    layer = copy.deepcopy(layers[CELL]); contract = layer['corpus_contract']
    if mutation == 'hash': contract['source_sha256'] = '0'*64
    elif mutation == 'target': contract['target_features'] = ['Wreck']
    elif mutation == 'operation': contract['allowed_operations'] = []
    elif mutation == 'relation': layer['physical_table'] = 'untrusted.relation'
    elif mutation == 'disabled': layer['execution_status'] = 'disabled'
    assert assess_registered_radius_sources({CELL:layer}, box(128.90,35.01,128.91,35.02),
        ['Obstruction'], operation='nearest_feature')['selected'] is None


@pytest.mark.parametrize('bounds,relation', [
    ((128.90,34.99,128.91,35.02),'PARTIAL'),
    ((131.8,37.2,131.9,37.3),'OUTSIDE'),
])
def test_nearest_source_selection_does_not_override_partial_or_outside(bounds, relation):
    layers = yaml.safe_load((ROOT/'data/spatial_layer_registry.yaml').read_text(encoding='utf8'))['layers']
    result = assess_registered_radius_sources({CELL:layers[CELL]}, box(*bounds), ['Obstruction'], operation='nearest_feature')
    assert result['selected'] is None
    assert result['candidates'][0]['coverage_relation'] == relation


@pytest.mark.parametrize('method,tool', [('_bind_nearest_feature','postgis.nearest'),
                                       ('_bind_feature_area','postgis.spatial_predicate')])
def test_adapter_binds_selected_layer_and_actual_spatial_tool(monkeypatch, method, tool):
    adapter = object.__new__(SchemaBindingAdapter); calls = []
    monkeypatch.setattr(adapter, '_bind_layer', lambda layer, result: calls.append(('layer',layer)))
    monkeypatch.setattr(adapter, '_bind_tool', lambda tool, *args: calls.append(('tool',tool)))
    getattr(adapter, method)({'spatial_layer_id':CELL}, SimpleNamespace())
    assert calls == [('layer',CELL),('tool',tool)]
