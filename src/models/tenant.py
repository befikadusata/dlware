from pydantic import BaseModel, Field, field_validator
from typing import Optional

class BusinessInfo(BaseModel):
    legalName: str = Field(..., max_length=255)
    tin: str = Field(..., pattern=r'^\d{10}$')
    vatNumber: Optional[str] = Field(None, pattern=r'^\d{3,25}$')
    contactEmail: str
    contactPhone: str = Field(..., pattern=r'^\+251\d{9}$')

class AddressInfo(BaseModel):
    region: str = Field(..., min_length=1, max_length=2)
    wereda: str
    city: Optional[str] = None
    subCity: Optional[str] = None
    locality: Optional[str] = None
    houseNumber: Optional[str] = None

class SourceSystemInfo(BaseModel):
    systemNumber: str = Field(..., min_length=1, max_length=20)
    systemType: str = Field("POS", pattern=r'^(POS|ERP|WEB|MOBILE)$')
    defaultCashier: Optional[str] = None
    defaultSalesPerson: Optional[str] = None

class EIMSCredentials(BaseModel):
    clientId: str
    clientSecret: str
    apiKey: str

class CertificateInfo(BaseModel):
    type: str = Field(..., pattern=r'^(upload|csr)$')
    data: str  # base64 encoded certificate

class TenantOnboardRequest(BaseModel):
    business: BusinessInfo
    address: AddressInfo
    sourceSystem: SourceSystemInfo
    eimsCredentials: EIMSCredentials
    certificate: CertificateInfo

class TenantResponse(BaseModel):
    id: str
    tin: str
    legalName: str
    active: bool
    created_at: str


class TenantSummary(BaseModel):
    id: str
    tin: str
    legalName: str
    active: bool
