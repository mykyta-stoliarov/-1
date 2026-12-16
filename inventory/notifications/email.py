from inventory.models import RestockOrder
from inventory.notifications.base import Notifier


class EmailNotifier(Notifier):
    def __init__(self, sender: str):
        self._sender = sender

    def notify(self, order: RestockOrder, message: str) -> None:
        if not order.manager_email:
            raise ValueError(f"Order {order.id} has no manager e-mail")
        print(f"[Email] {self._sender} -> {order.manager_email}: {message}")
