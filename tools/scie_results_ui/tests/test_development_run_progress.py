"""Only run metadata is read: no benchmark or reserved evaluation inputs."""
import json
from tools.scie_results_ui.adapter import ResultsAdapter, RESEARCH


def test_development_progress_does_not_replace_verified_comparison(tmp_path):
    development='20261103_development_k1_rq_v2'
    verified='20261102_gold_v2_eight_k1_v6'
    folder=tmp_path/RESEARCH/'runs'/development
    (folder/'graph').mkdir(parents=True)
    (folder/'expanded_faults').mkdir()
    (folder/'status.json').write_text(json.dumps({'status':'RUNNING','stage':'expanded_faults','expected_base_rows':144}),encoding='utf8')
    (folder/'graph/production_rows.jsonl').write_text('{"case_id":"a"}\n',encoding='utf8')
    (folder/'expanded_faults/rows.jsonl').write_text('{"case_id":"fault","method":"P0"}\n',encoding='utf8')
    index=f'진행 중 runs/{development}/status.json\n최신 완료 runs/{verified}/report_with_faults/comparison_KR.md'
    adapter=ResultsAdapter(tmp_path)
    selected,runs=adapter._runs(index)
    assert selected==verified and runs[0]['run_id']==development
    assert runs[0]['graph_rows']==1 and runs[0]['fault_rows']==1
    assert runs[0]['expected_rows']==144 and runs[0]['can_be_cited'] is False
    assert all('/benchmark/' not in key for key in adapter.sources)


def test_development_collection_pending_is_not_final_result(tmp_path):
    rid='20261103_development_k1_rq_v2'
    folder=tmp_path/RESEARCH/'runs'/rid
    folder.mkdir(parents=True)
    (folder/'status.json').write_text(json.dumps({'status':'COLLECTED_PENDING_RQ1_ANNOTATION_AND_FINAL_REPORT','expected_base_rows':144}),encoding='utf8')
    selected,runs=ResultsAdapter(tmp_path)._runs(f'수집 완료 runs/{rid}/status.json')
    assert selected is None and runs[0]['can_be_cited'] is False
    assert runs[0]['comparison_rows'] is None and runs[0]['fault_rows'] is None
