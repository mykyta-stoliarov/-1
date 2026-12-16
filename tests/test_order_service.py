"""Unit tests. Run:  python -m unittest discover -s tests -v"""
import ast
import io
import unittest
from contextlib import redirect_stdout
from decimal import Decimal
from pathlib import Path

from inventory.discounts import StandardContractDiscount, VipContractDiscount
from inventory.discounts.corporate import CorporateContractDiscount
from inventory.models import OrderItem, PaymentResult, RestockOrder
from inventory.notifications.base import Notifier
from inventory.payments.base import PaymentProcessor
from inventory.payments.paypal import PayPalPaymentProcessor
from inventory.repositories import InMemoryOrderRepository
from inventory.services import OrderService, UnsupportedPaymentMethodError
from inventory.validation import EmptyOrderError, NonEmptyOrderValidator


class FakePayment(PaymentProcessor):
    method = "Fake"

    def __init__(self):
        self.charged = []

    def pay(self, order, amount):
        self.charged.append(amount)
        return PaymentResult(True, "t-1", amount, "Fake")


class FakeNotifier(Notifier):
    def __init__(self):
        self.messages = []

    def notify(self, order, message):
        self.messages.append(message)


def make_order(contract_type, items=True):
    items = [OrderItem("A", "a", Decimal("600")), OrderItem("B", "b", Decimal("400"))] if items else []
    return RestockOrder("R-1", "Supplier", contract_type, items)


class OrderServiceTest(unittest.TestCase):
    def setUp(self):
        self.payment = FakePayment()
        self.repository = InMemoryOrderRepository()
        self.notifier = FakeNotifier()
        self.service = OrderService(
            validator=NonEmptyOrderValidator(),
            discount_strategies=[VipContractDiscount(), StandardContractDiscount(),
                                 CorporateContractDiscount()],
            payment_processors=[self.payment],
            repository=self.repository,
            notifier=self.notifier,
        )

    def test_discounts_by_contract_type(self):
        expected = {"VIP": "800.00", "Standard": "950.00",
                    "Corporate": "700.00", "Unknown": "1000.00"}
        for contract_type, total in expected.items():
            with self.subTest(contract_type=contract_type):
                self.assertEqual(self.service.calculate_total(make_order(contract_type)),
                                 Decimal(total))

    def test_full_workflow(self):
        self.service.process_order(make_order("Corporate"), "Fake")
        self.assertEqual(self.payment.charged, [Decimal("700.00")])
        self.assertEqual(self.repository.get_total("R-1"), Decimal("700.00"))
        self.assertEqual(len(self.notifier.messages), 1)

    def test_empty_order_is_rejected_and_nothing_is_saved(self):
        with self.assertRaises(EmptyOrderError):
            self.service.process_order(make_order("VIP", items=False), "Fake")
        self.assertEqual(self.repository.saved, {})
        self.assertEqual(self.payment.charged, [])

    def test_unknown_payment_method(self):
        with self.assertRaises(UnsupportedPaymentMethodError):
            self.service.process_order(make_order("VIP"), "Cash")

    def test_paypal_is_substitutable(self):
        """LSP: any PaymentProcessor works with the service."""
        service = OrderService(NonEmptyOrderValidator(), [VipContractDiscount()],
                               [PayPalPaymentProcessor()], self.repository, self.notifier)
        with redirect_stdout(io.StringIO()):
            result = service.process_order(make_order("VIP"), "PayPal")
        self.assertEqual(result.provider, "PayPal")
        self.assertEqual(result.amount, Decimal("800.00"))


class DependencyInversionTest(unittest.TestCase):
    def test_order_service_imports_only_abstractions(self):
        source = Path(__file__).parents[1] / "inventory" / "services" / "order_service.py"
        tree = ast.parse(source.read_text(encoding="utf-8"))
        modules = {node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)}
        allowed = {"decimal", "typing", "inventory.models", "inventory.validation",
                   "inventory.discounts.base", "inventory.payments.base",
                   "inventory.repositories.base", "inventory.notifications.base"}
        self.assertTrue(modules <= allowed, f"Concrete imports found: {modules - allowed}")


if __name__ == "__main__":
    unittest.main()
