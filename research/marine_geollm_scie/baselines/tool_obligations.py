"""Observed task/tool mismatch diagnostics, never a plan repair or GOLD oracle.

This bounded check catches a declared spatial task completed with document tools
alone. It does not evaluate every semantic subtask, select references, execute a
replacement call, or change a B3/B4/P0/H branch's frozen plan/validator decision.
"""
import re

SPATIAL_RELATIONS = frozenset({'dwithin', 'within', 'covers', 'intersects', 'touches', 'nearest'})


def spatial_tool_obligation(query, plan):
    query = query if isinstance(query, str) else ''
    plan = plan if isinstance(plan, dict) else {}
    declared = (plan.get('action') == 'search'
                and plan.get('spatial_relation') in SPATIAL_RELATIONS)
    search = bool(re.search(r'\b(?:find|search|locate|list|show|retrieve)\b|찾아|검색|조회|목록|표시|보여', query, re.I))
    spatial = bool(re.search(
        r'\b(?:within|near(?:est)?|closest|intersect\w*|touch\w*|inside|radius|around)\b'
        r'|부근|주변|근처|최근접|가장\s*가까|영역\s*안|항계\s*안|교차|맞닿|반경'
        r'|\d+(?:\.\d+)?\s*(?:km|m|킬로미터|미터)\b', query, re.I))
    # Explicit definition-only wording is not a request to run the operation.
    definition_only = bool(re.search(r'\b(?:definition|meaning|what\s+does)\b|정의|뜻|의미', query, re.I)) and not search
    definition_object = bool(re.search(
        r'\b(?:find|search(?:\s+for)?|retrieve|show)\s+(?:me\s+)?(?:the\s+)?(?:definition|meaning|explanation)\b'
        r'|(?:정의|뜻|의미)(?:를|을)?\s*(?:찾|검색|조회|보여)', query, re.I))
    search_actions = re.findall(r'\b(?:find|search|locate|list|show|retrieve)\b|찾아|검색|조회|목록|표시|보여', query, re.I)
    definition_only = definition_only or (definition_object and len(search_actions) <= 1)
    required = not definition_only and (declared or (search and spatial))
    calls = plan.get('tool_calls')
    calls = calls if isinstance(calls, list) else []
    selected = [index for index, call in enumerate(calls)
                if isinstance(call, dict) and call.get('tool_id') == 'spatial.query']
    missing = required and plan.get('action') not in ('clarify', 'unsupported') and not selected
    return {'version': 'spatial_tool_obligation_v1', 'required': required,
            'source': 'query_and_plan' if declared and search and spatial else 'declared_plan' if declared else 'literal_query',
            'spatial_call_indices': selected,
            'status': 'REQUESTED_SPATIAL_TOOL_MISSING' if missing else 'CHECKED',
            'semantic_correct': None, 'plan_repaired': False,
            'limitations': ['bounded_explicit_spatial_request_check', 'not_full_composite_or_reference_validation']}
