"""Task 3: new payment method PayPal - a NEW class, nothing else changed (OCP)."""
from decimal import Decimal

from inventory.models import PaymentResult, RestockOrder
from inventory.payments.base import PaymentProcessor


class PayPalPaymentProcessor(PaymentProcessor):
    @property
    def method(self) -> str:
        return "PayPal"

    def pay(self, order: RestockOrder, amount: Decimal) -> PaymentResult:
        print(f"[PayPal] Processing PayPal payment for {amount} UAH")
        return PaymentResult(True, f"paypal-{order.id}", amount, "PayPal")
