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

# --- Task 3: new modules, connected without changing existing classes ---
from inventory.discounts.corporate import CorporateContractDiscount
from inventory.notifications.sms import SmsNotifier
from inventory.payments.paypal import PayPalPaymentProcessor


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


def extended_configuration() -> OrderService:
    """Task 3: Corporate contract, PayPal and SMS are plugged in here only."""
    return OrderService(
        validator=NonEmptyOrderValidator(),
        discount_strategies=[
            VipContractDiscount(),
            StandardContractDiscount(),
            CorporateContractDiscount(),        # new
        ],
        payment_processors=[
            CreditCardPaymentProcessor(),
            CryptoPaymentProcessor(),
            PayPalPaymentProcessor(),           # new
        ],
        repository=MySQLOrderRepository("mysql://warehouse_db"),
        notifier=SmsNotifier(gateway="TurboSMS"),  # new (instead of Email)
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

    print()
    print("=== Extended configuration (Task 3: Corporate + PayPal + SMS) ===")
    service = extended_configuration()
    corp_order = RestockOrder("R-2001", "MegaSupply Corp", "Corporate", make_items(),
                              manager_phone="+380501234567")
    service.process_order(corp_order, "PayPal")

    print()
    print("=== Error handling ===")
    try:
        service.process_order(RestockOrder("R-2002", "Empty Ltd", "VIP"), "PayPal")
    except ValueError as error:
        print(f"Rejected: {error}")


if __name__ == "__main__":
    main()
