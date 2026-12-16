"""Domain models: plain data, no behaviour that depends on infrastructure."""
from dataclasses import dataclass, field
from decimal import Decimal
from typing import List, Optional


@dataclass(frozen=True)
class OrderItem:
    sku: str
    name: str
    price: Decimal          # price of the whole position (unit price * qty)


@dataclass
class RestockOrder:
    """An order to restock the warehouse from a supplier."""
    id: str
    supplier: str
    contract_type: str      # "VIP", "Standard", "Corporate", ...
    items: List[OrderItem] = field(default_factory=list)
    manager_email: Optional[str] = None
    manager_phone: Optional[str] = None

    @property
    def subtotal(self) -> Decimal:
        return sum((item.price for item in self.items), Decimal("0"))


@dataclass(frozen=True)
class PaymentResult:
    success: bool
    transaction_id: str
    amount: Decimal
    provider: str
