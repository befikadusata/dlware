from fastapi import Request
from fastapi.responses import JSONResponse
import jsonschema
import json
from typing import Dict, Any

INVOICE_SCHEMA = {
    "type": "object",
    "properties": {
        "buyer": {
            "type": "object",
            "properties": {
                "tin": {"type": "string", "pattern": "^\\d{10}$"},
                "legalName": {"type": "string", "maxLength": 255},
                "region": {"type": "string"},
                "wereda": {"type": "string"}
            },
            "required": ["tin", "legalName", "region", "wereda"]
        },
        "items": {
            "type": "array",
            "minItems": 1,
            "items": {
                "type": "object",
                "properties": {
                    "itemCode": {"type": "string"},
                    "description": {"type": "string"},
                    "quantity": {"type": "number", "minimum": 0.01},
                    "unitPrice": {"type": "number", "minimum": 0},
                    "taxCode": {"enum": ["VAT15", "ZERO", "EXEMPT", "WITHHOLD"]},
                    "nature": {"enum": ["goods", "service"]}
                },
                "required": ["itemCode", "description", "quantity", "unitPrice", "taxCode", "nature"]
            }
        },
        "paymentMode": {"enum": ["CASH", "CREDIT", "BANK_TRANSFER"]},
        "transactionType": {"enum": ["B2C", "B2B", "EXP", "IMP"]}
    },
    "required": ["buyer", "items", "paymentMode"]
}

async def validate_invoice_request(request: Request, call_next):
    if request.url.path == "/v1/invoices" and request.method == "POST":
        try:
            body = await request.json()
            jsonschema.validate(body, INVOICE_SCHEMA)
        except jsonschema.ValidationError as e:
            return JSONResponse(
                status_code=400,
                content={
                    "type": "https://ebridge.local/errors/validation",
                    "title": "Validation Error",
                    "status": 400,
                    "detail": "Request validation failed",
                    "instance": str(request.url),
                    "extensions": {"errors": [{"field": e.path[0] if e.path else "root", "message": e.message}]}
                }
            )
    response = await call_next(request)
    return response
