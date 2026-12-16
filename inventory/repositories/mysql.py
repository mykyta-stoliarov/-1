from decimal import Decimal
from typing import Dict, Optional

from inventory.models import RestockOrder
from inventory.repositories.base import OrderRepository


class MySQLOrderRepository(OrderRepository):
    """MySQL storage (the database calls are simulated)."""

    def __init__(self, connection_string: str):
        self._connection_string = connection_string
        self._rows: Dict[str, Decimal] = {}

    def save(self, order: RestockOrder, total: Decimal) -> None:
        print(f"[MySQL] Saving restock order {order.id} "
              f"(supplier: {order.supplier}, total: {total})")
        self._rows[order.id] = total

    def get_total(self, order_id: str) -> Optional[Decimal]:
        return self._rows.get(order_id)
