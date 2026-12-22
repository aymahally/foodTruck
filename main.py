# File: main.py
# Owner: 明浩
# Purpose: Entry point - creates the Truck and ConsoleUI and starts the game
#
# =============================================================================
# WHAT THIS FILE DOES (BREAKDOWN)
# =============================================================================
# main.py should stay SMALL. It does NOT contain game rules or menus.
# Its only jobs are:
#   1. Import the classes it needs (Truck, ConsoleUI)
#   2. Create ONE Truck object (the game's data/state)
#   3. Create ONE ConsoleUI object and give it the truck
#   4. Call ui.run() to start the game loop
#   5. Handle crashes / Ctrl+C so the program exits cleanly
#
# Rule of thumb:
#   - Game data and rules  -> truck.py (and the classes it uses)
#   - Printing / input()   -> console_ui.py
#   - Wiring them together -> main.py  (this file)
#
# =============================================================================
# STEP-BY-STEP TODO LIST
# =============================================================================
# [ ] Step 1: Make sure truck.py has a class called Truck
# [ ] Step 2: Make sure console_ui.py has a class called ConsoleUI
#             that takes a Truck in its __init__ and has a run() method
# [ ] Step 3: Fill in the imports below (match the real file/class names)
# [ ] Step 4: Fill in setup_game() - decide the Truck's starting values
# [ ] Step 5: Fill in main() - create objects and start the UI
# [ ] Step 6: Test: run `python main.py` - the game should start
# [ ] Step 7: Test: press Ctrl+C - it should exit with a goodbye, no error
#
# =============================================================================
# HOW TO RUN
# =============================================================================
#   cd foodTruck
#   python main.py
# =============================================================================

# ---- Step 3: imports -------------------------------------------------------
# TODO: change the file/class names if your teammates named them differently
from truck import Truck
from ui import Console_ui as ConsoleUI


# ---- Constants (starting values - tweak for game balance) ------------------
# TODO: agree on these numbers with the team
STARTING_MONEY = 100
STARTING_NAME = "Food Truck Rush"


def setup_game():
    """
    Create and return a new Truck with its starting values.

    Step 4 TODO:
      - Ask the player for a truck name? (optional, can use input())
      - Create the Truck with starting money (and anything else Truck needs,
        e.g. inventory, menu, day number, reputation)
      - Return the Truck

    Example idea (adjust to match Truck.__init__):
        return Truck(name="Tasty Wheels", money=STARTING_MONEY)
    """
    # TODO: replace this with the real Truck creation
    truck = Truck()
    return truck


def main():
    """
    Program entry point.

    Step 5 TODO:
      1. truck = setup_game()
      2. ui = ConsoleUI(truck)
      3. ui.run()          # runs the main menu / day loop until player quits
    """
    # TODO: write the 3 lines described above
    truck = setup_game()
    ui = ConsoleUI(truck)
    ui.run()


# ---- Safe start: only runs when you do `python main.py` --------------------
if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        # Player pressed Ctrl+C
        print("\nGame closed. Thanks for playing!")
    # NOTE: Do NOT hide other errors with a bare "except:".
    # If something breaks, we want to SEE the error message while developing.