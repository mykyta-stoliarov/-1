from decimal import Decimal

from inventory.models import PaymentResult, RestockOrder
from inventory.payments.base import PaymentProcessor


class CryptoPaymentProcessor(PaymentProcessor):
    """Crypto payment via Coinbase (the API call is simulated)."""

    @property
    def method(self) -> str:
        return "Crypto"

    def pay(self, order: RestockOrder, amount: Decimal) -> PaymentResult:
        print(f"[Coinbase] Processing crypto payment for {amount} UAH")
        return PaymentResult(True, f"coinbase-{order.id}", amount, "Coinbase")
