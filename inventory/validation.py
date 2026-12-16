"""Order validation - a separate responsibility (SRP)."""
from abc import ABC, abstractmethod

from inventory.models import RestockOrder


class EmptyOrderError(ValueError):
    """Raised when a restock order contains no items."""


class OrderValidator(ABC):
    @abstractmethod
    def validate(self, order: RestockOrder) -> None:
        """Raise an exception if the order is invalid."""


class NonEmptyOrderValidator(OrderValidator):
    def validate(self, order: RestockOrder) -> None:
        if not order.items:
            raise EmptyOrderError(f"Restock order {order.id} is empty")
