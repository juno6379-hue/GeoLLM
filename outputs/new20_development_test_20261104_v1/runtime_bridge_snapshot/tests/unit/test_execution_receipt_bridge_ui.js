const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const captured=JSON.parse(fs.readFileSync('tests/fixtures/execution_receipt_bridge_20261104.json','utf8'));
const html=fs.readFileSync('services/orchestrator/static/index.html','utf8');
const start=html.indexOf('// 5. Execution');
const end=html.indexOf('if (execData["reference_point"])',start);
assert.ok(start>=0&&end>start);
const fragment=html.slice(start,end);
const flags={execution_attempted:true,execution_started:true,tool_called:true,sql_executed:true};
const receipt=()=>({...flags,observation_version:'target-sql-display/v1',identity_verified:true,scope:'target_spatial_query',operation:'feature_search_by_radius',execution_succeeded:true,status:'COMPLETED',query_execution_id:captured.final_result.structured_result.query_execution_id,total_count:3,returned_count:3,result_count_status:'VERIFIED_RESULT_SURFACES',execution_time_ms:169.178,execution_time_scope:'spatial_select_only'});
function render(observation,extra={}){
 const elements={};const document={getElementById:id=>elements[id]||(elements[id]={textContent:'',innerHTML:''})};
 const data={status:'COMPLETED',final_result:captured.final_result,...extra};
 const dt={'5. 공간쿼리 실행':{...(observation?{execution_observation:observation}:{}),'도구 호출':[],'쿼리 결과값':null}};
 vm.runInNewContext(fragment,{data,dt,document,escapeHtml:x=>String(x)});
 return Object.fromEntries(Object.entries(elements).map(([k,v])=>[k,v.textContent]));
}
test('captured FeatureCollection three rows and native stage time display consistently',()=>{
 const result=render(receipt());assert.equal(result['col5-count'],3);assert.equal(result['col5-spatialop'],'공간 반경 조회 실행');assert.equal(result['col5-time'],'0.169s (공간 SQL 단계)');
});
test('a FeatureCollection cannot turn into an invented zero via length fallback',()=>{
 assert.equal(render(null)['col5-count'],3);
});
test('zero success and unmeasured execution remain distinct',()=>{
 assert.equal(render({...receipt(),total_count:0,returned_count:0})['col5-count'],0);
 const missing=render({...receipt(),status:'NOT_RUN',total_count:null,result_count_status:'UNVERIFIED',...Object.fromEntries(Object.keys(flags).map(k=>[k,false]))},{status:'BLOCKED'});
 assert.equal(missing['col5-count'],'미확인');assert.equal(missing['col5-spatialop'],'미실행');
});
test('mismatch and failed native observation never become completed from final status',()=>{
 for(const status of ['OBSERVATION_MISMATCH','FAILED','INCOMPLETE']){
  const r=render({...receipt(),status,total_count:null,result_count_status:'UNVERIFIED'});
  assert.equal(r['col5-count'],'미확인');assert.notEqual(r['col5-spatialop'],'공간 반경 조회 실행');
 }
});
test('lookup rows remain observable during a type clarification without becoming spatial success',()=>{
 const r=render({...receipt(),scope:'selected_instance_lookup',operation:'selected_feature_lookup',total_count:1,returned_count:1,result_count_status:'VERIFIED_LOOKUP_ROWS',execution_time_ms:null,execution_time_scope:null},{status:'NEEDS_CLARIFICATION'});
 assert.equal(r['col5-count'],1);assert.equal(r['col5-spatialop'],'선택 객체 ID 속성 조회');assert.equal(r['col5-time'],'시간 기록 없음');
});
test('source surface mismatch does not fabricate a count while retaining observed SQL completion',()=>{
 const r=render({...receipt(),total_count:null,returned_count:null,result_count_status:'SOURCE_BINDING_MISMATCH'});
 assert.equal(r['col5-count'],'미확인');assert.equal(r['col5-spatialop'],'공간 반경 조회 실행');
});
test('a malformed completed receipt with a false SQL flag cannot expose an asserted count',()=>{
 const r=render({...receipt(),sql_executed:false});
 assert.equal(r['col5-count'],'미확인');assert.equal(r['col5-spatialop'],'실행 기록 확인 필요');
});
