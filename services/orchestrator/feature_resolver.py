import os
import yaml
import json
from shared.observability.logger import get_logger

logger = get_logger("orchestrator.feature_resolver")

class FeatureResolver:
    def __init__(self):
        self.marine_terms = {}
        self.aliases_map = {}
        self.feature_to_nftc_map = {}
        self.catalogue_code_candidates = {}
        self.catalogue_features = set()
        self.feature_policies = {}
        self.load_dictionary()

    def load_dictionary(self):
        object_dict_path = os.path.join(os.path.dirname(__file__), "..", "..", "data", "marine_object_dictionary.yaml")
        s101_feature_path = os.path.join(os.path.dirname(__file__), "..", "..", "data", "s101_feature_dictionary.yaml")
        catalog_path = os.path.join(os.path.dirname(__file__), "..", "..", "data", "s101_catalogue.json")

        # 1. Load Marine Object Dictionary (NLU -> Canonical)
        if os.path.exists(object_dict_path):
            try:
                with open(object_dict_path, "r", encoding="utf-8") as f:
                    data = yaml.safe_load(f)
                    if data and "marine_objects" in data:
                        for key, term_info in data["marine_objects"].items():
                            self.aliases_map[key] = key
                            for alias in term_info.get("aliases", []):
                                self.aliases_map[alias] = key
                logger.info(f"FeatureResolver loaded Marine Object Dictionary from {object_dict_path}")
            except Exception as e:
                logger.error("Failed to load Marine Object Dictionary", error=str(e))

        # 2. Load S-101 Feature Dictionary (Canonical -> Features)
        if os.path.exists(s101_feature_path):
            try:
                with open(s101_feature_path, "r", encoding="utf-8") as f:
                    data = yaml.safe_load(f)
                    if data and "s101_features" in data:
                        self.marine_terms = data["s101_features"]
                    if data and "feature_policies" in data:
                        self.feature_policies = data["feature_policies"]
                logger.info(f"FeatureResolver loaded S-101 Feature Dictionary from {s101_feature_path}")
            except Exception as e:
                logger.error("Failed to load S-101 Feature Dictionary", error=str(e))

        # Concept resolution does not know the selected dataset/code namespace.
        # Neither catalogue enumerations nor an unrelated codeinformation table
        # may become physical projection.feature_type_code filters here.
        self._load_catalogue_candidates()

    def _load_catalogue_candidates(self):
        parsed_path = os.path.join(os.path.dirname(__file__), "..", "..", "data", "s101_feature_catalogue_v2_parsed.json")
        try:
            with open(parsed_path, encoding='utf-8') as stream:
                self.catalogue_features = {f['code'] for f in json.load(stream)['features']}
        except (OSError, ValueError, KeyError, TypeError):
            self.catalogue_features = set()
        catalog_path = os.path.join(os.path.dirname(__file__), "..", "..", "data", "s101_catalogue.json")
        if os.path.exists(catalog_path):
            try:
                with open(catalog_path, "r", encoding="utf-8") as f:
                    catalog_data = json.load(f)
                for item in catalog_data:
                    if "name" in item and item.get("nftc") is not None:
                        self.catalogue_code_candidates[item["name"]] = item["nftc"]
            except Exception as ex:
                logger.error("Failed to load local S-101 catalogue", error=str(ex))

    def resolve(self, input_term: str, *, purpose: str = 'execution') -> dict:
        """
        입력된 용어를 기반으로 매칭되는 Marine Term Dictionary 항목을 찾아
        GBENC Feature 및 메타데이터, NFTC 코드를 반환합니다.
        """
        result = {
            "input_term": input_term,
            "canonical_term": input_term,
            "resolved_features": [],
            "selected_feature": None,
            "geometry_types": [],
            "default_query_template": None,
            "risk_context": [],
            "nftc_codes": [],
            "numeric_code_status": "UNBOUND_SOURCE_NAMESPACE",
            "needs_clarification": False
        }

        # 1. Dictionary Lookup (Alias 포함)
        dict_key = self.aliases_map.get(input_term)
        term_info = self.marine_terms.get(dict_key) if dict_key else None

        if not term_info and input_term in self.catalogue_features:
            term_info = {'feature_candidates':[input_term]}
        if not term_info:
            return result

        result["canonical_term"] = term_info.get("canonical_term", input_term)
        result["geometry_types"] = term_info.get("geometry_types", [])
        result["default_query_template"] = term_info.get("default_query_template")
        result["risk_context"] = term_info.get("risk_context", [])

        declared = term_info.get("feature_candidates", [])
        candidates = [c for c in declared if c in self.catalogue_features]
        result['unresolved_feature_candidates'] = [c for c in declared if c not in self.catalogue_features]
        policy = term_info.get("ambiguity_policy", "")

        # A dictionary match is not calibrated answer accuracy.
        if not candidates:
            return result
        result["resolved_features"] = [
            {"feature_name": c, "confidence": None, "source": "dictionary",
             "evaluation_status": "NOT_EVALUATED"} for c in candidates
        ]
        if result['unresolved_feature_candidates'] and purpose != 'document':
            result['needs_clarification'] = True
            result['clarification_question'] = '요청한 객체 후보 중 현재 Feature Catalogue와 연결되지 않은 항목이 있습니다. 대상 범위를 확인해 주세요.'
            result['clarification_options'] = [{'label':c,'value':c} for c in declared]
        elif len(candidates) == 1:
            result["selected_feature"] = candidates[0]
        elif purpose == 'document' or policy == "allow_multiple_candidates":
            result["selection_mode"] = "document_candidates" if purpose == 'document' else "all_candidates"
        else:
            result["needs_clarification"] = True
            result["clarification_question"] = f"'{input_term}' 관련 객체가 여러 개입니다. 사용할 객체를 선택해 주세요."
            result["clarification_options"] = [{"label": c, "value": c} for c in candidates]

        # 3. 매칭된 Feature들의 NFTC 코드 추출
        feature_policies_result = {}
        numeric_candidates = []
        for f in result["resolved_features"]:
            fname = f["feature_name"]
            if fname in self.catalogue_code_candidates:
                numeric_candidates.append({'feature':fname,'code':self.catalogue_code_candidates[fname],
                    'source_ref':'data/s101_catalogue.json','execution_authorized':False,
                    'reason':'Catalogue code is not a selected dataset numeric binding'})
            if fname in self.feature_policies:
                feature_policies_result[fname] = self.feature_policies[fname]

        result["catalogue_code_candidates"] = numeric_candidates
        result["feature_policies"] = feature_policies_result

        return result

feature_resolver = FeatureResolver()
