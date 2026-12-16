from inventory.discounts.base import DiscountStrategy, NoDiscount
from inventory.discounts.standard import StandardContractDiscount
from inventory.discounts.vip import VipContractDiscount

__all__ = [
    "DiscountStrategy",
    "NoDiscount",
    "StandardContractDiscount",
    "VipContractDiscount",
]
