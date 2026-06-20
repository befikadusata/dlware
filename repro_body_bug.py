import asyncio
from fastapi import FastAPI, Request
from fastapi.testclient import TestClient
from src.validation import validate_invoice_request

app = FastAPI()

@app.middleware("http")
async def validation_middleware(request: Request, call_next):
    return await validate_invoice_request(request, call_next)

@app.post("/v1/invoices")
async def create_invoice(request: Request):
    try:
        body = await request.json()
        return {"status": "ok", "body": body}
    except Exception as e:
        return {"status": "error", "message": str(e)}

client = TestClient(app)

def test_repro():
    payload = {
        "buyer": {"tin": "0088514835", "legalName": "Test", "region": "1", "wereda": "1"},
        "items": [{"itemCode": "1", "description": "1", "quantity": 1, "unitPrice": 1, "taxCode": "VAT15", "nature": "goods"}],
        "paymentMode": "CASH"
    }
    response = client.post("/v1/invoices", json=payload)
    print(f"Response: {response.json()}")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

if __name__ == "__main__":
    test_repro()
