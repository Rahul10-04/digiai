"""
Expense Manager Module for Smart Personal Expense Tracker
Handles core business logic, expense calculations, categorization,
input validations, and budget monitoring.
"""

from datetime import datetime

# Standard supported categories for personal spending
CATEGORIES = [
    "Food",
    "Transport",
    "Education",
    "Shopping",
    "Entertainment",
    "Others"
]


def validate_expense_input(name, amount_str, category, date_str):
    """
    Validate all inputs before adding an expense.
    Returns:
        (is_valid: bool, error_message: str, parsed_amount: float)
    """
    # 1. Validate expense name
    name_clean = name.strip() if name else ""
    if not name_clean:
        return False, "Expense name cannot be empty.", 0.0

    # 2. Validate amount (supports commas e.g. 1,500.00)
    try:
        clean_amt_str = str(amount_str).replace(",", "").strip() if amount_str is not None else ""
        amount = float(clean_amt_str)
        if amount <= 0:
            return False, "Amount must be greater than zero.", 0.0
    except (ValueError, TypeError):
        return False, "Amount must be a valid positive number (e.g., 150 or 250.50).", 0.0

    # 3. Validate category
    if category not in CATEGORIES:
        return False, f"Category must be one of: {', '.join(CATEGORIES)}", 0.0

    # 4. Validate date format (YYYY-MM-DD or YYYY/MM/DD)
    date_clean = date_str.strip().replace("/", "-") if date_str else ""
    try:
        datetime.strptime(date_clean, "%Y-%m-%d")
    except ValueError:
        return False, "Date must follow the format YYYY-MM-DD (e.g., 2026-11-22).", 0.0

    return True, "", round(amount, 2)


def add_expense(expenses, name, amount_str, category, date_str):
    """
    Validate and add an expense dictionary to the expenses list.
    Returns:
        (success: bool, message: str, new_expense: dict or None)
    """
    is_valid, err_msg, amount = validate_expense_input(name, amount_str, category, date_str)
    if not is_valid:
        return False, err_msg, None

    clean_date = date_str.strip().replace("/", "-")
    new_expense = {
        "date": clean_date,
        "name": name.strip(),
        "category": category,
        "amount": amount
    }
    expenses.append(new_expense)
    return True, "Expense added successfully!", new_expense


def delete_expense(expenses, index):
    """
    Delete an expense at the specified 0-based index.
    Returns:
        (success: bool, message: str, deleted_item: dict or None)
    """
    if 0 <= index < len(expenses):
        deleted_item = expenses.pop(index)
        return True, f"Deleted expense: {deleted_item['name']} (₹{deleted_item['amount']:.2f})", deleted_item
    return False, "Invalid expense index selected.", None


def calculate_total_expenses(expenses):
    """
    Calculate the total sum of all recorded expenses.
    Returns:
        float total_amount
    """
    total = 0.0
    for item in expenses:
        total += float(item.get("amount", 0.0))
    return round(total, 2)


def calculate_category_totals(expenses):
    """
    Calculate total spending broken down by each category.
    Returns:
        dict: {category_name: total_amount}
    """
    # Initialize all categories with 0.0
    category_totals = {category: 0.0 for category in CATEGORIES}

    for item in expenses:
        cat = item.get("category", "Others")
        amt = float(item.get("amount", 0.0))
        if cat in category_totals:
            category_totals[cat] += amt
        else:
            category_totals["Others"] += amt

    # Round all values to 2 decimal places
    for cat in category_totals:
        category_totals[cat] = round(category_totals[cat], 2)

    return category_totals


def get_top_category(expenses):
    """
    Identify the category with the highest spending.
    Returns:
        tuple: (category_name: str, total_amount: float)
    """
    if not expenses:
        return "None", 0.0

    category_totals = calculate_category_totals(expenses)
    # Find the category with maximum spending
    top_cat = "None"
    max_amount = 0.0

    for cat, total in category_totals.items():
        if total > max_amount:
            max_amount = total
            top_cat = cat

    if max_amount == 0.0:
        return "None", 0.0

    return top_cat, max_amount


def calculate_remaining_budget(budget, total_expenses):
    """
    Calculate the remaining balance of the monthly budget.
    Returns:
        float remaining_amount
    """
    return round(float(budget) - float(total_expenses), 2)


def is_budget_exceeded(budget, total_expenses):
    """
    Check if current expenses exceed the allocated budget.
    Only triggers if a positive budget is set.
    Returns:
        bool
    """
    if budget > 0 and total_expenses > budget:
        return True
    return False


def get_budget_status(budget, total_expenses):
    """
    Get detailed budget status metrics.
    Returns:
        dict with keys: 'budget', 'total_expenses', 'remaining', 'percentage_used', 'is_exceeded'
    """
    remaining = calculate_remaining_budget(budget, total_expenses)
    exceeded = is_budget_exceeded(budget, total_expenses)
    percentage = (total_expenses / budget * 100) if budget > 0 else 0.0

    return {
        "budget": round(float(budget), 2),
        "total_expenses": round(float(total_expenses), 2),
        "remaining": remaining,
        "percentage_used": round(percentage, 1),
        "is_exceeded": exceeded
    }
