"""Payment abstraction (DIP): OrderService depends on this interface only."""
from abc import ABC, abstractmethod
from decimal import Decimal

from inventory.models import PaymentResult, RestockOrder


class PaymentProcessor(ABC):
    @property
    @abstractmethod
    def method(self) -> str:
        """Payment method name, e.g. "CreditCard"."""

    @abstractmethod
    def pay(self, order: RestockOrder, amount: Decimal) -> PaymentResult:
        """Charge the amount for the order."""
