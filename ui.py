# File: ui.py
# Owner: 明浩
# Purpose: ConsoleUI class - menus, reading input, printing messages

from dish import Drink, Snack, Meal, MIN_PIECES, MAX_PIECES, MIN_EXTRAS, MAX_EXTRAS
from order import Order, MAX_DISHES, MIN_PATIENCE, MAX_PATIENCE
from truck import TruckError

SAVE_FILE = "savegame.json"

# The allowed options for each kind of dish, built from the limits in dish.py
SIZES = ["small", "large"]
PIECES = list(range(MIN_PIECES, MAX_PIECES + 1))
EXTRAS = list(range(MIN_EXTRAS, MAX_EXTRAS + 1))

# What the truck sells: (dish class, name, base price, option label, allowed options).
# To sell a new dish, add one line here. No other code has to change.
MENU = [
    (Drink, "Lemonade", 2.50, "Size", SIZES),
    (Drink, "Iced Coffee", 3.00, "Size", SIZES),
    (Snack, "Spring Roll", 1.50, "Pieces", PIECES),
    (Snack, "Chicken Wings", 1.80, "Pieces", PIECES),
    (Meal, "Burger", 7.50, "Extras", EXTRAS),
    (Meal, "Taco Plate", 8.00, "Extras", EXTRAS),
]


class ConsoleUI:
    """Text interface for the game.

    It only reads input and prints messages. All game rules stay in
    Truck, Order and the Dish classes.
    """

    def __init__(self, truck):
        """Remember the truck that this interface controls."""
        self._truck = truck

    def run(self):
        """Show the main menu repeatedly until the player quits or the shift ends."""
        actions = {
            "1": self._take_order,
            "2": self._serve_next,
            "3": self._cancel_order,
            "4": self._show_queue,
            "5": self._save,
            "6": self._load,
            "7": self._show_report,
        }
        print("Welcome to Food Truck Rush!")

        while True:
            self._show_stats()
            print("1. Take order   2. Serve next   3. Cancel order")
            print("4. View queue   5. Save         6. Load")
            print("7. Report       0. Quit")
            choice = input("Choose: ").strip()

            if choice == "0":
                print("Thanks for playing!")
                break
            if choice not in actions:
                print("Please choose a number from the menu.")
                continue

            try:
                actions[choice]()
            except (TruckError, ValueError) as error:
                # A broken rule or bad data: explain it and keep playing
                print(f"Sorry: {error}")
            except OSError as error:
                # The save file is missing or cannot be opened
                print(f"File problem: {error}")

            # No time left means the shift is over: show the result and stop
            if self._truck.minutes_left() <= 0:
                print("The shift is over!")
                self._show_report()
                break

    # ---------- Input helpers ----------
    def _ask_number(self, prompt, low, high):
        """Ask until the player types a whole number from low to high."""
        while True:
            try:
                number = int(input(f"{prompt} ({low}-{high}): "))
            except ValueError:
                print("Please type a whole number.")
                continue
            if low <= number <= high:
                return number
            print("That number is out of range.")

    def _ask_name(self):
        """Ask until the player types a name that is not empty."""
        while True:
            name = input("Customer name: ").strip()
            if name:
                return name
            print("The name cannot be empty.")

    # ---------- Display ----------
    def _show_stats(self):
        """Print the time left, cash and rating."""
        print(f"\nTime left: {self._truck.minutes_left()} min | "
              f"Cash: {self._truck.cash():.2f} | "
              f"Rating: {self._truck.rating()}%")

    def _show_queue(self):
        """Print every waiting order in the order it will be served."""
        queue = self._truck.queue()
        if not queue:
            print("The queue is empty.")
            return

        for number, order in enumerate(queue, start=1):
            print(f"{number}. {order.customer} | patience {order.patience} min | "
                  f"total {order.total_price():.2f} | prep {order.total_prep()} min")
            for dish in order.dishes:
                print(f"     {dish.describe()}")

    def _show_report(self):
        """Print the shift report from the truck's totals."""
        report = self._truck.report()
        print("--- Shift report ---")
        print(f"Cash: {report['cash']:.2f} | Minutes left: {report['minutes_left']}")
        print(f"Served: {report['served']} | Left: {report['left']} | "
              f"Cancelled: {report['cancelled']} | Waiting: {report['waiting']}")
        print(f"Rating: {report['rating']}%")

    # ---------- Actions ----------
    def _choose_dish(self):
        """Ask which dish the customer wants, then its option, and build it."""
        for number, (_, name, price, _, _) in enumerate(MENU, start=1):
            print(f"{number}. {name} (base {price:.2f})")
        dish_class, name, price, label, choices = MENU[self._ask_number("Dish", 1, len(MENU)) - 1]

        # The menu entry says which options are allowed, so this code never needs
        # to know whether the dish is a drink, a snack or a meal
        options = ", ".join(str(choice) for choice in choices)
        while True:
            answer = input(f"{label} ({options}): ").strip().lower()
            for choice in choices:
                if str(choice) == answer:
                    return dish_class(name, price, choice)
            print("Please type one of the listed options.")

    def _take_order(self):
        """Build a new order and send it to the truck."""
        customer = self._ask_name()
        patience = self._ask_number("Patience in minutes", MIN_PATIENCE, MAX_PATIENCE)
        order = Order(customer, patience)

        count = self._ask_number("How many dishes", 1, MAX_DISHES)
        for _ in range(count):
            order.add_dish(self._choose_dish())

        self._truck.take_order(order)
        print(f"Order taken for {order.customer}.")

    def _serve_next(self):
        """Serve the first waiting order and say who ran out of patience."""
        waiting = self._truck.queue()          # who was waiting BEFORE serving
        order = self._truck.serve_next()
        print(f"Served {order.customer} for {order.total_price():.2f}.")

        # Customers whose patience reached 0 while this order was prepared
        for other in waiting:
            if other.status == "left":
                print(f"{other.customer} left: patience ran out.")

    def _cancel_order(self):
        """Cancel a waiting order chosen by its queue number."""
        self._show_queue()
        size = len(self._truck.queue())
        if size == 0:
            return
        order = self._truck.cancel_order(self._ask_number("Cancel which", 1, size))
        print(f"Cancelled the order for {order.customer}.")

    def _save(self):
        """Save the game to SAVE_FILE."""
        self._truck.save(SAVE_FILE)
        print("Game saved.")

    def _load(self):
        """Load the game from SAVE_FILE."""
        self._truck.restore(self._truck.load(SAVE_FILE))
        print("Game loaded.")
