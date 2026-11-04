import copy

from services.orchestrator import place_router


HINT = {
    'candidate_id': 'extgap.osm_candidate:recipe',
    'name': 'OSM administrative-place candidate',
    'authority_level': 'supplemental',
    'source_tier': 'osm_supplemental',
    'source_name': 'OpenStreetMap Nominatim',
    'geometry': {'status': 'needs_external_fetch', 'coordinates': None},
    'evidence': {'tags': ['boundary=administrative']},
}


def resolve(monkeypatch, candidates):
    monkeypatch.setattr(place_router, 'run_gap_fill', lambda *a, **k: {
        'candidates': candidates, 'domain_id': 'administrative_place_lookup',
        'osm_fetch_diagnostics': {'status': 'skipped'},
    })
    return place_router.external_place_fallback('지역 주소 후보를 찾아줘')


def test_search_recipe_is_not_a_found_location(monkeypatch):
    result = resolve(monkeypatch, [HINT])
    assert result['location_candidates'] == []
    assert result['error_code'] == 'EXTERNAL_PLACE_NOT_CONFIRMED'
    assert '실제 위치 객체를 확인하지 못했습니다' in result['summary']
    assert '후보를 찾았습니다' not in result['summary']


def test_recipe_does_not_pollute_actual_osm_candidate(monkeypatch):
    actual = copy.deepcopy(HINT)
    actual.update(candidate_id='extgap.osm_nominatim:object', name='실제 외부 지명')
    actual['geometry'] = {'status': 'osm_candidate_unverified', 'coordinates': [129.1, 35.1]}
    actual['evidence'] = {'osm_id': 123, 'osm_type': 'relation'}
    result = resolve(monkeypatch, [HINT, actual])
    assert len(result['location_candidates']) == 1
    assert result['location_candidates'][0]['geometry'] == 'POINT(129.1 35.1)'
    assert result['location_candidates'][0]['requires_confirmation'] is True


def test_public_document_candidate_is_preserved_without_geometry(monkeypatch):
    public = copy.deepcopy(HINT)
    public.update(candidate_id='official:document', authority_level='public_authoritative',
                  source_tier='official_document', source_name='공공 문헌', name='문헌상 지명')
    public['geometry']['status'] = 'needs_official_feature_geometry_review'
    public['evidence'] = {'description': '원문 지명 설명'}
    result = resolve(monkeypatch, [HINT, public])
    assert len(result['location_candidates']) == 1
    assert result['location_candidates'][0]['geometry'] is None
    assert result['location_candidates'][0]['requires_confirmation'] is True
    assert '근거 요지' in result['summary']


def test_hidden_public_document_does_not_promote_displayed_osm_candidate(monkeypatch):
    public = copy.deepcopy(HINT)
    public.update(authority_level='public_authoritative', source_tier='official_document')
    public['geometry']['status'] = 'needs_official_feature_geometry_review'
    osm = copy.deepcopy(HINT)
    osm['geometry'] = {'status': 'osm_candidate_unverified', 'coordinates': [129.1, 35.1]}
    osm['evidence'] = {'osm_id': 123}
    result = resolve(monkeypatch, [public, osm])
    assert len(result['location_candidates']) == 1
    assert result['location_candidates'][0]['authority_level'] == 'supplemental'
    assert '외부 보조 후보' in result['summary']
    assert '공공 근거 기반 후보' not in result['summary']
