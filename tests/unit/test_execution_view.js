const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
function setup(fetch){
 class E{constructor(){this.children=[];this.style={};this.classList={add(){},remove(){}};this.circle={};} addEventListener(){} appendChild(e){this.children.push(e);} replaceChildren(){this.children=[];} querySelector(s){return s==='.step-circle'?this.circle:this.children.find(e=>e.className==='execution-state');}}
 const dom=Object.fromEntries(['routing','discovery','spatial','ais','knowledge','reasoning','validation','report'].map(x=>['step-'+x,new E()]));dom.intentAnswer=new E();
 const context={fetch,window:{},document:{getElementById:id=>dom[id],createElement:()=>new E()}};
 vm.runInNewContext(fs.readFileSync('services/orchestrator/static/execution-view.js','utf8'),context);
 return {ui:context.window.ExecutionView,dom,state:id=>dom['step-'+id].querySelector('.execution-state').textContent,text:()=>{const visit=e=>[e.textContent||'',...e.children.map(visit)].join('\n');return visit(dom.intentAnswer);}};
}
test('top answer distinguishes stored Qwen timeout from execution coverage block',()=>{
 const x=setup();x.ui.begin('부산항입구위험객체');
 x.ui.handle({event:'completed',final_result:{status:'BLOCKED',error_code:'DATA_COVERAGE_UNVERIFIED',summary:'범위 미검증',processing_steps:[{step:'실행 승인',status:'NOT_APPROVED'},{step:'도구 실행',status:'NOT_RUN'}]}});
 x.ui.acceptComparison({query:'부산항입구위험객체',status:'FAILED',error:'TimeoutError: timed out',execution:{status:'BLOCKED',error_code:'DATA_COVERAGE_UNVERIFIED'}});
 assert.match(x.text(),/Qwen 해석: Qwen 비교 시간이 초과/);
 assert.match(x.text(),/융합 비교: Qwen 비교 시간이 초과/);
 assert.match(x.text(),/비교의 실패는 공간 검색 실패나 허용을 뜻하지 않습니다/);
 assert.match(x.text(),/TimeoutError: timed out/);
 assert.doesNotMatch(x.text(),/아직 모델 해석이 없습니다|융합 비교: 아직 비교 결과/);
 assert.equal(x.state('validation'),'미승인');
});
test('top answer queue full and completed missing result do not imply pending interpretation',()=>{
 const x=setup();x.ui.begin('위험객체');
 x.ui.acceptComparison({query:'위험객체',status:'QUEUE_FULL'});
 assert.match(x.text(),/대기열이 가득/);assert.doesNotMatch(x.text(),/시간이 초과/);
 x.ui.acceptComparison({query:'위험객체',status:'COMPLETED'});
 assert.match(x.text(),/비교 기록에 결과가 없습니다/);
});
test('distance required alone does not claim that the entrance reference is resolved',()=>{
 const x=setup();x.ui.begin('부산항입구위험객체');
 x.ui.handle({event:'completed',final_result:{status:'NEEDS_CLARIFICATION',error_code:'DISTANCE_REQUIRED',structured_result:{}}});
 assert.doesNotMatch(x.text(),/기준 위치는 확인했으며/);
 assert.match(x.text(),/기준 위치가 확인됐다고 판단하지 않습니다/);
});
test('late source evidence cannot replace a newer query or approve map execution',async()=>{
 const requests=[]; const x=setup(()=>new Promise(resolve=>requests.push(resolve)));
 x.ui.begin('부산항'); x.ui.begin('다대포항');
 const evidence=title=>({ok:true,json:async()=>({status:'COMPLETED',documents:[{title,content:'실제 발췌',metadata:{}}],knowledge_links:[]})});
 requests[0](evidence('이전 부산항 자료'));
 await new Promise(resolve=>setImmediate(resolve));
 assert.doesNotMatch(x.text(),/이전 부산항 자료/);
 requests[1](evidence('새 다대포항 자료'));
 await new Promise(resolve=>setImmediate(resolve));
 assert.match(x.text(),/새 다대포항 자료/);
 assert.equal(x.state('validation'),'대기');
});
test('fast place clarification persists observed states and never completes unrun agents',()=>{
 const x=setup();x.ui.begin('해운대');x.ui.handle({event:'node_finished',node:'instant_place_lookup',status:'NEEDS_CLARIFICATION'});
 x.ui.handle({event:'completed',final_result:{status:'NEEDS_CLARIFICATION',agent_name:'Spatial Analysis Agent',summary:'후보를 선택해 주세요',structured_result:{location_candidates:[{id:1}]},processing_steps:[{step:'실행 승인',status:'NOT_APPROVED',detail:'NEEDS_USER_INPUT'},{step:'도구 실행',status:'NOT_RUN',detail:'미실행'}]}});
 assert.equal(x.state('routing'),'응답 확인');assert.equal(x.state('discovery'),'후보 발견');assert.equal(x.state('spatial'),'후보 확인 대기');assert.equal(x.state('validation'),'미승인');assert.equal(x.state('ais'),'미실행');x.ui.end();assert.equal(x.state('report'),'미실행');
 x.ui.acceptComparison({query:'해운대',status:'COMPLETED',judgement:{reason:'행정 지명 후보',location:'해운대'},rankings:{simple_mix:{ranking:['PLACE_LOOKUP'],probabilities:{PLACE_LOOKUP:1}}}});
 assert.match(x.text(),/행정 지명 후보/);assert.match(x.text(),/융합 비교: 지명 찾기/);assert.equal(x.state('validation'),'미승인');
 x.ui.begin('독도');x.ui.acceptComparison({query:'해운대',judgement:{reason:'이전 해석'}});assert.doesNotMatch(x.text(),/이전 해석|행정 지명 후보/);
});
test('positive execution and broken stream remain distinct',()=>{
 const x=setup();x.ui.begin('검색');x.ui.handle({event:'completed',final_result:{status:'COMPLETED',agent_name:'Spatial Analysis Agent',structured_result:{search_execution:{status:'COMPLETED'}},processing_steps:[{step:'실행 승인',status:'APPROVED'},{step:'도구 실행',status:'RECORDED'}]}});assert.equal(x.state('spatial'),'완료');assert.equal(x.state('validation'),'승인');assert.equal(x.state('knowledge'),'미실행');
 x.ui.begin('다음');x.ui.end();assert.equal(x.state('routing'),'응답 오류');assert.equal(x.state('report'),'대기');
});
test('all SSE events reach view before radius early return and no terminal reset remains',()=>{
 const html=fs.readFileSync('services/orchestrator/static/index.html','utf8');
 assert.ok(html.indexOf('ExecutionView.handle(data)')<html.indexOf('RadiusResults.isRadius(data.final_result)'));
 assert.ok(!html.includes('setStep('));
 for(const match of html.matchAll(/<script(?:\s[^>]*)?>([\s\S]*?)<\/script>/g))new vm.Script(match[1]);
});

test('entrance and nearby explain spatial relations without inventing execution or a default radius',()=>{
 const x=setup();x.ui.begin('부산항 입구 근처 지명을 찾아줘');x.ui.handle({event:'completed',final_result:{status:'NEEDS_CLARIFICATION',error_code:'EXTERNAL_PLACE_CANDIDATES',structured_result:{location_text:'부산항 입구',location_candidates:[{id:'x'}]}}});
 assert.match(x.text(),/항만 전체 영역이나 중심점으로 대체하지/);assert.match(x.text(),/확정된 검색 반경이 없습니다/);assert.match(x.text(),/후보의 좌표가 미확정/);assert.match(x.text(),/지도 이동·공간 검색을 실행하지 않습니다/);
 x.ui.begin('부산항 근처 3000m 지명');x.ui.handle({event:'completed',final_result:{status:'NEEDS_CLARIFICATION',error_code:'LOCATION_UNCONFIRMED',structured_result:{location_text:'부산항',distance_m:3000}}});assert.match(x.text(),/반경은 3000m/);assert.doesNotMatch(x.text(),/확정된 검색 반경이 없습니다/);
});
test('selected exact-ID receipt is shown as lookup rather than spatial predicate completion',()=>{
 const x=setup();x.ui.begin('선택한 객체의 실제 속성값과 S-101 속성 정의를 설명해줘');
 x.ui.handle({event:'completed',final_result:{status:'COMPLETED',structured_result:{search_execution:{observation_version:'target-sql-display/v1',status:'COMPLETED',scope:'selected_instance_lookup',identity_verified:true,execution_succeeded:true,execution_attempted:true,execution_started:true,tool_called:true,sql_executed:true}},processing_steps:[{step:'실행 승인',status:'APPROVED'},{step:'도구 실행',status:'RECORDED',detail:'객체 ID 조회; 공간 술어 미실행'}]}});
 assert.equal(x.state('spatial'),'객체 ID 조회 완료');
 assert.match(x.text(),/공간 술어 미실행/);
});

test('source polygon references remain selectable without sending full geometry',()=>{
 const x=setup();x.ui.begin('부산항 영역 안의 정박지');
 x.ui.handle({event:'completed',final_result:{status:'NEEDS_CLARIFICATION',structured_result:{location_candidates:[{place_id:'s101-boundary:123',geometry_ref:'s101-boundary:123',place_version:'version1',crs:'EPSG:4326'}]}}});
 assert.match(x.text(),/원천 다각형 후보 1개/);
 assert.doesNotMatch(x.text(),/좌표가 미확정되어 선택할 수 없습니다/);
});

test('verified child approvals and partial sequence execution stay distinct from whole approval',()=>{
 const x=setup(); const receipt={observation_version:'target-sql-display/sequence-v1',identity_verified:true,result_count_status:'VERIFIED_SUBTASK_RESULT_SURFACES',execution_attempted:true,execution_started:true,tool_called:true,sql_executed:true,status:'COMPLETED'};
 const show=()=>x.ui.handle({event:'completed',final_result:{agent_name:'Spatial Analysis Agent',status:receipt.status,structured_result:{search_execution:receipt},processing_steps:[{step:'실행 승인',status:'RECORDED'}]}});
 x.ui.begin('조회'); show(); assert.equal(x.state('validation'),'하위 과업 승인 확인');assert.equal(x.state('spatial'),'완료');
 receipt.status='PARTIAL';x.ui.begin('부분조회');show();assert.equal(x.state('spatial'),'일부 과업 완료');
 receipt.identity_verified=false;x.ui.begin('위조기록');show();assert.equal(x.state('validation'),'미승인');assert.equal(x.state('spatial'),'기록 확인 필요');
});
