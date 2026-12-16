from decimal import Decimal
from typing import Dict, Optional

from inventory.models import RestockOrder
from inventory.repositories.base import OrderRepository


class InMemoryOrderRepository(OrderRepository):
    """Storage in memory - used in unit tests instead of a real database."""

    def __init__(self):
        self.saved: Dict[str, Decimal] = {}

    def save(self, order: RestockOrder, total: Decimal) -> None:
        self.saved[order.id] = total

    def get_total(self, order_id: str) -> Optional[Decimal]:
        return self.saved.get(order_id)
