import unittest

from routeflow.app import Application


class Rf04TariffCatalogTests(unittest.TestCase):
    """RF-04: new zone west, new service cargo and update_factor without restart."""

    def setUp(self):
        self.app = Application()

    def test_new_zone_west_and_service_cargo_are_priced(self):
        self.assertEqual(self.app.quotes.quote("west", 2, "cargo"), 720)
        order = self.app.bookings.confirm("west", 2, "cargo")
        self.assertEqual(order["amount"], 720)
        receipt = self.app.receipts.receipt(order["number"])
        self.assertEqual(receipt["service"], "cargo")
        self.assertEqual(receipt["amount"], 720)

    def test_existing_rates_and_factors_are_preserved(self):
        self.assertEqual(self.app.quotes.quote("north", 1, "standard"), 100)
        self.assertEqual(self.app.quotes.quote("north", 1, "express"), 200)
        self.assertEqual(self.app.quotes.quote("south", 1, "standard"), 80)
        self.assertEqual(self.app.quotes.quote("south", 1, "express"), 160)

    def test_cargo_is_not_aliased_with_standard_on_same_route(self):
        self.assertEqual(self.app.quotes.quote("west", 2, "standard"), 240)
        self.assertEqual(self.app.quotes.quote("west", 2, "cargo"), 720)
        self.assertEqual(self.app.quotes.quote("west", 2, "standard"), 240)

    def test_update_factor_applies_to_new_quotes_without_restart(self):
        self.assertEqual(self.app.quotes.quote("west", 2, "cargo"), 720)
        self.app.tariffs.update_factor("cargo", 4)
        self.assertEqual(self.app.quotes.quote("west", 2, "cargo"), 960)
        self.assertEqual(self.app.bookings.confirm("west", 2, "cargo")["amount"], 960)

    def test_update_factor_changes_all_new_quotes_using_service(self):
        self.assertEqual(self.app.quotes.quote("north", 2, "standard"), 200)
        self.assertEqual(self.app.quotes.quote("south", 2, "standard"), 160)
        self.app.tariffs.update_factor("standard", 2)
        self.assertEqual(self.app.quotes.quote("north", 2, "standard"), 400)
        self.assertEqual(self.app.quotes.quote("south", 2, "standard"), 320)
        self.assertEqual(self.app.quotes.quote("north", 2, "express"), 400)

    def test_factor_update_does_not_touch_other_services(self):
        self.assertEqual(self.app.quotes.quote("north", 2, "standard"), 200)
        self.app.tariffs.update_factor("express", 3)
        self.assertEqual(self.app.quotes.quote("north", 2, "standard"), 200)
        self.assertEqual(self.app.quotes.quote("north", 2, "express"), 600)

    def test_confirmed_receipt_is_fixed_when_factor_changes(self):
        old = self.app.bookings.confirm("west", 2, "cargo")
        self.assertEqual(old["amount"], 720)
        self.app.tariffs.update_factor("cargo", 4)
        new = self.app.bookings.confirm("west", 2, "cargo")
        self.assertEqual(new["amount"], 960)
        self.assertEqual(self.app.receipts.receipt(old["number"])["amount"], 720)
        self.assertEqual(self.app.receipts.receipt(new["number"])["amount"], 960)

    def test_cargo_uses_regular_lane_and_express_stays_priority(self):
        cargo = self.app.bookings.confirm("west", 2, "cargo")
        express = self.app.bookings.confirm("north", 1, "express")
        self.assertEqual(self.app.dispatch.lane(self.app.store.get(cargo["number"])), "regular")
        self.assertEqual(self.app.dispatch.lane(self.app.store.get(express["number"])), "priority")

    def test_update_factor_rejects_unknown_service(self):
        with self.assertRaises(ValueError):
            self.app.tariffs.update_factor("overnight", 2)
        self.assertEqual(self.app.quotes.quote("west", 1, "cargo"), 360)

    def test_update_factor_rejects_invalid_values(self):
        for bad in (0, -1, 1.5, True, "3", None):
            with self.subTest(factor=bad):
                with self.assertRaises(ValueError):
                    self.app.tariffs.update_factor("cargo", bad)
        self.assertEqual(self.app.quotes.quote("west", 1, "cargo"), 360)


if __name__ == "__main__":
    unittest.main()
