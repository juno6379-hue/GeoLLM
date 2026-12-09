(function () {
    "use strict";
    const sources = new Set(["projection.s101_feature_current", "projection.s101_feature_valid"]);
    let selected = null;
    function isRequest(query) {
        return /(?:선택|클릭)(?:한|된)\s*(?:이\s*|그\s*|해당\s*)?(?:객체|침선|난파선|등대|장애물|폴리곤|피처|[a-z][a-z0-9_-]*)|(?:이|그|해당)\s*객체|\b(?:selected|clicked|this|that)\s+(?:map\s+)?(?:feature|object|wreck|obstruction|lighthouse|polygon)\b/i.test(query || "");
    }
    function select(feature) {
        const props = feature?.properties || {};
        const id = feature?.id ?? props.feature_instance_id ?? props.feature_id ?? props.id;
        const source = feature?.source_ref || props.source_ref || props.source;
        if (!sources.has(source) || !/^[1-9][0-9]*$/.test(String(id)) || props.is_buffer || props.role === "search_area") return false;
        selected = {id: String(id), source_ref: source};
        const type = props.feature_type_name || props.feature_name || props.feature_type;
        if (typeof type === "string") selected.feature_type = type;
        for (const key of ["dataset_version_id", "source_dataset_id"]) {
            const value = feature?.[key] ?? props[key];
            if (value !== undefined && value !== null && /^[0-9]+$/.test(String(value))) selected[key] = String(value);
        }
        return true;
    }
    function forQuery(query) {
        if (!isRequest(query)) { selected = null; return {}; }
        return selected ? {selected_feature: {...selected}} : {};
    }
    function addControl(popup, feature, submit) {
        const props = feature?.properties || {};
        const source = feature?.source_ref || props.source_ref || props.source;
        if (!sources.has(source) || typeof submit !== "function") return;
        const button = document.createElement("button");
        button.type = "button";
        button.textContent = "이 객체의 실제 속성·정의 조회";
        button.addEventListener("click", function () {
            if (select(feature)) submit({query: "선택한 객체의 실제 속성값과 S-101 속성 정의를 설명해줘", spatialContext: forQuery("선택한 객체")});
        });
        popup.append(button);
    }
    window.SelectedObjectContext = {select, forQuery, addControl, isRequest};
})();
