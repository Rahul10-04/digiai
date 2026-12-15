# 💼 Smart Personal Expense Tracker

A modern, lightweight, and beginner-friendly desktop expense management application designed for students and individuals to monitor their daily expenses, categorize transactions, and stay within their monthly budget.

Developed specifically with the programming curriculum of a **First-Year Computer Science / AI & Data Science Student** in mind, adhering to clean architecture, modular functional programming, and standard Python libraries.

---

## 📌 Problem Statement

College students and individuals frequently spend money on daily activities (food, transport, books, entertainment, mobile recharges) but lack an intuitive, frictionless system to log transactions and understand their spending habits. As a result, students often run out of pocket money or allowances before the month ends without knowing where their money went.

---

## 💡 Proposed Solution

The **Smart Personal Expense Tracker** is a Python desktop GUI application that:
- Allows users to record expenses with name, amount in Indian Rupees (₹), category, and date.
- Groups expenses into standard student life categories (*Food*, *Transport*, *Education*, *Shopping*, *Entertainment*, *Others*).
- Provides an instant visual dashboard with summary metric cards (Total Spent, Transaction Count, Remaining Budget, and Top Spending Category).
- Issues prominent warning alerts when total expenses exceed the defined monthly budget limit.
- Renders an interactive spending breakdown bar chart directly on a Tkinter Canvas (with optional Matplotlib support).
- Supports category filtering, timestamped CSV backups, and Enter-key rapid expense logging.
- Automatically persists all data across app restarts using standard CSV (`expenses.csv`) and text (`budget.txt`) files.

---

## 🎯 Objectives

1. **Simplicity & Readability**: Employ fundamental Python concepts (functions, lists, dictionaries, conditionals, loops, exception handling, and file operations) without heavy frameworks.
2. **Zero-Friction Usability**: Provide a clean graphical user interface using Python's built-in `tkinter` and `ttk`.
3. **Data Durability**: Ensure persistent data storage using flat CSV files that students can open and inspect in Microsoft Excel or text editors.
4. **Financial Awareness**: Enable proactive budget management and real-time overspending warnings.

---

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| **Python 3.x** | Core programming language |
| **Tkinter & ttk** | Graphical User Interface (Windows-native desktop look & feel) |
| **CSV Module** | Structured flat-file storage for transaction records |
| **Datetime Module** | Standardized transaction timestamps (`YYYY-MM-DD`) |
| **Tkinter Canvas** | Pure Python zero-dependency interactive bar chart rendering |
| **Matplotlib** *(Optional)* | Optional auxiliary pie chart visualization |

---

## ✨ Features

### 1. Real-Time Dashboard Summary Cards
- **Total Amount Spent**: Aggregates all expenses formatted in Indian Rupees (`₹ XX,XXX.XX`).
- **Transaction Count**: Displays total count of logged records.
- **Remaining Monthly Budget**: Dynamically calculates `Budget - Expenses`. Automatically turns green when within budget and bright red when exceeded.
- **Top Category**: Highlights the single category responsible for the highest spending.

### 2. Proactive Budget Management & Alerts
- Set or update the monthly budget allowance at any time.
- **Over-Budget Warning Banner**: Displays an alert banner at the top if expenses exceed the budget limit:
  > `⚠️ OVER BUDGET WARNING: You have spent ₹X, exceeding your budget of ₹Y by ₹Z!`
- **Budget Caution Notice**: Alerts user when spending reaches 85% of budget.

### 3. Rapid Expense Entry Form
- Input fields for **Expense Name**, **Amount (₹)**, **Category** (dropdown), and **Date** (`YYYY-MM-DD`).
- **Enter-Key Quick Add**: Pressing Enter on any input field immediately submits the expense.
- Includes a 1-click **"Today"** button to automatically populate today's date.
- Strict input validation prevents negative amounts, empty names, and invalid date formats (supports comma formatting such as `1,500`).

### 4. Expense History Table with Filtering & Deletion
- Tabular display using `ttk.Treeview` with columns: *Date*, *Expense Name*, *Category*, and *Amount (₹)*.
- **Category Filter Dropdown**: Filter records by *All*, *Food*, *Transport*, *Education*, *Shopping*, *Entertainment*, or *Others*.
- Single-click row selection with a **"Delete Selected"** button that includes a confirmation prompt.
- **1-Click Backup Export**: Exports a timestamped CSV backup (e.g., `expenses_backup_20261122_205000.csv`) with one click.

### 5. Spending Analysis & Charts
- **Category Breakdown Table**: Shows the total amount and exact percentage (%) spent in every category.
- **Built-in Visual Bar Chart**: Renders horizontal color-coded bars on a Tkinter `Canvas` with no external dependencies required.
- **Matplotlib Integration**: If `matplotlib` is installed, a dedicated popup window provides an interactive pie chart.

### 6. Automatic File Persistence
- Automatically updates `expenses.csv` on adding or deleting transactions.
- Automatically saves monthly budget in `budget.txt`.
- Robust absolute directory resolution guarantees files are always located regardless of current working directory.

---

## 📂 Project Architecture

```
expense_tracker1/
│
├── main.py                 # Application entry point & Tkinter GUI layout
├── expense_manager.py      # Business logic: calculations, validations, categorization
├── storage.py              # File handling: CSV expense reading/writing & budget storage
├── test_expense_tracker.py # Automated unit & integration test suite (13 test cases)
├── expenses.csv            # Persistent CSV storage for expense records
├── budget.txt              # Persistent storage for monthly budget value
├── requirements.txt        # Project dependency specification
├── run.bat                 # 1-Click launcher for Windows
├── run_tests.bat           # 1-Click test suite runner for Windows
├── README.md               # Complete project documentation
└── expense_tracker/        # Mirrored package subfolder for dual execution modes
```

---

## 🚀 1-Click Execution & Automation

### Method 1: Double-Click Launcher (Windows)
Simply double-click **`run.bat`** to start the application.

### Method 2: Double-Click Test Suite (Windows)
Double-click **`run_tests.bat`** to run all 13 automated tests.

### Method 3: Command Line
```bash
python main.py
```
Or run the tests:
```bash
python test_expense_tracker.py
```

Expected test result:
```text
.............
----------------------------------------------------------------------
Ran 13 tests in 2.111s

OK
```

---

## 🔍 Explanation of Important Python Functions

### In `storage.py`:
- `load_expenses(filepath)`: Reads `expenses.csv` using `csv.DictReader`. Handles missing files and skips malformed rows safely.
- `save_expenses(expenses, filepath)`: Formats and writes records to `expenses.csv` using `csv.writer`.
- `load_budget(filepath)` & `save_budget(budget, filepath)`: Handles reading and saving the monthly budget in `budget.txt`.

### In `expense_manager.py`:
- `validate_expense_input(name, amount_str, category, date_str)`: Validates name, positive amount (with comma stripping), category membership, and ISO date format.
- `add_expense(expenses, name, amount_str, category, date_str)`: Validates input, constructs expense dictionary, and appends to in-memory list.
- `delete_expense(expenses, index)`: Removes an item by index.
- `calculate_total_expenses(expenses)`: Returns the sum of all transaction amounts.
- `calculate_category_totals(expenses)`: Aggregates expenditure per category.
- `get_top_category(expenses)`: Finds the category with maximum spending.
- `calculate_remaining_budget(budget, total_expenses)`: Computes budget surplus or deficit.
- `is_budget_exceeded(budget, total_expenses)`: Flags whether budget limit has been breached.

### In `main.py`:
- `build_dashboard_cards()`: Creates the 4 metric cards displayed at the top of the interface.
- `refresh_all_views()`: Synchronizes cards, table, alerts, and charts whenever state changes.
- `draw_canvas_chart()`: Renders interactive proportional colored horizontal bars on a Tkinter `Canvas`.
- `handle_export_backup()`: Generates a timestamped backup copy of transaction data.
- `handle_add_expense()` & `handle_delete_expense()`: UI event handlers with full validation and confirmation dialogs.
