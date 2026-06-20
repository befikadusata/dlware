import pytest
from decimal import Decimal
from src.domain.value_objects.tin import Tin
from src.domain.value_objects.money import Money
from src.domain.value_objects.tax_rate import TaxRate, TaxCode
from src.domain.value_objects.invoice_item import DomainInvoiceItem

def test_tin_validation():
    assert str(Tin("0088514835")) == "0088514835"
    with pytest.raises(ValueError, match="exactly 10 digits"):
        Tin("12345")

def test_money_rounding():
    m = Money(Decimal("100.555"))
    assert m.amount == Decimal("100.56")
    assert str(m) == "100.56 ETB"

def test_money_operations():
    m1 = Money(Decimal("10.00"))
    m2 = Money(Decimal("20.00"))
    assert (m1 + m2).amount == Decimal("30.00")
    assert (m2 - m1).amount == Decimal("10.00")
    assert (m1 * 2).amount == Decimal("20.00")

def test_tax_calculation():
    vat15 = TaxRate(TaxCode.VAT15)
    assert vat15.calculate_tax(Decimal("100.00")) == Decimal("15.00")
    
    withhold = TaxRate(TaxCode.WITHHOLD)
    assert withhold.calculate_tax(Decimal("100.00")) == Decimal("2.00")

def test_invoice_item_calculations():
    item = DomainInvoiceItem(
        item_code="SKU-001",
        description="Test Item",
        quantity=Decimal("2"),
        unit_price=Money(Decimal("100.00")),
        tax_rate=TaxRate(TaxCode.VAT15),
        nature="goods"
    )
    assert item.pre_tax_value.amount == Decimal("200.00")
    assert item.tax_amount.amount == Decimal("30.00")
    assert item.total_line_amount.amount == Decimal("230.00")

def test_invoice_item_with_discount():
    item = DomainInvoiceItem(
        item_code="SKU-001",
        description="Test Item",
        quantity=Decimal("1"),
        unit_price=Money(Decimal("100.00")),
        tax_rate=TaxRate(TaxCode.VAT15),
        nature="goods",
        discount=Money(Decimal("10.00"))
    )
    # (1 * 100) - 10 = 90
    assert item.pre_tax_value.amount == Decimal("90.00")
    # 90 * 0.15 = 13.50
    assert item.tax_amount.amount == Decimal("13.50")
    assert item.total_line_amount.amount == Decimal("103.50")
