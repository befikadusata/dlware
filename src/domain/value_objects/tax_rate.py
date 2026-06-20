from enum import Enum
from decimal import Decimal
from dataclasses import dataclass

class TaxCode(str, Enum):
    VAT15 = "VAT15"
    ZERO = "ZERO"
    EXEMPT = "EXEMPT"
    WITHHOLD = "WITHHOLD"

@dataclass(frozen=True)
class TaxRate:
    code: TaxCode
    
    @property
    def rate(self) -> Decimal:
        rates = {
            TaxCode.VAT15: Decimal("0.15"),
            TaxCode.WITHHOLD: Decimal("0.02"),
            TaxCode.ZERO: Decimal("0.00"),
            TaxCode.EXEMPT: Decimal("0.00")
        }
        return rates[self.code]

    def calculate_tax(self, amount: Decimal) -> Decimal:
        return amount * self.rate
