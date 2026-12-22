# File: test_ui.py
# Owner: 明浩
# Purpose: Unit tests for ui.py (normal and rejection cases)

import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from truck import Truck
from ui import ConsoleUI


def run_game(inputs):
    """Run the UI with scripted input and return everything it printed.

    The input list must end with "0" (Quit), or the UI runs out of answers.
    """
    output = io.StringIO()
    with patch("builtins.input", side_effect=inputs), redirect_stdout(output):
        ConsoleUI(Truck("Test")).run()
    return output.getvalue()


# Menu number 5 is the Burger. Its extras prompt accepts 0 to 3.
TAKE_MIA = ["1", "Mia", "12", "1", "5", "1"]   # 9.00, 8 minutes


class TestConsoleUI(unittest.TestCase):
    """Normal cases."""

    def test_quit(self):
        self.assertIn("Thanks for playing!", run_game(["0"]))

    def test_take_and_serve_an_order(self):
        text = run_game(TAKE_MIA + ["2", "0"])
        self.assertIn("Order taken for Mia.", text)
        self.assertIn("Served Mia for 9.00.", text)

    def test_blank_name_is_asked_again(self):
        text = run_game(["1", "", "Mia", "12", "1", "5", "0", "0"])
        self.assertIn("The name cannot be empty.", text)
        self.assertIn("Order taken for Mia.", text)

    def test_customer_who_leaves_is_announced(self):
        ben = ["1", "Ben", "5", "1", "5", "0"]     # patience 5, prep 6
        text = run_game(TAKE_MIA + ben + ["2", "0"])
        self.assertIn("Ben left: patience ran out.", text)

    def test_report(self):
        text = run_game(TAKE_MIA + ["2", "7", "0"])
        self.assertIn("Served: 1", text)

    def test_save_and_load(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "save.json")
            with patch("ui.SAVE_FILE", path):
                text = run_game(TAKE_MIA + ["5", "6", "0"])
        self.assertIn("Game saved.", text)
        self.assertIn("Game loaded.", text)


class TestConsoleUIRejections(unittest.TestCase):
    """Rejection cases."""

    def test_unknown_menu_choice(self):
        self.assertIn("Please choose a number from the menu.", run_game(["9", "0"]))

    def test_serve_with_empty_queue(self):
        self.assertIn("Sorry: No waiting orders", run_game(["2", "0"]))

    def test_bad_dish_option_is_asked_again(self):
        text = run_game(["1", "Mia", "12", "1", "5", "9", "1", "0"])
        self.assertIn("Please type one of the listed options.", text)
        self.assertIn("Order taken for Mia.", text)

    def test_load_with_no_save_file(self):
        with tempfile.TemporaryDirectory() as folder:
            with patch("ui.SAVE_FILE", os.path.join(folder, "missing.json")):
                text = run_game(["6", "0"])
        self.assertIn("File problem", text)


if __name__ == "__main__":
    unittest.main()
