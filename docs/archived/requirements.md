# Dlware - Requirements Specification

**Version:** 1.0  
**Date:** April 21, 2026  
**Author:** BirrLink Financial Technologies S.C.

---

## 1. Vision & Purpose

### 1.1 Mission

**Dlware** is a middleware platform that makes Ethiopian businesses EIMS-compliant with minimal technical effort. We abstract the complexity of:

- RSA 2048/3072/4096-bit signing with INSA certificates
- IRN (Invoice Reference Number) chain management
- Sequential document numbering (per-tenant FIFO via Redis locks)
- Token authentication and renewal
- EIMS API compliance and payload construction

### 1.2 Core Value Proposition

> *"Register invoices with EIMS through a single API call. We handle the complexity."*

### 1.3 Target Users

| Segment | Pain Point | Dlware Solution |
|---------|------------|------------------|
| Small retailers | No technical capability | Web portal, manual entry |
| POS/ERP vendors | Expensive EIMS integration | SDK integration |
| Mobile app developers | Complex signing requirements | Simple REST API |
| ERP systems (Odoo, SAP) | Compliance overhead | Standard connector |
| Cafes, restaurants | Manual invoicing | QR-based scanning |

---

## 2. The EIMS Integration Problem

### 2.1 What EIMS Requires

To register a single invoice, a business must:

```
┌──────────────────────────────────────────────────────────────┐
│                    EIMS REQUIREMENTS                          │
├──────────────────────────────────────────────────────────────┤
│                                                               │
│  1. INSA Certificate                                          │
│     └── RSA key pair, CSR to INSA, certificate approval       │
│                                                               │
│  2. MoR API Credentials                                       │
│     └── clientId, clientSecret, apiKey, TIN                   │
│                                                               │
│  3. Per-Invoice Requirements:                                 │
│     ├── Buyer details (TIN, name, address, VAT number)        │
│     ├── Seller details (from certificate/business registration)│
│     ├── Item list (product, quantity, price, tax code)        │
│     ├── Payment details (mode, term)                          │
│     ├── Source system info (POS ID, cashier)                   │
│     ├── Sequential document number                             │
│     ├── Previous IRN (chaining)                               │
│     └── Digital signature (SHA512withRSA)                     │
│                                                               │
│  4. Post-Submission:                                          │
│     ├── Receive IRN                                           │
│     ├── Receive QR code                                       │
│     └── Handle errors (sequence, validation)                   │
│                                                               │
└──────────────────────────────────────────────────────────────┘
```

### 2.2 The Complexity Gap

Businesses should focus on **selling**, not on:
- Certificate lifecycle management
- Cryptographic signing
- IRN chain synchronization
- EIMS error recovery

---

## 3. Dlware Solution Architecture

### 3.1 Data Classification: Static vs Dynamic

Dlware classifies EIMS payload fields into two categories:

#### Static Fields (Stored at Onboarding)

These come from the business's registration and **never change per invoice**:

| Field Group | Stored Fields | Source |
|-------------|---------------|--------|
| **SellerDetails** | Tin, LegalName, VatNumber, Email, Phone, Region, Wereda, City, HouseNumber, Locality, SubCity | Business registration |
| **SourceSystem** | SystemNumber, SystemType, DefaultCashierName, DefaultSalesPersonName | POS/Business config |
| **Security** | INSA Certificate (in OpenBao), Certificate fingerprint | INSA certificate |
| **EIMS Credentials** | clientId, clientSecret, apiKey | MoR portal |

#### Dynamic Fields (From Invoice Request)

These come from the client's invoice request:

| Field Group | Source | Example |
|-------------|--------|---------|
| **BuyerDetails** | Request | Buyer TIN, name, address |
| **DocumentDetails** | Platform-generated + Request | Date (now), Type (INV/CN/DN) |
| **ItemList** | Request | Product, quantity, price, tax code |
| **PaymentDetails** | Request | CASH, CREDIT, BANK_TRANSFER |
| **ReferenceDetails.PreviousIrn** | Platform (IRN chain) | Auto-linked |
| **TransactionType** | Request or default | B2C, B2B |
| **ValueDetails** | Platform-calculated | Totals from items |

#### Platform-Generated Fields

| Field | Logic |
|-------|-------|
| DocumentDetails.DocumentNumber | tenant_chains.doc_number + 1 |
| SourceSystem.InvoiceCounter | = DocumentNumber |
| ReferenceDetails.PreviousIrn | tenant_chains.last_irn |
| ValueDetails.* | Sum/calculated from ItemList |

### 3.2 Payload Assembly Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                 PAYLOAD ASSEMBLY WORKFLOW                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  Client Request (Minimal)                                        │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  {                                                        │    │
│  │    "buyer": {"tin": "0088514835", "name": "Acme Corp"},  │    │
│  │    "items": [{"code": "SKU-001", "qty": 2, "price": 100}]│    │
│  │  }                                                        │    │
│  └─────────────────────────────────────────────────────────┘    │
│                           ↓                                     │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  Step 1: Fetch Static Data (by tenant_id)                 │    │
│  │  └── SellerDetails + SourceSystem from DB                 │    │
│  └─────────────────────────────────────────────────────────┘    │
│                           ↓                                     │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  Step 2: Acquire Lock & Fetch Chain State               │    │
│  │  └── DocumentNumber, PreviousIrn from tenant_chains      │    │
│  └─────────────────────────────────────────────────────────┘    │
│                           ↓                                     │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  Step 3: Merge & Calculate                               │    │
│  │  ├── Fill BuyerDetails from request                      │    │
│  │  ├── Fill ValueDetails from item calculations            │    │
│  │  ├── Set DocumentDetails.Date to current timestamp       │    │
│  │  └── Set ReferenceDetails.PreviousIrn to chain IRN       │    │
│  └─────────────────────────────────────────────────────────┘    │
│                           ↓                                     │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  Step 4: Sign & Submit                                   │    │
│  │  ├── SHA512 hash of payload                              │    │
│  │  ├── Sign with OpenBao (RSA via Transit Engine)         │    │
│  │  ├── Wrap with certificate                               │    │
│  │  └── POST to EIMS                                        │    │
│  └─────────────────────────────────────────────────────────┘    │
│                           ↓                                     │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  Step 5: Update Chain                                    │    │
│  │  └── Update last_irn, increment doc_number               │    │
│  └─────────────────────────────────────────────────────────┘    │
│                           ↓                                     │
│  Response: { irn, qrCode, documentNumber }                      │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 4. API Specification

### 4.1 Simplified Invoice Registration

**Endpoint:** `POST /v1/invoices`

**Headers:**
```
Authorization: Bearer {jwt_token}
Idempotency-Key: {uuid}  # Required
Content-Type: application/json
```

**Request Body (Client sends):**
```json
{
  "buyer": {
    "tin": "0088514835",
    "legalName": "Buyer Company PLC",
    "email": "buyer@example.com",
    "phone": "+251911234567",
    "region": "1",
    "wereda": "13",
    "city": "101",
    "houseNumber": "101",
    "vatNumber": "43256663343256663322"
  },
  "items": [
    {
      "itemCode": "SKU-001",
      "description": "Product Name",
      "quantity": 4,
      "unitPrice": 796.68,
      "taxCode": "VAT15",
      "nature": "goods",
      "unit": "PCS"
    }
  ],
  "paymentMode": "CASH",
  "transactionType": "B2C"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "irn": "d1523d2be5f28244a899e7a2ae04de714adf06d59c7e48ff7ba98fd4df279e65",
    "documentNumber": "6",
    "ackDate": "2026-04-17T10:30:00.000Z",
    "status": "A",
    "qrCode": "base64encodedqr...",
    "qrCodeUrl": "https://api.dlware.et/qr/{irn}"
  }
}
```

### 4.2 What Dlware Adds Automatically

| Added By | Field | Source |
|----------|-------|--------|
| Dlware | SellerDetails.* | Static profile (DB) |
| Dlware | SourceSystem.* | Static profile (DB) |
| Dlware | DocumentDetails.DocumentNumber | tenant_chains |
| Dlware | DocumentDetails.Date | Current timestamp |
| Dlware | SourceSystem.InvoiceCounter | = DocumentNumber |
| Dlware | ReferenceDetails.PreviousIrn | tenant_chains.last_irn |
| Dlware | ValueDetails.* | Calculated from items |
| Dlware | signature | OpenBao signing |
| Dlware | certificate | OpenBao vault |

### 4.3 Tax Calculation Rules

Dlware calculates tax automatically based on tax code:

| Tax Code | Rate | Calculation |
|----------|------|-------------|
| VAT15 | 15% | PreTaxValue × 0.15 |
| ZERO | 0% | 0 |
| EXEMPT | 0% | 0 |
| WITHHOLD | 2% | PreTaxValue × 0.02 |

**Line-level calculation:**
```
PreTaxValue = Quantity × UnitPrice - Discount
TaxAmount = PreTaxValue × TaxRate
TotalLineAmount = PreTaxValue + TaxAmount
```

---

## 5. Tenant Onboarding (KYB)

### 5.1 Required Static Data Collection

During onboarding, Dlware collects:

```
┌─────────────────────────────────────────────────────────────────┐
│                 ONBOARDING DATA REQUIREMENTS                      │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  Business Information                                            │
│  ├── Legal Name (required)                                       │
│  ├── TIN (10 digits, validated)                                  │
│  ├── VAT Number (validated pattern)                              │
│  ├── Business License Number                                     │
│  ├── Contact Email (for notifications)                          │
│  └── Contact Phone (+251 format)                                 │
│                                                                  │
│  Address                                                         │
│  ├── Region Code (1-13)                                          │
│  ├── Wereda Code                                                 │
│  ├── City Code                                                   │
│  ├── SubCity (optional)                                          │
│  ├── Locality (optional)                                         │
│  └── House Number                                                │
│                                                                  │
│  POS/Source System                                               │
│  ├── System Number (from MoR registration)                       │
│  ├── System Type (POS, ERP, WEB, MOBILE)                        │
│  ├── Default Cashier Name                                         │
│  └── Default Sales Person Name                                   │
│                                                                  │
│  EIMS Credentials (from MoR)                                     │
│  ├── clientId                                                    │
│  ├── clientSecret                                                │
│  └── apiKey                                                      │
│                                                                  │
│  Security (for signing)                                          │
│  ├── INSA Certificate (uploaded or via CSR)                    │
│  └── Private Key (stored in OpenBao, never exposed)              │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### 5.2 Onboarding API

**Endpoint:** `POST /v1/tenants/onboard`

```json
{
  "business": {
    "legalName": "Acme Ethiopia PLC",
    "tin": "0097209064",
    "vatNumber": "43256663343256663322",
    "contactEmail": "admin@acme.et",
    "contactPhone": "+251911234567"
  },
  "address": {
    "region": "1",
    "wereda": "13",
    "city": "101",
    "houseNumber": "456"
  },
  "sourceSystem": {
    "systemNumber": "B9672AE3DC",
    "systemType": "POS",
    "defaultCashier": "John Doe",
    "defaultSalesPerson": "Jane Smith"
  },
  "eimsCredentials": {
    "clientId": "uuid-from-mor",
    "clientSecret": "uuid-from-mor",
    "apiKey": "uuid-from-mor"
  },
  "certificate": {
    "type": "upload",  // or "csr"
    "data": "base64-encoded-certificate"
  }
}
```

---

## 6. EIMS Compliance Mapping

### 6.1 Field Mapping Table

| EIMS Field | Type | Source | Validation |
|------------|------|--------|------------|
| **BuyerDetails.Tin** | string | Request | 10 digits |
| **BuyerDetails.LegalName** | string | Request | required, max 255 |
| **BuyerDetails.VatNumber** | string | Request | 3-25 digits |
| **BuyerDetails.Email** | string | Request | valid email |
| **BuyerDetails.Phone** | string | Request | +251 format |
| **BuyerDetails.Region** | string | Request | region code |
| **BuyerDetails.Wereda** | string | Request | wereda code |
| **BuyerDetails.City** | string | Request | city code |
| **BuyerDetails.Country** | string | default | "1" (Ethiopia) |
| **SellerDetails.*** | object | Static DB | from tenant profile |
| **DocumentDetails.DocumentNumber** | string | Platform | sequential |
| **DocumentDetails.Date** | string | Platform | current, DD-MM-YYYYTHH:MM:SS |
| **DocumentDetails.Type** | string | Request | INV, CN, DN |
| **ItemList[].LineNumber** | int | Platform | 1, 2, 3... |
| **ItemList[].ItemCode** | string | Request | required |
| **ItemList[].ProductDescription** | string | Request | required |
| **ItemList[].Quantity** | decimal | Request | > 0 |
| **ItemList[].Unit** | string | Request | e.g., PCS, KG |
| **ItemList[].UnitPrice** | decimal | Request | >= 0 |
| **ItemList[].NatureOfSupplies** | string | Request | "goods" or "service" |
| **ItemList[].TaxCode** | string | Request | VAT15, ZERO, EXEMPT |
| **ItemList[].PreTaxValue** | decimal | Calculated | quantity × unitPrice |
| **ItemList[].TaxAmount** | decimal | Calculated | preTax × rate |
| **ItemList[].TotalLineAmount** | decimal | Calculated | preTax + tax |
| **ItemList[].Discount** | decimal | Request | default 0 |
| **ItemList[].ExciseTaxValue** | decimal | Request | default 0 |
| **PaymentDetails.Mode** | string | Request | CASH, CREDIT, BANK_TRANSFER |
| **PaymentDetails.PaymentTerm** | string | Request | CASH, CREDIT, INSTALLMENT |
| **ReferenceDetails.PreviousIrn** | string | Platform | from chain |
| **ReferenceDetails.RelatedDocument** | string | Request | for CN/DN only |
| **SourceSystem.SystemNumber** | string | Static DB | from tenant |
| **SourceSystem.SystemType** | string | Static DB | from tenant |
| **SourceSystem.CashierName** | string | Static DB | default cashier |
| **SourceSystem.SalesPersonName** | string | Static DB | default salesperson |
| **SourceSystem.InvoiceCounter** | int | Platform | = DocumentNumber |
| **TransactionType** | string | Request | B2C, B2B, EXP, IMP |
| **ValueDetails.TotalValue** | decimal | Calculated | sum of line totals |
| **ValueDetails.TaxValue** | decimal | Calculated | sum of tax amounts |
| **ValueDetails.Discount** | decimal | Calculated | sum of discounts |
| **ValueDetails.ExciseValue** | decimal | Calculated | sum of excise |
| **ValueDetails.InvoiceCurrency** | string | default | "ETB" |
| **Version** | string | Platform | "1" |

---

## 7. Error Handling

### 7.1 Client Errors (400-499)

| Code | EIMS Message | Cause | Resolution |
|------|--------------|-------|------------|
| 400 | SCHEMA ERROR | Invalid field format | Check field requirements |
| 406 | Document number error | Sequence mismatch | System auto-corrects |
| 401 | Token expired | Auth issue | Auto-refresh token |

### 7.2 System Errors (500+)

| Code | Scenario | Action |
|------|----------|--------|
| 503 | EIMS unavailable | Queue invoice, retry with backoff |
| 500 | Internal error | Log, alert, manual review |
| 409 | Idempotency conflict | Return cached response |

---

## 8. Reliability & Processing

### 8.1 Sequential Processing
- Each tenant's invoices are processed **sequentially** via Redis distributed locks
- Lock timeout: 180 seconds with automatic renewal every 60 seconds
- Invoices for **different tenants** are processed **in parallel**
- Ensures IRN chain integrity while maximizing throughput

### 8.2 Non-Functional Requirements

### 8.3 Performance

| Metric | Target |
|--------|--------|
| API Response Time (p95) | < 2 seconds |
| Throughput | 100 invoices/second (clustered) |
| Concurrent tenants | 10,000+ |

### 8.4 Availability

| Tier | SLA | Support |
|------|-----|---------|
| Starter | 99.5% | Community |
| API | 99.9% | Email |
| Enterprise | 99.99% | Dedicated |

### 8.5 Security

- Private keys never leave OpenBao
- All traffic encrypted (TLS 1.3)
- Multi-tenant data isolation (RLS)
- Audit logging for all operations

---

## 10. Success Metrics

### 10.1 Developer Experience

| Metric | Target |
|--------|--------|
| Time to first invoice (integration) | < 30 minutes |
| Lines of code to integrate | < 50 |
| API calls per invoice | 1 |

### 10.2 Business Impact

| Metric | Target |
|--------|--------|
| Invoice registration success rate | > 99.9% |
| Average processing time | < 1 second |
| Support tickets per 1000 invoices | < 1 |

---

**Confidential - BirrLink Financial Technologies S.C.**
