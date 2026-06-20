from dataclasses import dataclass
from decimal import Decimal
from typing import Optional
from src.domain.value_objects.money import Money
from src.domain.value_objects.tax_rate import TaxRate, TaxCode

@dataclass(frozen=True)
class DomainInvoiceItem:
    item_code: str
    description: str
    quantity: Decimal
    unit_price: Money
    tax_rate: TaxRate
    nature: str  # goods/service
    unit: str = "PCS"
    discount: Money = Money(Decimal("0.00"))
    excise_tax_value: Money = Money(Decimal("0.00"))

    @property
    def pre_tax_value(self) -> Money:
        # (quantity * unit_price) - discount
        amount = (self.quantity * self.unit_price.amount) - self.discount.amount
        return Money(amount, self.unit_price.currency)

    @property
    def tax_amount(self) -> Money:
        amount = self.tax_rate.calculate_tax(self.pre_tax_value.amount)
        return Money(amount, self.unit_price.currency)

    @property
    def total_line_amount(self) -> Money:
        return self.pre_tax_value + self.tax_amount
