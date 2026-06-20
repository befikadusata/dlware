import pytest
from src.models.invoice import InvoiceRequest, InvoiceItem, BuyerDetails

def test_invoice_item_calculations():
    item = InvoiceItem(
        itemCode="SKU-001",
        description="Test",
        quantity=2,
        unitPrice=100,
        taxCode="VAT15",
        nature="goods"
    )
    assert item.pre_tax_value == 200
    assert item.tax_amount == 30
    assert item.total_line_amount == 230

def test_invoice_item_zero_tax():
    item = InvoiceItem(
        itemCode="SKU-002",
        description="Test",
        quantity=1,
        unitPrice=50,
        taxCode="ZERO",
        nature="goods"
    )
    assert item.tax_amount == 0
    assert item.total_line_amount == 50

def test_buyer_details_validation():
    with pytest.raises(ValueError):
        BuyerDetails(
            tin="123",
            legalName="Test",
            region="1",
            wereda="2"
        )
