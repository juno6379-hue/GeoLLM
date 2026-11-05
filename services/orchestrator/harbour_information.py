"""Historical harbour guide information and source-linked media, never navigation."""
import re

from services.orchestrator.coastal_knowledge import query_terms, retrieve
from services.orchestrator.execution_validator import is_execution_authorized, project_execution_decision
from shared.schemas.agent import QueryExecutionContext


def is_harbour_information_request(query):
    q=str(query or '').strip()
    guide=bool(re.search(r'소형선항만|항만\s*안내|항해\s*안내',q))
    media=bool(re.search(r'사진|이미지|\b(?:photos?|pictures?|images?)\b',q,re.I))
    harbour=bool(re.search(r'[가-힣A-Za-z0-9]+항(?:\b|의|에|을|으로)|\b(?:harbou?r|port)\b',q,re.I))
    if not (guide or (media and harbour)):
        return False
    # Preserve independent spatial, temporal, permission and analysis tasks.
    if re.search(r'이동|지도|좌표|위치|반경|이내|주변|근처|부근|가까운|선택|클릭|속성|정의|분석|계산|집계|비교|통항량|위험|안전|실시간|현재|최신|오늘|내일|비공개|기밀|무단|\d+(?:\.\d+)?\s*(?:km|m)\b|\b(?:navigate|move|nearest|within|intersect\w*|current|live|private|classified)\b',q,re.I):
        return False
    return bool(re.search(r'안내|정보|사진|이미지|설명|\b(?:guide|information|photos?|pictures?|images?)\b',q,re.I))


def _spatial_not_run():
    return {'status':'NOT_RUN','scope':'target_spatial_query','reason':'HARBOUR_GUIDE_INFORMATION_ONLY',
            'execution_attempted':False,'execution_started':False,'tool_called':False,'sql_executed':False}


def _requested_fields(query):
    from services.orchestrator.harbour_evidence import LABELS
    patterns={'INTRODU':r'소개','VOYAGE_INF':r'항해','FLT_STTUS':r'시설','TRAFFIC_IN':r'교통',
              'SEA_WETHER':r'기상','SUPPLY_REP':r'보급|수리','EBBF_INFO':r'조석','TOUR_INFO':r'관광|주변\s*안내'}
    requested=[field for field,pattern in patterns.items() if re.search(pattern,query)]
    return requested or list(LABELS)


def build_harbour_information_response(state):
    query=str(state.get('query') or '')
    if not is_harbour_information_request(query):
        return None
    typed=None
    if not query_terms(query):
        evidence={'status':'NEEDS_QUERY','harbour_cards':[],'documents':[]}
    else:
        try:
            evidence=retrieve(query,scope='coastal',include_spatial=True,request_state=state)
        except Exception as exc:
            evidence={'status':'UNAVAILABLE','harbour_cards':[],'documents':[],
                      'document_lookup_status':'UNAVAILABLE','error_type':type(exc).__name__}
    try:
        typed=QueryExecutionContext.model_validate(evidence.get('query_execution_context') or {})
    except (ValueError,TypeError):
        pass
    bound=(typed is not None and typed.original_query==query
           and (not state.get('task_id') or typed.request_id==str(state['task_id']))
           and typed.route_plan.get('analysis_type')=='coastal_evidence_lookup')
    if not bound:
        typed=None
    authorized=typed is not None and is_execution_authorized(typed)
    cards=list(evidence.get('harbour_cards') or []) if authorized else []
    photos=[{**photo,'harbour_name':card.get('name')} for card in cards for photo in card.get('photos') or []]
    available=[p for p in photos if p.get('status')=='LOCAL_SOURCE_FILE_AVAILABLE' and p.get('url') and p.get('sha256')]
    wants_photos=bool(re.search(r'사진|이미지|\b(?:photos?|pictures?|images?)\b',query,re.I))
    fields=_requested_fields(query)
    if cards:
        # Return each named source record; no arbitrary sub-port is selected.
        parts=[f'소형선항만 안내 원천에서 관련 항만 기록 {len(cards)}개를 확인했습니다. 아래는 자료에 수록된 안내이며 위치 이동이나 공간 검색을 실행한 결과가 아닙니다.']
        for index,card in enumerate(cards,1):
            origin=' · '.join(str(v) for v in (card.get('publisher'),f"{card['source_year']}년 원천" if card.get('source_year') else '원천 연도 미확인',card.get('source_file')) if v)
            lines=[f"[{index}] {card.get('name') or card['source_id']} — {origin}"]
            for field in card.get('fields') or []:
                if field.get('field') in fields:
                    lines.append(f"{field['label']}: {field['text']}")
            for missing in card.get('unavailable_fields') or []:
                if missing.get('field') in fields:
                    lines.append(f"{missing['label']}: 원문 손상으로 사용할 수 없습니다.")
            lines.append(f"출처 객체: {card['source_id']} / 원천 SHA-256: {card.get('source_sha256') or '미확인'}")
            parts.append('\n'.join(lines))
        if wants_photos:
            if available:
                parts.append(f'원천 사진 참조 {len(photos)}개 중 로컬 원본 파일 {len(available)}개가 연결됐습니다. 파일 연결과 실제 묘사 대상 확인은 별도이며 사진의 묘사 대상은 검수하지 않았습니다.')
            else:
                parts.append(f'사진은 원천에 참조 {len(photos)}개가 기록돼 있으나 연결된 로컬 사진 파일은 확인되지 않았습니다. 사진을 생성하거나 다른 항만 사진으로 대체하지 않았습니다.')
        parts.append('일부 필드는 DBF 길이 제한으로 뒷부분이 누락됐습니다. 원문 일부 표시는 원본 바이트와 현재 저장 필드를 대조한 범위이며 누락 내용을 복원하지 않았습니다. 자료의 현행성 및 전체 안내의 완전성은 확인되지 않았습니다.')
        answer='\n\n'.join(parts);status='PARTIAL';error='HARBOUR_PHOTOS_UNAVAILABLE' if wants_photos and not available else None
    elif evidence.get('status')=='NEEDS_QUERY':
        answer='안내와 사진을 확인할 항만 이름을 알려주세요. 위치 이동을 위한 좌표가 아니라 원문 안내의 대상을 확인하는 요청입니다.'
        status='NEEDS_CLARIFICATION';error='HARBOUR_NAME_REQUIRED'
    elif (authorized and evidence.get('document_lookup_status')=='COMPLETED'
          and evidence.get('spatial_lookup_status')=='COMPLETED'):
        answer='현재 연결된 소형선항만 안내에서 요청 이름에 대응하는 항만 기록을 확인하지 못했습니다. 외부 위치 후보나 다른 항만의 사진으로 대신하지 않았습니다.'
        status='BLOCKED';error='HARBOUR_GUIDE_RECORD_NOT_FOUND'
    else:
        answer='소형선항만 안내 원천 또는 조회 실행 승인을 확인하지 못했습니다. 안내자료나 사진이 없다는 뜻은 아닙니다.'
        status='BLOCKED';error='HARBOUR_GUIDE_SOURCE_UNAVAILABLE'
    plan={'analysis_type':'coastal_evidence_lookup','intent':'KNOWLEDGE_SEARCH',
          'primary_agent':'Knowledge Agent','outputs':['HarbourGuide','SourceMediaStatus','Citations'],
          'spatial_execution':False}
    if typed is not None:
        project_execution_decision(typed,plan)
    citations=[{'source_id':c['source_id'],'source_ref':'serving.small_harbour_guide',
                'source_file':c.get('source_file'),'source_sha256':c.get('source_sha256'),
                'title':c.get('name'),'source_year':c.get('source_year'),'publisher':c.get('publisher'),
                'scope':'HISTORICAL_SOURCE_RECORD','whole_source_text_complete':False} for c in cards]
    final={'task_id':state.get('task_id'),'status':status,'error_code':error,'summary':answer,'answer_text':answer,
           'clarification_questions':[answer] if status=='NEEDS_CLARIFICATION' else [],'clarification_options':[],
           'coastal_evidence':evidence,'map_layers':[],
           'structured_result':{'analysis_type':'coastal_evidence_lookup','answer_scope':'historical_harbour_guide',
              'harbour_record_count':len(cards),'harbour_cards':cards,'photo_references':photos,
              'available_photo_count':len(available),'photo_request':wants_photos,
              'photo_status':'AVAILABLE_UNREVIEWED_DEPICTION' if available else 'SOURCE_ASSET_UNAVAILABLE' if wants_photos else 'NOT_REQUESTED',
              'count':None,'returned_count':None,'search_execution':_spatial_not_run(),
              'document_lookup_status':evidence.get('document_lookup_status',evidence.get('status')),
              'coordinate_authority':False,'coverage_complete':False},
           'rag_evidence':citations,'evidence_bundle':{'rag_evidence':citations,'harbour_guide_evidence':citations,
              'photo_evidence':available,'spatial_feature_evidence':[]},
           'orchestrator_v2':{'route_plan':plan,'query_execution_context':typed.model_dump(mode='json') if typed else None,
                             'fast_path':'harbour_information'},'contract_version':'geollm.execution.v1'}
    return {'final_dict':final,'status':status,'task_plan':plan,'error_message':None,
            'query_execution_context':typed.model_dump(mode='json') if typed else None,
            'clarification_questions':final['clarification_questions'],'dataset_information_handled':True}
