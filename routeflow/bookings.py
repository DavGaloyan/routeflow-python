from dataclasses import dataclass

@dataclass(frozen=True)
class Booking:
    number: int
    zone: str
    weight: int
    service: str

class BookingStore:
    def __init__(self):
        self._items = {}

    def add(self, zone, weight, service):
        item = Booking(len(self._items) + 1, zone, weight, service)
        self._items[item.number] = item
        return item

    def get(self, number):
        return self._items[number]

class BookingService:
    def __init__(self, quotes, store):
        self.quotes = quotes
        self.store = store

    def confirm(self, zone, weight, service):
        if weight <= 0 or service not in ("standard", "express"):
            raise ValueError("invalid shipment")
        amount = self.quotes.quote(zone, weight, service)
        item = self.store.add(zone, weight, service)
        return {"number": item.number, "amount": amount}
