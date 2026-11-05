"""Read-only, independent SQL recheck before the priority-repair research freeze.

This never imports the GeoLLM executor, rewrites GOLD, or supplies missing input
geometry. It compares old and cloned research databases against the preserved
development contracts. An unchanged object oracle is not coverage approval.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[3]
BENCHMARK = ROOT / "research/marine_geollm_scie/benchmark"
DATABASE_PAIRS = {
    "legacy18": ("scie_model_v3", "scie_priority_legacy_v1"),
    "new19": ("scie_new20_v1", "scie_priority_new19_v1"),
}
RELATION = "projection.s101_feature_current"
TOLERANCE_M = 0.01


def sha(path: Path) -> str:
    digest=hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024*1024), b''):digest.update(chunk)
    return digest.hexdigest()


def _copy_identity(database: str, relation: str, key: str, temporary_directory: Path) -> dict:
    """Hash actual PostgreSQL COPY bytes with bounded memory; no SQL writes."""
    sql=("BEGIN TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY; "
         "SET LOCAL statement_timeout='180s'; COPY (SELECT * FROM "
         +relation+' ORDER BY '+key+') TO STDOUT WITH CSV HEADER; ROLLBACK;')
    with tempfile.TemporaryFile(dir=temporary_directory) as stream:
        run=subprocess.run(['docker','exec','-i','marine-scie-pilot-db','psql','-X','-qAt',
                            '-v','ON_ERROR_STOP=1','-U','postgres','-d',database],
                           input=sql.encode(),stdout=stream,stderr=subprocess.PIPE,timeout=240)
        if run.returncode:raise RuntimeError(run.stderr.decode('utf8',errors='replace'))
        stream.seek(0);digest=hashlib.sha256()
        for chunk in iter(lambda:stream.read(1024*1024),b''):digest.update(chunk)
        stream.seek(0)
        csv.field_size_limit(max(csv.field_size_limit(),100_000_000))
        wrapper=io.TextIOWrapper(stream,encoding='utf8',newline='')
        try:
            reader=csv.reader(wrapper)
            if next(reader,None) is None:raise ValueError('Missing COPY header')
            rows=sum(1 for _ in reader)
        finally:wrapper.detach()
    return {'actual_sha256':digest.hexdigest(),'actual_rows':rows}


def verify_snapshot_binding(path: Path, database: str, temporary_directory: Path) -> dict:
    # Identity serialization only; the spatial oracle above remains independent.
    from .derive_execution_snapshot import RELATION_KEYS
    path=path.resolve();before=sha(path);snapshot=_json(path)
    identity={'container':'marine-scie-pilot-db','database':database}
    if database not in {pair[1] for pair in DATABASE_PAIRS.values()} or snapshot.get('db_identity')!=identity:
        raise ValueError('Frozen snapshot/database mismatch')
    relations=snapshot.get('relations',[])
    if (snapshot.get('status')!='LOADED_VERIFIED' or len(relations)!=6
            or {r['relation'] for r in relations}!=set(RELATION_KEYS)):
        raise ValueError('Six verified frozen relations required')
    checks=[]
    for record in relations:
        source=(path.parent/record['csv_path']).resolve()
        if not source.is_relative_to(path.parent) or sha(source)!=record['sha256']:
            raise ValueError('Frozen snapshot CSV changed or escaped directory')
        actual=_copy_identity(database,record['relation'],RELATION_KEYS[record['relation']],temporary_directory)
        checks.append({'relation':record['relation'],'expected_sha256':record['sha256'],
                       'rows':record['rows'],**actual,
                       'verified':actual['actual_sha256']==record['sha256'] and actual['actual_rows']==record['rows']})
    unchanged=sha(path)==before
    return {'status':'VERIFIED' if unchanged and all(r['verified'] for r in checks) else 'MISMATCH',
            'manifest_path':str(path),'manifest_sha256':before,'db_identity':identity,
            'relations':checks,'manifest_unchanged':unchanged}


def _json(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def _rows(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]


def _quote(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


def _aggregate(sql: str) -> str:
    return f"(SELECT COALESCE(jsonb_agg(to_jsonb(q)), '[]'::jsonb) FROM ({sql}) q)"


def _point(wkt: str) -> str:
    if not re.fullmatch(r"POINT\([-+0-9.eE]+ [-+0-9.eE]+\)", wkt):
        raise ValueError("Only the frozen numeric Point WKT is accepted")
    lon, lat = map(float, wkt[6:-1].split())
    if not (math.isfinite(lon) and math.isfinite(lat) and -180 <= lon <= 180 and -90 <= lat <= 90):
        raise ValueError("Invalid frozen reference coordinates")
    return f"ST_GeomFromText({_quote(wkt)},4326)"


def load_inputs(cohort: str) -> tuple[list[dict], dict, list[Path]]:
    if cohort == "legacy18":
        folder = BENCHMARK / "gold_v2_20261031_r2"
        paths = [folder / "answer_contracts.jsonl", folder / "canonical_busan_boundary.json"]
        return _rows(paths[0]), _json(paths[1]), paths
    if cohort != "new19":
        raise ValueError("Unknown development cohort")
    path = BENCHMARK / "new20_development_20261104_v1/measurement_contracts.jsonl"
    original = ROOT / "outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json"
    # P09B is a plan-fault control, not one of the ordinary 19 model inputs.
    return [r for r in _rows(path) if r["case_id"] != "P09B"], _json(original), [path, original]


def build_sql(cohort: str, cases: list[dict], reference: dict) -> str:
    """Generate closed SELECTs; the connection also enforces READ ONLY."""
    queries = {
        "transaction": "jsonb_build_object('database',current_database(),'read_only',current_setting('transaction_read_only'),'isolation',current_setting('transaction_isolation'),'postgis_version',PostGIS_Full_Version(),'snapshot',txid_current_snapshot()::text)",
        "source_inventory": _aggregate(f"SELECT dataset_id,feature_type_name,count(*) AS count FROM {RELATION} GROUP BY dataset_id,feature_type_name ORDER BY dataset_id,feature_type_name"),
        "row_pins": _aggregate(f"SELECT feature_instance_id::text AS id,dataset_id,feature_type_name,md5((to_jsonb(f)-'rebuilt_at')::text) AS row_md5 FROM {RELATION} f ORDER BY feature_instance_id"),
    }
    if cohort == "legacy18":
        ident = str(reference["id"])
        if not ident.isdigit():
            raise ValueError("Invalid canonical boundary ID")
        queries["canonical_boundary"] = _aggregate(f"SELECT feature_instance_id::text AS id,dataset_id,dataset_version_id,ST_SRID(geometry) AS srid,encode(ST_AsEWKB(geometry),'hex') AS ewkb_hex FROM {RELATION} WHERE feature_instance_id={ident}")
        for feature in ("AnchorageArea", "RestrictedArea"):
            sql = f"SELECT f.feature_instance_id::text AS id,encode(ST_AsEWKB(f.geometry),'hex') AS ewkb_hex,f.attributes,ST_Distance(f.geometry::geography,r.geometry::geography,true) AS distance_m,ST_Covers(r.geometry,f.geometry) AS covered FROM {RELATION} f CROSS JOIN {RELATION} r WHERE r.feature_instance_id={ident} AND f.feature_type_name='{feature}' AND ST_DWithin(f.geometry::geography,r.geometry::geography,2000,true) ORDER BY f.feature_instance_id"
            queries[feature] = _aggregate(sql)
        q4 = next(r for r in cases if r["case_id"] == "PILOT_Q4_01")
        anchor = q4["spatial_reference"]["reference_geometry_source"]
        point = _point(f"POINT({anchor['longitude']} {anchor['latitude']})")
        ordinal = "\uacf5\uac04\uc815\ubcf4\uc77c\ub828\ubc88\ud638"
        queries["gazetteer_results"] = _aggregate(f"SELECT 'mof_marine_names_20221231:'||(properties->>{_quote(ordinal)}) AS id,source_id,ST_Distance(geometry::geography,{point}::geography,true) AS distance_m FROM serving.marine_gazetteer_current WHERE layer_id='marine_gazetteer_mof' AND ST_DWithin(geometry::geography,{point}::geography,5000,true) ORDER BY id")
        for table, label in [("marine_gazetteer", "gazetteer_identity"), ("navigation_aid", "aid_identity")]:
            queries[label] = _aggregate(f"SELECT source_id,md5((to_jsonb(t)-'ingested_at')::text) AS row_md5 FROM serving.{table}_current t ORDER BY source_id")
    else:
        queries["source_obstructions"] = _aggregate(f"SELECT feature_instance_id::text AS id,dataset_id,dataset_version_id,encode(ST_AsEWKB(geometry),'hex') AS ewkb_hex,attributes,foid_agen,foid_fidn,foid_fids FROM {RELATION} WHERE dataset_id=286 AND feature_type_name='Obstruction' ORDER BY feature_instance_id")
        for index, ref in enumerate(reference["reference_points"]):
            point = _point(ref["reference_wkt"])
            queries[f"distances_{index}"] = _aggregate(f"SELECT feature_instance_id::text AS id,ST_Distance(geometry::geography,{point}::geography,true) AS distance_m FROM {RELATION} WHERE dataset_id=286 AND feature_type_name='Obstruction' ORDER BY distance_m,feature_instance_id")
            for radius in (1000, 3000, 5000):
                queries[f"radius_{index}_{radius}"] = _aggregate(f"SELECT feature_instance_id::text AS id,ST_Distance(geometry::geography,{point}::geography,true) AS distance_m FROM {RELATION} WHERE dataset_id=286 AND feature_type_name='Obstruction' AND ST_DWithin(geometry::geography,{point}::geography,{radius},true) ORDER BY distance_m,feature_instance_id")
    body = ",\n".join(f"{_quote(k)}, {v}" for k, v in queries.items())
    return "BEGIN TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY;\nSET LOCAL statement_timeout='120s';\nSET LOCAL lock_timeout='3s';\nSELECT jsonb_build_object(\n" + body + ");\nROLLBACK;\n"


def collect(database: str, sql: str) -> dict:
    if database not in {x for pair in DATABASE_PAIRS.values() for x in pair}:
        raise ValueError("Only the explicit old/clone research databases are allowed")
    run = subprocess.run(["docker", "exec", "-i", "marine-scie-pilot-db", "psql", "-X", "-qAt", "-v", "ON_ERROR_STOP=1", "-U", "postgres", "-d", database], input=sql.encode("utf-8"), capture_output=True, timeout=180)
    if run.returncode:
        raise RuntimeError(run.stderr.decode("utf-8", errors="replace"))
    result = json.loads(run.stdout.decode("utf-8"))
    tx = result["transaction"]
    if tx["database"] != database or tx["read_only"] != "on" or tx["isolation"] != "repeatable read":
        raise ValueError("Research database/transaction identity mismatch")
    return result


def compare_rows(expected: list[dict], actual: list[dict], *, distance_key="distance_m", geometry=False) -> dict:
    def identity(row):
        return str(row.get("id", row.get("feature_instance_id", row.get("object_id"))))
    ids = [identity(r) for r in actual]
    expected_ids = [identity(r) for r in expected]
    errors = []
    if len(ids) != len(set(ids)) or len(expected_ids) != len(set(expected_ids)):
        errors.append("DUPLICATE_OBJECT_ID")
    found = {identity(r): r for r in actual}
    missing = sorted(set(expected_ids) - set(ids)); extra = sorted(set(ids) - set(expected_ids))
    if missing or extra:
        errors.append("OBJECT_SET_CHANGED")
    for old in expected:
        ident = identity(old)
        if ident not in found:
            continue
        new = found[ident]
        if distance_key in old:
            value = new.get("distance_m")
            if value is None or not math.isfinite(float(value)) or abs(float(old[distance_key]) - float(value)) > TOLERANCE_M:
                errors.append(f"DISTANCE_CHANGED:{ident}")
        if geometry and old.get("geometry_ewkb", old.get("ewkb_hex")) != new.get("ewkb_hex"):
            errors.append(f"GEOMETRY_CHANGED:{ident}")
        if geometry and "attributes" in old and old["attributes"] != new.get("attributes"):
            errors.append(f"ATTRIBUTES_CHANGED:{ident}")
    return {"passed": not errors, "expected_count": len(expected), "actual_count": len(actual), "missing_ids": missing, "extra_ids": extra, "errors": errors}


def exact_dedup(rows: list[dict], distances: list[dict]) -> list[dict]:
    """The preserved New20 FOID policy, not facility/entity inference."""
    retained = set(); seen = set()
    for row in sorted(rows, key=lambda x: int(x["id"])):
        foid = tuple(row.get(k) for k in ("foid_agen", "foid_fidn", "foid_fids"))
        if any(v is None for v in foid):
            retained.add(row["id"]); continue
        key = (row["dataset_id"], foid, row["ewkb_hex"], json.dumps(row["attributes"], sort_keys=True))
        if key not in seen:
            retained.add(row["id"]); seen.add(key)
    return [r for r in distances if r["id"] in retained]


def check_gold(cohort: str, cases: list[dict], reference: dict, collected: dict) -> list[dict]:
    checks = []
    if cohort == "legacy18":
        boundary = collected["canonical_boundary"]
        checks.append({"case_id": "canonical_boundary", "passed": len(boundary) == 1 and boundary[0]["ewkb_hex"] == reference["geometry_ewkb"] and boundary[0]["dataset_id"] == reference["dataset_id"] and boundary[0]["dataset_version_id"] == reference["dataset_version_id"] and boundary[0]["srid"] == reference["srid"]})
        for row in cases:
            ident = row["case_id"]
            if ident == "PILOT_Q3_02":
                checks.append({"case_id": ident, **compare_rows(row["spatial_gold"]["AnchorageArea"]["objects"], [x for x in collected["AnchorageArea"] if x["covered"]], geometry=True)})
            elif ident == "PILOT_Q5_02":
                for feature, gold in row["spatial_gold"].items():
                    checks.append({"case_id": ident, "feature": feature, **compare_rows(gold["objects"], collected[feature], distance_key="harbour_distance_m", geometry=True)})
            elif ident.startswith("PILOT_Q4"):
                checks.append({"case_id": ident, **compare_rows(row["spatial_reference"]["objects"], collected["gazetteer_results"], distance_key="distance_postgis_m")})
            else:
                checks.append({"case_id": ident, "passed": None, "reason": "BEHAVIOR_OR_DOCUMENT_CONTRACT_NOT_OBJECT_ORACLE", "spatial_gold_null_is_not_empty_set": row.get("spatial_gold", "absent") is None})
    else:
        original = [{"id": str(r["feature_instance_id"]), **r} for r in reference["source_rows"]]
        checks.append({"case_id": "source286_obstruction_identity", **compare_rows(original, collected["source_obstructions"], geometry=True)})
        for case in cases:
            eligible = case["measurement_eligibility"]["rq3"]["eligible"]
            atoms = (case.get("spatial_gold") or {}).get("atoms", [])
            atom = next((a for a in atoms if a["field"] in ("source_bound_oracle", "source_subset_diagnostic_not_full_answer")), None)
            if atom is None:
                checks.append({"case_id": case["case_id"], "passed": None, "reason": "NO_OBJECT_ORACLE_DO_NOT_SUPPLY_MISSING_GEOMETRY", "rq3_eligible": eligible}); continue
            locator = atom["locator"]
            match = re.fullmatch(r"reference_points\[(\d+)\]\.radius_results\['(1000|3000|5000)'\]", locator)
            if match:
                actual = collected[f"radius_{match[1]}_{match[2]}"]
            elif locator == "nearest3_after_exact_dedup":
                actual = exact_dedup(collected["source_obstructions"], collected["distances_0"])[:3]
            else:
                raise ValueError(f"Unsupported preserved oracle locator: {locator}")
            comparison=compare_rows(atom["value"]["rows"], actual)
            if locator == "nearest3_after_exact_dedup":
                expected_order=[str(r['feature_instance_id']) for r in atom['value']['rows']]
                if expected_order != [r['id'] for r in actual]:
                    comparison['passed']=False
                    comparison['errors'].append('NEAREST_RANK_CHANGED')
            checks.append({"case_id": case["case_id"], "rq3_eligible": eligible, "scope": atom["field"], **comparison})
    return checks


def compare_database_identity(old: dict, new: dict) -> dict:
    left = {r["id"]: r for r in old["row_pins"]}; right = {r["id"]: r for r in new["row_pins"]}
    missing = sorted(left.keys() - right.keys())
    changed = sorted(k for k in left.keys() & right.keys() if left[k] != right[k])
    return {"old_rows_preserved": not missing and not changed, "removed_ids": missing, "changed_ids": changed, "added_rows": [right[k] for k in sorted(right.keys() - left.keys())], "old_count": len(left), "new_count": len(right)}


def run(cohort: str, output: Path, snapshot: Path | None = None) -> dict:
    if output.exists():
        raise FileExistsError("Never overwrite an existing oracle audit")
    cases, reference, inputs = load_inputs(cohort)
    before = {str(p.relative_to(ROOT)): sha(p) for p in inputs}
    sql = build_sql(cohort, cases, reference)
    output.mkdir(parents=True)
    (output / "independent_oracle.sql").write_text(sql, encoding="utf-8")
    receipts = {}
    try:
        for database in DATABASE_PAIRS[cohort]:
            receipts[database] = collect(database, sql)
            (output / f"{database}.json").write_text(json.dumps(receipts[database], ensure_ascii=False, indent=2), encoding="utf-8")
        old, new = [receipts[k] for k in DATABASE_PAIRS[cohort]]
        old_checks = check_gold(cohort, cases, reference, old); new_checks = check_gold(cohort, cases, reference, new)
        identity = compare_database_identity(old, new)
        nonspatial_same = {key: old[key] == new[key] for key in ("gazetteer_identity", "aid_identity") if key in old}
        unchanged = before == {str(p.relative_to(ROOT)): sha(p) for p in inputs}
        binding=verify_snapshot_binding(snapshot,DATABASE_PAIRS[cohort][1],output) if snapshot else None
        # Keep rechecking input pins after the potentially long COPY audit.
        unchanged=unchanged and before=={str(p.relative_to(ROOT)):sha(p) for p in inputs}
        result = {"cohort": cohort, "status": "PASS" if unchanged and identity["old_rows_preserved"] and all(nonspatial_same.values()) and all(c["passed"] is not False for c in old_checks + new_checks) and (binding is None or binding['status']=='VERIFIED') else "FAIL", "snapshot_binding":binding,"inputs_unchanged": unchanged, "input_pins": before, "oracle_sql_sha256": sha(output / "independent_oracle.sql"), "old_checks": old_checks, "clone_checks": new_checks, "identity": identity, "nonspatial_source_unchanged": nonspatial_same, "coverage_approval": False, "old_golden_snapshot_hash_reusable": False, "human_review_inferred": False, "limitations": ["PASS means preserved object oracles under their original predicates, not approval of new geographic coverage.", "New source additions need a separate source contract/snapshot freeze; old snapshot hashes cannot describe the clone.", "Null spatial GOLD and missing input geometry remain behavioral contracts, not zero-result object sets.", "This is independent SQL from the executor, not a second independent GIS engine.", "Legacy lighthouse candidate policy and operating ends-with-name policy differ; no nearest lighthouse GOLD is manufactured."]}
    except Exception as exc:
        result = {"cohort": cohort, "status": "ERROR", "error_type": type(exc).__name__, "error": str(exc), "input_pins": before, "inputs_unchanged": before == {str(p.relative_to(ROOT)): sha(p) for p in inputs}}
    result['evidence_pins']=[{'path':p.name,'sha256':sha(p)} for p in sorted(output.iterdir()) if p.is_file()]
    (output / "validation.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cohort", choices=tuple(DATABASE_PAIRS), required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--snapshot",type=Path,help='Fresh frozen manifest; required for a K1 admission receipt')
    args = parser.parse_args()
    result = run(args.cohort, args.output,args.snapshot)
    print(json.dumps({"cohort": args.cohort, "status": result["status"], "output": str(args.output)}))
    raise SystemExit(0 if result["status"] == "PASS" else 1)


if __name__ == "__main__":
    main()
