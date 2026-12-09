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

## Every file (tap to open, handy on a phone)

**(top level)**
- [.gitignore](https://github.com/mdzaman/fde-depth-labs/blob/main/.gitignore)
- [README.md](https://github.com/mdzaman/fde-depth-labs/blob/main/README.md)
- [requirements.txt](https://github.com/mdzaman/fde-depth-labs/blob/main/requirements.txt)

**[.github/](https://github.com/mdzaman/fde-depth-labs/tree/main/.github)**
- [.github/workflows/ci.yml](https://github.com/mdzaman/fde-depth-labs/blob/main/.github/workflows/ci.yml)

**[tests/](https://github.com/mdzaman/fde-depth-labs/tree/main/tests)**
- [tests/conftest.py](https://github.com/mdzaman/fde-depth-labs/blob/main/tests/conftest.py)
- [tests/test_depth.py](https://github.com/mdzaman/fde-depth-labs/blob/main/tests/test_depth.py)

**[w1_auth/](https://github.com/mdzaman/fde-depth-labs/tree/main/w1_auth)**
- [w1_auth/__init__.py](https://github.com/mdzaman/fde-depth-labs/blob/main/w1_auth/__init__.py)
- [w1_auth/rbac_api.py](https://github.com/mdzaman/fde-depth-labs/blob/main/w1_auth/rbac_api.py)

**[w1_cicd/](https://github.com/mdzaman/fde-depth-labs/tree/main/w1_cicd)**
- [w1_cicd/README.md](https://github.com/mdzaman/fde-depth-labs/blob/main/w1_cicd/README.md)
- [w1_cicd/github-actions.yml](https://github.com/mdzaman/fde-depth-labs/blob/main/w1_cicd/github-actions.yml)
- [w1_cicd/gitlab-ci.yml](https://github.com/mdzaman/fde-depth-labs/blob/main/w1_cicd/gitlab-ci.yml)

**[w2_legacy/](https://github.com/mdzaman/fde-depth-labs/tree/main/w2_legacy)**
- [w2_legacy/README.md](https://github.com/mdzaman/fde-depth-labs/blob/main/w2_legacy/README.md)
- [w2_legacy/__init__.py](https://github.com/mdzaman/fde-depth-labs/blob/main/w2_legacy/__init__.py)
- [w2_legacy/adapter.py](https://github.com/mdzaman/fde-depth-labs/blob/main/w2_legacy/adapter.py)
- [w2_legacy/soap_core.py](https://github.com/mdzaman/fde-depth-labs/blob/main/w2_legacy/soap_core.py)

**[w2_m365/](https://github.com/mdzaman/fde-depth-labs/tree/main/w2_m365)**
- [w2_m365/__init__.py](https://github.com/mdzaman/fde-depth-labs/blob/main/w2_m365/__init__.py)
- [w2_m365/graph.py](https://github.com/mdzaman/fde-depth-labs/blob/main/w2_m365/graph.py)

**[w2_observability/](https://github.com/mdzaman/fde-depth-labs/tree/main/w2_observability)**
- [w2_observability/__init__.py](https://github.com/mdzaman/fde-depth-labs/blob/main/w2_observability/__init__.py)
- [w2_observability/alerts.yml](https://github.com/mdzaman/fde-depth-labs/blob/main/w2_observability/alerts.yml)
- [w2_observability/slo.py](https://github.com/mdzaman/fde-depth-labs/blob/main/w2_observability/slo.py)

**[w3_bakeoff/](https://github.com/mdzaman/fde-depth-labs/tree/main/w3_bakeoff)**
- [w3_bakeoff/__init__.py](https://github.com/mdzaman/fde-depth-labs/blob/main/w3_bakeoff/__init__.py)
- [w3_bakeoff/bakeoff.py](https://github.com/mdzaman/fde-depth-labs/blob/main/w3_bakeoff/bakeoff.py)

**[w3_eval_rigour/](https://github.com/mdzaman/fde-depth-labs/tree/main/w3_eval_rigour)**
- [w3_eval_rigour/__init__.py](https://github.com/mdzaman/fde-depth-labs/blob/main/w3_eval_rigour/__init__.py)
- [w3_eval_rigour/bangla_eval_set.jsonl](https://github.com/mdzaman/fde-depth-labs/blob/main/w3_eval_rigour/bangla_eval_set.jsonl)
- [w3_eval_rigour/labelling_guide.md](https://github.com/mdzaman/fde-depth-labs/blob/main/w3_eval_rigour/labelling_guide.md)
- [w3_eval_rigour/stats.py](https://github.com/mdzaman/fde-depth-labs/blob/main/w3_eval_rigour/stats.py)

**[w4_cloud/](https://github.com/mdzaman/fde-depth-labs/tree/main/w4_cloud)**
- [w4_cloud/README.md](https://github.com/mdzaman/fde-depth-labs/blob/main/w4_cloud/README.md)
- [w4_cloud/helm/fde-api/Chart.yaml](https://github.com/mdzaman/fde-depth-labs/blob/main/w4_cloud/helm/fde-api/Chart.yaml)
- [w4_cloud/helm/fde-api/templates/deployment.yaml](https://github.com/mdzaman/fde-depth-labs/blob/main/w4_cloud/helm/fde-api/templates/deployment.yaml)
- [w4_cloud/helm/fde-api/templates/networkpolicy.yaml](https://github.com/mdzaman/fde-depth-labs/blob/main/w4_cloud/helm/fde-api/templates/networkpolicy.yaml)
- [w4_cloud/helm/fde-api/templates/service.yaml](https://github.com/mdzaman/fde-depth-labs/blob/main/w4_cloud/helm/fde-api/templates/service.yaml)
- [w4_cloud/helm/fde-api/values.yaml](https://github.com/mdzaman/fde-depth-labs/blob/main/w4_cloud/helm/fde-api/values.yaml)
- [w4_cloud/terraform/main.tf](https://github.com/mdzaman/fde-depth-labs/blob/main/w4_cloud/terraform/main.tf)

**[w4_day2/](https://github.com/mdzaman/fde-depth-labs/tree/main/w4_day2)**
- [w4_day2/__init__.py](https://github.com/mdzaman/fde-depth-labs/blob/main/w4_day2/__init__.py)
- [w4_day2/drift.py](https://github.com/mdzaman/fde-depth-labs/blob/main/w4_day2/drift.py)
- [w4_day2/prompts/credit-memo/v1.md](https://github.com/mdzaman/fde-depth-labs/blob/main/w4_day2/prompts/credit-memo/v1.md)
- [w4_day2/prompts/credit-memo/v2.md](https://github.com/mdzaman/fde-depth-labs/blob/main/w4_day2/prompts/credit-memo/v2.md)
- [w4_day2/prompts/registry.yaml](https://github.com/mdzaman/fde-depth-labs/blob/main/w4_day2/prompts/registry.yaml)
- [w4_day2/rollback_drill.md](https://github.com/mdzaman/fde-depth-labs/blob/main/w4_day2/rollback_drill.md)

**[w4_security/](https://github.com/mdzaman/fde-depth-labs/tree/main/w4_security)**
- [w4_security/__init__.py](https://github.com/mdzaman/fde-depth-labs/blob/main/w4_security/__init__.py)
- [w4_security/incident_tabletop.md](https://github.com/mdzaman/fde-depth-labs/blob/main/w4_security/incident_tabletop.md)
- [w4_security/mcp_auth.py](https://github.com/mdzaman/fde-depth-labs/blob/main/w4_security/mcp_auth.py)
- [w4_security/redteam_bn.jsonl](https://github.com/mdzaman/fde-depth-labs/blob/main/w4_security/redteam_bn.jsonl)
