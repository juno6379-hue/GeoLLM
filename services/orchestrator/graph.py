import os
import json
import hashlib
import re
from functools import lru_cache
from datetime import datetime
from pathlib import Path
from typing import Any
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
import yaml

from shared.schemas.agent import AgentRequest, AgentStatus, AgentResult, Intent, SpatialContext, SecurityContext, TaskPlan, ExecutionSlots, QueryExecutionContext, PlanStatus
from services.orchestrator.state import OrchestratorState, log_transition
from services.orchestrator.map_adapter import convert_to_map_layer
from shared.observability.logger import get_logger
from opentelemetry import trace

logger = get_logger("orchestrator.graph")
tracer = trace.get_tracer("marine_geo.orchestrator")

# ----------------- Nodes -----------------
from services.orchestrator.semantic_router import router, cache, slot_extractor, rule_router
from services.orchestrator.agent_registry import registry
from services.orchestrator.feedback_collector import collector
from services.orchestrator.query_normalizer import normalizer
from services.orchestrator.feature_resolver import feature_resolver
from services.orchestrator.context_resolver import ContextResolver
from services.orchestrator.route_planner import RoutePlanner
from services.orchestrator.graph_rag_retriever import GraphRAGRetriever
from services.orchestrator.query_candidate_broker import execution_contract_ready, query_candidate_broker
from services.orchestrator.execution_validator import (validate_execution_context, validated_lookup,
    validate_place_resolution, project_execution_decision, is_execution_authorized,
    execution_gate_failure, attach_execution_decision, validate_lookup_request, MAX_RADIUS_M)
from services.orchestrator.evidence_builder import build_evidence_bundle
from services.orchestrator.definition_router import is_definition_query, resolve_definition
from services.orchestrator.definition_response import build_definition_response
from services.data_discovery_agent.agent import execute_data_discovery
from services.llm_config import llm_api_enabled
from services.validation_agent.agent import validate_orchestration
from services.spatial_analysis_agent.place_resolver import PlaceResolutionProblem, resolve_location
from services.orchestrator.s101_portrayal import resolve_s101_portrayal

context_resolver = ContextResolver()
route_planner = RoutePlanner()
graph_rag_retriever = GraphRAGRetriever()


def _candidate_trace_summary(trace: dict | None) -> dict:
    if not isinstance(trace, dict):
        return {}
    routes = trace.get("route_candidates") if isinstance(trace.get("route_candidates"), list) else []
    capabilities = trace.get("capability_candidates") if isinstance(trace.get("capability_candidates"), list) else []
    verified = trace.get("verified_candidates") if isinstance(trace.get("verified_candidates"), list) else []
    return {
        "contract": trace.get("contract"),
        "mode": trace.get("mode"),
        "top_routes": [
            {
                "route": row.get("route"),
                "score": row.get("score"),
                "role": row.get("role"),
                "signals": row.get("signals") or [],
            }
            for row in routes[:3]
            if isinstance(row, dict)
        ],
        "top_capabilities": [
            {
                "candidate_id": row.get("candidate_id"),
                "kind": row.get("kind"),
                "score": row.get("score"),
                "routes": row.get("routes") or [],
            }
            for row in capabilities[:5]
            if isinstance(row, dict)
        ],
        "verified_ready_count": sum(1 for row in verified if isinstance(row, dict) and row.get("status") == "verified_ready"),
        "ollama_needed": ((trace.get("ollama_policy") or {}).get("needed") if isinstance(trace.get("ollama_policy"), dict) else None),
    }


def _attach_candidate_trace(state: OrchestratorState, final_dict: dict) -> dict:
    trace = state.get("candidate_trace")
    if not isinstance(trace, dict) or not isinstance(final_dict, dict):
        return final_dict
    contract = trace.get("execution_contract")
    if isinstance(contract, dict):
        # Candidate readiness is planning evidence, not final execution authority.
        contract = dict(contract)
        qec = (final_dict.get("orchestrator_v2") or {}).get("query_execution_context")
        authorized = False
        if isinstance(qec, dict):
            try:
                authorized = is_execution_authorized(QueryExecutionContext.model_validate(qec))
            except (ValueError, TypeError):
                authorized = False
        from services.orchestrator.reporting_and_source_scope import final_execution_contract
        contract = final_execution_contract(contract, qec, final_dict.get('status'), authorized=authorized)
    final_dict.setdefault("structured_result", {})
    if isinstance(final_dict["structured_result"], dict):
        final_dict["structured_result"]["candidate_trace_summary"] = _candidate_trace_summary(trace)
        if isinstance(contract, dict):
            final_dict["structured_result"]["execution_contract"] = contract
    final_dict.setdefault("orchestrator_v2", {})
    if isinstance(final_dict["orchestrator_v2"], dict):
        final_dict["orchestrator_v2"]["candidate_trace"] = trace
        if isinstance(contract, dict):
            final_dict["orchestrator_v2"]["execution_contract"] = contract
            qec = final_dict["orchestrator_v2"].get("query_execution_context")
            if isinstance(qec, dict):
                qec["execution_contract"] = contract
    return final_dict


def _contract_ready_any(state: OrchestratorState, *, route: str, capability_ids: list[str]) -> bool:
    trace = state.get("candidate_trace")
    return any(
        execution_contract_ready(trace, route=route, capability_id=capability_id)
        for capability_id in capability_ids
    )

S101_DICT_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "data", "s101_smart_dictionary.json")
S101_CATALOGUE_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "data", "s101_catalogue.json")
TIME_SERIES_REGISTRY_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "data", "time_series_registry.yaml")
S101_HAZARD_FEATURE_CODES = [100, 101, 102, 167, 168, 556, 557, 558, 559, 560, 561, 562, 563, 564, 565, 566, 567]
S101_HAZARD_FEATURE_NAMES = {
    100: "UnderwaterAwashRock",
    101: "Wreck",
    102: "Obstruction",
    167: "LightAllAround",
    168: "LightSectored",
    556: "NavigationAid",
}
S101_HAZARD_RADIUS_RESULT_LIMIT = 30
REQUESTED_SPATIAL_LAYER_TARGETS = {
    "planned_port": {
        "relation": "serving.planned_port_area_current",
        "layer_id": "planned_port_area",
        "title": "신항만예정지역",
        "layer_type": "planned_port_area",
        "terms": ["신항만예정지역", "신항만 예정지역"],
    },
    "marine_gazetteer": {
        "relation": "serving.marine_gazetteer_current",
        "registry_id": "marine_gazetteer",
        "layer_id": "marine_gazetteer_mof",
        "title": "\ud574\uc591\uc9c0\uba85",
        "layer_type": "marine_gazetteer",
        "terms": [
            "\uc9c0\uba85",
            "\ud574\uc591\uc9c0\uba85",
            "\ud574\uc591 \uc9c0\uba85",
            "\ud574\uc800\uc9c0\uba85",
            "\ud574\uc800 \uc9c0\uba85",
            "\ubd80\uadfc \uc9c0\uba85",
            "\uc8fc\ubcc0 \uc9c0\uba85",
            "marine gazetteer",
            "place name",
        ],
    },
    "navigation_aid": {
        "relation": "serving.navigation_aid_current",
        "layer_id": "navigation_aid_busan",
        "title": "\ud56d\ub85c\ud45c\uc9c0",
        "layer_type": "navigation_aid",
        "terms": [
            "\ud56d\ub85c\ud45c\uc9c0",
            "\ud574\uc0c1 \ud45c\uc9c0",
            "\ub4f1\ub300",
            "\ubd80\ud45c",
            "navigation aid",
            "aids to navigation",
        ],
    },
    "fairway": {
        "relation": "serving.fairway_area_current",
        "layer_id": "fairway_area",
        "title": "\uc77c\ubc18\ud56d\ub85c",
        "layer_type": "fairway",
        "terms": ["\uc77c\ubc18\ud56d\ub85c", "fairway"],
    },
    "entry_restricted": {
        "relation": "serving.hazard_area_current",
        "layer_id": "entry_restricted_area",
        "title": "\uc9c4\uc785\uc81c\ud55c\uad6c\uc5ed",
        "layer_type": "hazard_area",
        "terms": ["\uc9c4\uc785\uc81c\ud55c", "\uc9c4\uc785 \uc81c\ud55c", "entry restricted"],
    },
    "speed_restriction": {
        "relation": "serving.hazard_area_current",
        "layer_id": "speed_restriction_area",
        "title": "\uc18d\ub3c4\uc81c\ud55c\uad6c\uc5ed",
        "layer_type": "hazard_area",
        "terms": ["\uc18d\ub3c4\uc81c\ud55c", "\uc18d\ub3c4 \uc81c\ud55c", "speed restriction"],
    },
    "dumping_ground": {
        "relation": "serving.hazard_area_current",
        "layer_id": "dumping_ground_area",
        "title": "\ud22c\uae30\uc7a5",
        "layer_type": "hazard_area",
        "terms": ["\ud22c\uae30\uc7a5", "\ud22c\uae30\uad6c\uc5ed", "\uc0b0\uc5c5\ud3d0\uae30\ubb3c\ud22c\uae30\uad6c\uc5ed", "\uc0b0\uc5c5\ud3d0\uae30\ubb3c \ud22c\uae30\uad6c\uc5ed", "dumping ground", "dumping area"],
    },
    "protected_sea": {
        "relation": "serving.protected_area_current",
        "layer_id": "protected_sea_area",
        "title": "\ubcf4\ud638\uc218\uc5ed",
        "layer_type": "protected_area",
        "terms": ["\ubcf4\ud638\uc218\uc5ed", "\ubcf4\ud638\uad6c\uc5ed", "\ubcf4\ud638\ud574\uc5ed", "protected area"],
    },
    "vessel_traffic_control_area": {
        "relation": "serving.vessel_traffic_control_area_current",
        "layer_id": "vessel_traffic_control_area",
        "title": "\uc120\ubc15\uc548\uc804\uad50\ud1b5\uad00\uc81c\uad6c\uc5ed",
        "layer_type": "vessel_traffic_control_area",
        "terms": ["\uc120\ubc15\uc548\uc804\uad50\ud1b5\uad00\uc81c\uad6c\uc5ed", "\ud574\uc0c1\uad50\ud1b5\uad00\uc81c\uad6c\uc5ed", "\ud574\uc0c1\uad50\ud1b5\uad00\uc81c", "\uad00\uc81c\uad6c\uc5ed", "vts", "vessel traffic control"],
    },
    "sea_parting_prediction": {
        "relation": "serving.sea_parting_prediction_current",
        "layer_id": "sea_parting_prediction",
        "title": "\ubc14\ub2e4\uac08\ub77c\uc9d0 \uc608\uce21\uc815\ubcf4",
        "layer_type": "sea_parting_prediction",
        "name_column": "place_name",
        "terms": ["\ubc14\ub2e4\uac08\ub77c\uc9d0", "\ubc14\ub2f7\uae38", "sea parting"],
    },
}
DATA_DIR = Path(__file__).resolve().parents[2] / "data"
ROOT_DIR = Path(__file__).resolve().parents[2]
S101_DCEG_CHUNKS_PATH = ROOT_DIR / "outputs" / "rag" / "s101_dceg_chunks.jsonl"
S101_DICT_PATH = DATA_DIR / "s101_smart_dictionary.json"
S101_CATALOGUE_PATH = DATA_DIR / "s101_catalogue.json"
TIME_SERIES_REGISTRY_PATH = DATA_DIR / "time_series_registry.yaml"
S101_FEATURE_QUERY_ALIASES = {
    "AnchorageArea": ["정박지", "정박구역", "투묘지", "anchorage"],
}


@lru_cache(maxsize=None)
def _load_yaml_registry(filename: str) -> dict:
    try:
        return yaml.safe_load((DATA_DIR / filename).read_text(encoding="utf-8")) or {}
    except Exception as exc:
        logger.warning("Failed to load registry", filename=filename, error=str(exc))
        return {}


def _feature_codes_for_name(feature_code_map: dict, name: str) -> list[int]:
    raw = feature_code_map.get(name)
    values = raw if isinstance(raw, list) else [raw]
    codes = []
    for value in values:
        try:
            codes.append(int(value))
        except (TypeError, ValueError):
            continue
    return codes


def _flatten_feature_codes(feature_code_map: dict, target_features: list[str]) -> list[int]:
    codes = []
    for name in target_features:
        codes.extend(_feature_codes_for_name(feature_code_map, name))
    return list(dict.fromkeys(codes))


def _feature_names_by_code(feature_code_map: dict) -> dict[int, str]:
    names = {}
    for name in feature_code_map:
        for code in _feature_codes_for_name(feature_code_map, name):
            names.setdefault(code, name)
    return names


def _s101_hazard_radius_registry_config() -> dict:
    concept = ((_load_yaml_registry("derived_concept_registry_v2.yaml").get("derived_concepts") or {})
               .get("navigation_hazard_object") or {})
    profile = ((concept.get("execution_profiles") or {}).get("s101_hazard_radius") or {})
    template_id = profile.get("query_template") or concept.get("analysis_type") or "feature_search_by_radius"
    template = ((_load_yaml_registry("query_template_registry.yaml").get("templates") or {}).get(template_id) or {})
    layer_id = profile.get("layer") or template.get("default_layer") or "GBENC_S101_feature"
    layer = ((_load_yaml_registry("spatial_layer_registry.yaml").get("layers") or {}).get(layer_id) or {})
    feature_code_map = profile.get("feature_code_map") or {}
    target_features = _s101_hazard_candidate_features(concept, profile, feature_code_map)
    feature_names = _feature_names_by_code(feature_code_map)
    resolved_feature_code_map = {}
    if profile.get("auto_resolve_feature_codes", True):
        resolved_feature_code_map = _resolve_s101_feature_code_map_from_projection(layer, target_features)
    if resolved_feature_code_map:
        feature_code_map = resolved_feature_code_map
        target_features = [name for name in target_features if name in resolved_feature_code_map]
        feature_names = _feature_names_by_code(resolved_feature_code_map)
    feature_codes = _flatten_feature_codes(feature_code_map, target_features)
    return {
        "concept_id": "navigation_hazard_object",
        "template_id": template_id,
        "template": template,
        "layer_id": layer_id,
        "layer": layer,
        "target_features": target_features,
        "feature_codes": feature_codes,
        "feature_names": feature_names,
        "result_limit": int(profile.get("result_limit") or template.get("result_limit") or S101_HAZARD_RADIUS_RESULT_LIMIT),
        "feature_code_source": "deployed_projection" if resolved_feature_code_map else "registry_fallback",
    }


def _s101_hazard_candidate_features(concept: dict, profile: dict, feature_code_map: dict) -> list[str]:
    return list(dict.fromkeys(profile.get("target_features") or []))


@lru_cache(maxsize=16)
def _resolve_s101_feature_code_map_from_projection_cached(
    relation: str,
    name_column: str,
    code_column: str,
    feature_names: tuple[str, ...],
) -> tuple[tuple[str, tuple[int, ...]], ...]:
    if not relation or not feature_names:
        return ()
    db_url = os.getenv("S101_DB_URL") or os.getenv("POSTGIS_URL")
    if not db_url:
        return ()
    schema_table = relation.split(".", 1)
    if len(schema_table) != 2:
        return ()
    schema, table = schema_table
    try:
        import psycopg2

        with psycopg2.connect(db_url, connect_timeout=3) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    f"""
                    SELECT {name_column}, array_agg(DISTINCT {code_column} ORDER BY {code_column}) AS feature_type_codes
                    FROM {schema}.{table}
                    WHERE {name_column} = ANY(%s)
                    GROUP BY {name_column}
                    ORDER BY {name_column}
                    """,
                    (list(feature_names),),
                )
                rows = []
                for name, codes in cur.fetchall():
                    if name and codes:
                        rows.append((str(name), tuple(int(code) for code in codes if code is not None)))
                return tuple(rows)
    except Exception as exc:
        logger.warning("Failed to resolve S-101 feature codes from projection", relation=relation, error=str(exc))
        return ()


def _resolve_s101_feature_code_map_from_projection(layer: dict, target_features: list[str]) -> dict[str, list[int]]:
    relation = layer.get("physical_table") or layer.get("expected_physical_table")
    name_column = layer.get("name_column", "feature_type_name")
    code_column = layer.get("code_column", "feature_type_code")
    resolved = _resolve_s101_feature_code_map_from_projection_cached(
        str(relation or ""),
        str(name_column),
        str(code_column),
        tuple(target_features),
    )
    return dict(resolved)


def _s101_hazard_feature_codes() -> list[int]:
    return _s101_hazard_radius_registry_config()["feature_codes"] or S101_HAZARD_FEATURE_CODES


def _s101_hazard_feature_names() -> dict[int, str]:
    return _s101_hazard_radius_registry_config()["feature_names"] or S101_HAZARD_FEATURE_NAMES


def _s101_hazard_target_features() -> list[str]:
    return _s101_hazard_radius_registry_config()["target_features"] or ["UnderwaterAwashRock", "Wreck", "Obstruction"]


def _s101_nearest_feature_config(target_features: list[str]) -> dict:
    template_id = "nearest_feature"
    template = ((_load_yaml_registry("query_template_registry.yaml").get("templates") or {}).get(template_id) or {})
    layer_id = template.get("default_layer") or "GBENC_S101_feature"
    layer = ((_load_yaml_registry("spatial_layer_registry.yaml").get("layers") or {}).get(layer_id) or {})
    feature_code_map = _resolve_s101_feature_code_map_from_projection(layer, target_features)
    return {
        "template_id": template_id,
        "template": template,
        "layer_id": layer_id,
        "layer": layer,
        "target_features": [name for name in target_features if name in feature_code_map],
        "feature_codes": _flatten_feature_codes(feature_code_map, target_features),
        "feature_names": _feature_names_by_code(feature_code_map),
        "result_limit": int(template.get("result_limit") or 5),
    }


def _nearest_target_features_from_query(query: str) -> list[str]:
    text = query or ""
    lowered = text.lower()
    if any(term in lowered or term in text for term in ["anchorage", "\uc815\ubc15\uc9c0", "?뺣컯吏"]):
        return ["AnchorageArea"]
    if any(term in lowered or term in text for term in ["mooring", "\uacc4\ub958", "\ubb18\ub9c1"]):
        return ["MooringArea", "MooringBuoy"]
    return []


def _looks_like_s101_nearest_feature_query(query: str) -> bool:
    text = query or ""
    lowered = text.lower()
    has_nearest = any(term in lowered or term in text for term in ["nearest", "closest", "\uac00\uae4c\uc6b4", "媛源뚯슫"])
    return has_nearest and bool(_nearest_target_features_from_query(query))


def _registered_place_aliases() -> dict[str, dict]:
    registry_data = _load_yaml_registry("place_geometry_registry.yaml")
    aliases: dict[str, dict] = {}
    place_entries = registry_data.get("entries") or registry_data.get("places") or {}
    for place_id, place in place_entries.items():
        if not isinstance(place, dict):
            continue
        names = [place.get("canonical_name"), place.get("label"), *(place.get("aliases") or [])]
        for name in names:
            if name:
                aliases[str(name).lower()] = {"place_id": place_id, **place}
    return aliases

def get_s101_dictionary():
    try:
        with open(S101_DICT_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

@lru_cache(maxsize=1)
def _load_s101_catalogue_exact() -> tuple[dict, ...]:
    try:
        with open(S101_CATALOGUE_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        return ()
    values = data.get("features") if isinstance(data, dict) else data
    if not isinstance(values, list):
        values = data.get("feature_types") or data.get("items") or [] if isinstance(data, dict) else []
    return tuple(item for item in values if isinstance(item, dict) and item.get("code"))

@lru_cache(maxsize=1)
def _load_s101_dceg_chunks_exact() -> tuple[dict, ...]:
    if not S101_DCEG_CHUNKS_PATH.exists():
        return ()
    rows = []
    try:
        with S101_DCEG_CHUNKS_PATH.open("r", encoding="utf-8") as handle:
            for line in handle:
                if line.strip():
                    rows.append(json.loads(line))
    except Exception as exc:
        logger.warning("Failed to load S-101 DCEG chunks", error=str(exc))
        return ()
    return tuple(rows)

def _is_s101_dceg_2_0_chunk(row: dict) -> bool:
    metadata = row.get("metadata") or {}
    title = str(metadata.get("title") or "")
    source_file = str(metadata.get("source_file") or "")
    return (
        metadata.get("product_id") == "S-101"
        and metadata.get("document_type") == "dceg"
        and metadata.get("version") == "2.0.0"
        and ("DCEG" in title or "DCEG" in source_file)
    )

def _score_s101_dceg_chunk(row: dict, feature: dict) -> int:
    metadata = row.get("metadata") or {}
    text = str(row.get("text") or "")
    lowered = text.lower()
    code = str(feature.get("code") or "")
    name = str(feature.get("name") or code)
    aliases = [str(alias) for alias in feature.get("aliases") or []]
    score = 0
    target_feature_phrase = f"s-101 geo feature: {name.lower()}"
    has_any_geo_feature_table = "s-101 geo feature:" in lowered
    has_target_instruction = (
        "if it is required to encode an anchorage" in lowered
        or f"using the feature {name.lower()}" in lowered
        or f"using an {name.lower()} feature" in lowered
    )
    for term in [code, name, *aliases]:
        if term and term.lower() in lowered:
            score += 20
    related = {str(item).lower() for item in metadata.get("related_features") or []}
    if name.lower() in related or code.lower() in related:
        score += 30
    if target_feature_phrase in lowered:
        score += 200
    elif has_any_geo_feature_table:
        score -= 120
    if "iho definition:" in lowered and target_feature_phrase in lowered:
        score += 60
    if "allowable encoding value" in lowered:
        score += 25
    if "if it is required to encode" in lowered or "remarks:" in lowered:
        score += 60
    if not target_feature_phrase in lowered and not has_target_instruction:
        score -= 80
    if "associated to:" in lowered or "role type role associated with" in lowered:
        score -= 100
    if "................................" in text:
        score -= 40
    return score

def _s101_dceg_docs_for_feature_exact(feature: dict, limit: int = 2) -> list[dict]:
    candidates = []
    for row in _load_s101_dceg_chunks_exact():
        if not _is_s101_dceg_2_0_chunk(row):
            continue
        score = _score_s101_dceg_chunk(row, feature)
        if score > 0:
            candidates.append((score, row))
    docs = []
    seen = set()
    for _, row in sorted(candidates, key=lambda item: item[0], reverse=True):
        chunk_id = str(row.get("chunk_id") or "")
        if not chunk_id or chunk_id in seen:
            continue
        seen.add(chunk_id)
        metadata = row.get("metadata") or {}
        docs.append({
            "document_id": chunk_id,
            "title": metadata.get("title") or "S-101 Annex A DCEG Ed. 2.0.0",
            "version": metadata.get("version") or "2.0.0",
            "section": metadata.get("section"),
            "page": metadata.get("page_no", "N/A"),
            "source": metadata.get("source_id") or "s101_dceg_2_0_0",
            "source_id": metadata.get("source_id"),
            "source_file": metadata.get("source_file"),
            "document_type": "dceg",
            "excerpt_reference": str(row.get("text") or ""),
            "retrieved_at": datetime.utcnow().isoformat() + "Z",
            "relevance_score": 1.0,
            "chunk_id": chunk_id,
        })
        if len(docs) >= limit:
            break
    return docs

def _exact_s101_feature_match(query: str) -> dict | None:
    lowered = (query or "").lower()
    if "s-101" not in lowered and "s101" not in lowered and "feature catalogue" not in lowered:
        return None
    if not any(term in lowered or term in (query or "") for term in ("definition", "encoding", "dceg", "instruction", "guidance", "정의", "설명", "인코딩", "지침", "근거", "feature catalogue")):
        return None
    for feature in _load_s101_catalogue_exact():
        code = str(feature.get("code") or "")
        name = str(feature.get("name") or code)
        aliases = [str(alias) for alias in feature.get("aliases") or []]
        query_aliases = S101_FEATURE_QUERY_ALIASES.get(code, [])
        if any(token and token.lower() in lowered for token in [code, name, *aliases, *query_aliases]):
            return feature
    return None

def _exact_s100_s101_relation_match(query: str) -> bool:
    lowered = (query or "").lower()
    if not ("s-100" in lowered or "s100" in lowered):
        return False
    if not ("s-101" in lowered or "s101" in lowered):
        return False
    return any(term in lowered or term in (query or "") for term in ("relation", "relationship", "관계", "설명", "차이", "기반"))

def _as_float(value):
    if value in (None, ""):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None

NON_DERIVED_CONCEPT_TERMS = {
    "\ubd80\uadfc",
    "\uadfc\ucc98",
    "\uc8fc\ubcc0",
    "\uc774\ub0b4",
    "\ubc18\uacbd",
    "\uac70\ub9ac",
    "\ucc3e\uc544",
    "\ucc3e\uc544\uc918",
    "\uc0ac\uace0",
    "\uc774\ub825",
    "temporary placing",
    "temporary storage",
    "fine sand",
    "movable body type wave converter",
    "transverse joints",
    "side thruster",
    "cofferdam",
}


def _valid_derived_concept(value: Any) -> str | None:
    text = str(value or "").strip()
    if not text or text in NON_DERIVED_CONCEPT_TERMS:
        return None
    concepts = (_load_yaml_registry("derived_concept_registry_v2.yaml").get("derived_concepts") or {})
    legacy = (_load_yaml_registry("derived_concept_registry.yaml").get("derived_concepts") or {})
    known = set(concepts) | set(legacy)
    known.update(
        str(item.get("concept_id"))
        for item in list(concepts.values()) + list(legacy.values())
        if isinstance(item, dict) and item.get("concept_id")
    )
    known.update({"accident_event", "dynamic_traffic", "dataset_embedding_provenance"})
    return text if text in known else None


def _as_unique_text_list(value: Any) -> list[str]:
    if value is None:
        return []
    values = value if isinstance(value, list) else [value]
    return list(dict.fromkeys(str(item).strip() for item in values if str(item or "").strip()))


def _sanitize_graph_context_for_execution(raw_context: dict | None, query: str, seed_context: dict | None) -> dict:
    """Keep GraphRAG recall broad while preventing unverified candidates from becoming executable slots."""
    if not isinstance(raw_context, dict):
        return {}
    seed_context = seed_context or {}
    sanitized = dict(raw_context)
    candidate_target_features = _as_unique_text_list(raw_context.get("target_features"))
    candidate_target_layers = _as_unique_text_list(raw_context.get("target_layers"))
    candidate_dynamic_layers = _as_unique_text_list(raw_context.get("target_dynamic_layers"))
    candidate_derived = _as_unique_text_list(raw_context.get("derived_concepts"))
    query_lower = (query or "").lower()

    explicit_seed_features = []
    candidate_feature_keys = {item.lower() for item in candidate_target_features}
    for feature in _as_unique_text_list(seed_context.get("target_features")):
        if feature.lower() in candidate_feature_keys and feature.lower() in query_lower:
            explicit_seed_features.append(feature)

    verified_derived = [item for item in candidate_derived if _valid_derived_concept(item)]
    seed_derived = [item for item in _as_unique_text_list(seed_context.get("derived_concepts")) if _valid_derived_concept(item)]
    verified_derived = list(dict.fromkeys(seed_derived + verified_derived))

    sanitized["candidate_target_features"] = candidate_target_features
    sanitized["candidate_target_layers"] = candidate_target_layers
    sanitized["candidate_target_dynamic_layers"] = candidate_dynamic_layers
    sanitized["candidate_derived_concepts"] = candidate_derived
    sanitized["target_features"] = explicit_seed_features
    sanitized["target_layers"] = []
    sanitized["target_dynamic_layers"] = []
    sanitized["derived_concepts"] = verified_derived
    sanitized["candidate_only_policy"] = {
        "policy_id": "candidate_recall_resolved_precision_v1",
        "candidate_fields": [
            "candidate_target_features",
            "candidate_target_layers",
            "candidate_target_dynamic_layers",
            "candidate_derived_concepts",
            "candidate_agents",
            "candidate_tools",
        ],
        "resolved_fields": ["target_features", "target_layers", "target_dynamic_layers", "derived_concepts"],
        "notes": [
            "GraphRAG and S-101 catalogue matches are recall candidates.",
            "Only explicit query seeds or registry-verified derived concepts are promoted into resolved fields.",
        ],
    }
    hints = dict(raw_context.get("execution_hints") or {})
    hints["candidate_requires_spatial_analysis"] = bool(hints.get("requires_spatial_analysis"))
    hints["requires_spatial_analysis"] = bool(explicit_seed_features and seed_context.get("reference_geometry"))
    sanitized["execution_hints"] = hints
    return sanitized


def _enrich_extracted_slots(slots: dict | None, norm_result: dict | None) -> dict:
    """Keep normalized terms and executable spatial slots in one payload."""
    enriched = dict(slots or {})
    norm_result = norm_result or {}
    canonical_terms = norm_result.get("canonical_terms") or []
    candidate_contexts = norm_result.get("candidate_contexts") or []
    if canonical_terms:
        enriched.setdefault("canonical_terms", canonical_terms)
        valid_concepts = [term for term in canonical_terms if _valid_derived_concept(term)]
        if valid_concepts:
            enriched.setdefault("derived_concepts", valid_concepts)
            if not _valid_derived_concept(enriched.get("derived_concept")):
                enriched["derived_concept"] = valid_concepts[0]
        elif not _valid_derived_concept(enriched.get("derived_concept")):
            enriched.pop("derived_concept", None)
    if candidate_contexts:
        enriched.setdefault("candidate_contexts", candidate_contexts)
        if not enriched.get("context"):
            enriched["context"] = candidate_contexts[0]
    if enriched.get("distance_m") is not None:
        enriched["distance_m"] = _as_float(enriched.get("distance_m"))
    return enriched

def _context_value(ctx, key, default=None):
    if isinstance(ctx, dict):
        return ctx.get(key, default)
    return getattr(ctx, key, default) if ctx is not None else default

def _merge_plan_slots(req: AgentRequest, state: OrchestratorState, ctx_res) -> dict:
    extracted = dict(state.get("extracted_slots") or req.previous_agent_outputs.get("extracted_slots", {}) or {})
    resolved_metadata = req.previous_agent_outputs.get("resolved_metadata", {})
    target_term = (
        extracted.get("target_term")
        or resolved_metadata.get("input_term")
        or (req.parsed_intent.target_objects[0] if req.parsed_intent and req.parsed_intent.target_objects else None)
    )
    slots = {
        **extracted,
        "location": extracted.get("location") or (req.spatial_context.base_location if req.spatial_context else None),
        "location_text": extracted.get("location_text") or extracted.get("location") or (req.spatial_context.base_location if req.spatial_context else None),
        "distance_m": extracted.get("distance_m") if extracted.get("distance_m") is not None else (req.spatial_context.buffer_distance if req.spatial_context else None),
        "target_term": target_term,
    }
    if _context_value(ctx_res, "selected_context") and not slots.get("context"):
        slots["context"] = _context_value(ctx_res, "selected_context")
    if _context_value(ctx_res, "analysis_type") and not slots.get("analysis_type"):
        slots["analysis_type"] = _context_value(ctx_res, "analysis_type")
    # Resolver metadata describes FC concepts, not a dataset's numeric namespace.
    # A source-bound executor/validator supplies physical codes independently.
    features = [r.get('feature_name') for r in resolved_metadata.get('resolved_features', []) if r.get('feature_name')]
    if features and not slots.get('target_features') and not resolved_metadata.get('needs_clarification'):
        slots['target_features'] = features
    return slots

def _looks_like_time_series_query(query: str) -> bool:
    lowered = (query or "").lower()
    keywords = [
        "time-series",
        "timeseries",
        "time series",
        "station",
        "observation",
        "sensor",
        "missing",
        "anomaly",
        "forecast",
        "prediction",
        "predict",
        "schedule",
        "tide",
        "spring tide",
        "weather",
        "typhoon",
        "wave",
        "대조기",
        "조석",
        "조위",
        "물때",
        "만조",
        "간조",
        "일정",
        "기상",
        "태풍",
        "풍속",
        "파고",
        "해상예보",
        "예보",
        "confidence interval",
        "horizon",
        "시계열",
        "관측소",
        "결측",
        "이상치",
        "예측",
        "신뢰구간",
        "\uc774\uc0c1\uce58",
        "\uc2dc\uacc4\uc5f4",
        "source_path=",
        "timestamp_column=",
        "value_column=",
    ]
    return any(keyword in lowered or keyword in (query or "") for keyword in keywords)

def _looks_like_explicit_time_series_request(query: str) -> bool:
    lowered = (query or "").lower()
    return any(key in lowered for key in ["dataset_id=", "source_path=", "timestamp_column=", "value_column="])

def _extract_key_value_slots(query: str) -> dict:
    import re

    slots = {}
    for key in [
        "dataset_id",
        "source_path",
        "timestamp_column",
        "value_column",
        "station_column",
        "station_id",
        "start_time",
        "end_time",
        "z_threshold",
        "horizon_steps",
        "confidence_level",
        "model_endpoint",
    ]:
        match = re.search(rf"{key}\s*[=:]\s*([^\s,]+)", query or "")
        if match:
            slots[key] = match.group(1).strip().strip("'\"")
    if slots:
        slots["filters"] = dict(slots)
    return slots


def _extract_temporal_window_from_query(query: str) -> dict | None:
    text = query or ""
    lowered = text.lower()
    import re

    if any(term in lowered or term in text for term in ["최근 1년", "최근 일년", "지난 1년", "last year", "past year"]):
        return {"preset": "last_1_year", "duration": "P1Y", "source": "query_text"}
    match = re.search(r"(?:최근|지난)\s*(\d+)\s*(년|개월|달|일)", text)
    if match:
        value = int(match.group(1))
        unit = match.group(2)
        designator = {"년": "Y", "개월": "M", "달": "M", "일": "D"}[unit]
        return {"preset": f"last_{value}_{unit}", "duration": f"P{value}{designator}", "source": "query_text"}
    return None


def _looks_like_external_tide_query(query: str) -> bool:
    text = query or ""
    lowered = text.lower()
    # Definition questions such as "조석예보란" do not require live data.
    if _looks_like_definition_question(text):
        return False
    return any(term in lowered or term in text for term in [
        "대조기",
        "조석",
        "조위",
        "물때",
        "만조",
        "간조",
        "tide",
        "spring tide",
        "대조기",
        "조석",
        "조위",
        "물때",
        "만조",
        "간조",
        "일정",
    ])


def _looks_like_external_weather_query(query: str) -> bool:
    text = query or ""
    lowered = text.lower()
    if _looks_like_definition_question(text):
        return False
    return any(term in lowered or term in text for term in [
        "기상",
        "태풍",
        "풍속",
        "파고",
        "해상예보",
        "예보",
        "weather",
        "typhoon",
        "wave",
        "기상",
        "태풍",
        "풍속",
        "파고",
        "해상예보",
        "예보",
    ])

def _external_domain_for_query(query: str) -> str | None:
    if _looks_like_external_tide_query(query):
        return "khoa_tide_prediction"
    if _looks_like_external_weather_query(query):
        return "marine_weather"
    return None

def _external_domain_bound(domain: str | None) -> bool:
    if not domain:
        return False
    try:
        with open(TIME_SERIES_REGISTRY_PATH, "r", encoding="utf-8") as f:
            text = f.read().lower()
    except Exception:
        return False
    lowered = domain.lower()
    return lowered in text and any(marker in text for marker in ["execution_status: ready", "forecast_status: ready", "api_status: ready"])

def _should_fast_external_requirement(query: str) -> bool:
    domain = _external_domain_for_query(query)
    return bool(domain and not _external_domain_bound(domain))

def _external_requirement_payload(query: str, domain: str) -> dict:
    if domain == "marine_weather":
        return {
            "status": "PENDING_EXTERNAL_DATA_BINDING",
            "domain": domain,
            "query": query,
            "need": "official_marine_weather_observation_or_forecast",
            "reason": "Marine weather, typhoon, wind, wave, and forecast queries require official external marine weather data.",
            "local_rag_suitable": False,
            "web_search_performed": False,
            "recommended_sources": ["KMA marine weather forecast", "KHOA marine observation", "official typhoon and wave forecast feeds"],
            "blockers": ["BLOCKED_DATA: external time-series source is not bound: marine_weather"],
            "next_action": "Register and bind the external source, then rerun the same query through the normal graph path.",
        }
    return {
        "status": "PENDING_EXTERNAL_DATA_BINDING",
        "domain": "khoa_tide_prediction",
        "query": query,
        "need": "official_tide_prediction_time_series",
        "reason": "Spring tide/tide schedule queries require official tide prediction time-series data.",
        "local_rag_suitable": False,
        "web_search_performed": False,
        "recommended_sources": ["KHOA/data.go.kr TideBED predicted tide level", "KHOA tide forecast", "KHOA tide station and port mapping"],
        "blockers": ["BLOCKED_DATA: external time-series source is not bound: khoa_tide_prediction"],
        "next_action": "Register and bind the external source, then rerun the same query through the normal graph path.",
    }


def _looks_like_standard_rag_query(query: str) -> bool:
    text = query or ""
    lowered = text.lower()
    if _looks_like_dataset_evidence_query(text):
        return False
    if _looks_like_definition_question(text):
        return True
    return any(term in lowered or term in text for term in [
        "s-100",
        "s-101",
        "feature catalogue",
        "dceg",
        "wreck",
        "obstruction",
        "standard",
        "catalogue",
        "정의",
        "기준",
        "표준",
        "카탈로그",
        "근거",
        "문서",
        "규정",
        "설명",
        "요약",
    ])


@lru_cache(maxsize=1)
def _marine_term_names() -> frozenset[str]:
    path = Path(__file__).resolve().parents[2] / "outputs" / "dictionaries" / "marine_term_dictionary.yaml"
    if not path.exists():
        return frozenset()
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except Exception:
        return frozenset()
    terms = data.get("terms", data) if isinstance(data, dict) else {}
    names: set[str] = set()
    for key, value in terms.items():
        if not isinstance(value, dict):
            continue
        candidates = [key, value.get("canonical_term"), *(value.get("aliases") or [])]
        names.update("".join(str(item).split()).lower() for item in candidates if item)
    return frozenset(names)


def _normalize_definition_term(value: Any) -> str:
    return re.sub(r"[^0-9a-z가-힣]+", "", str(value or "").casefold())


@lru_cache(maxsize=1)
def _verified_definition_entries() -> dict[str, dict[str, Any]]:
    entries: dict[str, dict[str, Any]] = {}
    curated = _load_yaml_registry("definition_term_registry.yaml")
    for term_id, raw in (curated.get("terms") or {}).items():
        if not isinstance(raw, dict) or raw.get("verification_status") != "VERIFIED":
            continue
        entry = {"term_id": term_id, "source_kind": "verified_definition_registry", **raw}
        for value in [entry.get("canonical_term"), *(entry.get("aliases") or [])]:
            key = _normalize_definition_term(value)
            if key:
                entries[key] = entry
    _add_marine_dictionary_definitions(entries)
    _add_s101_catalogue_definitions(entries)
    return entries


def _add_s101_catalogue_definitions(entries: dict[str, dict[str, Any]]) -> None:
    for raw in _load_s101_catalogue_exact():
        code = str(raw.get("code") or "").strip()
        name = str(raw.get("name") or code).strip()
        definition = str(raw.get("definition") or "").strip()
        if not code or not definition:
            continue
        aliases = [code, *(raw.get("aliases") or []), *S101_FEATURE_QUERY_ALIASES.get(code, [])]
        entry = {
            "term_id": code, "canonical_term": name, "aliases": aliases,
            "definition_ko": definition, "source_title": "S-101 Feature Catalogue 2.0.0",
            "source_ref": raw.get("source") or "data/s101_catalogue.json", "context": "standard",
            "verification_status": "CATALOGUE_SOURCE", "source_kind": "s101_feature_catalogue",
        }
        for value in [code, name, *aliases]:
            key = _normalize_definition_term(value)
            if key and key not in entries:
                entries[key] = entry
def _add_marine_dictionary_definitions(entries: dict[str, dict[str, Any]]) -> None:
    path = ROOT_DIR / "outputs" / "dictionaries" / "marine_term_dictionary.yaml"
    try:
        document = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except Exception as exc:
        logger.warning("Failed to load marine term definitions", error=str(exc))
        return
    for term_id, raw in (document.get("terms") or {}).items():
        definitions = raw.get("definitions") or [] if isinstance(raw, dict) else []
        if not definitions:
            continue
        canonical = str(raw.get("canonical_term") or term_id).strip()
        entry = {
            "term_id": str(term_id), "canonical_term": canonical,
            "aliases": raw.get("aliases") or [], "definition_ko": str(definitions[0]).strip(),
            "source_title": "해양수산 용어사전", "source_ref": "outputs/dictionaries/marine_term_dictionary.yaml",
            "context": (raw.get("contexts") or ["maritime_domain"])[0],
            "verification_status": raw.get("verification_status") or "DICTIONARY_SOURCE",
            "source_kind": "marine_term_dictionary",
        }
        for value in [canonical, term_id, *(entry["aliases"] or [])]:
            key = _normalize_definition_term(value)
            if key and key not in entries:
                entries[key] = entry


def _definition_subject(query: str) -> str:
    text = str(query or "").strip().rstrip("?!. ").strip()
    suffix = re.fullmatch(r"(.+?)(?:이란|란)", text)
    if suffix:
        return suffix.group(1).strip()
    explicit = re.fullmatch(r"(.+?)(?:의)?\s*(?:정의|뜻|의미|개념)(?:은|는|이|가|을|를)?(?:\s*(?:무엇|뭐야|알려줘|설명해줘))?", text)
    if explicit:
        return explicit.group(1).strip()
    what_is = re.fullmatch(r"(.+?)(?:은|는|이|가)?\s*(?:무엇|뭐야|뭔가)", text)
    return what_is.group(1).strip() if what_is else text


def _definition_registry_match(query: str) -> dict[str, Any] | None:
    key = _normalize_definition_term(_definition_subject(query))
    return _verified_definition_entries().get(key)


def _looks_like_exact_marine_term(query: str) -> bool:
    entry = resolve_definition(query)
    if entry:
        return True
    text = str(query or "").strip().strip("\"'“”‘’").rstrip("?").strip()
    return bool(text and "".join(text.split()).lower() in _marine_term_names())


def _has_operational_query_slots(query: str) -> bool:
    text = str(query or "").strip()
    lowered = text.lower()
    temporal = re.search(
        r"(?:오늘|내일|모레|현재|실시간|최신|최근|일정|시간표|"
        r"\d{1,4}\s*(?:년|월|일|시)|\d{4}[-./]\d{1,2}(?:[-./]\d{1,2})?)", text,
    )
    spatial = re.search(
        r"(?:인천|부산|목포|울산|여수|제주|독도|[가-힣A-Za-z]+항(?:\s*입구)?|"
        r"앞바다|연안|해역|근처|주변|반경|\d+(?:\.\d+)?\s*(?:km|m|킬로|미터))", text, re.I,
    )
    execution = any(term in lowered or term in text for term in [
        "만조", "간조", "조위 예측", "예측값", "관측값", "시계열", "forecast value",
        "조회해", "계산해", "분석해", "시간 알려", "일정 알려",
    ])
    return bool(temporal or spatial or execution)


def _definition_suffix_term(query: str) -> str | None:
    text = str(query or "").strip().strip("\"'“”‘’").rstrip("?").strip()
    match = re.fullmatch(r"(.+?)(?:이란|란)", text)
    if not match:
        return None
    candidate = match.group(1).strip()
    return candidate if len(candidate) > 1 and _looks_like_exact_marine_term(candidate) else None


# Final combined definition classifier: morphology + dictionary authority +
# absence of temporal, spatial, numeric, or executable-analysis slots.
def _looks_like_definition_question(query: str) -> bool:
    return is_definition_query(query) or (not _has_operational_query_slots(query) and _definition_suffix_term(query) is not None)


def _looks_like_legal_rag_query(query: str) -> bool:
    text = query or ""
    lowered = text.lower()
    if _looks_like_dataset_evidence_query(text):
        return False
    return any(term in lowered or term in text for term in [
        "legal",
        "notice",
        "law",
        "\ubc95\ub839",
        "\uace0\uc2dc",
        "\uaddc\uc815",
        "\ud1b5\ud56d\ub839",
        "\ud1b5\ud56d \uba85\ub839",
        "\ud1b5\ud56d\uba85\ub839",
        "\ud1b5\ud56d \uaddc\uc815",
        "\ud1b5\ud56d\uaddc\uc815",
        "\ud574\uc0c1\uad50\ud1b5\uc548\uc804",
        "abc-999",
    ])

def _looks_like_traffic_document_query(query: str) -> bool:
    text = query or ""
    lowered = text.lower()
    explicit = [
        "\ud1b5\ud56d\ub839",
        "\ud1b5\ud56d \uba85\ub839",
        "\ud1b5\ud56d\uba85\ub839",
        "\ud1b5\ud56d \uaddc\uc815",
        "\ud1b5\ud56d\uaddc\uc815",
        "\ud1b5\ud56d \ubc95\ub839",
        "\ud1b5\ud56d\ubc95\ub839",
        "traffic regulation",
        "traffic order",
        "navigation order",
    ]
    if any(term in lowered or term in text for term in explicit):
        return True
    return "\ud1b5\ud56d" in text and any(term in text for term in ["\ub839", "\ubc95\ub839", "\uace0\uc2dc", "\uaddc\uc815", "\uba85\ub839", "\uc9c0\uce68"])

def _looks_like_no_evidence_document_query(query: str) -> bool:
    text = query or ""
    lowered = text.lower()
    return any(term in lowered or term in text for term in [
        "imaginaryfeature",
        "abc-999",
        "\uc874\uc7ac\ud558\uc9c0 \uc54a\ub294",
        "\uc5c6\ub294",
    ])

LEGAL_NOTICE_STOPWORDS = {
    "고시",
    "법령",
    "규정",
    "근거",
    "관련",
    "내용",
    "설명",
    "찾아줘",
    "알려줘",
    "보여줘",
    "요약",
    "notice",
    "legal",
    "law",
}


def _legal_notice_query_terms(query: str) -> list[str]:
    text = query or ""
    raw_terms = re.findall(r"[0-9A-Za-z가-힣·ㆍ-]{2,}", text)
    terms: list[str] = []
    for term in raw_terms:
        cleaned = _strip_korean_particles(term).strip("`'\".,;:!?[]{}")
        cleaned = re.sub(r"(?:은|는|이|가|을|를|로|으로|에서|에게|까지|부터|인지|해줘|해주세요|찾아줘|알려줘|보여줘)$", "", cleaned)
        if len(cleaned) < 2:
            continue
        if cleaned.lower() in LEGAL_NOTICE_STOPWORDS or cleaned in LEGAL_NOTICE_STOPWORDS:
            continue
        terms.append(cleaned)
    return list(dict.fromkeys(terms))[:12]


def _requested_notice_families(query: str, families: dict | None = None) -> list[str]:
    text = query or ""
    lowered = text.lower()
    families = families or (((_load_yaml_registry("legal_notice_registry.yaml").get("registries") or {}).get("notice_families") or {}))
    matched = []
    if not isinstance(families, dict):
        return []
    for family_id, family in families.items():
        if not isinstance(family, dict):
            continue
        aliases = [family.get("label_ko"), *(family.get("aliases") or [])]
        for alias in aliases:
            alias_text = str(alias or "").strip()
            if not alias_text:
                continue
            for occurrence in re.finditer(re.escape(alias_text), text, re.I):
                matched.append((occurrence.start(), occurrence.end(), str(family_id)))
    surviving = [item for item in matched if not any(
        other[0] <= item[0] and item[1] <= other[1] and other[:2] != item[:2] and other[2] != item[2]
        for other in matched)]
    spans = {family: {item[:2] for item in surviving if item[2] == family} for _, _, family in surviving}
    surviving = [item for item in surviving if not any(spans[item[2]] < other for family, other in spans.items() if family != item[2])]
    return list(dict.fromkeys(item[2] for item in sorted(surviving, key=lambda item: item[1]-item[0], reverse=True)))


def _requested_port_name(query: str) -> str | None:
    match = re.search(r"([가-힣]{2,12}항)", query or "")
    return match.group(1) if match else None


def _looks_like_navigation_risk_analysis(query: str) -> bool:
    """Detect causal navigation-risk questions, not generic document searches."""
    text = query or ""
    lowered = text.lower()
    navigation_terms = ["통항", "항행", "항로", "navigation", "transit"]
    risk_terms = ["위험", "위험도", "risk", "hazard"]
    analysis_terms = ["왜", "이유", "원인", "요인", "설명", "분석", "때문"]
    return (
        any(term in lowered or term in text for term in navigation_terms)
        and any(term in lowered or term in text for term in risk_terms)
        and any(term in lowered or term in text for term in analysis_terms)
    )


def _legal_query_with_spatial_context(state: OrchestratorState, query: str) -> tuple[str, str | None]:
    """Ground deictic expressions such as '이 해역' in request spatial context."""
    spatial = _spatial_context_dict(state)
    location = str(spatial.get("base_location") or spatial.get("location_text") or "").strip() or None
    if not location:
        location, _, _ = _nearest_port_from_map_context(spatial)
    if location and location not in query:
        return f"{query} {location}", location
    return query, location


def _nearest_port_from_map_context(spatial: dict) -> tuple[str | None, str | None, float | None]:
    from services.orchestrator.port_context import resolve_port_context, PortContextError
    try:
        result = resolve_port_context("", spatial)
        return result["port"], result["port_geometry"], result["distance_m"]
    except PortContextError:
        return None, None, None


def _legal_notice_documents_for_query(query: str, limit: int = 5) -> list[dict]:
    if _looks_like_no_evidence_document_query(query):
        return []
    registry = _load_yaml_registry("legal_notice_registry.yaml")
    registries = registry.get("registries") or {}
    notices = (registries.get("legal_notices") or {})
    laws = (registries.get("laws") or {})
    authorities = (registries.get("authorities") or {})
    families = (registries.get("notice_families") or {})
    if not isinstance(notices, dict):
        return []
    text = query or ""
    lowered = text.lower()
    terms = _legal_notice_query_terms(text)
    requested_port = _requested_port_name(text)
    requested_families = _requested_notice_families(text, families)
    legal_intent = _looks_like_legal_rag_query(text) or bool(requested_families) or _looks_like_navigation_risk_analysis(text)
    if not legal_intent:
        return []

    scored: list[tuple[int, str, dict]] = []
    for notice_id, notice in notices.items():
        if not isinstance(notice, dict):
            continue
        haystack_parts = [
            notice_id,
            notice.get("title_ko"),
            notice.get("notice_no"),
            notice.get("notice_type"),
            notice.get("notice_family"),
            notice.get("summary_ko"),
            " ".join(str(item) for item in notice.get("ports") or []),
            " ".join(str(item) for item in notice.get("scope_keywords") or []),
            " ".join(str(item) for item in notice.get("governs_layers") or []),
        ]
        haystack = " ".join(str(part or "") for part in haystack_parts)
        haystack_lower = haystack.lower()
        notice_ports = [str(item) for item in notice.get("ports") or []]
        if requested_port and requested_port not in notice_ports and requested_port not in haystack:
            continue
        notice_family = str(notice.get("notice_family") or "")
        score = 0
        if requested_port and (requested_port in notice_ports or requested_port in haystack):
            score += 8
        if requested_families:
            if notice_family in requested_families:
                score += 10
            else:
                continue
        for term in terms:
            term_lower = term.lower()
            if term in haystack or term_lower in haystack_lower:
                score += 3 if term == requested_port else 2
        if not terms and _looks_like_legal_rag_query(text):
            score += 1
        if score > 0:
            scored.append((score, str(notice_id), notice))

    docs: list[dict] = []
    seen: set[str] = set()
    for score, notice_id, notice in sorted(scored, key=lambda item: (item[0], item[1]), reverse=True):
        if notice_id in seen:
            continue
        seen.add(notice_id)
        authority = authorities.get(notice.get("authority_id") or "", {}) if isinstance(authorities, dict) else {}
        basis_laws = [
            (laws.get(law_id) or {}).get("title_ko") or law_id
            for law_id in notice.get("basis_laws") or []
            if isinstance(laws, dict)
        ]
        excerpt = str(notice.get("summary_ko") or notice.get("title_ko") or "").strip()
        if basis_laws:
            excerpt += f" 근거 법령: {', '.join(str(item) for item in basis_laws)}."
        docs.append({
            "document_id": f"legal_notice:{notice_id}",
            "title": notice.get("title_ko") or notice_id,
            "version": notice.get("notice_no"),
            "section": "legal_notice_registry",
            "page": "N/A",
            "source": "data/legal_notice_registry.yaml",
            "source_id": notice_id,
            "source_file": "data/legal_notice_registry.yaml",
            "source_url": notice.get("source_url"),
            "document_type": "legal_notice",
            "notice_no": notice.get("notice_no"),
            "notice_date": notice.get("notice_date"),
            "effective_date": notice.get("effective_date"),
            "authority": authority.get("name_ko") or notice.get("authority_id"),
            "notice_family": notice.get("notice_family"),
            "notice_family_label": (families.get(notice.get("notice_family") or "", {}) or {}).get("label_ko") if isinstance(families, dict) else None,
            "ports": notice.get("ports") or [],
            "basis_laws": basis_laws,
            "governs_layers": notice.get("governs_layers") or [],
            "scope_keywords": notice.get("scope_keywords") or [],
            "spatial_binding_status": notice.get("spatial_binding_status"),
            "excerpt_reference": excerpt,
            "retrieved_at": datetime.utcnow().isoformat() + "Z",
            "relevance_score": min(1.0, score / 18),
        })
        if len(docs) >= limit:
            break
    return docs


def _legal_notice_answer(query: str, docs: list[dict]) -> str:
    if not docs:
        return ""
    port_label = _requested_port_name(query or "")
    if port_label:
        lead = f"{port_label} 관련 고시/행정규칙 근거를 로컬 authoritative registry에서 찾았습니다."
    else:
        lead = "질의와 관련된 법령/고시 근거를 로컬 authoritative registry에서 찾았습니다."
    rows = []
    for index, doc in enumerate(docs[:4], start=1):
        date_text = doc.get("effective_date") or doc.get("notice_date") or "시행일 미상"
        notice_no = doc.get("notice_no") or "고시번호 미상"
        summary = str(doc.get("excerpt_reference") or "").strip()
        spatial_status = doc.get("spatial_binding_status")
        spatial_note = ""
        if spatial_status == "pending_geometry_ingest":
            spatial_note = " 현재 로컬 공간 polygon 적재 여부는 별도 확인이 필요합니다."
        elif spatial_status == "not_spatial_polygon":
            spatial_note = " 이 항목은 문서/운영 기준 근거이며 독립 polygon 레이어가 아닐 수 있습니다."
        rows.append(f"{index}. {doc.get('title')}({notice_no}, 시행 {date_text}): {summary}{spatial_note}")
    return lead + " " + " ".join(rows) + " 상세 조항과 별표는 근거 상세정보의 원문 링크에서 확인할 수 있습니다."


def _navigation_risk_answer(query: str, docs: list[dict]) -> str:
    """Explain regulated risk factors without claiming an empirical risk score."""
    port = _requested_port_name(query) or "해당 해역"
    factors: list[str] = []
    factor_map = {
        "fairway_area": "지정 항로와 항법 준수 필요",
        "speed_restriction_area": "구역별 속력 제한",
        "anchorage_area": "정박지·정박금지구역 관리",
        "vessel_traffic_control_area": "선박교통관제와 입출항 질서 준수 필요",
        "tug_operation": "접·이안 시 예선 운용 조건",
        "berth_operation": "부두 접·이안 및 계류 운용 조건",
    }
    for doc in docs:
        for layer in doc.get("governs_layers") or []:
            label = factor_map.get(str(layer))
            if label and label not in factors:
                factors.append(label)
    factor_text = ", ".join(factors) if factors else "항로·정박·속력·관제 등 통항 조건"
    titles = ", ".join(str(doc.get("title")) for doc in docs[:3])
    return (
        f"{port}의 통항위험이 높다고 판단할 수 있는 규제상 요인은 {factor_text}입니다. "
        f"이는 {titles}의 적용 항목을 종합한 결과입니다. "
        "다만 고시의 존재만으로 실제 위험도가 높다는 사실이나 확률을 확정할 수는 없습니다. "
        "실제 위험 수준을 판정하려면 같은 시공간의 AIS 통항밀도, 사고이력, 수심·기상 자료를 함께 분석해야 합니다."
    )

def _looks_like_dataset_evidence_query(query: str) -> bool:
    from services.orchestrator.request_obligations import required_outputs
    # A document search about data quality is not a request for ingestion provenance.
    if re.search(r'(?:문서|논문|보고서).*(?:검색|찾아|요약)', query or '') and not re.search(
            r'(?:적재|임베딩|embedding|document_chunks|provenance|처리\s*이력|Dataset[/\\]|\.csv|\.zip)', query or '', re.I):
        return False
    if 'data_processing_provenance' in required_outputs(query):
        return True
    if re.search(r"(?:통항량|교통량).*(?:분석|집계|요약|보여)", query or ""):
        return False
    text = query or ""
    lowered = text.lower()
    dataset_terms = [
        "dataset",
        "data set",
        "csv",
        "zip",
        "shp",
        "geojson",
        "\ub370\uc774\ud130\uc14b",
        "\ub370\uc774\ud130 \uc14b",
        "\ub370\uc774\ud130",
        "\ud30c\uc77c",
        "\uc801\uc7ac",
        "\uc784\ubca0\ub529",
        "\ud559\uc2b5",
        "embedding",
        "embedded",
        "evidence",
        "document_chunks",
        "knowledge.document_chunks",
    ]
    provenance_terms = [
        "\uadfc\uac70",
        "\ucd9c\ucc98",
        "\uc6d0\ucc9c",
        "\uc801\uc7ac",
        "\uac80\uc99d",
        "\ud559\uc2b5",
        "\uc784\ubca0\ub529",
        "\ub418\uc5c8",
        "\ub410",
        "\ud588",
        "\ud655\uc778",
        "source",
        "provenance",
        "basis",
        "coverage",
        "chunk",
        "chunks",
    ]
    file_like = bool(re.search(r"(?:Dataset[/\\]|\.csv|\.zip|\.shp|\.geojson|_[0-9]{8})", text, re.I))
    has_dataset_context = any(term in lowered or term in text for term in dataset_terms)
    has_provenance = any(term in lowered or term in text for term in provenance_terms)
    return file_like or (has_dataset_context and has_provenance)

def _looks_like_traffic_query(query: str) -> bool:
    text = query or ""
    lowered = text.lower()
    if _looks_like_traffic_document_query(text):
        return False
    if _requested_spatial_layer_targets(text) and not re.search(r"통항량|교통량|밀도|항적|traffic volume|\bais\b|v-pass", lowered):
        return False
    return any(term in lowered or term in text for term in [
        "ais",
        "v-pass",
        "vpass",
        "traffic",
        "통항",
        "항적",
        "어선",
        "밀도",
        "패턴",
        "\ud1b5\ud56d",
        "\ud56d\uc801",
        "\uc5b4\uc120",
        "\ubc00\ub3c4",
        "\ud328\ud134",
    ])

def _looks_like_vts_control_query(query: str) -> bool:
    text = query or ""
    lowered = text.lower()
    return any(term in lowered or term in text for term in [
        "vts",
        "vessel traffic control",
        "traffic control area",
        "\ud574\uc0c1\uad50\ud1b5\uad00\uc81c",
        "\ud574\uc0c1\uad50\ud1b5\uad00\uc81c\uad6c\uc5ed",
        "\uc120\ubc15\uad50\ud1b5\uad00\uc81c",
        "\uad00\uc81c\uad6c\uc5ed",
        "\uad00\uc81c",
    ])

def _looks_like_spatial_query(query: str) -> bool:
    text = query or ""
    lowered = text.lower()
    return any(term in lowered or term in text for term in [
        "km",
        "m 이내",
        "이내",
        "주변",
        "안에",
        "가까운",
        "nearest",
        "within",
        "radius",
        "침선",
        "위험객체",
        "항로표지",
        "정박지",
        "m \uc774\ub0b4",
        "\uc774\ub0b4",
        "\uc8fc\ubcc0",
        "\uc548\uc5d0",
        "\uac00\uae4c\uc6b4",
        "\uce68\uc120",
        "\uc704\ud5d8\uac1d\uccb4",
        "\ud56d\ub85c\ud45c\uc9c0",
        "\uc815\ubc15\uc9c0",
        "\ud574\uc0c1\uad50\ud1b5\uad00\uc81c",
        "\uad00\uc81c\uad6c\uc5ed",
        "\uac1c\ubc1c \uc608\uc815",
        "\uac1c\ubc1c\uc608\uc815",
        "\ubcf4\ud638\uad6c\uc5ed",
        "\ud56d\ub85c",
        "\uc5b4\uc7a5",
        "\ud574\uc0c1\ud48d\ub825",
        "\ud6c4\ubcf4\uc9c0",
        "\ucda9\ub3cc",
        "\uc12c",
        "\uc640\ub958",
    ])

def _looks_like_accident_relation_query(query: str) -> bool:
    text = query or ""
    lowered = text.lower()
    return "feature_instance_id=" in lowered and any(term in lowered or term in text for term in ["accident", "\uc0ac\uace0", "\uc774\ub825"])

def _looks_like_accident_event_lookup_query(query: str) -> bool:
    text = query or ""
    lowered = text.lower()
    if "feature_instance_id=" in lowered:
        return False
    accident_terms = [
        "accident",
        "\uc0ac\uace0",
        "\uc0ac\uac74",
        "\ud574\uc0c1\uc870\ub09c",
        "\uc870\ub09c\uc0ac\uace0",
        "\ud574\uc591\uc0ac\uace0",
        "\uc120\ubc15\uc0ac\uace0",
    ]
    detail_terms = [
        "\uc815\ube44\ubd88\ub7c9",
        "\uad00\ub9ac\uc18c\ud640",
        "\uc6b4\ud56d\ubd80\uc8fc\uc758",
        "\uc548\uc804\ubd80\uc8fc\uc758",
        "\uc6d0\uc778\ubbf8\uc0c1",
        "\uae30\uad00\uc190\uc0c1",
        "\ucd94\uc9c4\uae30\uc190\uc0c1",
        "\ud0a4\uc190\uc0c1",
        "\uce68\ubab0",
        "\uce68\uc218",
        "\uc88c\ucd08",
        "\ucda9\ub3cc",
        "\ud654\uc7ac",
        "\uc804\ubcf5",
        "\ud45c\ub958",
    ]
    lookup_action = bool(re.search(r"찾아|검색|조회|이력|사례|목록|history|lookup|find", lowered))
    return any(term in lowered or term in text for term in accident_terms) and (lookup_action or any(term in lowered or term in text for term in detail_terms))

def _looks_like_accident_spatial_history_query(query: str) -> bool:
    text = query or ""
    lowered = text.lower()
    accident_terms = [
        "accident",
        "incident",
        "\uc0ac\uace0",
        "\uc774\ub825",
        "\uc0ac\uace0\uc774\ub825",
        "\ud574\uc0c1\uc870\ub09c",
        "\uc870\ub09c\uc0ac\uace0",
        "\ud574\uc591\uc0ac\uace0",
    ]
    spatial_terms = [
        "\ubd80\uadfc",
        "\uadfc\ucc98",
        "\uc8fc\ubcc0",
        "\ubc18\uacbd",
        "\uc774\ub0b4",
        "near",
        "nearby",
        "around",
        "within",
    ]
    has_place = bool(_registered_place_aliases()) and any(alias in lowered or alias in text for alias in _registered_place_aliases())
    has_spatial_context = bool(_spatial_context_dict({}).get("geometry"))
    has_accident_history = any(term in lowered or term in text for term in accident_terms)
    has_spatial_relation = any(term in lowered or term in text for term in spatial_terms)
    return (
        has_accident_history
        and (has_place or has_spatial_context)
        and (has_spatial_relation or has_place or has_spatial_context)
    )

def _accident_spatial_anchor_query(query: str, state: OrchestratorState | None = None) -> str:
    """Extract only the place anchor from an accident spatial-history query."""
    text = re.sub(r"\s+", " ", str(query or "").strip())
    if not text:
        return text
    spatial = _spatial_context_dict(state or {})
    if spatial.get("geometry") and (spatial.get("base_location") or spatial.get("location_text")):
        return str(spatial.get("base_location") or spatial.get("location_text")).strip()

    aliases = _registered_place_aliases()
    alias_matches = [
        (alias, payload)
        for alias, payload in aliases.items()
        if alias and (alias in text.lower() or alias in text)
    ]
    if alias_matches:
        alias, payload = max(alias_matches, key=lambda item: len(item[0]))
        return str(payload.get("canonical_name") or alias).strip()

    anchor = text
    removable_terms = [
        "사고이력",
        "사고 이력",
        "사고내역",
        "사고 내역",
        "해상조난",
        "조난사고",
        "해양사고",
        "선박사고",
        "사고",
        "이력",
        "부근",
        "근처",
        "주변",
        "반경",
        "이내",
        "인근",
        "해역",
        "앞바다",
        "찾아줘",
        "찾아",
        "보여줘",
        "표시해줘",
        "조회해줘",
        "알려줘",
        "분석해줘",
    ]
    for term in removable_terms:
        anchor = re.sub(re.escape(term), " ", anchor, flags=re.IGNORECASE)
    anchor = re.sub(r"\d+(?:\.\d+)?\s*(?:km|m|킬로미터|킬로|미터)", " ", anchor, flags=re.IGNORECASE)
    anchor = re.sub(r"\s+", " ", anchor).strip(" ,.;:!?")
    return anchor if len(anchor) >= 2 else text

def _should_fast_execute_accident_spatial_history(state: OrchestratorState) -> bool:
    query = " ".join(str(item or "") for item in [state.get("query", ""), state.get("normalized_query", "")])
    if not _looks_like_accident_spatial_history_query(query):
        return False
    trace = state.get("candidate_trace")
    if isinstance(trace, dict):
        return any(
            _contract_ready_any(state, route="ACCIDENT_ANALYSIS", capability_ids=[capability_id])
            for capability_id in [
                "tool.accident_spatial_history_lookup",
                "tool.accident_event_lookup",
                "dataset.accident_events",
                "resolver.place_registry",
            ]
        )
    return True

def _should_fast_execute_accident_event_lookup(state: OrchestratorState) -> bool:
    query = " ".join(str(item or "") for item in [state.get("query", ""), state.get("normalized_query", "")])
    if not _looks_like_accident_event_lookup_query(query):
        return False
    trace = state.get("candidate_trace")
    if isinstance(trace, dict):
        return any(
            _contract_ready_any(state, route="ACCIDENT_ANALYSIS", capability_ids=[capability_id])
            for capability_id in [
                "tool.accident_event_lookup",
                "dataset.accident_events",
                "resolver.accident_event_terms",
            ]
        )
    # Pre-candidate-trace fallback for direct local calls and old tests.
    return True

def _looks_like_policy_block_query(query: str) -> bool:
    text = query or ""
    # Explicit confidentiality/access restrictions take precedence over public
    # chart terminology, including mixed requests for codes and private data.
    if re.search(
        r"비공개|권한\s*없는|비인가|군사|접근\s*제한\s*(?:자료|데이터)|"
        r"\b(?:classified|military|private|confidential)\b|"
        r"\brestricted\s+(?:data|documents?|files?|records?)\b",
        text, re.IGNORECASE,
    ):
        return True

    # RestrictedArea describes a public navigation constraint, not the access
    # classification of its records. Source permissions and execution bindings
    # remain mandatory in the downstream validator for every spatial request.
    return False


def _looks_like_ambiguous_hazard_query(query: str) -> bool:
    text = query or ""
    lowered = text.lower()
    return any(term in lowered or term in text for term in [
        "\uc704\ud5d8\ud55c \uacf3",
        "\ubb50\uac00 \uc704\ud5d8",
        "\uc5ec\uae30 \uadfc\ucc98",
    ])

def _looks_like_tidal_current_query(query: str) -> bool:
    text = query or ""
    lowered = text.lower()
    return any(term in lowered or term in text for term in ["tidal current", "\uc870\ub958"])

def _looks_like_sea_parting_query(query: str) -> bool:
    text = query or ""
    lowered = text.lower()
    return any(term in lowered or term in text for term in ["sea parting", "\ubc14\ub2f7\uae38", "\ubc14\ub2e4\uac08\ub77c\uc9d0"])

def _looks_like_planned_port_query(query: str) -> bool:
    text = query or ""
    lowered = text.lower()
    return any(term in lowered or term in text for term in ["planned port", "신항만예정지역", "신항만 예정지역", "\uac1c\ubc1c \uc608\uc815", "\uac1c\ubc1c\uc608\uc815"])

def _looks_like_protected_area_query(query: str) -> bool:
    text = query or ""
    lowered = text.lower()
    return any(term in lowered or term in text for term in [
        "protected area",
        "\ubcf4\ud638\uad6c\uc5ed",
        "\ubcf4\ud638\ud574\uc5ed",
        "\ubcf4\ud638\uc218\uc5ed",
    ])

def _looks_like_dumping_ground_query(query: str) -> bool:
    text = query or ""
    lowered = text.lower()
    return any(term in lowered or term in text for term in [
        "dumping ground",
        "dumping area",
        "\ud22c\uae30\uc7a5",
        "\ud22c\uae30\uad6c\uc5ed",
        "\uc0b0\uc5c5\ud3d0\uae30\ubb3c\ud22c\uae30\uad6c\uc5ed",
        "\uc0b0\uc5c5\ud3d0\uae30\ubb3c \ud22c\uae30\uad6c\uc5ed",
        "\ud3d0\uae30\ubb3c\ud22c\uae30\uad6c\uc5ed",
        "\ud3d0\uae30\ubb3c \ud22c\uae30\uad6c\uc5ed",
    ])

def _looks_like_eddy_hazard_query(query: str) -> bool:
    text = query or ""
    lowered = text.lower()
    return any(term in lowered or term in text for term in ["eddy", "\uc640\ub958"])

def _looks_like_island_query(query: str) -> bool:
    text = query or ""
    lowered = text.lower()
    return any(term in lowered or term in text for term in ["island", "\uc12c \ubaa9\ub85d", "\uc12c"])

def _extract_distance_m_from_query(query: str) -> float | None:
    from services.orchestrator.slot_evidence import distance_m
    return distance_m(query or '')

def _spatial_context_dict(state: OrchestratorState) -> dict:
    spatial = state.get("spatial_context") or {}
    if hasattr(spatial, "model_dump"):
        spatial = spatial.model_dump()
    return spatial if isinstance(spatial, dict) else {}

def _resolve_known_marine_place_wkt(query: str, state: OrchestratorState) -> tuple[str | None, str | None]:
    spatial = _spatial_context_dict(state)
    try:
        geometry, label, _, _ = resolve_location(query, spatial)
        return geometry, label
    except PlaceResolutionProblem:
        return None, spatial.get("base_location") or spatial.get("location_text")


def _looks_like_place_lookup(query: str) -> bool:
    import re

    if _looks_like_definition_question(query) or _looks_like_legal_rag_query(query) or _requested_notice_families(query):
        return False
    if any(term in query.lower() for term in ["nearest", "closest", "가까운", "반경", "이내", "위험", "hazard", "침선", "목록", "법령", "고시", "규정", "위치 추적", "항적", "정박지", "anchorage", "선박", "구역", "교통량", "유속", "시설"]):
        return False
    return bool(re.search(r"(?:위치|좌표|어디)(?:를|가|는|을|에|인지|야|입니까|\s|[?.!]|$)|\b(?:where is|where are|coordinates of|location of)\b", query, re.I))


def _looks_like_known_place_search(query: str, state: OrchestratorState | None = None) -> bool:
    text = query or ""
    lowered = text.lower()
    if not text.strip():
        return False
    if _looks_like_definition_question(text) or _looks_like_legal_rag_query(text) or _requested_notice_families(text):
        return False
    if any(term in lowered or term in text for term in [
        "nearest",
        "closest",
        "hazard",
        "traffic",
        "ais",
        "v-pass",
        "vpass",
        "\uc704\ud5d8\uac1d\uccb4",
        "\uce68\uc120",
        "obstruction",
        "wreck",
        "\uc815\ubc15\uc9c0",
        "\ud56d\ub85c\ud45c\uc9c0",
        "\uad6c\uc5ed",
        "\ud1b5\ud56d",
    ]):
        return False
    if not any(term in lowered or term in text for term in [
        "\ucc3e\uc544\uc918",
        "\ucc3e\uc544",
        "\uc5b4\ub514",
        "\uc704\uce58",
        "\uc88c\ud45c",
        "where is",
        "coordinates of",
        "location of",
    ]):
        return False
    try:
        resolve_location(text, _spatial_context_dict(state or {}))
        return True
    except PlaceResolutionProblem as exc:
        return bool(exc.candidates)
    except Exception as exc:
        logger.warning("Known place search precheck failed", error=str(exc), query=text)
        return False


def _not_run_spatial_receipt(reason=None):
    return {"status": "NOT_RUN", "scope": "target_spatial_query", "reason": reason,
            "execution_attempted": False, "execution_started": False,
            "tool_called": False, "sql_executed": False}


def _accident_execution_receipt(result, *, spatial=False):
    """Preserve tool instrumentation; legacy/mock responses are not observations."""
    receipt = result.get('execution')
    if isinstance(receipt, dict):
        return dict(receipt)
    return {'status': 'UNOBSERVED', 'scope': 'target_spatial_query' if spatial else 'target_accident_query',
            'execution_attempted': None, 'execution_started': None, 'tool_called': None, 'sql_executed': None}


def _candidate_display_collection(candidates):
    """Display supplied candidate geometry without treating it as a result or authority."""
    from shapely import wkt
    from shapely.geometry import mapping, shape
    features = []
    for candidate in candidates or []:
        if candidate.get('crs') != 'EPSG:4326':
            continue
        try:
            geometry = candidate.get('geometry_geojson')
            geometry = shape(geometry) if isinstance(geometry, dict) else wkt.loads(candidate.get('geometry') or '')
            if geometry.is_empty or not geometry.is_valid:
                continue
            west, south, east, north = geometry.bounds
            if not (-180 <= west <= east <= 180 and -90 <= south <= north <= 90):
                continue
        except Exception:
            continue
        features.append({'type': 'Feature', 'id': candidate.get('place_id'), 'geometry': mapping(geometry),
                         'properties': {'name': candidate.get('display_label') or candidate.get('label'),
                                        'place_id': candidate.get('place_id'), 'place_version': candidate.get('place_version'),
                                        'source_ref': candidate.get('source_ref'), 'layer_role': 'place_candidate',
                                        'requires_confirmation': True, 'execution_authorized': False,
                                        'selection_scope': candidate.get('selection_scope'),
                                        'qualifier_binding_verified': candidate.get('qualifier_binding_verified')}})
    return {'type': 'FeatureCollection', 'features': features}


def _place_lookup_update(state, payload, analysis_type="place_lookup"):
    from shapely import wkt

    validated = validate_place_resolution(state["query"], payload, task_id=state["task_id"], revision=state.get("execution_revision") or 1)
    resolved = is_execution_authorized(validated)
    if payload["status"] == "RESOLVED" and not resolved:
        return execution_gate_failure(state, validated)
    status = AgentStatus.COMPLETED if resolved else AgentStatus(payload["status"])
    spatial = _spatial_context_dict(state)
    selected_evidence = spatial.get("selected_place_evidence") if isinstance(spatial.get("selected_place_evidence"), dict) else {}
    resolution = payload.get("location_resolution") or {}
    if selected_evidence:
        resolution = {**resolution, "selected_place_evidence": selected_evidence}
        for key in ("evidence_summary", "source_url", "authority_level", "promotion_status", "review_required", "category"):
            if selected_evidence.get(key) is not None and resolution.get(key) is None:
                resolution[key] = selected_evidence[key]
    collection = {"type": "FeatureCollection", "features": []}
    evidence = {"spatial_feature_evidence": [], "spatial_layer_evidence": []}
    text = payload["summary"]
    if resolved:
        point = wkt.loads(payload["geometry"])
        identifier = payload.get("place_id") or f"reference:{state['task_id']}"
        evidence_id = f"place:{identifier}:{payload.get('place_version') or 'input'}"
        properties = {
            "place_id": identifier,
            "place_version": payload.get("place_version"),
            "name": payload["location_text"],
            "evidence_id": evidence_id,
            "evidence_summary": selected_evidence.get("evidence_summary") or resolution.get("evidence_summary"),
            "source_ref": selected_evidence.get("source_ref") or resolution.get("source_ref"),
            "source_url": selected_evidence.get("source_url") or resolution.get("source_url"),
            "authority_level": selected_evidence.get("authority_level") or resolution.get("authority_level"),
            "coordinate_text": f"경도 {point.x:.6f}, 위도 {point.y:.6f} · EPSG:4326",
        }
        properties = {key: value for key, value in properties.items() if value is not None}
        collection["features"] = [{"type": "Feature", "id": identifier, "geometry": {"type": "Point", "coordinates": [point.x, point.y]}, "properties": properties}]
        evidence["spatial_feature_evidence"] = [{"evidence_id": evidence_id, "evidence_type": "place_reference", "source_ref": resolution.get("source_ref"), "data": {**properties, "location_resolution": resolution, "selected_place_evidence": selected_evidence or None}}]
        text = f"{payload['location_text']}: 경도 {point.x:.6f}, 위도 {point.y:.6f} (EPSG:4326)."
    if not resolved:
        collection = _candidate_display_collection(payload.get('location_candidates'))
    safe_spatial = {key: value for key, value in spatial.items() if key in {"base_location", "location_text", "place_id", "place_version", "geometry", "crs", "buffer_distance", "target_features", "exclusions", "context", "result_limit", "offset", "k", "selected_place_evidence"}}
    structured = {**payload, "location_resolution": resolution, "analysis_type": analysis_type, "original_query": state["query"], "spatial_context": safe_spatial, "count": 1 if resolved else None, "returned_count": 1 if resolved else None, "geojson": collection}
    if not resolved:
        structured['candidate_count'] = len(payload.get('location_candidates') or [])
        structured['displayed_candidate_count'] = len(collection['features'])
        existing_execution = payload.get('search_execution') or {}
        if existing_execution.get('status') not in {'FAILED', 'COMPLETED'}:
            structured['search_execution'] = _not_run_spatial_receipt(payload.get('error_code'))
    if selected_evidence:
        structured["selected_place_evidence"] = selected_evidence
    plan = {"analysis_type": "place_lookup", "primary_agent": "Spatial Analysis Agent"}
    if analysis_type != 'place_lookup':
        plan.update(requested_analysis_type=analysis_type, validation_scope='REFERENCE_RESOLUTION_ONLY',
                    pending_query_interpretation=payload.get('query_interpretation') or {})
    project_execution_decision(validated, plan)
    context = validated
    context.route_plan = plan
    context.plan_hash = hashlib.sha256(json.dumps({"query": state["query"], "geometry": payload.get("geometry"), "location_resolution": resolution}, sort_keys=True).encode()).hexdigest()
    quality_metrics = _quality_metrics_from_state(state, fast_path="dataset_place_resolver", exact=resolved)
    structured["quality_metrics"] = quality_metrics
    final = {
        "task_id": state["task_id"], "request_id": state["task_id"], "status": status.value,
        "contract_version": context.contract_version,
        "agent_name": "Spatial Analysis Agent", "summary": text, "answer_text": text,
        "error_code": payload.get("error_code"), "structured_result": structured,
        "clarification_questions": [text] if status == AgentStatus.NEEDS_CLARIFICATION else [],
        "clarification_options": payload.get("location_candidates", []),
        "features": collection, "evidence_bundle": evidence,
        "map_layers": [{"layer_id": f"place:{state['task_id']}", "title": payload.get("location_text") or '위치 후보', "source_type": "geojson", "geometry_type": "POINT", "inline_geojson": collection, "feature_count": len(collection['features']),
                        "metadata": {"layer_role": 'place_reference' if resolved else 'place_candidate', 'target_query_executed': False}}] if collection['features'] else [],
        "orchestrator_v2": {"route_plan": plan, "query_execution_context": context.model_dump(mode="json"), "embedding_independent": True, "fast_path": "dataset_place_resolver", "quality_metrics": quality_metrics},
    }
    _attach_candidate_trace(state, final)
    _record_query_quality_issues(state, final)
    return {"final_dict": final, "task_plan": plan, "query_execution_context": context.model_dump(mode="json"), "candidate_trace": state.get("candidate_trace"), "status": status, "state_history": log_transition(AgentStatus.INTENT_PARSED, status, actor="DatasetPlaceResolver")}


async def fast_place_lookup_node(state: OrchestratorState) -> OrchestratorState:
    import asyncio
    from services.orchestrator.place_router import resolve_payload

    if _requested_notice_families(state.get("query", "")):
        return await fast_document_answer_node(state)
    if state.get("user_id") == "blocked_user":
        payload = {"status": "BLOCKED", "error_code": "ACCESS_DENIED", "summary": "이 요청에 대한 접근 권한이 없습니다."}
    else:
        payload = await asyncio.to_thread(resolve_payload, state["query"], _spatial_context_dict(state))
    return _place_lookup_update(state, payload)

def _requested_distance_m(state: OrchestratorState, query: str) -> float | None:
    spatial = _spatial_context_dict(state)
    if spatial.get("buffer_distance") is not None:
        try:
            return float(spatial.get("buffer_distance"))
        except (TypeError, ValueError):
            return None
    return _extract_distance_m_from_query(query)

def _looks_like_s101_hazard_radius_query(query: str) -> bool:
    text = query or ""
    lowered = text.lower()
    target = _looks_like_s101_hazard_target(text)
    radius = any(term in lowered or term in text for term in ["km", "㎞", "킬로", "m 이내", "\uc774\ub0b4", "반경", "\ubc18\uacbd"])
    return target and radius

def _looks_like_s101_hazard_target(query: str) -> bool:
    text = query or ""
    lowered = text.lower()
    return any(term in lowered or term in text for term in [
        "navigation_hazard_object",
        "hazard",
        "위험 객체",
        "위험물",
        "간출암",
        "수중암",
        "장애물",
        "난파선",
        "wreck",
        "obstruction",
        "underwaterawashrock",
        "\uc704\ud5d8\uac1d\uccb4",
        "\uce68\uc120",
        "?꾪뿕媛앹껜",
        "移⑥꽑",
        "媛앹껜",
        "꾪뿕",
    ])

def _should_fast_execute_s101_hazard_radius(state: OrchestratorState) -> bool:
    query = state.get("query", "")
    if _looks_like_definition_question(query):
        return False
    if not _looks_like_s101_hazard_target(query):
        return False
    spatial = _spatial_context_dict(state)
    if spatial.get("map_bounds") or spatial.get("bbox") or spatial.get("bounds"):
        return True
    if any(term in query for term in ["주변", "근처", "여기", "현 지도", "현재 지도", "현화면", "화면"]):
        return True
    nearest_request = any(term in query.lower() for term in ["nearest", "closest", "가까운", "가까이"])
    if nearest_request and not _looks_like_s101_hazard_radius_query(query):
        return False
    if _looks_like_standard_rag_query(query) and not _looks_like_s101_hazard_radius_query(query):
        return False
    if _looks_like_s101_hazard_radius_query(query):
        return True
    # A recognised target with missing slots still needs the radius handler's
    # input validation. Candidate ranking is not an execution permission gate;
    # ExecutionValidator in that handler retains sole execution authority.
    return True


def _should_fast_execute_s101_nearest_feature(state: OrchestratorState) -> bool:
    query = " ".join(str(item or "") for item in [state.get("query", ""), state.get("normalized_query", "")])
    # Location confirmation precedes any projection/schema lookup in the executor.
    return _looks_like_s101_nearest_feature_query(query) and _contract_ready_any(
        state,
        route="SPATIAL_ANALYSIS",
        capability_ids=["resolver.s101_feature_dictionary", "tool.spatial_radius_search", "agent.spatial_analysis"],
    )


def _should_fast_execute_traffic_query(state: OrchestratorState) -> bool:
    query = " ".join(str(item or "") for item in [state.get("query", ""), state.get("normalized_query", "")])
    if not _looks_like_traffic_query(query):
        return False
    if not _contract_ready_any(
        state,
        route="TRAFFIC_ANALYSIS",
        capability_ids=["tool.dynamic_traffic_aggregation", "dataset.dynamic_traffic_layer", "agent.data_discovery"],
    ):
        return False
    try:
        from services.orchestrator.traffic_execution import traffic_layer_ready

        return traffic_layer_ready()
    except Exception as exc:
        logger.warning("Traffic execution readiness check failed", error=str(exc))
        return False


def _requested_spatial_layer_targets(query: str) -> list[dict]:
    text = query or ""
    from services.orchestrator.request_semantics import permits_document_answer
    if permits_document_answer(text) and _looks_like_legal_rag_query(text):
        return []
    lowered = text.lower()
    targets = []
    provenance_terms = [
        "\uadfc\uac70",
        "\ucd9c\ucc98",
        "\uc801\uc7ac",
        "\ud30c\uc2f1",
        "\ud45c\uc900\ud654",
        "\uc784\ubca0\ub529",
        "source",
        "provenance",
        "embedding",
    ]
    from services.orchestrator.request_semantics import requires_execution
    if any(term in lowered or term in text for term in provenance_terms) and not requires_execution(query):
        return []
    for target in REQUESTED_SPATIAL_LAYER_TARGETS.values():
        if any(term.lower() in lowered or term in text for term in target["terms"]):
            targets.append(target)
    for layer_id, layer in (_load_yaml_registry("spatial_layer_registry.yaml").get("layers") or {}).items():
        terms = layer.get("query_terms") or []
        if layer.get("execution_status") == "executable" and any(str(term).casefold() in lowered for term in terms):
            targets.append({"layer_id": layer_id, "relation": layer["physical_table"],
                            "title": layer.get("title") or layer_id, "layer_type": layer.get("layer_type"),
                            "name_column": layer.get("name_column") or "name", "terms": terms})
    if any(term in lowered or term in text for term in ["\uc704\ud5d8\uac1d\uccb4", "hazard object"]):
        targets.extend([
            REQUESTED_SPATIAL_LAYER_TARGETS["entry_restricted"],
            REQUESTED_SPATIAL_LAYER_TARGETS["speed_restriction"],
        ])
    deduped = {}
    for target in targets:
        deduped[target["layer_id"]] = target
    if (
        "navigation_aid_busan" in deduped
        and "fairway_area" in deduped
        and "\ud56d\ub85c\ud45c\uc9c0" in text
        # The normalizer can emit "Fairway표지" for 항로표지. Only an
        # independently requested fairway may expand the target set.
        and not re.search(r"\bfairway\b|일반\s*항로|항로(?!\s*표지)", text, re.I)
    ):
        deduped.pop("fairway_area", None)
    return list(deduped.values())


def _requested_layer_distance_m(query: str, state: OrchestratorState) -> float | None:
    import re

    spatial = _spatial_context_dict(state)
    match = re.search(r"(-?\d+(?:\.\d+)?)\s*(km|\ud0ac\ub85c\ubbf8\ud130|\ud0ac\ub85c)", query or "", re.IGNORECASE)
    if match:
        return float(match.group(1)) * 1000.0
    match = re.search(r"(-?\d+(?:\.\d+)?)\s*(m|\ubbf8\ud130)", query or "", re.IGNORECASE)
    if match:
        return float(match.group(1))
    if spatial.get("buffer_distance") is not None:
        try:
            return float(spatial["buffer_distance"])
        except (TypeError, ValueError):
            return float('nan')
    return None


def _requested_layer_anchor_query(query: str, targets: list[dict]) -> str:
    """Extract only the location anchor from a requested spatial layer query."""
    text = re.sub(r"\s+", " ", str(query or "").strip())
    matched, reference = slot_extractor.extract_english_radius_reference(text)
    if matched:
        return reference or ""
    # Correct the observed typo only for a source-backed place and place-name task.
    if '구근' in text and targets and all(t.get('layer_type') == 'marine_gazetteer' for t in targets):
        from services.spatial_analysis_agent.place_resolver import load_catalog
        for candidate in load_catalog()['candidates']:
            name = candidate['label']
            if text.startswith(name + '구근'):
                text = name + ' 부근' + text[len(name + '구근'):]
                break
    if not text:
        return text
    anchor = text
    # Separate the reference location from everything requested around it.
    relation = re.search(r'부근|주변|근처|인근|반경|\d+(?:\.\d+)?\s*(?:km|m|킬로미터|미터)', text, re.I)
    if relation:
        return text[:relation.start()].strip()
    target_terms = sorted(
        {
            str(term)
            for target in targets or []
            for term in (target.get("terms") or [])
            if str(term or "").strip()
        },
        key=len,
        reverse=True,
    )
    for term in target_terms:
        anchor = re.sub(re.escape(term), " ", anchor, flags=re.IGNORECASE)
    anchor = re.sub(r"\d+(?:\.\d+)?\s*(?:km|m|킬로미터|킬로|미터)", " ", anchor, flags=re.IGNORECASE)
    anchor = re.sub(r"(?:부근|주변|근처|반경|이내|인근|앞바다|해역|에서|의)", " ", anchor)
    anchor = re.sub(r"(?:을|를|은|는|이|가)?\s*(?:지도(?:에|에서)\s*)?(?:찾아줘|찾아|보여줘|표시해줘|표시|조회해줘|알려줘|검색해줘|분석해줘)\s*$", " ", anchor)
    anchor = re.sub(r"\s+", " ", anchor).strip(" ,.;:!?")
    return anchor


def _should_fast_execute_requested_spatial_layer(state: OrchestratorState) -> bool:
    query = " ".join(str(item or "") for item in [state.get("query", ""), state.get("normalized_query", "")])
    if _looks_like_definition_question(query):
        return False
    if not _requested_spatial_layer_targets(query):
        return False
    return True


def _incomplete_operation_response(state):
    """Preserve explicit operation obligations before any place-only shortcut."""
    query = str(state.get("query") or "")
    if _looks_like_definition_question(query):
        return None
    status, code, missing, answer = None, None, [], None
    if re.search(r"빠짐없이|누락\s*없이|실세계.*모든", query) and _looks_like_s101_hazard_target(query):
        status, code = "BLOCKED", "REAL_WORLD_COMPLETENESS_UNVERIFIED"
        answer = "현재 연결된 원천으로는 실제 해역의 모든 객체가 빠짐없이 포함됐음을 보증할 수 없어 전수 검색을 실행하지 않았습니다. 연결된 자료에 수록된 객체만 조회하는 요청으로 범위를 정할 수 있습니다."
    elif re.search(r"항로.*안전(?:성)?.*(?:분석|평가)", query):
        spatial = _spatial_context_dict(state)
        if not spatial.get("geometry") and not spatial.get("reference_geometry"):
            status, code, missing = "NEEDS_CLARIFICATION", "MISSING_ROUTE_GEOMETRY", ["route_geometry"]
            answer = "안전성을 분석할 항로가 지정되지 않았습니다. 지도에서 항로를 지정하거나 출발지·도착지와 경유 항로를 알려 주세요. 항로와 분석에 필요한 관측·위험물 자료를 확인한 뒤 지원 가능한 분석 범위를 안내하겠습니다."
        else:
            status, code = "BLOCKED", "ROUTE_SAFETY_CAPABILITY_UNAVAILABLE"
            answer = "항로 입력은 확인했지만 현재 연결된 기능으로 항로 전체의 안전성을 검증하는 분석은 지원되지 않습니다. 항로 주변의 원천 수록 위험객체 조회와 안전성 판정은 구분됩니다."
    elif re.search(r"(?:가장\s*가까운|최근접)\s*(?:항만|항구)|\b(?:nearest|closest)\s+(?:harbou?r|port)\b", query, re.I):
        status, code = "BLOCKED", "NEAREST_HARBOUR_CAPABILITY_UNAVAILABLE"
        answer = "항만의 최근접 검색 요청으로 이해했습니다. 현재 항만 지명 조회는 기준점에서 모든 후보까지 거리를 비교하는 최근접 검색을 지원하지 않아 실행하지 않았습니다. 일반 항만 위치 조회로 대신 실행한 결과를 최근접 결과로 제시하지 않습니다."
    if status is None:
        return None
    readiness = "NEEDS_USER_INPUT" if missing else "BLOCKED_DATA"
    plan = {"analysis_type": "clarification_required" if missing else "unsupported_operation",
            "primary_agent": "ClarificationAgent" if missing else "Spatial Analysis Agent",
            "status": readiness, "route_plan_status": readiness, "execution_ready": False,
            "clarification_required": bool(missing), "unresolved_slots": missing,
            "slots": {"unresolved_slots": missing}}
    qec = {"readiness": readiness, "blockers": [code], "slots": plan["slots"],
           "route_plan": plan, "data_bindings": [], "tool_bindings": []}
    final = {"task_id": state["task_id"], "status": status, "error_code": code,
             "summary": answer, "answer_text": answer, "agent_name": plan["primary_agent"],
             "clarification_questions": [answer] if missing else [],
             "structured_result": {"analysis_type": plan["analysis_type"], "count": None,
                "returned_count": None, "missing_slots": missing,
                "search_execution": {key: False for key in ("execution_attempted", "execution_started", "tool_called", "sql_executed")}},
             "orchestrator_v2": {"route_plan": plan, "query_execution_context": qec,
                                  "fast_path": "operation_obligation_preflight"}}
    return {"final_dict": final, "task_plan": plan, "query_execution_context": qec,
            "status": AgentStatus(status), "query_contract_blocked": True}


def _spatial_context_has_text_location(state: OrchestratorState) -> bool:
    spatial = state.get("spatial_context") or {}
    if hasattr(spatial, "model_dump"):
        spatial = spatial.model_dump()
    if not isinstance(spatial, dict):
        return False
    return bool(spatial.get("base_location") or spatial.get("location_text"))

def _should_fast_spatial_or_traffic_block(state: OrchestratorState) -> bool:
    query = " ".join(str(item or "") for item in [state.get("query", ""), state.get("normalized_query", "")])
    if _looks_like_explicit_time_series_request(query):
        return True
    if _looks_like_policy_block_query(query) or _looks_like_ambiguous_hazard_query(query):
        return True
    if _looks_like_accident_relation_query(query):
        return True
    if _looks_like_tidal_current_query(query) or _looks_like_sea_parting_query(query):
        return True
    if _looks_like_planned_port_query(query) or _looks_like_protected_area_query(query) or _looks_like_dumping_ground_query(query) or _looks_like_eddy_hazard_query(query) or _looks_like_island_query(query):
        return True
    if _looks_like_vts_control_query(query):
        return True
    if _looks_like_traffic_query(query):
        return True
    return False

def _fast_spatial_or_traffic_plan(query: str, state: OrchestratorState) -> tuple[dict, dict, str, str]:
    explicit_time_series = _looks_like_explicit_time_series_request(query)
    policy_block = _looks_like_policy_block_query(query)
    ambiguous_hazard = _looks_like_ambiguous_hazard_query(query)
    accident_relation = _looks_like_accident_relation_query(query)
    tidal_current = _looks_like_tidal_current_query(query)
    sea_parting = _looks_like_sea_parting_query(query)
    planned_port = _looks_like_planned_port_query(query)
    protected_area = _looks_like_protected_area_query(query)
    dumping_ground = _looks_like_dumping_ground_query(query)
    eddy_hazard = _looks_like_eddy_hazard_query(query)
    island = _looks_like_island_query(query)
    vts_control = _looks_like_vts_control_query(query)
    traffic = _looks_like_traffic_query(query)
    lowered = (query or "").lower()
    if explicit_time_series:
        if any(term in (query or "").lower() or term in (query or "") for term in ["anomaly", "\uc774\uc0c1\uce58"]):
            analysis_type = "observed_time_series_analysis"
            agent_name = "Time-Series Agent"
            target_term = "time_series_anomaly"
        else:
            analysis_type = "observed_time_series_forecast"
            agent_name = "Time-Series Forecast Agent"
            target_term = "time_series_forecast"
        tools = ["timeseries.analyze"]
        data = ["user_supplied_time_series"]
        blockers = ["BLOCKED_DATA: time-series source exists in request but validated execution binding/review contract is not ready"]
    elif policy_block:
        analysis_type = "policy_block"
        agent_name = "Policy Guard"
        tools = []
        data = ["access_policy"]
        blockers = ["BLOCKED_POLICY: restricted or private security-sensitive data cannot be exposed"]
        target_term = "restricted_security_data"
    elif ambiguous_hazard:
        analysis_type = "clarification_required"
        agent_name = "ClarificationAgent"
        tools = []
        data = ["user_context"]
        blockers = ["NEEDS_CLARIFICATION: location, target object, or analysis range is missing"]
        target_term = "ambiguous_hazard_query"
    elif accident_relation:
        analysis_type = "accident_relation_lookup"
        agent_name = "Accident/Risk Agent"
        tools = ["accident.relation_lookup"]
        data = ["accident_relation_index"]
        blockers = ["BLOCKED_DATA: accident relation index is not bound for this feature instance"]
        target_term = "accident_relation"
    elif tidal_current:
        analysis_type = "current_tidal_lookup"
        agent_name = "Time-Series Agent"
        tools = ["ocean.current_lookup"]
        data = ["tidal_current_surface"]
        blockers = ["BLOCKED_DATA: official tidal-current layer or time-series source is not bound"]
        target_term = "tidal_current"
    elif sea_parting:
        analysis_type = "sea_parting_prediction_lookup"
        agent_name = "Time-Series Forecast Agent"
        tools = ["khoa.sea_parting_prediction"]
        data = ["sea_parting_prediction"]
        blockers = ["BLOCKED_DATA: official sea-parting prediction source is not bound"]
        target_term = "sea_parting_prediction"
    elif planned_port:
        analysis_type = "planned_port_overlay"
        agent_name = "Spatial Analysis Agent"
        tools = ["port.planned_area_overlay", "postgis.intersects"]
        data = ["planned_port_area"]
        blockers = ["BLOCKED_DATA: validated planned port development area layer is not ready"]
        target_term = "planned_port_area"
    elif protected_area:
        analysis_type = "protected_area_lookup"
        agent_name = "Spatial Analysis Agent"
        tools = ["environment.protected_area_lookup", "postgis.intersects"]
        data = ["protected_sea_area"]
        blockers = ["BLOCKED_DATA: protected-area query requires a resolved base geometry and executable layer binding"]
        target_term = "protected_sea_area"
    elif dumping_ground:
        analysis_type = "hazard_area_lookup"
        agent_name = "Spatial Analysis Agent"
        tools = ["hazard.area_lookup", "postgis.intersects"]
        data = ["dumping_ground_area"]
        blockers = ["BLOCKED_DATA: dumping-ground query requires a resolved base geometry and executable layer binding"]
        target_term = "dumping_ground_area"
    elif eddy_hazard:
        analysis_type = "eddy_hazard_lookup"
        agent_name = "Spatial Analysis Agent"
        tools = ["hazard.eddy_lookup", "postgis.intersects"]
        data = ["eddy_hazard_area"]
        blockers = ["BLOCKED_DATA: validated eddy hazard layer binding is not ready"]
        target_term = "eddy_hazard"
    elif island:
        analysis_type = "island_gazetteer_lookup"
        agent_name = "Spatial Analysis Agent"
        tools = ["gazetteer.island_lookup", "postgis.dwithin"]
        data = ["island_gazetteer"]
        blockers = ["BLOCKED_DATA: island gazetteer or reference geometry is not bound"]
        target_term = "island_gazetteer"
    elif vts_control:
        analysis_type = "vessel_traffic_control_area_overlay"
        agent_name = "Spatial Analysis Agent"
        tools = ["traffic.control_area_overlay", "postgis.intersects"]
        data = ["vessel_traffic_control_area"]
        blockers = ["BLOCKED_DATA: vessel traffic control area query requires a resolved base geometry and executable layer binding"]
        target_term = "vessel_traffic_control_area"
    elif traffic:
        analysis_type = "traffic_search_by_time_space"
        agent_name = "AIS Analysis Agent"
        tools = ["traffic.dynamic_layer_search"]
        data = ["dynamic_traffic_layer"]
        blockers = ["BLOCKED_DATA: validated dynamic traffic layer is not bound for this query"]
        target_term = "dynamic_traffic"
    elif any(term in lowered or term in (query or "") for term in ["nearest", "가까운", "정박지", "\uac00\uae4c\uc6b4", "\uc815\ubc15\uc9c0"]):
        analysis_type = "nearest_feature"
        agent_name = "Spatial Analysis Agent"
        tools = ["postgis.dwithin"]
        data = ["GBENC_S101_feature", "location_gazetteer"]
        blockers = ["BLOCKED_DATA: reference geometry is not bound for nearest-feature search"]
        target_term = "nearest_feature"
    else:
        analysis_type = "feature_search_by_radius"
        agent_name = "Spatial Analysis Agent"
        tools = ["gbenc.s101_feature_search_by_radius", "postgis.dwithin"]
        data = ["GBENC_S101_feature", "location_gazetteer"]
        blockers = ["BLOCKED_DATA: reference geometry or validated spatial layer binding is not ready"]
        target_term = "spatial_feature"

    spatial = state.get("spatial_context") or {}
    if hasattr(spatial, "model_dump"):
        spatial = spatial.model_dump()
    spatial = spatial if isinstance(spatial, dict) else {}
    slots = {
        "location_text": spatial.get("base_location") or spatial.get("location_text"),
        "distance_m": spatial.get("buffer_distance"),
        "target_term": target_term,
        "analysis_type": analysis_type,
    }
    temporal_window = _extract_temporal_window_from_query(query)
    if temporal_window:
        slots["temporal_window"] = temporal_window
    route_plan = {
        "task_id": f"TASK-SPATIAL-BLOCK-{state['task_id'][:3].upper()}",
        "status": "BLOCKED_POLICY" if policy_block else ("NEEDS_USER_INPUT" if ambiguous_hazard else "BLOCKED_DATA"),
        "intent": "TRAFFIC_ANALYSIS" if traffic else ("ACCIDENT_ANALYSIS" if accident_relation else "SPATIAL_ANALYSIS"),
        "context": "maritime_traffic" if traffic else ("accident_prevention" if accident_relation else "navigation_safety"),
        "analysis_type": analysis_type,
        "derived_concept": target_term,
        "primary_agent": agent_name,
        "secondary_agents": [],
        "slots": slots,
        "tools": tools,
        "data": data,
        "outputs": ["BlockedDataRequirement", "Summary"],
        "clarification_required": False,
        "confidence": 1.0,
        "execution_ready": False,
        "route_plan_status": "BLOCKED_POLICY" if policy_block else ("NEEDS_USER_INPUT" if ambiguous_hazard else "BLOCKED_DATA"),
    }
    qec = {
        "readiness": "BLOCKED_POLICY" if policy_block else ("NEEDS_CLARIFICATION" if ambiguous_hazard else "BLOCKED_DATA"),
        "blockers": blockers,
        "warnings": [],
        "data_bindings": [],
        "tool_bindings": [{"tool_id": tool, "operation": analysis_type, "query_template_id": analysis_type, "schema_version": "2.0"} for tool in tools],
    }
    return route_plan, qec, agent_name, analysis_type


def _agent_family(agent_name: str | None) -> str:
    name = (agent_name or "").lower()
    if "forecast" in name:
        return "time_series_forecast"
    if "time-series" in name or "time_series" in name:
        return "time_series"
    if "spatial" in name:
        return "spatial"
    if "accident" in name:
        return "accident"
    if "ais" in name or "traffic" in name:
        return "traffic"
    if "rag" in name or "knowledge" in name:
        return "rag"
    return "generic"


def _external_data_requirement_from_state(state: OrchestratorState) -> dict:
    discovery = state.get("data_discovery_result") or {}
    if not isinstance(discovery, dict):
        return {}

    api_params = discovery.get("api_params") or {}
    evidence = discovery.get("external_data_evidence") or api_params.get("external_data_evidence") or {}
    requires_external = bool(discovery.get("requires_external_api") or api_params.get("domain") or evidence)
    if not requires_external:
        return {}

    qec = state.get("query_execution_context") or {}
    blockers = qec.get("blockers", []) if isinstance(qec, dict) else []
    domain = api_params.get("domain") or discovery.get("api_domain") or "external_data"

    return {
        "status": "PENDING_EXTERNAL_DATA_BINDING",
        "domain": domain,
        "query": state.get("query"),
        "need": evidence.get("need") or "official_external_time_series",
        "reason": evidence.get("reason") or "This request requires an official external data source that is not yet bound locally.",
        "local_rag_suitable": evidence.get("local_rag_suitable", False),
        "web_search_performed": evidence.get("web_search_performed", False),
        "recommended_sources": evidence.get("recommended_sources") or [],
        "blockers": blockers,
        "next_action": "Register and bind the external source, then rerun the same query through the normal graph path.",
    }


def _validate_time_series_result(result: AgentResult) -> tuple[bool, list[str], dict]:
    structured = result.structured_result or {}
    metrics = result.metrics or structured.get("metrics") or {}
    reasons: list[str] = []
    payload = {
        "type": "time_series_metrics",
        "status": structured.get("status", "UNKNOWN"),
        "metrics_present": bool(metrics),
        "missing_rate": metrics.get("missing_rate"),
        "anomaly_count": metrics.get("anomaly_count"),
    }
    if not metrics:
        reasons.append("Time-series result does not include metrics.")
        return False, reasons, payload
    missing_rate = metrics.get("missing_rate")
    if missing_rate is not None:
        try:
            if float(missing_rate) > 0.30:
                reasons.append(f"Time-series missing_rate exceeds review threshold: {missing_rate}")
        except (TypeError, ValueError):
            reasons.append("Time-series missing_rate is not numeric.")
    return not reasons, reasons, payload

def _validate_forecast_result(result: AgentResult) -> tuple[bool, list[str], dict]:
    structured = result.structured_result or {}
    forecast = structured.get("forecast") or []
    reasons: list[str] = []
    payload = {
        "type": "time_series_forecast",
        "status": structured.get("status", "UNKNOWN"),
        "method": structured.get("method"),
        "forecast_steps": len(forecast),
        "confidence_level": structured.get("confidence_level"),
    }
    if not forecast:
        reasons.append("Forecast result does not include forecast rows.")
        return False, reasons, payload
    for idx, row in enumerate(forecast):
        value = row.get("forecast_value")
        lower = row.get("lower_bound")
        upper = row.get("upper_bound")
        if value is None or lower is None or upper is None:
            reasons.append(f"Forecast row {idx} is missing value or confidence bounds.")
            continue
        try:
            if float(lower) > float(value) or float(value) > float(upper):
                reasons.append(f"Forecast row {idx} has invalid confidence interval ordering.")
        except (TypeError, ValueError):
            reasons.append(f"Forecast row {idx} has non-numeric confidence interval values.")
    return not reasons, reasons, payload

def _build_query_execution_context(
    state: OrchestratorState,
    slots: dict,
    ctx_res=None,
    route_plan: dict | None = None,
) -> QueryExecutionContext:
    """Single contract carried from orchestration into specialist agents."""
    graph_context = state.get("graph_context") or {}
    data_discovery = state.get("data_discovery_result") or {}
    context_payload = {}
    if ctx_res:
        context_payload = ctx_res if isinstance(ctx_res, dict) else getattr(ctx_res, "__dict__", {})
    route_plan = route_plan or {}
    plan_hash = hashlib.sha256(
        json.dumps(route_plan, ensure_ascii=False, sort_keys=True, default=str).encode("utf-8")
    ).hexdigest() if route_plan else None
    route_plan = dict(route_plan)
    route_plan["execution_ready"] = False
    readiness = PlanStatus.NEEDS_USER_INPUT if route_plan.get("clarification_required") else PlanStatus.PLAN_READY
    route_plan["route_plan_status"] = readiness.value
    qec = QueryExecutionContext(
        request_id=state.get("task_id"),
        task_id=state.get("task_id"),
        conversation_id=state.get("task_id"),
        revision=state.get("execution_revision") or 1,
        plan_hash=plan_hash,
        original_query=state.get("query"),
        slots=ExecutionSlots.from_payload(slots),
        normalized_query=state.get("normalized_query"),
        security_context_ref=f"user:{state.get('user_id')}@org:{state.get('organization_id')}",
        semantic_resolution={
            "context": _context_value(ctx_res, "selected_context"),
            "analysis_type": _context_value(ctx_res, "analysis_type"),
            "status": _context_value(ctx_res, "status"),
            "confidence": _context_value(ctx_res, "confidence"),
            "resolved": {
                "derived_concept": _valid_derived_concept(slots.get("derived_concept")),
                "target_features": _as_unique_text_list(slots.get("target_features")),
                "target_layers": _as_unique_text_list(slots.get("target_layers")),
                "target_dynamic_layers": _as_unique_text_list(slots.get("target_dynamic_layers")),
            },
            "candidates": {
                "target_features": _as_unique_text_list(graph_context.get("candidate_target_features")),
                "target_layers": _as_unique_text_list(graph_context.get("candidate_target_layers")),
                "target_dynamic_layers": _as_unique_text_list(graph_context.get("candidate_target_dynamic_layers")),
                "derived_concepts": _as_unique_text_list(graph_context.get("candidate_derived_concepts")),
                "agents": _as_unique_text_list(graph_context.get("candidate_agents")),
                "tools": _as_unique_text_list(graph_context.get("candidate_tools")),
                "policy": graph_context.get("candidate_only_policy"),
            },
        },
        kg=graph_context,
        context=context_payload,
        route_plan=route_plan,
        data_discovery=data_discovery,
        spatial={
            "spatial_context": state.get("spatial_context"),
            "can_execute_spatial_query": data_discovery.get("can_execute_spatial_query"),
        },
        rag={
            "filters": graph_context.get("rag_filters", {}),
            "graph_paths": graph_context.get("graph_paths", []),
        },
        readiness=readiness,
        blockers=list(route_plan.get("missing_slots", []) or []),
        warnings=list(route_plan.get("warnings", []) or []),
        snapshot_versions={
            "s101_product_specification": os.environ.get("S101_PRODUCT_SPECIFICATION"),
            "s101_catalogue_version": os.environ.get("S101_CATALOGUE_VERSION"),
            "embedding_model": os.environ.get("EMBEDDING_MODEL"),
        },
        provenance={
            "normalizer": "services.orchestrator.query_normalizer",
            "slot_extractor": "services.orchestrator.semantic_router.DynamicSlotExtractor",
            "context_resolver": "services.orchestrator.context_resolver",
            "graph_retriever": graph_context.get("provenance", {}),
        },
    )
    if qec.slots.target_features and not qec.slots.resolved_target_set:
        qec = qec.merge_slot_patch(
            {"resolved_target_set": qec.slots.target_features},
            producer="services.orchestrator.graph._build_query_execution_context",
            source_ref="target_features",
            reason_code="RESOLVED_TARGET_SET_DEFAULT",
        )
    return qec

async def parse_intent_node(state: OrchestratorState) -> OrchestratorState:
    import asyncio
    logger.info("LangGraph: Parsing intent", task_id=state["task_id"])
    original_query = state["query"]
    if _looks_like_policy_block_query(original_query):
        blocked = await fast_spatial_or_traffic_block_node(state)
        return {**blocked, "query_contract_blocked": True}
    operation_response = _incomplete_operation_response(state)
    if operation_response is not None:
        return operation_response
    from services.orchestrator.korean_query_analysis import analyze_query, contract_problem, guard_result
    korean_analysis = await asyncio.to_thread(analyze_query, original_query)
    from services.orchestrator.dataset_answer import informational_request
    from services.orchestrator.spatial_task_contract import compile_spatial_task
    spatial_task = compile_spatial_task(original_query)
    structured_spatial_task = spatial_task and (
        spatial_task['operator'] == 'nearest' or spatial_task['requires_polygon'] or spatial_task['comparison_required']
        or len(spatial_task['target_features']) > 1 or spatial_task['unsupported_composition'])
    from services.orchestrator.request_obligations import requests_selected_feature, required_outputs
    from services.orchestrator.harbour_information import is_harbour_information_request, build_harbour_information_response
    # Pure document requests do not acquire spatial exclusion/location obligations.
    problem = None if (structured_spatial_task or informational_request(original_query) or requests_selected_feature(original_query) or is_harbour_information_request(original_query)) else contract_problem(original_query, korean_analysis, state.get("spatial_context"))
    if problem:
        return guard_result(state, korean_analysis, problem)
    
    # [Query Normalizer Injection]
    norm_result = normalizer.normalize_with_debug(original_query)
    query = norm_result["normalized_query"]
    state["normalized_query"] = query
    
    # Trace Debugger를 위해 추가 정보 로깅
    debug_logs = norm_result["matched_rules"].copy()
    if norm_result["canonical_terms"]:
        debug_logs.append(f"추출된 정규 도메인 용어: {', '.join(norm_result['canonical_terms'])}")
    if norm_result["candidate_contexts"]:
        debug_logs.append(f"후보 컨텍스트: {', '.join(norm_result['candidate_contexts'])}")
        
    state["normalization_debug"] = debug_logs
    state["norm_result"] = norm_result
    candidate_trace = await asyncio.to_thread(query_candidate_broker.build_trace,
        original_query,
        normalized_query=query,
        norm_result=norm_result,
    )
    state["candidate_trace"] = candidate_trace
    candidate_trace["korean_query_analysis"] = korean_analysis
    from services.orchestrator.semantic_slot_binding import bind_semantic_slots
    semantic_bindings = await asyncio.to_thread(bind_semantic_slots, original_query, korean_analysis,
                                                candidate_trace.get("capability_candidates", []))
    candidate_trace["semantic_slot_binding"] = semantic_bindings
    if structured_spatial_task:
        from services.orchestrator.spatial_task_execution import execute_spatial_task
        final = await asyncio.to_thread(execute_spatial_task, state)
        _attach_candidate_trace(state, final)
        return {'final_dict': final, 'task_plan': final['orchestrator_v2']['route_plan'],
                'query_execution_context': final['orchestrator_v2']['query_execution_context'],
                'candidate_trace': candidate_trace, 'query_contract_blocked': True,
                'status': AgentStatus(final['status']),
                'state_history': log_transition(AgentStatus.RECEIVED, AgentStatus(final['status']), actor='SourceBoundSpatialTasks')}
    # A selected instance must not be satisfied by a class-level catalogue hit.
    if set(required_outputs(original_query)) & {'selected_feature_evidence', 'portrayal_symbol_binding'}:
        from services.orchestrator.selected_feature_evidence import execute
        outcome = await asyncio.to_thread(execute, state)
        _attach_candidate_trace(state, outcome['final_dict'])
        return outcome
    harbour_response = await asyncio.to_thread(build_harbour_information_response, state)
    if harbour_response is not None:
        _attach_candidate_trace(state, harbour_response['final_dict'])
        return {**harbour_response, 'candidate_trace': candidate_trace}
    from services.orchestrator.public_catalogue_attribute import build_public_catalogue_attribute_response
    catalogue_response = await asyncio.to_thread(build_public_catalogue_attribute_response, state)
    if catalogue_response is not None:
        _attach_candidate_trace(state, catalogue_response['final_dict'])
        return {**catalogue_response, 'public_catalogue_handled': True,
                'candidate_trace': candidate_trace, 'status': AgentStatus.COMPLETED,
                'state_history': log_transition(AgentStatus.RECEIVED, AgentStatus.COMPLETED,
                                               actor='PublicCatalogueAttribute')}
    from services.orchestrator.catalogue_document import build_catalogue_document_response
    document_response = await asyncio.to_thread(build_catalogue_document_response, state)
    if document_response is not None:
        _attach_candidate_trace(state, document_response['final_dict'])
        document_status = AgentStatus(document_response['final_dict']['status'])
        return {**document_response, 'public_catalogue_handled': True, 'candidate_trace': candidate_trace,
                'status': document_status,
                'state_history': log_transition(AgentStatus.RECEIVED, document_status, actor='PublicCatalogueDocument')}
    from services.orchestrator.dataset_answer import build_dataset_answer
    dataset_response = await asyncio.to_thread(build_dataset_answer, state)
    if dataset_response is not None:
        _attach_candidate_trace(state, dataset_response['final_dict'])
        return {**dataset_response, 'candidate_trace': candidate_trace,
                'status': AgentStatus(dataset_response['status']),
                'state_history': log_transition(AgentStatus.RECEIVED, AgentStatus(dataset_response['status']), actor='DatasetSourcePassages')}
    from services.orchestrator.marine_mapping_execution import applicable, execute
    if applicable(original_query):
        outcome = await asyncio.to_thread(execute, state)
        _attach_candidate_trace(state, outcome['final_dict'])
        return outcome
    trace_summary = _candidate_trace_summary(candidate_trace)
    top_routes = [
        f"{row.get('route')}:{row.get('score')}"
        for row in trace_summary.get("top_routes", [])
        if isinstance(row, dict)
    ]
    if top_routes:
        debug_logs.append(f"Candidate routes(dry-run): {', '.join(top_routes)}")
    top_capabilities = [
        str(row.get("candidate_id"))
        for row in trace_summary.get("top_capabilities", [])[:3]
        if isinstance(row, dict) and row.get("candidate_id")
    ]
    if top_capabilities:
        debug_logs.append(f"Capability candidates(dry-run): {', '.join(top_capabilities)}")
    
    # 쿼리가 변경되더라도 state["query"]는 원문 유지를 위해 덮어쓰지 않습니다.
    
    # 1. LLM 추출 (의도, 대상 객체, 공간 조건, 시간 조건, 출력 형식)
    intent_type = "clarification_required"
    target_objects = []
    spatial_conditions = []
    temporal_conditions = []
    output_format = "MAP"
    base_location = ""
    intent_understanding = "분석 불가"
    execution_plan = "분석 불가"
    
    # 0. Fast deterministic intent gates. These avoid expensive semantic-cache
    # lookups for well-scoped external-data and document/RAG queries.
    fast_definition = is_definition_query(original_query) and bool(resolve_definition(original_query))
    from services.orchestrator.pipeline_diagnostics import diagnostic_request
    fast_diagnostic = diagnostic_request(original_query)
    fast_navigation_risk = _looks_like_navigation_risk_analysis(original_query) and not fast_definition
    fast_external_tide = _looks_like_external_tide_query(original_query)
    fast_external_weather = _looks_like_external_weather_query(original_query)
    from services.orchestrator.request_semantics import permits_document_answer
    document_request = permits_document_answer(original_query)
    fast_standard_rag = document_request and _looks_like_standard_rag_query(original_query)
    fast_dataset_evidence = _looks_like_dataset_evidence_query(original_query)
    fast_legal_or_no_evidence_rag = document_request and (
        _looks_like_legal_rag_query(original_query)
        or _looks_like_no_evidence_document_query(original_query)
        or bool(_requested_notice_families(original_query))
    )
    fast_time_series = _looks_like_time_series_query(original_query)
    fast_known_place = await asyncio.to_thread(_looks_like_known_place_search, original_query, state)
    combined_fast_query = f"{original_query} {query}"
    fast_requested_layer = bool(_requested_spatial_layer_targets(combined_fast_query))
    fast_spatial_or_traffic = (
        fast_requested_layer
        or
        _looks_like_traffic_query(combined_fast_query)
        or _looks_like_spatial_query(combined_fast_query)
        or _should_fast_execute_s101_hazard_radius(state)
        or _looks_like_place_lookup(original_query)
        or fast_known_place
        or _looks_like_explicit_time_series_request(combined_fast_query)
        or _looks_like_accident_relation_query(combined_fast_query)
        or _looks_like_accident_spatial_history_query(combined_fast_query)
        or _looks_like_accident_event_lookup_query(combined_fast_query)
        or _looks_like_policy_block_query(combined_fast_query)
        or _looks_like_ambiguous_hazard_query(combined_fast_query)
        or _looks_like_tidal_current_query(combined_fast_query)
        or _looks_like_sea_parting_query(combined_fast_query)
        or _looks_like_planned_port_query(combined_fast_query)
        or _looks_like_protected_area_query(combined_fast_query)
        or _looks_like_eddy_hazard_query(combined_fast_query)
        or _looks_like_island_query(combined_fast_query)
    )
    cached_intent = None if (fast_diagnostic or fast_definition or fast_navigation_risk or fast_external_tide or fast_external_weather or fast_standard_rag or fast_dataset_evidence or fast_legal_or_no_evidence_rag or fast_time_series or fast_spatial_or_traffic or fast_known_place) else await asyncio.to_thread(cache.check_cache, query)
    if fast_diagnostic:
        intent_type, target_objects, output_format = "DATA_DISCOVERY", [fast_diagnostic], "SUMMARY"
        intent_understanding = "실제 DB 또는 작업 추적으로 시스템 상태를 진단합니다."
        execution_plan = "진단 대상 확인 → 읽기 전용 조회 → 관측 결과와 검증 범위 반환"
    elif fast_definition:
        intent_type = "DEFINITION"
        target_objects = [resolve_definition(original_query)["canonical_term"]]
        output_format = "SUMMARY"
        intent_understanding = "등록된 출처에서 용어 정의를 조회합니다."
        execution_plan = "정의 registry와 원문 출처를 확인하여 정의를 반환합니다."
    elif fast_navigation_risk:
        intent_type = "ANALYSIS"
        target_objects = ["navigation_risk_explanation"]
        output_format = "SUMMARY"
        intent_understanding = "위치 문맥과 실제 통항자료·고시 근거로 위험 요인을 분석합니다."
        execution_plan = "분석 범위 확인 → 근거 조회 → 누락 근거와 분석 한계를 함께 반환합니다."
    elif fast_external_tide:
        intent_type = "DATA_DISCOVERY"
        target_objects = [term for term in ["대조기", "조석", "조위", "물때", "tide"] if term in original_query or term in query.lower()]
        if not target_objects:
            target_objects = ["tide_schedule"]
        temporal_conditions = [part for part in original_query.split() if "월" in part or part.isdigit()]
        output_format = "SUMMARY"
        intent_understanding = "Official tide prediction data is required for this tide/spring-tide schedule query."
        execution_plan = "1. Check local registry and discovery evidence. 2. If local data is unavailable, mark required external tide source. 3. Do not fabricate schedule dates."
    elif fast_external_weather:
        intent_type = "DATA_DISCOVERY"
        target_objects = [term for term in ["기상", "태풍", "풍속", "파고", "해상예보", "weather", "typhoon", "wave"] if term in original_query or term in query.lower()]
        if not target_objects:
            target_objects = ["marine_weather"]
        temporal_conditions = [part for part in original_query.split() if part in {"오늘", "내일", "모레"} or "월" in part or part.isdigit()]
        output_format = "SUMMARY"
        intent_understanding = "Official marine weather observation or forecast data is required for this query."
        execution_plan = "1. Check local registry and discovery evidence. 2. If local data is unavailable, mark required external marine weather source. 3. Do not fabricate weather values."
    elif fast_dataset_evidence:
        intent_type = "DATA_DISCOVERY"
        target_objects = ["gazetteer", "dataset_provenance"]
        output_format = "SUMMARY"
        intent_understanding = "Dataset/gazetteer provenance lookup is required."
        execution_plan = "1. Check dataset ingestion report. 2. Return source files, serving tables, row counts, and evidence candidates."
    elif fast_standard_rag or fast_legal_or_no_evidence_rag:
        intent_type = "KNOWLEDGE_SEARCH"
        from services.orchestrator.catalogue_document import document_targets
        document_subjects = document_targets(original_query, norm_result.get('canonical_terms', []))
        target_objects = list(dict.fromkeys(document_subjects['subjects'] + document_subjects['feature_codes'] + document_subjects['products']))
        if not target_objects:
            target_objects = [query]
        output_format = "SUMMARY"
        intent_understanding = "Marine standards or catalogue document search is required."
        execution_plan = "1. Route to Standard RAG Agent. 2. Retrieve graph-scoped document evidence. 3. Answer only with retrieved evidence and citations."
    elif fast_known_place:
        intent_type = "SPATIAL_SEARCH"
        target_objects = ["named_place"]
        output_format = "MAP"
        intent_understanding = "A known named marine place should be resolved from the gazetteer or place registry."
        execution_plan = "1. Resolve the named place against local gazetteers. 2. Return its source-backed location and map point."
    elif fast_spatial_or_traffic:
        if fast_requested_layer:
            intent_type = "SPATIAL_SEARCH"
            target_objects = ["dataset_spatial_layer"]
            output_format = "MAP"
            intent_understanding = "Requested dataset spatial layer search requires a validated reference geometry and spatial layer binding."
            execution_plan = "1. Resolve the reference place. 2. Execute the requested spatial layer radius search. 3. Return map features and evidence."
        elif _looks_like_accident_spatial_history_query(combined_fast_query):
            intent_type = "ACCIDENT_ANALYSIS"
            target_objects = ["accident_history"]
            output_format = "MAP"
            intent_understanding = "Nearby accident history requires a validated place anchor, radius, and accident event serving-table binding."
            execution_plan = "1. Resolve the reference place. 2. Validate accident spatial history binding. 3. Query serving.accident_events by distance and return map evidence."
        elif _looks_like_accident_event_lookup_query(combined_fast_query):
            intent_type = "ACCIDENT_ANALYSIS"
            target_objects = ["accident_events"]
            output_format = "MAP"
            intent_understanding = "사고 사례를 실제 사건 테이블에서 조회합니다."
            execution_plan = "사건 조회 조건 확인 → registry 후보 검증 → 읽기 전용 사건 조회"
        elif _looks_like_explicit_time_series_request(combined_fast_query):
            intent_type = "TIME_SERIES_ANALYSIS"
            target_objects = ["time_series"]
            output_format = "SUMMARY"
            intent_understanding = "Explicit time-series source query requires validated execution binding before analysis."
            execution_plan = "1. Check supplied time-series binding. 2. If execution contract is unavailable, return BLOCKED_DATA."
        elif _looks_like_traffic_query(combined_fast_query):
            intent_type = "TRAFFIC_ANALYSIS"
            target_objects = ["dynamic_traffic"]
            output_format = "SUMMARY"
            intent_understanding = "Dynamic maritime traffic analysis requires a validated traffic layer binding."
            execution_plan = "1. Check traffic data binding. 2. If unavailable, return BLOCKED_DATA without fabricating AIS/V-PASS results."
        else:
            intent_type = "SPATIAL_SEARCH"
            target_objects = ["spatial_feature"]
            output_format = "MAP"
            intent_understanding = "Spatial feature analysis requires validated reference geometry and spatial layer binding."
            execution_plan = "1. Check spatial geometry and layer binding. 2. If unavailable, return BLOCKED_DATA without running full graph search."
    elif fast_time_series:
        intent_type = "TIME_SERIES_ANALYSIS"
        target_objects = ["time_series"]
        output_format = "SUMMARY"
        intent_understanding = "Time-series analysis query with explicit data/source parameters."
        execution_plan = "1. Build observed time-series analysis plan. 2. Execute if data binding is available, otherwise return BLOCKED_DATA."
    elif cached_intent:
        intent_type = cached_intent.get("intent_type", "clarification_required")
        target_objects = cached_intent.get("target_objects", [])
        intent_understanding = cached_intent.get("intent_understanding", "분석 불가")
        execution_plan = cached_intent.get("execution_plan", "분석 불가")
        spatial_conditions = cached_intent.get("spatial_conditions", [])
        temporal_conditions = cached_intent.get("temporal_conditions", [])
        output_format = cached_intent.get("output_format", "MAP")
        if spatial_conditions:
            base_location = spatial_conditions[0].split()[0]
    else:
        # 1. 1차 규칙 검사 (Rule Check)
        rule_result = rule_router.evaluate(query)
        primary_agent = rule_result.get("primary_agent")
        secondary_agents = rule_result.get("secondary_agents", [])
        
        # 2. 의미 임베딩 검색 (Semantic Search)
        route_match = await asyncio.to_thread(router.route_query, query)
        intent_type = route_match
        
        if not primary_agent and intent_type != "clarification_required":
            # Registry에서 인텐트 기반 에이전트 찾기
            primary_agent = registry.find_agent_by_intent(intent_type)
            if not primary_agent:
                if intent_type == "SPATIAL_SEARCH":
                    primary_agent = "Spatial Analysis Agent"
                elif intent_type == "KNOWLEDGE_SEARCH":
                    primary_agent = "Knowledge Agent"
                    
        # 3. Agent Registry 확인 (권한 및 유효성)
        if primary_agent:
            user_clearance = state.get("clearance_level", 1)
            is_valid = registry.validate_agent(primary_agent, user_clearance)
            if not is_valid:
                intent_understanding = f"권한 부족 또는 잘못된 에이전트 접근: {primary_agent}"
                execution_plan = "실행 취소 (Block)"
                intent_type = "BLOCKED"
                primary_agent = None
            else:
                # 4 & 5. 라우팅 결정 및 Task Plan 생성
                if intent_type == "SPATIAL_SEARCH" or primary_agent == "Spatial Analysis Agent":
                    intent_type = "SPATIAL_SEARCH"
                    # 슬롯 추출 시도 (예: spatial_proximity_search 룰 적용)
                    extracted = await asyncio.to_thread(slot_extractor.extract, query, "spatial_proximity_search")
                    
                    # 모호성 및 누락 slot 검증
                    clarification_questions = []
                    
                    if not extracted:
                        clarification_questions.append("분석 대상을 정확히 파악할 수 없습니다. 다시 한번 말씀해 주시겠어요?")
                    else:
                        base_location = extracted.get("location", "")
                        radius_m = extracted.get("distance_m", "")
                        target = extracted.get("target_term", "")
                        # 1. 누락 slot 확인
                        if not target:
                            clarification_questions.append("어떤 객체를 찾으시는지 명확하지 않습니다. 무엇을 찾을까요?")
                        elif target in {"위험한 것", "위험요소", "위험물", "주의할 것"} and not any(ch.isdigit() for ch in query):
                            clarification_questions.append("추가 정보(거리 또는 영역)가 필요합니다. 어느 범위에서 어떤 위험요소를 찾을까요?")
                        elif "후보지" in query and "주변" in query and not any(ch.isdigit() for ch in query):
                            clarification_questions.append("해상풍력 후보지의 구체 위치 또는 검색 범위가 필요합니다.")
                        
                        # 반경 검색이거나 위치가 명시되지 않았을 때, map_bounds가 없으면 질문
                        req_spatial_ctx = state.get("spatial_context") or {}
                        map_bounds = req_spatial_ctx.get("map_bounds")
                        if not base_location and not map_bounds and (radius_m or "주변" in query or "근처" in query or "반경" in query):
                            clarification_questions.append("어느 지역을 기준으로 분석할까요? (예: 부산항, 여수 앞바다 등)을 확실히 알려주세요.")
                        
                        # 위험객체 모호성 검사 (다단계 파이프라인 적용)
                        from services.orchestrator.context_resolver import context_resolver
                        
                        context_result = context_resolver.resolve(
                            query=original_query,
                            normalized_query=query,
                            active_workspace=state.get("workspace_context"),
                            available_layers=state.get("available_layers"),
                            uploaded_assets=state.get("uploaded_assets"),
                            extracted_slots=extracted
                        )
                        
                        state["context_result"] = context_result
                        
                        if context_result.status == "NEEDS_CLARIFICATION":
                            state["clarification_questions"] = context_result.clarification_questions
                            clarification_questions.extend(context_result.clarification_questions)
                        elif context_result.status == "RESOLVED":
                            resolved_context = context_result.selected_context
                            # 컨텍스트가 결정된 경우, state에 기록하거나 후속 처리에 활용할 수 있음
                            state["spatial_context"] = state.get("spatial_context") or {}
                            state["spatial_context"]["resolved_domain_context"] = resolved_context
                            logger.info(f"Domain Context resolved: {resolved_context}")
                    
                    if clarification_questions:
                        logger.warning("NEEDS_CLARIFICATION triggered", query=query, questions=clarification_questions)
                        agent_res = AgentResult(
                            task_id=state.get("task_id", ""),
                            trace_id="",
                            agent_name=primary_agent,
                            agent_version="1.0",
                            status=AgentStatus.NEEDS_CLARIFICATION,
                            clarification_questions=clarification_questions,
                            structured_result={"reason": "대상 Feature와 위치가 불명확함"}
                        )
                        return {
                            "task_id": state["task_id"],
                            "query": original_query,
                            "organization_id": state.get("organization_id", "default_org"),
                            "user_id": state.get("user_id", "default_user"),
                            "status": AgentStatus.NEEDS_CLARIFICATION,
                            "agent_result": agent_res,
                            "clarification_questions": clarification_questions,
                            "normalized_query": query,
                            "normalization_debug": debug_logs,
                            "context_result": context_result,
                            "norm_result": norm_result,
                            "candidate_trace": candidate_trace,
                        }
                    
                    if extracted:
                        target_objects = [target] if target else []
                            
                        if radius_m:
                            spatial_conditions = [f"{base_location} 반경 {radius_m}m"]
                        else:
                            spatial_conditions = [f"{base_location}"]
                        
                    if context_result and context_result.selected_tool:
                        primary_agent = context_result.selected_agents[0] if context_result.selected_agents else primary_agent
                        
                        target_list = ", ".join(target_objects) if target_objects else "지정되지 않음"
                        range_str = f"{base_location} 기준 {radius_m}m" if radius_m else f"{base_location}"
                        ctx_kr = "항행안전" if resolved_context == "navigation_safety" else resolved_context
                        
                        intent_understanding = (
                            f"분석 기준: {ctx_kr} 기준 {target}\n"
                            f"대상 객체: {target_list}\n"
                            f"검색 범위: {range_str}"
                        )
                        execution_plan = f"1. {primary_agent} 호출\n2. {context_result.selected_tool} (템플릿: {context_result.query_template}) 실행\n3. 결과 도출"
                    else:
                        intent_understanding = f"[{primary_agent}] 하이브리드 라우팅 매칭 성공"
                        execution_plan = f"1. {primary_agent} 호출\n2. 필요시 보조 에이전트({', '.join(secondary_agents)}) 개입\n3. 결과 도출"
                    
                    logger.info("Hybrid Routing Fast Path hit", query=query, target=target_objects, primary=primary_agent)
                elif intent_type == "KNOWLEDGE_SEARCH" or primary_agent == "Knowledge Agent":
                    intent_type = "KNOWLEDGE_SEARCH"
                    target_objects = [query]
                    intent_understanding = f"[{primary_agent}] 지식 검색 라우팅 매칭"
                    execution_plan = f"1. {primary_agent} 호출\n2. 관련 규정 및 카탈로그 검색"
                    logger.info("Hybrid Routing Knowledge Path hit", query=query, primary=primary_agent)
        
        # 2. LLM Fallback (라우팅 실패 시)
        if intent_understanding == "분석 불가":
            try:
                if llm_api_enabled():
                    model_name = os.environ.get("LLM_MODEL", "gpt-4o-mini")
                    from services.orchestrator.routing_timeout import routing_timeout_seconds, invoke_routing_fallback
                    fallback_timeout = routing_timeout_seconds()
                    llm = ChatOpenAI(model=model_name, temperature=0, timeout=fallback_timeout, max_retries=0)
                    sys_msg = SystemMessage(content='''당신은 해양공간 지능분석 플랫폼의 Intent Parser(오케스트레이터)입니다.
                다음 지시문을 엄격히 준수하여 순수 JSON 형태로만 응답하세요.

                [핵심 지시문]
                - 사용자가 "위험 객체", "위험구역", "위험요소", "주의구역", "사고위험"이라고 말하면 단일 Feature로 단정하지 마십시오.
                - 반드시 Risk Dictionary(위험도 프로파일)를 조회하여 risk_context를 결정해야 합니다.
                - risk_context가 명확하지 않으면 다음 순서로 판단하십시오:
                  1. 질의에 "항로, 선박, 통항, 항행, 운항, AIS"가 있으면 `navigation_safety`로 분류한다.
                  2. 질의에 "해상풍력, 후보지, 입지, 개발, 제약조건"이 있으면 `offshore_wind_site`로 분류한다.
                  3. 질의에 "사고, 충돌, 좌초, 기관손상, 화재, 사고다발"이 있으면 `accident_prevention`으로 분류한다.
                  4. 질의에 "지도에 표시"가 있으면 Map Agent를 추가한다.
                  5. 질의에 "보고서"가 있으면 Map·Report Agent를 추가한다.
                  6. risk_context가 불명확하면 사용자에게 확인 질문(clarification_questions)을 생성한다.
                - LLM은 위험 객체명이나 대상 명칭을 임의로 생성하지 마십시오. Marine Term Dictionary에 명시된 canonical_term(표준 용어) 및 candidate_features를 우선적으로 추출하고, Feature Dictionary, GB_ENC codeinformation, 사고유형 사전을 함께 참조하여 추론하십시오.
                - 공간분석은 Spatial Analysis Agent와 PostGIS Tool로 수행합니다.

                [출력 JSON 구조]
                1. 'intent_type': 질의의 분석 유형 (예: SPATIAL_SEARCH, RISK_ANALYSIS, KNOWLEDGE_SEARCH)
                2. 'target_objects': 분석 대상 객체들의 배열 (예: ["정박지", "선석", "위험객체"])
                3. 'spatial_conditions': 공간 및 위치 조건 배열 (예: ["부산항 반경 3km"])
                4. 'temporal_conditions': 시간 조건 배열 (예: ["최신"])
                5. 'output_format': 출력 형식 (예: "지도, 표, 요약", "Map")
                6. 'intent_understanding': 사용자의 의도를 분석한 구체적인 내용 및 risk_context (예: "항행 안전 기준에 따라 부산항 3km 이내 선박 충돌 위험구역 탐색")
                7. 'execution_plan': 실행 계획 및 제어 절차 (예: "1. Spatial Analysis Agent 호출 2. 반경 3km 공간분석 수행 3. Map Agent로 지도 시각화")
                8. 'clarification_questions': 질문이 필요한 경우 배열로 추가 (선택사항)
                
                응답 포맷: 
                {
                    "intent_type": "SPATIAL_SEARCH", 
                    "target_objects": ["객체명"], 
                    "spatial_conditions": ["위치조건"],
                    "temporal_conditions": ["시간조건"],
                    "output_format": "출력형식",
                    "intent_understanding": "의도 분석 내용",
                    "execution_plan": "실행 계획 절차",
                    "clarification_questions": []
                }''')
                    response = await invoke_routing_fallback(llm, [sys_msg, HumanMessage(content=query)], fallback_timeout)
                    
                    content = response.content.strip()
                    if content.startswith("```json"): content = content[7:-3]
                    elif content.startswith("```"): content = content[3:-3]
                    parsed = json.loads(content)
                    
                    intent_type = parsed.get("intent_type", "clarification_required")
                    target_objects = parsed.get("target_objects", [])
                    intent_understanding = parsed.get("intent_understanding", "분석 불가")
                    execution_plan = parsed.get("execution_plan", "분석 불가")
                    spatial_conditions = parsed.get("spatial_conditions", [])
                    temporal_conditions = parsed.get("temporal_conditions", [])
                    output_format = parsed.get("output_format", "MAP")
                    
                    if spatial_conditions:
                        base_location = spatial_conditions[0].split()[0]
                        
                    # 캐시 저장
                    await asyncio.to_thread(cache.add_to_cache, query, parsed)
                    
            except Exception as e:
                logger.error("LLM parsing failed", error=str(e))
                if "분석" in query or "보여" in query or "찾아" in query:
                    intent_type = "SPATIAL_SEARCH"
                target_objects = [query]
                for word in query.split():
                    if word.endswith("항") or word.endswith("만") or word.endswith("섬") or word.endswith("도") or word.endswith("바다"):
                        base_location = word
                        spatial_conditions.append(base_location)
                        break
                        
                # 3. Completely failed
                if intent_understanding == "분석 불가" and not primary_agent:
                    collector.record_failure(
                        query=query,
                        predicted_agent="None",
                        failure_reason="하이브리드 라우터 및 LLM Fallback 모두 실패 (완전한 분석 불가)",
                        fix="새로운 의도 학습 또는 키워드 룰 추가 필요"
                    )
                        
    temporal_window = _extract_temporal_window_from_query(combined_fast_query if fast_spatial_or_traffic else original_query)
    if temporal_window and not temporal_conditions:
        temporal_conditions = [temporal_window["preset"]]

    intent = Intent(
        intent_type=intent_type, 
        target_objects=target_objects,
        intent_understanding=intent_understanding,
        execution_plan=execution_plan,
        spatial_conditions=spatial_conditions,
        temporal_conditions=temporal_conditions,
        output_format=output_format,
        normalized_query=query
    )
    req_spatial_ctx = state.get("spatial_context") or {}
    map_bounds = req_spatial_ctx.get("map_bounds")
    extracted_payload = None
    if fast_spatial_or_traffic:
        extracted_payload = {}
        if isinstance(req_spatial_ctx, dict):
            if req_spatial_ctx.get("base_location") or req_spatial_ctx.get("location_text"):
                extracted_payload["location"] = req_spatial_ctx.get("base_location") or req_spatial_ctx.get("location_text")
            if req_spatial_ctx.get("buffer_distance") is not None:
                extracted_payload["distance_m"] = req_spatial_ctx.get("buffer_distance")
    elif 'extracted' in locals() and extracted:
        extracted_payload = extracted
    elif intent_type in ("SPATIAL_SEARCH", "spatial_proximity_search", "marine_hazard_feature_search"):
        extracted_payload = await asyncio.to_thread(slot_extractor.extract, query, "spatial_proximity_search")
    extracted_payload = _enrich_extracted_slots(extracted_payload, norm_result)
    if 'document_subjects' in locals():
        if document_subjects['subjects']:
            extracted_payload['target_term'] = document_subjects['subjects'][0]
        extracted_payload['target_features'] = document_subjects['feature_codes']
    # Parser/model numbers must match source quantities or explicit request context.
    from services.orchestrator.slot_evidence import ground_distance_payload
    extracted_payload = ground_distance_payload(original_query, extracted_payload, req_spatial_ctx)
    extracted_payload['semantic_slot_binding'] = semantic_bindings
    
    # extracted가 있는지 확인
    radius_m = None
    if extracted_payload:
        radius_val = extracted_payload.get("distance_m")
        if radius_val:
            try:
                radius_m = float(radius_val)
            except (TypeError, ValueError):
                pass
        if not base_location and extracted_payload.get("location"):
            base_location = extracted_payload.get("location")

    if base_location or map_bounds or req_spatial_ctx.get("geometry"):
        spatial_context = SpatialContext(
            base_location=base_location,
            place_id=req_spatial_ctx.get("place_id"),
            place_version=req_spatial_ctx.get("place_version"),
            geometry=req_spatial_ctx.get("geometry"),
            crs=req_spatial_ctx.get("crs") or "EPSG:4326",
            map_bounds=map_bounds,
            buffer_distance=radius_m
        )
    else:
        spatial_context = None

    preserved_spatial_context = dict(req_spatial_ctx)
    if spatial_context:
        for key, value in spatial_context.model_dump().items():
            if key not in preserved_spatial_context and value is not None:
                preserved_spatial_context[key] = value
    if req_spatial_ctx.get("geometry") and "crs" not in req_spatial_ctx:
        preserved_spatial_context.pop("crs", None)
    
    task_id = str(state.get("task_id") or state.get("request_id") or "unknown_task")
    user_id = str(state.get("user_id") or "default_user")
    organization_id = str(state.get("organization_id") or "default_org")
    req = AgentRequest(
        task_id=task_id,
        trace_id=f"tr-{task_id}",
        user_id=user_id,
        organization_id=organization_id,
        agent_name="ClarificationAgent",
        original_query=original_query,
        parsed_intent=intent,
        spatial_context=spatial_context,
        security_context=SecurityContext(clearance_level="PUBLIC")
    )
    req.previous_agent_outputs["extracted_slots"] = extracted_payload
    req.query_execution_context = _build_query_execution_context(
        {**state, "normalized_query": query, "spatial_context": spatial_context.model_dump() if spatial_context else state.get("spatial_context")},
        extracted_payload,
        state.get("context_result"),
    )
    
    if intent_type in {"TRAFFIC_ANALYSIS", "ACCIDENT_ANALYSIS"} and not fast_dataset_evidence:
        from services.orchestrator.query_candidate_broker import select_execution_route
        candidate_trace = select_execution_route(candidate_trace, intent_type,
            "The requested analytical output determines the execution route; named-place resolution can remain a prerequisite.")
    elif intent_type == "SPATIAL_SEARCH" and fast_requested_layer:
        from services.orchestrator.query_candidate_broker import select_execution_route
        candidate_trace = select_execution_route(candidate_trace, "SPATIAL_ANALYSIS", "Requested feature geometry requires spatial execution after place resolution.")
    # RECEIVED -> INTENT_PARSED 로깅
    return {
        "task_id": task_id,
        "query": original_query,
        "organization_id": organization_id,
        "user_id": user_id,
        "agent_request": req, 
        "status": AgentStatus.INTENT_PARSED,
        "state_history": log_transition(AgentStatus.RECEIVED, AgentStatus.INTENT_PARSED),
        "normalized_query": query,
        "normalization_debug": debug_logs,
        "norm_result": norm_result,
        "context_result": state.get("context_result"),
        "spatial_context": preserved_spatial_context,
        "extracted_slots": extracted_payload,
        "candidate_trace": candidate_trace,
        "korean_query_analysis": korean_analysis,
        "query_contract_blocked": False,
        "source_mapping_handled": False,
        "selected_feature_handled": False,
    }

from services.orchestrator.feature_resolver import feature_resolver

async def graph_rag_node(state: OrchestratorState) -> OrchestratorState:
    """Run graph candidate discovery between normalization and context resolution."""
    query = state.get("query") or state.get("normalized_query") or ""
    intent = state.get("agent_request").parsed_intent if state.get("agent_request") else None
    norm = state.get("norm_result") or {}
    derived_seed = [
        item for item in (norm.get("derived_concepts", []) or norm.get("canonical_terms", []))
        if _valid_derived_concept(item)
    ]
    seed_context = {
        "target_features": list(intent.target_objects) if intent else [],
        "derived_concepts": derived_seed,
        "document_type": norm.get("document_type", []),
    }
    bindings = (state.get('candidate_trace') or {}).get('semantic_slot_binding') or {}
    seed_context['validated_seed_ids'] = bindings.get('kg_seed_ids', [])
    seed_context['target_features'] = list(dict.fromkeys(seed_context['target_features'] + bindings.get('target_features', [])))
    import asyncio
    retrieved_context = await asyncio.to_thread(graph_rag_retriever.retrieve, query, seed_context)
    context = _sanitize_graph_context_for_execution(
        retrieved_context,
        query,
        seed_context,
    )
    return {
        "graph_context": context,
        "graph_rag_context": context,
        "candidate_trace": state.get("candidate_trace"),
        "status": AgentStatus.INTENT_PARSED,
        "state_history": log_transition(AgentStatus.INTENT_PARSED, AgentStatus.INTENT_PARSED, actor="GraphRAGRetriever", reason="KG candidate plan created"),
    }

def _quality_metrics_from_state(
    state: OrchestratorState,
    *,
    fast_path: str | None = None,
    exact: bool = False,
    blocked_no_evidence: bool = False,
) -> dict:
    graph_context = state.get("graph_context") or state.get("graph_rag_context") or {}
    quality = graph_context.get("quality_metrics") if isinstance(graph_context, dict) else None
    if isinstance(quality, dict) and quality:
        result = dict(quality)
        result.setdefault("fast_path", fast_path)
        return result
    from services.orchestrator.quality import unmeasured_quality
    return unmeasured_quality(method="source_lookup", exact_registry_match=exact,
                              no_evidence=blocked_no_evidence, fast_path=fast_path)


def _record_query_quality_issues(state: OrchestratorState, final_dict: dict) -> None:
    if not isinstance(final_dict, dict):
        return
    structured = final_dict.get("structured_result") if isinstance(final_dict.get("structured_result"), dict) else {}
    orch = final_dict.get("orchestrator_v2") if isinstance(final_dict.get("orchestrator_v2"), dict) else {}
    route_plan = orch.get("route_plan") if isinstance(orch.get("route_plan"), dict) else {}
    quality = final_dict.get("quality_metrics") or structured.get("quality_metrics") or orch.get("quality_metrics") or {}
    evidence_summary = structured.get("evidence_candidate_summary") or {}
    task_id = str(final_dict.get("task_id") or state.get("task_id") or "")
    query = str(state.get("query") or final_dict.get("original_query") or "")
    issues: list[tuple[str, str, dict]] = []

    status = str(final_dict.get("status") or structured.get("status") or state.get("status") or "")
    error_code = final_dict.get("error_code")
    if error_code in {"NO_AUTHORITATIVE_EVIDENCE", "BLOCKED_DATA"} or status in {"BLOCKED", "BLOCKED_DATA"}:
        issues.append(("blocked_or_no_evidence_response", "high", {"status": status, "error_code": error_code}))

    method = str(quality.get("method") or "")
    estimated_accuracy = quality.get("estimated_accuracy")
    kg_similarity = quality.get("kg_similarity")
    evidence_similarity = quality.get("evidence_similarity")
    if method == "quality_unavailable":
        issues.append(("quality_metrics_unavailable", "medium", {"method": method}))
    try:
        if estimated_accuracy is not None and float(estimated_accuracy) < 0.55:
            issues.append(("low_estimated_accuracy", "medium", {"estimated_accuracy": estimated_accuracy}))
    except (TypeError, ValueError):
        pass
    try:
        if kg_similarity is not None and float(kg_similarity) < 0.35:
            issues.append(("low_kg_similarity", "medium", {"kg_similarity": kg_similarity}))
    except (TypeError, ValueError):
        pass
    try:
        if evidence_similarity is not None and float(evidence_similarity) < 0.35:
            issues.append(("low_evidence_similarity", "medium", {"evidence_similarity": evidence_similarity}))
    except (TypeError, ValueError):
        pass

    route_status = str(route_plan.get("route_plan_status") or route_plan.get("status") or "")
    if route_plan.get("execution_ready") is True:
        missing_ready_parts = []
        for key in ("tools", "data", "slots"):
            value = route_plan.get(key)
            if value in (None, [], {}):
                missing_ready_parts.append(key)
        if missing_ready_parts:
            issues.append(("unsafe_execution_ready_without_bindings", "high", {"missing": missing_ready_parts, "route_plan_status": route_status}))

    if (
        route_plan.get("execution_ready") is False
        and not route_plan.get("clarification_required")
        and not route_status.startswith("BLOCKED")
    ):
        issues.append(("execution_not_ready_without_clarification", "high", {"route_plan_status": route_plan.get("route_plan_status")}))

    seen: set[str] = set()
    for issue_type, severity, details in issues:
        if issue_type in seen:
            continue
        seen.add(issue_type)
        collector.record_quality_issue(
            query=query,
            task_id=task_id,
            issue_type=issue_type,
            severity=severity,
            route_plan=route_plan,
            quality_metrics=quality,
            evidence_summary=evidence_summary,
            details=details,
        )

@validated_lookup("local_document_lookup", delegate_if=lambda state: _looks_like_navigation_risk_analysis(state.get("query") or ""))
async def fast_document_answer_node(state: OrchestratorState) -> OrchestratorState:
    """Return authoritative local catalogue answers without vector/LLM orchestration."""
    if _looks_like_navigation_risk_analysis(state.get("query") or ""):
        from services.orchestrator.navigation_risk import navigation_risk_analysis_node
        return await navigation_risk_analysis_node(state)
    raw_query = " ".join(str(item or "") for item in [state.get("query", ""), state.get("normalized_query", "")])
    navigation_risk_analysis = _looks_like_navigation_risk_analysis(raw_query)
    query, resolved_location = _legal_query_with_spatial_context(state, raw_query)
    nearest_port = nearest_port_distance_m = None
    temporal_window = _extract_temporal_window_from_query(query)
    feature = _exact_s101_feature_match(query)
    relation = _exact_s100_s101_relation_match(query)
    legal_notice_docs = _legal_notice_documents_for_query(query)
    traffic_result = None
    traffic_error = None
    legal_notice_intent = _looks_like_legal_rag_query(query) or bool(_requested_notice_families(query))
    no_evidence = _looks_like_no_evidence_document_query(query) or (legal_notice_intent and not legal_notice_docs)
    if feature:
        code = str(feature.get("code") or "")
        name = str(feature.get("name") or code)
        definition = str(feature.get("definition") or "").strip()
        aliases = [str(alias) for alias in feature.get("aliases") or []]
        primitives = feature.get("primitives") or feature.get("permitted_primitives") or []
        content = (
            f"S-101 Feature Catalogue feature definition. Feature code: {code}. "
            f"Feature name: {name}. Definition: {definition}. "
            f"Aliases: {', '.join(aliases) if aliases else 'N/A'}. "
            f"Permitted primitives: {', '.join(str(item) for item in primitives) if primitives else 'N/A'}."
        )
        doc = {
            "document_id": f"s101_feature_exact_{code.lower()}",
            "title": "S-101 Feature Catalogue 2.0.0",
            "version": "2.0.0",
            "section": f"feature:{code}",
            "page": "N/A",
            "source": "s101_feature_catalogue_v2_xml",
            "excerpt_reference": content,
            "retrieved_at": datetime.utcnow().isoformat() + "Z",
            "relevance_score": 1.0,
        }
        citation = {
            "document_id": doc["document_id"],
            "source": doc["title"],
            "source_id": "s101_feature_catalogue_v2_xml",
            "source_file": feature.get("source"),
            "section": doc["section"],
            "document_type": "feature_catalogue",
            "chunk_id": doc["document_id"],
            "similarity": 1.0,
            "summary_ko": f"{doc['title']} / {doc['section']}: {name}의 정의는 \"{definition}\"입니다.",
            "detail_label": "상세정보",
            "detail_text": content,
            "provenance": {"method": "exact_s101_feature_catalogue_lookup", "query": query},
        }
        answer = (
            f"검색 질의와 관련된 근거 문서 1건을 찾았습니다. "
            f"대표 근거는 S-101 Feature Catalogue 2.0.0 / feature:{code}이며, "
            f"정의는 다음과 같습니다: {definition}"
        )
        dceg_docs = _s101_dceg_docs_for_feature_exact(feature)
        dceg_citations = [
            {
                "document_id": item["document_id"],
                "source": item["title"],
                "source_id": item.get("source_id"),
                "source_file": item.get("source_file"),
                "section": item.get("section"),
                "document_type": "dceg",
                "chunk_id": item.get("chunk_id"),
                "page": item.get("page"),
                "similarity": item.get("relevance_score"),
                "summary_ko": (
                    f"{item.get('title')} / {item.get('section')} / page {item.get('page')}: "
                    f"{str(item.get('excerpt_reference') or '')[:180]}"
                ),
                "detail_label": "상세정보",
                "detail_text": item.get("excerpt_reference"),
                "provenance": {"method": "exact_s101_dceg_lookup", "query": query},
            }
            for item in dceg_docs
        ]
        documents = [doc, *dceg_docs]
        citations = [citation, *dceg_citations]
        dceg_refs = ", ".join(
            f"{item.get('title')} / {item.get('section')}"
            for item in dceg_docs
            if item.get("title") and item.get("section")
        )
        answer = (
            f"S-101 Feature Catalogue 2.0.0 기준 {name}의 정의는 \"{definition}\"입니다. "
            f"근거는 Feature Catalogue의 feature:{code} 항목입니다."
        )
        if dceg_refs:
            answer += (
                f" 인코딩 지침 근거는 S-101 Annex A DCEG Ed. 2.0.0의 객체별 본문 청크이며, "
                f"참조 위치는 {dceg_refs}입니다."
            )
        dceg_refs_with_pages = ", ".join(
            f"{item.get('title')} / {item.get('section')} / page {item.get('page')}"
            for item in dceg_docs
            if item.get("title") and item.get("section")
        )
        answer = (
            f"S-101 Feature Catalogue 2.0.0 기준 {name}의 정의는 \"{definition}\"입니다. "
            f"근거는 Feature Catalogue의 feature:{code} 항목입니다."
        )
        if dceg_refs_with_pages:
            answer += (
                f" 인코딩 지침 근거는 S-101 Annex A DCEG Ed. 2.0.0의 객체별 본문 청크에서 확인했으며, "
                f"참조 위치는 {dceg_refs_with_pages}입니다. 긴 원문은 상세정보에서 확인할 수 있습니다."
            )
        target_term = code
    elif relation:
        target_term = "S-100/S-101"
        content = (
            "S-100 is the IHO universal hydrographic data framework. "
            "S-101 is the Electronic Navigational Chart product specification built on the S-100 framework. "
            "In this GeoLLM registry, S-100 is marked as framework and S-101 as base_electronic_navigational_chart."
        )
        doc = {
            "document_id": "s100_s101_mapping_registry",
            "title": "S-100/S-101 Mapping Registry",
            "version": "0.1",
            "section": "products:S-100,S-101",
            "page": "N/A",
            "source": "data/s100_s101_mapping_registry.yaml",
            "excerpt_reference": content,
            "retrieved_at": datetime.utcnow().isoformat() + "Z",
            "relevance_score": 1.0,
        }
        citation = {
            "document_id": doc["document_id"],
            "source": doc["title"],
            "source_id": "s100_s101_mapping_registry",
            "source_file": "data/s100_s101_mapping_registry.yaml",
            "section": doc["section"],
            "document_type": "mapping_registry",
            "chunk_id": doc["document_id"],
            "similarity": 1.0,
            "provenance": {"method": "exact_s100_s101_relation_lookup", "query": query},
        }
        answer = (
            "S-100은 IHO의 범용 수로 데이터 프레임워크이고, "
            "S-101은 그 S-100 프레임워크를 기반으로 한 ENC 제품 사양입니다. "
            "로컬 매핑 registry에서는 S-100을 framework, S-101을 base_electronic_navigational_chart 역할로 관리합니다."
        )
    elif legal_notice_docs:
        target_term = "navigation_risk_legal_analysis" if navigation_risk_analysis else "legal_notice_registry"
        documents = legal_notice_docs
        citations = [
            {
                "document_id": item["document_id"],
                "source": item["title"],
                "source_id": item.get("source_id"),
                "source_file": item.get("source_file"),
                "source_url": item.get("source_url"),
                "section": item.get("section"),
                "document_type": "legal_notice",
                "chunk_id": item["document_id"],
                "notice_no": item.get("notice_no"),
                "notice_date": item.get("notice_date"),
                "effective_date": item.get("effective_date"),
                "authority": item.get("authority"),
                "notice_family": item.get("notice_family"),
                "notice_family_label": item.get("notice_family_label"),
                "ports": item.get("ports") or [],
                "basis_laws": item.get("basis_laws") or [],
                "spatial_binding_status": item.get("spatial_binding_status"),
                "similarity": item.get("relevance_score"),
                "summary_ko": item.get("excerpt_reference"),
                "detail_label": "상세정보",
                "detail_text": item.get("excerpt_reference"),
                "provenance": {"method": "legal_notice_registry_lookup", "query": query},
            }
            for item in documents
        ]
        doc = documents[0]
        citation = citations[0]
        answer = _navigation_risk_answer(query, documents) if navigation_risk_analysis else _legal_notice_answer(query, documents)
    elif no_evidence:
        target_term = "no_authoritative_evidence"
        doc = {
            "document_id": "no_authoritative_evidence",
            "title": "No authoritative local evidence",
            "version": "N/A",
            "section": "no_evidence",
            "page": "N/A",
            "source": "local_registry_and_catalogue_fast_check",
            "excerpt_reference": "No authoritative local legal or standard evidence was found for this query.",
            "retrieved_at": datetime.utcnow().isoformat() + "Z",
            "relevance_score": 0.0,
        }
        citation = {
            "document_id": doc["document_id"],
            "source": doc["title"],
            "source_id": "no_authoritative_evidence",
            "source_file": None,
            "section": doc["section"],
            "document_type": "no_evidence",
            "chunk_id": doc["document_id"],
            "similarity": 0.0,
            "provenance": {"method": "deterministic_no_evidence_fast_check", "query": query},
        }
        answer = (
            "요청한 법령/고시/표준 항목에 대해 현재 로컬 authoritative registry와 catalogue에서 "
            "확정 근거를 찾지 못했습니다. 근거 없는 조항, 날짜, feature 정의는 생성하지 않습니다."
        )
    else:
        # Defensive contract for callers that bypass the dispatch gate. An
        # absent exact match is a scoped lookup outcome, not a runtime crash or
        # evidence that the entire document corpus has no relevant source.
        from services.orchestrator.catalogue_document import exact_document_unmatched
        return exact_document_unmatched(state)
    documents = locals().get("documents", [doc])
    citations = locals().get("citations", [citation])
    doc_blocked = target_term == "no_authoritative_evidence"
    legal_result = target_term in {"legal_notice_registry", "navigation_risk_legal_analysis"}
    quality_metrics = _quality_metrics_from_state(
        state,
        fast_path="document_no_evidence" if doc_blocked else ("legal_notice_registry" if legal_result else "authoritative_s101_feature_catalogue"),
        exact=not doc_blocked and not legal_result,
        blocked_no_evidence=doc_blocked,
    )
    data_bindings = ["s101_feature_catalogue", "s101_dceg_2_0_0"] if feature else (["legal_notice_registry"] if legal_result else ["s101_feature_catalogue"])
    route_plan = {
        "task_id": f"TASK-DOC-FAST-{state['task_id'][:3].upper()}",
        "status": "BLOCKED_DATA" if doc_blocked else "PLAN_READY",
        "intent": "ANALYSIS" if navigation_risk_analysis else "KNOWLEDGE_SEARCH",
        "context": "navigation_risk" if navigation_risk_analysis else ("legal_notice" if target_term == "legal_notice_registry" else "standard_document"),
        "analysis_type": "navigation_risk_explanation" if navigation_risk_analysis else "document_search",
        "derived_concept": None,
        "primary_agent": "Navigation Risk Analysis Agent" if navigation_risk_analysis else "Standard RAG Agent",
        "secondary_agents": ["AIS Analysis Agent", "Standard RAG Agent"] if navigation_risk_analysis else [],
        "slots": {
            "target_term": target_term,
            "analysis_type": "navigation_risk_explanation" if navigation_risk_analysis else "document_search",
            "temporal_window": temporal_window,
            "resolved_location": resolved_location or _requested_port_name(query),
            "nearest_port": nearest_port,
            "nearest_port_distance_m": nearest_port_distance_m,
        },
        "tools": ["rag.graph_scoped_retrieve", "traffic.dynamic_layer_search", "postgis.dwithin"] if navigation_risk_analysis else ["rag.graph_scoped_retrieve"],
        "data": data_bindings + (["DynamicTrafficLayer"] if navigation_risk_analysis else []),
        "outputs": ["StandardDocumentOutput", "EvidenceBundle", "Summary"],
        "clarification_required": False,
        "confidence": None,
        "execution_ready": False,
        "route_plan_status": "BLOCKED_DATA" if doc_blocked else "PLAN_READY",
    }
    final_dict = {
        "task_id": state["task_id"],
        "trace_id": f"tr-{state['task_id']}",
        "agent_name": "Navigation Risk Analysis Agent" if navigation_risk_analysis else "Standard RAG Agent",
        "agent_version": "2.2.0-authoritative-fast-path",
        "status": AgentStatus.BLOCKED if doc_blocked else AgentStatus.COMPLETED,
        "error_code": "NO_AUTHORITATIVE_EVIDENCE" if doc_blocked else None,
        "summary": answer,
        "answer_text": answer,
        "structured_result": {
            "retrieved_count": 0 if doc_blocked else len(documents),
            "analysis_type": route_plan["analysis_type"],
            "documents": [] if doc_blocked else documents,
            "citations": [] if doc_blocked else citations,
            "no_evidence": doc_blocked,
            "evidence_candidate_summary": {},
            "quality_metrics": quality_metrics,
            "temporal_window": temporal_window,
            "nearest_port_resolution": {
                "port": nearest_port or _requested_port_name(query),
                "distance_m": nearest_port_distance_m,
                "method": "map_center_nearest_curated_port" if nearest_port else "explicit_or_resolved_location",
            } if navigation_risk_analysis else None,
            "traffic_analysis": (traffic_result or {}).get("structured_result") if navigation_risk_analysis else None,
            "traffic_error": traffic_error if navigation_risk_analysis and not traffic_result else None,
            "web_rag_usage": {
                "web_used": False,
                "rag_used": target_term == "legal_notice_registry",
                "llm_used": False,
                "execution_path": "document_no_evidence" if doc_blocked else "authoritative_document_fast_path",
                "local_authoritative_registry_checked": True,
                "embedding_independent": True,
            },
        },
        "evidence_bundle": {
            "rag_evidence": [] if doc_blocked else citations,
            "kg_provenance": [],
            "regulatory_evidence": [] if doc_blocked else (citations if legal_result else []),
            "spatial_feature_evidence": ((traffic_result or {}).get("evidence_bundle") or {}).get("spatial_feature_evidence", []),
            "spatial_layer_evidence": ((traffic_result or {}).get("evidence_bundle") or {}).get("spatial_layer_evidence", []),
            "accident_relation_evidence": [],
        },
        "orchestrator_v2": {
            "route_plan": route_plan,
            "query_execution_context": {
                "readiness": "BLOCKED_DATA" if doc_blocked else "READY",
                "blockers": ["NO_AUTHORITATIVE_EVIDENCE: local legal/standard evidence is not available"] if doc_blocked else [],
                "warnings": [],
                "data_bindings": [{"dataset_id": item, "relation": "authoritative_lookup"} for item in data_bindings],
                "tool_bindings": [{"tool_id": "rag.graph_scoped_retrieve", "operation": "legal_notice_registry_lookup" if target_term == "legal_notice_registry" else "exact_catalogue_lookup"}],
            },
            "embedding_independent": True,
            "fast_path": "document_no_evidence" if doc_blocked else ("legal_notice_registry" if legal_result else "authoritative_s101_feature_catalogue"),
            "quality_metrics": quality_metrics,
        },
        "contract_version": "geollm.execution.v1",
        "request_id": state.get("task_id"),
    }
    if navigation_risk_analysis and traffic_result:
        final_dict["map_layers"] = traffic_result.get("map_layers") or []
        final_dict["features"] = traffic_result.get("features")
    _attach_candidate_trace(state, final_dict)
    _record_query_quality_issues(state, final_dict)
    return {
        "final_dict": final_dict,
        "task_plan": route_plan,
        "query_execution_context": final_dict["orchestrator_v2"]["query_execution_context"],
        "candidate_trace": state.get("candidate_trace"),
        "status": AgentStatus.BLOCKED if doc_blocked else AgentStatus.COMPLETED,
        "state_history": log_transition(AgentStatus.INTENT_PARSED, AgentStatus.BLOCKED if doc_blocked else AgentStatus.COMPLETED, actor="FastDocumentAnswer"),
    }

DATASET_EVIDENCE_DOC_TYPES = {
    "dataset_profile",
    "accident_data",
    "supplemental_document",
}


DATASET_EVIDENCE_STOPWORDS = {
    "dataset",
    "data",
    "set",
    "csv",
    "zip",
    "file",
    "source",
    "provenance",
    "evidence",
    "embedding",
    "embedded",
    "chunks",
    "chunk",
    "근거",
    "출처",
    "원천",
    "적재",
    "임베딩",
    "학습",
    "데이터",
    "데이터셋",
    "데이터",
    "파일",
    "확인",
    "알려줘",
    "보여줘",
    "됐는지",
    "되었는지",
    "어떤",
    "어디까지",
}


def _dataset_evidence_terms(query: str) -> list[str]:
    text = query or ""
    text = text.replace("조산사고", "조난사고")
    raw_tokens = re.findall(r"[0-9A-Za-z가-힣_()&#./-]{2,}", text)
    terms: list[str] = []
    generic_stems = ("근거", "출처", "원천", "적재", "임베딩", "학습", "확인", "데이터셋", "데이터", "파일")
    for token in raw_tokens:
        cleaned = _strip_korean_particles(token)
        cleaned = token.strip("`'\".,;:!?[]{}")
        cleaned = re.sub(r"(?:은|는|이|가|을|를|로|으로|에서|에게|까지|부터|인지|됐는지|되었는지|되는지|된것|된 것)$", "", cleaned)
        lowered = cleaned.lower()
        if (
            len(cleaned) < 2
            or lowered in DATASET_EVIDENCE_STOPWORDS
            or cleaned in DATASET_EVIDENCE_STOPWORDS
            or any(cleaned.startswith(stem) for stem in generic_stems)
        ):
            continue
        terms.append(cleaned)
        if "_" in cleaned:
            terms.extend(part for part in cleaned.split("_") if len(part) >= 2)
        if "/" in cleaned or "\\" in cleaned:
            terms.extend(part for part in re.split(r"[/\\]", cleaned) if len(part) >= 2)
    deduped: list[str] = []
    seen: set[str] = set()
    for term in terms:
        key = term.lower()
        if key not in seen:
            seen.add(key)
            deduped.append(term)
    return deduped[:10]


def _dataset_evidence_db_url() -> str:
    return os.environ.get("S101_DB_URL") or os.environ.get("POSTGIS_URL") or ""


def _query_dataset_evidence_sources(query: str, limit: int = 12) -> list[dict]:
    terms = _dataset_evidence_terms(query)
    if not terms:
        return []
    db_url = _dataset_evidence_db_url()
    if not db_url:
        logger.warning("Dataset evidence lookup skipped: database URL is not configured")
        return []
    from services.orchestrator.reporting_and_source_scope import (filename_identities, identity_terms,
        source_identity, source_rank, literal_ilike_pattern)
    patterns = [literal_ilike_pattern(term) for term in terms]
    requested_files = filename_identities(query)
    scope_patterns = [literal_ilike_pattern(term) for term in (requested_files or identity_terms(terms))]
    try:
        import psycopg2
        import psycopg2.extras

        with psycopg2.connect(db_url) as conn:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                cur.execute(
                    """
                    SELECT
                        chunk_id,
                        document_type,
                        content,
                        source_id,
                        source_sha256,
                        metadata,
                        metadata->>'title' AS title,
                        COALESCE(metadata->>'source_file', metadata->>'source_path') AS source_file,
                        metadata->>'section' AS section,
                        metadata->>'extraction_status' AS extraction_status,
                        embedding IS NULL AS embedding_missing
                    FROM knowledge.document_chunks
                    WHERE embedding IS NOT NULL
                      AND document_type = ANY(%s)
                      AND (%s OR COALESCE(metadata->>'source_file', metadata->>'source_path', '') ILIKE ANY(%s)
                           OR (%s AND COALESCE(metadata->>'title', '') ILIKE ANY(%s)))
                      AND (
                        metadata::text ILIKE ANY(%s)
                        OR content ILIKE ANY(%s)
                        OR source_id ILIKE ANY(%s)
                      )
                    ORDER BY COALESCE(metadata->>'source_file', metadata->>'source_path', ''), chunk_id
                    LIMIT 240
                    """,
                    (list(DATASET_EVIDENCE_DOC_TYPES), not bool(scope_patterns), scope_patterns, not bool(requested_files), scope_patterns, patterns, patterns, patterns),
                )
                rows = [dict(row) for row in cur.fetchall()]
    except Exception as exc:
        logger.warning("Dataset evidence lookup failed", error=str(exc))
        return []

    from services.orchestrator.dataset_verification import load_receipts, verify_document
    audit_receipts = load_receipts()
    grouped: dict[tuple[str, str, str], dict] = {}
    for row in rows:
        metadata = row.get("metadata") or {}
        text_audit = verify_document(row, audit_receipts)
        superseded = metadata.get('retrieval_status') == 'SUPERSEDED'
        title = row.get("title") or metadata.get("title") or row.get("source_id") or "Dataset evidence"
        source_file = row.get("source_file") or metadata.get("source_file") or metadata.get("source_path") or row.get("source_id") or "N/A"
        document_type = row.get("document_type") or metadata.get("document_type") or "dataset_profile"
        identity = source_identity(query, terms, source_file, title)
        if not identity['accepted']:
            continue
        key = (str(source_file), str(title), str(document_type))
        text_for_score = " ".join([
            str(title),
            str(source_file),
            str(row.get("source_id") or ""),
            str(row.get("content") or ""),
            json.dumps(metadata, ensure_ascii=False),
        ]).lower()
        score = sum(1 for term in terms if term.lower() in text_for_score)
        item = grouped.setdefault(
            key,
            {
                "dataset_id": str(row.get("source_id") or hashlib.sha256(str(source_file).encode("utf-8")).hexdigest()[:16]),
                "name": str(title),
                "source_file": str(source_file),
                "target_relation": "knowledge.document_chunks",
                "row_count": 0,
                "null_embedding": 0,
                "document_type": str(document_type),
                "evidence_type": f"{document_type}_embedding_chunk",
                "source_sha256": row.get("source_sha256") or metadata.get("source_sha256"),
                "sections": set(),
                "chunk_ids": [],
                "score": 0,
                "matched_terms": set(),
                "source_identity_matches": identity['matched'],
                "source_scope": identity['scope'],
                "row_count_scope": "MATCHED_CHUNKS_WITHIN_RETRIEVAL_LIMIT_240",
                "retrieval_limit": 240,
                "possibly_truncated": len(rows) == 240,
                "excerpt": "",
                "active_chunk_count": 0,
                "superseded_chunk_count": 0,
                "audit_mismatch_chunk_count": 0,
            },
        )
        item["row_count"] += 1
        item['superseded_chunk_count' if superseded else 'active_chunk_count'] += 1
        item['audit_mismatch_chunk_count'] += int(text_audit['status'] == 'AUDIT_SNAPSHOT_MISMATCH')
        item["null_embedding"] += 1 if row.get("embedding_missing") else 0
        item["matched_terms"].update(term.casefold() for term in terms if term.casefold() in text_for_score)
        item["score"] = len(item["matched_terms"])
        if row.get("section"):
            item["sections"].add(str(row.get("section")))
        if row.get("chunk_id") and len(item["chunk_ids"]) < 8:
            item["chunk_ids"].append(str(row.get("chunk_id")))
        if not item["excerpt"] and row.get("content") and not superseded and text_audit['status'] not in ('AUDIT_SNAPSHOT_MISMATCH', 'SOURCE_EXTRACTION_UNVERIFIED'):
            item["excerpt"] = " ".join(str(row.get("content")).split())[:320]
            item['excerpt_source_text_verification'] = text_audit

    results = []
    for item in grouped.values():
        normalized = dict(item)
        normalized["sections"] = sorted(item["sections"])[:8]
        normalized["matched_terms"] = sorted(item["matched_terms"])
        results.append(normalized)
    results.sort(key=source_rank)
    return results[:limit]


ACCIDENT_EVENT_STOPWORDS = {
    "accident",
    "event",
    "events",
    "case",
    "cases",
    "\uc0ac\uace0",
    "\uc0ac\uac74",
    "\ud574\uc0c1\uc870\ub09c",
    "\uc870\ub09c\uc0ac\uace0",
    "\ud574\uc591\uc0ac\uace0",
    "\uc120\ubc15\uc0ac\uace0",
    "\ucc3e\uc544",
    "\ucc3e\uc544\uc918",
    "\ubcf4\uc5ec\uc918",
    "\uc54c\ub824\uc918",
    "\ubaa9\ub85d",
    "\uac80\uc0c9",
    "\uc870\ud68c",
    "\uadfc\uac70",
    "\uc704\uce58",
    "\uc9c0\ub3c4",
    "\ucc3e\uc544\ubcfc\ub798",
    "\ubcf4\uc5ec",
    "\uc54c\ub824",
    "\uac80\uc0c9\ud574",
    "\uac80\uc0c9\ud574\uc918",
    "\uc870\ud68c\ud574",
    "\uc870\ud68c\ud574\uc918",
    "\uc0ac\ub840",
    "\uc774\ub825",
    "\ucd5c\uadfc",
}


def _strip_korean_particles(token: str) -> str:
    cleaned = token.strip("`'\".,;:!?[]{}()")
    endings = (
        "\uc73c\ub85c\ubd80\ud130",
        "\ub85c\ubd80\ud130",
        "\uc5d0\uc11c\ub294",
        "\uc5d0\uc11c",
        "\uc5d0\uac8c",
        "\uaed8",
        "\uc73c\ub85c",
        "\ucc98\ub7fc",
        "\uc774\ub77c\uba74",
        "\ub77c\uba74",
        "\uae4c\uc9c0",
        "\ubd80\ud130",
        "\ub9cc",
        "\uc640",
        "\uacfc",
        "\uc740",
        "\ub294",
        "\uc774",
        "\uac00",
        "\uc744",
        "\ub97c",
        "\uc758",
        "\uc5d0",
        "\ub3c4",
        "\ub85c",
    )
    for ending in endings:
        if cleaned.endswith(ending) and len(cleaned) > len(ending) + 1:
            return cleaned[: -len(ending)]
    return cleaned


def _accident_event_terms(query: str) -> list[str]:
    raw_tokens = re.findall(r"[0-9A-Za-z\uac00-\ud7a3_-]{2,}", query or "")
    terms: list[str] = []
    for token in raw_tokens:
        cleaned = _strip_korean_particles(token)
        cleaned = re.sub(r"(?:을|를|이|가|은|는|으로|로|에서|에게|께|의|과|와|도|만|부터|까지|처럼|라면|이면)$", "", cleaned)
        lowered = cleaned.lower()
        if lowered in ACCIDENT_EVENT_STOPWORDS or cleaned in ACCIDENT_EVENT_STOPWORDS:
            continue
        if re.fullmatch(r"\d{1,4}", cleaned):
            continue
        terms.append(cleaned)
    deduped: list[str] = []
    seen: set[str] = set()
    for term in terms:
        key = term.lower()
        if key not in seen:
            seen.add(key)
            deduped.append(term)
    return deduped[:8]


def _query_accident_events(query: str, limit: int = 120) -> dict:
    terms = _accident_event_terms(query)
    execution = {**_not_run_spatial_receipt(), 'scope': 'target_accident_query',
                 'source': 'serving.accident_events', 'operation': 'attribute_filtered_lookup',
                 'status': 'STARTED', 'tool_called': True, 'execution_attempted': True,
                 'target_sql_calls': 0}
    db_url = _dataset_evidence_db_url()
    if not db_url:
        execution['status'] = 'FAILED'
        return {"terms": terms, "total": None, "rows": [], "execution": execution, "error": "S101_DB_URL or POSTGIS_URL is not configured"}
    where_parts: list[str] = []
    params: list[str] = []
    for term in terms:
        pattern = f"%{term}%"
        where_parts.append(
            "(authority ILIKE %s OR sea_area ILIKE %s OR cause ILIKE %s OR accident_type ILIKE %s OR vessel_type ILIKE %s)"
        )
        params.extend([pattern, pattern, pattern, pattern, pattern])
    where_sql = " AND ".join(where_parts) if where_parts else "TRUE"
    try:
        import psycopg2
        import psycopg2.extras

        with psycopg2.connect(db_url, connect_timeout=3) as conn:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                cur.execute("SET LOCAL statement_timeout = '2500ms'")
                execution.update(execution_started=True, target_sql_calls=1)
                cur.execute(f"SELECT count(*) AS total FROM serving.accident_events WHERE {where_sql}", params)
                execution['sql_executed'] = True
                total = int((cur.fetchone() or {}).get("total") or 0)
                execution['target_sql_calls'] += 1
                cur.execute(
                    f"""
                    SELECT
                        event_id,
                        source_row_number,
                        occurred_at,
                        authority,
                        sea_area,
                        weather,
                        cause,
                        accident_type,
                        vessel_count,
                        people_count,
                        rescued,
                        injured,
                        dead,
                        missing,
                        vessel_type,
                        tonnage,
                        longitude,
                        latitude,
                        ST_AsGeoJSON(geom)::text AS geometry_geojson
                    FROM serving.accident_events
                    WHERE {where_sql}
                    ORDER BY occurred_at DESC, source_row_number ASC
                    LIMIT %s
                    """,
                    [*params, limit],
                )
                rows = [dict(row) for row in cur.fetchall()]
    except Exception as exc:
        logger.warning("Accident event lookup failed", error=str(exc))
        execution['status'] = 'FAILED'
        return {"terms": terms, "total": None, "rows": [], "execution": execution, "error": str(exc)}

    for row in rows:
        if isinstance(row.get("occurred_at"), datetime):
            row["occurred_at"] = row["occurred_at"].strftime("%Y-%m-%d %H:%M")
    execution['status'] = 'COMPLETED'
    return {"terms": terms, "total": total, "rows": rows, "execution": execution, "error": None}


def _query_accident_events_near_geometry(
    geometry_wkt: str,
    *,
    radius_m: float,
    limit: int = 120,
) -> dict:
    execution = {**_not_run_spatial_receipt(), 'source': 'serving.accident_events',
                 'operation': 'spatial_history_lookup', 'status': 'STARTED',
                 'tool_called': True, 'execution_attempted': True, 'target_sql_calls': 0}
    db_url = _dataset_evidence_db_url()
    if not db_url:
        execution['status'] = 'FAILED'
        return {"total": None, "rows": [], "execution": execution, "error": "S101_DB_URL or POSTGIS_URL is not configured"}
    try:
        import psycopg2
        import psycopg2.extras

        with psycopg2.connect(db_url, connect_timeout=3) as conn:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                cur.execute("SET LOCAL statement_timeout = '2500ms'")
                execution.update(execution_started=True, target_sql_calls=1)
                cur.execute(
                    """
                    WITH base AS (
                        SELECT ST_SetSRID(ST_GeomFromText(%s), 4326)::geography AS g
                    )
                    SELECT count(*) AS total
                    FROM serving.accident_events AS a, base
                    WHERE ST_DWithin(a.geom::geography, base.g, %s)
                    """,
                    (geometry_wkt, radius_m),
                )
                execution['sql_executed'] = True
                total = int((cur.fetchone() or {}).get("total") or 0)
                execution['target_sql_calls'] += 1
                cur.execute(
                    """
                    WITH base AS (
                        SELECT ST_SetSRID(ST_GeomFromText(%s), 4326)::geography AS g
                    )
                    SELECT
                        a.event_id,
                        a.source_row_number,
                        a.occurred_at,
                        a.authority,
                        a.sea_area,
                        a.weather,
                        a.cause,
                        a.accident_type,
                        a.vessel_count,
                        a.people_count,
                        a.rescued,
                        a.injured,
                        a.dead,
                        a.missing,
                        a.vessel_type,
                        a.tonnage,
                        a.longitude,
                        a.latitude,
                        ST_Distance(a.geom::geography, base.g) AS distance_m,
                        ST_AsGeoJSON(a.geom)::text AS geometry_geojson
                    FROM serving.accident_events AS a, base
                    WHERE ST_DWithin(a.geom::geography, base.g, %s)
                    ORDER BY ST_Distance(a.geom::geography, base.g), a.occurred_at DESC NULLS LAST
                    LIMIT %s
                    """,
                    (geometry_wkt, radius_m, limit),
                )
                rows = [dict(row) for row in cur.fetchall()]
    except Exception as exc:
        logger.warning("Accident spatial history lookup failed", error=str(exc), radius_m=radius_m)
        execution['status'] = 'FAILED'
        return {"total": None, "rows": [], "execution": execution, "error": str(exc)}

    for row in rows:
        if isinstance(row.get("occurred_at"), datetime):
            row["occurred_at"] = row["occurred_at"].strftime("%Y-%m-%d %H:%M")
        if row.get("distance_m") is not None:
            row["distance_m"] = round(float(row["distance_m"]), 2)
    execution['status'] = 'COMPLETED'
    return {"total": total, "rows": rows, "execution": execution, "error": None}


async def fast_accident_spatial_history_lookup_node(state: OrchestratorState) -> OrchestratorState:
    """Answer nearby accident history from serving.accident_events using a resolved place geometry."""
    import asyncio
    from services.orchestrator.place_router import resolve_payload

    original_query = state.get("query") or ""
    query = state.get("normalized_query") or original_query
    anchor_query = _accident_spatial_anchor_query(query, state)
    task_id = str(state.get("task_id") or "local")
    generated_at = datetime.utcnow().isoformat() + "Z"
    radius_m = _requested_distance_m(state, query)
    location_payload = await asyncio.to_thread(resolve_payload, anchor_query, _spatial_context_dict(state))
    if not isinstance(location_payload, dict) or location_payload.get("status") != "RESOLVED":
        payload = location_payload if isinstance(location_payload, dict) else {
            "status": "NEEDS_CLARIFICATION",
            "error_code": "LOCATION_UNCONFIRMED",
            "summary": "지명을 찾지 못했습니다. 정확한 지명이나 경도·위도를 알려 주세요.",
            "location_candidates": [],
        }
        return _place_lookup_update(state, payload, "accident_spatial_history_lookup")
    geometry_wkt = location_payload.get("geometry")
    location_text = location_payload.get("location_text") or anchor_query
    crs = location_payload.get("crs") or "EPSG:4326"
    resolution = location_payload.get("location_resolution") or {}

    route_plan = {
        "task_id": f"TASK-ACCIDENT-SPATIAL-{task_id[:3].upper()}",
        "status": "DRAFT",
        "intent": "ACCIDENT_ANALYSIS",
        "context": "accident_risk",
        "analysis_type": "accident_spatial_history_lookup",
        "derived_concept": "accident_event",
        "primary_agent": "Accident/Risk Agent",
        "secondary_agents": ["Spatial Analysis Agent"],
        "slots": {
            "location_text": location_text,
            "reference_geometry": geometry_wkt,
            "crs": crs,
            "distance_m": radius_m,
            "spatial_relation": "nearby",
            "target_term": "accident_history",
            "derived_concept": "accident_event",
            "analysis_type": "accident_spatial_history_lookup",
        },
        "tools": ["accident.spatial_history_lookup"],
        "data": ["serving.accident_events"],
        "outputs": ["AccidentEventGeoJSON", "EvidenceBundle", "Summary"],
        "clarification_required": False,
        "confidence": None,
        "execution_ready": False,
        "route_plan_status": "DRAFT",
    }
    qec_model = QueryExecutionContext(
        request_id=task_id,
        task_id=task_id,
        revision=state.get("execution_revision") or 1,
        original_query=original_query or query,
        normalized_query=state.get("normalized_query"),
        route_plan=route_plan,
        slots=ExecutionSlots.from_payload(route_plan["slots"]),
        spatial={"spatial_context": {"base_location": location_text, "geometry": geometry_wkt, "crs": crs, "buffer_distance": radius_m}},
        blockers=[],
        warnings=[],
        provenance={"location_resolution": resolution, "anchor_query": anchor_query},
    )
    qec_model = validate_execution_context(qec_model)
    project_execution_decision(qec_model, route_plan)
    qec = qec_model.model_dump(mode="json")
    if not is_execution_authorized(qec_model):
        return execution_gate_failure(state, qec_model)

    result = _query_accident_events_near_geometry(geometry_wkt, radius_m=radius_m)
    rows = result.get("rows") or []
    total = None if result.get('error') else int(result.get("total") or 0)
    found = bool(rows)
    quality_metrics = _quality_metrics_from_state(state, fast_path="accident_spatial_history_lookup", exact=found)
    features = []
    for row in rows:
        geometry = json.loads(row.get("geometry_geojson") or "{}")
        properties = {key: value for key, value in row.items() if key != "geometry_geojson"}
        properties.update({
            "layer_role": "accident_event",
            "label": f"{row.get('authority') or ''} {row.get('cause') or ''} {row.get('accident_type') or ''}".strip(),
            "source_ref": "serving.accident_events",
            "distance_m": row.get("distance_m"),
        })
        features.append({"type": "Feature", "id": row.get("event_id"), "geometry": geometry, "properties": properties})
    collection = {"type": "FeatureCollection", "features": features}
    type_counts: dict[str, int] = {}
    cause_counts: dict[str, int] = {}
    for row in rows:
        type_counts[str(row.get("accident_type") or "\ubbf8\uc0c1")] = type_counts.get(str(row.get("accident_type") or "\ubbf8\uc0c1"), 0) + 1
        cause_counts[str(row.get("cause") or "\ubbf8\uc0c1")] = cause_counts.get(str(row.get("cause") or "\ubbf8\uc0c1"), 0) + 1
    top_types = ", ".join(f"{name} {count}\uac74" for name, count in sorted(type_counts.items(), key=lambda item: item[1], reverse=True)[:4])
    top_causes = ", ".join(f"{name} {count}\uac74" for name, count in sorted(cause_counts.items(), key=lambda item: item[1], reverse=True)[:4])
    if result.get("error"):
        answer = f"{location_text} 부근 사고 이력 조회를 완료하지 못했습니다. 결과 건수와 사고 유무는 확인되지 않았습니다."
    elif found:
        nearest = rows[0]
        answer = (
            f"{location_text} 기준 반경 {radius_m:g}m 이내 해상조난사고 이력 {total}건을 "
            f"`serving.accident_events`에서 확인했습니다. 지도에는 거리순 {len(rows)}건을 표시했습니다. "
            f"표시 목록 기준 상위 4개 사고유형은 {top_types or '집계 없음'}, 상위 4개 발생원인은 {top_causes or '집계 없음'}입니다. "
            f"가장 가까운 사고는 약 {nearest.get('distance_m')}m 거리의 {nearest.get('occurred_at')} "
            f"{nearest.get('authority')} 관할, {nearest.get('cause')} 원인, {nearest.get('accident_type')} 유형입니다. "
            "거리 기준점은 place registry/gazetteer에서 확정한 기준점이며, 별도 거리 표현이 없으면 기본 반경 10,000m를 사용합니다."
        )
    else:
        answer = (
            f"{location_text} 기준 반경 {radius_m:g}m 이내에서는 `serving.accident_events`에 적재된 "
            "해상조난사고 이력을 찾지 못했습니다. 별도 거리 표현이 없어서 기본 반경 10,000m를 사용했습니다."
        )
    citations = [{
        "document_id": "dataset:coastguard_accident_events_2025",
        "source": "해양경찰청 해상조난사고 상세데이터",
        "source_id": "serving.accident_events",
        "section": "spatial accident history rows",
        "document_type": "accident_data",
        "chunk_id": "serving.accident_events",
        "similarity": 1.0 if found else 0.0,
        "summary_ko": f"{location_text} 기준 반경 {radius_m:g}m 이내 사고 이력 {total}건",
        "detail_label": "상세정보",
        "detail_text": "사고 좌표와 기준점 거리, 관할해경서, 발생해역, 발생원인, 발생유형은 serving.accident_events에서 직접 조회했습니다.",
        "provenance": {"method": "structured_accident_spatial_history_lookup", "retrieved_at": generated_at, "radius_m": radius_m, "location_resolution": resolution, "anchor_query": anchor_query},
    }]
    if result.get('error'):
        citations = []
    final_dict = {
        "task_id": task_id,
        "trace_id": f"tr-{task_id}",
        "agent_name": "Accident/Risk Agent",
        "agent_version": "2.5.0-accident-spatial-history-fast-path",
        "status": AgentStatus.COMPLETED if not result.get("error") else AgentStatus.BLOCKED,
        "error_code": 'ACCIDENT_SOURCE_UNAVAILABLE' if result.get('error') else None,
        "summary": answer,
        "answer_text": answer,
        "structured_result": {
            "analysis_type": "accident_spatial_history_lookup",
            "search_execution": _accident_execution_receipt(result, spatial=True),
            "total_count": total,
            "returned_count": None if result.get('error') else len(rows),
            "location_text": location_text,
            "radius_m": radius_m,
            "location_resolution": resolution,
            "anchor_query": anchor_query,
            "events": [{key: value for key, value in row.items() if key != "geometry_geojson"} for row in rows],
            "geojson": collection,
            "quality_metrics": quality_metrics,
            "performance_profile": {"path": "fast_accident_spatial_history_lookup", "db_statement_timeout_ms": 2500},
        },
        "features": collection,
        "map_layers": [{
            "layer_id": f"accident-spatial-history:{task_id}",
            "title": f"{location_text} 부근 사고 이력",
            "source_type": "geojson",
            "geometry_type": "POINT",
            "inline_geojson": collection,
            "feature_count": len(features),
            "style": {"circleColor": "#dc2626", "circleRadius": 6, "circleOpacity": 0.76},
            "metadata": {"layer_role": "accident_event", "total_count": total, "source_ref": "serving.accident_events", "radius_m": radius_m},
        }],
        "evidence_bundle": {
            "rag_evidence": [],
            "kg_provenance": [{"source_ref": "data/place_geometry_registry.yaml", "concept": "place_anchor", "location_resolution": resolution}],
            "regulatory_evidence": [],
            "spatial_feature_evidence": [],
            "spatial_layer_evidence": citations,
            "accident_relation_evidence": citations,
        },
        "orchestrator_v2": {
            "route_plan": route_plan,
            "query_execution_context": qec,
            "embedding_independent": True,
            "fast_path": "accident_spatial_history_lookup",
            "quality_metrics": quality_metrics,
        },
        "contract_version": "geollm.execution.v1",
        "request_id": task_id,
    }
    _attach_candidate_trace(state, final_dict)
    _record_query_quality_issues(state, final_dict)
    status = AgentStatus.COMPLETED if not result.get("error") else AgentStatus.BLOCKED
    return {
        "final_dict": final_dict,
        "task_plan": route_plan,
        "query_execution_context": qec,
        "candidate_trace": state.get("candidate_trace"),
        "status": status,
        "state_history": log_transition(AgentStatus.INTENT_PARSED, status, actor="FastAccidentSpatialHistoryLookup"),
    }


@validated_lookup("accident_event_lookup", slot_builder=lambda state: {"filters": {"terms": _accident_event_terms(state.get("query") or "")}},
                  delegate_if=lambda state: '앞바다' in str(state.get('query') or state.get('normalized_query') or ''))
async def fast_accident_event_lookup_node(state: OrchestratorState) -> OrchestratorState:
    """Answer row-level accident event lookup from serving.accident_events."""
    import asyncio
    query = state.get("query") or state.get("normalized_query") or ""
    if '앞바다' in query:
        # A geographic relation is not an ILIKE requirement on every row. Do
        # not silently drop it, invent an AOI, or report lexical zero as spatial absence.
        anchor_text, remaining_query = query.split('앞바다', 1)
        payload = {'status': 'NEEDS_CLARIFICATION', 'error_code': 'ACCIDENT_REFERENCE_GEOMETRY_REQUIRED',
                   'location_text': anchor_text.strip() or None, 'location_candidates': [],
                   'summary': "'앞바다'는 공간 범위 조건입니다. 검색할 해역을 지도 영역 또는 기준점과 반경으로 지정해 주세요. 사고 유형 조건도 함께 유지하겠습니다. 공간 범위를 확정하지 않아 사고 검색은 실행하지 않았습니다.",
                   'query_interpretation': {'location_text': anchor_text.strip() or None,
                                            'accident_filter_terms': _accident_event_terms(remaining_query),
                                            'spatial_relation': 'offshore', 'execution_authorized': False}}
        return _place_lookup_update(state, payload, 'accident_spatial_history_lookup')
    if not _accident_event_terms(query):
        question = "조회할 사고의 해역·관할 또는 사고 유형과 기간을 알려주세요. '최근'만으로 임의 기간을 적용하지 않습니다."
        plan = {"intent": "ACCIDENT_ANALYSIS", "analysis_type": "accident_event_lookup", "status": "NEEDS_CLARIFICATION",
                "slots": {"target_terms": [], "unresolved_slots": ["accident_filters"]}, "tools": ["accident.event_lookup"],
                "execution_ready": False, "clarification_required": True}
        context = {"readiness": "NEEDS_CLARIFICATION", "blockers": ["ACCIDENT_FILTERS_REQUIRED"], "data_bindings": [],
                   "tool_bindings": [{"tool_id": "accident.event_lookup", "status": "NOT_RUN"}]}
        final = {"task_id": state['task_id'], "status": "NEEDS_CLARIFICATION", "error_code": "ACCIDENT_FILTERS_REQUIRED",
                 "answer_text": question, "summary": question, "clarification_questions": [question],
                 "structured_result": {"analysis_type": "accident_event_lookup", "count": None,
                                       "search_execution": _not_run_spatial_receipt('ACCIDENT_FILTERS_REQUIRED')},
                 "orchestrator_v2": {"route_plan": plan, "query_execution_context": context}}
        _attach_candidate_trace(state, final)
        return {"final_dict": final, "status": AgentStatus.NEEDS_CLARIFICATION, "task_plan": plan,
                "query_execution_context": context,
                "state_history": log_transition(AgentStatus.INTENT_PARSED, AgentStatus.NEEDS_CLARIFICATION, actor="AccidentFilters")}
    task_id = str(state.get("task_id") or "local")
    generated_at = datetime.utcnow().isoformat() + "Z"
    result = await asyncio.to_thread(_query_accident_events, query)
    rows = result.get("rows") or []
    total = None if result.get('error') else int(result.get("total") or 0)
    found = bool(rows)
    quality_metrics = _quality_metrics_from_state(state, fast_path="accident_event_structured_lookup", exact=found)

    features = []
    for row in rows:
        geometry = json.loads(row.get("geometry_geojson") or "{}")
        properties = {key: value for key, value in row.items() if key != "geometry_geojson"}
        properties.update({
            "layer_role": "accident_event",
            "label": f"{row.get('authority') or ''} {row.get('cause') or ''} {row.get('accident_type') or ''}".strip(),
            "source_ref": "serving.accident_events",
        })
        features.append({"type": "Feature", "id": row.get("event_id"), "geometry": geometry, "properties": properties})
    collection = {"type": "FeatureCollection", "features": features}

    by_type: dict[str, int] = {}
    by_sea_area: dict[str, int] = {}
    people_total = 0
    rescued_total = 0
    casualties_total = 0
    for row in rows:
        by_type[str(row.get("accident_type") or "\ubbf8\uc0c1")] = by_type.get(str(row.get("accident_type") or "\ubbf8\uc0c1"), 0) + 1
        by_sea_area[str(row.get("sea_area") or "\ubbf8\uc0c1")] = by_sea_area.get(str(row.get("sea_area") or "\ubbf8\uc0c1"), 0) + 1
        people_total += int(row.get("people_count") or 0)
        rescued_total += int(row.get("rescued") or 0)
        casualties_total += int(row.get("injured") or 0) + int(row.get("dead") or 0) + int(row.get("missing") or 0)

    top_types = ", ".join(f"{name} {count}\uac74" for name, count in sorted(by_type.items(), key=lambda item: item[1], reverse=True)[:4])
    top_areas = ", ".join(f"{name} {count}\uac74" for name, count in sorted(by_sea_area.items(), key=lambda item: item[1], reverse=True)[:4])
    terms_text = ", ".join(result.get("terms") or []) or query
    if found:
        sample = rows[0]
        answer = (
            f"`serving.accident_events`에서 `{terms_text}` 조건의 해상조난사고 {total}건을 찾았습니다. "
            f"지도에는 최근순 {len(rows)}건을 사고 이벤트 포인트로 표시했습니다. "
            f"조회된 표시 목록 기준 상위 4개 사고유형은 {top_types or '집계 없음'}, 상위 4개 발생해역은 {top_areas or '집계 없음'}입니다. "
            f"표시 목록의 발생인원 합계는 {people_total}명, 구조 {rescued_total}명, 부상/사망/실종 합계 {casualties_total}명입니다. "
            f"가장 최근 사례는 {sample.get('occurred_at')} {sample.get('authority')} 관할, {sample.get('sea_area')}, "
            f"{sample.get('cause')} 원인, {sample.get('accident_type')} 유형입니다. "
            "제한 사항: 이 경로는 해양경찰청 2025 해상조난사고 상세데이터의 구조화 row를 기준으로 하며, 사고 원인과 전자해도 객체 간 인과관계는 추정하지 않습니다."
        )
    else:
        answer = (
            f"`serving.accident_events`에서 `{terms_text}` 조건과 일치하는 해상조난사고 row를 찾지 못했습니다. "
            "철자, 관할해경서, 발생원인, 발생유형 중 하나를 더 구체화하면 구조화 사고 테이블에서 다시 조회할 수 있습니다."
        )
    if result.get('error'):
        answer = '사고 원천 조회를 완료하지 못했습니다. 결과 건수와 사고 유무는 확인되지 않았습니다.'

    citations = [{
        "document_id": "dataset:coastguard_accident_events_2025",
        "source": "해양경찰청 해상조난사고 상세데이터",
        "source_id": "serving.accident_events",
        "source_file": "Dataset/해양경찰청_해상조난사고 상세데이터 현황_20251231 (1).csv",
        "section": "structured accident rows",
        "document_type": "accident_data",
        "chunk_id": "serving.accident_events",
        "similarity": 1.0 if found else 0.0,
        "summary_ko": f"조건 `{terms_text}`에 대한 구조화 사고 row {total}건",
        "detail_label": "상세정보",
        "detail_text": "관할해경서, 발생해역, 발생원인, 발생유형, 선종, 인원 및 좌표는 serving.accident_events에서 직접 조회했습니다.",
        "provenance": {"method": "structured_accident_event_lookup", "retrieved_at": generated_at, "terms": result.get("terms") or []},
    }]
    if result.get('error'):
        citations = []
    route_plan = {
        "task_id": f"TASK-ACCIDENT-EVENT-{task_id[:3].upper()}",
        "status": "PLAN_READY" if not result.get("error") else "BLOCKED_DATA",
        "intent": "ACCIDENT_ANALYSIS",
        "context": "accident_risk",
        "analysis_type": "accident_event_lookup",
        "derived_concept": "accident_event",
        "primary_agent": "Accident/Risk Agent",
        "secondary_agents": [],
        "slots": {"target_terms": result.get("terms") or [], "analysis_type": "accident_event_lookup"},
        "tools": ["accident.event_lookup"],
        "data": ["serving.accident_events"],
        "outputs": ["AccidentEventGeoJSON", "EvidenceBundle", "Summary"],
        "clarification_required": False,
        "confidence": 1.0 if found else 0.72,
        "execution_ready": False,
        "route_plan_status": "PLAN_READY" if not result.get("error") else "BLOCKED_DATA",
    }
    qec = {
        "readiness": "READY" if not result.get("error") else "BLOCKED_DATA",
        "blockers": [result["error"]] if result.get("error") else [],
        "warnings": [
            "사고 row 위치와 전자해도 객체의 공간 관계 또는 인과관계는 이 조회만으로 단정하지 않습니다.",
            "표시 목록 집계는 응답 제한으로 반환된 최근순 row 기준이며, 전체 건수는 total_count를 사용하십시오.",
        ],
        "data_bindings": [{"dataset_id": "accident_events_coastguard_2025", "relation": "serving.accident_events", "geometry_column": "geom"}],
        "tool_bindings": [{"tool_id": "accident.event_lookup", "operation": "structured_accident_event_lookup"}],
    }
    final_dict = {
        "task_id": task_id,
        "trace_id": f"tr-{task_id}",
        "agent_name": "Accident/Risk Agent",
        "agent_version": "2.4.0-accident-event-fast-path",
        "status": AgentStatus.COMPLETED if not result.get("error") else AgentStatus.BLOCKED,
        "error_code": 'ACCIDENT_SOURCE_UNAVAILABLE' if result.get('error') else None,
        "summary": answer,
        "answer_text": answer,
        "structured_result": {
            "analysis_type": "accident_event_lookup",
            "search_execution": _accident_execution_receipt(result),
            "total_count": total,
            "returned_count": None if result.get('error') else len(rows),
            "terms": result.get("terms") or [],
            "events": [{key: value for key, value in row.items() if key != "geometry_geojson"} for row in rows],
            "geojson": collection,
            "quality_metrics": quality_metrics,
            "web_rag_usage": {
                "web_used": False,
                "rag_used": False,
                "llm_used": False,
                "execution_path": "accident_event_structured_fast_path",
                "local_authoritative_registry_checked": True,
                "embedding_independent": True,
            },
        },
        "features": collection,
        "map_layers": [{
            "layer_id": f"accident-events:{task_id}",
            "title": "해상조난사고 이벤트",
            "source_type": "geojson",
            "geometry_type": "POINT",
            "inline_geojson": collection,
            "feature_count": len(features),
            "style": {"circleColor": "#d9480f", "circleRadius": 6, "circleOpacity": 0.78},
            "metadata": {"layer_role": "accident_event", "total_count": total, "source_ref": "serving.accident_events"},
        }],
        "evidence_bundle": {
            "rag_evidence": [],
            "kg_provenance": [{"source_ref": "data/accident_dictionary.yaml", "concept": "accident_event", "terms": result.get("terms") or []}],
            "regulatory_evidence": [],
            "spatial_feature_evidence": [],
            "spatial_layer_evidence": citations,
            "accident_relation_evidence": citations,
        },
        "orchestrator_v2": {
            "route_plan": route_plan,
            "query_execution_context": qec,
            "embedding_independent": True,
            "fast_path": "accident_event_structured_lookup",
            "quality_metrics": quality_metrics,
        },
        "contract_version": "geollm.execution.v1",
        "request_id": task_id,
    }
    _attach_candidate_trace(state, final_dict)
    _record_query_quality_issues(state, final_dict)
    status = AgentStatus.COMPLETED if not result.get("error") else AgentStatus.BLOCKED
    return {
        "final_dict": final_dict,
        "task_plan": route_plan,
        "query_execution_context": qec,
        "candidate_trace": state.get("candidate_trace"),
        "status": status,
        "state_history": log_transition(AgentStatus.INTENT_PARSED, status, actor="FastAccidentEventLookup"),
    }


@validated_lookup("dataset_evidence_lookup")
async def fast_dataset_evidence_answer_node(state: OrchestratorState) -> OrchestratorState:
    """Answer Dataset provenance questions from live knowledge.document_chunks."""
    import asyncio
    query = state.get("query") or state.get("normalized_query") or ""
    task_id = str(state.get("task_id") or "local")
    generated_at = datetime.utcnow().isoformat() + "Z"
    sources = await asyncio.to_thread(_query_dataset_evidence_sources, query)
    citations = []
    documents = []
    for item in sources:
        doc = {
            "document_id": f"dataset_provenance:{item['dataset_id']}",
            "title": item["name"],
            "version": "live_knowledge_document_chunks",
            "section": ", ".join(item.get("sections") or []) or item.get("document_type") or "dataset_evidence",
            "page": "N/A",
            "source": "knowledge.document_chunks",
            "source_file": item["source_file"],
            "excerpt_reference": (
                f"{item['dataset_id']} -> {item['target_relation']}: "
                f"{item['row_count']} embedded chunks; excerpt={item.get('excerpt') or 'N/A'}"
            ),
            "retrieved_at": generated_at,
            "relevance_score": item.get("score") or 1.0,
        }
        citation = {
            "document_id": doc["document_id"],
            "source": doc["title"],
            "source_id": item["dataset_id"],
            "source_file": item["source_file"],
            "section": doc["section"],
            "document_type": item.get("document_type") or "dataset_profile",
            "chunk_id": ", ".join(item.get("chunk_ids") or []) or doc["document_id"],
            "similarity": item.get("score") or 1.0,
            "summary_ko": f"{item['name']} / {item['source_file']}: {item['row_count']}개 embedded chunk",
            "detail_label": "상세정보",
            "detail_text": item.get("excerpt") or doc["excerpt_reference"],
            "provenance": {
                "method": "live_document_chunks_dataset_evidence_lookup",
                "target_relation": item["target_relation"],
                "row_count": item["row_count"],
                "null_embedding": item.get("null_embedding", 0),
                "evidence_type": item["evidence_type"],
                "query": query,
            },
        }
        documents.append(doc)
        citations.append(citation)
    found = bool(sources)
    quality_metrics = _quality_metrics_from_state(
        state,
        fast_path="dataset_evidence_live_document_chunks",
        exact=found,
        blocked_no_evidence=not found,
    )
    target_terms = _dataset_evidence_terms(query)
    target_term = ", ".join(target_terms[:4]) if target_terms else "dataset"
    derived_concept = "dataset_embedding_provenance"
    total_chunks = sum(int(item.get("row_count") or 0) for item in sources)
    total_null_embeddings = sum(int(item.get("null_embedding") or 0) for item in sources)
    type_counts: dict[str, int] = {}
    for item in sources:
        document_type = str(item.get("document_type") or "dataset_profile")
        type_counts[document_type] = type_counts.get(document_type, 0) + int(item.get("row_count") or 0)
    type_summary = ", ".join(f"{name} {count}건" for name, count in sorted(type_counts.items()))
    source_summary = "; ".join(
        f"{item.get('source_file')} ({item.get('document_type')}, {item.get('row_count')} chunks)"
        for item in sources[:6]
    )
    if found:
        answer = (
            f"live `knowledge.document_chunks`에서 질의와 맞는 Dataset 근거 {len(sources)}개 source, "
            f"검색 조건에 맞는 임베딩 보유 청크 {total_chunks}개를 찾았습니다. "
            f"문서 유형별로는 {type_summary or '분류 정보 없음'}입니다. "
            f"주요 원천은 {source_summary}입니다. "
            "임베딩이 있는 후보를 최대 240개까지 검색한 결과입니다. 원천 전체 청크 수·미임베딩 수·공간 적재 완료를 뜻하지 않습니다. "
            "파일별 처리 이력과 조회된 근거를 함께 확인해야 합니다."
        )
    else:
        answer = (
            "live `knowledge.document_chunks`에서 이 질의와 직접 매칭되는 Dataset 임베딩 근거를 찾지 못했습니다. "
            "근거 없는 적재 여부나 chunk 수를 생성하지 않습니다. 파일명, 기관명, 데이터셋명 중 하나를 더 구체적으로 넣으면 다시 조회할 수 있습니다."
        )
    route_plan = {
        "task_id": f"TASK-DATASET-EVIDENCE-{task_id[:3].upper()}",
        "status": "PLAN_READY",
        "intent": "DATA_DISCOVERY",
        "context": "dataset_provenance",
        "analysis_type": "dataset_evidence_lookup",
        "derived_concept": derived_concept,
        "primary_agent": "Data Discovery Agent",
        "secondary_agents": [],
        "slots": {
            "target_term": target_term,
            "analysis_type": "dataset_evidence_lookup",
            "requested_sources": [item["dataset_id"] for item in sources],
        },
        "tools": ["dataset.ingestion_report_lookup", "rag.dataset_profile_retrieve"],
        "data": [item["target_relation"] for item in sources],
        "outputs": ["DatasetEvidenceOutput", "EvidenceBundle", "Summary"],
        "clarification_required": False,
        "confidence": 1.0,
        "execution_ready": False,
        "route_plan_status": "PLAN_READY",
    }
    final_dict = {
        "task_id": task_id,
        "trace_id": f"tr-{task_id}",
        "agent_name": "Data Discovery Agent",
        "agent_version": "2.3.0-dataset-evidence-fast-path",
        "status": AgentStatus.COMPLETED,
        "summary": answer,
        "answer_text": answer,
        "structured_result": {
            "retrieved_count": len(documents),
            "documents": documents,
            "citations": citations,
            "sources": sources,
            "no_evidence": False,
            "evidence_candidate_summary": {
                "rag_evidence": len(citations),
                "dataset_embedding_coverage_candidate": len(citations),
            },
            "quality_metrics": quality_metrics,
            "web_rag_usage": {
                "web_used": False,
                "rag_used": True,
                "llm_used": False,
                "execution_path": "dataset_evidence_fast_path",
                "local_authoritative_registry_checked": False,
                "dataset_ingestion_report_checked": False,
            },
        },
        "evidence_bundle": {
            "rag_evidence": citations,
            "kg_provenance": [],
            "regulatory_evidence": [],
            "spatial_feature_evidence": [],
            "spatial_layer_evidence": citations,
            "accident_relation_evidence": [],
        },
        "orchestrator_v2": {
            "route_plan": route_plan,
            "query_execution_context": {
                "readiness": "READY",
                "blockers": [],
                "warnings": [],
                "data_bindings": [
                    {
                        "dataset_id": item["dataset_id"],
                        "relation": item["target_relation"],
                        "source_file": item["source_file"],
                    }
                    for item in sources
                ],
                "tool_bindings": [
                    {"tool_id": "dataset.ingestion_report_lookup", "operation": "exact_dataset_provenance_lookup"},
                    {"tool_id": "rag.dataset_profile_retrieve", "operation": "dataset_embedding_candidate_lookup"},
                ],
            },
            "embedding_independent": False,
            "fast_path": "dataset_evidence_live_document_chunks",
            "quality_metrics": quality_metrics,
        },
        "contract_version": "geollm.execution.v1",
        "request_id": task_id,
    }
    status = AgentStatus.PARTIAL if found else AgentStatus.BLOCKED
    limitation = "관련 문서 청크 조회 결과입니다. raw·표준화·공간 serving 단계의 적재 완료 및 전체 원천 coverage는 아직 검증하지 않았습니다."
    final_dict.update(status=status.value, answer_text=answer + "\n" + limitation, summary=answer + "\n" + limitation)
    final_dict['structured_result'].update(status=status.value, no_evidence=not found, limitations=[limitation])
    route_plan.update(status=status.value, tools=['rag.dataset_profile_retrieve'])
    context = final_dict['orchestrator_v2']['query_execution_context']
    context['tool_bindings'] = [{'tool_id': 'rag.dataset_profile_retrieve', 'operation': 'document_chunk_source_counts', 'status': 'EXECUTED'}]
    context['warnings'] = [limitation]
    _attach_candidate_trace(state, final_dict)
    _record_query_quality_issues(state, final_dict)
    return {
        "final_dict": final_dict,
        "task_plan": route_plan,
        "query_execution_context": context,
        "candidate_trace": state.get("candidate_trace"),
        "status": status,
        "state_history": log_transition(AgentStatus.INTENT_PARSED, status, actor="FastDatasetEvidenceAnswer"),
    }

async def fast_pipeline_diagnostic_node(state: OrchestratorState) -> OrchestratorState:
    import asyncio
    from services.orchestrator.pipeline_diagnostics import diagnostic_response
    final = await asyncio.to_thread(diagnostic_response, state)
    _attach_candidate_trace(state, final)
    status = AgentStatus(final['status'])
    return {'final_dict': final, 'status': status, 'task_plan': final['orchestrator_v2']['route_plan'],
            'query_execution_context': final['orchestrator_v2']['query_execution_context'],
            'state_history': log_transition(AgentStatus.INTENT_PARSED, status, actor='PipelineDiagnostics')}


async def fast_definition_answer_node(state: OrchestratorState) -> OrchestratorState:
    payload = build_definition_response(state)
    if payload is None:
        return await fast_document_answer_node(state)
    final_dict = payload["final_dict"]
    _attach_candidate_trace(state, final_dict)
    return {
        **payload,
        "candidate_trace": state.get("candidate_trace"),
        "status": AgentStatus.COMPLETED,
        "state_history": log_transition(
            AgentStatus.INTENT_PARSED,
            AgentStatus.COMPLETED,
            actor="VerifiedDefinitionRegistry",
        ),
    }


async def fast_external_data_requirement_node(state: OrchestratorState) -> OrchestratorState:
    """Return an immediate external-data requirement when no official source is bound."""
    query = state.get("normalized_query") or state.get("query", "")
    domain = _external_domain_for_query(query) or "external_time_series"
    requirement = _external_requirement_payload(query, domain)
    agent_name = "Time-Series Forecast Agent" if domain == "khoa_tide_prediction" else "Data Discovery Agent"
    target_data = "tidal_current_surface" if domain == "khoa_tide_prediction" else "marine_weather"
    route_plan = {
        "task_id": f"TASK-EXT-DATA-{state['task_id'][:3].upper()}",
        "status": "BLOCKED_DATA",
        "intent": "DATA_DISCOVERY",
        "context": "official_external_data",
        "analysis_type": "observed_time_series_forecast",
        "derived_concept": domain,
        "primary_agent": agent_name,
        "secondary_agents": [],
        "slots": {"target_term": domain, "analysis_type": "observed_time_series_forecast"},
        "tools": ["timeseries.forecast"],
        "data": [target_data],
        "outputs": ["ExternalDataRequirement", "Summary"],
        "clarification_required": False,
        "confidence": 1.0,
        "execution_ready": False,
        "route_plan_status": "BLOCKED_DATA",
    }
    qec = {
        "readiness": "BLOCKED_DATA",
        "blockers": requirement["blockers"],
        "warnings": [],
        "data_bindings": [],
        "tool_bindings": [{"tool_id": "timeseries.forecast", "operation": "forecast", "query_template_id": "observed_time_series_forecast", "schema_version": "2.0"}],
    }
    answer = (
        f"현재 로컬 데이터와 RAG만으로는 해당 시계열/예측 값을 확정할 수 없습니다. "
        f"{requirement['domain']} 공식 외부 데이터 연동이 필요하며, 웹 검색이나 임의 날짜 생성은 수행하지 않았습니다."
    )
    final_dict = {
        "task_id": state["task_id"],
        "trace_id": f"tr-{state['task_id']}",
        "agent_name": agent_name,
        "agent_version": "2.2.0-external-data-fast-path",
        "status": "BLOCKED",
        "error_code": "BLOCKED_DATA",
        "summary": answer,
        "answer_text": answer,
        "external_data_requirement": requirement,
        "structured_result": {
            "requires_external_api": True,
            "api_params": {"domain": requirement["domain"], "recommended_sources": requirement["recommended_sources"]},
            "external_data_requirement": requirement,
            "status": "BLOCKED_DATA",
        },
        "orchestrator_v2": {
            "route_plan": route_plan,
            "query_execution_context": qec,
            "embedding_independent": True,
            "fast_path": "external_data_requirement",
        },
        "evidence_bundle": {"rag_evidence": [], "kg_provenance": [], "regulatory_evidence": [], "spatial_feature_evidence": [], "spatial_layer_evidence": [], "accident_relation_evidence": []},
        "contract_version": "geollm.execution.v1",
        "request_id": state.get("task_id"),
    }
    _attach_candidate_trace(state, final_dict)
    _record_query_quality_issues(state, final_dict)
    return {
        "final_dict": final_dict,
        "task_plan": route_plan,
        "query_execution_context": qec,
        "candidate_trace": state.get("candidate_trace"),
        "data_discovery_result": {
            "requires_external_api": True,
            "api_params": {"domain": requirement["domain"], "external_data_evidence": requirement},
            "external_data_evidence": requirement,
        },
        "status": AgentStatus.COMPLETED,
        "state_history": log_transition(AgentStatus.INTENT_PARSED, AgentStatus.COMPLETED, actor="FastExternalDataRequirement"),
    }

async def fast_spatial_or_traffic_block_node(state: OrchestratorState) -> OrchestratorState:
    """Return immediate BLOCKED_DATA for spatial/traffic requests without ready bindings."""
    query = " ".join(str(item or "") for item in [state.get("query", ""), state.get("normalized_query", "")])
    route_plan, qec, agent_name, analysis_type = _fast_spatial_or_traffic_plan(query, state)
    quality_metrics = _quality_metrics_from_state(state, fast_path="spatial_or_traffic_blocked_data")
    blocker_text = "; ".join(qec["blockers"])
    answer = (
        "요청한 공간/교통 분석은 임의 결과나 검증되지 않은 데이터를 만들 수 없습니다. "
        f"현재 실행에 필요한 데이터/geometry 바인딩이 준비되지 않아 BLOCKED_DATA로 종료합니다. ({blocker_text})"
    )
    policy_blocked = qec.get("readiness") == "BLOCKED_POLICY"
    needs_input = analysis_type == "clarification_required" and not policy_blocked
    error_code = "BLOCKED_POLICY" if policy_blocked else "BLOCKED_DATA"
    if policy_blocked:
        answer = "요청에 비공개 또는 접근이 제한된 자료가 포함되어 실행하지 않았습니다. 공개 표준의 코드 설명은 별도로 조회할 수 있습니다."
    if needs_input:
        error_code = "MISSING_ANALYSIS_CONTEXT"
        answer = "어느 위치에서 어떤 위험을 확인할까요? 기준 위치와 확인할 대상(예: 침선·장애물), 검색 반경 또는 지도 영역을 알려 주세요. 아직 공간 검색은 실행하지 않았습니다."
        route_plan.update(clarification_required=True, unresolved_slots=["reference_geometry", "target_term", "search_scope"])
        qec["readiness"] = "NEEDS_USER_INPUT"
    final_dict = {
        "task_id": state["task_id"],
        "trace_id": f"tr-{state['task_id']}",
        "agent_name": agent_name,
        "agent_version": "2.2.0-spatial-traffic-fast-block",
        "status": "NEEDS_CLARIFICATION" if needs_input else "BLOCKED",
        "error_code": error_code,
        "summary": answer,
        "answer_text": answer,
        "structured_result": {
            "status": error_code,
            "analysis_type": analysis_type,
            "blockers": qec["blockers"],
            "count": None,
            "search_execution": {key: False for key in ("execution_attempted", "execution_started", "tool_called", "sql_executed")},
            "temporal_window": route_plan.get("slots", {}).get("temporal_window"),
            "quality_metrics": quality_metrics,
            "web_rag_usage": {"web_used": False, "rag_used": False, "llm_used": False, "execution_path": analysis_type, "embedding_independent": True},
        },
        "orchestrator_v2": {
            "route_plan": route_plan,
            "query_execution_context": qec,
            "embedding_independent": True,
            "fast_path": "spatial_or_traffic_blocked_data",
            "quality_metrics": quality_metrics,
        },
        "evidence_bundle": {"rag_evidence": [], "kg_provenance": [], "regulatory_evidence": [], "spatial_feature_evidence": [], "spatial_layer_evidence": [], "accident_relation_evidence": []},
        "contract_version": "geollm.execution.v1",
        "request_id": state.get("task_id"),
    }
    final_dict["clarification_questions"] = [answer] if needs_input else []
    _attach_candidate_trace(state, final_dict)
    _record_query_quality_issues(state, final_dict)
    return {
        "final_dict": final_dict,
        "task_plan": route_plan,
        "query_execution_context": qec,
        "candidate_trace": state.get("candidate_trace"),
        "status": AgentStatus.NEEDS_CLARIFICATION if needs_input else AgentStatus.BLOCKED,
        "state_history": log_transition(AgentStatus.INTENT_PARSED, AgentStatus.NEEDS_CLARIFICATION if needs_input else AgentStatus.BLOCKED, actor="FastSpatialTrafficBlock"),
    }

def _spatial_fast_path_contract_problem(query: str, *, supports_nearest: bool = False, selected_targets=()):
    """Reject obligations these single-operation fast paths cannot fulfill.

    This is a capability rejection, never a permission to execute or a repair
    of the user's operator, reference geometry, source, or target set.
    """
    from services.orchestrator.request_obligations import requested_feature_groups

    groups = requested_feature_groups(query)
    missing_groups = [name for name, candidates in groups.items() if not candidates.intersection(selected_targets)]
    if (len(groups) > 1 and missing_groups) or re.search(r"비교|\bcompar(?:e|ing|ison)\b", query, re.I):
        code = "UNSUPPORTED_COMPOSITE_TASK"
        summary = "요청한 여러 대상의 검색·비교를 모두 수행하는 실행 경로가 아직 지원되지 않습니다. 일부 대상만 조회하지 않았습니다."
    elif not supports_nearest and re.search(r"\b(?:nearest|closest)\b|최근접|가장\s*가까", query, re.I):
        code = "UNSUPPORTED_OPERATOR"
        summary = "최근접 객체 검색 요청으로 이해했습니다. 현재 선택된 실행 경로는 반경 검색만 지원하므로 실행하지 않았습니다. 최근접 요청을 반경 검색으로 바꾸거나 검색 반경을 요구하지 않습니다."
    else:
        return None
    return {
        "status": "BLOCKED", "error_code": code, "summary": summary,
        "requested_feature_groups": list(groups),
        "unsupported_feature_groups": missing_groups,
        "search_execution": {"status": "NOT_RUN", "reason": code,
                             "execution_attempted": False, "execution_started": False,
                             "tool_called": False, "sql_executed": False},
    }


async def fast_s101_hazard_radius_execute_node(state: OrchestratorState) -> OrchestratorState:
    """Run confirmed radius requests through the shared execution gate."""
    import asyncio
    from services.orchestrator.s101_radius_execution import execute_radius_request, select_targets, RadiusProblem

    if _looks_like_policy_block_query(state.get("query", "")):
        return await fast_spatial_or_traffic_block_node(state)
    concept = (_load_yaml_registry("derived_concept_registry_v2.yaml").get("derived_concepts") or {}).get("navigation_hazard_object", {})
    profile = (concept.get("execution_profiles") or {}).get("s101_hazard_radius") or {}
    try:
        selected_targets, _ = select_targets(state.get("query", ""), _spatial_context_dict(state), profile)
    except RadiusProblem:
        selected_targets = []  # The normal executor retains its own validation error.
    problem = _spatial_fast_path_contract_problem(state.get("query", ""), selected_targets=selected_targets)
    if problem:
        return _place_lookup_update(state, problem, "spatial_contract_block")
    final = await asyncio.to_thread(execute_radius_request, state)
    _attach_candidate_trace(state, final)
    context = final["orchestrator_v2"]["query_execution_context"]
    status = AgentStatus(final["status"])
    return {
        "final_dict": final,
        "task_plan": final["orchestrator_v2"]["route_plan"],
        "query_execution_context": context,
        "candidate_trace": state.get("candidate_trace"),
        "status": status,
        "state_history": log_transition(AgentStatus.INTENT_PARSED, status, actor="ValidatedS101HazardRadius"),
    }


async def fast_dynamic_traffic_execute_node(state: OrchestratorState) -> OrchestratorState:
    """Execute AIS/V-PASS dynamic traffic volume queries against PostGIS."""
    import asyncio
    from services.orchestrator.traffic_execution import TrafficProblem, execute_traffic_request

    try:
        final = await asyncio.to_thread(execute_traffic_request, state)
        _attach_candidate_trace(state, final)
        status = AgentStatus(final["status"])
        return {
            "final_dict": final,
            "task_plan": final["orchestrator_v2"]["route_plan"],
            "query_execution_context": final["orchestrator_v2"]["query_execution_context"],
            "candidate_trace": state.get("candidate_trace"),
            "status": status,
            "state_history": log_transition(AgentStatus.INTENT_PARSED, status, actor="DynamicTrafficLayerExecute"),
        }
    except TrafficProblem as exc:
        payload = await fast_spatial_or_traffic_block_node(state)
        final = payload["final_dict"]
        status = AgentStatus.NEEDS_CLARIFICATION if exc.status == "NEEDS_CLARIFICATION" else AgentStatus.BLOCKED
        final.update(status=status.value, error_code=exc.code, summary=str(exc), answer_text=str(exc))
        final["structured_result"].update(status=exc.status, blockers=[str(exc)], error_code=exc.code)
        context = final["orchestrator_v2"]["query_execution_context"]
        context.update(readiness=exc.status, blockers=[str(exc)])
        context["tool_bindings"] = [{"tool_id": "traffic.dynamic_layer_search", "status": "BLOCKED", "error_code": exc.code,
                                    "parameters": exc.details, "aggregate_execution": "NOT_RUN"}]
        final["orchestrator_v2"]["route_plan"].setdefault("slots", {}).update(exc.details)
        final["orchestrator_v2"]["route_plan"].update(status=exc.status, route_plan_status=exc.status,
            clarification_required=status == AgentStatus.NEEDS_CLARIFICATION)
        if status == AgentStatus.NEEDS_CLARIFICATION:
            final["clarification_questions"] = [str(exc)]
        payload.update(status=status, state_history=log_transition(AgentStatus.INTENT_PARSED, status, actor="DynamicTrafficValidation"))
        return payload


async def fast_s101_nearest_feature_execute_node(state: OrchestratorState) -> OrchestratorState:
    """Execute registry-backed nearest S-101 feature search against PostGIS."""
    import asyncio
    from services.orchestrator.place_router import resolve_payload

    query = " ".join(str(item or "") for item in [state.get("query", ""), state.get("normalized_query", "")])
    problem = _spatial_fast_path_contract_problem(state.get("query", ""), supports_nearest=True,
                                                selected_targets=_nearest_target_features_from_query(query))
    if problem:
        return _place_lookup_update(state, problem, "spatial_contract_block")
    if state.get("user_id") == "blocked_user":
        return _place_lookup_update(state, {"status": "BLOCKED", "error_code": "ACCESS_DENIED", "summary": "이 요청에 대한 접근 권한이 없습니다."}, "nearest_feature")
    location = await asyncio.to_thread(resolve_payload, query, _spatial_context_dict(state))
    if location["status"] != "RESOLVED":
        return _place_lookup_update(state, location, "nearest_feature")
    base_wkt, location_text = location["geometry"], location["location_text"]
    target_features = _nearest_target_features_from_query(query)
    config = _s101_nearest_feature_config(target_features)
    layer = config["layer"]
    template = config["template"]
    relation = layer.get("physical_table") or layer.get("expected_physical_table")
    feature_codes = config["feature_codes"]
    if not base_wkt or not relation or not feature_codes:
        return await fast_spatial_or_traffic_block_node(state)

    format_args = {
        "relation": relation,
        "id_column": layer.get("id_column", "feature_instance_id"),
        "code_column": layer.get("code_column", "feature_type_code"),
        "name_column": layer.get("name_column", "feature_type_name"),
        "geometry_column": layer.get("geometry_column", "geometry"),
        "attributes_column": layer.get("attributes_column", "attributes"),
    }
    select_sql = str(((template.get("sql") or {}).get("select") or "")).format(**format_args)
    if not select_sql:
        return await fast_spatial_or_traffic_block_node(state)

    params = {
        "base_wkt": base_wkt,
        "srid": int(layer.get("srid") or 4326),
        "feature_codes": feature_codes,
        "result_limit": int(config["result_limit"]),
    }
    route_plan = {
        "task_id": f"TASK-S101-NEAREST-{state['task_id'][:3].upper()}",
        "status": "PLAN_READY",
        "intent": "SPATIAL_ANALYSIS",
        "context": "navigation_safety",
        "analysis_type": "nearest_feature",
        "derived_concept": "nearest_feature",
        "primary_agent": "Spatial Analysis Agent",
        "secondary_agents": [],
        "slots": {
            "location_text": location_text,
            "reference_geometry": base_wkt,
            "target_term": "anchorage",
            "target_features": config["target_features"],
            "nftc_codes": feature_codes,
            "k": int(config["result_limit"]),
            "analysis_type": "nearest_feature",
        },
        "tools": ["postgis.nearest"],
        "data": [config["layer_id"]],
        "outputs": ["GeoJSON", "FeatureTable", "Summary"],
        "clarification_required": False,
        "confidence": 1.0,
        "execution_ready": False,
        "route_plan_status": "PLAN_READY",
    }
    qec_model = QueryExecutionContext(request_id=state["task_id"], revision=state.get("execution_revision") or 1, original_query=state.get("query"),
        route_plan=route_plan, slots=ExecutionSlots.from_payload(route_plan["slots"]))
    qec_model.slots.filters["k"] = int(config["result_limit"])
    qec_model = await asyncio.to_thread(validate_execution_context, qec_model)
    if not is_execution_authorized(qec_model):
        return execution_gate_failure(state, qec_model)
    project_execution_decision(qec_model, route_plan)
    qec = qec_model.model_dump(mode="json")

    rows: list[dict] = []
    try:
        import psycopg2
        import psycopg2.extras

        db_url = os.getenv("S101_DB_URL") or os.getenv("POSTGIS_URL")
        if not db_url:
            raise RuntimeError("S101_DB_URL or POSTGIS_URL is not configured")
        with psycopg2.connect(db_url, connect_timeout=3) as conn:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                cur.execute(select_sql, params)
                rows = [dict(row) for row in cur.fetchall()]
    except Exception as exc:
        logger.warning("Fast S-101 nearest feature execution failed", error=str(exc), query=query)
        return await fast_spatial_or_traffic_block_node(state)

    features = []
    table_rows = []
    for row in rows:
        geometry = json.loads(row["geojson"]) if row.get("geojson") else None
        feature_type_code = int(row.get("feature_type_code") or 0)
        feature_name = row.get("feature_type_name") or config["feature_names"].get(feature_type_code) or f"NFTC:{feature_type_code}"
        distance_value = float(row.get("distance_m") or 0.0)
        properties = {
            "feature_instance_id": row.get("id"),
            "feature_type_code": feature_type_code,
            "feature_name": feature_name,
            "distance_m": round(distance_value, 2),
            "source": relation,
        }
        attrs = row.get("attributes")
        if isinstance(attrs, dict):
            properties["attributes"] = attrs
        geometry_type = (geometry or {}).get("type") if isinstance(geometry, dict) else None
        properties["portrayal"] = resolve_s101_portrayal(feature_name, geometry_type, attrs)
        properties["portrayal_symbol"] = properties["portrayal"].get("symbol")
        properties["portrayal_symbol_asset"] = properties["portrayal"].get("asset")
        features.append({"type": "Feature", "geometry": geometry, "properties": properties})
        table_rows.append(properties)

    nearest = table_rows[0] if table_rows else {}
    feature_collection = {"type": "FeatureCollection", "features": features}
    summary = (
        f"{location_text or '기준 위치'}에서 가장 가까운 S-101 정박지는 "
        f"{round(float(nearest.get('distance_m') or 0.0), 2)}m 거리에 있습니다."
        if nearest else f"{location_text or '기준 위치'} 주변에서 S-101 정박지를 찾지 못했습니다."
    )
    final_dict = {
        "task_id": state["task_id"],
        "trace_id": f"tr-{state['task_id']}",
        "agent_name": "Spatial Analysis Agent",
        "agent_version": "2.3.0-s101-nearest-execute",
        "status": "COMPLETED",
        "summary": summary,
        "answer_text": summary,
        "structured_result": {
            "status": "COMPLETED",
            "analysis_type": "nearest_feature",
            "count": len(features),
            "nearest": nearest,
            "location_text": location_text,
            "reference_geometry": base_wkt,
            "target_features": config["target_features"],
            "features": table_rows,
            "geojson": feature_collection,
        },
        "map_layers": [{
            "layer_id": f"{state['task_id']}-s101-nearest-feature",
            "task_id": state["task_id"],
            "title": "Nearest S-101 Feature",
            "description": summary,
            "geometry_type": "GEOMETRY",
            "source_type": "geojson",
            "inline_geojson": feature_collection,
            "feature_count": len(features),
            "metadata": {"source": relation, "query_template_id": config["template_id"]},
        }],
        "features": feature_collection,
        "evidence_bundle": {
            "rag_evidence": [],
            "kg_provenance": [],
            "regulatory_evidence": [],
            "spatial_feature_evidence": table_rows[:100],
            "spatial_layer_evidence": [{
                "dataset_id": config["layer_id"],
                "relation": relation,
                "feature_type_codes": feature_codes,
                "query_template_id": config["template_id"],
            }],
            "accident_relation_evidence": [],
        },
        "orchestrator_v2": {
            "route_plan": route_plan,
            "query_execution_context": qec,
            "embedding_independent": True,
            "fast_path": "registry_backed_s101_nearest_feature_execute",
        },
        "contract_version": "geollm.execution.v1",
        "request_id": state.get("task_id"),
    }
    qec.setdefault("provenance", {})["location_resolution"] = location["location_resolution"]
    final_dict["structured_result"].update({key: location.get(key) for key in ("place_id", "place_version", "location_resolution")})
    return {
        "final_dict": final_dict,
        "task_plan": route_plan,
        "query_execution_context": qec,
        "status": AgentStatus.COMPLETED,
        "state_history": log_transition(AgentStatus.INTENT_PARSED, AgentStatus.COMPLETED, actor="FastS101NearestFeatureExecute"),
    }


async def fast_requested_spatial_layer_execute_node(state: OrchestratorState) -> OrchestratorState:
    """Execute Dataset-ingested spatial layer radius searches against PostGIS."""
    import asyncio
    from services.orchestrator.place_router import resolve_payload
    from services.orchestrator.s101_radius_execution import _execute_stage
    from services.orchestrator.execution_observation import attach_observed_search_execution

    query = " ".join(str(item or "") for item in [state.get("query", ""), state.get("normalized_query", "")])
    primary_query = str(state.get("normalized_query") or state.get("query") or "")
    targets = _requested_spatial_layer_targets(query)
    problem = _spatial_fast_path_contract_problem(state.get("query", ""),
                                                selected_targets=[t["layer_id"] for t in targets])
    if problem:
        return _place_lookup_update(state, problem, "spatial_contract_block")
    if not targets:
        return await fast_spatial_or_traffic_block_node(state)
    anchor_query = _requested_layer_anchor_query(str(state.get("query") or primary_query), targets)
    requested_distance = _requested_layer_distance_m(primary_query, state)
    default_distance = requested_distance is None and all(t['layer_type'] == 'marine_gazetteer' for t in targets)
    search_distance = 10000.0 if default_distance else requested_distance

    spatial_context = _spatial_context_dict(state)
    english_reference, _ = slot_extractor.extract_english_radius_reference(str(state.get("query") or primary_query))
    if english_reference and anchor_query and not any(spatial_context.get(key) for key in ("base_location", "location_text", "geometry", "place_id")):
        # The parsed reference is a complete name, not free text in which a
        # resolver may select the only known substring of several places.
        spatial_context = {**spatial_context, "location_text": anchor_query}
    if not anchor_query and not spatial_context.get("geometry") and not spatial_context.get("place_id"):
        location = {"status": "NEEDS_CLARIFICATION", "error_code": "LOCATION_REQUIRED", "location_candidates": [],
                    "summary": "검색할 대상은 확인했지만 기준 위치가 없습니다. 지명이나 지도 기준점과 검색 반경을 지정해 주세요."}
    else:
        location = await asyncio.to_thread(resolve_payload, anchor_query, spatial_context)
    interpretation = {
        "location_text": anchor_query,
        "target_layers": [target["layer_id"] for target in targets],
        "target_labels": [target["title"] for target in targets],
        "distance_m": search_distance,
        "distance_source": "default_marine_place_search_10km" if default_distance else "explicit_query_or_context",
        "source": "query_layer_and_anchor_extraction",
        "execution_authorized": False,
        "status_scope": "PLANNING_ONLY",
    }
    location = {**location, "query_interpretation": interpretation, "location_text": location.get("location_text") or anchor_query}
    if location["status"] != "RESOLVED":
        location["search_execution"] = {"status": "NOT_RUN", "reason": location.get("error_code")}
        if location.get("error_code") == "LOCATION_UNCONFIRMED" and not location.get("location_candidates"):
            target_label = "·".join(interpretation["target_labels"])
            location["summary"] = (
                f"'{anchor_query}'를 기준으로 {target_label}을 찾는 요청으로 이해했습니다. "
                "현재 연결된 지명 원천에서 기준 위치를 확인하지 못해 주변 검색은 실행하지 않았습니다. "
                "검색 결과가 0건이라는 뜻은 아닙니다. 지도에서 기준점을 지정하거나 경도·위도를 입력해 주세요."
            )
            if interpretation["distance_m"] is None:
                location["summary"] += f" 검색 반경도 지정해 주세요(0m 초과 {MAX_RADIUS_M / 1000:g}km 이하)."
        return _place_lookup_update(state, location, "feature_search_by_radius")

    base_wkt = location["geometry"]
    location_text = location["location_text"]
    distance_m = search_distance
    import math
    if distance_m is None or not math.isfinite(distance_m) or not 0 < distance_m <= MAX_RADIUS_M:
        return _place_lookup_update(state, {**location, "status": "NEEDS_CLARIFICATION", "error_code": "DISTANCE_REQUIRED",
            "search_execution": {"status": "NOT_RUN", "reason": "DISTANCE_REQUIRED"},
            "summary": f"{location_text}의 기준 위치는 확인했습니다. 조회할 반경을 0m 초과 {MAX_RADIUS_M / 1000:g}km 이하로 지정해 주세요. 주변 검색은 아직 실행하지 않았습니다."}, "feature_search_by_radius")
    limit_per_layer = 100
    sql = """
        WITH base AS (
            SELECT ST_SetSRID(ST_GeomFromText(%(base_wkt)s), 4326)::geography AS g
        )
        SELECT source_id,
               layer_id,
               {name_column} AS name,
               properties,
               provenance,
               ST_AsGeoJSON(geometry)::json AS geojson,
               ST_Distance(geometry::geography, base.g) AS distance_m,
               count(*) OVER() AS matched_count
        FROM {relation}, base
        WHERE layer_id = %(layer_id)s
          AND geometry IS NOT NULL
          AND ST_DWithin(geometry::geography, base.g, %(distance_m)s)
        ORDER BY geometry::geography <-> base.g
        LIMIT %(limit)s
    """

    route_plan = {
        "task_id": f"TASK-REQUESTED-LAYER-{state['task_id'][:3].upper()}",
        "status": "PLAN_READY",
        "intent": "SPATIAL_ANALYSIS",
        "context": "dataset_spatial_layer",
        "analysis_type": "feature_search_by_radius",
        "derived_concept": "dataset_spatial_layer_radius",
        "primary_agent": "Spatial Analysis Agent",
        "secondary_agents": [],
        "slots": {
            "location_text": location_text,
            "reference_geometry": base_wkt,
            "distance_m": distance_m,
            "crs": location.get("crs") or "EPSG:4326",
            "target_layers": [target.get("registry_id", target["layer_id"]) for target in targets],
            "analysis_type": "feature_search_by_radius",
        },
        "tools": ["postgis.radius"],
        "data": [target["layer_id"] for target in targets],
        "outputs": ["GeoJSON", "FeatureTable", "Summary"],
        "clarification_required": False,
        "confidence": 1.0,
        "execution_ready": False,
        "route_plan_status": "PLAN_READY",
    }
    qec_model = QueryExecutionContext(request_id=state["task_id"], revision=state.get("execution_revision") or 1, original_query=state.get("query"),
        route_plan=route_plan, slots=ExecutionSlots.from_payload(route_plan["slots"]))
    qec_model.provenance['radius_policy'] = interpretation['distance_source']
    qec_model = await asyncio.to_thread(validate_execution_context, qec_model)
    if not is_execution_authorized(qec_model):
        return execution_gate_failure(state, qec_model)
    project_execution_decision(qec_model, route_plan)
    qec = qec_model.model_dump(mode="json")

    rows: list[dict] = []
    query_started = False
    query_completed = False
    matched_counts = []
    native_calls = []
    try:
        import psycopg2
        import psycopg2.extras

        db_url = os.getenv("S101_DB_URL") or os.getenv("POSTGIS_URL")
        if not db_url:
            raise RuntimeError("POSTGIS_URL or S101_DB_URL is not configured")
        with psycopg2.connect(db_url, connect_timeout=3) as conn:
            conn.set_session(readonly=True, isolation_level="REPEATABLE READ")
            with conn.cursor() as timeout_cursor:
                timeout_cursor.execute("SELECT set_config('statement_timeout', '5000', true)")
            # Revalidate identity and execute against the same DB snapshot.
            from services.orchestrator.schema_binding_adapter import SchemaBindingAdapter
            qec_model = await asyncio.to_thread(validate_execution_context, qec_model, binding_adapter=SchemaBindingAdapter(connection=conn))
            if not is_execution_authorized(qec_model):
                return execution_gate_failure(state, qec_model)
            qec_model.plan_hash = hashlib.sha256(json.dumps({'slots':qec_model.slots.model_dump(mode='json'),
                'plan':qec_model.route_plan},sort_keys=True,default=str).encode()).hexdigest()
            snapshot_hash = hashlib.sha256(json.dumps(qec_model.snapshot_versions or {},sort_keys=True).encode()).hexdigest()[:12]
            execution_id = f"{state['task_id']}:r{qec_model.revision}:{qec_model.plan_hash[:16]}:{snapshot_hash}"
            qec = qec_model.model_dump(mode="json")
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                for target in targets:
                    query_started = True
                    _execute_stage(cur, qec_model, 'spatial_select',
                        sql.format(
                            relation=target["relation"],
                            name_column=target.get("name_column") or "name",
                        ),
                        {
                            "base_wkt": base_wkt,
                            "layer_id": target["layer_id"],
                            "distance_m": distance_m,
                            "limit": limit_per_layer,
                        },
                    )
                    query_completed = True
                    observed_rows = cur.fetchall()
                    matched_counts.append(int(observed_rows[0]['matched_count']) if observed_rows else 0)
                    native_calls.append(dict(qec_model.provenance['spatial_execution'],
                        relation=target['relation'], dataset_id=target.get('registry_id',target['layer_id']),
                        matched_count=matched_counts[-1], returned_count=len(observed_rows)))
                    for row in observed_rows:
                        item = dict(row)
                        item["_target"] = target
                        rows.append(item)
            qec_model.provenance['spatial_select_calls'] = native_calls
            qec_model.provenance['spatial_execution'].update(query_execution_id=execution_id,
                statement_count=len(native_calls), matched_count=sum(matched_counts))
            qec = qec_model.model_dump(mode="json")
    except Exception as exc:
        logger.warning("Requested spatial layer execution failed", error=str(exc), query=query)
        failed = _place_lookup_update(state, {**location, "status": "BLOCKED", "error_code": "SPATIAL_SOURCE_UNAVAILABLE",
            "summary": "원천 공간 조회를 완료하지 못했습니다. 검색 결과 0건을 의미하지 않습니다.",
            "search_execution": {"status": "FAILED", "attempted": query_started, "started": query_started,
                                 "execution_attempted": query_started, "execution_started": query_started,
                                 "tool_called": query_started, "sql_executed": True if query_completed else None}},
            "feature_search_by_radius")
        failure_final = failed['final_dict']
        failure_final.setdefault('orchestrator_v2',{})['query_execution_context'] = qec_model.model_dump(mode='json')
        failure_final.setdefault('structured_result',{})['original_query'] = state.get('query')
        failure_final['structured_result']['analysis_type'] = 'feature_search_by_radius'
        failure_final['structured_result']['search_execution'] = dict(qec_model.provenance.get('spatial_execution') or {}, status='FAILED')
        failed['query_execution_context'] = qec_model.model_dump(mode='json')
        attach_observed_search_execution(failure_final)
        return failed

    rows.sort(key=lambda row: float(row.get("distance_m") or 0.0))
    features = []
    table_rows = []
    evidence = []
    for idx, row in enumerate(rows[:200]):
        target = row["_target"]
        geometry = row.get("geojson")
        if isinstance(geometry, str):
            geometry = json.loads(geometry)
        props = row.get("properties") if isinstance(row.get("properties"), dict) else {}
        provenance = row.get("provenance") if isinstance(row.get("provenance"), dict) else {}
        distance_value = round(float(row.get("distance_m") or 0.0), 2)
        feature_id = f"{target['layer_id']}:{row.get('source_id') or idx}"
        evidence_id = f"spatial:{state['task_id']}:{idx}"
        display_name = row.get("name") or props.get("name") or props.get("title") or props.get("\uc9c0\uba85\uba85") or target["title"]
        properties = {
            **props,
            "source_id": row.get("source_id"),
            "layer_id": target["layer_id"],
            "layer_title": target["title"],
            "layer_type": target["layer_type"],
            "name": display_name,
            "display_name": display_name,
            "feature_name": display_name,
            "feature_display_name": display_name,
            "distance_m": distance_value,
            "source": target["relation"],
            "dataset_id": target.get('registry_id', target['layer_id']),
            "query_execution_id": execution_id,
            "result_id": 'result:' + execution_id,
            "provenance": provenance,
            "feature_id": feature_id,
            "id": feature_id,
            "evidence_id": evidence_id,
        }
        features.append({"type": "Feature", "id": feature_id, "geometry": geometry, "properties": properties})
        table_rows.append(properties)
        evidence.append({
            "evidence_id": evidence_id,
            "evidence_type": "spatial_feature",
            "summary": properties.get("name") or target["title"],
            "source_ref": target["relation"],
            "data": {
                **properties,
                "feature_id": feature_id,
                "id": feature_id,
                "evidence_id": evidence_id,
                "layer_id": target["layer_id"],
                "distance_m": distance_value,
                "properties": properties,
                "geometry_type": (geometry or {}).get("type") if isinstance(geometry, dict) else None,
            },
        })

    collection = {"type": "FeatureCollection", "features": features}
    target_titles = ", ".join(target["title"] for target in targets)
    sample_names = [str(row.get("name")) for row in table_rows[:8] if row.get("name")]
    sample_text = f" 주요 지명: {', '.join(sample_names)}." if sample_names else ""
    answer = (
        f"{location_text} \uae30\uc900 {distance_m:g}m \uc774\ub0b4 "
        f"{target_titles} {len(features)}\uac74\uc744 \ucc3e\uc558\uc2b5\ub2c8\ub2e4.{sample_text}"
    )
    corpus_receipt = qec.get("provenance", {}).get("coverage_validation", {})
    corpus_only = corpus_receipt.get("status") == "CORPUS_VERIFIED"
    if corpus_only:
        answer = "검증된 해양지명 CSV(2022-12-31) 수록 자료에서 " + answer
        answer += " 이 결과는 해당 원천에 수록된 객체만을 뜻하며, 실제 해역의 전체 지명이나 부재를 보증하지 않습니다."
    total_count = sum(matched_counts)
    truncated = total_count > len(features)
    if truncated:
        answer += f" 원천 내 전체 일치 {total_count}건 중 반환 상한에 따라 {len(features)}건을 표시했습니다."
    if default_distance:
        answer += " 반경을 지정하지 않아 지명 검색 기본 반경 10km를 적용했습니다. 다른 반경을 입력하면 변경할 수 있습니다."
    if location.get('place_id') == 'mof:dokdo:east-island':
        answer += " 기준 위치는 해양수산부가 공개한 독도 동도 위치입니다."
    if '구근' in str(state.get('query') or '') and anchor_query == '독도':
        answer += " 입력의 '독도구근'은 '독도 부근'으로 해석했습니다."
    layer_evidence = [
        {
            "dataset_id": target["layer_id"],
            "relation": target["relation"],
            "layer_type": target["layer_type"],
            "feature_count": sum(1 for row in table_rows if row.get("layer_id") == target["layer_id"]),
        }
        for target in targets
    ]
    final_dict = {
        "task_id": state["task_id"],
        "trace_id": f"tr-{state['task_id']}",
        "agent_name": "Spatial Analysis Agent",
        "agent_version": "2.4.0-requested-spatial-layer-execute",
        "status": "COMPLETED",
        "summary": answer,
        "answer_text": answer,
        "structured_result": {
            "status": "COMPLETED",
            "analysis_type": "feature_search_by_radius",
            "original_query": state.get('query'),
            "query_execution_id": execution_id,
            "result_id": 'result:' + execution_id,
            "source_layers": [{'layer_id':target.get('registry_id',target['layer_id']), 'physical_table':target['relation']} for target in targets],
            "verified_sources": corpus_receipt.get('sources', []),
            "query_interpretation": {**interpretation, "planning_execution_authorized": False,
                                     "execution_authorized": is_execution_authorized(qec_model),
                                     "execution_authority": "ExecutionValidator", "status_scope": "FINAL_RESULT"},
            "search_execution": {"status": "COMPLETED", "authority": "ExecutionValidator",
                                 "attempted": True, "started": True, "execution_attempted": True, "execution_started": True,
                                 "tool_called": True, "sql_executed": True},
            "coverage_validation": corpus_receipt,
            "count_scope": "SOURCE_CORPUS_MATCHED_ROWS" if corpus_only else "MATCHED_ROWS",
            "absence_certified": False,
            "limit_per_layer": limit_per_layer,
            "possibly_truncated": truncated,
            "count": total_count,
            "returned_count": len(features),
            "total_count": total_count,
            "feature_ids": [feature["id"] for feature in features],
            "location_text": location_text,
            "distance_m": distance_m,
            "reference_geometry": base_wkt,
            "buffer_distance": distance_m,
            "target_layers": [target["layer_id"] for target in targets],
            "target_features": [target["title"] for target in targets],
            "features": table_rows,
            "geojson": collection,
            "result_surface_contract": {
                "join_key": "feature_id",
                "feature_ids": [feature["id"] for feature in features],
                "map_feature_count": len(features),
                "table_row_count": len(table_rows),
                "evidence_feature_count": len(evidence),
                "authority": "registry/postgis_geometry",
                "candidate_retrieval": "pgvector_capability_top_k",
            },
            **{key: location.get(key) for key in ("place_id", "place_version", "location_resolution")},
        },
        "map_layers": [{
            "layer_id": f"{state['task_id']}-requested-spatial-layers",
            "task_id": state["task_id"],
            "title": "\uacf5\uac04 \ub808\uc774\uc5b4 \uac80\uc0c9 \uacb0\uacfc",
            "description": answer,
            "geometry_type": "GEOMETRY",
            "source_type": "geojson",
            "inline_geojson": collection,
            "feature_count": len(features),
            "metadata": {"target_layers": [target["layer_id"] for target in targets]},
        }],
        "features": collection,
        "spatial_result_summary": {
            "feature_count": len(features),
            "display_feature_count": len(features),
            "result_reference": "requested_spatial_layers",
        },
        "spatial_feature_evidence": evidence,
        "spatial_layer_evidence": layer_evidence,
        "evidence_bundle": {
            "rag_evidence": [],
            "kg_provenance": [],
            "regulatory_evidence": [],
            "spatial_feature_evidence": evidence,
            "spatial_layer_evidence": layer_evidence,
            "accident_relation_evidence": [],
        },
        "orchestrator_v2": {
            "route_plan": route_plan,
            "query_execution_context": qec,
            "execution_contract": (state.get("candidate_trace") or {}).get("execution_contract"),
            "embedding_independent": True,
            "fast_path": "requested_dataset_spatial_layer_execute",
        },
        "claims": [{
            "claim_id": f"claim:{state['task_id']}:summary",
            "text": answer,
            "evidence_ids": [item["evidence_id"] for item in evidence[:10]],
        }],
        "contract_version": "geollm.execution.v1",
        "request_id": state.get("task_id"),
    }
    _attach_candidate_trace(state, final_dict)
    attach_observed_search_execution(final_dict)
    return {
        "final_dict": final_dict,
        "task_plan": route_plan,
        "query_execution_context": qec,
        "status": AgentStatus.COMPLETED,
        "state_history": log_transition(AgentStatus.INTENT_PARSED, AgentStatus.COMPLETED, actor="RequestedSpatialLayerExecute"),
    }


async def data_discovery_node(state: OrchestratorState) -> OrchestratorState:
    """Discover available Lake/KG/DB sources before context resolution."""
    req = state["agent_request"].model_copy(deep=True)
    req.agent_name = "data-discovery-agent"
    req.previous_agent_outputs["graph_context"] = state.get("graph_context", {})
    req.previous_agent_outputs["graph_rag_context"] = state.get("graph_context", {})
    result = await execute_data_discovery(req)
    req.previous_agent_outputs["data_discovery_result"] = result.structured_result
    return {
        "agent_request": req,
        "data_discovery_result": result.structured_result,
        "status": AgentStatus.CONTEXT_RESOLVING,
        "state_history": log_transition(AgentStatus.INTENT_PARSED, AgentStatus.CONTEXT_RESOLVING, actor="Data Discovery Agent"),
    }

async def resolve_context_node(state: OrchestratorState) -> OrchestratorState:
    """권한 확인 및 데이터 매핑 (Feature Resolver 연동)"""
    logger.info("LangGraph: Resolving Context", task_id=state["task_id"])
    if state.get("status") == AgentStatus.NEEDS_CLARIFICATION:
        return state
    req = state["agent_request"]
    if state.get("graph_context"):
        req.previous_agent_outputs["graph_context"] = state["graph_context"]
    if state.get("data_discovery_result"):
        req.previous_agent_outputs["data_discovery_result"] = state["data_discovery_result"]
    
    if state["user_id"] == "blocked_user":
        return {
            "status": AgentStatus.BLOCKED,
            "error_message": "User access denied.",
            "state_history": log_transition(AgentStatus.INTENT_PARSED, AgentStatus.BLOCKED, reason="Permission Denied")
        }
        
    req.security_context.clearance_level = "SECRET" if state["user_id"] == "admin" else "PUBLIC"
    extracted_slots = _enrich_extracted_slots(
        state.get("extracted_slots") or req.previous_agent_outputs.get("extracted_slots"),
        state.get("norm_result"),
    )
    req.previous_agent_outputs["extracted_slots"] = extracted_slots

    context_result = state.get("context_result")
    if not context_result or not _context_value(context_result, "analysis_type"):
        context_result = context_resolver.resolve(
            query=state.get("query", ""),
            normalized_query=state.get("normalized_query", ""),
            active_workspace=state.get("workspace_context"),
            available_layers=state.get("available_layers"),
            uploaded_assets=state.get("uploaded_assets"),
            extracted_slots=extracted_slots,
        )
        state["context_result"] = context_result
    req.query_execution_context = _build_query_execution_context(state, extracted_slots, context_result)
    
    # Feature Resolver 연동 (2단계: Target Term -> Feature Metadata)
    if req.parsed_intent and req.parsed_intent.target_objects:
        all_nftc_codes = []
        resolved_metadata_list = []
        clarification_questions = []
        
        for obj_kr in req.parsed_intent.target_objects:
            document_intent = req.parsed_intent.intent_type in {'KNOWLEDGE_SEARCH', 'DEFINITION', 'STANDARD_RAG', 'STANDARD_ATTRIBUTE_LOOKUP'}
            resolved_result = feature_resolver.resolve(obj_kr, purpose='document' if document_intent else 'execution')
            
            # 모호성 발생 시
            if resolved_result.get("needs_clarification"):
                clarification_questions.append(resolved_result.get("clarification_question"))
                continue
                
            if resolved_result.get("nftc_codes"):
                all_nftc_codes.extend(resolved_result["nftc_codes"])
            resolved_metadata_list.append(resolved_result)
            
        if clarification_questions:
            logger.warning("NEEDS_CLARIFICATION triggered in Resolver", questions=clarification_questions)
            # 수집된 options들을 합침
            all_options = []
            for r in resolved_metadata_list:
                if "clarification_options" in r:
                    all_options.extend(r["clarification_options"])
            # 질문 발생시킨 대상의 옵션도 포함 (resolved_metadata_list에 안 들어갔을 수도 있으므로)
            if resolved_result.get("clarification_options"):
                all_options.extend(resolved_result["clarification_options"])
                
            agent_res = AgentResult(
                task_id=state.get("task_id", ""),
                trace_id="",
                agent_name=req.agent_name,
                agent_version="1.0",
                status=AgentStatus.NEEDS_CLARIFICATION,
                clarification_questions=clarification_questions,
                clarification_options=all_options,
                structured_result={"reason": "대상 Feature가 모호함"}
            )
            return {
                "task_id": state["task_id"],
                "query": state.get("query", ""),
                "organization_id": state.get("organization_id", "default_org"),
                "user_id": state.get("user_id", "default_user"),
                "status": AgentStatus.NEEDS_CLARIFICATION,
                "agent_result": agent_res,
                "normalized_query": state.get("normalized_query", ""),
                "normalization_debug": state.get("normalization_debug", [])
            }
            
        req.previous_agent_outputs["resolved_nftc_codes"] = list(set(all_nftc_codes))
        
        # 첫 번째 대상 객체의 메타데이터를 대표로 저장
        if resolved_metadata_list:
            req.previous_agent_outputs["resolved_metadata"] = resolved_metadata_list[0]
            # LLM이 잘못 예측했을 수 있으므로 확정된 값으로 교체 (None 방지)
    
    return {
        "task_id": state["task_id"],
        "query": state.get("query", ""),
        "organization_id": state.get("organization_id", "default_org"),
        "user_id": state.get("user_id", "default_user"),
        "agent_request": req, 
        "status": AgentStatus.CONTEXT_RESOLVED,
        "state_history": log_transition(AgentStatus.INTENT_PARSED, AgentStatus.CONTEXT_RESOLVED),
        "context_result": context_result,
        "norm_result": state.get("norm_result"),
        "normalization_debug": state.get("normalization_debug"),
        "spatial_context": state.get("spatial_context"),
        "extracted_slots": extracted_slots
    }

async def create_plan_node(state: OrchestratorState) -> OrchestratorState:
    logger.info("LangGraph: Creating Plan", task_id=state["task_id"])
    req = state["agent_request"]
    ctx_res = state.get("context_result")
    
    # 1. 대상 객체 분류
    target_features = []
    target_area_features = []
    
    ctx_target_features = _context_value(ctx_res, "target_features", [])
    if isinstance(ctx_target_features, dict):
        target_features = ctx_target_features.get("hazard_objects", [])
        target_area_features = ctx_target_features.get("hazard_areas", [])
    elif isinstance(ctx_target_features, list):
        target_features = ctx_target_features
        
    slots = _merge_plan_slots(req, state, ctx_res)
    
    if target_features:
        slots["target_features"] = target_features
    if target_area_features:
        slots["target_area_features"] = target_area_features
        
    graph_context = state.get("graph_context") or {}
    discovery = state.get("data_discovery_result") or {}
    derived_concept = None
    intent_val = req.parsed_intent.intent_type if req.parsed_intent else "clarification_required"
    ctx_derived = _context_value(ctx_res, "derived_concepts", [])
    valid_ctx_derived = [
        valid for item in _as_unique_text_list(ctx_derived)
        for valid in [_valid_derived_concept(item)]
        if valid
    ]
    valid_graph_derived = [
        valid for item in _as_unique_text_list(graph_context.get("derived_concepts"))
        for valid in [_valid_derived_concept(item)]
        if valid
    ]
    valid_slot_derived = _valid_derived_concept(slots.get("derived_concept"))
    if valid_ctx_derived:
        derived_concept = valid_ctx_derived[0]
        intent_val = _context_value(ctx_res, "intent") or intent_val
    elif valid_graph_derived:
        derived_concept = valid_graph_derived[0]
    elif valid_slot_derived:
        derived_concept = valid_slot_derived

    query_text = state.get("query", "")
    document_like_query = (
        _looks_like_standard_rag_query(query_text)
        or _looks_like_legal_rag_query(query_text)
        or _looks_like_no_evidence_document_query(query_text)
        or bool(_requested_notice_families(query_text))
    )
    analysis_type = _context_value(ctx_res, "analysis_type")
    if not analysis_type and document_like_query:
        analysis_type = "document_search"
        slots["analysis_type"] = analysis_type
    if not analysis_type and _looks_like_external_tide_query(state.get("query", "")):
        analysis_type = "observed_time_series_forecast"
        slots["analysis_type"] = analysis_type
    if not analysis_type and _looks_like_external_weather_query(state.get("query", "")):
        analysis_type = "observed_time_series_forecast"
        slots["analysis_type"] = analysis_type
    if not analysis_type and graph_context.get("execution_hints", {}).get("requires_spatial_analysis"):
        analysis_type = "feature_search_by_radius" if slots.get("distance_m") is not None else "spatial_feature_search"
    if not analysis_type and _looks_like_time_series_query(state.get("query", "")):
        lowered_query = (state.get("query", "") or "").lower()
        if any(term in lowered_query or term in (state.get("query", "") or "") for term in ["forecast", "prediction", "predict", "예측", "신뢰구간", "예보"]):
            analysis_type = "observed_time_series_forecast"
        else:
            analysis_type = "observed_time_series_analysis"
        if any(term in lowered_query or term in (state.get("query", "") or "") for term in ["schedule", "tide", "spring tide", "weather", "wave", "대조기", "조석", "조위", "물때", "만조", "간조", "일정", "기상", "파고", "해상예보"]):
            analysis_type = "observed_time_series_forecast"
        slots["analysis_type"] = analysis_type
        extracted_kv = _extract_key_value_slots(state.get("query", ""))
        slots.setdefault("filters", {}).update(extracted_kv.get("filters", {}))
        for key, value in extracted_kv.items():
            if key != "filters":
                slots[key] = value

    # 동적 라우팅 플랜 생성
    resolved_context = _context_value(ctx_res, "selected_context") or "clarification_required"
    plan_dict = route_planner.generate_plan(
        normalized_query=state.get("normalized_query", ""),
        slots=slots,
        derived_concept=derived_concept,
        context=resolved_context,
        analysis_type=analysis_type or "clarification_required",
        intent=intent_val,
        graph_context=state.get("graph_context", {}),
        data_discovery_result=state.get("data_discovery_result", {})
    )
        
    # 2. Task Plan 인스턴스 생성
    task_plan = TaskPlan(
        task_id=f"TASK-HAZARD-SEARCH-{state['task_id'][:3].upper()}",
        intent=plan_dict["intent"],
        context=plan_dict.get("context") or resolved_context,
        analysis_type=plan_dict["analysis_type"],
        derived_concept=plan_dict["derived_concept"],
        primary_agent=plan_dict["primary_agent"] or "Standard RAG Agent",
        secondary_agents=plan_dict["secondary_agents"],
        slots=slots,
        tools=plan_dict["required_tools"],
        data=plan_dict["required_data"],
        outputs=plan_dict.get("outputs", ["GeoJSON", "MapLayer", "FeatureTable", "Summary"]),
        clarification_required=False,
        confidence=_context_value(ctx_res, "confidence", 0.0),
        execution_ready=plan_dict["execution_ready"],
        route_plan_status=plan_dict["route_plan_status"]
    )
    
    # Resolve the named place before dispatch so every Agent implementation
    # receives a concrete spatial reference, not only a display label.
    if req.spatial_context and (req.spatial_context.place_id or req.spatial_context.base_location) and not document_like_query:
        try:
            import asyncio

            geometry, label, crs, resolution = await asyncio.to_thread(resolve_location, state["query"], req.spatial_context.model_dump())
            req.spatial_context.geometry = geometry
            req.spatial_context.base_location = label
            req.spatial_context.crs = crs
            req.spatial_context.place_id = resolution.get("place_id")
            req.spatial_context.place_version = resolution.get("place_version")
            req.spatial_context.location_resolution = resolution
            slots.update(reference_geometry=geometry, location=label, resolution_status=resolution["status"], crs=crs)
            req.previous_agent_outputs.pop("location_resolution_problem", None)
        except PlaceResolutionProblem as exc:
            req.spatial_context.geometry = None
            slots.pop("reference_geometry", None)
            slots["resolution_status"] = exc.code
            req.previous_agent_outputs["location_resolution_problem"] = {"status": "NEEDS_CLARIFICATION" if exc.status == "NEEDS_USER_INPUT" else "BLOCKED", "error_code": exc.code, "summary": str(exc), "location_candidates": exc.candidates}

    state_spatial_context = req.spatial_context.model_dump() if req.spatial_context else state.get("spatial_context")
    context_state = dict(state)
    context_state["spatial_context"] = state_spatial_context
    req.query_execution_context = _build_query_execution_context(context_state, slots, ctx_res, plan_dict)
    if req.spatial_context and req.spatial_context.location_resolution:
        req.query_execution_context.provenance["location_resolution"] = req.spatial_context.location_resolution
    req.query_execution_context = validate_execution_context(req.query_execution_context)

    from services.orchestrator.execution_validator import project_execution_decision
    project_execution_decision(req.query_execution_context, task_plan)

    req.task_plan = task_plan
    req.agent_name = task_plan.primary_agent
    
    return {
        "agent_request": req, 
        "task_plan": task_plan.model_dump(),
        "query_execution_context": req.query_execution_context.model_dump(mode="json"),
        "status": AgentStatus.PLAN_CREATED,
        "state_history": log_transition(AgentStatus.CONTEXT_RESOLVED, AgentStatus.PLAN_CREATED),
        "extracted_slots": slots,
        "spatial_context": state_spatial_context
    }

async def execute_agent_node(state: OrchestratorState) -> OrchestratorState:
    logger.info("LangGraph: Executing Agent", task_id=state["task_id"])
    req = state["agent_request"]
    req.previous_agent_outputs["graph_context"] = state.get("graph_context", {})
    req.previous_agent_outputs["data_discovery_result"] = state.get("data_discovery_result", {})

    if req.previous_agent_outputs.get("location_resolution_problem") and not (
        _looks_like_standard_rag_query(state.get("query", ""))
        or _looks_like_legal_rag_query(state.get("query", ""))
        or _looks_like_no_evidence_document_query(state.get("query", ""))
        or bool(_requested_notice_families(state.get("query", "")))
    ):
        return _place_lookup_update(state, req.previous_agent_outputs["location_resolution_problem"], "place_lookup")

    if req.agent_name == "ClarificationAgent":
        route_plan = state.get("task_plan") or {}
        extracted_slots = state.get("extracted_slots") or req.previous_agent_outputs.get("extracted_slots") or {}
        qec_payload = req.query_execution_context.model_dump(mode="json") if req.query_execution_context else {}
        qec_slots = qec_payload.get("slots", {}) if isinstance(qec_payload, dict) else {}
        derived_concept = (
            route_plan.get("derived_concept") if isinstance(route_plan, dict) else None
        ) or qec_slots.get("derived_concept") or qec_slots.get("concept_id")
        unresolved = []
        if isinstance(route_plan, dict):
            unresolved = route_plan.get("unresolved_slots") or []
        blockers = []
        if req.query_execution_context:
            blockers = req.query_execution_context.blockers or []
        summary = "추가 정보가 필요합니다."
        if unresolved:
            labels = {"location": "기준 위치", "location_text": "기준 위치", "reference_geometry": "확인 가능한 기준점 또는 영역",
                      "distance_m": "검색 반경", "target_term": "조회할 대상", "target_features": "조회할 객체 종류"}
            summary = "다음 항목을 확인해 주세요: " + ", ".join(labels.get(str(item), "분석 조건") for item in unresolved)
        elif blockers:
            summary = "요청에 맞는 실행 계획을 확정하지 못했습니다. 조회할 대상과 원하는 작업을 구체적으로 알려 주세요. 공간 검색은 실행하지 않았습니다."
        agent_result = AgentResult(
            task_id=req.task_id,
            trace_id=req.trace_id,
            agent_name="ClarificationAgent",
            agent_version="orchestrator-clarification-gate",
            status=AgentStatus.NEEDS_CLARIFICATION,
            error_code=PlanStatus.NEEDS_USER_INPUT.value,
            summary=summary,
            answer_text=summary,
            structured_result={
                "analysis_type": route_plan.get("analysis_type") if isinstance(route_plan, dict) else None,
                "normalization": state.get("norm_result") or {},
                "extracted_slots": extracted_slots,
                "derived_concept_mapping": {
                    "derived_concept": derived_concept,
                    "mapping_source": "query_execution_context",
                    "candidate_canonical_terms": (state.get("norm_result") or {}).get("canonical_terms", []),
                },
                "query_execution_context": qec_payload,
                "unresolved_slots": unresolved,
                "blockers": blockers,
                "route_plan": route_plan,
            },
            clarification_questions=[summary],
            warnings=["ClarificationAgent is a terminal state, not a dynamically dispatched executable agent."],
            provenance={"clarification_gate": "services.orchestrator.graph.execute_agent_node"},
        )
        return {
            "agent_result": agent_result,
            "norm_result": state.get("norm_result"),
            "normalization_debug": state.get("normalization_debug"),
            "extracted_slots": extracted_slots,
            "query_execution_context": qec_payload,
            "task_plan": route_plan,
            "status": AgentStatus.NEEDS_CLARIFICATION,
            "state_history": log_transition(AgentStatus.PLAN_CREATED, AgentStatus.NEEDS_CLARIFICATION, reason="Clarification terminal state")
        }

    from services.orchestrator.execution_validator import validate_agent_execution
    from services.orchestrator.agent_execution_gate import blocked_agent_result
    import asyncio
    qec = await asyncio.to_thread(validate_agent_execution, req, req.agent_name)
    if not is_execution_authorized(qec):
        agent_result = blocked_agent_result(req, req.agent_name, qec)
        return {"agent_result": agent_result, "status": agent_result.status,
                "query_execution_context": qec.model_dump(mode="json"),
                "task_plan": qec.route_plan,
                "state_history": log_transition(AgentStatus.PLAN_CREATED, agent_result.status, reason="Execution contract blocked")}
    if qec.context.get("contract_scope") == "execution":
        req.query_execution_context = qec

    # Revalidate source identity at dispatch, including resumed plans.
    if req.spatial_context and req.spatial_context.place_id:
        try:
            import asyncio

            await asyncio.to_thread(resolve_location, state["query"], req.spatial_context.model_dump())
        except PlaceResolutionProblem as exc:
            return _place_lookup_update(state, {"status": "NEEDS_CLARIFICATION" if exc.status == "NEEDS_USER_INPUT" else "BLOCKED", "error_code": exc.code, "summary": str(exc), "location_candidates": exc.candidates})
    
    try:
        # Dynamic Dispatch via Registry
        # The Orchestrator no longer hardcodes any agent imports!
        execute_func = registry.get_execute_function(req.agent_name)
        
        if not execute_func:
            raise ValueError(f"Agent '{req.agent_name}' has no entry_point or failed to load.")
            
        agent_result = await execute_func(req)
            
        if agent_result.status == AgentStatus.NEEDS_CLARIFICATION:
            return {
                "agent_result": agent_result,
                "status": AgentStatus.NEEDS_CLARIFICATION,
                "state_history": log_transition(AgentStatus.PLAN_CREATED, AgentStatus.NEEDS_CLARIFICATION)
            }
            
        return {
            "agent_result": agent_result,
            "status": AgentStatus.RESULTS_AGGREGATED,
            "state_history": log_transition(AgentStatus.PLAN_CREATED, AgentStatus.RESULTS_AGGREGATED)
        }
    except Exception as e:
        logger.error("Agent execution failed", error=str(e), exc_info=True)
        return {
            "status": AgentStatus.FAILED,
            "error_message": str(e),
            "state_history": log_transition(AgentStatus.PLAN_CREATED, AgentStatus.FAILED, error_code="EXEC_ERR")
        }

async def validate_node(state: OrchestratorState) -> OrchestratorState:
    """결과 검증 및 Human-in-the-Loop 결정"""
    logger.info("LangGraph: Validating Results", task_id=state["task_id"])
    result = state["agent_result"]
    
    val_payload = result.validation_payload or {}
    graph_context = state.get("graph_context") or {}
    discovery = state.get("data_discovery_result") or {}
    graph_paths = graph_context.get("graph_paths", []) if isinstance(graph_context, dict) else []
    provenance = result.provenance or {}
    graph_provenance_ok = bool(provenance.get("graph_nodes") or graph_context.get("provenance")) if isinstance(graph_context, dict) else False
    val_payload["graph_validation"] = {
        "graph_path_count": len(graph_paths),
        "provenance_present": graph_provenance_ok,
        "status": "PASS" if graph_provenance_ok or not graph_context else "PENDING_GRAPH_PROVENANCE"
    }
    agent_family = _agent_family(result.agent_name)
    qec_payload = state.get("query_execution_context") or {}
    qec_readiness = qec_payload.get("readiness") if isinstance(qec_payload, dict) else None
    if agent_family in {"time_series", "time_series_forecast"}:
        data_status = "READY" if qec_readiness == PlanStatus.EXECUTION_READY.value else "PENDING_TIME_SERIES_DATA"
    else:
        data_status = "READY" if discovery.get("can_execute_spatial_query") else "PENDING_DATA_OR_GEOMETRY"
    val_payload["data_discovery_validation"] = {
        "execution_level": discovery.get("execution_level", "UNKNOWN"),
        "spatial_query_allowed": discovery.get("can_execute_spatial_query", False),
        "spatial_edges_allowed": discovery.get("can_verify_spatial_edges", False),
        "status": data_status,
    }
    val_payload["validation_agent"] = validate_orchestration(
        graph_context,
        discovery,
        result.provenance,
    )
    result.validation_payload = val_payload
    
    # 실제 검증 로직 구현
    is_valid = True
    reasons = []
    if agent_family == "time_series":
        ts_valid, ts_reasons, ts_payload = _validate_time_series_result(result)
        val_payload["time_series_validation"] = ts_payload
        if not ts_valid:
            is_valid = False
            reasons.extend(ts_reasons)
    elif agent_family == "time_series_forecast":
        fc_valid, fc_reasons, fc_payload = _validate_forecast_result(result)
        val_payload["forecast_validation"] = fc_payload
        if not fc_valid:
            is_valid = False
            reasons.extend(fc_reasons)
    
    # 1. 객체 수 검증
    count = result.structured_result.get("count", 0)
    count = result.structured_result.get("count", 0) if isinstance(result.structured_result, dict) else 0
    if agent_family == "spatial" and count == 0:
        # Empty spatial results are valid and must still produce the search
        # buffer so the user can verify the requested area on the map.
        reasons.append("No features found in the requested area.")
        
    # 2. CRS 검증 (GeoJSON 내 좌표계가 EPSG:4326인지 대략적 확인)
    # 실제로는 좌표 범위를 체크 (-180~180, -90~90) 하거나 
    # 에이전트가 돌려준 메타데이터 확인
    
    if not is_valid:
        logger.warning("결과 검증 실패", reasons=reasons)
        return {
            "status": AgentStatus.WAITING_FOR_REVIEW,
            "error_message": "결과 검증 실패: " + " | ".join(reasons),
            "state_history": log_transition(AgentStatus.RESULTS_AGGREGATED, AgentStatus.WAITING_FOR_REVIEW, reason=" | ".join(reasons))
        }
        
    return {
        "status": AgentStatus.MAP_REPORT_GENERATING,
        "state_history": log_transition(AgentStatus.RESULTS_AGGREGATED, AgentStatus.MAP_REPORT_GENERATING)
    }

async def map_report_node(state: OrchestratorState) -> OrchestratorState:
    """최종 MapLayer 및 응답 패키징"""
    logger.info("LangGraph: Generating Map & Report", task_id=state["task_id"])
    result = state["agent_result"]
    external_requirement = _external_data_requirement_from_state(state)

    plan = state.get("task_plan")
    analysis_type = ""
    if isinstance(plan, dict):
        analysis_type = str(plan.get("analysis_type") or "")
    elif plan is not None:
        analysis_type = str(getattr(plan, "analysis_type", "") or "")
    if analysis_type in {"document_search", "rag.document_search", "graph_scoped_rag"} and not external_requirement:
        structured = result.structured_result or {}
        evidence_bundle = result.evidence_bundle
        quality_metrics = _quality_metrics_from_state(state, fast_path="document_search_compact")
        final_dict = {
            "task_id": result.task_id,
            "trace_id": result.trace_id,
            "agent_name": result.agent_name,
            "agent_version": result.agent_version,
            "status": result.status,
            "error_code": result.error_code,
            "summary": result.summary,
            "answer_text": result.answer_text or result.summary or "No document answer was generated.",
            "structured_result": {
                "retrieved_count": structured.get("retrieved_count"),
                "documents": structured.get("documents", [])[:3] if isinstance(structured.get("documents"), list) else [],
                "citations": structured.get("citations", [])[:3] if isinstance(structured.get("citations"), list) else [],
                "evidence_candidate_summary": structured.get("evidence_candidate_summary"),
                "quality_metrics": quality_metrics,
            },
            "evidence_bundle": evidence_bundle.model_dump(mode="json") if hasattr(evidence_bundle, "model_dump") else {},
            "orchestrator_v2": {
                "graph_context": state.get("graph_context", {}),
                "data_discovery_result": state.get("data_discovery_result", {}),
                "route_plan": state.get("task_plan", {}),
                "query_execution_context": state.get("query_execution_context", {}),
                "embedding_independent": True,
                "fast_path": "document_search_compact",
                "quality_metrics": quality_metrics,
            },
            "claims": [{
                "claim_id": f"claim:{result.task_id}:summary",
                "text": result.answer_text or result.summary or "",
                "evidence_ids": [],
            }],
            "task_results": [{
                "task_id": result.task_id,
                "agent_name": result.agent_name,
                "status": result.status,
                "summary": result.summary,
                "provenance_keys": sorted((result.provenance or {}).keys()),
            }],
            "contract_version": "geollm.execution.v1",
            "request_id": state.get("task_id"),
        }
        _record_query_quality_issues(state, final_dict)
        return {
            "final_dict": final_dict,
            "status": result.status,
            "state_history": log_transition(AgentStatus.MAP_REPORT_GENERATING, result.status),
        }
    
    final_dict = result.model_dump(mode="json")
    quality_metrics = _quality_metrics_from_state(state)
    final_dict["contract_version"] = final_dict.get("contract_version") or "geollm.execution.v1"
    final_dict["request_id"] = final_dict.get("request_id") or state.get("task_id")
    final_dict["answer_text"] = final_dict.get("answer_text") or result.answer_text or result.summary or "분석 결과를 생성하지 못했습니다."
    
    final_dict.setdefault("structured_result", {})
    final_dict["structured_result"]["quality_metrics"] = quality_metrics

    if external_requirement:
        final_dict["external_data_requirement"] = external_requirement
        final_dict["answer_text"] = (
            "현재 로컬 데이터와 RAG만으로는 해당 일정을 확정할 수 없습니다. "
            f"{external_requirement['domain']} 공식 외부 데이터 연동이 필요하며, "
            "웹 검색은 수행하지 않았고 임의 날짜도 생성하지 않았습니다."
        )
        final_dict.setdefault("structured_result", {})
        final_dict["structured_result"]["requires_external_api"] = True
        final_dict["structured_result"]["external_data_requirement"] = external_requirement
        final_dict["structured_result"]["api_params"] = {
            "domain": external_requirement["domain"],
            "recommended_sources": external_requirement["recommended_sources"],
        }

    req = state.get("agent_request")
    if req and hasattr(req, "parsed_intent") and req.parsed_intent:
        final_dict["intent"] = req.parsed_intent.model_dump(mode="json") if hasattr(req.parsed_intent, "model_dump") else req.parsed_intent
    
    if result.agent_name == "spatial-analysis-agent":
        layer_spec = convert_to_map_layer(result)
        if layer_spec:
            final_dict["map_layer"] = layer_spec.model_dump()
            final_dict["map_layers"] = [layer_spec.model_dump()]
            final_dict["map_layers"].extend(layer_spec.metadata.get("overlay_layers", []))
            final_dict["features"] = layer_spec.inline_geojson

            object_features = [
                f for f in (layer_spec.inline_geojson or {}).get("features", [])
                if not (f.get("properties", {}) or {}).get("is_buffer")
            ]
            if not final_dict.get("spatial_result_summary"):
                final_dict["spatial_result_summary"] = {
                "feature_count": len(object_features),
                "display_feature_count": layer_spec.feature_count,
                "result_reference": layer_spec.layer_id,
                }
            final_dict.setdefault("spatial_feature_evidence", [
                {
                    "evidence_id": f"spatial:{result.task_id}:{idx}",
                    "evidence_type": "spatial_feature",
                    "summary": (feature.get("properties", {}) or {}).get("name") or (feature.get("properties", {}) or {}).get("feature_name") or "spatial feature",
                    "source_ref": layer_spec.layer_id,
                    "data": {
                        "properties": feature.get("properties", {}),
                        "geometry_type": (feature.get("geometry") or {}).get("type"),
                    },
                }
                for idx, feature in enumerate(object_features[:100])
            ])

    # 동적 교통 및 사고 전문 agent는 근거 기반 GeoJSON을 직접 반환한다.
    # S-101 결과와 섞지 않고 별도 map layer로 노출한다.
    structured = result.structured_result or {}
    agent_family = _agent_family(result.agent_name)
    if agent_family == "time_series":
        final_dict["time_series_result"] = {
            "status": structured.get("status"),
            "dataset_id": structured.get("dataset_id"),
            "source_path": structured.get("source_path"),
            "station_id": structured.get("station_id"),
            "time_range": structured.get("time_range"),
            "metrics": structured.get("metrics") or result.metrics,
            "anomalies": structured.get("anomalies", []),
            "sample": structured.get("sample", []),
        }
    elif agent_family == "time_series_forecast":
        final_dict["forecast_result"] = {
            "status": structured.get("status"),
            "method": structured.get("method"),
            "dataset_id": structured.get("dataset_id"),
            "station_id": structured.get("station_id"),
            "source_path": structured.get("source_path"),
            "confidence_level": structured.get("confidence_level"),
            "horizon_steps": structured.get("horizon_steps"),
            "model": structured.get("model"),
            "forecast": structured.get("forecast", []),
        }
    if structured.get("dynamic_traffic_geojson"):
        traffic_geojson = structured["dynamic_traffic_geojson"]
        if traffic_geojson.get("type") == "Feature":
            traffic_geojson = {"type": "FeatureCollection", "features": [traffic_geojson]}
        final_dict.setdefault("map_layers", []).append({
            "layer_id": f"{result.task_id}-dynamic-traffic",
            "task_id": result.task_id,
            "title": "Dynamic Traffic",
            "description": "AIS/V-PASS dynamic traffic layer",
            "geometry_type": "GEOMETRY",
            "source_type": "geojson",
            "inline_geojson": traffic_geojson,
            "feature_count": len(traffic_geojson.get("features", [])),
            "metadata": {"layer_role": "dynamic_traffic", "target_dynamic_layers": structured.get("target_dynamic_layers", [])},
        })
    if structured.get("accident_spatial_geojson"):
        accident_geojson = structured["accident_spatial_geojson"]
        if accident_geojson.get("type") == "Feature":
            accident_geojson = {"type": "FeatureCollection", "features": [accident_geojson]}
        final_dict.setdefault("map_layers", []).append({
            "layer_id": f"{result.task_id}-accident",
            "task_id": result.task_id,
            "title": "Accident Spatial Layer",
            "description": "Standardized accident spatial layer",
            "geometry_type": "GEOMETRY",
            "source_type": "geojson",
            "inline_geojson": accident_geojson,
            "feature_count": len(accident_geojson.get("features", [])),
            "metadata": {"layer_role": "accident_overlay", "relation_status": structured.get("accident_feature_relations", [])},
        })
            
    # --- Debug Trace 구성 ---
    debug_trace = {
        "1. 사용자 질의": state.get("query"),
        "2. 질의 정규화": state.get("normalization_debug", []),
        "3. 오케스트레이터 의도분석": state.get("context_result").__dict__ if state.get("context_result") else None,
        "4. 작업계획 수립": state.get("task_plan"),
        "5. 공간쿼리 실행": {
            "도구 호출": [tc.model_dump() if hasattr(tc, "model_dump") else tc for tc in result.tool_calls],
            "쿼리 결과": result.structured_result
        }
    }
    final_dict["debug_trace"] = debug_trace
    final_dict["debug_trace"]["6. Query Quality"] = quality_metrics
    final_dict["orchestrator_v2"] = {
        "graph_context": state.get("graph_context", {}),
        "data_discovery_result": state.get("data_discovery_result", {}),
        "route_plan": state.get("task_plan", {}),
        "query_execution_context": state.get("query_execution_context", {}),
        "embedding_independent": True,
        "quality_metrics": quality_metrics,
        "candidate_trace": state.get("candidate_trace", {}),
    }
    final_dict.setdefault("structured_result", {})
    if isinstance(final_dict["structured_result"], dict):
        final_dict["structured_result"]["candidate_trace_summary"] = _candidate_trace_summary(state.get("candidate_trace"))
    provenance = result.provenance or {}
    evidence_bundle = build_evidence_bundle(
        graph_context=state.get("graph_context") or structured.get("kg_context") or {},
        structured_result=structured if isinstance(structured, dict) else {},
        spatial_feature_evidence=final_dict.get("spatial_feature_evidence", []),
        task_id=result.task_id,
    )
    final_dict["evidence_bundle"] = evidence_bundle.model_dump(mode="json")
    final_dict["spatial_feature_evidence"] = final_dict["evidence_bundle"]["spatial_feature_evidence"]
    final_dict["spatial_layer_evidence"] = final_dict["evidence_bundle"]["spatial_layer_evidence"]
    final_dict["accident_relation_evidence"] = final_dict["evidence_bundle"]["accident_relation_evidence"]
    final_dict["regulatory_evidence"] = final_dict["evidence_bundle"]["regulatory_evidence"]
    final_dict["rag_evidence"] = final_dict["evidence_bundle"]["rag_evidence"]
    final_dict["kg_provenance"] = final_dict["evidence_bundle"]["kg_provenance"]
    final_dict.setdefault("claims", [
        {
            "claim_id": f"claim:{result.task_id}:summary",
            "text": final_dict["answer_text"],
            "evidence_ids": [
                item.get("evidence_id")
                for item in final_dict.get("spatial_feature_evidence", [])[:10]
                if isinstance(item, dict) and item.get("evidence_id")
            ],
        }
    ])
    final_dict.setdefault("task_results", [{
        "task_id": result.task_id,
        "agent_name": result.agent_name,
        "status": result.status,
        "summary": result.summary,
        "provenance_keys": sorted(provenance.keys()),
    }])
    
    _record_query_quality_issues(state, final_dict)
    return {
        "final_dict": final_dict,
        "status": result.status,
        "state_history": log_transition(AgentStatus.MAP_REPORT_GENERATING, result.status)
    }

async def audit_log_node(state: OrchestratorState) -> OrchestratorState:
    """DB에 실행 상태와 슬롯 추출 결과를 저장하는 Audit Node"""
    logger.info("LangGraph: Saving Audit Log", task_id=state["task_id"])
    try:
        import psycopg2
        import os
        import json
        
        POSTGIS_URL = os.environ.get("POSTGIS_URL", "")
        conn = psycopg2.connect(POSTGIS_URL)
        conn.autocommit = True
        cur = conn.cursor()
        
        task_id = state.get("task_id", "")
        original_query = state.get("query", "")
        normalized_query = state.get("normalized_query", "")
        
        ctx = state.get("context_result")
        
        # ctx can be a dict or an object depending on serialization state
        if isinstance(ctx, dict):
            resolved_intent = ctx.get("selected_context", None)
        else:
            resolved_intent = ctx.selected_context if ctx and hasattr(ctx, "selected_context") else None
            
        task_plan = state.get("task_plan")
        if isinstance(task_plan, dict):
            primary_agent = task_plan.get("primary_agent", None)
            extracted_slots = task_plan.get("slots", {})
        else:
            primary_agent = task_plan.primary_agent if task_plan else None
            extracted_slots = task_plan.slots if task_plan and hasattr(task_plan, "slots") else {}
            
        status = state.get("status", "")
        
        insert_sql = """
            INSERT INTO marine_geo.orchestrator_logs 
            (task_id, original_query, normalized_query, resolved_intent, primary_agent, extracted_slots, status)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (task_id) DO UPDATE SET
                status = EXCLUDED.status,
                extracted_slots = EXCLUDED.extracted_slots
        """
        cur.execute(insert_sql, (
            task_id,
            original_query,
            normalized_query,
            resolved_intent,
            primary_agent,
            json.dumps(extracted_slots, ensure_ascii=False),
            status
        ))
        cur.close()
        conn.close()
        logger.info("Audit log saved to marine_geo.orchestrator_logs")
    except Exception as e:
        logger.error(f"Failed to save audit log: {e}")
        
    return state

# ----------------- Conditional Edges -----------------

def check_intent_parsed(state: OrchestratorState) -> str:
    if state.get("query_contract_blocked") or state.get('source_mapping_handled') or state.get('selected_feature_handled') or state.get('public_catalogue_handled') or state.get('dataset_information_handled'):
        return "query_contract_stop"
    # A recognized public layer must not route a mixed private-data request
    # around policy validation into location resolution or spatial execution.
    if _looks_like_policy_block_query(str(state.get("query") or "")):
        return "fast_spatial_or_traffic_block"
    from services.orchestrator.request_obligations import required_outputs
    if 'data_processing_provenance' in required_outputs(state.get('query', '')):
        return 'fast_dataset_evidence_answer'
    from services.orchestrator.request_semantics import permits_document_answer
    from services.orchestrator.pipeline_diagnostics import diagnostic_request
    if diagnostic_request(state.get('query')):
        return "fast_pipeline_diagnostic"
    if state["status"] == AgentStatus.NEEDS_CLARIFICATION:
        return "needs_clarification"
    original_query = str(state.get("query", "") or "")
    query = " ".join(str(item or "") for item in [original_query, state.get("normalized_query", "")])
    # Normalization can remove the sentence-final "란/이란" marker. Preserve
    # the original definition intent before testing combined text for external
    # tide/weather keywords.
    if _looks_like_definition_question(original_query):
        return "fast_definition_answer"
    from services.orchestrator.request_semantics import requires_execution
    if not requires_execution(original_query) and re.search(r'정의|어떤\s*객체|속성|허용\s*기하|\b(?:definition|what is|attributes?)\b', original_query, re.I):
        # Exact lookup is only an optimization. A missing exact binding must
        # continue through the existing Standard RAG agent, not fail or become
        # a spatial lookup merely because a layer name appears in the query.
        if _exact_s101_feature_match(query) or _exact_s100_s101_relation_match(query):
            return "fast_document_answer"
        return "create_plan"
    if _looks_like_navigation_risk_analysis(query):
        return "fast_document_answer"
    if _should_fast_external_requirement(query):
        return "fast_external_data_requirement"
    if not _looks_like_dataset_evidence_query(original_query):
        if _looks_like_sea_parting_query(original_query) and re.search(r'예측|시간|시각|언제|일정', original_query):
            return "fast_spatial_or_traffic_block"
    if _should_fast_execute_s101_hazard_radius(state):
        return "fast_s101_hazard_radius_execute"
    if _should_fast_execute_s101_nearest_feature(state):
        return "fast_s101_nearest_feature_execute"
    if _should_fast_execute_requested_spatial_layer(state):
        return "fast_requested_spatial_layer_execute"
    if _should_fast_execute_accident_spatial_history(state):
        return "fast_accident_spatial_history_lookup"
    if _should_fast_execute_accident_event_lookup(state):
        return "fast_accident_event_lookup"
    if _looks_like_dataset_evidence_query(query):
        return "fast_dataset_evidence_answer"
    if permits_document_answer(original_query) and (_looks_like_legal_rag_query(query) or _looks_like_no_evidence_document_query(query) or _requested_notice_families(query)):
        return "fast_document_answer"
    if _looks_like_place_lookup(state.get("query", "")) or _looks_like_known_place_search(state.get("query", ""), state):
        return "fast_place_lookup"
    if _should_fast_execute_traffic_query(state):
        return "fast_dynamic_traffic_execute"
    if _should_fast_spatial_or_traffic_block(state):
        return "fast_spatial_or_traffic_block"
    if (
        _exact_s101_feature_match(query)
        or _exact_s100_s101_relation_match(query)
    ) and _contract_ready_any(
        state,
        route="STANDARD_RAG",
        capability_ids=["tool.graph_scoped_rag", "resolver.s101_feature_dictionary"],
    ):
        return "fast_document_answer"
    if _looks_like_time_series_query(query):
        return "create_plan"
    if _looks_like_standard_rag_query(query):
        return "create_plan"
    return "resolve_context"

def check_graph_rag_next(state: OrchestratorState) -> str:
    query = state.get("normalized_query") or state.get("query", "")
    if _looks_like_standard_rag_query(query):
        return "resolve_context"
    return "data_discovery"

def check_context_resolved(state: OrchestratorState) -> str:
    if state["status"] == AgentStatus.BLOCKED:
        return "blocked"
    if state["status"] == AgentStatus.NEEDS_CLARIFICATION:
        return "needs_clarification"
    return "create_plan"

def check_execution_status(state: OrchestratorState) -> str:
    if state["status"] == AgentStatus.FAILED:
        return "failed"
    if state["status"] in {AgentStatus.BLOCKED, AgentStatus.NEEDS_CLARIFICATION} and _external_data_requirement_from_state(state):
        return "external_data_report"
    if state["status"] == AgentStatus.BLOCKED:
        return "blocked"
    if state["status"] == AgentStatus.NEEDS_CLARIFICATION:
        return "needs_clarification"
    plan = state.get("task_plan")
    analysis_type = ""
    if isinstance(plan, dict):
        analysis_type = str(plan.get("analysis_type") or "")
    elif plan is not None:
        analysis_type = str(getattr(plan, "analysis_type", "") or "")
    if analysis_type in {"document_search", "rag.document_search", "graph_scoped_rag"}:
        return "map_report"
    return "validate"

def check_validation_status(state: OrchestratorState) -> str:
    if state["status"] == AgentStatus.WAITING_FOR_REVIEW:
        # approval_granted 값이 들어왔는지 확인 (Resume 상황)
        if state.get("approval_granted") is True:
            return "map_report"
        return "review" # Interrupt point
    return "map_report"

def check_after_map_report(state: OrchestratorState) -> str:
    if os.environ.get("FAST_RAG_SKIP_AUDIT", "true").lower() in {"1", "true", "yes", "on"}:
        plan = state.get("task_plan")
        analysis_type = ""
        if isinstance(plan, dict):
            analysis_type = str(plan.get("analysis_type") or "")
        elif plan is not None:
            analysis_type = str(getattr(plan, "analysis_type", "") or "")
        if analysis_type in {"document_search", "rag.document_search", "graph_scoped_rag"}:
            return "end"
    return "audit_log"

# ----------------- Graph Builder -----------------

async def verify_output_obligations_node(state: OrchestratorState) -> dict:
    from services.orchestrator.request_obligations import audit_outputs, required_outputs
    final = state.get('final_dict')
    if not isinstance(final, dict):
        # Legacy routes serialize agent_result at the stream boundary. LangGraph
        # rejects an empty update, even when this request has no output obligations.
        if not required_outputs(state.get('query', '')):
            return {'status': state['status']}
        agent_result = state.get('agent_result')
        if hasattr(agent_result, 'model_dump'):
            final = agent_result.model_dump(mode='json')
        elif isinstance(agent_result, dict):
            final = dict(agent_result)
        else:
            return {'status': state['status']}
        _attach_candidate_trace(state, final)
    final = audit_outputs(state.get('query', ''), final)
    _attach_candidate_trace(state, final)
    # Graph state retains its enum contract; JSON serialization happens at the API boundary.
    return {'final_dict': final, 'status': AgentStatus(final.get('status', state.get('status')))}

def build_orchestrator_graph():
    workflow = StateGraph(OrchestratorState)
    
    # Add Nodes
    workflow.add_node("parse_intent", parse_intent_node)
    workflow.add_node("verify_output_obligations", verify_output_obligations_node)
    workflow.add_node("fast_pipeline_diagnostic", fast_pipeline_diagnostic_node)
    workflow.add_node("fast_definition_answer", fast_definition_answer_node)
    workflow.add_node("fast_document_answer", fast_document_answer_node)
    workflow.add_node("fast_dataset_evidence_answer", fast_dataset_evidence_answer_node)
    workflow.add_node("fast_external_data_requirement", fast_external_data_requirement_node)
    workflow.add_node("fast_spatial_or_traffic_block", fast_spatial_or_traffic_block_node)
    workflow.add_node("fast_s101_hazard_radius_execute", fast_s101_hazard_radius_execute_node)
    workflow.add_node("fast_dynamic_traffic_execute", fast_dynamic_traffic_execute_node)
    workflow.add_node("fast_s101_nearest_feature_execute", fast_s101_nearest_feature_execute_node)
    workflow.add_node("fast_requested_spatial_layer_execute", fast_requested_spatial_layer_execute_node)
    workflow.add_node("fast_accident_spatial_history_lookup", fast_accident_spatial_history_lookup_node)
    workflow.add_node("fast_accident_event_lookup", fast_accident_event_lookup_node)
    workflow.add_node("fast_place_lookup", fast_place_lookup_node)
    workflow.add_node("graph_rag", graph_rag_node)
    workflow.add_node("data_discovery", data_discovery_node)
    workflow.add_node("resolve_context", resolve_context_node)
    workflow.add_node("create_plan", create_plan_node)
    workflow.add_node("execute_agent", execute_agent_node)
    workflow.add_node("validate_results", validate_node)
    workflow.add_node("map_report", map_report_node)
    workflow.add_node("audit_log", audit_log_node)
    
    # Entry Point
    workflow.set_entry_point("parse_intent")
    
    # Add Edges
    workflow.add_conditional_edges(
        "parse_intent",
        check_intent_parsed,
        {
            "needs_clarification": "audit_log",
            "query_contract_stop": "verify_output_obligations",
            "fast_pipeline_diagnostic": "fast_pipeline_diagnostic",
            "fast_definition_answer": "fast_definition_answer",
            "fast_external_data_requirement": "fast_external_data_requirement",
            "fast_document_answer": "fast_document_answer",
            "fast_dataset_evidence_answer": "fast_dataset_evidence_answer",
            "fast_spatial_or_traffic_block": "fast_spatial_or_traffic_block",
            "fast_s101_hazard_radius_execute": "fast_s101_hazard_radius_execute",
            "fast_dynamic_traffic_execute": "fast_dynamic_traffic_execute",
            "fast_s101_nearest_feature_execute": "fast_s101_nearest_feature_execute",
            "fast_requested_spatial_layer_execute": "fast_requested_spatial_layer_execute",
            "fast_accident_spatial_history_lookup": "fast_accident_spatial_history_lookup",
            "fast_accident_event_lookup": "fast_accident_event_lookup",
            "fast_place_lookup": "fast_place_lookup",
            "create_plan": "create_plan",
            "resolve_context": "graph_rag"
        }
    )
    for terminal_node in ("fast_definition_answer", "fast_pipeline_diagnostic", "fast_external_data_requirement",
                          "fast_document_answer", "fast_dataset_evidence_answer", "fast_spatial_or_traffic_block",
                          "fast_s101_hazard_radius_execute", "fast_dynamic_traffic_execute", "fast_s101_nearest_feature_execute",
                          "fast_requested_spatial_layer_execute", "fast_accident_spatial_history_lookup",
                          "fast_accident_event_lookup", "fast_place_lookup"):
        workflow.add_edge(terminal_node, "verify_output_obligations")
    workflow.add_conditional_edges("graph_rag", check_graph_rag_next, {
        "data_discovery": "data_discovery",
        "resolve_context": "resolve_context",
    })
    workflow.add_edge("data_discovery", "resolve_context")
    workflow.add_conditional_edges("resolve_context", check_context_resolved, {
        "blocked": "audit_log", 
        "needs_clarification": "audit_log",
        "create_plan": "create_plan"
    })
    workflow.add_edge("create_plan", "execute_agent")
    workflow.add_conditional_edges("execute_agent", check_execution_status, {"failed": "audit_log", "blocked": "audit_log", "needs_clarification": "audit_log", "external_data_report": "map_report", "map_report": "map_report", "validate": "validate_results"})
    
    # 검증 결과에 따라 검토 대기 또는 지도 보고서 생성으로 분기
    workflow.add_conditional_edges("validate_results", check_validation_status, {
        "review": "audit_log", # 일단 그래프 실행 종료 (상태 유지). 재호출 시 Resume 됨
        "map_report": "map_report"
    })
    
    workflow.add_conditional_edges("map_report", check_after_map_report, {
        "audit_log": "audit_log",
        "end": "verify_output_obligations",
    })
    workflow.add_edge("audit_log", "verify_output_obligations")
    workflow.add_edge("verify_output_obligations", END)
    
    # 체크포인터를 연결하여 HITL(Human-in-the-Loop) 완벽 지원
    checkpointer = MemorySaver()
    return workflow.compile(checkpointer=checkpointer)

# 컴파일된 그래프 싱글톤
orchestrator_graph = build_orchestrator_graph()
