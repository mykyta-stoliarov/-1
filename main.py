"""Composition root: the only place where concrete classes are created
and wired together (Dependency Injection through the constructor).

Run:  python main.py
"""
from decimal import Decimal

from inventory.discounts import StandardContractDiscount, VipContractDiscount
from inventory.models import OrderItem, RestockOrder
from inventory.notifications import EmailNotifier
from inventory.payments import CreditCardPaymentProcessor, CryptoPaymentProcessor
from inventory.repositories import MySQLOrderRepository
from inventory.services import OrderService
from inventory.validation import NonEmptyOrderValidator


def make_items():
    return [
        OrderItem("SKU-001", "Pallet of A4 paper (40 boxes)", Decimal("12000.00")),
        OrderItem("SKU-017", "Barcode scanner Zebra DS2208", Decimal("3500.00")),
        OrderItem("SKU-042", "Stretch film, 20 rolls", Decimal("4500.00")),
    ]


def base_configuration() -> OrderService:
    """Configuration that reproduces the behaviour of the legacy class."""
    return OrderService(
        validator=NonEmptyOrderValidator(),
        discount_strategies=[VipContractDiscount(), StandardContractDiscount()],
        payment_processors=[CreditCardPaymentProcessor(), CryptoPaymentProcessor()],
        repository=MySQLOrderRepository("mysql://warehouse_db"),
        notifier=EmailNotifier(sender="noreply@warehouse.ua"),
    )


def main():
    print("=== Base configuration (behaviour of the legacy class) ===")
    service = base_configuration()
    vip_order = RestockOrder("R-1001", "Paper&Co LLC", "VIP", make_items(),
                             manager_email="manager@warehouse.ua")
    service.process_order(vip_order, "CreditCard")
    print()
    std_order = RestockOrder("R-1002", "PackPro LLC", "Standard", make_items(),
                             manager_email="manager@warehouse.ua")
    service.process_order(std_order, "Crypto")


if __name__ == "__main__":
    main()
