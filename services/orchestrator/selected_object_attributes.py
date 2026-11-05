"""Bind observed S-101 instance values to hash-verified FC owner definitions.

This module performs no DB/model calls and never grants execution permission.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
CATALOGUE = ROOT / 'data/s101_feature_catalogue_v2_parsed.json'
SOURCES = frozenset({'projection.s101_feature_valid', 'projection.s101_feature_current'})


def is_selected_object_query(query):
    from services.orchestrator.request_obligations import requests_selected_feature
    return requests_selected_feature(query)


def requests_selected_attributes(query):
    return bool(is_selected_object_query(query) and re.search(r'속성|값|\battributes?\b|\bvalues?\b|\bproperties\b', str(query), re.I))


def _requested_attributes(query, catalogue):
    """Preserve explicit unknown names; the FC is not a vocabulary filter.

    This extracts literal identifiers, not new attribute mappings or values.
    General requests for all attributes still have no explicit requested name.
    """
    text = str(query)
    found = []
    known = {name.casefold(): name for name in catalogue['attributes']}
    for name in catalogue['attributes']:
        found.extend((m.start(), name) for m in re.finditer(
            r'(?<![A-Za-z0-9_])'+re.escape(name)+r'(?![A-Za-z0-9_])', text, re.I))
    patterns = [
        r'(?:속성(?:값)?|attributes?|property)\s*[=:]\s*([A-Za-z][A-Za-z0-9_]*)',
        r'[\"\'`“‘]([^\"\'`”’]+)[\"\'`”’]\s*(?:의\s*)?(?:속성|실제\s*값|attribute|value)',
        r'(?<![A-Za-z0-9_])([A-Za-z][A-Za-z0-9_]*)(?![A-Za-z0-9_])\s*(?:의\s*)?(?:실제\s*값|속성(?:값)?|actual\s+value|attribute\b)',
        r'\b(?:attribute|property)\s+[\"\'`]?([A-Za-z][A-Za-z0-9_]*)',
    ]
    if re.search(r'속성|값|정의|\b(?:attributes?|properties|values?|definition|FC)\b', text, re.I):
        patterns.append(r'(?<![A-Za-z0-9_])([a-z][A-Za-z0-9]*[A-Z_][A-Za-z0-9_]*)(?![A-Za-z0-9_])')
    feature_names = {name.casefold() for name in catalogue['features']}
    for pattern in patterns:
        for match in re.finditer(pattern, text, 0 if '[A-Z_]' in pattern else re.I):
            name=match.group(1).strip()
            if name.casefold() in feature_names or name.casefold() in {'actual','all','selected','the','of','fc','s101'}:
                continue
            found.append((match.start(1),known.get(name.casefold(),name)))
    result=[]
    for _,name in sorted(found):
        if name not in result:result.append(name)
    return result


def _tag(node):
    return node.tag.rsplit('}', 1)[-1]


def _text(node, name):
    return next((child.text or '' for child in node if _tag(child) == name), '')


def _binding(node):
    ref = next((child.get('ref') for child in node if _tag(child) == 'attribute'), None)
    upper = next((x for x in node.iter() if _tag(x) == 'upper'), None)
    return {'attribute': ref,
            'permitted_values': [x.text for x in node.iter() if _tag(x) == 'value'],
            'lower': next((x.text for x in node.iter() if _tag(x) == 'lower'), '0'),
            'upper': upper.text if upper is not None else None,
            'unbounded': upper is not None and upper.get('infinite') == 'true'}


def verified_catalogue():
    parsed = CATALOGUE.read_bytes()
    meta = json.loads(parsed)['metadata']
    path = (ROOT / meta['source']).resolve()
    if not path.is_relative_to(ROOT.resolve()):
        raise ValueError('FC source outside repository')
    xml = path.read_bytes()
    digest = hashlib.sha256(xml).hexdigest()
    if digest != meta['sha256']:
        raise ValueError('FC XML source hash mismatch')
    root = ET.fromstring(xml)
    if _text(root, 'productId') != 'S-101' or _text(root, 'versionNumber') != meta['versionNumber']:
        raise ValueError('FC product/version mismatch')
    features, attributes = {}, {}
    for node in root.iter():
        kind = _tag(node)
        if kind not in {'S100_FC_FeatureType', 'S100_FC_SimpleAttribute', 'S100_FC_ComplexAttribute'}:
            continue
        code = _text(node, 'code')
        entry = {'code': code, 'name': _text(node, 'name'), 'definition': _text(node, 'definition'),
                 'locator': "//*[local-name()='" + kind + "'][*[local-name()='code' and text()='" + code + "']]"}
        if kind == 'S100_FC_FeatureType':
            entry['bindings'] = {b['attribute']: b for child in node if _tag(child) == 'attributeBinding' for b in [_binding(child)]}
            features[code] = entry
        else:
            entry.update(value_type=_text(node, 'valueType') or 'complex',
                         listed_values=[{'value': _text(v, 'code'), 'label': _text(v, 'label'), 'definition': _text(v, 'definition')}
                                        for v in node.iter() if _tag(v) == 'listedValue'],
                         uom=' '.join(t.strip() for child in node if _tag(child) == 'uom' for t in child.itertext() if t.strip()))
            attributes[code] = entry
    return {'features': features, 'attributes': attributes,
            'source_ref': meta['source'], 'source_sha256': digest,
            'parsed_source_sha256': hashlib.sha256(parsed).hexdigest(), 'version': meta['versionNumber']}


def _value_status(value, attribute, binding):
    if value is None:
        return 'NULL_VALUE', None
    if value == '' or value == []:
        return 'EMPTY_VALUE', None
    values = value if isinstance(value, list) else [value]
    if not binding['unbounded'] and binding['upper'] and len(values) > int(binding['upper']):
        return 'MULTIPLICITY_MISMATCH', None
    kind = attribute['value_type']
    if kind == 'complex':
        return 'COMPLEX_VALUE_UNVERIFIED', None
    if kind == 'enumeration':
        listed = {row['value']: row for row in attribute['listed_values']}
        allowed = binding['permitted_values'] or list(listed)
        if any(isinstance(v, (dict, list, bool)) or str(v) not in allowed or str(v) not in listed for v in values):
            return 'VALUE_OUTSIDE_OWNER_FC', None
        return 'FC_LINKED', [listed[str(v)] for v in values]
    if kind in {'real', 'integer'}:
        try:
            if any(isinstance(v, bool) or not math.isfinite(float(v)) or (kind == 'integer' and float(v) != int(float(v))) for v in values):
                return 'VALUE_TYPE_MISMATCH', None
        except (ValueError, TypeError, OverflowError):
            return 'VALUE_TYPE_MISMATCH', None
    elif kind == 'boolean':
        if any(v not in (True, False, 'true', 'false', '0', '1', 0, 1) for v in values):
            return 'VALUE_TYPE_MISMATCH', None
    elif any(isinstance(v, (dict, list, bool)) for v in values):
        return 'VALUE_TYPE_MISMATCH', None
    return 'FC_LINKED', None


def explain_attributes(row, query, catalogue=None):
    catalogue = verified_catalogue() if catalogue is None else catalogue
    owner = catalogue['features'].get(row['feature_type_name'])
    if not owner:
        raise ValueError('Observed feature is absent from FC')
    values = row.get('attributes')
    if not isinstance(values, dict):
        raise ValueError('Observed attributes must be a mapping')
    requested = _requested_attributes(query, catalogue)
    keys = requested or list(values)
    result = []
    for key in keys:
        binding = owner['bindings'].get(key)
        attribute = catalogue['attributes'].get(key)
        item = {'attribute': key, 'observed_present': key in values, 'observed_value': values.get(key),
                'owner_feature': owner['code'], 'feature_id': row['feature_instance_id']}
        if not binding or not attribute:
            item['status'] = 'ATTRIBUTE_NOT_BOUND_TO_FEATURE'
            item.update(catalogue_attribute_exists=attribute is not None,
                        owner_binding_exists=binding is not None,
                        source_ref=catalogue['source_ref'], source_sha256=catalogue['source_sha256'],
                        owner_locator=owner['locator'],
                        absence_scope='CURRENT_OBJECT_PROPERTIES_AND_PINNED_FC_NOT_ORIGINAL_ENC')
        else:
            status, labels = _value_status(values.get(key), attribute, binding)
            item.update(status=status if key in values else 'ATTRIBUTE_NOT_RECORDED',
                        definition=attribute['definition'], value_type=attribute['value_type'], uom=attribute['uom'],
                        permitted_values=binding['permitted_values'], listed_values=attribute['listed_values'],
                        interpreted_values=labels, multiplicity={k: binding[k] for k in ('lower', 'upper', 'unbounded')},
                        owner_locator=owner['locator'], attribute_locator=attribute['locator'],
                        binding_locator=owner['locator']+"/*[local-name()='attributeBinding'][*[local-name()='attribute' and @ref='"+key+"']]",
                        source_ref=catalogue['source_ref'], source_sha256=catalogue['source_sha256'])
        result.append(item)
    missing_required = [name for name, binding in owner['bindings'].items()
                        if int(binding['lower'] or 0) > 0 and (name not in values or values[name] in (None, '', []))]
    complete = bool(result) and all(item['status'] == 'FC_LINKED' for item in result) and not missing_required
    lines = []
    for item in result:
        if item['status'] == 'ATTRIBUTE_NOT_BOUND_TO_FEATURE':
            current = ('선택 객체의 현재 DB 속성에는 기록되어 있으나' if item['observed_present']
                       else '선택 객체의 현재 DB 속성에 기록되지 않았으며')
            catalogue_status = ('FC 속성 목록에는 있으나 해당 객체 유형과의 연결은 확인되지 않았습니다.'
                                if item['catalogue_attribute_exists'] else '검증한 FC 속성 목록과 해당 객체 유형의 정의에서도 확인되지 않았습니다.')
            lines.append(f"요청 속성 {item['attribute']}: {current} {catalogue_status} 다른 속성값으로 대체하지 않았습니다. 원본 ENC의 미기록 여부나 실세계 값을 확정한 것은 아닙니다.")
            continue
        line = f"{item['attribute']} = {json.dumps(item['observed_value'], ensure_ascii=False)}"
        if item.get('definition'):
            line += ': ' + item['definition']
        if item.get('interpreted_values'):
            line += ' / ' + ', '.join(v['label'] for v in item['interpreted_values'])
        if item.get('uom'):
            line += ' / 단위: ' + item['uom']
        line += ' [' + item['status'] + ']'
        lines.append(line)
    return {'status': 'COMPLETE' if complete else 'PARTIAL', 'source_ref': catalogue['source_ref'],
            'source_sha256': catalogue['source_sha256'], 'parsed_source_sha256': catalogue['parsed_source_sha256'],
            'source_version': catalogue['version'], 'feature_type': owner['code'], 'feature_id': row['feature_instance_id'],
            'feature_definition': owner['definition'], 'feature_locator': owner['locator'],
            'attributes': result, 'missing_required_attributes': missing_required,
            'requested_attributes': requested, 'request_scope': 'EXPLICIT_ATTRIBUTES' if requested else 'RECORDED_ATTRIBUTES',
            'explanation': '\n'.join(lines) or '원천 객체에 기록된 속성값이 없습니다.',
            'client_values_used': False, 'semantic_correctness_verified': False,
            'validation_scope': 'OWNER_BINDING_AND_SIMPLE_VALUE_TYPE', 'full_schema_validation': False}


def _observed_evidence(final):
    from services.orchestrator.execution_validator import is_execution_authorized
    from shared.schemas.agent import QueryExecutionContext
    try:
        qec = QueryExecutionContext.model_validate(final['orchestrator_v2']['query_execution_context'])
        receipt = final['structured_result']['search_execution']
        row = final['structured_result']['selected_feature_evidence']
        return (row if is_execution_authorized(qec) and receipt['status'] == 'COMPLETED'
                and all(receipt.get(k) is True for k in ('execution_attempted','execution_started','tool_called','sql_executed'))
                and any(b.relation == row['source_ref'] == receipt['source_ref'] for b in qec.data_bindings)
                and str(qec.slots.feature_instance_id) == str(row['feature_id']) else None)
    except (KeyError, TypeError, ValueError):
        return None


def has_selected_attribute_evidence(final):
    row = _observed_evidence(final)
    if not row:
        return False
    actual = (final.get('structured_result') or {}).get('feature_attribute_explanation')
    try:
        expected = explain_attributes({'feature_instance_id': row['feature_id'], 'feature_type_name': row['feature_type'],
                                       'attributes': row['attributes']}, final['structured_result']['original_query'])
        return bool(actual == expected and expected['status'] == 'COMPLETE' and _catalogue_authorized(final, expected['parsed_source_sha256']))
    except (OSError, KeyError, TypeError, ValueError, ET.ParseError):
        return False


def has_selected_grounded_evidence(final):
    row = _observed_evidence(final)
    if not row:
        return False
    actual = (final.get('structured_result') or {}).get('feature_attribute_explanation') or {}
    try:
        catalogue = verified_catalogue()
        owner = catalogue['features'][row['feature_type']]
        return bool(_catalogue_authorized(final, catalogue['parsed_source_sha256']) and actual.get('feature_type') == owner['code'] and actual.get('feature_definition') == owner['definition']
                    and actual.get('source_sha256') == catalogue['source_sha256'])
    except (OSError, KeyError, TypeError, ValueError, ET.ParseError):
        return False


def has_selected_instance_evidence(final):
    return _observed_evidence(final) is not None


def _catalogue_authorized(final, digest):
    from services.orchestrator.execution_validator import is_execution_authorized
    from shared.schemas.agent import QueryExecutionContext
    try:
        qec = QueryExecutionContext.model_validate(final['structured_result']['catalogue_execution_context'])
        row = final['structured_result']['selected_feature_evidence']
        parent = qec.provenance.get('selected_instance_parent') or {}
        return (is_execution_authorized(qec) and any(b.snapshot_version == digest for b in qec.data_bindings)
                and qec.original_query == row['feature_type']+' S-101 definition'
                and parent.get('original_query') == final['structured_result']['original_query']
                and parent.get('query_execution_id') == row['query_execution_id']
                and parent.get('feature_id') == row['feature_id'] and parent.get('row_sha256') == row['row_sha256'])
    except (KeyError, TypeError, ValueError):
        return False
