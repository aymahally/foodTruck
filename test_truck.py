# File: test_truck.py
# Owner: 苏海玛
# Purpose: Unit tests for truck.py (normal and rejection cases)

import os
import tempfile
import unittest

from dish import Meal
from order import Order
from truck import Truck, TruckError, MAX_QUEUE, SHIFT_MINUTES


def make_order(name="Mia", patience=30, dishes=1):
    """Build an order of plain burgers (price 7.50, prep 6 minutes each)."""
    order = Order(name, patience)
    for _ in range(dishes):
        order.add_dish(Meal("Burger", 7.5, 0))
    return order


class TestTruck(unittest.TestCase):
    """Tests for the Truck manager class."""

    def setUp(self):
        """Give every test a fresh truck."""
        self.truck = Truck("Test Truck")

    def test_new_truck(self):
        """A new truck has no orders, no cash and a full shift."""
        self.assertEqual(self.truck.queue(), [])
        self.assertEqual(self.truck.cash(), 0)
        self.assertEqual(self.truck.minutes_left(), SHIFT_MINUTES)
        self.assertEqual(self.truck.rating(), 0)

    def test_empty_name_is_rejected(self):
        """A truck must have a name."""
        with self.assertRaises(ValueError):
            Truck("  ")

    def test_empty_order_is_rejected(self):
        """An order with no dishes cannot be taken."""
        with self.assertRaises(TruckError):
            self.truck.take_order(Order("Mia", 30))

    def test_full_queue_is_rejected(self):
        """Only MAX_QUEUE orders can wait at once."""
        for number in range(MAX_QUEUE):
            self.truck.take_order(make_order(f"Customer {number}"))
        with self.assertRaises(TruckError):
            self.truck.take_order(make_order("Extra"))

    def test_same_order_twice_is_rejected(self):
        """The same order cannot be taken twice."""
        order = make_order()
        self.truck.take_order(order)
        with self.assertRaises(TruckError):
            self.truck.take_order(order)

    def test_serve_next(self):
        """Serving updates cash, time, rating and other customers' patience."""
        first = make_order("Mia")
        second = make_order("Ben", patience=10)
        self.truck.take_order(first)
        self.truck.take_order(second)

        self.assertIs(self.truck.serve_next(), first)
        self.assertEqual(self.truck.cash(), 7.5)
        self.assertEqual(self.truck.minutes_left(), SHIFT_MINUTES - 6)
        self.assertEqual(second.patience, 4)
        self.assertEqual(self.truck.rating(), 100)

    def test_impatient_customer_leaves(self):
        """A customer whose patience runs out leaves and lowers the rating."""
        self.truck.take_order(make_order("Mia"))
        second = make_order("Ben", patience=5)
        self.truck.take_order(second)

        self.truck.serve_next()
        self.assertEqual(second.status, "left")
        self.assertEqual(self.truck.rating(), 50)

    def test_serve_empty_queue(self):
        """Serving with nobody waiting is an error."""
        with self.assertRaises(TruckError):
            self.truck.serve_next()

    def test_cancel_order(self):
        """Queue numbers start at 1."""
        order = make_order()
        self.truck.take_order(order)
        self.truck.cancel_order(1)
        self.assertEqual(order.status, "cancelled")
        self.assertEqual(self.truck.queue(), [])

    def test_bad_queue_number(self):
        """Numbers outside the queue are rejected."""
        self.truck.take_order(make_order())
        for number in (0, 2, True, "1"):
            with self.subTest(number=number):
                with self.assertRaises(TruckError):
                    self.truck.cancel_order(number)

    def test_save_and_load(self):
        """A saved game can be loaded into another truck."""
        self.truck.take_order(make_order())
        self.truck.serve_next()

        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "save.json")
            self.truck.save(path)
            other = Truck("Other")
            other.restore(other.load(path))

        self.assertEqual(other.cash(), 7.5)
        self.assertEqual(other.minutes_left(), SHIFT_MINUTES - 6)

    def test_damaged_save_is_rejected(self):
        """A file that is not valid JSON raises ValueError."""
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "bad.json")
            with open(path, "w", encoding="utf-8") as f:
                f.write("not json")
            with self.assertRaises(ValueError):
                self.truck.load(path)


if __name__ == "__main__":
    unittest.main()
