# workout_gen.py
import json
import random
import os
from datetime import datetime

from colorama import init, Fore, Style
from tabulate import tabulate

# Files next to this script
EX_FILE = os.path.join(os.path.dirname(__file__), "exercises.json")
OUT_FILE = os.path.join(os.path.dirname(__file__), "last_workout.txt")


def load_exercises():
    try:
        with open(EX_FILE, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        raise FileNotFoundError(
            f"Could not find exercises.json at {EX_FILE}. Put the file there or update EX_FILE."
        )


def choose_exercises(db, goal, n=5):
    pool = db.get(goal, [])
    if not pool:
        raise ValueError(f"No exercises for goal: {goal}")
    return random.sample(pool, min(n, len(pool)))


def format_exercise(ex):
    parts = [ex.get("name", "")]
    if "reps" in ex:
        parts.append(f"Reps: {ex['reps']}")
    if "sets" in ex:
        parts.append(f"Sets: {ex['sets']}")
    if "time" in ex:
        parts.append(f"Time: {ex['time']}")
    if ex.get("equipment"):
        parts.append(f"Equipment: {ex['equipment']}")
    return " | ".join(parts)


def save_workout(goal, exercises):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M")
    with open(OUT_FILE, "w") as f:
        f.write(f"Workout ({goal}) - {ts}\n\n")
        for i, ex in enumerate(exercises, 1):
            f.write(f"{i}. {format_exercise(ex)}\n")
    print(Fore.BLUE + f"Saved to {OUT_FILE}")


def prompt_goal(available_keys):
    # make a case-insensitive selection mapping
    mapping = {k.lower(): k for k in available_keys}
    print(Fore.CYAN + "\nAvailable goals: " + ", ".join(available_keys) + "\n")
    while True:
        raw = input(Fore.YELLOW + "Choose a goal: ").strip().lower()
        if raw in mapping:
            return mapping[raw]
        print(Fore.BLUE + "Invalid goal — type exactly one of the available goals (case doesn't matter).")


def prompt_int(prompt_text, default=5):
    try:
        val = input(Fore.YELLOW + prompt_text).strip()
        return int(val) if val else default
    except ValueError:
        print(Fore.BLUE + f"Invalid number, defaulting to {default}.")
        return default


def main():
    init(autoreset=True)  # colorama

    db = load_exercises()
    if not isinstance(db, dict) or not db:
        print(Fore.BLUE + "exercises.json didn't load as a non-empty object/dictionary.")
        return

    # Prompt for a valid goal (case-insensitive)
    goal = prompt_goal(list(db.keys()))

    # How many
    n = prompt_int("How many exercises? (default 5): ", default=5)

    # choose
    try:
        chosen = choose_exercises(db, goal, n)
    except ValueError as e:
        print(Fore.BLUE + str(e))
        return

    # Header
    print(Fore.CYAN + "\n" + "-" * 70)
    print(Fore.CYAN + f"💪 Workout for goal: {goal} 💪".center(70))
    print(Fore.CYAN + "-" * 70)

    # Build table rows and pad the 'Reps' column so the grid has space
    table = []
    for i, ex in enumerate(chosen, 1):
        reps = str(ex.get("reps", ""))
        reps_padded = reps.ljust(12)  # increase this number to add more space
        table.append([
            i,
            ex.get("name", ""),
            ex.get("sets", ""),
            reps_padded,
            ex.get("equipment", "")
        ])

    print(tabulate(table, headers=["No.", "Exercise", "Sets", "Reps", "Equipment"], tablefmt="grid"))

    print(Fore.CYAN + "-" * 70)

    # Ask to save
    while True:
        save = input(Fore.YELLOW + "\nSave workout to file? (y/n): ").strip().lower() or "y"
        if save in ("y", "n"):
            break
        print(Fore.BLUE + "Please enter 'y' for yes or 'n' for no.")

    if save == "y":
        save_workout(goal, chosen)
    else:
        print(Fore.BLUE + "Workout not saved.")


if __name__ == "__main__":
    main()
