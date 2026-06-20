from enum import Enum
from pydantic import BaseModel, Field, ConfigDict
from decimal import Decimal
from typing import Optional, List


class InvoiceStatus(str, Enum):
    PENDING = "PENDING"
    QUEUED = "QUEUED"
    REGISTERED = "REGISTERED"
    FAILED = "FAILED"

class BuyerDetails(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    tin: str = Field(..., pattern=r'^\d{10}$')
    legalName: str = Field(..., max_length=255)
    vatNumber: Optional[str] = Field(None, max_length=25)
    email: Optional[str] = None
    phone: Optional[str] = None
    region: str
    wereda: str
    city: Optional[str] = None
    houseNumber: Optional[str] = None
    locality: Optional[str] = None
    subCity: Optional[str] = None
    country: str = "1"

class InvoiceItem(BaseModel):
    itemCode: str
    description: str
    quantity: Decimal = Field(..., gt=0)
    unitPrice: Decimal = Field(..., ge=0)
    taxCode: str = Field(..., pattern=r'^(VAT15|ZERO|EXEMPT|WITHHOLD)$')
    nature: str = Field(..., pattern=r'^(goods|service)$')
    unit: str = "PCS"
    discount: Decimal = Field(Decimal(0), ge=0)
    exciseTaxValue: Decimal = Field(Decimal(0), ge=0)

    @property
    def pre_tax_value(self) -> Decimal:
        return self.quantity * self.unitPrice - self.discount

    @property
    def tax_amount(self) -> Decimal:
        rates = {"VAT15": Decimal("0.15"), "WITHHOLD": Decimal("0.02"), "ZERO": Decimal(0), "EXEMPT": Decimal(0)}
        return self.pre_tax_value * rates.get(self.taxCode, Decimal(0))

    @property
    def total_line_amount(self) -> Decimal:
        return self.pre_tax_value + self.tax_amount

class InvoiceRequest(BaseModel):
    buyer: BuyerDetails
    items: List[InvoiceItem] = Field(..., min_length=1)
    paymentMode: str = Field(..., pattern=r'^(CASH|CREDIT|BANK_TRANSFER)$')
    transactionType: str = Field("B2C", pattern=r'^(B2C|B2B|EXP|IMP)$')
    documentType: str = Field("INV", pattern=r'^(INV|CN|DN)$')

class InvoiceResponse(BaseModel):
    success: bool = True
    data: dict


class InvoiceSummary(BaseModel):
    id: str
    docNumber: int
    status: InvoiceStatus
    irn: Optional[str] = None
    created_at: str


class InvoiceListResponse(BaseModel):
    invoices: List[InvoiceSummary]
    total: int
    page: int
    limit: int
    hasNext: bool


class InvoiceSearchResponse(BaseModel):
    irn: Optional[str] = None
    status: InvoiceStatus
    docNumber: int
    registered_at: Optional[str] = None
