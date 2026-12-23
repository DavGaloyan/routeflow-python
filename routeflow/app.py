from .tariffs import TariffBook
from .quotes import QuoteService
from .bookings import BookingStore, BookingService
from .receipts import ReceiptService, DispatchService

class Application:
    def __init__(self):
        self.tariffs = TariffBook()
        self.quotes = QuoteService(self.tariffs)
        self.store = BookingStore()
        self.bookings = BookingService(self.quotes, self.store)
        self.receipts = ReceiptService(self.store, self.quotes)
        self.dispatch = DispatchService()

if __name__ == "__main__":
    app = Application()
    order = app.bookings.confirm("north", 2, "standard")
    print(order)
    print(app.receipts.receipt(order["number"]))
