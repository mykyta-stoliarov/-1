"""Task 3: SMS notification instead of e-mail - a NEW class only (OCP)."""
from inventory.models import RestockOrder
from inventory.notifications.base import Notifier


class SmsNotifier(Notifier):
    def __init__(self, gateway: str):
        self._gateway = gateway

    def notify(self, order: RestockOrder, message: str) -> None:
        if not order.manager_phone:
            raise ValueError(f"Order {order.id} has no manager phone")
        print(f"[SMS via {self._gateway}] -> {order.manager_phone}: {message}")
