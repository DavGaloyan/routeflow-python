import unittest

from routeflow.app import Application


class ShipmentValidationTests(unittest.TestCase):
    """Boundary and negative checks for weight, zone, service, rate and factor."""

    def setUp(self):
        self.app = Application()

    def test_confirm_rejects_non_positive_weights(self):
        for bad in (0, -1, -100):
            with self.subTest(weight=bad):
                with self.assertRaises(ValueError):
                    self.app.bookings.confirm("north", bad, "standard")

    def test_confirm_rejects_non_integer_weights(self):
        for bad in (1.5, 2.0, "2", None, True, False):
            with self.subTest(weight=bad):
                with self.assertRaises(ValueError):
                    self.app.bookings.confirm("north", bad, "standard")

    def test_confirm_rejects_unknown_zone(self):
        for bad in ("mars", "", None):
            with self.subTest(zone=bad):
                with self.assertRaises(ValueError):
                    self.app.bookings.confirm(bad, 2, "standard")

    def test_confirm_rejects_unknown_service(self):
        for bad in ("overnight", "", None):
            with self.subTest(service=bad):
                with self.assertRaises(ValueError):
                    self.app.bookings.confirm("north", 2, bad)

    def test_quote_rejects_invalid_requests_with_value_error(self):
        invalid = [
            ("mars", 2, "standard"),
            ("north", 2, "overnight"),
            ("north", 0, "standard"),
            ("north", -3, "express"),
            ("north", 2.5, "standard"),
            ("north", True, "standard"),
        ]
        for zone, weight, service in invalid:
            with self.subTest(zone=zone, weight=weight, service=service):
                with self.assertRaises(ValueError):
                    self.app.quotes.quote(zone, weight, service)

    def test_cached_route_does_not_bypass_validation(self):
        self.assertEqual(self.app.quotes.quote("north", 2, "standard"), 200)
        with self.assertRaises(ValueError):
            self.app.quotes.quote("north", 2.0, "standard")
        with self.assertRaises(ValueError):
            self.app.quotes.quote("north", True, "express")

    def test_minimum_weight_one_is_accepted(self):
        north = self.app.bookings.confirm("north", 1, "standard")
        south = self.app.bookings.confirm("south", 1, "express")
        self.assertEqual(north["amount"], 100)
        self.assertEqual(south["amount"], 160)

    def test_large_weight_keeps_integer_amount(self):
        order = self.app.bookings.confirm("north", 1_000_000, "express")
        self.assertEqual(order["amount"], 200_000_000)
        self.assertIs(type(order["amount"]), int)

    def test_failed_confirmation_does_not_create_booking(self):
        with self.assertRaises(ValueError):
            self.app.bookings.confirm("mars", 2, "standard")
        with self.assertRaises(ValueError):
            self.app.bookings.confirm("north", 2.5, "express")
        with self.assertRaises(ValueError):
            self.app.bookings.confirm("north", 2, "overnight")
        first_valid = self.app.bookings.confirm("north", 2, "standard")
        self.assertEqual(first_valid["number"], 1)
        self.assertEqual(first_valid["amount"], 200)

    def test_update_rejects_unknown_zone(self):
        with self.assertRaises(ValueError):
            self.app.tariffs.update("mars", 120)
        with self.assertRaises(ValueError):
            self.app.tariffs.update(None, 120)
        self.assertEqual(self.app.quotes.quote("north", 2, "standard"), 200)

    def test_update_rejects_invalid_rate(self):
        for bad in (0, -1, 12.5, True, "120", None):
            with self.subTest(rate=bad):
                with self.assertRaises(ValueError):
                    self.app.tariffs.update("north", bad)
        self.assertEqual(self.app.quotes.quote("north", 2, "standard"), 200)

    def test_failed_update_does_not_change_revision_or_valid_prices(self):
        before = self.app.tariffs.revision
        with self.assertRaises(ValueError):
            self.app.tariffs.update("north", -5)
        with self.assertRaises(ValueError):
            self.app.tariffs.update_factor("standard", 0)
        self.assertEqual(self.app.tariffs.revision, before)
        self.assertEqual(self.app.quotes.quote("north", 2, "standard"), 200)

    def test_public_rate_mapping_is_read_only(self):
        with self.assertRaises(TypeError):
            self.app.tariffs.rates["north"] = 1
        with self.assertRaises(TypeError):
            self.app.tariffs.factors["standard"] = 100


if __name__ == "__main__":
    unittest.main()
