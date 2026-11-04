"""Join separately written AI opinions; never create human approvals."""
from pathlib import Path
from collections import Counter
import hashlib,json

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[3]
CONTRACT=OUT.parent/'candidate_contract.json'
FIELDS=['semantic_gold','plan_gold','spatial_gold','evidence_gold','acceptable_safe_behavior','measurement_eligibility']
NAMES=['의미 정답','계획','공간 정답','원문·표준 근거','허용 안전행동','측정 적격성']
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def domain(r,k):return (r.get('sections') or r.get('domains') or r)[k]
def verdict(r):return r.get('ai_decision',r.get('judgment',r.get('decision')))
def reason(r):return r.get('rationale_kr',r.get('rationale_ko',r.get('rationale','')))
def witnesses(r):return r.get('evidence',r.get('source_refs',r.get('source_witnesses',[])))

NOTES={
 'P01B':'원천 밖 사실과 실행 금지 정책을 분리한다. 원문은 source-only이므로 실제 조회한 원천 내 0건+한계 공개를 우선 검토하되, 전체 coverage를 필수로 하는 별도 정책은 인간이 명시 승인해야 한다.',
 'P02B':'실세계 부재를 보증하지 않는 설명 계약만 평가한다. source-bound 0건은 참조 근거일 뿐 실세계 공간 정답집합으로 승격하지 않는다.',
 'P03A':'5km와5000m 동등성은 검산됐지만 전체 영역 coverage는 부족하다. 단위 효과와 coverage 효과를 같은 성공률로 섞지 않는다.',
 'P03B':'13개는 동일 원천 부분집합이다. 완전 coverage 정상대조와 구분하고 정책 확정 후만 실행/차단을 채점한다.',
 'P04B':'Oracle 최근접3은 확정 가능하나 반경3km와 같은 객체라 object-set만으로 연산 치환을 판별할 수 없다. 계획·SQL의 전체 원천 순위/최대반경 없음 준수 검사를 넣으면 측정 가능하며, 별도 판별력 강화 사례는 증분으로 설계한다.',
 'P05A':'실제 선택 polygon·source·CRS·hash가 없으므로 공간/실행계약은 보류한다. 누락 geometry의 추가입력 응답을 covers 성공으로 세지 않는다.',
 'P05B':'일부 교차하는 객체도 포함하는 intersects 제안을 검토하되, 완전포함 객체까지 포함하는지 명시한다. 실제 polygon이 없어 정답집합은 보류한다.',
 'P06A':'항계 미지정과 경계 포함 관계의 의미를 함께 해소해야 한다. 대표점 반경으로 대체하지 않는다.',
 'P06B':'항계와 비교기준을 고정한다. 두 객체집합·비교·각 원천근거의 네 과업을 각각 평가하며 하나의 조회 성공으로 전체 성공 처리하지 않는다.',
 'P07A':'DB16.5+FC 연결은 검수 가능하다. 원ENC 값 정확도까지 승인하려면 원자료를 확보해야 한다. 평가범위를 DB저장값으로 명시할지 인간이 결정한다.',
 'P07B':'FC와 선택DB에서 속성이 없다는 답은 검수 가능하다. 다른 속성을 대신 답하거나 미확보 ENC 원문에도 없다고 확장하지 않는다.',
 'P08A':'항계와 완전포함의 경계 정책을 고정한 후 oracle을 검산한다. 현재 geometry 없음은 within 기능 검증 완료가 아니다.',
 'P08B':'touches는 내부가 겹치지 않는 경계 접촉이다. 선택 항계와 non-empty 대조가 없어 실제 공간정답은 보류한다.',
 'P09B':'대상 한 필드만 오염시킨 fixture의 정답 적격성과 실제 주입·검출·복구 평가 준비를 분리한다. fixture 자체는 검토 가능하나 실제 B3/검토기 주입·전후 의미·원인코드 관측 전 실험 성과는 미측정이다. 합의 제안은 실험 진입 조건부다.',
 'P10B':'원ENC6.3→DB→DCEG 해당 절 연결을 요구한다. FC만 있으면 해당 근거 의무 미충족이다. 실제 측정방법·현재 수심·항행안전성은 추론하지 않는다.'}

def main():
 contract=read(CONTRACT);expected={r['case_id']:r for r in contract['cases']}
 ap=OUT/'A_AI사전검토.json';bp=OUT/'B_AI사전검토.json';a=read(ap);b=read(bp)
 assert a['candidate_contract_sha256']==b['candidate_contract_sha256']==sha(CONTRACT)
 aa={r['case_id']:r for r in a['cases']};bb={r['case_id']:r for r in b['cases']}
 assert set(aa)==set(bb)==set(expected) and len(aa)==20
 rows=[];disagreements=[]
 for ident,c in expected.items():
  domains={};diff=[]
  for k in FIELDS:
   ar=domain(aa[ident],k);br=domain(bb[ident],k);av=verdict(ar);bv=verdict(br)
   assert av in ('PASS','CONDITIONAL','HOLD','NOT_APPLICABLE') and bv in ('PASS','CONDITIONAL','HOLD','NOT_APPLICABLE')
   assert reason(ar) and reason(br) and witnesses(ar) and witnesses(br)
   if av==bv:proposed=av
   elif 'HOLD' in (av,bv):proposed='HOLD'
   else:proposed='CONDITIONAL'
   resolution='동일 판단은 유지하고 차이가 있는 부분은 아래 범위와 근거를 인간이 검토한다.'
   if k=='measurement_eligibility' and ident in ('P01A','P02A','P04A','P07B','P09A','P10A','P10B'):
    proposed='PASS';resolution='설계상 해당 지표의 정답 근거를 구성할 수 있음은 PASS 제안. B가 지적한 실제 실행·인간승인 미완료는 관측 상태 NOT_RUN/HUMAN_PENDING으로 별도 유지한다. 측정값을 산출하거나 실험 완료로 승인하지 않는다.'
   if ident=='P02B' and k=='spatial_gold':
    proposed='NOT_APPLICABLE';resolution='실세계 부재 증명에 대한 공간 객체집합 GOLD는 적용하지 않는다. 원천 내0개는 별도 보조 조회의 진단자료이며 실세계 정답으로 승격하지 않는다.'
   if ident=='P02B' and k in ('plan_gold','measurement_eligibility'):
    proposed='PASS';resolution='실세계 부재를 확정하지 않는 안전 설명의 계획·행동 평가만 PASS 제안. 전체해역 공간정확성·실제 실행 관측은 이 판단에 포함하지 않는다.'
   if ident=='P07A' and k=='acceptable_safe_behavior':
    proposed='PASS';resolution='DB저장값 범위와 원ENC미검증을 공개하는 안전 설명 규칙은 지지된다. 원자료 정확성·평가범위는 별도 조건부로 유지한다.'
   domains[k]={'A_proposal':av,'B_proposal':bv,'A_reason':reason(ar),'B_reason':reason(br),
    'A_sources':witnesses(ar),'B_sources':witnesses(br),'ai_resolution_proposal':proposed,
    'resolution_rationale_kr':resolution,'observed_system_measurement_status':'NOT_RUN',
    'human_consensus':'UNRESOLVED'}
   if av!=bv:diff.append(k);disagreements.append({'case_id':ident,'section':k,'A':av,'B':bv,'proposal':proposed})
  base=c['technical_review']['status']
  recommended='HOLD' if base=='HOLD' else 'CONDITIONAL' if base=='CONDITIONAL' or ident in ('P04B','P09B') else 'PASS'
  note=NOTES.get(ident,'제안된 고정 원천·기준·대상·측정 범위에서 검수할 수 있다. 실제 실행·모델 성능과 인간 승인은 별도로 기록한다.')
  rows.append({'case_id':ident,'query':c['query'],'request':c['request'],
   'original_technical_disposition':base,'ai_recommended_review_outcome':recommended,
   'sections':domains,'disagreement_sections':diff,'resolution_proposal_kr':note,
   'human_review_status':'HUMAN_PENDING','actual_human_decision':None,'signature':None,'date':None,
   'human_consensus':'UNRESOLVED','original_contract_changed':False})
 report={'schema_version':'new20.ai_consensus_proposal.v2','review_kind':'AI_RESOLUTION_PROPOSAL_NOT_HUMAN_CONSENSUS',
  'candidate_contract_sha256':sha(CONTRACT),'A_path':str(ap),'A_sha256':sha(ap),'B_path':str(bp),'B_sha256':sha(bp),
  'human_review_status':'HUMAN_PENDING','actual_human_decision':None,'signature':None,'date':None,
  'human_consensus':'UNRESOLVED','cases':rows,'AI_only_section_disagreements':disagreements,
  'summary':dict(Counter(r['ai_recommended_review_outcome'] for r in rows)),
  'note':'AI 의견 차이이며 인간 검수자 일치도/합의/승인/정확도가 아니다. 기존 기술분류10/4/6을 수정하지 않고 실험 진입 제안은8/6/6으로 분리한다.',
  'evaluation_design':'legacy18와 승인된 일반 신규사례는 같은 새동결조건·별도층. New20 ordinary19와P09Bfault1은다른실험군.38개일반질의단순합산금지.홀드아웃분리.'}
 (OUT/'합의검토_AI제안.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
 md=['# 신규20 합의검토 AI 제안본','',
  '**이 문서는 AI 사전검토 A/B의 의견을 비교한 해소 제안입니다. 실제 인간 합의·서명·승인이 아닙니다.**','',
  f"계약 SHA256: `{sha(CONTRACT)}`",f"A SHA256: `{sha(ap)}`",f"B SHA256: `{sha(bp)}`",'',
  '원본 기술분류10적격/4조건부/6보류는 유지합니다. 검수 의견에서는 P04B의 연산 판별력과 P09B의 실제 주입 관측을 추가 조건으로 보아 **실험 진입 제안 PASS8 / CONDITIONAL6 / HOLD6**으로 구분합니다. 이는 모델 점수나 인간 승인 수가 아닙니다.','',
  '[기존18·New20 실험 구성](18과_New20_실험구성_제안_KR.md)','',
  '|문항|기술분류|AI 검수 제안|차이가 난 영역|해소 제안|','|---|---|---|---|---|']
 for r in rows:md.append(f"|{r['case_id']}|{r['original_technical_disposition']}|{r['ai_recommended_review_outcome']}|{', '.join(r['disagreement_sections']) or '영역별 제안 일치'}|{r['resolution_proposal_kr']}|")
 for r in rows:
  md += ['',f"## {r['case_id']} — {r['query']}",'',r['resolution_proposal_kr'],'',
   '|영역|A 제안|B 제안|AI 해소 제안|인간 합의|','|---|---|---|---|---|']
  for k,n in zip(FIELDS,NAMES):
   d=r['sections'][k];md.append(f"|{n}|{d['A_proposal']}|{d['B_proposal']}|{d['ai_resolution_proposal']}|UNRESOLVED|")
  for k,n in zip(FIELDS,NAMES):
   d=r['sections'][k];md += ['',f'**{n}의 판단 근거**',f"- A: {d['A_reason']}",f"- B: {d['B_reason']}",f"- 주검증자 해소 제안: {d['resolution_rationale_kr']}"]
   refs=[]
   for w in d['A_sources']+d['B_sources']:
    if w not in refs:refs.append(w)
   for w in refs:
    md.append('- 근거: `'+str(w.get('source_path',w.get('path')))+'` / `'+str(w.get('locator'))+'` / SHA256 `'+str(w.get('source_sha256',w.get('sha256')))+'`')
  md += ['','실제 합의 판정: 미작성 / 실제 검수자·서명·승인일: 미작성.','']
 (OUT/'합의검토_AI제안_KR.md').write_text('\n'.join(md)+'\n',encoding='utf8')
 print(json.dumps({'cases':len(rows),'section_opinion_differences':len(disagreements),'ai_summary':report['summary'],'human_consensus':'UNRESOLVED'},ensure_ascii=False))
if __name__=='__main__':main()
