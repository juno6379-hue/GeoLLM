"""Render identical evidence dossiers plus separate blank A/B/consensus decisions."""
import argparse
import hashlib
import json
from pathlib import Path

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--candidate',required=True)
    p.add_argument('--audit',required=True)
    p.add_argument('--output',required=True)
    args=p.parse_args()
    cp=Path(args.candidate).resolve(); ap=Path(args.audit).resolve(); dest=Path(args.output).resolve()
    if any(x in ('research','holdout') for pth in (cp,ap,dest) for x in pth.parts): raise SystemExit('연구/홀드아웃 경로 사용 금지')
    if dest.exists() and any(dest.iterdir()): raise SystemExit('검수 원본 덮어쓰기 금지: 새 폴더 사용')
    data=json.loads(cp.read_text(encoding='utf-8')); findings=json.loads(ap.read_text(encoding='utf-8'))
    cases=data['cases']; fm={c['case_id']:c for c in findings['cases']}
    assert len(cases)==20 and len({c['case_id'] for c in cases})==20
    dest.mkdir(parents=True,exist_ok=True)
    sha=hashlib.sha256(cp.read_bytes()).hexdigest(); asha=hashlib.sha256(ap.read_bytes()).hexdigest()
    common=['# 신규 20문항 공통 계약 검수 자료','','상태: AI_PRE_REVIEW / HUMAN_PENDING. 아래는 AI 제안과 검수 쟁점입니다. 실제 전문가 판정·승인·서명을 생성하지 않았습니다.','',f'후보 원본: [{cp.name}](<{cp.as_posix()}>) / SHA256 `{sha}`',f'계약 감사: [{ap.name}](<{ap.as_posix()}>) / SHA256 `{asha}`','','이 자료는 정답 계약 검수용입니다. 모델 답변의 의미 정확성·필수 작업 완료·근거 지지·근거 없는 주장 없음 채점은 실제 run/raw/승인 계약 hash를 연결한 별도 양식에서 합니다.','','A와 B는 같은 원문 자료를 받고 서로의 첫 판정을 보지 않은 채 독립 검수합니다. 첫 파일을 보존한 후에만 합의 양식을 작성합니다.']
    for c in cases:
        f=fm[c['case_id']]
        common += ['',f"## {c['case_id']} — {c.get('query',c.get('request',{}).get('query',''))}",'','### 입력 문맥','', '```json',json.dumps(c.get('request',{}),ensure_ascii=False,indent=2),'```','','### AI 계약 검토 쟁점','']
        common += ['- '+x for x in f.get('reasons',[])]+['','확정 필요:','']+['- '+x for x in f.get('remaining_actions',[])]
        for sec in ['semantic_gold','plan_gold','spatial_gold','evidence_gold','acceptable_safe_behavior','measurement_eligibility']:
            common+=['',f'### {sec} — 원문 제안','', '```json',json.dumps(c.get(sec,{}),ensure_ascii=False,indent=2),'```']
    (dest/'공통_근거검수자료_KR.md').write_text('\n'.join(common)+'\n',encoding='utf-8')
    for role in ['A','B','CONSENSUS']:
        title='합의 검토' if role=='CONSENSUS' else f'검수자 {role} 독립 첫 검수'
        lines=[f'# {title} — 미작성 양식','','상태: HUMAN_PENDING / 합의: UNRESOLVED','','성명: __________  전문분야: __________  실제 작성일시: __________','AI 보조 사용 여부와 범위: __________','상대 검수 결과를 보지 않은 독립 첫 검수 여부(A/B만): __________',f'검토 대상 후보 SHA256: `{sha}`','','[공통 자료](공통_근거검수자료_KR.md). 빈칸은 미판정입니다. AI가 판단을 미리 채우지 않았습니다.']
        if role=='CONSENSUS': lines+=['','A 원본 파일 경로/SHA: __________','B 원본 파일 경로/SHA: __________','합의 회의/검토 일시: __________']
        for c in cases:
            lines+=['',f"## {c['case_id']}",'','| 검토 항목 | 판정(승인/수정필요/보류/N/A) | 이유·원문 locator |','|---|---|---|']
            lines += [f'| {s} |  |  |' for s in ['의미/요청 atom','필수 계획·원인 분리','원천 충분성·범위 계약','공간 Oracle·거리/술어/중복/동률','근거·실제 속성값/FC·DCEG 연결','허용 안전 응답·실행 여부','지표 적격성·단계별 분모']]
            lines+=['','최종 계약 판정: __________','원천 근거·수정 제안: __________','미해결 사항: __________']
            if role=='CONSENSUS': lines+=['A/B 이견: __________','합의 근거 및 해소 여부: __________','합의 상태(미작성 기본 UNRESOLVED): __________']
        (dest/f'{role}_계약검수_HUMAN_PENDING_KR.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps({'cases':20,'human_decisions_generated':0,'output':str(dest)},ensure_ascii=False))
if __name__=='__main__': main()
