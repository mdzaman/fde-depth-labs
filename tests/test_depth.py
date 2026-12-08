import json
import pathlib

import httpx
import pytest
from fastapi.testclient import TestClient

from w1_auth import rbac_api
from w2_legacy.adapter import CircuitOpen, CoreAdapter
from w2_legacy.soap_core import app as soap_app
from w2_m365.graph import list_documents, teams_card
from w2_observability.slo import burn_rate, p95, summarise
from w3_bakeoff.bakeoff import run, table
from w3_eval_rigour.stats import cohen_kappa, judge_report, regression, sample_size, wilson
from w4_day2.drift import check
from w4_security.mcp_auth import BearerAuth

ROOT = pathlib.Path(__file__).resolve().parent.parent


def test_rbac_roles_and_four_eyes():
    c = TestClient(rbac_api.app)
    ana = {"Authorization": "Bearer " + rbac_api.issue_dev_token("rahim", ["analyst"])}
    off = {"Authorization": "Bearer " + rbac_api.issue_dev_token("nadia", ["credit_officer"])}
    both = {"Authorization": "Bearer " + rbac_api.issue_dev_token("rahim", ["analyst", "credit_officer"])}
    assert c.post("/drafts", json={"brief": "x"}).status_code == 401
    d = c.post("/drafts", json={"brief": "memo"}, headers=ana).json()
    assert c.post(f"/drafts/{d['id']}/approve", headers=ana).status_code == 403          # wrong role
    assert c.post(f"/drafts/{d['id']}/approve", headers=both).status_code == 403         # four-eyes
    assert c.post(f"/drafts/{d['id']}/approve", headers=off).json()["approved_by"] == "nadia"


def test_soap_adapter_and_circuit_breaker():
    tc = TestClient(soap_app)
    a = CoreAdapter("http://testserver", client=tc)
    r = a.get_facilities("C-1001")
    assert r["facilities"][0]["limit"] == 800000 and r["source"].startswith("core_banking")
    assert "error" in a.get_facilities("NOPE")

    def boom(request):
        raise httpx.ConnectError("down")
    bad = CoreAdapter("http://x", client=httpx.Client(transport=httpx.MockTransport(boom)), retries=0, fail_threshold=1)
    with pytest.raises(RuntimeError):
        bad.get_facilities("C-1001")
    with pytest.raises(CircuitOpen):
        bad.get_facilities("C-1001")


def test_m365_with_mock_graph():
    def handler(req):
        if req.url.path.endswith("/children"):
            return httpx.Response(200, json={"value": [{"name": "policy.docx", "id": "1", "file": {}}, {"name": "folder", "id": "2"}]})
        return httpx.Response(202)
    c = httpx.Client(transport=httpx.MockTransport(handler))
    assert [d["name"] for d in list_documents("site", "tok", client=c)] == ["policy.docx"]
    assert teams_card("https://hook", "Memo ready", "Review", "https://app/approve", client=c) == 202


def test_slo_and_burn():
    s = summarise([{"ok": True, "latency_s": 2, "tokens": 1000, "day": "d"}, {"ok": False, "latency_s": 9, "tokens": 500, "day": "d"}], 0.001)
    assert s["availability"] == 0.5 and s["p95_latency_s"] == 9 and s["cost_per_day"]["d"] == pytest.approx(0.0015)
    assert burn_rate(0.072) == pytest.approx(14.4) and p95([]) == 0


def test_eval_stats():
    assert sample_size() == 385 and sample_size(margin=0.1) == 97
    lo, hi = wilson(45, 50)
    assert 0.78 < lo < 0.82 and 0.95 < hi < 0.97
    assert cohen_kappa(["PASS", "FAIL", "PASS", "FAIL"], ["PASS", "FAIL", "PASS", "FAIL"]) == 1.0
    rep = judge_report(["PASS"] * 8 + ["FAIL"] * 2, ["PASS"] * 9 + ["FAIL"])
    assert rep["judge_too_lenient"] == 1
    assert regression(90, 100, 75, 100)["significant_drop"] and not regression(90, 100, 88, 100)["significant_drop"]


def test_bangla_eval_set_and_bakeoff():
    cases = [json.loads(l) for l in (ROOT / "w3_eval_rigour/bangla_eval_set.jsonl").read_text(encoding="utf-8").splitlines()]
    assert len(cases) == 20 and any(c["lang_or_risk"] == "bn" for c in cases)
    rows = run(["worker", "reviewer"], cases[:5])
    assert rows[0]["n"] == 5 and "| worker |" in table(rows)


def test_mcp_bearer_auth():
    import asyncio
    sent = []

    async def app(scope, receive, send):
        sent.append(("ok", scope["state"]["allowed_tools"]))

    async def send(msg):
        sent.append(msg)
    mw = BearerAuth(app, {"tok-credit": {"get_facilities"}})
    asyncio.run(mw({"type": "http", "headers": []}, None, send))
    assert sent[0]["status"] == 401
    sent.clear()
    asyncio.run(mw({"type": "http", "headers": [(b"authorization", b"Bearer tok-credit")]}, None, send))
    assert sent[0] == ("ok", {"get_facilities"})


def test_drift_decision():
    assert check([{"week": "W48", "passed": 91, "n": 100}, {"week": "W49", "passed": 78, "n": 100}])["action"].startswith("roll back")
    assert check([{"week": "W48", "passed": 91, "n": 100}, {"week": "W49", "passed": 90, "n": 100}])["action"] == "keep"


def test_helm_and_alerts_parse():
    import yaml
    yaml.safe_load((ROOT / "w2_observability/alerts.yml").read_text())
    v = yaml.safe_load((ROOT / "w4_cloud/helm/fde-api/values.yaml").read_text())
    assert v["image"]["digest"].startswith("sha256:")
