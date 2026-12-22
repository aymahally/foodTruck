# File: dish.py
# Owner: 马仁杰
# Purpose: Dish parent class and its children Drink, Snack, Meal, plus dish_from_dict() to rebuild saved dishes


# ---------- Constants ----------
# All game numbers live here, so a rule can be changed in one place.

# Drink: a large drink costs this many times the base price
LARGE_MULTIPLIER = 1.5

# Snack: preparation time is SNACK_BASE_PREP + number of pieces (in minutes)
SNACK_BASE_PREP = 2
MIN_PIECES = 1
MAX_PIECES = 6

# Meal: preparation time is MEAL_BASE_PREP + MEAL_EXTRA_PREP for each extra
MEAL_BASE_PREP = 6
MEAL_EXTRA_PREP = 2
MEAL_EXTRA_PRICE = 1.50   # each extra adds this much to the price
MIN_EXTRAS = 0
MAX_EXTRAS = 3


# ---------- Dish parent class and its children ----------
class Dish:
    """Parent class for every dish on the menu.

    It stores and validates the name and base price, and provides
    describe() and to_dict(), which work for all children.
    The children (Drink, Snack, Meal) override price(), prep_minutes(),
    kind() and option() with their own rules.
    """

    def __init__(self, name, base_price):
        # Validate first, store afterwards, so a bad dish is never half-built
        if not isinstance(name, str) or name.strip() == "":
            raise ValueError("Name cannot be empty")

        if base_price <= 0:
            raise ValueError("Base price must be greater than 0")

        # The underscore means "private": other classes must not change these
        self._name = name
        self._base_price = base_price

    @property
    def name(self):
        # Read-only access: no setter, so the name cannot be changed from outside
        return self._name

    def price(self):
        # Default price. Snack and Meal override this; Drink uses it for small size
        return round(self._base_price, 2)

    # The next three methods are the "contract": every child MUST write its own.
    # If a child forgets one, the error below tells us exactly what is missing.
    def prep_minutes(self):
        raise NotImplementedError("Subclasses must implement prep_minutes()")

    def kind(self):
        raise NotImplementedError("Subclasses must implement kind()")

    def option(self):
        raise NotImplementedError("Subclasses must implement option()")

    def describe(self):
        # One line of text. It calls self.price() and self.prep_minutes(), so each
        # child automatically uses its OWN rule (this is polymorphism)
       return f"Name: {self._name} | Price: {self.price():.2f} | Prep time: {self.prep_minutes()} min"

    def to_dict(self):
        # Turns the dish into a dictionary so it can be saved to a JSON file.
        # We save the raw base price (not price()), because the child works out
        # its own price again when the dish is rebuilt.
        return {
            "kind": self.kind(),
            "name": self._name,
            "base_price": self._base_price,
            "option": self.option(),
        }


class Drink(Dish):
    """A drink. Its option is the size: 'small' or 'large'. Price depends on size."""

    def __init__(self, name, base_price, size):
        # The parent checks and stores the name and base price
        super().__init__(name, base_price)

        # Drink checks its own extra detail: the size
        if not isinstance(size, str) or size not in ("small", "large"):
            raise ValueError("Size must be either 'small' or 'large'")

        self._size = size

    def price(self):
        # Large drinks cost more; small drinks use the parent's normal price
        if self._size == "large":
            return round(self._base_price * LARGE_MULTIPLIER, 2)
        return super().price()

    def prep_minutes(self):
        # Every drink takes 1 minute
        return 1

    def kind(self):
        # Used when saving, so dish_from_dict() knows to rebuild a Drink
        return "drink"

    def option(self):
        # The size is what gets saved as this dish's option
        return self._size


class Snack(Dish):
    """A snack sold in pieces (1 to 6). More pieces cost more and take longer."""

    def __init__(self, name, base_price, pieces):
        super().__init__(name, base_price)

        # Pieces must be a whole number inside the allowed range
        if not isinstance(pieces, int):
            raise ValueError("Pieces must be an integer")

        if not (MIN_PIECES <= pieces <= MAX_PIECES):
            raise ValueError(f"Pieces must be between {MIN_PIECES} and {MAX_PIECES}")

        self._pieces = pieces

    def price(self):
        # The base price is per piece
        return round(self._base_price * self._pieces, 2)

    def prep_minutes(self):
        return SNACK_BASE_PREP + self._pieces

    def kind(self):
        return "snack"

    def option(self):
        # The number of pieces is what gets saved
        return self._pieces


class Meal(Dish):
    """A meal with 0 to 3 extras. Each extra adds to the price and the time."""

    def __init__(self, name, base_price, extras):
        super().__init__(name, base_price)

        # Extras must be a whole number inside the allowed range (0 is allowed)
        if not isinstance(extras, int):
            raise ValueError("Extras must be an integer")

        if not (MIN_EXTRAS <= extras <= MAX_EXTRAS):
            raise ValueError(f"Extras must be between {MIN_EXTRAS} and {MAX_EXTRAS}")

        self._extras = extras

    def price(self):
        # Base price plus a fixed amount for every extra
        return round(self._base_price + self._extras * MEAL_EXTRA_PRICE, 2)

    def prep_minutes(self):
        return MEAL_BASE_PREP + self._extras * MEAL_EXTRA_PREP

    def kind(self):
        return "meal"

    def option(self):
        # The number of extras is what gets saved
        return self._extras


# ---------- Rebuilding saved dishes ----------
# Lookup table: the saved "kind" word -> the class to build.
# To add a new dish type later (e.g. Dessert), write the class and add one line here.
DISH_KINDS = {"drink": Drink, "snack": Snack, "meal": Meal}


def dish_from_dict(data):
    """Build a Drink, Snack or Meal from a saved dictionary (see Dish.to_dict()).

    Raises ValueError if the data is missing a key, has an unknown kind,
    or contains an invalid value.
    """
    #Check that the input is a dictionary
    if not isinstance(data, dict):
    raise ValueError("Dish data must be a dictionary")
    try:
        # Find the right class from the kind, then build it.
        # Every child takes (name, base_price, option), so one line works for all.
        cls = DISH_KINDS[data["kind"]]
        return cls(data["name"], data["base_price"], data["option"])
    except KeyError as e:
        # A key such as "name" is missing, or the kind is not in DISH_KINDS
        raise ValueError(f"Missing or unknown key: {e}")
    except TypeError:
        # The data is not a dictionary, or a value has the wrong type
        raise ValueError("Invalid dish data")


# ---------- Quick manual check (run this file directly) ----------
# This only runs when you run dish.py itself, not when another file imports it.
if __name__ == "__main__":
    small = Drink("lemonade", 2.5, "small")
    large = Drink("lemonade", 2.5, "large")
    print(small.describe())
    print(large.describe())
    print(small.to_dict())
    s = Snack("Spring Roll", 1.5, 3)
    print(s.describe())
    print(Snack("Spring Roll", 1.5, 3).describe())
    meal = Meal("Burger", 7.5, 2)
    print(meal.describe())
    print(Meal("Burger", 7.5, 0).describe())
    print(meal.to_dict())
