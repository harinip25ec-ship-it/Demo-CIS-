# Project flow

```mermaid
flowchart TD
 A([Start]) --> B[Open dashboard]
 B --> C[Load configuration snapshot]
 C --> D[Load approved rule catalogue]
 D --> E[Evaluate each rule]
 E --> F{Value available?}
 F -->|No| G[Mark Unknown]
 F -->|Yes| H{Matches expected value?}
 H -->|Yes| I[Mark Pass]
 H -->|No| J[Mark Fail]
 G --> K[Calculate score]
 I --> K
 J --> L[Explain finding and suggest remediation]
 L --> K
 K --> M[Display dashboard and export report]
 M --> N[Save scan history]
 N --> O{Run another scan?}
 O -->|Yes| C
 O -->|No| P([End])
```

## Main modules
1. Configuration snapshot: demo values in `data/sample_config.json`.
2. Rule catalogue: illustrative checks in `data/cis_style_rules.json`.
3. Rule engine: compares actual and expected values.
4. Explanation engine: presents contextual explanation and suggested remediation.
5. Dashboard: Streamlit metrics, chart, findings.
6. History: SQLite scan records.
7. Export: CSV findings and JSON configuration download.

## Next development milestones
- Add platform-specific read-only collectors with explicit authorization.
- Map rules to the selected official CIS Benchmark version.
- Add evidence collection and timestamps per check.
- Add a background scheduler and change notifications.
- Add an optional AI provider with privacy controls and human review.
- Add authentication, tests, and deployment hardening.
