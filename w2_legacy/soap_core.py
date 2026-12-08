"""Week 2 · A mock SOAP core-banking service, the kind most Bangladeshi banks still run.

POST /CoreService with a GetCustomerFacilities envelope returns facilities as SOAP XML.
"""
from __future__ import annotations

from fastapi import FastAPI, Request, Response

app = FastAPI(title="Mock core banking (SOAP)")

FACILITIES = {
    "C-1001": [("Term loan", "Other Bank Ltd", 800000, 312000, "Standard"),
               ("Credit card", "Sample Bank", 150000, 42000, "Standard")],
    "C-2002": [("SME loan", "Sample Bank", 2000000, 1950000, "Substandard")],
}


@app.post("/CoreService")
async def core(req: Request):
    body = (await req.body()).decode()
    import re
    m = re.search(r"<cus:CustomerId>([^<]+)</cus:CustomerId>", body)
    cid = m.group(1) if m else ""
    rows = FACILITIES.get(cid)
    if rows is None:
        xml = '<soap:Fault><faultcode>soap:Client</faultcode><faultstring>Unknown customer</faultstring></soap:Fault>'
        return Response(_env(xml), media_type="text/xml", status_code=500)
    items = "".join(f"<cus:Facility><cus:Type>{t}</cus:Type><cus:Lender>{l}</cus:Lender><cus:Limit>{lim}</cus:Limit>"
                    f"<cus:Outstanding>{o}</cus:Outstanding><cus:Status>{s}</cus:Status></cus:Facility>" for t, l, lim, o, s in rows)
    return Response(_env(f"<cus:GetCustomerFacilitiesResponse>{items}</cus:GetCustomerFacilitiesResponse>"), media_type="text/xml")


def _env(inner: str) -> str:
    return ('<?xml version="1.0"?><soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/" '
            f'xmlns:cus="urn:bank:core:customer"><soap:Body>{inner}</soap:Body></soap:Envelope>')
