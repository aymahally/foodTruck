# File: truck.py
# Owner: 苏海玛
# Purpose: Truck manager class and TruckError - game rules, serving, cancelling, report, save and load

import json
from order import Order

# ---------- Constants ----------
SHIFT_MINUTES = 120   # length of one shift, in minutes
MAX_QUEUE = 4         # most orders that may be waiting at the same time


class TruckError(Exception):
    """Raised when a truck game rule is broken (queue full, no time left, ...).

    ValueError is for bad DATA; TruckError is for a broken GAME RULE.
    """


class Truck:
    """The manager: keeps every order of the day and enforces the game rules.

    The only stored list is _orders (all orders of the day, whatever their
    status). The queue, the cash and the minutes left are WORKED OUT from this
    list each time they are asked for, so they can never get out of step.
    """

    def __init__(self, name):
        # Validate first, store afterwards
        if not isinstance(name, str) or name.strip() == "":
            raise ValueError("Truck name cannot be empty")

        self._name = name
        self._orders = []

    # ---------- Questions about the day (they never change anything) ----------
    def queue(self):
        """Return waiting orders in their original arrival order."""
        return [order for order in self._orders if order.status == "waiting"]

    def cash(self):
        """Return the total price of all served orders, rounded to 2 decimals."""
        total = sum(order.total_price() for order in self._orders if order.status == "served")
        return round(total, 2)

    def minutes_left(self):
        """Return the remaining shift time after served prep time."""
        # Only served orders use up time; cancelled and left orders were never prepared
        prep_used = sum(order.total_prep() for order in self._orders if order.status == "served")
        return SHIFT_MINUTES - prep_used

    def rating(self):
        """Return the whole-number percentage of served finished orders."""
        served = sum(order.status == "served" for order in self._orders)
        # Customers who walked away count against us. Cancelled orders do not,
        # because cancelling was the player's own choice.
        left = sum(order.status == "left" for order in self._orders)
        finished = served + left
        if finished == 0:
            return 0   # nothing finished yet, so avoid dividing by zero
        return round(served * 100 / finished)

    # ---------- Actions ----------
    def take_order(self, order):
        """Add an eligible waiting order to the truck."""
        # Every rule is checked BEFORE the order is added, so a rejected order
        # changes nothing
        if len(order.dishes) == 0:
            raise TruckError("The order has no dishes")
        if order.status != "waiting":
            raise TruckError("The order is not waiting")
        if self.minutes_left() <= 0:
            raise TruckError("The shift is over")
        if len(self.queue()) >= MAX_QUEUE:
            raise TruckError("The queue is full")
        if order.total_prep() > self.minutes_left():
            raise TruckError("Not enough time left to serve this order")
        if order in self._orders:
            raise TruckError("This order was already taken")
        
        queued = sum(o.total_prep() for o in self.queue())
        if queued + order.total_prep() > self.minutes_left():
            raise TruckError("Not enough time left to serve this order")

        self._orders.append(order)

    def serve_next(self):
        """Serve the first waiting order and advance the patience of others."""
        waiting = self.queue()
        if len(waiting) == 0:
            raise TruckError("No waiting orders")

        order = waiting[0]   # first come, first served
        prep = order.total_prep()
        if prep > self.minutes_left():
            raise TruckError("Not enough time left to serve this order")

        order.mark_served()
        # The served order is no longer waiting, so self.queue() now contains only
        # the other customers. Each of them waits while this order is prepared.
        # Order.wait() makes a customer leave when patience reaches 0, so the
        # Truck does not need its own "customer leaves" code.
        for other in self.queue():
            other.wait(prep)

        return order

    def cancel_order(self, number):
        """Cancel the waiting order at the player-facing queue position."""
        # bool is excluded because Python counts True as the number 1
        if not isinstance(number, int) or isinstance(number, bool):
            raise TruckError("Invalid queue number")

        waiting = self.queue()
        # The player counts from 1 (the first waiting order is number 1)
        if number < 1 or number > len(waiting):
            raise TruckError("Invalid queue number")

        order = waiting[number - 1]   # lists count from 0, so subtract 1
        order.cancel()
        return order

    def report(self):
        """Return the day's counts and totals in one dictionary."""
        counts = {"served": 0, "left": 0, "cancelled": 0, "waiting": 0}
        for order in self._orders:
            counts[order.status] += 1
        return {
            **counts,
            "cash": self.cash(),
            "minutes_left": self.minutes_left(),
            "rating": self.rating(),
        }


    # ---------- Saving and loading ----------
    # Three separate steps: save() writes, load() reads and returns a list,
    # restore() checks that list and swaps it in. load() never changes the truck.
    def save(self, filename):
        """Save the truck name and every order to a JSON file."""
        data = {
            "version": 1,                 # lets us reject files from other formats later
            "truck": self._name,
            "orders": [order.to_dict() for order in self._orders],
        }
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        return True

    def load(self, filename):
        """Read and validate saved orders without changing this truck."""
        try:
            with open(filename, "r", encoding="utf-8") as f:
                data = json.load(f)

            version = data["version"]
            saved_orders = data["orders"]

            if version != 1:
                raise ValueError("Unsupported save version")
            if not isinstance(saved_orders, list):
                raise ValueError("Saved orders must be a list")

            # Each order rebuilds itself and its dishes (it raises ValueError if
            # its data is bad). We only RETURN the list; the caller decides what to do.
            return [Order.from_dict(saved) for saved in saved_orders]
        except (json.JSONDecodeError, KeyError, TypeError) as exc:
            # Invalid JSON, a missing key or a wrong type: the file is damaged.
            # A missing file raises FileNotFoundError and is passed through.
            raise ValueError("Invalid save data") from exc

    def restore(self, orders):
        """Replace the truck's orders after validating the restored list."""
        # All or nothing: check everything first, change self._orders only at the end
        if not isinstance(orders, list) or not all(isinstance(order, Order) for order in orders):
            raise TruckError("Invalid orders")

        waiting_count = sum(order.status == "waiting" for order in orders)
        if waiting_count > MAX_QUEUE:
            raise TruckError("The queue is full")

        served_prep = sum(order.total_prep() for order in orders if order.status == "served")
        if served_prep > SHIFT_MINUTES:
            raise TruckError("Not enough time left to serve this order")

        self._orders = list(orders)   # store a copy, not the caller's list


# ---------- Quick manual check (run this file directly) ----------
# This only runs when you run truck.py itself, not when another file imports it.
if __name__ == "__main__":
    from dish import Meal, Drink   # only the test needs these

    t = Truck("Rush Wagon")
    a = Order("Mia", 12); a.add_dish(Meal("Burger", 7.5, 1)); a.mark_served()
    b = Order("Ben", 10); b.add_dish(Drink("Lemonade", 2.5, "small"))
    t._orders.append(a)   # test only: real code must use take_order()
    t._orders.append(b)
    print(len(t.queue()), t.cash(), t.minutes_left(), t.rating())   # 1 9.0 112 100