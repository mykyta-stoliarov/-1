"""Task 3: new contract type "Corporate" (30 %).

Added as a NEW class only - no existing class was modified (OCP).
"""
from decimal import Decimal

from inventory.discounts.base import DiscountStrategy


class CorporateContractDiscount(DiscountStrategy):
    @property
    def contract_type(self) -> str:
        return "Corporate"

    def rate(self) -> Decimal:
        return Decimal("0.30")
