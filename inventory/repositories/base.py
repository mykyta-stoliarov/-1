"""Persistence abstraction (DIP) - the service knows nothing about MySQL."""
from abc import ABC, abstractmethod
from decimal import Decimal
from typing import Optional

from inventory.models import RestockOrder


class OrderRepository(ABC):
    @abstractmethod
    def save(self, order: RestockOrder, total: Decimal) -> None:
        """Persist the processed restock order."""

    @abstractmethod
    def get_total(self, order_id: str) -> Optional[Decimal]:
        """Return the saved total of the order or None."""
