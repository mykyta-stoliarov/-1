"""OrderService - coordinates the restock order workflow.

The service imports ONLY abstractions. Every concrete implementation
is passed in through the constructor (Dependency Injection), so adding
a contract type, a payment method or a notification channel never
requires changing this class (OCP + DIP).
"""
from decimal import Decimal
from typing import Iterable

from inventory.discounts.base import DiscountStrategy, NoDiscount
from inventory.models import PaymentResult, RestockOrder
from inventory.notifications.base import Notifier
from inventory.payments.base import PaymentProcessor
from inventory.repositories.base import OrderRepository
from inventory.validation import OrderValidator


class UnsupportedPaymentMethodError(ValueError):
    pass


class PaymentFailedError(RuntimeError):
    pass


class OrderService:
    def __init__(
        self,
        validator: OrderValidator,
        discount_strategies: Iterable[DiscountStrategy],
        payment_processors: Iterable[PaymentProcessor],
        repository: OrderRepository,
        notifier: Notifier,
        default_discount: DiscountStrategy = NoDiscount(),
    ):
        self._validator = validator
        self._discounts = {s.contract_type: s for s in discount_strategies}
        self._payments = {p.method: p for p in payment_processors}
        self._repository = repository
        self._notifier = notifier
        self._default_discount = default_discount

    def calculate_total(self, order: RestockOrder) -> Decimal:
        strategy = self._discounts.get(order.contract_type, self._default_discount)
        return strategy.apply(order.subtotal)

    def process_order(self, order: RestockOrder, payment_method: str) -> PaymentResult:
        self._validator.validate(order)

        processor = self._payments.get(payment_method)
        if processor is None:
            raise UnsupportedPaymentMethodError(
                f"Payment method '{payment_method}' is not configured. "
                f"Available: {', '.join(sorted(self._payments))}"
            )

        total = self.calculate_total(order)
        result = processor.pay(order, total)
        if not result.success:
            raise PaymentFailedError(f"Payment for order {order.id} failed")

        self._repository.save(order, total)
        self._notifier.notify(
            order, f"Restock order {order.id} is processed, total {total} UAH."
        )
        return result
