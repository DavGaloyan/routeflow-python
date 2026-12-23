class ReceiptService:
    def __init__(self, store):
        self.store = store

    def receipt(self, number):
        item = self.store.get(number)
        return {"number": number, "service": item.service, "amount": item.amount}


class DispatchService:
    def lane(self, booking):
        return "priority" if booking.service == "express" else "regular"
