import unittest

from backend.core.orders.order_registry import OrderRegistry


class OrderRegistryTests(unittest.TestCase):
    def test_compute_uses_the_configured_vat_rate(self):
        totals = OrderRegistry.compute(
            [{"quantity": 2, "price": 10}],
            vat_rate=5.5,
        )

        self.assertEqual(totals["total_ht"], 20.0)
        self.assertEqual(totals["total_vat"], 1.1)
        self.assertEqual(totals["total_ttc"], 21.1)
        self.assertEqual(totals["vat_rate"], 5.5)


if __name__ == "__main__":
    unittest.main()
