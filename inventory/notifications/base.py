"""Notification abstraction (DIP, ISP - one small method)."""
from abc import ABC, abstractmethod

from inventory.models import RestockOrder


class Notifier(ABC):
    @abstractmethod
    def notify(self, order: RestockOrder, message: str) -> None:
        """Notify the warehouse manager about the order."""
