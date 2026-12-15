"""
Automated Test Suite for Smart Personal Expense Tracker
Validates:
1. Storage functions (CSV read/write, budget read/write)
2. Expense manager business logic (Add, Delete, Totals, Top Category, Budget Status)
3. Input validation edge cases (empty strings, negative numbers, bad dates)
4. GUI instantiation and headless rendering
"""

import os
import sys
import unittest
import storage
import expense_manager

class TestStorage(unittest.TestCase):
    def setUp(self):
        self.test_csv = "test_expenses.csv"
        self.test_budget = "test_budget.txt"

    def tearDown(self):
        if os.path.exists(self.test_csv):
            os.remove(self.test_csv)
        if os.path.exists(self.test_budget):
            os.remove(self.test_budget)

    def test_save_and_load_expenses(self):
        sample_expenses = [
            {"date": "2026-11-20", "name": "Notebook", "category": "Education", "amount": 150.0},
            {"date": "2026-11-21", "name": "Coffee", "category": "Food", "amount": 40.50}
        ]
        # Save
        saved = storage.save_expenses(sample_expenses, filepath=self.test_csv)
        self.assertTrue(saved, "Failed to save expenses to CSV")

        # Load
        loaded = storage.load_expenses(filepath=self.test_csv)
        self.assertEqual(len(loaded), 2)
        self.assertEqual(loaded[0]["name"], "Notebook")
        self.assertEqual(loaded[0]["amount"], 150.0)
        self.assertEqual(loaded[1]["name"], "Coffee")
        self.assertEqual(loaded[1]["amount"], 40.50)

    def test_load_nonexistent_file(self):
        # Should gracefully return empty list without crashing
        non_existent = "does_not_exist_xyz.csv"
        if os.path.exists(non_existent):
            os.remove(non_existent)
        loaded = storage.load_expenses(filepath=non_existent)
        self.assertEqual(loaded, [])
        if os.path.exists(non_existent):
            os.remove(non_existent)

    def test_save_and_load_budget(self):
        saved = storage.save_budget(4500.0, filepath=self.test_budget)
        self.assertTrue(saved)
        loaded = storage.load_budget(filepath=self.test_budget)
        self.assertEqual(loaded, 4500.0)


class TestExpenseManager(unittest.TestCase):
    def setUp(self):
        self.expenses = [
            {"date": "2026-11-18", "name": "Burger", "category": "Food", "amount": 100.0},
            {"date": "2026-11-19", "name": "Bus Fare", "category": "Transport", "amount": 50.0},
            {"date": "2026-11-20", "name": "Book", "category": "Education", "amount": 350.0}
        ]

    def test_calculate_total_expenses(self):
        total = expense_manager.calculate_total_expenses(self.expenses)
        self.assertEqual(total, 500.0)

    def test_calculate_category_totals(self):
        cat_totals = expense_manager.calculate_category_totals(self.expenses)
        self.assertEqual(cat_totals["Food"], 100.0)
        self.assertEqual(cat_totals["Transport"], 50.0)
        self.assertEqual(cat_totals["Education"], 350.0)
        self.assertEqual(cat_totals["Shopping"], 0.0)

    def test_get_top_category(self):
        top_cat, top_amt = expense_manager.get_top_category(self.expenses)
        self.assertEqual(top_cat, "Education")
        self.assertEqual(top_amt, 350.0)

    def test_add_expense_valid(self):
        success, msg, item = expense_manager.add_expense(
            self.expenses, "Movie Ticket", "250.00", "Entertainment", "2026-11-22"
        )
        self.assertTrue(success)
        self.assertEqual(len(self.expenses), 4)
        self.assertEqual(item["amount"], 250.0)

    def test_add_expense_invalid_name(self):
        success, msg, item = expense_manager.add_expense(
            self.expenses, "", "100", "Food", "2026-11-22"
        )
        self.assertFalse(success)
        self.assertIn("Expense name cannot be empty", msg)

    def test_add_expense_invalid_amount(self):
        # Non-numeric
        success, msg, item = expense_manager.add_expense(
            self.expenses, "Snack", "abc", "Food", "2026-11-22"
        )
        self.assertFalse(success)
        self.assertIn("positive number", msg)

        # Negative
        success, msg, item = expense_manager.add_expense(
            self.expenses, "Snack", "-50", "Food", "2026-11-22"
        )
        self.assertFalse(success)
        self.assertIn("greater than zero", msg)

    def test_add_expense_invalid_date(self):
        success, msg, item = expense_manager.add_expense(
            self.expenses, "Snack", "50", "Food", "22-11-2026"  # wrong format
        )
        self.assertFalse(success)
        self.assertIn("YYYY-MM-DD", msg)

    def test_delete_expense(self):
        success, msg, item = expense_manager.delete_expense(self.expenses, 1)
        self.assertTrue(success)
        self.assertEqual(item["name"], "Bus Fare")
        self.assertEqual(len(self.expenses), 2)

    def test_budget_calculations(self):
        # Total is 500
        budget = 1000.0
        remaining = expense_manager.calculate_remaining_budget(budget, 500.0)
        self.assertEqual(remaining, 500.0)
        self.assertFalse(expense_manager.is_budget_exceeded(budget, 500.0))

        # Over-budget condition
        over_budget = 400.0
        remaining_neg = expense_manager.calculate_remaining_budget(over_budget, 500.0)
        self.assertEqual(remaining_neg, -100.0)
        self.assertTrue(expense_manager.is_budget_exceeded(over_budget, 500.0))


class TestGUIInstantiation(unittest.TestCase):
    def test_gui_build_and_refresh(self):
        """Verify the Tkinter GUI builds all frames, widgets, and draws canvas cleanly."""
        import tkinter as tk
        import main

        root = tk.Tk()
        root.withdraw()  # Hide window during test
        try:
            app = main.ExpenseTrackerApp(root)
            # Test UI refresh cycle
            app.refresh_all_views()
            app.draw_canvas_chart()
            
            # Verify card values are populated
            total_spent = expense_manager.calculate_total_expenses(app.expenses)
            self.assertIn(f"₹ {total_spent:,.2f}", app.card_spent.cget("text"))
            
            # Verify treeview has entries
            rows = app.tree.get_children()
            self.assertEqual(len(rows), len(app.expenses))
            
            root.update_idletasks()
        finally:
            root.destroy()


if __name__ == "__main__":
    unittest.main()
