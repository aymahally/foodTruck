# File: main.py
# Owner: 明浩
# Purpose: Entry point - creates the Truck and ConsoleUI and starts the game

from truck import Truck
from ui import ConsoleUI

TRUCK_NAME = "Food Truck Rush"


def main():
    """Create the truck, give it to the console UI and run the game."""
    truck = Truck(TRUCK_NAME)
    ui = ConsoleUI(truck)
    ui.run()


# Only runs when you do `python3 main.py`
if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        # Ctrl+C or Ctrl+D: leave cleanly, without an error message
        print("\nGame closed. Thanks for playing!")
