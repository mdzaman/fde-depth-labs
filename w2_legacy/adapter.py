"""Week 2 · Adapter: SOAP core banking -> clean JSON tool, with timeout, retries and a circuit breaker.

Expose `get_facilities` through an MCP server (see w4_security for token auth) so agents never see XML,
credentials or more fields than they need.
"""
from __future__ import annotations

import time
import xml.etree.ElementTree as ET

import httpx

NS = {"soap": "http://schemas.xmlsoap.org/soap/envelope/", "cus": "urn:bank:core:customer"}
ENVELOPE = ('<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/" xmlns:cus="urn:bank:core:customer">'
            '<soap:Body><cus:GetCustomerFacilities><cus:CustomerId>{cid}</cus:CustomerId></cus:GetCustomerFacilities>'
            '</soap:Body></soap:Envelope>')


class CircuitOpen(Exception):
    pass


class CoreAdapter:
    def __init__(self, base_url: str, client: httpx.Client | None = None, retries: int = 2, timeout: float = 5.0,
                 fail_threshold: int = 3, cooldown_s: float = 30.0):
        self.url = base_url.rstrip("/") + "/CoreService"
        self.client = client or httpx.Client(timeout=timeout)
        self.retries, self.fail_threshold, self.cooldown = retries, fail_threshold, cooldown_s
        self.failures, self.opened_at = 0, 0.0

    def get_facilities(self, customer_id: str) -> dict:
        if self.failures >= self.fail_threshold and time.time() - self.opened_at < self.cooldown:
            raise CircuitOpen("core banking unavailable; circuit open")
        last = None
        for attempt in range(self.retries + 1):
            try:
                r = self.client.post(self.url, content=ENVELOPE.format(cid=customer_id), headers={"Content-Type": "text/xml"})
                root = ET.fromstring(r.text)
                fault = root.find(".//soap:Fault/faultstring", NS)
                if fault is not None:
                    self.failures = 0
                    return {"customer_id": customer_id, "error": fault.text}
                out = [{"type": f.findtext("cus:Type", namespaces=NS), "lender": f.findtext("cus:Lender", namespaces=NS),
                        "limit": int(f.findtext("cus:Limit", namespaces=NS)), "outstanding": int(f.findtext("cus:Outstanding", namespaces=NS)),
                        "status": f.findtext("cus:Status", namespaces=NS)} for f in root.iterfind(".//cus:Facility", NS)]
                self.failures = 0
                return {"customer_id": customer_id, "facilities": out, "source": "core_banking.GetCustomerFacilities"}
            except (httpx.HTTPError, ET.ParseError) as e:
                last = e
                time.sleep(min(0.2 * (2 ** attempt), 2))
        self.failures += 1
        if self.failures >= self.fail_threshold:
            self.opened_at = time.time()
        raise RuntimeError(f"core banking call failed after retries: {last}")
