/* Current-request observations only. Shadow rankings never authorize execution. */
window.ExecutionView = (() => {
    const ids = ['routing', 'discovery', 'spatial', 'ais', 'knowledge', 'reasoning', 'validation', 'report'];
    const names = {PLACE_LOOKUP:'지명 찾기',SPATIAL_ANALYSIS:'공간 검색·분석',ACCIDENT_ANALYSIS:'사고 조회·분석',STANDARD_RAG:'문서 근거 검색',DATASET_PROVENANCE:'자료 적재 근거',TRAFFIC_ANALYSIS:'통항량 분석'};
    let query = '', result = null, comparison = null, finished = false, observed = {}, coastal = null, coastalModel = null, generation = 0;
    const stages = {
        parse_intent: 'routing',
        resolve_context: 'discovery',
        data_discovery: 'discovery',
        fast_dataset_evidence_answer: 'discovery',
        instant_place_lookup: 'discovery',
        fast_place_lookup: 'discovery',
        fast_s101_hazard_radius_execute: 'spatial',
        fast_s101_nearest_feature_execute: 'spatial',
        fast_requested_spatial_layer_execute: 'spatial',
        fast_dynamic_traffic_execute: 'ais',
        fast_document_answer: 'knowledge',
        fast_definition_answer: 'knowledge',
        graph_rag: 'knowledge',
        fast_accident_spatial_history_lookup: 'reasoning',
        fast_accident_event_lookup: 'reasoning',
        validate_results: 'validation',
        map_report: 'report'
    };
    function paint(id, status, detail) {
        const el = document.getElementById(`step-${id}`);
        if (!el) return;
        el.classList.remove('active', 'done', 'error');
        if (status === '진행 중') el.classList.add('active');
        if (['완료','승인','응답 완료'].includes(status)) el.classList.add('done');
        if (['실행 오류','응답 오류'].includes(status)) el.classList.add('error');
        let label = el.querySelector('.execution-state');
        if (!label) {
            label = document.createElement('div'); label.className = 'execution-state';
            label.style.cssText = 'font-size:12px;margin-top:7px;line-height:1.5;color:#334155;white-space:normal';
            el.appendChild(label);
        }
        label.textContent = status;
        el.title = detail || status;
        el.querySelector('.step-circle').textContent = ['완료','승인','응답 완료'].includes(status) ? '✓' : status === '진행 중' ? '↻' : status === '미실행' ? '—' : status === '대기' ? String(ids.indexOf(id) + 1) : '!';
    }
    function rankText(rank) {
        if (!rank?.ranking?.length) return '아직 비교 결과가 없습니다.';
        return rank.ranking.map(key => `${names[key] || key}${Number.isFinite(rank.probabilities?.[key]) ? ` (${rank.probabilities[key].toFixed(3)})` : ''}`).join(' / ') + (rank.abstained ? ' · 판단 보류' : '');
    }
    function comparisonUnavailable(record) {
        if (record.status === 'FAILED') return /timeout|timed out/i.test(record.error || '')
            ? 'Qwen 비교 시간이 초과되어 결과를 얻지 못했습니다.' : '비교 처리에 실패하여 결과를 얻지 못했습니다.';
        if (record.status === 'QUEUE_FULL') return '비교 대기열이 가득 차 결과를 얻지 못했습니다.';
        if (record.status === 'INTERRUPTED') return '비교가 중단되어 결과를 얻지 못했습니다.';
        return record.status === 'COMPLETED' ? '비교 기록에 결과가 없습니다.' : '비교 결과를 기다리고 있습니다.';
    }
    function locationAnalysis() {
        if (result?.status !== 'NEEDS_CLARIFICATION' || !/입구|출구|근처|주변|부근|인근/.test(query)) return null;
        const s = result.structured_result || {};
        if (!['EXTERNAL_PLACE_CANDIDATES','LOCATION_UNCONFIRMED','LOCATION_REQUIRED','DISTANCE_REQUIRED','AMBIGUOUS_PLACE'].includes(result.error_code || s.error_code)) return null;
        const location = s.query_interpretation?.location_text || s.location_text || s.extracted_slots?.location_text || '요청한 위치';
        const lines = [`“${location}” 관련 요청의 공간 표현을 다음과 같이 해석했습니다.`];
        if (/입구|출구/.test(query)) lines.push('입구·출구는 항만의 세부 진입·이탈 위치를 가리킵니다. 항만 전체 영역이나 중심점으로 대체하지 않으며, 해당 위치를 뒷받침하는 좌표·지형 근거가 필요합니다.');
        if (/근처|주변|부근|인근/.test(query)) {
            const distance = s.query_interpretation?.distance_m ?? s.distance_m;
            lines.push(`근처·주변은 기준 위치와 검색 범위의 관계입니다. ${distance != null ? `요청에 기록된 반경은 ${distance}m입니다.` : '현재 응답에는 확정된 검색 반경이 없습니다. 반경이나 지도 검색 영역을 정해야 합니다.'}`);
        }
        const candidates = s.location_candidates || [];
        if (candidates.length) {
            const usable = candidates.filter(c => c.geometry && c.crs && c.selection_scope !== 'PARENT_PLACE_ONLY' && c.qualifier_binding_verified !== false).length;
            if (candidates.some(c => c.selection_scope === 'PARENT_PLACE_ONLY' || c.qualifier_binding_verified === false)) lines.push('부모 항만 위치만 확인된 후보는 입구·출구 기준점으로 선택할 수 없습니다. 세부 위치의 좌표나 근거가 필요합니다.');
            lines.push(`현재 위치 후보 ${candidates.length}개를 찾았습니다. ${usable ? `좌표·좌표계가 있는 후보 ${usable}개의 출처와 세부 위치를 확인할 수 있습니다.` : '후보의 좌표가 미확정이어서 지도에 표시할 기준점을 확정하지 못했습니다.'}`);
        } else lines.push(result.error_code === 'DISTANCE_REQUIRED' ? '검색 범위가 필요합니다. 이 오류 코드만으로 기준 위치가 확인됐다고 판단하지 않습니다.' : '현재 연결된 근거에서 요청 위치의 기준점을 확정하지 못했습니다.');
        if (coastal?.documents?.length) {
            const term = coastal.search_terms?.[0] || '';
            const relative = /입구/.test(query) ? '입구' : /출구/.test(query) ? '출구' : '';
            const pattern = new RegExp((term + relative).replace(/[.*+?^${}()|[\]\\]/g,'\\$&').split('').join('\\s*'));
            const highlights = coastal.documents.filter(d => d.page_no || !coastal.documents.some(other => other.page_no && other.title === d.title));
            for (const doc of highlights.slice(0,2)) {
                const match = pattern.exec(doc.content), start = Math.max(0,(match?.index || 0)-30);
                lines.push(`관련 원문 · ${doc.title} (${doc.page_no ? `PDF ${doc.page_no}쪽` : doc.section})\n…${doc.content.slice(start,start+280)}…`);
            }
            lines.push('위 내용은 원문 발췌이며 판·최신성 확인이 필요합니다. 항만 대표점과 입구 좌표는 구분합니다.');
        }
        lines.push('문서 근거 검색과 요청한 지도 이동·공간 검색은 별도입니다. 위치 확인 대기 중에는 지도 이동·공간 검색을 실행하지 않습니다.');
        return lines.join('\n\n');
    }
    function refreshSummary() {
        const text = locationAnalysis();
        if (!text) return;
        for (const id of ['answerText','querySummaryBody']) { const el = document.getElementById(id); if (el) el.textContent = text; }
        for (const id of ['answerStatus','querySummaryTitle']) { const el = document.getElementById(id); if (el) el.textContent = '공간 표현 해석 · 실행 조건 확인 중'; }
    }
    function explain() {
        const host = document.getElementById('intentAnswer');
        if (!host) return;
        host.replaceChildren(); host.hidden = !query;
        const heading = document.createElement('strong'); heading.textContent = '질의 해석과 실행 판단'; host.appendChild(heading);
        const line = (label, value) => {
            const p = document.createElement('p'); p.style.margin = '8px 0';
            p.textContent = `${label}: ${value}`; host.appendChild(p);
        };
        line('현재 질의', query);
        if (comparison) {
            line('질의 정규화', comparison.execution?.normalized_query || comparison.candidate_trace?.normalized_query || '기록 없음');
            const route = result?.orchestrator_v2?.route_plan?.intent;
            line('규칙 해석', comparison.rankings?.rule ? rankText(comparison.rankings.rule) : route ? `${names[route] || route} · 후보 점수 비교 대기` : rankText(null));
            const judgement = comparison.judgement;
            line('Qwen 해석', judgement ? `선택 의도: ${names[judgement.selected] || judgement.selected || '판단 보류'} / 추가 확인 판단: ${judgement.needs_clarification === true ? '필요' : judgement.needs_clarification === false ? '불필요' : '미기록'} (모델 의견)` : comparisonUnavailable(comparison));
            if (judgement?.reason) {
                const details = document.createElement('details'), summary = document.createElement('summary'), body = document.createElement('p');
                summary.textContent = 'Qwen 설명 원문'; body.textContent = judgement.reason;
                details.appendChild(summary); details.appendChild(body); host.appendChild(details);
            }
            if (comparison.judgement) {
                const j = comparison.judgement;
                line('Qwen이 추출한 조건', `위치 ${j.location || '미지정'} / 반경 ${j.radius || '미지정'} / 시간 ${j.time || '미지정'}`);
            }
            line('융합 비교', comparison.rankings?.simple_mix?.ranking?.length ? rankText(comparison.rankings.simple_mix) : comparisonUnavailable(comparison));
            if (['FAILED','QUEUE_FULL','INTERRUPTED'].includes(comparison.status)) {
                line('비교와 실행 구분', 'Qwen·융합 비교의 실패는 공간 검색 실패나 허용을 뜻하지 않습니다. 실제 실행 상태와 차단·추가 입력 사유를 확인하세요.');
                if (comparison.error) line('비교 실패 기록', comparison.error);
            }
            line('비교의 의미', '후보 점수이며 정확도나 실행 승인 값이 아닙니다. Qwen 해석은 검증된 지명·좌표를 대신하지 않습니다.');
        } else line('해석 비교', '규칙·Qwen·융합 비교를 기다리는 중입니다. 실제 처리 상태는 아래에 별도로 표시합니다.');
        if (coastal) {
            window.HarbourEvidence?.render(host, coastal.harbour_cards, generation);
            if (coastal.status === 'COMPLETED') paint('knowledge','원문 검색 완료',`${coastal.documents.length}개 발췌. 별도 근거 조회이며 지도 실행 승인이 아닙니다.`);
            if (coastal.embedding_coverage) line('본문·임베딩 적재', `검색 본문 ${coastal.embedding_coverage.total}개 / 임베딩 완료 ${coastal.embedding_coverage.embedded}개 · ${coastal.retrieval_method || ''}`);
            line('Dataset 원문 근거 검색', coastal.status === 'COMPLETED' ? `${coastal.documents.length}개 발췌 · ${coastal.knowledge_links?.length || 0}개 출처 연결` : `${coastal.status} · 검색 완료로 보지 않습니다.`);
            if (coastal.spatial_records?.length) {
                const audit=document.createElement('details'), caption=document.createElement('summary');
                caption.textContent='별도 원천 검색 기록 — 현재 답변의 직접 근거와 구분'; audit.appendChild(caption);
                for (const record of coastal.spatial_records) {
                    const row=document.createElement('p');
                    row.textContent=`${record.source_file} / ${record.source_member} / 행 ${record.row_index + 1} · 기하 형식 ${record.geometry_valid ? '유효' : '검토 필요'}`;
                    audit.appendChild(row);
                }
                host.appendChild(audit);
            }
            for (const doc of coastal.documents || []) {
                const title = `${doc.title} / ${doc.page_no ? `PDF ${doc.page_no}쪽` : doc.section}`;
                const detail = document.createElement('details'), caption = document.createElement('summary'), excerpt = document.createElement('p');
                caption.textContent = title; excerpt.textContent = doc.content; excerpt.style.whiteSpace = 'pre-wrap';
                detail.appendChild(caption); detail.appendChild(excerpt); host.appendChild(detail);
                line('출처', `${doc.metadata?.source_file || doc.source_id} · ${doc.metadata?.version || '판 미확인'}${doc.metadata?.extraction_warning ? ' · ' + doc.metadata.extraction_warning : ''}`);
            }
            if (coastal.documents?.length) {
                for (const port of coastal.harbour_records || []) line('연결된 항만 안내 기록', `${port.name} · ${port.properties?.ADR_KNM || ''} · ${port.properties?.ORIYR || '연도 미확인'}년 원천 · 대표점 ${JSON.stringify(port.geometry?.coordinates)} (입구 좌표 아님)`);
                line('Qwen 설명과 근거 대조', comparison?.judgement ? '위 Qwen 응답은 의도·슬롯 해석입니다. 이 발췌는 실제 원문 검색 결과이며, Qwen이 원문을 읽고 생성한 설명으로 표시하지 않습니다.' : 'Qwen 비교 대기 중에도 원문 근거를 확인할 수 있습니다.');
                line('자료 적용 범위', (coastal.limitations || []).join(' '));
                const button = document.createElement('button'); button.textContent = 'Qwen에 원문 근거를 주고 설명 비교';
                button.disabled = coastalModel?.status === 'RUNNING';
                button.addEventListener('click', () => {
                    const ticket = generation; coastalModel = {status:'RUNNING'}; explain();
                    fetch(`/api/v1/dataset-explanation?query=${encodeURIComponent(query)}`)
                        .then(r => { if (!r.ok) throw new Error('model unavailable'); return r.json(); })
                        .then(data => { if (ticket === generation) { coastalModel=data; explain(); } })
                        .catch(() => { if (ticket === generation) { coastalModel={status:'UNAVAILABLE'}; explain(); } });
                });
                host.appendChild(button);
                if (coastalModel) {
                    line('Qwen 원문 근거 비교', coastalModel.status);
                    for (const quote of coastalModel.quotes || []) line(`${quote.title} / ${quote.page_no ? `PDF ${quote.page_no}쪽` : quote.section}`, quote.quote);
                    line('인용 검증', '원문과 일치하는 인용만 표시합니다. 모델의 선택 적합도와 현재 항해 적용 가능성은 별도 검토 대상입니다.');
                }
            }
        }
        if (result) {
            const structured = result.structured_result || {};
            const location = structured.query_interpretation?.location_text || structured.location_text || structured.extracted_slots?.location_text;
            if (location) line('실제 위치 확인 대상', location);
            const modelLocation = comparison?.judgement?.location;
            if (location && modelLocation && String(location).replace(/\s/g,'') !== String(modelLocation).replace(/\s/g,'')) {
                line('위치 해석 차이', `Qwen의 “${modelLocation}”와 실제 요청 대상 “${location}”가 다릅니다. 원문의 세부 위치를 유지하며 모델 표현으로 기준점을 바꾸지 않습니다.`);
            }
            const steps = result.processing_steps || [];
            for (const step of steps.filter(s => ['실행 승인','도구 실행'].includes(s.step))) line(step.step, step.detail);
            if (structured.location_candidates?.length) {
                const polygons = structured.location_candidates.filter(c => c.place_id?.startsWith('s101-boundary:') && c.geometry_ref === c.place_id && c.place_version && c.crs === 'EPSG:4326').length;
                const parentOnly = structured.location_candidates.some(c => c.selection_scope === 'PARENT_PLACE_ONLY' || c.qualifier_binding_verified === false);
                const selectable = structured.location_candidates.filter(c => c.geometry && c.crs && c.selection_scope !== 'PARENT_PLACE_ONLY' && c.qualifier_binding_verified !== false).length;
                if (parentOnly) line('세부 위치 확인', '부모 항만 위치는 입구·출구 기준점으로 선택할 수 없습니다. 세부 위치의 좌표나 근거를 지정해 주세요.');
                line('후보 확인', polygons ? `원천 다각형 후보 ${polygons}개입니다. 출처와 버전을 확인하여 선택하면 서버가 실제 도형을 다시 검증합니다. 대표점 좌표로 대체하지 않습니다.` : selectable ? `${structured.location_candidates.length}개 후보 중 좌표·좌표계가 있는 후보 ${selectable}개를 확인할 수 있습니다. 아래 출처·위치를 확인하여 선택하세요. 후보 선택과 권위 지명 등록은 별개입니다.` : `후보 ${structured.location_candidates.length}개는 좌표가 미확정되어 선택할 수 없습니다. 경도·위도를 지정하거나 검증된 위치 근거를 추가해야 합니다.`);
            }
            line('현재 결과·다음 입력', locationAnalysis() || result.answer_text || result.summary || result.status);
        }
        refreshSummary();
    }
    function loadSupplementalEvidence() {
        const ticket = generation;
        const signal = globalThis.AbortSignal?.timeout(30000);
        fetch(`/api/v1/dataset-evidence?query=${encodeURIComponent(query)}`, {signal})
            .then(r => { if (!r.ok) throw new Error(`HTTP ${r.status}`); return r.json(); })
            .then(data => { if (ticket === generation && !result?.coastal_evidence) { coastal = data; explain(); } })
            .catch(() => {
                if (ticket === generation && !result?.coastal_evidence) {
                    coastal = {status:'UNAVAILABLE',documents:[]}; explain();
                }
            });
    }
    function begin(text, {deferEvidence = false} = {}) {
        query = text; result = comparison = coastal = coastalModel = null; finished = false; observed = {};
        generation++;
        if (!deferEvidence && typeof fetch === 'function') loadSupplementalEvidence();
        ids.forEach(id => paint(id, '대기', '현재 질의에서 아직 관측된 실행 기록이 없습니다.'));
        paint('routing', '진행 중'); explain();
    }
    function handle(event) {
        if (event.event === 'node_finished') {
            const agent = event.agent_result?.agent_name || '';
            const key = event.node === 'execute_agent' ? agentStage(agent) : stages[event.node];
            if (key) {
                const status = event.status === 'FAILED' ? '실행 오류'
                    : event.status === 'NEEDS_CLARIFICATION' ? '입력 확인 필요'
                    : key === 'routing' ? '완료' : '처리 기록';
                observed[key] = {status, detail: `${event.node}: ${event.status || '상태 미기록'}`};
                paint(key, status, observed[key].detail);
            }
        }
        if (event.event === 'completed') {
            finished = true; result = event.final_result || {status:event.status,summary:event.error_message};
            if (result.coastal_evidence) coastal = result.coastal_evidence;
            // The final receipt overrides transient node messages, including fast paths.
            ids.forEach(id => paint(id,'미실행','이 전문 단계의 실행 완료 기록이 없습니다.'));
            Object.entries(observed).forEach(([id, entry]) => paint(id, entry.status, entry.detail));
            if (!observed.routing) paint('routing', '응답 확인','최종 상태를 받았으며 별도 의도 노드가 기록되지 않았습니다.');
            const structured = result.structured_result || {};
            const steps = result.processing_steps || [];
            const approval = steps.find(s => s.step === '실행 승인');
            const sequenceVerified = structured.search_execution?.observation_version === 'target-sql-display/sequence-v1'
                && structured.search_execution?.identity_verified === true
                && structured.search_execution?.result_count_status === 'VERIFIED_SUBTASK_RESULT_SURFACES';
            if (sequenceVerified && structured.search_execution?.execution_attempted === true) {
                paint('validation', '하위 과업 승인 확인', approval?.detail);
            } else if (approval?.status === 'APPROVED') {
                paint('validation', '승인', approval.detail);
            } else if (approval && !observed.validation) {
                paint('validation', '미승인', approval.detail);
            }
            const candidates = structured.location_candidates || [];
            const run = steps.find(s => s.step === '도구 실행');
            const selected = structured.search_execution?.scope === 'selected_instance_lookup' ? 'spatial'
                : agentStage(result.agent_name || '');
            const execution = structured.search_execution || {};
            const observedComplete = execution.status === 'COMPLETED' && (!execution.observation_version ||
                (execution.identity_verified === true && ['execution_attempted','execution_started','tool_called','sql_executed'].every(k => execution[k] === true) && (execution.execution_succeeded === true || sequenceVerified)));
            if (selected && (candidates.length || run || execution.status || !observed[selected])) {
                paint(selected, candidates.length ? '후보 확인 대기' : run?.status === 'NOT_RUN' ? '미실행' : observedComplete ? execution.scope === 'selected_instance_lookup' ? '객체 ID 조회 완료' : '완료' : sequenceVerified && execution.status === 'PARTIAL' ? '일부 과업 완료' : execution.status === 'FAILED' ? '실행 오류' : observed[selected]?.status || '기록 확인 필요', run?.detail || result.summary);
            }
            if (candidates.length) paint('discovery','후보 발견',`${candidates.length}개 위치 후보 · 분석 원천 승인과 별개`);
            explain();
        }
        if (event.event === 'error') {
            if (!finished && !observed.routing) paint('routing','응답 오류',event.message);
            finished = true;
        }
    }
    function agentStage(agent) {
        if (/Spatial/i.test(agent)) return 'spatial';
        if (/AIS|Tracking|Traffic/i.test(agent)) return 'ais';
        if (/RAG|Knowledge/i.test(agent)) return 'knowledge';
        if (/Discovery/i.test(agent)) return 'discovery';
        if (/Accident|Risk|Reasoning/i.test(agent)) return 'reasoning';
        return null;
    }
    function acceptComparison(record) {
        if (record.query !== query) return;
        comparison = record; explain();
    }
    function end() { if (!finished) handle({event:'error',message:'최종 응답을 받기 전에 연결이 종료됐습니다.'}); }
    return {begin, handle, acceptComparison, end, refreshSummary, loadSupplementalEvidence};
})();
