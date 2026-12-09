window.setupGoogleImagery = (viewer, originalLayer) => {
    const api = 'https://tile.googleapis.com';
    const button = document.getElementById('googleImageryButton');
    const dialog = document.getElementById('googleImageryDialog');
    const form = document.getElementById('googleImageryForm');
    const input = document.getElementById('googleImageryKey');
    const status = document.getElementById('imageryStatus');
    const credit = document.getElementById('googleImageryCredit');
    let layer;
    let removeMoveListener;

    function message(text) {
        status.textContent = text;
        status.hidden = !text;
    }

    async function request(url, init) {
        const response = await fetch(url, {...init, signal: AbortSignal.timeout(12000)});
        if (!response.ok) throw new Error(`Google Maps Tile API 오류 (HTTP ${response.status}).`);
        return response.json();
    }

    function restoreBase(text) {
        removeMoveListener?.();
        removeMoveListener = undefined;
        if (layer) viewer.imageryLayers.remove(layer);
        layer = undefined;
        originalLayer.show = true;
        credit.hidden = true;
        credit.textContent = '';
        button.textContent = 'Google 위성영상';
        message(text);
    }

    async function apply(key) {
        const info = await request(`${api}/v1/createSession?${new URLSearchParams({key})}`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({mapType: 'satellite', language: 'ko-KR', region: 'KR'})
        });
        if (!info.session) throw new Error('Google 위성영상 세션을 받지 못했습니다.');

        const params = new URLSearchParams({key, session: info.session});
        const degrees = Cesium.Math.toDegrees;
        const longitude = angle => Math.max(-180, Math.min(180, degrees(angle)));
        const latitude = angle => Math.max(-85.0511, Math.min(85.0511, degrees(angle)));
        let latestViewport = 0;

        async function loadCredit() {
            const rect = viewer.camera.computeViewRectangle() ?? Cesium.Rectangle.MAX_VALUE;
            const width = Math.max(1e-8, degrees(rect.width));
            const pixels = viewer.scene.canvas.clientWidth;
            const zoom = Math.max(0, Math.min(22, Math.round(Math.log2(pixels * 360 / (256 * width)))));
            const viewport = new URLSearchParams(params);
            for (const [name, value] of Object.entries({
                zoom, north: latitude(rect.north), south: latitude(rect.south),
                east: longitude(rect.east), west: longitude(rect.west)
            })) viewport.set(name, value);
            const data = await request(`${api}/tile/v1/viewport?${viewport}`);
            if (!data.copyright) throw new Error('Google 위성영상 출처 정보를 받지 못했습니다.');
            return '배경 위성영상 · Google Maps · ' + data.copyright;
        }

        credit.textContent = await loadCredit();
        const provider = new Cesium.UrlTemplateImageryProvider({
            url: `${api}/v1/2dtiles/{z}/{x}/{y}?${params}`,
            tileWidth: info.tileWidth ?? 256,
            tileHeight: info.tileHeight ?? 256,
            maximumLevel: 20
        });
        const activeLayer = viewer.imageryLayers.addImageryProvider(provider, 0);
        layer = activeLayer;
        originalLayer.show = false;
        credit.hidden = false;
        provider.errorEvent.addEventListener(error => {
            if (layer !== activeLayer) return;
            const code = error.error?.statusCode ?? error.statusCode;
            if (code === 403 || code === 401) {
                restoreBase('Google 타일을 불러오지 못해 기존 배경으로 돌아갔습니다. API 키 제한과 사용량을 확인해 주세요.');
            } else {
                message('일부 Google 타일을 불러오지 못했습니다.');
            }
        });
        removeMoveListener = viewer.camera.moveEnd.addEventListener(() => {
            const version = ++latestViewport;
            loadCredit().then(text => {
                if (layer === activeLayer && version === latestViewport) credit.textContent = text;
            }).catch(() => {
                if (layer === activeLayer && version === latestViewport) {
                    restoreBase('Google 영상 출처를 갱신하지 못해 기존 배경으로 돌아갔습니다.');
                }
            });
        });
        button.textContent = '기존 배경으로 돌아가기';
        message('');
    }

    button.addEventListener('click', () => {
        if (layer) restoreBase('');
        else dialog.showModal();
    });
    document.getElementById('cancelGoogleImagery').addEventListener('click', () => dialog.close());
    dialog.addEventListener('close', () => form.reset());
    form.addEventListener('submit', async event => {
        event.preventDefault();
        const key = input.value.trim();
        if (!key) return;
        dialog.close();
        button.disabled = true;
        message('Google 위성영상을 연결하는 중입니다.');
        try {
            await apply(key);
        } catch (error) {
            restoreBase(error instanceof Error ? error.message : 'Google 영상 연결에 실패했습니다.');
        } finally {
            button.disabled = false;
        }
    });
};
