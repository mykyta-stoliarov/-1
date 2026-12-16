"""Discount strategies (Strategy pattern) - open for extension (OCP)."""
from abc import ABC, abstractmethod
from decimal import Decimal


class DiscountStrategy(ABC):
    """Supplier discount for one contract type."""

    @property
    @abstractmethod
    def contract_type(self) -> str:
        """Contract type this strategy is registered for."""

    @abstractmethod
    def rate(self) -> Decimal:
        """Discount rate in range [0, 1)."""

    def apply(self, subtotal: Decimal) -> Decimal:
        return (subtotal * (Decimal("1") - self.rate())).quantize(Decimal("0.01"))


class NoDiscount(DiscountStrategy):
    """Fallback for contract types without a discount (Null Object)."""

    @property
    def contract_type(self) -> str:
        return "*"

    def rate(self) -> Decimal:
        return Decimal("0")
