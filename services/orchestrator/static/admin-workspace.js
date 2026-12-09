/* Keep administration in the GeoLLM navigation; API credentials stay in its service. */
document.addEventListener('DOMContentLoaded', () => {
    const content = document.querySelector('.content-area');
    const dashboardMenu = document.getElementById('dashboardMenu');
    if (!content || !dashboardMenu) return;
    const style = document.createElement('style');
    style.textContent = `
        .layout-main, .content-area { min-height:0; }
        #chatHistory { overflow-y:auto; overscroll-behavior:contain; scrollbar-gutter:stable; }
        #chatHistory:focus-visible { outline:2px solid #0284c7; outline-offset:-2px; }
        .chat-input-wrapper input { min-width:0; }
        #adminWorkspace { padding:24px; background:white; border:1px solid #e2e8f0; border-radius:8px; }
        #adminWorkspace h1 { margin-top:0; font-size:22px; }
        #adminWorkspace p { line-height:1.7; }
        #adminWorkspace a { color:#0369a1; }
        .workspace-mobile { flex-wrap:wrap; }
    `;
    document.head.append(style);
    const history = document.getElementById('chatHistory');
    if (history) {
        history.tabIndex = 0;
        history.setAttribute('role', 'region');
        history.setAttribute('aria-label', 'GeoLLM 질의와 답변 — 내부 스크롤');
    }
    const panel = document.createElement('section');
    panel.id = 'adminWorkspace';
    panel.hidden = true;
    panel.setAttribute('aria-label', '관리자');
    panel.innerHTML = '<h1 tabindex="-1">관리자</h1><h2>REST API · 라이선스 관리</h2><p>고객별 API 키 발급·폐기, 이용 기간, 허용 Stage, 호출 한도와 사용량을 관리합니다.</p><p role="status" id="adminServiceStatus">관리 서비스 연결을 확인합니다.</p><p><a id="adminServiceLink" hidden target="_blank" rel="noopener noreferrer">API · 라이선스 관리 열기 ↗</a></p><p>관리 서비스에서 관리자 인증 후 이용할 수 있습니다.</p><button type="button" id="adminServiceRetry">연결 다시 확인</button>';
    content.append(panel);
    const base = new URL(window.location.href);
    base.port = '3002'; base.pathname = '/'; base.search = ''; base.hash = '';
    panel.querySelector('#adminServiceLink').href = new URL('admin', base).href;
    const buttons = [];
    let checking = false;
    async function checkService() {
        if (checking) return;
        checking = true;
        const status = panel.querySelector('#adminServiceStatus');
        const retry = panel.querySelector('#adminServiceRetry');
        const link = panel.querySelector('#adminServiceLink');
        retry.disabled = true;
        link.hidden = true;
        status.textContent = '관리 서비스 연결 확인 중…';
        const controller = new AbortController();
        const timer = setTimeout(() => controller.abort(), 4000);
        try {
            const response = await fetch(new URL('health', base), {signal: controller.signal, cache:'no-store'});
            if (!response.ok) throw new Error();
            const health = await response.json();
            if (health.status !== 'ok' || health.service !== 's101-public-map') throw new Error();
            link.hidden = false;
            status.textContent = '관리 서비스에 연결되었습니다.';
        } catch {
            status.textContent = '관리 서비스에 연결되지 않았습니다. 서비스 시작 또는 주소 확인이 필요합니다.';
        } finally { clearTimeout(timer); checking = false; retry.disabled = false; }
    }
    function closeAdmin() {
        panel.hidden = true;
        for (const button of buttons) { button.classList.remove('active'); button.removeAttribute('aria-current'); }
    }
    function openAdmin() {
        for (const id of ['dashboardWorkspace', 'evidenceWorkspace']) {
            const workspace = document.getElementById(id);
            if (workspace) workspace.hidden = true;
        }
        for (const id of ['dashboardMenu', 'evidenceMenu']) {
            const button = document.getElementById(id);
            if (button) { button.classList.remove('active'); button.removeAttribute('aria-current'); }
        }
        panel.hidden = false;
        panel.querySelector('h1').focus({preventScroll:true});
        content.scrollTop = 0;
        for (const button of buttons) { button.classList.add('active'); button.setAttribute('aria-current', 'page'); }
        checkService();
    }
    function addButton(after, mobile) {
        const button = document.createElement('button');
        button.type = 'button'; button.textContent = '관리자';
        if (!mobile) { button.id = 'adminMenu'; button.className = 'menu-item workspace-menu'; }
        button.addEventListener('click', openAdmin);
        after.after(button); buttons.push(button);
    }
    addButton(dashboardMenu, false);
    const mobile = document.querySelector('.workspace-mobile');
    if (mobile?.firstElementChild) addButton(mobile.firstElementChild, true);
    document.addEventListener('click', event => {
        const button = event.target.closest('button');
        if (button && !buttons.includes(button) &&
            (button.id === 'dashboardMenu' || button.id === 'evidenceMenu' || button.parentElement === mobile)) closeAdmin();
    }, true);
    panel.querySelector('#adminServiceRetry').addEventListener('click', checkService);
});
