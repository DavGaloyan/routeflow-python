class ReceiptService:
    def __init__(self, store, quotes):
        self.store = store
        self.quotes = quotes

    def receipt(self, number):
        item = self.store.get(number)
        return {"number": number, "service": item.service,
                "amount": self.quotes.quote(item.zone, item.weight, item.service)}

class DispatchService:
    def lane(self, booking):
        return "priority" if booking.service == "express" else "regular"
