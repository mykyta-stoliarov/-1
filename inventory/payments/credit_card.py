from decimal import Decimal

from inventory.models import PaymentResult, RestockOrder
from inventory.payments.base import PaymentProcessor


class CreditCardPaymentProcessor(PaymentProcessor):
    """Credit card payment via Stripe (the API call is simulated)."""

    @property
    def method(self) -> str:
        return "CreditCard"

    def pay(self, order: RestockOrder, amount: Decimal) -> PaymentResult:
        print(f"[Stripe] Processing credit card payment for {amount} UAH")
        return PaymentResult(True, f"stripe-{order.id}", amount, "Stripe")
