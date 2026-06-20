from datetime import datetime
from typing import Dict, Any, List
from src.domain.entities import Tenant, TenantChain
from src.domain.value_objects.invoice_item import DomainInvoiceItem
from src.domain.value_objects.money import Money

class PayloadAssembler:
    @staticmethod
    def assemble(
        tenant: Tenant,
        chain: TenantChain,
        buyer: Dict[str, Any],
        items: List[DomainInvoiceItem],
        payment_mode: str,
        transaction_type: str = "B2C",
        document_type: str = "INV"
    ) -> Dict[str, Any]:
        """
        Pure domain logic to assemble the EIMS payload.
        Operates on domain objects.
        """
        processed_items = []
        total_tax = Money.from_float(0.0)
        total_pre_tax = Money.from_float(0.0)
        total_value = Money.from_float(0.0)

        for i, item in enumerate(items):
            processed_items.append({
                "LineNumber": i + 1,
                "NatureOfSupplies": item.nature,
                "UnitPrice": item.unit_price.to_float(),
                "TotalLineAmount": item.total_line_amount.to_float(),
                "PreTaxValue": item.pre_tax_value.to_float(),
                "Unit": item.unit,
                "TaxCode": item.tax_rate.code,
                "TaxAmount": item.tax_amount.to_float(),
                "Quantity": float(item.quantity),
                "Discount": item.discount.to_float(),
                "ExciseTaxValue": item.excise_tax_value.to_float(),
                "HarmonizationCode": None,
                "ProductDescription": item.description,
                "ItemCode": item.item_code
            })
            
            total_pre_tax += item.pre_tax_value
            total_tax += item.tax_amount
            total_value += item.total_line_amount

        payload = {
            "BuyerDetails": {
                "City": buyer.get("city", "101"),
                "Email": buyer.get("email"),
                "HouseNumber": buyer.get("houseNumber", "101"),
                "IdNumber": buyer.get("idNumber", "3333367896666"),
                "IdType": buyer.get("idType", "KID"),
                "Tin": buyer.get("tin"),
                "LegalName": buyer.get("legalName"),
                "Phone": buyer.get("phone"),
                "Region": buyer.get("region", "1"),
                "Country": "1",
                "Zone": None,
                "Kebele": buyer.get("locality"),
                "Wereda": buyer.get("wereda", "13"),
                "VatNumber": buyer.get("vatNumber", buyer.get("tin"))
            },
            "DocumentDetails": {
                "DocumentNumber": str(chain.doc_number),
                "Date": datetime.now().strftime("%d-%m-%YT%H:%M:%S"),
                "Type": document_type
            },
            "ItemList": processed_items,
            "PaymentDetails": {
                "Mode": payment_mode,
                "PaymentTerm": "IMMEDIATE"
            },
            "ReferenceDetails": {
                "PreviousIrn": chain.last_irn,
                "RelatedDocument": None
            },
            "SellerDetails": {
                "City": "101",
                "Email": f"{tenant.tin}@example.com",
                "HouseNumber": None,
                "LegalName": tenant.legal_name,
                "Locality": None,
                "Phone": "+251900000000",
                "Region": tenant.region,
                "SubCity": None,
                "Tin": tenant.tin,
                "VatNumber": tenant.vat_number,
                "Wereda": tenant.wereda
            },
            "SourceSystem": {
                "CashierName": "System",
                "InvoiceCounter": chain.doc_number,
                "SalesPersonName": "System",
                "SystemNumber": tenant.system_number,
                "SystemType": tenant.system_type
            },
            "TransactionType": transaction_type,
            "ValueDetails": {
                "Discount": 0,
                "ExciseValue": 0,
                "IncomeWithholdValue": 0,
                "TaxValue": total_tax.to_float(),
                "TotalValue": total_value.to_float(),
                "TransactionWithholdValue": 0,
                "InvoiceCurrency": total_value.currency
            },
            "Version": "1"
        }
        
        return payload
