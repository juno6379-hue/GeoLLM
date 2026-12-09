const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const path = require('node:path');
const {test} = require('node:test');
const vm = require('node:vm');

const html = readFileSync(path.join(__dirname, '../../services/orchestrator/static/index.html'), 'utf8');
const dashboardScript = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)]
    .find(([, script]) => script.includes('async function sendQuery'))[1];
const sendQuerySource = dashboardScript.slice(
    dashboardScript.indexOf('        async function sendQuery'),
    dashboardScript.indexOf('        window.addEventListener("DOMContentLoaded"', dashboardScript.indexOf('async function sendQuery'))
);

function harness(events) {
    const elements = new Map();
    const observed = {requests: [], renders: [], states: [], errors: []};
    function element() {
        return {style: {}, appendChild() {}, value: '', disabled: false, hidden: true};
    }
    const document = {
        createElement: element,
        getElementById(id) {
            if (!elements.has(id)) elements.set(id, element());
            return elements.get(id);
        }
    };
    const context = vm.createContext({
        document, window: {}, currentTaskId: null, activeLayers: [], TextDecoder, AbortSignal,
        fetch: async (url, options) => {
            observed.requests.push([url, JSON.parse(options.body)]);
            const sse = events.map(event => 'data: ' + JSON.stringify(event) + '\n\n').join('');
            return new Response(sse);
        },
        RadiusResults: {reset() {}, isRadius: result => result?.kind === 'spatial', render: result => observed.renders.push(result)},
        QuerySummary: {show() {}},
        IntentComparison: {begin() {}, watch() {}},
        ProcessingSteps: {reset() {}, render: result => observed.steps = result},
        ExecutionView: {begin() {}, handle: event => observed.states.push(event), refreshSummary() {}, loadSupplementalEvidence() {}},
        addLog() {},
        setAnalysisPanel: (status, text) => { if (status === '통신 오류') observed.errors.push(text); },
        map: {getBounds: () => ({getWest: () => 128, getSouth: () => 34, getEast: () => 130, getNorth: () => 36})},
        renderTraceData: data => observed.trace = data
    });
    vm.runInContext(sendQuerySource, context);
    return {document, observed, sendQuery: context.sendQuery};
}

const started = {event: 'started', task_id: 'task-1'};

test('Five recommended queries are separate from history', () => {
    const list = html.match(/<div class="preset-list"[^>]*>([\s\S]*?)<\/div>/)[1];
    assert.equal([...list.matchAll(/<button\b/g)].length, 5);
    assert.match(html, /id="chatHistory"[^>]*><\/div>/);
});

test('One SSE request connects the accepted task to analysis, map, and final trace', async () => {
    const ui = harness([
        started,
        {event: 'node_finished', node: 'create_plan', task_plan: {intent: 'SPATIAL_ANALYSIS'}},
        {event: 'completed', status: 'COMPLETED', debug_trace: {task_plan: {intent: 'SPATIAL_ANALYSIS'}},
            final_result: {task_id: 'task-1', kind: 'spatial', processing_steps: []}}
    ]);
    await Promise.all([ui.sendQuery({query: '부산항 침선을 찾아줘'}), ui.sendQuery({query: '중복 요청'})]);
    assert.equal(ui.observed.requests.length, 1);
    assert.equal(ui.observed.trace.task_id, 'task-1');
    assert.equal(ui.observed.trace.task_plan.intent, 'SPATIAL_ANALYSIS');
    assert.equal(ui.observed.renders[0], ui.observed.steps);
    assert.equal(ui.observed.renders[0].status, 'COMPLETED');
    assert.equal(ui.document.getElementById('resultTraceLink').hidden, false);
    assert.equal(ui.document.getElementById('sendBtn').disabled, false);
});

test('An incomplete stream or conflicting task ID cannot populate the map', async () => {
    for (const [events, expected] of [
        [[started], /연결이 종료/],
        [[started, {event: 'completed', final_result: {task_id: 'other', kind: 'spatial'}}], /작업 ID/]
    ]) {
        const ui = harness(events);
        await ui.sendQuery({query: '부산항 침선'});
        assert.match(ui.observed.errors[0], expected);
        assert.equal(ui.observed.renders.length, 0);
        assert.equal(ui.document.getElementById('sendBtn').disabled, false);
    }
});
