# File: order.py
# Owner: 苏芮
# Purpose: Order class - one customer's order with dishes, patience and status

from dish import Meal, dish_from_dict

# ---------- Constants ----------
MAX_DISHES = 4        # an order can hold at most this many dishes
MIN_PATIENCE = 5      # a NEW order must start with at least this much patience (minutes)
MAX_PATIENCE = 60     # ... and at most this much
# The four states an order can be in. Only a "waiting" order can still change.
VALID_STATUSES = ("waiting", "served", "left", "cancelled")


class Order:
    """One customer's order.

    It holds up to MAX_DISHES dishes, adds up their price and preparation
    time, and tracks the customer's patience (in minutes) and status.
    Status flow: "waiting" -> "served", "left" (patience ran out) or "cancelled".
    """

    def __init__(self, customer, patience):
        # Validate first, store afterwards, so a bad order is never half-built
        if not isinstance(customer, str) or customer.strip() == "":
            raise ValueError("Customer name cannot be empty")

        if not isinstance(patience, int):
            raise ValueError("Patience must be an integer")

        if patience < MIN_PATIENCE or patience > MAX_PATIENCE:
            raise ValueError(f"Patience must be between {MIN_PATIENCE} and {MAX_PATIENCE}")

        # Private attributes: other classes read them through the properties below
        self._customer = customer
        self._patience = patience
        self._dishes = []
        self._status = "waiting"

    # ---------- Read-only properties (no setters, so outside code cannot change them) ----------
    @property
    def customer(self):
        return self._customer

    @property
    def patience(self):
        # Minutes the customer is still willing to wait
        return self._patience

    @property
    def status(self):
        return self._status

    @property
    def dishes(self):
        # Return a COPY of the list. If we returned the real list, outside code
        # could add a fifth dish and skip the MAX_DISHES limit.
        return self._dishes.copy()

    # ---------- Dishes and totals ----------
    def add_dish(self, dish):
        """Add a dish. Rejected if the order is full or no longer waiting."""
        if len(self._dishes) >= MAX_DISHES:
            raise ValueError(f"An order cannot have more than {MAX_DISHES} dishes")

        self._require_waiting("add a dish")
        self._dishes.append(dish)

    def total_price(self):
        # Polymorphism: we only call dish.price(). Each dish type (Drink, Snack,
        # Meal) works out its own price, so we never check which type it is.
        return round(sum(dish.price() for dish in self._dishes), 2)

    def total_prep(self):
        # Same idea: each dish reports its own preparation minutes
        return sum(dish.prep_minutes() for dish in self._dishes)

    # ---------- Status changes ----------
    def _require_waiting(self, action):
        # Helper used by add_dish(), mark_served() and cancel().
        # The rule "must be waiting" is written once here, not three times.
        if self._status != "waiting":
            raise ValueError(f"Cannot {action} unless the order is waiting")

    def wait(self, minutes):
        """The customer waits for `minutes`. At 0 patience they leave."""
        # Served, cancelled or already-left orders are finished: ignore them
        if self._status != "waiting":
            return
        if minutes < 0:
            raise ValueError("Minutes cannot be negative")

        # max(0, ...) stops patience going below zero
        self._patience = max(0, self._patience - minutes)
        if self._patience == 0:
            self._status = "left"

    def mark_served(self):
        # Only a waiting order can be served (a customer who left cannot be)
        self._require_waiting("mark the order as served")
        self._status = "served"

    def cancel(self):
        # Only a waiting order can be cancelled
        self._require_waiting("cancel the order")
        self._status = "cancelled"

    # ---------- Saving and loading ----------
    def to_dict(self):
        """Turn the order into a dictionary so it can be saved to a JSON file."""
        return {
            "customer": self._customer,
            "patience": self._patience,   # the CURRENT patience, not the starting one
            "status": self._status,
            # Each dish saves itself with its own to_dict()
            "dishes": [dish.to_dict() for dish in self._dishes],
        }

    @classmethod
    def from_dict(cls, data):
        """Rebuild an Order from a dictionary made by to_dict().

        @classmethod means we call it on the class: Order.from_dict(data).
        `cls` stands for the Order class, so cls(...) creates a new Order.
        Raises ValueError if the data is missing a key or has invalid values.
        """
        try:
            # A saved patience can be below MIN_PATIENCE (even 0 if the customer
            # left), and the constructor would reject that. So we start with a
            # patience that is always valid and set the real one at the end.
            order = cls(data["customer"], MAX_PATIENCE)

            # Add the dishes while the status is still "waiting", because
            # add_dish() refuses dishes for orders that are not waiting.
            # dish_from_dict() rebuilds the right Drink, Snack or Meal.
            for dish_data in data["dishes"]:
                order.add_dish(dish_from_dict(dish_data))

            # Check the saved values before using them
            # (bool is excluded because Python counts True as the number 1)
            patience = data["patience"]
            if (not isinstance(patience, int) or isinstance(patience, bool)
                    or patience < 0 or patience > MAX_PATIENCE):
                raise ValueError(f"Patience must be an integer from 0 to {MAX_PATIENCE}")

            status = data["status"]
            if status not in VALID_STATUSES:
                raise ValueError("Invalid order status")

            # Setting private attributes is fine here: we are inside the Order class
            order._patience = patience
            order._status = status
            return order
        except (KeyError, TypeError):
            # A missing key or a wrong type means the data is damaged
            raise ValueError("Invalid order data")


# ---------- Quick manual check (run this file directly) ----------
# This only runs when you run order.py itself, not when another file imports it.
if __name__ == "__main__":
    o = Order("Mia", 12)
    o.add_dish(Meal("Burger", 7.5, 1))
    o.wait(5)
    print(o.to_dict())
    copy = Order.from_dict(o.to_dict())
    print(copy.customer, copy.patience, copy.status, copy.total_price())   # Mia 7 waiting 9.0