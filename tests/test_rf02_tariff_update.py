import unittest

from routeflow.app import Application


class Rf02TariffUpdateTests(unittest.TestCase):
    """RF-02: new calculations after a tariff update must use the new rate without restart."""

    def setUp(self):
        self.app = Application()

    def test_tariff_book_calculation_reflects_update(self):
        # Rejects the hypothesis that TariffBook.update itself loses the new rate.
        self.app.tariffs.update("north", 120)
        self.assertEqual(self.app.tariffs.calculate("north", 2, "standard"), 240)

    def test_quote_after_rate_update_uses_new_rate(self):
        self.assertEqual(self.app.quotes.quote("north", 2, "standard"), 200)
        self.app.tariffs.update("north", 120)
        self.assertEqual(self.app.quotes.quote("north", 2, "standard"), 240)

    def test_confirmation_after_rate_update_uses_new_rate(self):
        self.assertEqual(self.app.bookings.confirm("north", 2, "standard")["amount"], 200)
        self.app.tariffs.update("north", 120)
        self.assertEqual(self.app.bookings.confirm("north", 2, "standard")["amount"], 240)

    def test_quote_after_second_rate_update_uses_latest_rate(self):
        self.assertEqual(self.app.quotes.quote("south", 4, "express"), 640)
        self.app.tariffs.update("south", 90)
        self.assertEqual(self.app.quotes.quote("south", 4, "express"), 720)
        self.app.tariffs.update("south", 95)
        self.assertEqual(self.app.quotes.quote("south", 4, "express"), 760)

    def test_uncached_route_already_uses_new_rate_after_update(self):
        # Diagnostic control: only previously cached routes are stale.
        self.assertEqual(self.app.quotes.quote("north", 2, "standard"), 200)
        self.app.tariffs.update("north", 120)
        self.assertEqual(self.app.quotes.quote("north", 3, "standard"), 360)

    def test_other_zone_quote_is_not_affected_by_update(self):
        self.assertEqual(self.app.quotes.quote("north", 2, "standard"), 200)
        self.assertEqual(self.app.quotes.quote("south", 2, "standard"), 160)
        self.app.tariffs.update("north", 120)
        self.assertEqual(self.app.quotes.quote("south", 2, "standard"), 160)


if __name__ == "__main__":
    unittest.main()
