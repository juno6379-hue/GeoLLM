import copy

import pytest

from research.marine_geollm_scie.runners import validate_priority_oracles as audit


@pytest.mark.parametrize("cohort,n", [("legacy18", 18), ("new19", 19)])
def test_only_preserved_development_inputs_and_readonly_sql(cohort, n):
    cases, reference, paths = audit.load_inputs(cohort)
    sql = audit.build_sql(cohort, cases, reference)
    assert len(cases) == n
    assert all("holdout" not in str(p).lower() for p in paths)
    assert sql.startswith("BEGIN TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY;")
    assert sql.endswith("ROLLBACK;\n")
    assert "statement_timeout" in sql
    assert all(word not in sql.upper() for word in ("INSERT ", "UPDATE ", "DELETE ", "CREATE ", "DROP "))


def test_distance_changes_duplicates_and_geometry_changes_fail():
    expected = [{"id": "7", "distance_m": 3.0, "ewkb_hex": "01", "attributes": {"value": 8}}]
    assert audit.compare_rows(expected, expected, geometry=True)["passed"]
    for field, value in [("distance_m", 3.1), ("distance_m", float("nan")), ("ewkb_hex", "02"), ("attributes", {})]:
        actual = copy.deepcopy(expected); actual[0][field] = value
        assert not audit.compare_rows(expected, actual, geometry=True)["passed"]
    assert not audit.compare_rows(expected, expected * 2)["passed"]
    assert not audit.compare_rows(expected, [])["passed"]
    assert not audit.compare_rows([], expected)["passed"]


def test_source_growth_is_not_original_row_mutation():
    old = {"row_pins": [{"id": "1", "row_md5": "old"}]}
    new = {"row_pins": old["row_pins"] + [{"id": "2", "row_md5": "new"}]}
    actual = audit.compare_database_identity(old, new)
    assert actual["old_rows_preserved"] and len(actual["added_rows"]) == 1
    new["row_pins"][0] = {"id": "1", "row_md5": "changed"}
    assert audit.compare_database_identity(old, new)["changed_ids"] == ["1"]


def test_exact_dedup_does_not_merge_missing_foid_or_different_geometry():
    base = {"dataset_id": 286, "foid_agen": 1, "foid_fidn": 2, "foid_fids": 3, "ewkb_hex": "abcd", "attributes": {}}
    rows = [{**base, "id": "1"}, {**base, "id": "2"}, {**base, "id": "3", "foid_fids": None}, {**base, "id": "4", "ewkb_hex": "dcba"}]
    distances = [{"id": str(i), "distance_m": i} for i in range(1, 5)]
    assert [x["id"] for x in audit.exact_dedup(rows, distances)] == ["1", "3", "4"]


def test_no_missing_geometry_is_invented_and_diagnostic_zero_is_not_gold():
    cases, reference, _ = audit.load_inputs("new19")
    selected = [c for c in cases if c["case_id"] in {"P05A", "P08A"}]
    actual = audit.check_gold("new19", selected, {"source_rows": []}, {"source_obstructions": []})
    assert all(row["passed"] is None for row in actual[1:])
    assert all(row["reason"] == "NO_OBJECT_ORACLE_DO_NOT_SUPPLY_MISSING_GEOMETRY" for row in actual[1:])
    diagnostic = next(c for c in cases if c["case_id"] == "P01B")
    actual = audit.check_gold("new19", [diagnostic], {"source_rows": []}, {"source_obstructions": [], "radius_1_3000": []})
    assert actual[1]["rq3_eligible"] is None
    assert actual[1]["scope"] == "source_subset_diagnostic_not_full_answer"


@pytest.mark.parametrize("database", ["postgres", "marine", "ocean_web", "scie_model_v3;DROP DATABASE x"])
def test_database_write_target_or_injection_is_never_called(database, monkeypatch):
    monkeypatch.setattr(audit.subprocess, "run", lambda *a, **kw: pytest.fail("not allowed to invoke docker"))
    with pytest.raises(ValueError):
        audit.collect(database, "SELECT 1")


@pytest.mark.parametrize("wkt", ["POINT(1 2); DROP TABLE x", "POINT(nan 3)", "POINT(181 0)", "POINT(1 91)", "POINT(1e309 1)"])
def test_point_injection_or_invalid_coordinates_rejected(wkt):
    with pytest.raises(ValueError):
        audit._point(wkt)


def test_existing_output_never_overwritten(tmp_path):
    with pytest.raises(FileExistsError):
        audit.run("legacy18", tmp_path)


def test_failed_collection_preserves_failure_receipt(tmp_path, monkeypatch):
    monkeypatch.setattr(audit, "collect", lambda *a: (_ for _ in ()).throw(RuntimeError("clone not ready")))
    out = tmp_path / "fresh"
    result = audit.run("new19", out)
    assert result["status"] == "ERROR"
    assert result["inputs_unchanged"]
    assert (out / "independent_oracle.sql").is_file()
    assert (out / "validation.json").is_file()


@pytest.mark.parametrize('mode', ['valid','db_mismatch','missing_relation','changed_csv','changed_db','changed_rows'])
def test_snapshot_binding_requires_six_actual_hashes(tmp_path,monkeypatch,mode):
    from research.marine_geollm_scie.runners.derive_execution_snapshot import RELATION_KEYS
    import json
    records=[]
    for relation in RELATION_KEYS:
        path=tmp_path/(relation.replace('.','__')+'.csv')
        path.write_text('id\n1\n',encoding='utf8')
        records.append({'relation':relation,'csv_path':path.name,'sha256':audit.sha(path),'rows':1})
    manifest={'status':'LOADED_VERIFIED','db_identity':{'container':'marine-scie-pilot-db','database':'scie_priority_legacy_v1'},'relations':records}
    if mode=='db_mismatch':manifest['db_identity']['database']='scie_model_v3'
    if mode=='missing_relation':manifest['relations']=records[:-1]
    path=tmp_path/'snapshot_manifest.json';path.write_text(json.dumps(manifest),encoding='utf8')
    if mode=='changed_csv':(tmp_path/records[0]['csv_path']).write_text('changed')
    def observed(database,relation,key,directory):
        record=next(r for r in records if r['relation']==relation)
        return {'actual_sha256':'bad' if mode=='changed_db' else record['sha256'],
                'actual_rows':2 if mode=='changed_rows' else 1}
    monkeypatch.setattr(audit,'_copy_identity',observed)
    if mode in {'db_mismatch','missing_relation','changed_csv'}:
        with pytest.raises(ValueError):audit.verify_snapshot_binding(path,'scie_priority_legacy_v1',tmp_path)
    else:
        result=audit.verify_snapshot_binding(path,'scie_priority_legacy_v1',tmp_path)
        assert result['status']==('VERIFIED' if mode=='valid' else 'MISMATCH')
        assert len(result['relations'])==6
        assert result['manifest_unchanged']
