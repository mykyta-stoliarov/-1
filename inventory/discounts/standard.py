from decimal import Decimal

from inventory.discounts.base import DiscountStrategy


class StandardContractDiscount(DiscountStrategy):
    @property
    def contract_type(self) -> str:
        return "Standard"

    def rate(self) -> Decimal:
        return Decimal("0.05")
