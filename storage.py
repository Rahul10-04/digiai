"""
Storage Module for Smart Personal Expense Tracker
Handles reading and writing expense records to a CSV file and budget to a text file.
Designed for beginner readability using standard Python file handling and CSV modules.
"""

import csv
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
EXPENSES_FILE = os.path.join(BASE_DIR, "expenses.csv")
BUDGET_FILE = os.path.join(BASE_DIR, "budget.txt")
CSV_HEADERS = ["Date", "Name", "Category", "Amount"]


def load_expenses(filepath=EXPENSES_FILE):
    """
    Load expenses from a CSV file.
    Returns a list of dictionaries with keys: 'date', 'name', 'category', 'amount'.
    If the file does not exist, an empty file with headers is created.
    """
    expenses = []
    
    # If file doesn't exist, create it with header row
    if not os.path.exists(filepath):
        try:
            with open(filepath, mode="w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(CSV_HEADERS)
        except IOError as e:
            print(f"Error creating file {filepath}: {e}")
        return expenses

    # Read existing expenses
    try:
        with open(filepath, mode="r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Ensure all required keys exist and amount is a valid float
                try:
                    date_val = row.get("Date", "").strip()
                    name_val = row.get("Name", "").strip()
                    cat_val = row.get("Category", "Others").strip()
                    amt_str = row.get("Amount", "0").strip()
                    amt_val = float(amt_str)
                    
                    if name_val and amt_val >= 0:
                        expenses.append({
                            "date": date_val,
                            "name": name_val,
                            "category": cat_val,
                            "amount": amt_val
                        })
                except (ValueError, TypeError):
                    # Skip malformed rows safely
                    continue
    except IOError as e:
        print(f"Error reading file {filepath}: {e}")

    return expenses


def save_expenses(expenses, filepath=EXPENSES_FILE):
    """
    Save the list of expense dictionaries to a CSV file.
    Returns True if successful, False otherwise.
    """
    try:
        with open(filepath, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(CSV_HEADERS)
            for item in expenses:
                writer.writerow([
                    item.get("date", ""),
                    item.get("name", ""),
                    item.get("category", "Others"),
                    f"{float(item.get('amount', 0)):.2f}"
                ])
        return True
    except IOError as e:
        print(f"Error writing to file {filepath}: {e}")
        return False


def load_budget(filepath=BUDGET_FILE):
    """
    Load the monthly budget from a text file.
    Returns a float representing the budget. Defaults to 0.0 if not found or invalid.
    """
    if not os.path.exists(filepath):
        return 0.0

    try:
        with open(filepath, mode="r", encoding="utf-8") as f:
            content = f.read().strip()
            if content:
                return float(content)
    except (ValueError, IOError) as e:
        print(f"Error reading budget from {filepath}: {e}")

    return 0.0


def save_budget(budget_amount, filepath=BUDGET_FILE):
    """
    Save the monthly budget to a text file.
    Returns True if successful, False otherwise.
    """
    try:
        with open(filepath, mode="w", encoding="utf-8") as f:
            f.write(f"{float(budget_amount):.2f}\n")
        return True
    except (ValueError, IOError) as e:
        print(f"Error saving budget to {filepath}: {e}")
        return False
