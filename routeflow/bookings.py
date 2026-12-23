from dataclasses import dataclass
from threading import RLock


@dataclass(frozen=True)
class Booking:
    number: int
    zone: str
    weight: int
    service: str
    amount: int


class BookingStore:
    def __init__(self):
        self._items = {}
        self._lock = RLock()

    def add(self, zone, weight, service, amount):
        with self._lock:
            item = Booking(len(self._items) + 1, zone, weight, service, amount)
            self._items[item.number] = item
            return item

    def get(self, number):
        with self._lock:
            return self._items[number]


class BookingService:
    def __init__(self, quotes, store):
        self.quotes = quotes
        self.store = store

    def confirm(self, zone, weight, service):
        amount = self.quotes.quote(zone, weight, service)
        item = self.store.add(zone, weight, service, amount)
        return {"number": item.number, "amount": item.amount}
