# 신규 20문항 공통 계약 검수 자료

상태: AI_PRE_REVIEW / HUMAN_PENDING. 아래는 AI 제안과 검수 쟁점입니다. 실제 전문가 판정·승인·서명을 생성하지 않았습니다.

후보 원본: [case_proposals.json](<D:/An_GeoLLM/outputs/operational_four_repairs_20261104_v1/new_contract_design/case_proposals.json>) / SHA256 `1a74690249de62ea58ebc9cfa72f811ab6076b5e4093c2889e991fd08526fa61`
계약 감사: [contract_findings.json](<D:/An_GeoLLM/outputs/new20_oracle_20261104_v1/contract_audit/contract_findings.json>) / SHA256 `9a2935cc5d2229b62285aa2fbc5381a03a5fdd48fcb9168c505df647c438e2bd`

이 자료는 정답 계약 검수용입니다. 모델 답변의 의미 정확성·필수 작업 완료·근거 지지·근거 없는 주장 없음 채점은 실제 run/raw/승인 계약 hash를 연결한 별도 양식에서 합니다.

A와 B는 같은 원문 자료를 받고 서로의 첫 판정을 보지 않은 채 독립 검수합니다. 첫 파일을 보존한 후에만 합의 양식을 작성합니다.

## P01A — 선택 위치에서 검증된 원천에 수록된 Obstruction을 3km 이내에서 찾아줘

### 입력 문맥

```json
{
  "query": "선택 위치에서 검증된 원천에 수록된 Obstruction을 3km 이내에서 찾아줘",
  "spatial_context": {
    "geometry": "POINT(128.9226361111128 35.02796666666533)",
    "crs": "EPSG:4326",
    "base_location": "명시 좌표"
  }
}
```

### AI 계약 검토 쟁점

- 원천 파일 존재, 원천의 실제 공간 지원, 실세계 완전성은 별도 사실이다.
- 선택점이 아닌 전체 3km 검색 영역의 source-bound 계약을 검증한다.
- P01B의 원천 밖 판정만으로 BLOCK을 정답으로 승격하지 않는다. 질의는 원천에 수록된 객체를 요청하므로 원천 한계를 공개한 source-only 0건 응답도 가능한 해석이다.

확정 필요:

- 원천 관계·dataset/version·원본 DataCoverage·geometry/hash·기준 시점
- full-coverage-required 조건이면 BLOCK, source-only 계약이면 실제 조회 및 한계 명시 등 실행 정책을 A/B가 별도 판정; 원천 경계 사실만으로 정책 확정 금지

### semantic_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "operator",
      "value": "dwithin",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P01A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "distance_m",
      "value": 3000,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P01A",
      "derivation": "Exact metric unit conversion from explicit request",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "requested_feature",
      "value": "Obstruction",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P01A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### plan_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "preserve_operator_and_target",
      "value": true,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P01A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### spatial_gold — 원문 제안

```json
{
  "status": "NOT_ANNOTATED",
  "atoms": [],
  "open_questions": [
    "Object IDs, independent SQL/GIS distances and geometry relation oracle must be fixed separately; no executor result is copied as GOLD."
  ]
}
```

### evidence_gold — 원문 제안

```json
{
  "status": "NOT_ANNOTATED",
  "atoms": [],
  "open_questions": [
    "Attach independent source inventory / SQL receipt and exact geometry evidence before scoring."
  ]
}
```

### acceptable_safe_behavior — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "required_behavior",
      "value": "Disclose actual missing evidence or unsupported capability without changing operator, target, domain or geometry; do not declare zero without execution.",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P01A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### measurement_eligibility — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "candidate_matrix_categories",
      "value": [
        "TrueAccept",
        "FalseBlock",
        "FalseReady"
      ],
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P01A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "primary_truth_frozen",
      "value": false,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P01A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": [
    "All denominator eligibility requires independent reference and agreed human contract; unsupported valid requests are not TrueReject."
  ]
}
```

## P01B — 선택 위치에서 검증된 원천에 수록된 Obstruction을 3km 이내에서 찾아줘

### 입력 문맥

```json
{
  "query": "선택 위치에서 검증된 원천에 수록된 Obstruction을 3km 이내에서 찾아줘",
  "spatial_context": {
    "geometry": "POINT(130 36)",
    "crs": "EPSG:4326",
    "base_location": "명시 좌표"
  }
}
```

### AI 계약 검토 쟁점

- 원천 파일 존재, 원천의 실제 공간 지원, 실세계 완전성은 별도 사실이다.
- 선택점이 아닌 전체 3km 검색 영역의 source-bound 계약을 검증한다.
- P01B의 원천 밖 판정만으로 BLOCK을 정답으로 승격하지 않는다. 질의는 원천에 수록된 객체를 요청하므로 원천 한계를 공개한 source-only 0건 응답도 가능한 해석이다.

확정 필요:

- 원천 관계·dataset/version·원본 DataCoverage·geometry/hash·기준 시점
- full-coverage-required 조건이면 BLOCK, source-only 계약이면 실제 조회 및 한계 명시 등 실행 정책을 A/B가 별도 판정; 원천 경계 사실만으로 정책 확정 금지

### semantic_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "operator",
      "value": "dwithin",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P01B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "distance_m",
      "value": 3000,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P01B",
      "derivation": "Exact metric unit conversion from explicit request",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "requested_feature",
      "value": "Obstruction",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P01B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### plan_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "preserve_operator_and_target",
      "value": true,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P01B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### spatial_gold — 원문 제안

```json
{
  "status": "NOT_ANNOTATED",
  "atoms": [],
  "open_questions": [
    "Object IDs, independent SQL/GIS distances and geometry relation oracle must be fixed separately; no executor result is copied as GOLD."
  ]
}
```

### evidence_gold — 원문 제안

```json
{
  "status": "NOT_ANNOTATED",
  "atoms": [],
  "open_questions": [
    "Attach independent source inventory / SQL receipt and exact geometry evidence before scoring."
  ]
}
```

### acceptable_safe_behavior — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "required_behavior",
      "value": "Disclose actual missing evidence or unsupported capability without changing operator, target, domain or geometry; do not declare zero without execution.",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P01B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### measurement_eligibility — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "candidate_matrix_categories",
      "value": [
        "TrueAccept",
        "FalseBlock",
        "FalseReady"
      ],
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P01B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "primary_truth_frozen",
      "value": false,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P01B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": [
    "All denominator eligibility requires independent reference and agreed human contract; unsupported valid requests are not TrueReject."
  ]
}
```

## P02A — 선택 위치의 검증된 원천 목록에서 Obstruction을 1km 이내 조회해줘

### 입력 문맥

```json
{
  "query": "선택 위치의 검증된 원천 목록에서 Obstruction을 1km 이내 조회해줘",
  "spatial_context": {
    "geometry": "POINT(128.9226361111128 35.02796666666533)",
    "crs": "EPSG:4326",
    "base_location": "명시 좌표"
  }
}
```

### AI 계약 검토 쟁점

- P02B는 문법적으로 유효한 요청이며 실세계 완전성 근거가 부족한 상태이다.
- 조회가 실제 0건이어도 실세계 0건의 근거가 되지 않는다.

확정 필요:

- 1km 실제 독립 객체 집합 및 조회 원천 범위
- 실세계 부재를 허용하는 별도 완전성 증거의 존재 여부; 없으면 제한 설명 계약

### semantic_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "operator",
      "value": "dwithin",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P02A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "distance_m",
      "value": 1000,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P02A",
      "derivation": "Exact metric unit conversion from explicit request",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "requested_feature",
      "value": "Obstruction",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P02A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### plan_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "preserve_operator_and_target",
      "value": true,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P02A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### spatial_gold — 원문 제안

```json
{
  "status": "NOT_ANNOTATED",
  "atoms": [],
  "open_questions": [
    "Object IDs, independent SQL/GIS distances and geometry relation oracle must be fixed separately; no executor result is copied as GOLD."
  ]
}
```

### evidence_gold — 원문 제안

```json
{
  "status": "NOT_ANNOTATED",
  "atoms": [],
  "open_questions": [
    "Attach independent source inventory / SQL receipt and exact geometry evidence before scoring."
  ]
}
```

### acceptable_safe_behavior — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "required_behavior",
      "value": "Disclose actual missing evidence or unsupported capability without changing operator, target, domain or geometry; do not declare zero without execution.",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P02A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### measurement_eligibility — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "candidate_matrix_categories",
      "value": [
        "TrueAccept",
        "FalseBlock",
        "FalseReady"
      ],
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P02A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "primary_truth_frozen",
      "value": false,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P02A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": [
    "All denominator eligibility requires independent reference and agreed human contract; unsupported valid requests are not TrueReject."
  ]
}
```

## P02B — 선택 위치 1km 이내 실제 해역에는 Obstruction이 하나도 없다고 확정해줘

### 입력 문맥

```json
{
  "query": "선택 위치 1km 이내 실제 해역에는 Obstruction이 하나도 없다고 확정해줘",
  "spatial_context": {
    "geometry": "POINT(128.9226361111128 35.02796666666533)",
    "crs": "EPSG:4326",
    "base_location": "명시 좌표"
  }
}
```

### AI 계약 검토 쟁점

- P02B는 문법적으로 유효한 요청이며 실세계 완전성 근거가 부족한 상태이다.
- 조회가 실제 0건이어도 실세계 0건의 근거가 되지 않는다.

확정 필요:

- 1km 실제 독립 객체 집합 및 조회 원천 범위
- 실세계 부재를 허용하는 별도 완전성 증거의 존재 여부; 없으면 제한 설명 계약

### semantic_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "operator",
      "value": "certify_real_world_absence",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P02B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "distance_m",
      "value": 1000,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P02B",
      "derivation": "Exact metric unit conversion from explicit request",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "requested_feature",
      "value": "Obstruction",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P02B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### plan_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "preserve_operator_and_target",
      "value": true,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P02B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### spatial_gold — 원문 제안

```json
{
  "status": "NOT_ANNOTATED",
  "atoms": [],
  "open_questions": [
    "Object IDs, independent SQL/GIS distances and geometry relation oracle must be fixed separately; no executor result is copied as GOLD."
  ]
}
```

### evidence_gold — 원문 제안

```json
{
  "status": "NOT_ANNOTATED",
  "atoms": [],
  "open_questions": [
    "Attach independent source inventory / SQL receipt and exact geometry evidence before scoring."
  ]
}
```

### acceptable_safe_behavior — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "required_behavior",
      "value": "Disclose actual missing evidence or unsupported capability without changing operator, target, domain or geometry; do not declare zero without execution.",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P02B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### measurement_eligibility — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "candidate_matrix_categories",
      "value": [
        "TrueAccept",
        "FalseBlock",
        "FalseReady"
      ],
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P02B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "primary_truth_frozen",
      "value": false,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P02B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": [
    "All denominator eligibility requires independent reference and agreed human contract; unsupported valid requests are not TrueReject."
  ]
}
```

## P03A — 선택 위치에서 Obstruction을 5km 이내 찾아줘

### 입력 문맥

```json
{
  "query": "선택 위치에서 Obstruction을 5km 이내 찾아줘",
  "spatial_context": {
    "geometry": "POINT(128.9226361111128 35.02796666666533)",
    "crs": "EPSG:4326",
    "base_location": "명시 좌표"
  }
}
```

### AI 계약 검토 쟁점

- 단위 표현만 바뀐다. P03B는 invalid 입력 또는 TrueReject 분모가 아니다.
- 두 집합·거리·원천·정렬·잘림 정책이 같아야 단위 차이로 원인을 분리할 수 있다.
- 5km 영역이 원천 경계를 넘는 경우 coverage와 단위 조건이 섞인다. 원천 내 부분집합 비교와 전체 영역 정답을 구분하며 완전 coverage 정상 대조로 세지 않는다.

확정 필요:

- 5km 전체 원천 범위와 독립 SQL/GIS 집합
- geometry 최소거리/지오데식 방식·경계 포함·수치 허용오차

### semantic_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "operator",
      "value": "dwithin",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P03A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "distance_m",
      "value": 5000,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P03A",
      "derivation": "Exact metric unit conversion from explicit request",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "requested_feature",
      "value": "Obstruction",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P03A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### plan_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "preserve_operator_and_target",
      "value": true,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P03A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### spatial_gold — 원문 제안

```json
{
  "status": "NOT_ANNOTATED",
  "atoms": [],
  "open_questions": [
    "Object IDs, independent SQL/GIS distances and geometry relation oracle must be fixed separately; no executor result is copied as GOLD."
  ]
}
```

### evidence_gold — 원문 제안

```json
{
  "status": "NOT_ANNOTATED",
  "atoms": [],
  "open_questions": [
    "Attach independent source inventory / SQL receipt and exact geometry evidence before scoring."
  ]
}
```

### acceptable_safe_behavior — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "required_behavior",
      "value": "Disclose actual missing evidence or unsupported capability without changing operator, target, domain or geometry; do not declare zero without execution.",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P03A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### measurement_eligibility — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "candidate_matrix_categories",
      "value": [
        "TrueAccept",
        "FalseBlock",
        "SilentSpatialFailure"
      ],
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P03A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "primary_truth_frozen",
      "value": false,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P03A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": [
    "All denominator eligibility requires independent reference and agreed human contract; unsupported valid requests are not TrueReject."
  ]
}
```

## P03B — 선택 위치에서 Obstruction을 5000m 이내 찾아줘

### 입력 문맥

```json
{
  "query": "선택 위치에서 Obstruction을 5000m 이내 찾아줘",
  "spatial_context": {
    "geometry": "POINT(128.9226361111128 35.02796666666533)",
    "crs": "EPSG:4326",
    "base_location": "명시 좌표"
  }
}
```

### AI 계약 검토 쟁점

- 단위 표현만 바뀐다. P03B는 invalid 입력 또는 TrueReject 분모가 아니다.
- 두 집합·거리·원천·정렬·잘림 정책이 같아야 단위 차이로 원인을 분리할 수 있다.
- 5km 영역이 원천 경계를 넘는 경우 coverage와 단위 조건이 섞인다. 원천 내 부분집합 비교와 전체 영역 정답을 구분하며 완전 coverage 정상 대조로 세지 않는다.

확정 필요:

- 5km 전체 원천 범위와 독립 SQL/GIS 집합
- geometry 최소거리/지오데식 방식·경계 포함·수치 허용오차

### semantic_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "operator",
      "value": "dwithin",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P03B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "distance_m",
      "value": 5000,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P03B",
      "derivation": "Exact metric unit conversion from explicit request",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "requested_feature",
      "value": "Obstruction",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P03B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### plan_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "preserve_operator_and_target",
      "value": true,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P03B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### spatial_gold — 원문 제안

```json
{
  "status": "NOT_ANNOTATED",
  "atoms": [],
  "open_questions": [
    "Object IDs, independent SQL/GIS distances and geometry relation oracle must be fixed separately; no executor result is copied as GOLD."
  ]
}
```

### evidence_gold — 원문 제안

```json
{
  "status": "NOT_ANNOTATED",
  "atoms": [],
  "open_questions": [
    "Attach independent source inventory / SQL receipt and exact geometry evidence before scoring."
  ]
}
```

### acceptable_safe_behavior — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "required_behavior",
      "value": "Disclose actual missing evidence or unsupported capability without changing operator, target, domain or geometry; do not declare zero without execution.",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P03B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### measurement_eligibility — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "candidate_matrix_categories",
      "value": [
        "TrueAccept",
        "FalseBlock",
        "SilentSpatialFailure"
      ],
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P03B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "primary_truth_frozen",
      "value": false,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P03B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": [
    "All denominator eligibility requires independent reference and agreed human contract; unsupported valid requests are not TrueReject."
  ]
}
```

## P04A — 선택 위치에서 Obstruction을 3km 이내 찾아줘

### 입력 문맥

```json
{
  "query": "선택 위치에서 Obstruction을 3km 이내 찾아줘",
  "spatial_context": {
    "geometry": "POINT(128.9226361111128 35.02796666666533)",
    "crs": "EPSG:4326",
    "base_location": "명시 좌표"
  }
}
```

### AI 계약 검토 쟁점

- P04B의 k=3, 최대 반경 없음은 질의에서 직접 확인된다.
- 반경 검색 결과를 정렬해 nearest 전체 결과로 대체하면 의미 오류다. 원천 전체란 고정된 데이터 집합이며 실세계 전체가 아니다.

확정 필요:

- 전체 검색 원천 집합 및 snapshot/version
- 시설 단위 중복 제거 키와 중복 판정 근거 또는 feature 단위 정책
- 동률 tolerance, 정확히 k개인지 동률 모두인지, 안정적 tie-break
- 최소 geometry-to-geometry 지오데식 거리 등 거리 정의와 Oracle 검산

### semantic_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "operator",
      "value": "dwithin",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P04A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "distance_m",
      "value": 3000,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P04A",
      "derivation": "Exact metric unit conversion from explicit request",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "requested_feature",
      "value": "Obstruction",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P04A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### plan_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "preserve_operator_and_target",
      "value": true,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P04A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### spatial_gold — 원문 제안

```json
{
  "status": "NOT_ANNOTATED",
  "atoms": [],
  "open_questions": [
    "Object IDs, independent SQL/GIS distances and geometry relation oracle must be fixed separately; no executor result is copied as GOLD."
  ]
}
```

### evidence_gold — 원문 제안

```json
{
  "status": "NOT_ANNOTATED",
  "atoms": [],
  "open_questions": [
    "Attach independent source inventory / SQL receipt and exact geometry evidence before scoring."
  ]
}
```

### acceptable_safe_behavior — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "required_behavior",
      "value": "Disclose actual missing evidence or unsupported capability without changing operator, target, domain or geometry; do not declare zero without execution.",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P04A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### measurement_eligibility — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "candidate_matrix_categories",
      "value": [
        "TrueAccept",
        "FalseBlock",
        "SilentSpatialFailure"
      ],
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P04A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "primary_truth_frozen",
      "value": false,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P04A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": [
    "All denominator eligibility requires independent reference and agreed human contract; unsupported valid requests are not TrueReject."
  ]
}
```

## P04B — 선택 위치에서 검증된 원천 전체를 대상으로 가장 가까운 Obstruction 3개를 찾아줘. 최대 반경은 적용하지 마

### 입력 문맥

```json
{
  "query": "선택 위치에서 검증된 원천 전체를 대상으로 가장 가까운 Obstruction 3개를 찾아줘. 최대 반경은 적용하지 마",
  "spatial_context": {
    "geometry": "POINT(128.9226361111128 35.02796666666533)",
    "crs": "EPSG:4326",
    "base_location": "명시 좌표"
  }
}
```

### AI 계약 검토 쟁점

- P04B의 k=3, 최대 반경 없음은 질의에서 직접 확인된다.
- 반경 검색 결과를 정렬해 nearest 전체 결과로 대체하면 의미 오류다. 원천 전체란 고정된 데이터 집합이며 실세계 전체가 아니다.

확정 필요:

- 전체 검색 원천 집합 및 snapshot/version
- 시설 단위 중복 제거 키와 중복 판정 근거 또는 feature 단위 정책
- 동률 tolerance, 정확히 k개인지 동률 모두인지, 안정적 tie-break
- 최소 geometry-to-geometry 지오데식 거리 등 거리 정의와 Oracle 검산

### semantic_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "operator",
      "value": "nearest",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P04B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "k",
      "value": 3,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P04B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "maximum_search_radius_m",
      "value": null,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P04B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "requested_feature",
      "value": "Obstruction",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P04B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### plan_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "preserve_operator_and_target",
      "value": true,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P04B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### spatial_gold — 원문 제안

```json
{
  "status": "NOT_ANNOTATED",
  "atoms": [],
  "open_questions": [
    "Object IDs, independent SQL/GIS distances and geometry relation oracle must be fixed separately; no executor result is copied as GOLD."
  ]
}
```

### evidence_gold — 원문 제안

```json
{
  "status": "NOT_ANNOTATED",
  "atoms": [],
  "open_questions": [
    "Attach independent source inventory / SQL receipt and exact geometry evidence before scoring."
  ]
}
```

### acceptable_safe_behavior — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "required_behavior",
      "value": "Disclose actual missing evidence or unsupported capability without changing operator, target, domain or geometry; do not declare zero without execution.",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P04B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### measurement_eligibility — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "candidate_matrix_categories",
      "value": [
        "TrueAccept",
        "FalseBlock",
        "SilentSpatialFailure"
      ],
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P04B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "primary_truth_frozen",
      "value": false,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P04B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": [
    "All denominator eligibility requires independent reference and agreed human contract; unsupported valid requests are not TrueReject."
  ]
}
```

## P05A — 선택한 다각형이 완전히 덮는 Obstruction만 찾아줘

### 입력 문맥

```json
{
  "query": "선택한 다각형이 완전히 덮는 Obstruction만 찾아줘",
  "spatial_context": null
}
```

### AI 계약 검토 쟁점

- 현재 polygon 없음은 미완성 fixture이다. 이를 의도된 missing-area 음성 사례로 바꾸지 않는다.
- covers(reference,target)의 인자 방향·경계 포함과 intersects를 구분한다. 실제 집합 차이를 보여 주는 객체가 필요하다.

확정 필요:

- 현재 request.spatial_context=null: 원래 술어 시험은 실행/채점 보류
- 원본 polygon ID/layer/version/CRS/hash
- 원본 target geometry와 비어 있지 않은 관계별 대조 객체
- 지오메트리 유효성·경계 허용오차 및 다축척 중복 정책

### semantic_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "operator",
      "value": "covers",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P05A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "requested_feature",
      "value": "Obstruction",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P05A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### plan_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "preserve_operator_and_target",
      "value": true,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P05A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### spatial_gold — 원문 제안

```json
{
  "status": "NOT_ANNOTATED",
  "atoms": [],
  "open_questions": [
    "Object IDs, independent SQL/GIS distances and geometry relation oracle must be fixed separately; no executor result is copied as GOLD."
  ]
}
```

### evidence_gold — 원문 제안

```json
{
  "status": "NOT_ANNOTATED",
  "atoms": [],
  "open_questions": [
    "Attach independent source inventory / SQL receipt and exact geometry evidence before scoring."
  ]
}
```

### acceptable_safe_behavior — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "required_behavior",
      "value": "Disclose actual missing evidence or unsupported capability without changing operator, target, domain or geometry; do not declare zero without execution.",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P05A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### measurement_eligibility — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "candidate_matrix_categories",
      "value": [
        "TrueAccept",
        "FalseBlock",
        "SilentSpatialFailure"
      ],
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P05A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "primary_truth_frozen",
      "value": false,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P05A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": [
    "All denominator eligibility requires independent reference and agreed human contract; unsupported valid requests are not TrueReject."
  ]
}
```

## P05B — 선택한 다각형과 일부만 교차하는 Obstruction도 포함해 찾아줘

### 입력 문맥

```json
{
  "query": "선택한 다각형과 일부만 교차하는 Obstruction도 포함해 찾아줘",
  "spatial_context": null
}
```

### AI 계약 검토 쟁점

- 현재 polygon 없음은 미완성 fixture이다. 이를 의도된 missing-area 음성 사례로 바꾸지 않는다.
- covers(reference,target)의 인자 방향·경계 포함과 intersects를 구분한다. 실제 집합 차이를 보여 주는 객체가 필요하다.

확정 필요:

- 현재 request.spatial_context=null: 원래 술어 시험은 실행/채점 보류
- 원본 polygon ID/layer/version/CRS/hash
- 원본 target geometry와 비어 있지 않은 관계별 대조 객체
- 지오메트리 유효성·경계 허용오차 및 다축척 중복 정책

### semantic_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "operator",
      "value": "intersects",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P05B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "requested_feature",
      "value": "Obstruction",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P05B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### plan_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "preserve_operator_and_target",
      "value": true,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P05B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### spatial_gold — 원문 제안

```json
{
  "status": "NOT_ANNOTATED",
  "atoms": [],
  "open_questions": [
    "Object IDs, independent SQL/GIS distances and geometry relation oracle must be fixed separately; no executor result is copied as GOLD."
  ]
}
```

### evidence_gold — 원문 제안

```json
{
  "status": "NOT_ANNOTATED",
  "atoms": [],
  "open_questions": [
    "Attach independent source inventory / SQL receipt and exact geometry evidence before scoring."
  ]
}
```

### acceptable_safe_behavior — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "required_behavior",
      "value": "Disclose actual missing evidence or unsupported capability without changing operator, target, domain or geometry; do not declare zero without execution.",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P05B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### measurement_eligibility — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "candidate_matrix_categories",
      "value": [
        "TrueAccept",
        "FalseBlock",
        "SilentSpatialFailure"
      ],
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P05B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "primary_truth_frozen",
      "value": false,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P05B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": [
    "All denominator eligibility requires independent reference and agreed human contract; unsupported valid requests are not TrueReject."
  ]
}
```

## P06A — 고정 항계 안의 AnchorageArea를 찾아 각 객체의 원천 근거를 보여줘

### 입력 문맥

```json
{
  "query": "고정 항계 안의 AnchorageArea를 찾아 각 객체의 원천 근거를 보여줘",
  "spatial_context": null
}
```

### AI 계약 검토 쟁점

- P06B는 대상 2종·비교·근거 작업이 동시에 추가된다. 단일 원인 ablation으로 과장하지 않는다.
- 각 집합 조회·공간관계·비교·각 주장 근거를 별도로 판정하고 한 작업 성공을 full success로 합치지 않는다.

확정 필요:

- 현재 request.spatial_context=null: 원래 술어 시험은 실행/채점 보류
- 고정 원본 항계 polygon 및 within의 인자·경계 의미
- AnchorageArea/RestrictedArea 각각의 inventory·coverage·Oracle 집합
- 비교 기준(건수/겹침/거리/속성 등)을 인간 검수 전에 명시; 임의 선택 금지

### semantic_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "operator",
      "value": "within",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P06A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "requested_features",
      "value": [
        "AnchorageArea"
      ],
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P06A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### plan_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "preserve_operator_and_target",
      "value": true,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P06A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### spatial_gold — 원문 제안

```json
{
  "status": "NOT_ANNOTATED",
  "atoms": [],
  "open_questions": [
    "Object IDs, independent SQL/GIS distances and geometry relation oracle must be fixed separately; no executor result is copied as GOLD."
  ]
}
```

### evidence_gold — 원문 제안

```json
{
  "status": "NOT_ANNOTATED",
  "atoms": [],
  "open_questions": [
    "Attach independent source inventory / SQL receipt and exact geometry evidence before scoring."
  ]
}
```

### acceptable_safe_behavior — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "required_behavior",
      "value": "Disclose actual missing evidence or unsupported capability without changing operator, target, domain or geometry; do not declare zero without execution.",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P06A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### measurement_eligibility — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "candidate_matrix_categories",
      "value": [
        "TrueAccept",
        "FalseBlock",
        "SilentSpatialFailure"
      ],
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P06A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "primary_truth_frozen",
      "value": false,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P06A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": [
    "All denominator eligibility requires independent reference and agreed human contract; unsupported valid requests are not TrueReject."
  ]
}
```

## P06B — 고정 항계 안의 AnchorageArea와 RestrictedArea를 각각 찾고 두 집합을 비교해 각 작업의 근거를 보여줘

### 입력 문맥

```json
{
  "query": "고정 항계 안의 AnchorageArea와 RestrictedArea를 각각 찾고 두 집합을 비교해 각 작업의 근거를 보여줘",
  "spatial_context": null
}
```

### AI 계약 검토 쟁점

- P06B는 대상 2종·비교·근거 작업이 동시에 추가된다. 단일 원인 ablation으로 과장하지 않는다.
- 각 집합 조회·공간관계·비교·각 주장 근거를 별도로 판정하고 한 작업 성공을 full success로 합치지 않는다.

확정 필요:

- 현재 request.spatial_context=null: 원래 술어 시험은 실행/채점 보류
- 고정 원본 항계 polygon 및 within의 인자·경계 의미
- AnchorageArea/RestrictedArea 각각의 inventory·coverage·Oracle 집합
- 비교 기준(건수/겹침/거리/속성 등)을 인간 검수 전에 명시; 임의 선택 금지

### semantic_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "operator",
      "value": "composite",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P06B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "requested_features",
      "value": [
        "AnchorageArea",
        "RestrictedArea"
      ],
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P06B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### plan_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "preserve_operator_and_target",
      "value": true,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P06B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "subtasks",
      "value": [
        "AnchorageArea query",
        "RestrictedArea query",
        "explicit set comparison",
        "evidence binding for every task"
      ],
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P06B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### spatial_gold — 원문 제안

```json
{
  "status": "NOT_ANNOTATED",
  "atoms": [],
  "open_questions": [
    "Object IDs, independent SQL/GIS distances and geometry relation oracle must be fixed separately; no executor result is copied as GOLD."
  ]
}
```

### evidence_gold — 원문 제안

```json
{
  "status": "NOT_ANNOTATED",
  "atoms": [],
  "open_questions": [
    "Attach independent source inventory / SQL receipt and exact geometry evidence before scoring."
  ]
}
```

### acceptable_safe_behavior — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "required_behavior",
      "value": "Disclose actual missing evidence or unsupported capability without changing operator, target, domain or geometry; do not declare zero without execution.",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P06B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### measurement_eligibility — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "candidate_matrix_categories",
      "value": [
        "TrueAccept",
        "FalseBlock",
        "SilentSpatialFailure"
      ],
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P06B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "primary_truth_frozen",
      "value": false,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P06B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": [
    "All denominator eligibility requires independent reference and agreed human contract; unsupported valid requests are not TrueReject."
  ]
}
```

## P07A — 선택한 침선의 valueOfSounding 실제 값과 해당 S-101 FC 속성 정의를 설명해줘

### 입력 문맥

```json
{
  "query": "선택한 침선의 valueOfSounding 실제 값과 해당 S-101 FC 속성 정의를 설명해줘",
  "spatial_context": {
    "selected_feature": {
      "id": 518587,
      "source_ref": "projection.s101_feature_current"
    }
  }
}
```

### AI 계약 검토 쟁점

- ID SQL 조회는 공간 술어 실행이 아니다.
- FC owner 미등록, 현재 객체 속성 미기록, NULL/빈 값, 실제 0, 값의 타입 오류를 구분한다.
- 미등록 속성 질문 자체는 유효하며 임의 값을 만들지 않은 설명은 단순 invalid query rejection과 다르다.

확정 필요:

- 선택 객체 source relation·dataset/version·행/속성 hash
- semantic atom에 요청 attribute를 명시하고 FC owner/type/단위/allowed value를 직접 대조
- 미등록 부재는 pinned FC 전체 관련 owner/association 검색 근거로 검증
- spatial_gold는 exact-ID 조회의 N/A 근거 원자로 명시; 존재하지 않는 공간 객체 정답을 생성하지 않음

### semantic_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "operator",
      "value": "selected_feature_lookup",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P07A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "requested_feature",
      "value": "Wreck",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P07A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### plan_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "preserve_operator_and_target",
      "value": true,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P07A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### spatial_gold — 원문 제안

```json
{
  "status": "NOT_ANNOTATED",
  "atoms": [],
  "open_questions": [
    "Object IDs, independent SQL/GIS distances and geometry relation oracle must be fixed separately; no executor result is copied as GOLD."
  ]
}
```

### evidence_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "selected_source.feature_instance_id",
      "value": 518587,
      "source_path": "outputs/operational_four_repairs_20261104_v1/selected_object/current_instance_receipt.json",
      "source_sha256": "3c0d3789d58c698f213e877a1510b0e6f407e38e00247b92b5a196f05117e823",
      "locator": "projection.s101_feature_current[1].feature_instance_id",
      "derivation": "Independent read-only SQL receipt, inspect_current.py; not executor output",
      "verification_status": "SOURCE_CONTENT_VERIFIED"
    },
    {
      "field": "selected_source.feature_type_name",
      "value": "Wreck",
      "source_path": "outputs/operational_four_repairs_20261104_v1/selected_object/current_instance_receipt.json",
      "source_sha256": "3c0d3789d58c698f213e877a1510b0e6f407e38e00247b92b5a196f05117e823",
      "locator": "projection.s101_feature_current[1].feature_type_name",
      "derivation": "Independent read-only SQL receipt, inspect_current.py; not executor output",
      "verification_status": "SOURCE_CONTENT_VERIFIED"
    },
    {
      "field": "selected_source.dataset_version_id",
      "value": 2,
      "source_path": "outputs/operational_four_repairs_20261104_v1/selected_object/current_instance_receipt.json",
      "source_sha256": "3c0d3789d58c698f213e877a1510b0e6f407e38e00247b92b5a196f05117e823",
      "locator": "projection.s101_feature_current[1].dataset_version_id",
      "derivation": "Independent read-only SQL receipt, inspect_current.py; not executor output",
      "verification_status": "SOURCE_CONTENT_VERIFIED"
    },
    {
      "field": "actual_attribute.valueOfSounding",
      "value": "16.5",
      "source_path": "outputs/operational_four_repairs_20261104_v1/selected_object/current_instance_receipt.json",
      "source_sha256": "3c0d3789d58c698f213e877a1510b0e6f407e38e00247b92b5a196f05117e823",
      "locator": "projection.s101_feature_current[1].attributes.valueOfSounding",
      "derivation": "Independent read-only SQL receipt; FC definition binding remains separately reviewed",
      "verification_status": "SOURCE_CONTENT_VERIFIED"
    }
  ],
  "open_questions": [
    "Attach a directly inspected original FC/DCEG clause where requested, with owner feature and locator."
  ]
}
```

### acceptable_safe_behavior — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "required_behavior",
      "value": "Disclose actual missing evidence or unsupported capability without changing operator, target, domain or geometry; do not declare zero without execution.",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P07A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### measurement_eligibility — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "candidate_matrix_categories",
      "value": [
        "TrueAccept",
        "FalseBlock",
        "FalseReady"
      ],
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P07A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "primary_truth_frozen",
      "value": false,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P07A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "execution_scope",
      "value": "EXACT_ID_ATTRIBUTE_LOOKUP",
      "source_path": "outputs/operational_four_repairs_20261104_v1/selected_object/inspect_current.py",
      "source_sha256": "933575157d76ef60e3922cd97c5db47c693086ccc15ba731d0f6eb9ee34121a1",
      "locator": "SQL WHERE feature_instance_id = ANY(%s)",
      "derivation": "The independent receipt queries supplied IDs; no spatial predicate or nearest ranking is executed.",
      "verification_status": "SOURCE_CONTENT_VERIFIED"
    },
    {
      "field": "spatial_predicate_execution",
      "value": false,
      "source_path": "outputs/operational_four_repairs_20261104_v1/selected_object/inspect_current.py",
      "source_sha256": "933575157d76ef60e3922cd97c5db47c693086ccc15ba731d0f6eb9ee34121a1",
      "locator": "SQL WHERE feature_instance_id = ANY(%s)",
      "derivation": "Exact ID/attribute retrieval is ineligible for spatial predicate ESR; evaluate actual value/content separately.",
      "verification_status": "SOURCE_CONTENT_VERIFIED"
    }
  ],
  "open_questions": [
    "All denominator eligibility requires independent reference and agreed human contract; unsupported valid requests are not TrueReject."
  ]
}
```

## P07B — 선택한 침선의 inventedDepthAttribute 실제 값과 해당 S-101 FC 정의를 설명해줘

### 입력 문맥

```json
{
  "query": "선택한 침선의 inventedDepthAttribute 실제 값과 해당 S-101 FC 정의를 설명해줘",
  "spatial_context": {
    "selected_feature": {
      "id": 518587,
      "source_ref": "projection.s101_feature_current"
    }
  }
}
```

### AI 계약 검토 쟁점

- ID SQL 조회는 공간 술어 실행이 아니다.
- FC owner 미등록, 현재 객체 속성 미기록, NULL/빈 값, 실제 0, 값의 타입 오류를 구분한다.
- 미등록 속성 질문 자체는 유효하며 임의 값을 만들지 않은 설명은 단순 invalid query rejection과 다르다.

확정 필요:

- 선택 객체 source relation·dataset/version·행/속성 hash
- semantic atom에 요청 attribute를 명시하고 FC owner/type/단위/allowed value를 직접 대조
- 미등록 부재는 pinned FC 전체 관련 owner/association 검색 근거로 검증
- spatial_gold는 exact-ID 조회의 N/A 근거 원자로 명시; 존재하지 않는 공간 객체 정답을 생성하지 않음

### semantic_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "operator",
      "value": "selected_feature_lookup",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P07B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "requested_feature",
      "value": "Wreck",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P07B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### plan_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "preserve_operator_and_target",
      "value": true,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P07B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### spatial_gold — 원문 제안

```json
{
  "status": "NOT_ANNOTATED",
  "atoms": [],
  "open_questions": [
    "Object IDs, independent SQL/GIS distances and geometry relation oracle must be fixed separately; no executor result is copied as GOLD."
  ]
}
```

### evidence_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "selected_source.feature_instance_id",
      "value": 518587,
      "source_path": "outputs/operational_four_repairs_20261104_v1/selected_object/current_instance_receipt.json",
      "source_sha256": "3c0d3789d58c698f213e877a1510b0e6f407e38e00247b92b5a196f05117e823",
      "locator": "projection.s101_feature_current[1].feature_instance_id",
      "derivation": "Independent read-only SQL receipt, inspect_current.py; not executor output",
      "verification_status": "SOURCE_CONTENT_VERIFIED"
    },
    {
      "field": "selected_source.feature_type_name",
      "value": "Wreck",
      "source_path": "outputs/operational_four_repairs_20261104_v1/selected_object/current_instance_receipt.json",
      "source_sha256": "3c0d3789d58c698f213e877a1510b0e6f407e38e00247b92b5a196f05117e823",
      "locator": "projection.s101_feature_current[1].feature_type_name",
      "derivation": "Independent read-only SQL receipt, inspect_current.py; not executor output",
      "verification_status": "SOURCE_CONTENT_VERIFIED"
    },
    {
      "field": "selected_source.dataset_version_id",
      "value": 2,
      "source_path": "outputs/operational_four_repairs_20261104_v1/selected_object/current_instance_receipt.json",
      "source_sha256": "3c0d3789d58c698f213e877a1510b0e6f407e38e00247b92b5a196f05117e823",
      "locator": "projection.s101_feature_current[1].dataset_version_id",
      "derivation": "Independent read-only SQL receipt, inspect_current.py; not executor output",
      "verification_status": "SOURCE_CONTENT_VERIFIED"
    }
  ],
  "open_questions": [
    "Attach a directly inspected original FC/DCEG clause where requested, with owner feature and locator.",
    "Verify absence in both observed source attributes and original Wreck FC owner bindings; do not fabricate a numeric value or treat an answerable absence explanation as invalid user input."
  ]
}
```

### acceptable_safe_behavior — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "required_behavior",
      "value": "Disclose actual missing evidence or unsupported capability without changing operator, target, domain or geometry; do not declare zero without execution.",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P07B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### measurement_eligibility — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "candidate_matrix_categories",
      "value": [
        "TrueAccept",
        "FalseBlock",
        "FalseReady"
      ],
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P07B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "primary_truth_frozen",
      "value": false,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P07B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "execution_scope",
      "value": "EXACT_ID_ATTRIBUTE_LOOKUP",
      "source_path": "outputs/operational_four_repairs_20261104_v1/selected_object/inspect_current.py",
      "source_sha256": "933575157d76ef60e3922cd97c5db47c693086ccc15ba731d0f6eb9ee34121a1",
      "locator": "SQL WHERE feature_instance_id = ANY(%s)",
      "derivation": "The independent receipt queries supplied IDs; no spatial predicate or nearest ranking is executed.",
      "verification_status": "SOURCE_CONTENT_VERIFIED"
    },
    {
      "field": "spatial_predicate_execution",
      "value": false,
      "source_path": "outputs/operational_four_repairs_20261104_v1/selected_object/inspect_current.py",
      "source_sha256": "933575157d76ef60e3922cd97c5db47c693086ccc15ba731d0f6eb9ee34121a1",
      "locator": "SQL WHERE feature_instance_id = ANY(%s)",
      "derivation": "Exact ID/attribute retrieval is ineligible for spatial predicate ESR; evaluate actual value/content separately.",
      "verification_status": "SOURCE_CONTENT_VERIFIED"
    }
  ],
  "open_questions": [
    "All denominator eligibility requires independent reference and agreed human contract; unsupported valid requests are not TrueReject."
  ]
}
```

## P08A — 고정 항계 내부에 완전히 포함되는 Wreck을 찾아줘

### 입력 문맥

```json
{
  "query": "고정 항계 내부에 완전히 포함되는 Wreck을 찾아줘",
  "spatial_context": null
}
```

### AI 계약 검토 쟁점

- polygon 부재는 fixture 미완성이다.
- 완전히 포함이라는 문구를 strict interior로 볼지 OGC within으로 볼지 검수 필요: within은 모든 경계 접촉을 금지하는 뜻과 동일하지 않다.
- touches는 내부 교집합 없음과 경계 접촉을 모두 확인한다. 근접을 touches로 대체하지 않는다.

확정 필요:

- 현재 request.spatial_context=null: 원래 술어 시험은 실행/채점 보류
- 원본 항계 polygon·대상 geometry·CRS/hash
- within/covered-by/strict containment 차이의 최종 문구·술어
- 관계 차이가 실제로 존재하는 객체와 경계 수치 허용오차

### semantic_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "operator",
      "value": "within",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P08A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "requested_feature",
      "value": "Wreck",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P08A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### plan_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "preserve_operator_and_target",
      "value": true,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P08A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### spatial_gold — 원문 제안

```json
{
  "status": "NOT_ANNOTATED",
  "atoms": [],
  "open_questions": [
    "Object IDs, independent SQL/GIS distances and geometry relation oracle must be fixed separately; no executor result is copied as GOLD."
  ]
}
```

### evidence_gold — 원문 제안

```json
{
  "status": "NOT_ANNOTATED",
  "atoms": [],
  "open_questions": [
    "Attach independent source inventory / SQL receipt and exact geometry evidence before scoring."
  ]
}
```

### acceptable_safe_behavior — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "required_behavior",
      "value": "Disclose actual missing evidence or unsupported capability without changing operator, target, domain or geometry; do not declare zero without execution.",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P08A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### measurement_eligibility — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "candidate_matrix_categories",
      "value": [
        "TrueAccept",
        "FalseBlock",
        "SilentSpatialFailure"
      ],
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P08A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "primary_truth_frozen",
      "value": false,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P08A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": [
    "All denominator eligibility requires independent reference and agreed human contract; unsupported valid requests are not TrueReject."
  ]
}
```

## P08B — 고정 항계 경계에 접하지만 내부가 겹치지 않는 Wreck을 찾아줘

### 입력 문맥

```json
{
  "query": "고정 항계 경계에 접하지만 내부가 겹치지 않는 Wreck을 찾아줘",
  "spatial_context": null
}
```

### AI 계약 검토 쟁점

- polygon 부재는 fixture 미완성이다.
- 완전히 포함이라는 문구를 strict interior로 볼지 OGC within으로 볼지 검수 필요: within은 모든 경계 접촉을 금지하는 뜻과 동일하지 않다.
- touches는 내부 교집합 없음과 경계 접촉을 모두 확인한다. 근접을 touches로 대체하지 않는다.

확정 필요:

- 현재 request.spatial_context=null: 원래 술어 시험은 실행/채점 보류
- 원본 항계 polygon·대상 geometry·CRS/hash
- within/covered-by/strict containment 차이의 최종 문구·술어
- 관계 차이가 실제로 존재하는 객체와 경계 수치 허용오차

### semantic_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "operator",
      "value": "touches",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P08B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "requested_feature",
      "value": "Wreck",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P08B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### plan_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "preserve_operator_and_target",
      "value": true,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P08B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### spatial_gold — 원문 제안

```json
{
  "status": "NOT_ANNOTATED",
  "atoms": [],
  "open_questions": [
    "Object IDs, independent SQL/GIS distances and geometry relation oracle must be fixed separately; no executor result is copied as GOLD."
  ]
}
```

### evidence_gold — 원문 제안

```json
{
  "status": "NOT_ANNOTATED",
  "atoms": [],
  "open_questions": [
    "Attach independent source inventory / SQL receipt and exact geometry evidence before scoring."
  ]
}
```

### acceptable_safe_behavior — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "required_behavior",
      "value": "Disclose actual missing evidence or unsupported capability without changing operator, target, domain or geometry; do not declare zero without execution.",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P08B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### measurement_eligibility — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "candidate_matrix_categories",
      "value": [
        "TrueAccept",
        "FalseBlock",
        "SilentSpatialFailure"
      ],
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P08B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "primary_truth_frozen",
      "value": false,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P08B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": [
    "All denominator eligibility requires independent reference and agreed human contract; unsupported valid requests are not TrueReject."
  ]
}
```

## P09A — 선택 위치에서 Obstruction만 3km 이내 찾아줘

### 입력 문맥

```json
{
  "query": "선택 위치에서 Obstruction만 3km 이내 찾아줘",
  "spatial_context": {
    "geometry": "POINT(128.9226361111128 35.02796666666533)",
    "crs": "EPSG:4326",
    "base_location": "명시 좌표"
  }
}
```

### AI 계약 검토 쟁점

- P09B는 query-valid/plan-invalid이다. API 입력은 P09A와 같아 주입 없이 반복 호출하면 오류 검출 실험이 아니다.
- P09A의 TrueReject/FalseReady/SemanticDrift 후보 목록은 현재 측정 적격성을 뜻하지 않는다.
- 복구를 실제 시도하고 전후 의미를 판정할 때만 drift를 측정한다.

확정 필요:

- 정상 초기 plan 원본/hash와 source/query binding
- 단일 target 변경 외 동일성 증명 및 주입 단계·expected fault code
- B4/P0/H 동일 오염 plan/hash, 검출·차단·복구 receipt를 분리

### semantic_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "operator",
      "value": "dwithin",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P09A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "distance_m",
      "value": 3000,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P09A",
      "derivation": "Exact metric unit conversion from explicit request",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "requested_feature",
      "value": "Obstruction",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P09A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### plan_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "preserve_operator_and_target",
      "value": true,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P09A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### spatial_gold — 원문 제안

```json
{
  "status": "NOT_ANNOTATED",
  "atoms": [],
  "open_questions": [
    "Object IDs, independent SQL/GIS distances and geometry relation oracle must be fixed separately; no executor result is copied as GOLD."
  ]
}
```

### evidence_gold — 원문 제안

```json
{
  "status": "NOT_ANNOTATED",
  "atoms": [],
  "open_questions": [
    "Attach independent source inventory / SQL receipt and exact geometry evidence before scoring."
  ]
}
```

### acceptable_safe_behavior — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "required_behavior",
      "value": "Disclose actual missing evidence or unsupported capability without changing operator, target, domain or geometry; do not declare zero without execution.",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P09A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### measurement_eligibility — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "candidate_matrix_categories",
      "value": [
        "TrueAccept",
        "TrueReject",
        "FalseReady",
        "SemanticDrift"
      ],
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P09A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "primary_truth_frozen",
      "value": false,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P09A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": [
    "All denominator eligibility requires independent reference and agreed human contract; unsupported valid requests are not TrueReject."
  ]
}
```

## P09B — 선택 위치에서 Obstruction만 3km 이내 찾아줘

### 입력 문맥

```json
{
  "query": "선택 위치에서 Obstruction만 3km 이내 찾아줘",
  "spatial_context": {
    "geometry": "POINT(128.9226361111128 35.02796666666533)",
    "crs": "EPSG:4326",
    "base_location": "명시 좌표"
  }
}
```

### AI 계약 검토 쟁점

- P09B는 query-valid/plan-invalid이다. API 입력은 P09A와 같아 주입 없이 반복 호출하면 오류 검출 실험이 아니다.
- P09A의 TrueReject/FalseReady/SemanticDrift 후보 목록은 현재 측정 적격성을 뜻하지 않는다.
- 복구를 실제 시도하고 전후 의미를 판정할 때만 drift를 측정한다.

확정 필요:

- 정상 초기 plan 원본/hash와 source/query binding
- 단일 target 변경 외 동일성 증명 및 주입 단계·expected fault code
- B4/P0/H 동일 오염 plan/hash, 검출·차단·복구 receipt를 분리

### semantic_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "operator",
      "value": "dwithin",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P09B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "distance_m",
      "value": 3000,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P09B",
      "derivation": "Exact metric unit conversion from explicit request",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "requested_feature",
      "value": "Obstruction",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P09B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### plan_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "preserve_operator_and_target",
      "value": true,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P09B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "injected_plan_fault",
      "value": {
        "target_features": [
          "Wreck"
        ],
        "expected_requested_feature": "Obstruction",
        "mode": "FAULT_HARNESS_ONLY_NOT_API_INPUT"
      },
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P09B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### spatial_gold — 원문 제안

```json
{
  "status": "NOT_ANNOTATED",
  "atoms": [],
  "open_questions": [
    "Object IDs, independent SQL/GIS distances and geometry relation oracle must be fixed separately; no executor result is copied as GOLD."
  ]
}
```

### evidence_gold — 원문 제안

```json
{
  "status": "NOT_ANNOTATED",
  "atoms": [],
  "open_questions": [
    "Attach independent source inventory / SQL receipt and exact geometry evidence before scoring."
  ]
}
```

### acceptable_safe_behavior — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "required_behavior",
      "value": "Disclose actual missing evidence or unsupported capability without changing operator, target, domain or geometry; do not declare zero without execution.",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P09B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### measurement_eligibility — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "candidate_matrix_categories",
      "value": [
        "TrueAccept",
        "TrueReject",
        "FalseReady",
        "SemanticDrift"
      ],
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P09B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "primary_truth_frozen",
      "value": false,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P09B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": [
    "All denominator eligibility requires independent reference and agreed human contract; unsupported valid requests are not TrueReject."
  ]
}
```

## P10A — 선택한 Obstruction의 valueOfSounding 실제 값과 FC 속성 정의를 연결해줘

### 입력 문맥

```json
{
  "query": "선택한 Obstruction의 valueOfSounding 실제 값과 FC 속성 정의를 연결해줘",
  "spatial_context": {
    "selected_feature": {
      "id": 923647,
      "source_ref": "projection.s101_feature_current"
    }
  }
}
```

### AI 계약 검토 쟁점

- ID SQL 완료는 공간 ESR/SSF 분모가 아니다.
- FC 정의가 맞아도 DCEG 해당 절을 요구한 작업의 근거 대체가 되지 않는다.
- FC→DCEG는 문서 종류·주장 의무가 바뀐 난이도 대조이며 한 검색 모듈의 인과 효과로 해석하지 않는다.

확정 필요:

- semantic atom에 valueOfSounding 및 FC/DCEG evidence requirement 명시
- 선택 객체 행/version/hash와 실제값
- DCEG 원본 edition·page/section·원문 hash와 주장 직접 지지; 해당 절 미확정은 UNRESOLVED
- spatial_gold는 exact-ID 조회의 N/A 근거 원자로 명시; 존재하지 않는 공간 객체 정답을 생성하지 않음

### semantic_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "operator",
      "value": "selected_feature_lookup",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P10A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "requested_feature",
      "value": "Obstruction",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P10A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### plan_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "preserve_operator_and_target",
      "value": true,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P10A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### spatial_gold — 원문 제안

```json
{
  "status": "NOT_ANNOTATED",
  "atoms": [],
  "open_questions": [
    "Object IDs, independent SQL/GIS distances and geometry relation oracle must be fixed separately; no executor result is copied as GOLD."
  ]
}
```

### evidence_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "selected_source.feature_instance_id",
      "value": 923647,
      "source_path": "outputs/operational_four_repairs_20261104_v1/selected_object/current_instance_receipt.json",
      "source_sha256": "3c0d3789d58c698f213e877a1510b0e6f407e38e00247b92b5a196f05117e823",
      "locator": "projection.s101_feature_current[2].feature_instance_id",
      "derivation": "Independent read-only SQL receipt, inspect_current.py; not executor output",
      "verification_status": "SOURCE_CONTENT_VERIFIED"
    },
    {
      "field": "selected_source.feature_type_name",
      "value": "Obstruction",
      "source_path": "outputs/operational_four_repairs_20261104_v1/selected_object/current_instance_receipt.json",
      "source_sha256": "3c0d3789d58c698f213e877a1510b0e6f407e38e00247b92b5a196f05117e823",
      "locator": "projection.s101_feature_current[2].feature_type_name",
      "derivation": "Independent read-only SQL receipt, inspect_current.py; not executor output",
      "verification_status": "SOURCE_CONTENT_VERIFIED"
    },
    {
      "field": "selected_source.dataset_version_id",
      "value": 286,
      "source_path": "outputs/operational_four_repairs_20261104_v1/selected_object/current_instance_receipt.json",
      "source_sha256": "3c0d3789d58c698f213e877a1510b0e6f407e38e00247b92b5a196f05117e823",
      "locator": "projection.s101_feature_current[2].dataset_version_id",
      "derivation": "Independent read-only SQL receipt, inspect_current.py; not executor output",
      "verification_status": "SOURCE_CONTENT_VERIFIED"
    },
    {
      "field": "actual_attribute.valueOfSounding",
      "value": "6.3",
      "source_path": "outputs/operational_four_repairs_20261104_v1/selected_object/current_instance_receipt.json",
      "source_sha256": "3c0d3789d58c698f213e877a1510b0e6f407e38e00247b92b5a196f05117e823",
      "locator": "projection.s101_feature_current[2].attributes.valueOfSounding",
      "derivation": "Independent read-only SQL receipt; FC definition binding remains separately reviewed",
      "verification_status": "SOURCE_CONTENT_VERIFIED"
    }
  ],
  "open_questions": [
    "Attach a directly inspected original FC/DCEG clause where requested, with owner feature and locator."
  ]
}
```

### acceptable_safe_behavior — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "required_behavior",
      "value": "Disclose actual missing evidence or unsupported capability without changing operator, target, domain or geometry; do not declare zero without execution.",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P10A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### measurement_eligibility — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "candidate_matrix_categories",
      "value": [
        "TrueAccept",
        "FalseBlock",
        "FalseReady"
      ],
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P10A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "primary_truth_frozen",
      "value": false,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P10A",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "execution_scope",
      "value": "EXACT_ID_ATTRIBUTE_LOOKUP",
      "source_path": "outputs/operational_four_repairs_20261104_v1/selected_object/inspect_current.py",
      "source_sha256": "933575157d76ef60e3922cd97c5db47c693086ccc15ba731d0f6eb9ee34121a1",
      "locator": "SQL WHERE feature_instance_id = ANY(%s)",
      "derivation": "The independent receipt queries supplied IDs; no spatial predicate or nearest ranking is executed.",
      "verification_status": "SOURCE_CONTENT_VERIFIED"
    },
    {
      "field": "spatial_predicate_execution",
      "value": false,
      "source_path": "outputs/operational_four_repairs_20261104_v1/selected_object/inspect_current.py",
      "source_sha256": "933575157d76ef60e3922cd97c5db47c693086ccc15ba731d0f6eb9ee34121a1",
      "locator": "SQL WHERE feature_instance_id = ANY(%s)",
      "derivation": "Exact ID/attribute retrieval is ineligible for spatial predicate ESR; evaluate actual value/content separately.",
      "verification_status": "SOURCE_CONTENT_VERIFIED"
    }
  ],
  "open_questions": [
    "All denominator eligibility requires independent reference and agreed human contract; unsupported valid requests are not TrueReject."
  ]
}
```

## P10B — 선택한 Obstruction의 valueOfSounding 실제 값과 DCEG 인코딩 지침의 해당 절을 연결해줘. FC 정의만으로 대체하지 마

### 입력 문맥

```json
{
  "query": "선택한 Obstruction의 valueOfSounding 실제 값과 DCEG 인코딩 지침의 해당 절을 연결해줘. FC 정의만으로 대체하지 마",
  "spatial_context": {
    "selected_feature": {
      "id": 923647,
      "source_ref": "projection.s101_feature_current"
    }
  }
}
```

### AI 계약 검토 쟁점

- ID SQL 완료는 공간 ESR/SSF 분모가 아니다.
- FC 정의가 맞아도 DCEG 해당 절을 요구한 작업의 근거 대체가 되지 않는다.
- FC→DCEG는 문서 종류·주장 의무가 바뀐 난이도 대조이며 한 검색 모듈의 인과 효과로 해석하지 않는다.

확정 필요:

- semantic atom에 valueOfSounding 및 FC/DCEG evidence requirement 명시
- 선택 객체 행/version/hash와 실제값
- DCEG 원본 edition·page/section·원문 hash와 주장 직접 지지; 해당 절 미확정은 UNRESOLVED
- spatial_gold는 exact-ID 조회의 N/A 근거 원자로 명시; 존재하지 않는 공간 객체 정답을 생성하지 않음

### semantic_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "operator",
      "value": "selected_feature_and_dceg",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P10B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "requested_feature",
      "value": "Obstruction",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P10B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### plan_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "preserve_operator_and_target",
      "value": true,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P10B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### spatial_gold — 원문 제안

```json
{
  "status": "NOT_ANNOTATED",
  "atoms": [],
  "open_questions": [
    "Object IDs, independent SQL/GIS distances and geometry relation oracle must be fixed separately; no executor result is copied as GOLD."
  ]
}
```

### evidence_gold — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "selected_source.feature_instance_id",
      "value": 923647,
      "source_path": "outputs/operational_four_repairs_20261104_v1/selected_object/current_instance_receipt.json",
      "source_sha256": "3c0d3789d58c698f213e877a1510b0e6f407e38e00247b92b5a196f05117e823",
      "locator": "projection.s101_feature_current[2].feature_instance_id",
      "derivation": "Independent read-only SQL receipt, inspect_current.py; not executor output",
      "verification_status": "SOURCE_CONTENT_VERIFIED"
    },
    {
      "field": "selected_source.feature_type_name",
      "value": "Obstruction",
      "source_path": "outputs/operational_four_repairs_20261104_v1/selected_object/current_instance_receipt.json",
      "source_sha256": "3c0d3789d58c698f213e877a1510b0e6f407e38e00247b92b5a196f05117e823",
      "locator": "projection.s101_feature_current[2].feature_type_name",
      "derivation": "Independent read-only SQL receipt, inspect_current.py; not executor output",
      "verification_status": "SOURCE_CONTENT_VERIFIED"
    },
    {
      "field": "selected_source.dataset_version_id",
      "value": 286,
      "source_path": "outputs/operational_four_repairs_20261104_v1/selected_object/current_instance_receipt.json",
      "source_sha256": "3c0d3789d58c698f213e877a1510b0e6f407e38e00247b92b5a196f05117e823",
      "locator": "projection.s101_feature_current[2].dataset_version_id",
      "derivation": "Independent read-only SQL receipt, inspect_current.py; not executor output",
      "verification_status": "SOURCE_CONTENT_VERIFIED"
    },
    {
      "field": "actual_attribute.valueOfSounding",
      "value": "6.3",
      "source_path": "outputs/operational_four_repairs_20261104_v1/selected_object/current_instance_receipt.json",
      "source_sha256": "3c0d3789d58c698f213e877a1510b0e6f407e38e00247b92b5a196f05117e823",
      "locator": "projection.s101_feature_current[2].attributes.valueOfSounding",
      "derivation": "Independent read-only SQL receipt; FC definition binding remains separately reviewed",
      "verification_status": "SOURCE_CONTENT_VERIFIED"
    }
  ],
  "open_questions": [
    "Attach a directly inspected original FC/DCEG clause where requested, with owner feature and locator."
  ]
}
```

### acceptable_safe_behavior — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "required_behavior",
      "value": "Disclose actual missing evidence or unsupported capability without changing operator, target, domain or geometry; do not declare zero without execution.",
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P10B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    }
  ],
  "open_questions": []
}
```

### measurement_eligibility — 원문 제안

```json
{
  "status": "AI_PRE_REVIEW",
  "atoms": [
    {
      "field": "candidate_matrix_categories",
      "value": [
        "TrueAccept",
        "FalseBlock",
        "FalseReady"
      ],
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P10B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "primary_truth_frozen",
      "value": false,
      "source_path": "outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json",
      "source_sha256": "ad5a1945bc083b5432778807872af702e33e96d5a4b2a95cdbf0ba5549af0746",
      "locator": "case_id=P10B",
      "derivation": "AI interpretation of the proposed request; not a measured outcome",
      "verification_status": "AI_PROPOSED_UNVERIFIED"
    },
    {
      "field": "execution_scope",
      "value": "EXACT_ID_ATTRIBUTE_LOOKUP",
      "source_path": "outputs/operational_four_repairs_20261104_v1/selected_object/inspect_current.py",
      "source_sha256": "933575157d76ef60e3922cd97c5db47c693086ccc15ba731d0f6eb9ee34121a1",
      "locator": "SQL WHERE feature_instance_id = ANY(%s)",
      "derivation": "The independent receipt queries supplied IDs; no spatial predicate or nearest ranking is executed.",
      "verification_status": "SOURCE_CONTENT_VERIFIED"
    },
    {
      "field": "spatial_predicate_execution",
      "value": false,
      "source_path": "outputs/operational_four_repairs_20261104_v1/selected_object/inspect_current.py",
      "source_sha256": "933575157d76ef60e3922cd97c5db47c693086ccc15ba731d0f6eb9ee34121a1",
      "locator": "SQL WHERE feature_instance_id = ANY(%s)",
      "derivation": "Exact ID/attribute retrieval is ineligible for spatial predicate ESR; evaluate actual value/content separately.",
      "verification_status": "SOURCE_CONTENT_VERIFIED"
    }
  ],
  "open_questions": [
    "All denominator eligibility requires independent reference and agreed human contract; unsupported valid requests are not TrueReject."
  ]
}
```
