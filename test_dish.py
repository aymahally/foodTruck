# File: test_dish.py
# Owner: 马仁杰
# Purpose: Unit tests for dish.py (normal and rejection cases)

import unittest
from dish import Drink, Snack, Meal, dish_from_dict


class TestDrink(unittest.TestCase):
    def test_large_price(self):
        self.assertEqual(Drink("Lemonade", 2.5, "large").price(), 3.75)

    def test_small_price(self):
        self.assertEqual(Drink("Lemonade", 2.5, "small").price(), 2.5)                                                              

    def test_bad_size(self):
        with self.assertRaises(ValueError):
            Drink("Lemonade", 2.5, "medium")

    def test_empty_name(self):
        with self.assertRaises(ValueError):
            Drink("", 2.5, "small")


class TestSnack(unittest.TestCase):
    def test_price_and_prep_time(self):
        snack = Snack("Spring Roll", 1.5, 3)
        self.assertEqual(snack.price(), 4.5)
        self.assertEqual(snack.prep_minutes(), 5)

    def test_seven_pieces(self):
        with self.assertRaises(ValueError):
            Snack("Spring Roll", 1.5, 7)


class TestMeal(unittest.TestCase):
    def test_price_and_prep_time(self):
        meal = Meal("Burger", 7.5, 2)
        self.assertEqual(meal.price(), 10.5)
        self.assertEqual(meal.prep_minutes(), 10)

    def test_four_extras(self):
        with self.assertRaises(ValueError):
            Meal("Burger", 7.5, 4)


class TestDishSerialization(unittest.TestCase):
    def test_round_trip(self):
        dishes = [
            Drink("Lemonade", 2.5, "small"),
            Snack("Spring Roll", 1.5, 3),
            Meal("Burger", 7.5, 2),
        ]
        for dish in dishes:
            with self.subTest(dish=dish):
                restored = dish_from_dict(dish.to_dict())
                self.assertEqual(restored.describe(), dish.describe())

    def test_unknown_kind(self):
        with self.assertRaises(ValueError):
            dish_from_dict({"kind": "pizza", "name": "X", "base_price": 5, "option": 1})

if __name__ == "__main__":
    unittest.main()
