(() => {
    const destinations = {
        chart: {target: 'map'},
        spatial: {target: 'query', placeholder: '예: 부산항 주변 침선을 찾아줘'},
        ais: {target: 'query', placeholder: '예: 부산항 AIS 통항량을 분석해줘'},
        timeseries: {target: 'query', placeholder: '예: 부산항의 최근 24시간 조위 변화 추이를 알려줘'},
        knowledge: {target: 'query', placeholder: '예: S-101의 Wreck 정의와 문서 근거를 알려줘'},
        report: {target: 'step-report'},
        validation: {workspace: 'evidence', target: 'evidenceApprovalPanel'}
    };

    function navigate() {
        const key = window.location.hash.slice(1);
        const destination = Object.hasOwn(destinations, key) ? destinations[key] : null;
        if (!destination) return;
        window.EvidenceWorkspace?.show(destination.workspace || 'dashboard');
        const target = document.getElementById(destination.target);
        if (destination.placeholder && target) {
            target.placeholder = destination.placeholder;
            target.focus();
        }
        target?.scrollIntoView({block: 'nearest'});
    }

    window.addEventListener('DOMContentLoaded', navigate);
    window.addEventListener('hashchange', navigate);
    document.addEventListener('click', event => {
        const link = event.target.closest('a.menu-item');
        if (link && link.hash && link.pathname === window.location.pathname &&
            link.hash === window.location.hash) navigate();
    });
})();
