# FDE depth labs (weeks 1–4 after the course day)

The one-day course gets you through every layer once. These labs close the production gaps an
independent FDE must handle: the things a bank's security review, CIO and operations team will ask about.
Every lab has tests; run `pip install -r requirements.txt && FDE_FAKE_LLM=1 pytest -q tests`.

| Week | Lab | Folder | Gap it closes | Evidence for the assessor |
|---|---|---|---|---|
| 1 | CI/CD with eval gate, SBOM, pins | `w1_cicd/` | Changes reach production untested | Red then green pipeline after a deliberate break |
| 1 | SSO and role-based approval | `w1_auth/` | Shared API keys; no four-eyes rule | Approval refused for wrong role and for the requester |
| 2 | Observability and alerts | `w2_observability/` | No SLOs, cost or regression alerts | SLO summary from your traces; alert rules loaded |
| 2 | Legacy integration | `w2_legacy/` | Real systems are SOAP, Oracle, batch | Adapter returns clean JSON; circuit opens on outage |
| 2 | Microsoft 365 | `w2_m365/` | SharePoint documents and Teams approvals | Documents listed from a test site; card in a channel |
| 3 | Eval rigour | `w3_eval_rigour/` | 20 cases and an uncalibrated judge | Sample size, Wilson interval, judge kappa ≥ 0.6 |
| 3 | Model bake-off | `w3_bakeoff/` | No evidence for the model choice | Table of pass rate, interval, latency, cost per model |
| 4 | Cloud and Kubernetes | `w4_cloud/` | Laptop-only deployment | Helm install by digest with network policy; cloud scaffold |
| 4 | Security drills | `w4_security/` | Threat model on paper only | MCP token auth; Bangla red-team run; tabletop report |
| 4 | Day-2 operations | `w4_day2/` | No drift detection, versioning or rollback | Drift check, prompt registry, timed rollback drill |

Cloud, Terraform and Helm files are scaffolds checked by lint only; review module versions before use.
Restricted personal data and CII stay in-country under the amended PDPO: see `w4_cloud/README.md`.

Companion repos: `fde-day-labs` (the course day) and `fde-programme-kit` (programme, assessment, templates).
