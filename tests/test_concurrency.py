import threading
import unittest

from routeflow.app import Application


class ConcurrentConfirmationTests(unittest.TestCase):
    """Express priority lane must not corrupt shared quote cache or booking store."""

    def test_concurrent_confirmations_keep_unique_numbers_and_correct_amounts(self):
        app = Application()
        workers = 8
        per_worker = 50
        barrier = threading.Barrier(workers)
        results = []
        errors = []
        results_lock = threading.Lock()

        def worker(service):
            try:
                barrier.wait(timeout=5)
                for _ in range(per_worker):
                    order = app.bookings.confirm("north", 2, service)
                    with results_lock:
                        results.append((service, order))
            except Exception as exc:  # pragma: no cover - failure path
                with results_lock:
                    errors.append(exc)

        threads = [
            threading.Thread(target=worker, args=("express" if index % 2 else "standard",))
            for index in range(workers)
        ]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(timeout=10)

        self.assertEqual(errors, [])
        total = workers * per_worker
        self.assertEqual(len(results), total)
        numbers = sorted(order["number"] for _, order in results)
        self.assertEqual(numbers, list(range(1, total + 1)))
        for service, order in results:
            expected = 400 if service == "express" else 200
            self.assertEqual(order["amount"], expected)
            receipt = app.receipts.receipt(order["number"])
            self.assertEqual(receipt["service"], service)
            self.assertEqual(receipt["amount"], expected)


if __name__ == "__main__":
    unittest.main()
