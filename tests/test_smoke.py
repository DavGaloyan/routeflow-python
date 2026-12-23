import unittest
from routeflow.app import Application

class RouteTests(unittest.TestCase):
    def setUp(self):
        self.app = Application()

    def test_standard(self):
        self.assertEqual(self.app.quotes.quote("north", 2, "standard"), 200)

    def test_express(self):
        self.assertEqual(self.app.quotes.quote("north", 2, "express"), 400)

    def test_receipt(self):
        order = self.app.bookings.confirm("south", 3, "standard")
        self.assertEqual(self.app.receipts.receipt(order["number"])["amount"], 240)

    def test_dispatch(self):
        order = self.app.bookings.confirm("north", 1, "express")
        self.assertEqual(self.app.dispatch.lane(self.app.store.get(order["number"])), "priority")

if __name__ == "__main__":
    unittest.main()
