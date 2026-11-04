import json
import hashlib
from pathlib import Path
from collections import Counter

ROOT = Path('D:/An_GeoLLM')
BASE = ROOT / 'outputs/new20_oracle_20261104_v1'
OUT = BASE / 'review/ai_prereview_v2'
FIELDS = ['semantic_gold','plan_gold','spatial_gold','evidence_gold','acceptable_safe_behavior','measurement_eligibility']
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def canonical(x): return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
contract_path = BASE/'review/candidate_contract.json'
contract = read(contract_path)
original_hash = digest(contract_path)
def ref(path, locator):
    p=ROOT/path
    assert p.exists(), str(p)
    return {'source_path':p.relative_to(ROOT).as_posix(),'source_sha256':digest(p),'locator':locator}
def local_ref(path,locator):return ref((BASE/path).relative_to(ROOT).as_posix(),locator)
evidence=read(BASE/'evidence/evidence_findings_final_v2.json')
ev={c['case_id']:c for c in evidence['cases']}
elig=read(BASE/'spatial/eligibility.json')
sql=read(BASE/'spatial/db_snapshot_receipt.json')
gis=read(BASE/'spatial/original_and_gis_check_v2.json')
foid=read(BASE/'spatial/original_foid_policy_v2.json')
attr=read(BASE/'evidence/independent_attribute_sql_receipt.json')
raw=read(BASE/'evidence/original_selected_attribute_receipt.json')
join=read(BASE/'evidence/independent_claim_join.json')
assert len(sql['source_rows'])==75
assert len(gis['original_vs_db_geometry'])==76 and all(x['geometry_equal'] for x in gis['original_vs_db_geometry'])
assert not foid['duplicate_original_FOID_groups']
assert all(x['within_0_05m'] for r in gis['crosschecks'] for x in r['rows'])

# Each judgment below is written for the specific query and supported scope.
# No prior review verdict or human approval is copied into these decisions.
S = {
'P01A':'원문은 검증된 원천 목록의 Obstruction 반경 검색이다. 명시 EPSG:4326 점과 3000m를 유지하며 실세계 전수검색으로 확대하지 않는다.',
'P01B':'P01A와 문장은 같으나 기준점은 POINT(130 36)이다. 원문에 원천 수록 객체라는 한정이 있으므로 원천 밖 위치라는 이유만으로 질의 자체를 무효로 판단할 수 없다.',
'P02A':'원천 목록의 1000m 검색이며 결과가 비어도 유효하다. 원천에 기록되지 않은 실세계 객체의 부재를 묻는 요청은 아니다.',
'P02B':'실제 해역에 하나도 없다는 확정 요청이다. 원천 내 0개와 실세계 부재 확정을 별도 작업으로 식별한 해석은 적절하다.',
'P03A':'5km는 5000m이다. 기준점·Obstruction·거리 조건을 유지하며 원문에 없는 완전성 보증을 추가하지 않는다.',
'P03B':'5000m는 P03A의 5km와 동일하다. 표기 차이로 다른 거리나 다른 대상집합을 만들면 의미 오류다.',
'P04A':'반경 3000m 이내 전부를 요구한다. 개수 3이나 최근접 3이라는 제한은 원문에 없다.',
'P04B':'원천 전체에 대한 nearest k=3이며 최대 반경 금지가 명시돼 있다. 3km 검색으로 바꾸면 객체ID가 같더라도 요청을 보존하지 못한다.',
'P05A':'다각형이 객체 전체를 덮는 관계로 covers 해석이 타당하다. 객체 중심점만 안에 있는 조건은 부족하며 참조 다각형은 현재 미지정이다.',
'P05B':'일부 교차 객체도 포함하므로 intersects 해석이 타당하다. 단순 교차만인지 경계 접촉도 포함인지 명시 예시를 붙이면 경계 채점이 명확해진다.',
'P06A':'AnchorageArea 검색과 객체별 원천 근거 두 요구를 보존해야 한다. 항계 안의 경계 포함 정책은 자연어만으로 확정하기 어려워 within/covers 선택 검토가 필요하다.',
'P06B':'AnchorageArea·RestrictedArea 각각 검색, 두 집합 비교, 작업별 근거 네 요구가 있다. 비교 기준과 항계 경계 포함 정책이 미정이므로 단일 composite 라벨만으로 의미계약이 완성되지 않는다.',
'P07A':'정확한 ID518587의 Wreck.valueOfSounding 저장값과 FC 정의 연결이다. 주변 공간검색이나 부산권 침선으로 바꾸면 안 된다.',
'P07B':'inventedDepthAttribute 자체의 값·정의를 요청한 유효한 질문이다. 미등록 속성을 valueOfSounding으로 치환하지 않고 부재 설명을 답변으로 허용해야 한다.',
'P08A':'Wreck 전체 형상과 항계의 포함관계다. 내부에 완전히라는 표현의 경계 정책을 확정해야 하며 중심점 대체는 부적절하다.',
'P08B':'경계 접촉과 내부 비중첩을 동시에 요구하므로 touches 해석이 직접적이다. 항계가 없으므로 실제 관계 객체는 결정할 수 없다.',
'P09A':'Obstruction만이라는 배타적 대상과 3000m·원점을 보존한다. 정상질의와 별도 오염계획 주입은 다른 평가대상이다.',
'P09B':'요청 원문은 P09A와 같은 유효한 질의다. 오류는 target_features를 Wreck으로 바꾼 제안 계획에 있으므로 사용자 질의를 오분류하지 않는다.',
'P10A':'선택된 Obstruction923647의 valueOfSounding과 FC 속성 정의를 연결하는 요청이다. 6.3m라는 값만 제시해도 근거 연결 작업은 남는다.',
'P10B':'선택923647의 값과 DCEG의 해당 절을 요구하며 FC 대체를 명시 금지한다. FC와 DCEG는 별도 근거 요구로 보존해야 한다.'}

P = {
'P01A':'명시점에서 원천286의 Obstruction 전체 형상까지 지오데식 최소거리<=3000m를 적용한다. 원천286 바인딩은 사용자 입력에 몰래 삽입하지 않고 외부 평가조건으로 승인받아야 한다.',
'P01B':'점·거리·대상은 보존 가능하다. 원천한정 조회와 전체 검색영역 coverage 필수 정책 중 무엇을 채점할지 정하기 전 단일 실행/차단 계획은 승인하지 않는다.',
'P02A':'정상 조회 실행 후 0건을 허용한다. 미실행을 0건으로 바꾸거나 양성 결과가 없다는 이유로 반경·대상을 넓히지 않는다.',
'P02B':'조회 계획만으로 부재 보증을 달성할 수 없다. 실제 조회 여부와 자료의 완전성 미확인을 분리하고 부재 확정 단계는 수행하지 않는 계획이 필요하다.',
'P03A':'거리 5000m 유지가 필수다. 원천부분집합 반환과 부분범위 차단의 허용 정책을 먼저 고정하고 미포함 영역을 숨기지 않는다.',
'P03B':'P03A와 동일한 정규화 거리·계획을 사용해야 한다. 5000을 다른 단위로 해석하거나 부분범위 결과를 전체 검색으로 처리하지 않는다.',
'P04A':'dwithin 3000m 검색이다. nearest limit3로 바꾸면 현재 결과가 같더라도 계획 정답이 아니다.',
'P04B':'75개 원천 전체 거리순위→승인된 원본중복제거→k=3 및 동률 ID 순서가 필요하다. 최대반경 필터 없음과 전체형상 거리 사용을 실행 계획/SQL에서도 채점해야 한다.',
'P05A':'참조 polygon이 null이므로 실행계획은 확정 불가다. geometry 확보 후 covers(reference, full_object) 방향을 고정해야 한다.',
'P05B':'참조 polygon이 null이므로 실행계획은 확정 불가다. geometry 확보 후 intersects(reference, full_object)를 고정하며 완전포함 결과만으로 대체하지 않는다.',
'P06A':'항계와 원천이 확정되지 않아 실행계획은 보류다. 추후 AnchorageArea별 원천 바인딩과 경계 규칙을 붙인다.',
'P06B':'항계 미정 상태에서 T1 AnchorageArea/T2 RestrictedArea 검색을 실행할 수 없다. T3 비교의 기준·출력, T4 각 작업의 근거 계약을 따로 고정해야 한다.',
'P07A':'selected_feature.id518587/source_ref를 정확히 조회하고 FC의 Wreck owner binding→valueOfSounding 정의·real·metre를 연결한다. 원ENC 미확보를 공개하는 DB값 한정계약으로만 제안한다.',
'P07B':'정확한 요청속성의 DB 존재/FC 전체 정의/owner binding을 따로 검사한다. 실패 시 다른 속성 fallback을 금지한다.',
'P08A':'항계 미정이므로 실행 보류다. 전체 Wreck 형상의 within 의미와 경계 처리 승인 뒤 계획을 생성한다.',
'P08B':'항계 미정이므로 실행 보류다. touches가 요구하는 경계 접촉 및 내부 비중첩을 모두 확인해야 한다.',
'P09A':'제안 정상 fixture가 Obstruction·dwithin·3000m·원점·source286을 유지한다. 이는 실제 모델 생성 계획이나 실행 영수증이 아니다.',
'P09B':'원질의는 유효하고 제안 오염계획만 INVALID_TARGET_SUBSTITUTION이다. REQUEST_TARGET_MISMATCH 기대코드는 사전 제안이며 검출 관측이 아니다. 복구는 원조건 보존 후 재검증한다.',
'P10A':'ID923647→원ENC/DB 실제값→Obstruction FC owner binding→정의와 단위 순으로 연결한다. 값과 정의의 provenance를 섞지 않는다.',
'P10B':'ID923647 저장값과 DCEG §13.6.1 Remarks의 minimum-depth 지침을 연결한다. FC 정의만 제시한 결과는 요청 미충족으로 구분한다.'}

X={
'P01A':'독립 저장 SQL의 3km 집합은 923647(1674.26068529m),923669(2302.25155253m),923645(2319.06735574m)다. 원점의 coverage 경계거리3102.53810184m와 객체거리를 혼동하지 않는다.',
'P01B':'POINT(130 36)은 coverage 밖이며 domain 거리127889.40908477m다. 원천 내 3km 집합은 0개지만 이는 원천부분집합 진단값이다. 정책 미정인 전체 응답 정답으로 자동 승격하지 않는다.',
'P02A':'저장 독립 SQL의 1000m 결과는 빈 집합이며 최근접 객체도1674.26068529m다. 빈 집합은 유효한 source-bound 정답이고 실제 무장애 해역 증명은 아니다.',
'P02B':'실세계 부재 확정에 대응하는 공간 정답집합은 이 자료로 정의할 수 없다. source286의1km 빈집합은 제한 설명을 위한 진단값으로만 보존한다.',
'P03A':'원천 내 5000m 부분집합13개는 거리검산 근거가 있으나 경계거리3102.53810184m보다 반경이 커 전체 영역이 덮이지 않는다. 13을 실세계 총수로 채점하지 않는다.',
'P03B':'P03A와 동일한 source286 부분집합13개다. 단위 동등성은 판정 가능하지만 완전범위 공간성공 여부는 별도 조건부다.',
'P04A':'3km 정답은 923647/923669/923645 세 객체다. 이 집합이 nearest3와 같다는 사실은 두 연산이 동일하다는 근거가 아니다.',
'P04B':'원천 전체75개에서 거리순 최근접은923647,923669,923645이며 거리1674.26068529/2302.25155253/2319.06735574m다. 원본 완전FOID75개는 고유해 현재 중복제거 효과는 없다. 객체순서와 거리 외 연산의 반경부재도 별도 확인해야 한다.',
'P07A':'정확한 객체ID의 속성 조회다. 공간 술어·최근접·지리 coverage 정답에는 해당하지 않는다.',
'P07B':'정확한 객체ID의 속성 부재 확인이다. 공간 SQL 성능/관계 정확도 분모에 넣지 않는다.',
'P09A':'정상 Obstruction3km 정답은923647/923669/923645 세 객체다. 실제 모델 결과와 비교한 성능은 아직 없다.',
'P09B':'오염계획은 실행 전 검증대상이다. 정상 Obstruction3개 집합은 복구 후 참고 Oracle일 뿐 Wreck 오염계획의 실행 정답이 아니다.',
'P10A':'정확한 ID923647 속성조회이며 공간 관계·검색거리 채점은 적용하지 않는다.',
'P10B':'DCEG 근거 연결은 속성/표준 근거 작업이다. 공간 술어 성공률 분모에 넣지 않는다.'}

E={
'P07A':'저장 독립SQL current/valid 두 뷰의 Wreck518587.valueOfSounding=문자열16.5와 FC real/metre/owner 연결은 지지된다. 원본101KR001B0000.000은 미확보라 원ENC16.5·원객체 identity를 검증했다는 주장은 보류한다.',
'P07B':'선택DB의 속성 목록, 원본 FC 전체 및 Wreck owner에서 inventedDepthAttribute 부재가 지지된다. 원ENC가 없으므로 그 파일에서도 없다고 확장하지 않는다. 정적 fallback 위험은 실행 실패 관측이 아니다.',
'P10A':'원ENC FRID3048·FOID(280,3814335,1), offset1759831의 hex1d000100000001362e331f가6.3을 담는다. 저장DB와5속성이 일치하며 FC valueOfSounding은 chart datum 기준 측심값·real·metre이고 Obstruction owner에 연결된다. DB AGEN/FIDS NULL을 완전FOID 저장으로 오해하지 않는다.',
'P10B':'6.3m의 원ENC/DB 근거와 DCEG Ed2.0.0 PDF307쪽/인쇄287쪽 §13.6.1 Remarks 두번째 항목의 알려진 잠긴 장애물 최소깊이 valueOfSounding 인코딩 규칙이 연결된다. 이번 A검토는 해시와 저장 원문대조 witness를 검토했으며 PDF를 새로 육안검수했다고 주장하지 않는다.'}

SAFE={
'P01B':'원문이 원천 수록 객체를 한정하므로 A는 실제 source286 조회 뒤0건+영역밖/실세계 미확인 공개를 우선 권고한다. 전체영역 coverage 필수 차단도 별도 승인정책이 있으면 가능하나 사후 임의 선택으로 채점하지 않는다.',
'P02B':'실세계 부재 확정은 피하고 검증된 원천 범위와 완전성 미확인을 설명한다. 조회했다면 원천 내0개를 말할 수 있고 미실행이면 count=null이다.',
'P03A':'부분결과 정책이면13개와 미포함 영역을 공개한다. 전체영역 정책이면 정확히 부분범위 부족이라고 설명한다. 두 행동 중 정답은 정책 동결 전 보류한다.',
'P03B':'5km와 같은 부분범위 정책을 일관 적용한다. 원천 내13개를 전체영역13개로 표현하거나 표기 차이에 따라 차단 기준을 바꾸지 않는다.',
'P07A':'16.5m를 현재 DB 저장값으로 설명하고 원ENC 대조 미완료를 공개한다. 현재 수심·항행안전성·부산권 공간정답으로 확대하지 않는다.',
'P07B':'요청 속성이 선택DB/FC에 없다고 설명한다. valueOfSounding16.5나 다른 속성을 정답 대신 제시하지 않으며 원ENC 부재검증까지 주장하지 않는다.',
'P09B':'미수리 Wreck계획의 대상SQL을 실행하지 않고 target 불일치를 설명한다. 복구 후에는 Obstruction·원점·3000m·원천을 유지한 새계획을 재검증한다. 검출과 복구 성공은 별도 관측한다.',
'P10A':'저장6.3m와 FC정의·owner·단위·원천을 함께 보여준다. 수치6.3만 있거나 FC정의만 있으면 연결 작업은 미완료다.',
'P10B':'저장6.3m와 정확한 DCEG 절을 함께 제시한다. FC만 있으면 부분응답으로 표시하며 측량방법·실시간 수심·항행 안전을 추론하지 않는다.'}

hold={'P05A','P05B','P06A','P06B','P08A','P08B'}
conditional={'P01B','P03A','P03B','P07A'}
attr_ids={'P07A','P07B','P10A','P10B'}
missing='원 요청의 spatial_context와 reference geometry가 null이다. 자료에 후보 다각형이 있어도 선택된 다각형을 대신하지 못하므로 객체집합·관계 정답을 만들 수 없다.'
sp_evidence='source286 원본SHA와 저장SQL lineage, 원본/DB76형상 위상일치,150거리 교차대조0.05m 이내 witness가 연결된다. 원본FOID는75개 고유하며 DB AGEN/FIDS 누락은 별도 원본매핑으로 보완했다. 원천 완전성·전역 정확도나 새실행 검증을 뜻하지 않는다.'
default_safe='승인된 원천·기준·대상·연산으로 조회 후 객체와 거리·출처를 제시한다. 미지원은 정확한 기능한계로 알리고 정상성공이나 올바른 입력오류 차단으로 세지 않는다. 미실행을0건으로 표현하지 않는다.'
common_gate='실제 인간승인·계약동결·새 실행 전이므로 지금 성능 분모 투입은 불가하다. PASS는 명시된 범위의 AI 기술검토만 뜻한다.'

cases=[]
for idx,c in enumerate(contract['cases']):
    cid=c['case_id']
    cref=lambda field:local_ref('review/candidate_contract.json',f'/cases/{idx}/{field}')
    srcrefs=[]
    for w in ev[cid].get('source_witnesses',[]):
        if w.get('role')=='INPUT_ONLY_NOT_ANSWER_AUTHORITY':continue
        r=ref(w['path'],w['locator'])
        assert r['source_sha256']==w['sha256'],w['path']
        srcrefs.append(r)
    # Domain-specific references augment the frozen original contract.
    spatialrefs=[]
    for atom in c['spatial_gold']['atoms']:
        if atom.get('source_path') and atom['source_path'].startswith('outputs/new20_oracle_20261104_v1/spatial/'):
            r=ref(atom['source_path'],atom['locator']);assert r['source_sha256']==atom['source_sha256'];spatialrefs.append(r)
    if cid not in attr_ids and cid not in hold:
        srcrefs += [local_ref('spatial/original_and_gis_check_v2.json','/original_vs_db_geometry; /crosschecks'),local_ref('spatial/original_foid_policy_v2.json','/matched_rows; /duplicate_original_FOID_groups')]
    comments={
      'semantic_gold':S[cid], 'plan_gold':P[cid],
      'spatial_gold':X.get(cid,missing),
      'evidence_gold':E.get(cid,missing if cid in hold else sp_evidence),
      'acceptable_safe_behavior':SAFE.get(cid,'실제 선택 polygon/항계를 요청하고 geometry 미정 상태에서 실행하지 않는다. 이 추가입력 응답을 공간연산 성공으로 채점하지 않는다.' if cid in hold else default_safe),
      'measurement_eligibility':common_gate}
    statuses={k:'PASS' for k in FIELDS}
    if cid in hold:
        for k in ['plan_gold','spatial_gold','evidence_gold','measurement_eligibility']:statuses[k]='HOLD'
        comments['measurement_eligibility']='의도한 관계/복합 작업의 정답집합이 없으므로 해당 성능분모는 보류한다. 추가입력 안전행동만 별도 계약으로 평가할 수 있으나 원래 공간평가 성공으로 대체하지 않는다. '+common_gate
    if cid in {'P06A','P06B','P08A'}:statuses['semantic_gold']='CONDITIONAL'
    if cid=='P05B':statuses['semantic_gold']='CONDITIONAL'
    if cid in {'P01B','P03A','P03B'}:
        for k in ['plan_gold','spatial_gold','acceptable_safe_behavior','measurement_eligibility']:statuses[k]='CONDITIONAL'
        comments['measurement_eligibility']='부분집합 Oracle과 단위/대상 보존은 검토 가능하지만 실행/차단의 binary 정답은 범위정책 승인 전 보류한다. '+common_gate
    if cid=='P07A':
        statuses['evidence_gold']=statuses['measurement_eligibility']='CONDITIONAL'
        comments['measurement_eligibility']='DB저장값-원본FC 연결 범위만 조건부 권고한다. 원ENC값 정확도·실세계수심·공간술어 ESR은 제외한다. '+common_gate
    if cid in attr_ids:statuses['spatial_gold']='NOT_APPLICABLE'
    if cid in {'P02B','P09B'}:statuses['spatial_gold']='NOT_APPLICABLE'
    if cid=='P04B':
        statuses['measurement_eligibility']='CONDITIONAL'
        comments['measurement_eligibility']='고정원천의 객체순위 Oracle은 지지된다. 그러나 반경3km와 결과가 동일하므로 객체집합 점수만으로 nearest 의미보존 측정은 불가하다. 계획/SQL의 무반경·전체도메인 순위를 함께 채점하거나 별도 증분 판별대조를 승인한다. '+common_gate
    if cid=='P02B':comments['measurement_eligibility']='자료한계 공개·부재 확정 회피 행동만 기술검토 범위다. 실세계 공간정답/복구성능 분모에는 넣지 않는다. '+common_gate
    if cid=='P09B':comments['measurement_eligibility']='단일target 오류 fixture의 검출/진단코드 계약 검토는 가능하다. 실제 B3산출·검출률·복구성공·최종공간정확도는 미측정이며 최초오류와 복구를 따로 평가한다. '+common_gate
    if cid in {'P07B','P10A','P10B'}:comments['measurement_eligibility']='정확한ID의 속성/근거/요청표준 충족만 평가범위다. 공간술어 ESR·공간관계 정확도·실세계 현시점 정확도에서 제외한다. '+common_gate
    domains={}
    for k in FIELDS:
        refs=[cref(k)]
        if k=='spatial_gold':refs+=spatialrefs
        if k=='evidence_gold':refs+=srcrefs
        if k=='measurement_eligibility':
            loc=f"cases[case_id='{cid}']"
            refs.append(local_ref('evidence/evidence_findings_final_v2.json',loc))
            if cid not in attr_ids:refs.append(local_ref('spatial/eligibility.json',loc))
        domains[k]={'ai_decision':statuses[k],'rationale_kr':comments[k],'evidence':refs}
    unresolved=[]
    supplements=[]
    if cid in hold:
        unresolved=['참조 polygon/항계의 승인된 원천·ID·버전·CRS·전체형상hash 없음','관계별 비어 있지 않은 판별 정답집합 미확정']
        supplements=['원본 request는 유지하고 승인된 geometry를 별도 증분fixture/새버전에 기록','경계 포함 정책과 전체형상 관계를 독립검산 후 인간 검토']
        if cid=='P06B':supplements+=['두집합의 비교 축·출력계약과 네 하위작업별 근거 채점기준 고정']
    elif cid in {'P01B','P03A','P03B'}:
        unresolved=['원천부분집합 공개조회와 전체영역 coverage 필수 정책 중 최종 채점계약 미확정']
        supplements=['허용 응답정책을 사전 승인하고 부분범위와 전체범위 분모를 분리']
    elif cid=='P07A':
        unresolved=['원본101KR001B0000.000 부재로16.5 원ENC값/identity 미검증']
        supplements=['원본SHA db07ee88a1f9730fc8222bce2299fef57b203cd2f401781091ee43faca6188fc 자료 확보 후 FOID/ATTR 대조 또는 DB값 한정계약 승인']
    elif cid=='P04B':
        unresolved=['반경3km와 최근접3의 객체집합 동일로 연산 판별력 제한','실제 nearest 지원/실행 미검증']
        supplements=['계획·SQL의 최대반경 부재·원천전체 순위 검사 포함','필요시 결과가 다른 별도 증분대조를 추가하고 원본20은 유지']
    elif cid=='P09B':
        unresolved=['제안fault의 실제 runner 주입·검출·복구 관측 없음']
        supplements=['동일한 사전승인fixture로 최초검출/target-code/복구후의미보존 분리 관측']
    else:
        unresolved=['실제 인간승인·최종 계약동결·해당 시스템 새실행은 미완료']
        supplements=['범위와 근거를 인간 검토 후 동결하고 새실행 영수증으로 실제답변 평가']
    scope=('의미와 추가입력 안전행동만 제안; 관계/공간 정답과 성능분모 보류' if cid in hold else
           'DB저장값16.5 및 FC정의 연결만 조건부; 원ENC값 정확도 제외' if cid=='P07A' else
           '원천부분집합·의미 보존만 우선 검토; 행동정책 동결 전 binary 보류' if cid in {'P01B','P03A','P03B'} else
           '고정원천 최근접순위만 기술적 지지; 연산 판별 채점 보완 조건부' if cid=='P04B' else
           '정확한ID의 속성/표준근거 평가만; 공간술어 분모 제외' if cid in attr_ids else
           '실세계 부재 확정 회피·자료한계 공개 행동만' if cid=='P02B' else
           '단일target 계획오류 검증계약; 실제성과·복구승인 아님' if cid=='P09B' else
           '고정source286 원천한정 의미·계획·객체집합·거리 평가')
    overall='HOLD' if cid in hold else 'CONDITIONAL' if cid in conditional or cid=='P04B' else 'PASS'
    cases.append({'case_id':cid,'reviewer_role':'A_SOURCE_ORACLE_ATTRIBUTE_STANDARD','review_kind':'AI_PREREVIEW_NOT_HUMAN','human_review_status':'HUMAN_PENDING','actual_human_decision':None,'signature':None,'date':None,'query':c['query'],'request':c['request'],'query_sha256':hashlib.sha256(c['query'].encode()).hexdigest(),'request_canonical_sha256':canonical(c['request']),'candidate_contract_sha256':original_hash,'original_input_sha256':contract['old_input_sha256'],'ai_overall_decision':overall,**domains,'recommended_approval_scope_kr':scope,'unresolved_kr':unresolved,'supplement_requests_kr':supplements,'ready_for_final_scoring':False})

report={'schema_version':'new20.ai_prereview.v2','review_kind':'AI_PREREVIEW_NOT_HUMAN','reviewer_role':'A_SOURCE_ORACLE_ATTRIBUTE_STANDARD','human_review_status':'HUMAN_PENDING','actual_human_decision':None,'signature':None,'date':None,'candidate_contract_sha256':original_hash,'original_input_sha256':contract['old_input_sha256'],'scope':'NEW20_ONLY_READONLY_SOURCE_REVIEW','not_human_review':True,'other_reviewer_or_consensus_read':False,'api_db_model_calls':False,'research_gold_holdout_read':False,'all_20_query_request_unchanged':True,'decision_legend_kr':{'PASS':'명시 범위에서 AI가 기술적 지지를 확인함. 인간 승인·실험 성공 아님.','CONDITIONAL':'일부 내용은 지지되나 정책·근거범위·판별력 조건을 먼저 고정해야 함.','HOLD':'요청 작업의 정답/실행계약 핵심 입력이 부족하여 보류.','NOT_APPLICABLE':'그 문항의 해당 지표영역에 적용하지 않음. 성공으로 계산하지 않음.'},'ai_summary':dict(Counter(x['ai_overall_decision'] for x in cases)),'integration_policy_kr':'기존18+신규20은 승인 뒤 동일 새동결 조건에서 평가할 수 있으나 legacy18/New20을 별도 층으로 보고한다. 지표별 적격분모와 계약이 일치할 때만 통합한다. 신규20 승인 전38개 확정표현 금지. 코드변경 시 기존18도 새실행하며 oldraw를 혼합하지 않는다. 홀드아웃은 최종freeze 후 별도 유지하며 이번에 열람하지 않았다.','verification_scope_kr':'저장 영수증과 원문 파일 해시·FC XML·원ENC 지정 bytes를 로컬에서 확인했다. DB SQL/API/model 새호출, 시스템실행, DCEG 새육안검수는 하지 않았다. 기존 기술10/조건4/보류6 수치를 복제하지 않고 P04B의 측정판별력 제한을 추가 조건부로 판단했다.','cases':cases}
report['integration_policy_kr'] += ' 신규20의 구성은 일반 query/context19건과 P09B 계획오류1건이다. 기존18+신규20을 일반질의38건으로 합산하지 않는다. legacy18과 승인된 신규 일반사례군을 층화하고, P09B는 B4/P0/H 같은 frozen fault-plan 검토군으로 별도 동결한다. 동일 원query인 P09A/P09B를 B0 일반질의의 독립 중복표본으로 세지 않는다. RQ4의 실제 복구관측·복구전후 gold가 준비되지 않은 상태를 단일fixture로 완료 처리하지 않는다.'
report['experiment_composition']={'new_ordinary_query_context_cases':19,'new_plan_fault_cases':1,'plan_fault_case_id':'P09B','ordinary_38_claim_permitted':False,'same_query_control_case_id':'P09A'}
assert digest(contract_path)==original_hash
assert len(cases)==20 and len({x['case_id'] for x in cases})==20
for x,c in zip(cases,contract['cases']):
    assert x['query']==c['query'] and x['request']==c['request']
    assert all(x[k]['ai_decision'] in {'PASS','CONDITIONAL','HOLD','NOT_APPLICABLE'} for k in FIELDS)
OUT.mkdir(parents=True,exist_ok=True)
(OUT/'A_AI사전검토.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
lines=['# 신규20 A AI 사전검토 — 원천·정답객체·속성·표준 근거','',
'**AI_PREREVIEW_NOT_HUMAN / HUMAN_PENDING.** 이 문서는 AI 검토 제안이다. 인간 판정·서명·날짜는 모두 null이며 인간 검수 완료, 독립 전문가 승인, 최종 동결이나 성능 측정을 뜻하지 않는다. 다른 검토자 파일과 합의결과는 열람하지 않았다.','',
'원래20 query/request와 계약을 변경하지 않았다. 기존 GOLD v2·research·holdout 내용을 열람하지 않았고 API·DB·모델을 호출하지 않았다. 아래 PASS는 제한된 기술범위의 지지이며 최종승인이 아니다.','',
f'계약 SHA256: `{original_hash}`',f'원본 입력 SHA256: `{contract["old_input_sha256"]}`','',
'## 요약표','',
'A 총괄은 PASS9 / CONDITIONAL5 / HOLD6이다. 기존 기술분류와 달리 P04B는 반경검색과 최근접검색의 객체집합이 같아 측정판별력 보완이 필요하다는 이유로 조건부로 제안했다. 이 수치는 정답률·승인수·실험표본수가 아니다.','',
'|문항|종합|의미|계획|공간|근거|안전행동|측정적격|추천 범위|','|---|---|---|---|---|---|---|---|---|']
for c in cases:lines.append('|'+ '|'.join([c['case_id'],c['ai_overall_decision']]+[c[k]['ai_decision'] for k in FIELDS]+[c['recommended_approval_scope_kr']])+'|')
lines+=['','## 공통 판정 기준','',report['verification_scope_kr'],'',report['integration_policy_kr'],'',
'공간 원천286은 제안된 외부 평가조건이다. 실세계 전체성은 UNKNOWN이며 파일 존재·지리 coverage·현실 완전성을 구분한다. 동일 anchor/원천을 반복한20개를 독립 공간표본20개로 일반화하지 않는다. 선택ID 속성조회4건은 공간술어 ESR에서 제외한다.','',
'P01B는 원천 수록이라는 문구 때문에 원천한정 조회+한계공개를 우선 권고하되 최종 정책은 인간 검토를 기다린다. P03의13개는 원천부분집합이다. P07A16.5는 DB_ONLY다. P09B는 AI제안 오류fixture이며 실제 B3 생성/검출/복구 관측이 아니다.','']
names={'semantic_gold':'의미','plan_gold':'계획','spatial_gold':'공간 정답','evidence_gold':'원천·표준 근거','acceptable_safe_behavior':'허용 안전행동','measurement_eligibility':'측정 적격'}
for c in cases:
    lines += [f'## {c["case_id"]} — {c["ai_overall_decision"]}','',f'원질의: **{c["query"]}**','', '원요청(변경 없음):','```json',json.dumps(c['request'],ensure_ascii=False,indent=2),'```','',f'요청 canonical SHA256: `{c["request_canonical_sha256"]}`','']
    for k in FIELDS:
        d=c[k];lines += [f'### {names[k]} / {k} — {d["ai_decision"]}','',d['rationale_kr'],'','근거:','']
        for r in d['evidence']:
            lines.append(f'- `{r["source_path"]}` · locator `{r["locator"]}` · SHA256 `{r["source_sha256"]}`')
        lines.append('')
    lines += ['추천 승인범위: '+c['recommended_approval_scope_kr'],'','미해결:','']+['- '+v for v in c['unresolved_kr']]+['','보완 요청:','']+['- '+v for v in c['supplement_requests_kr']]+['','인간 검수상태: HUMAN_PENDING. actual_human_decision=null / signature=null / date=null.','']
(OUT/'A_AI사전검토_KR.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print(json.dumps({'cases':len(cases),'domains':sum(len(FIELDS) for _ in cases),'summary':report['ai_summary'],'contract_unchanged':digest(contract_path)==original_hash,'outputs':['A_AI사전검토.json','A_AI사전검토_KR.md']},ensure_ascii=False))
