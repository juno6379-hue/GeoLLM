"""Capture current operational UI queries end-to-end; not a research benchmark."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time
import urllib.request


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')


def capture(endpoint, payload, raw_path, timeout):
    request = urllib.request.Request(endpoint + '/tasks/stream', data=json.dumps(payload).encode(),
                                     headers={'Content-Type': 'application/json'})
    events = []
    with urllib.request.urlopen(request, timeout=timeout) as response, raw_path.open('x', encoding='utf-8') as stream, raw_path.with_suffix('.sse').open('xb') as wire:
        for line in response:
            wire.write(line); wire.flush()
            text = line.decode('utf-8').strip()
            if not text.startswith('data:'):
                continue
            event = json.loads(text[5:]); events.append(event)
            stream.write(json.dumps(event, ensure_ascii=False) + '\n'); stream.flush()
    final = next((e['final_result'] for e in reversed(events) if e.get('final_result')), None)
    if final is None:
        raise RuntimeError('No final_result in SSE stream')
    comparison_id = next((e['comparison_id'] for e in events if e.get('comparison_id')), None)
    return final, comparison_id


def wait_comparison(endpoint, comparison_id, path, timeout):
    if not comparison_id:
        raise RuntimeError('comparison_id missing; model work completion cannot be observed')
    deadline = time.monotonic() + timeout
    while True:
        with urllib.request.urlopen(endpoint + '/intent-comparisons/' + comparison_id, timeout=15) as response:
            record = json.load(response)
        write(path, record)
        if record.get('status') in {'COMPLETED','FAILED','INTERRUPTED','QUEUE_FULL'}:
            return record
        if record.get('status') not in {'QUEUED','RUNNING'}:
            raise RuntimeError('Unknown comparison status; do not assume completion')
        if time.monotonic() >= deadline:
            raise TimeoutError('Shadow comparison still active; halt to avoid overlapping model work')
        time.sleep(1)


def followup_payload(case, finals):
    parent = finals[case['followup_from_case_id']]
    target = case['followup']['candidate_match']['place_id']
    candidates = parent.get('clarification_options') or parent.get('structured_result', {}).get('location_candidates', [])
    candidate = next(c for c in candidates if c.get('place_id') == target)
    spatial = dict(parent.get('structured_result', {}).get('spatial_context') or {})
    for key in ('place_id','place_version','location_resolution','selected_place_evidence'):
        spatial.pop(key, None)
    evidence={key:candidate[key] for key in ('place_id','place_version','authority_level','promotion_status',
        'review_required','source_ref','source_url','category','evidence_summary','evidence_detail') if key in candidate}
    evidence['label']=candidate.get('display_label') or candidate.get('label') or candidate.get('base_location') or candidate['place_id']
    evidence['source_records']=candidate.get('source_records') or []
    spatial.update(place_id=candidate['place_id'], place_version=candidate['place_version'],
                   geometry=candidate['geometry'], crs=candidate['crs'],
                   base_location=candidate.get('base_location') or candidate.get('label'),
                   selected_place_evidence=evidence,
                   buffer_distance=parent['structured_result']['distance_m'])
    return {'query': case['query'], 'spatial_context': spatial}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--cases', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--endpoint', default='http://localhost:8000/api/v1')
    parser.add_argument('--timeout', type=int, default=300)
    args = parser.parse_args()
    cases = [json.loads(line) for line in args.cases.read_text(encoding='utf-8').splitlines() if line.strip()]
    assert len({case['case_id'] for case in cases}) == len(cases)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output/'raw').mkdir()
    (args.output/'cases.jsonl').write_bytes(args.cases.read_bytes())
    tracked = subprocess.check_output(['git','ls-files','--','services','shared','data'], encoding='utf-8').splitlines()
    # Include newly implemented source modules/assets even before their commit.
    def extra_sources():
        return list(Path('services/orchestrator').glob('*.py')) + list(Path('services/orchestrator/static').glob('*.js')) + list(Path('data/source_inventory').rglob('*'))
    extra = extra_sources()
    files = sorted({Path(p) for p in tracked} | {p for p in extra if p.is_file()})
    files = [p for p in files if p.is_file() and 'feedback' not in p.parts and '__pycache__' not in p.parts]
    files += [Path(__file__).resolve(), args.cases]
    contract_path=args.cases.parent/'check_contract.json'
    if contract_path.exists():
        files.append(contract_path)
    hashes = {p.as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    stats = {p: (p.stat().st_mtime_ns,p.stat().st_size) for p in files}
    write(args.output/'source_hashes.json', hashes)
    status = {'status':'RUNNING','pid':os.getpid(),'expected_cases':len(cases),'completed':0,
              'scope':'OPERATIONAL_PIPELINE_NOT_PAPER_OR_HOLDOUT','started_at_epoch':time.time(),
              'holdout_used':False,'scientific_accuracy':None}
    finals = {}
    write(args.output/'status.json', status)
    try:
        with (args.output/'observations.jsonl').open('x',encoding='utf-8') as observations:
            for case in cases:
                changed = [p.as_posix() for p, st in stats.items() if not p.exists() or (p.stat().st_mtime_ns,p.stat().st_size) != st]
                changed += [p.as_posix() for p in extra_sources() if p.is_file() and '__pycache__' not in p.parts and p not in stats]
                if changed:
                    raise RuntimeError('Runtime source changed: ' + ','.join(changed[:5]))
                key = case['case_id']; status.update(current_case=key, query=case['query'])
                write(args.output/'status.json',status)
                folder=args.output/'raw'/key;folder.mkdir()
                try:
                    payload = followup_payload(case,finals) if case.get('followup_from_case_id') else case.get('request') or {'query':case['query']}
                except (KeyError, StopIteration, TypeError) as exc:
                    row={'case_id':key,'query':case['query'],'status':'FOLLOWUP_UNAVAILABLE',
                         'response_observed':False,'error_type':type(exc).__name__,
                         'reason':'Prior response did not supply required candidate; no request was sent'}
                    write(folder/'dependency_error.json',row)
                    observations.write(json.dumps(row,ensure_ascii=False)+'\n');observations.flush()
                    status['completed']+=1;write(args.output/'status.json',status)
                    print(f"{status['completed']}/{len(cases)} {key} FOLLOWUP_UNAVAILABLE",flush=True)
                    continue
                write(folder/'request.json',payload)
                started=time.monotonic()
                final, comparison_id=capture(args.endpoint,payload,folder/'events.jsonl',args.timeout)
                latency=time.monotonic()-started
                finals[key]=final;write(folder/'final.json',final)
                comparison=wait_comparison(args.endpoint,comparison_id,folder/'comparison.json',args.timeout)
                structured=final.get('structured_result') or {}
                row={'case_id':key,'query':case['query'],'condition':case.get('condition'),
                     'status':final.get('status'),'error_code':final.get('error_code'),
                     'pipeline_latency_s':round(latency,3),'total_with_shadow_s':round(time.monotonic()-started,3),
                     'comparison_status':comparison.get('status'),'final_sha256':hashlib.sha256((folder/'final.json').read_bytes()).hexdigest(),
                     'count':structured.get('count'),'total_count':structured.get('total_count'),
                     'raw_path':str(folder.relative_to(args.output))}
                observations.write(json.dumps(row,ensure_ascii=False)+'\n');observations.flush()
                status['completed']+=1;write(args.output/'status.json',status)
                print(f"{status['completed']}/{len(cases)} {key} {row['status']} {row['error_code']} shadow={row['comparison_status']}",flush=True)
        after={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
        if after!=hashes:
            raise RuntimeError('Source hash changed during collection')
        status.update(status='COLLECTED_PENDING_PIPELINE_REVIEW',source_unchanged=True,finished_at_epoch=time.time())
    except BaseException as exc:
        status.update(status='STOPPED',error_type=type(exc).__name__,error=str(exc),finished_at_epoch=time.time())
        raise
    finally:
        write(args.output/'status.json',status)


if __name__=='__main__':
    main()
