import unittest

from routeflow.app import Application


class Rf03ReceiptSnapshotTests(unittest.TestCase):
    """RF-03: a confirmed amount is fixed at confirmation and never changes on receipt."""

    def setUp(self):
        self.app = Application()

    def test_receipt_keeps_confirmed_amount_after_rate_update(self):
        order = self.app.bookings.confirm("north", 2, "standard")
        self.app.tariffs.update("north", 120)
        self.assertEqual(self.app.receipts.receipt(order["number"])["amount"], 200)

    def test_receipt_keeps_confirmed_amount_after_explicit_refresh(self):
        order = self.app.bookings.confirm("north", 2, "standard")
        self.app.tariffs.update("north", 120)
        self.app.quotes.refresh()
        self.assertEqual(self.app.receipts.receipt(order["number"])["amount"], 200)

    def test_new_confirmation_uses_new_rate_while_old_receipt_stays_fixed(self):
        old = self.app.bookings.confirm("north", 2, "standard")
        self.app.tariffs.update("north", 120)
        new = self.app.bookings.confirm("north", 2, "standard")
        self.assertEqual(new["amount"], 240)
        self.assertEqual(self.app.receipts.receipt(old["number"])["amount"], 200)
        self.assertEqual(self.app.receipts.receipt(new["number"])["amount"], 240)

    def test_receipt_survives_multiple_tariff_changes(self):
        order = self.app.bookings.confirm("south", 3, "express")
        self.app.tariffs.update("south", 95)
        self.app.tariffs.update("south", 150)
        self.assertEqual(self.app.receipts.receipt(order["number"])["amount"], 480)

    def test_receipts_match_confirmed_amounts_for_different_services(self):
        standard = self.app.bookings.confirm("north", 2, "standard")
        express = self.app.bookings.confirm("north", 2, "express")
        self.assertEqual(self.app.receipts.receipt(standard["number"])["amount"], standard["amount"])
        self.assertEqual(self.app.receipts.receipt(express["number"])["amount"], express["amount"])
        self.assertEqual(self.app.receipts.receipt(express["number"])["service"], "express")


if __name__ == "__main__":
    unittest.main()
