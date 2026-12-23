import unittest

from routeflow.app import Application


class Rf01QuoteCacheTests(unittest.TestCase):
    """RF-01: two shipments of equal weight but different service must not share a price."""

    def setUp(self):
        self.app = Application()

    def test_tariff_arithmetic_is_correct_for_both_services(self):
        # Rejects the hypothesis that TariffBook.calculate uses a wrong factor.
        self.assertEqual(self.app.tariffs.calculate("north", 2, "standard"), 200)
        self.assertEqual(self.app.tariffs.calculate("north", 2, "express"), 400)

    def test_express_quote_after_standard_same_weight_is_not_aliased(self):
        self.app.quotes.quote("north", 2, "standard")
        self.assertEqual(self.app.quotes.quote("north", 2, "express"), 400)

    def test_standard_quote_after_express_same_weight_is_not_aliased(self):
        self.app.quotes.quote("north", 2, "express")
        self.assertEqual(self.app.quotes.quote("north", 2, "standard"), 200)

    def test_confirmed_express_after_standard_keeps_double_price(self):
        first = self.app.bookings.confirm("north", 2, "standard")
        second = self.app.bookings.confirm("north", 2, "express")
        self.assertEqual(first["amount"], 200)
        self.assertEqual(second["amount"], 400)
        self.assertEqual(self.app.receipts.receipt(second["number"])["amount"], 400)

    def test_same_weight_in_other_zone_is_quoted_separately(self):
        self.assertEqual(self.app.quotes.quote("north", 3, "standard"), 300)
        self.assertEqual(self.app.quotes.quote("south", 3, "standard"), 240)


if __name__ == "__main__":
    unittest.main()
