import unittest
from dish import Drink, Meal
from order import Order


class TestOrder(unittest.TestCase):
    def setUp(self):
        # Runs before EVERY test, so each test starts with a fresh order
        self.order = Order("Mia", 12)

    def test_total_price(self):
        self.order.add_dish(Meal("Burger", 7.5, 1))
        self.order.add_dish(Drink("Lemonade", 2.5, "large"))
        self.assertEqual(self.order.total_price(), 12.75)

    def test_total_prep(self):
        self.order.add_dish(Meal("Burger", 7.5, 1))
        self.order.add_dish(Drink("Lemonade", 2.5, "large"))
        self.assertEqual(self.order.total_prep(), 9)

    def test_wait_lowers_patience(self):
        self.order.wait(5)
        self.assertEqual(self.order.patience, 7)
        self.assertEqual(self.order.status, "waiting")

    def test_patience_reaches_zero(self):
        self.order.wait(12)
        self.assertEqual(self.order.patience, 0)
        self.assertEqual(self.order.status, "left")

    def test_mark_served(self):
        self.order.mark_served()
        self.assertEqual(self.order.status, "served")

    def test_cancel(self):
        self.order.cancel()
        self.assertEqual(self.order.status, "cancelled")

    def test_round_trip(self):
        self.order.add_dish(Meal("Burger", 7.5, 1))
        self.order.add_dish(Drink("Lemonade", 2.5, "large"))
        restored = Order.from_dict(self.order.to_dict())
        self.assertEqual(restored.customer, self.order.customer)
        self.assertEqual(restored.patience, self.order.patience)
        self.assertEqual(restored.status, self.order.status)
        self.assertEqual(restored.total_price(), self.order.total_price())

    def test_empty_customer_is_rejected(self):
        with self.assertRaises(ValueError):
            Order("", 12)

    def test_patience_out_of_range_is_rejected(self):
        for patience in (4, 61):
            with self.subTest(patience=patience):
                with self.assertRaises(ValueError):
                    Order("Mia", patience)

    def test_fifth_dish_is_rejected(self):
        for index in range(5):
            dish = Meal(f"Meal {index + 1}", 1, 1)
            if index == 4:
                with self.assertRaises(ValueError):
                    self.order.add_dish(dish)
            else:
                self.order.add_dish(dish)

    def test_cannot_serve_customer_who_left(self):
        self.order.wait(12)
        with self.assertRaises(ValueError):
            self.order.mark_served()

    def test_cannot_cancel_served_order(self):
        self.order.mark_served()
        with self.assertRaises(ValueError):
            self.order.cancel()

    def test_bad_saved_data_is_rejected(self):
        saved = self.order.to_dict()
        missing_key = saved.copy()
        missing_key.pop("customer")
        with self.assertRaises(ValueError):
            Order.from_dict(missing_key)

        invalid_status = saved.copy()
        invalid_status["status"] = "lost"
        with self.assertRaises(ValueError):
            Order.from_dict(invalid_status)


if __name__ == "__main__":
    unittest.main()