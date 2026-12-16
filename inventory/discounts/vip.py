from decimal import Decimal

from inventory.discounts.base import DiscountStrategy


class VipContractDiscount(DiscountStrategy):
    @property
    def contract_type(self) -> str:
        return "VIP"

    def rate(self) -> Decimal:
        return Decimal("0.20")
