# File: test_order.py
# Owner: [name]
# Purpose: Unit tests for order.py (normal and rejection cases)

import unittest

from dish import Drink, Meal
from order import Order, MAX_DISHES, MAX_PATIENCE


def burger():
    """A burger with 1 extra: price 9.00, prep 8 minutes."""
    return Meal("Burger", 7.5, 1)


def large_lemonade():
    """A large lemonade: price 3.75, prep 1 minute."""
    return Drink("Lemonade", 2.5, "large")


class TestOrder(unittest.TestCase):
    """Normal cases for Order."""

    def setUp(self):
        """Give every test a fresh order."""
        self.order = Order("Mia", 12)

    def test_new_order(self):
        self.assertEqual(self.order.customer, "Mia")
        self.assertEqual(self.order.patience, 12)
        self.assertEqual(self.order.status, "waiting")
        self.assertEqual(self.order.dishes, [])

    def test_totals_for_mixed_dishes(self):
        self.order.add_dish(burger())
        self.order.add_dish(large_lemonade())
        self.assertEqual(self.order.total_price(), 12.75)
        self.assertEqual(self.order.total_prep(), 9)

    def test_empty_order_totals_are_zero(self):
        self.assertEqual(self.order.total_price(), 0)
        self.assertEqual(self.order.total_prep(), 0)

    def test_dishes_returns_a_copy(self):
        self.order.dishes.append("junk")
        self.assertEqual(len(self.order.dishes), 0)

    def test_wait_lowers_patience(self):
        self.order.wait(5)
        self.assertEqual(self.order.patience, 7)
        self.assertEqual(self.order.status, "waiting")

    def test_patience_zero_means_left(self):
        self.order.wait(20)
        self.assertEqual(self.order.patience, 0)
        self.assertEqual(self.order.status, "left")

    def test_wait_ignores_finished_order(self):
        self.order.mark_served()
        self.order.wait(5)
        self.assertEqual(self.order.patience, 12)

    def test_mark_served(self):
        self.order.mark_served()
        self.assertEqual(self.order.status, "served")

    def test_cancel(self):
        self.order.cancel()
        self.assertEqual(self.order.status, "cancelled")

    def test_round_trip(self):
        self.order.add_dish(burger())
        self.order.add_dish(large_lemonade())
        self.order.wait(5)
        copy = Order.from_dict(self.order.to_dict())
        self.assertEqual(copy.customer, "Mia")
        self.assertEqual(copy.patience, 7)
        self.assertEqual(copy.status, "waiting")
        self.assertEqual(copy.total_price(), 12.75)

    def test_round_trip_of_customer_who_left(self):
        self.order.wait(12)
        copy = Order.from_dict(self.order.to_dict())
        self.assertEqual(copy.patience, 0)
        self.assertEqual(copy.status, "left")


class TestOrderRejections(unittest.TestCase):
    """Rejection cases for Order."""

    def setUp(self):
        self.order = Order("Mia", 12)

    def test_empty_customer(self):
        for name in ("", "   "):
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    Order(name, 12)

    def test_bad_patience(self):
        for patience in (4, 61, 12.5, "12"):
            with self.subTest(patience=patience):
                with self.assertRaises(ValueError):
                    Order("Mia", patience)

    def test_too_many_dishes(self):
        for _ in range(MAX_DISHES):
            self.order.add_dish(burger())
        with self.assertRaises(ValueError):
            self.order.add_dish(burger())

    def test_add_dish_to_served_order(self):
        self.order.mark_served()
        with self.assertRaises(ValueError):
            self.order.add_dish(burger())

    def test_serve_customer_who_left(self):
        self.order.wait(12)
        with self.assertRaises(ValueError):
            self.order.mark_served()

    def test_cancel_served_order(self):
        self.order.mark_served()
        with self.assertRaises(ValueError):
            self.order.cancel()

    def test_negative_wait(self):
        with self.assertRaises(ValueError):
            self.order.wait(-1)

    def test_from_dict_missing_key(self):
        with self.assertRaises(ValueError):
            Order.from_dict({"customer": "Mia"})

    def test_from_dict_bad_status(self):
        data = {"customer": "Mia", "patience": 7, "status": "lost", "dishes": []}
        with self.assertRaises(ValueError):
            Order.from_dict(data)

    def test_from_dict_bad_patience(self):
        for patience in (-1, MAX_PATIENCE + 1, True):
            with self.subTest(patience=patience):
                data = {"customer": "Mia", "patience": patience, "status": "waiting", "dishes": []}
                with self.assertRaises(ValueError):
                    Order.from_dict(data)

    def test_from_dict_unknown_dish(self):
        dish = {"kind": "pizza", "name": "X", "base_price": 5, "option": 1}
        data = {"customer": "Mia", "patience": 7, "status": "waiting", "dishes": [dish]}
        with self.assertRaises(ValueError):
            Order.from_dict(data)


if __name__ == "__main__":
    unittest.main()
