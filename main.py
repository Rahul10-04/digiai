"""
Smart Personal Expense Tracker
Main Desktop Application GUI built with Python Tkinter.
Designed for first-year Computer Science / AI & DS students.
Features:
- Dashboard with 4 real-time summary cards
- Add Expense form with input validation and Enter-key submission
- Expense History table with category filtering, selection, and deletion
- Monthly Budget management with over-budget alerts
- Category-wise Spending Analysis with interactive canvas bar chart
- 1-click Export Backup
- CSV and text file persistence with absolute directory awareness
"""

import os
import sys
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox

# Import modular helper files
import storage
import expense_manager

# Optional Matplotlib integration
try:
    import matplotlib
    matplotlib.use("TkAgg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False


class ExpenseTrackerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Personal Expense Tracker")
        
        # Center the window smoothly on screen
        win_w, win_h = 1040, 720
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        pos_x = max(0, int((screen_w - win_w) / 2))
        pos_y = max(0, int((screen_h - win_h) / 2))
        self.root.geometry(f"{win_w}x{win_h}+{pos_x}+{pos_y}")
        self.root.minsize(920, 640)
        self.root.configure(bg="#F1F5F9")

        # In-memory application state
        self.expenses = []
        self.budget = 0.0

        # Load persisted data
        self.load_initial_data()

        # Build GUI layout
        self.setup_styles()
        self.build_header()
        self.build_dashboard_cards()
        self.build_alert_banner()
        self.build_main_notebook()

        # Populate tables and update metrics
        self.refresh_all_views()

    # -------------------------------------------------------------
    # DATA INITIALIZATION & PERSISTENCE
    # -------------------------------------------------------------
    def load_initial_data(self):
        """Load stored expenses and budget from files."""
        self.expenses = storage.load_expenses()
        self.budget = storage.load_budget()

    def save_all_data(self):
        """Save expenses to CSV and budget to text file."""
        storage.save_expenses(self.expenses)
        storage.save_budget(self.budget)

    # -------------------------------------------------------------
    # STYLING CONFIGURATION
    # -------------------------------------------------------------
    def setup_styles(self):
        """Configure ttk styles for a modern, clean visual appearance."""
        self.style = ttk.Style()
        self.style.theme_use("clam")

        # Global base font
        heading_font = ("Segoe UI", 11, "bold")

        # Notebook tabs
        self.style.configure("TNotebook", background="#F1F5F9", borderwidth=0)
        self.style.configure(
            "TNotebook.Tab",
            font=("Segoe UI", 10, "bold"),
            padding=[16, 8],
            background="#E2E8F0",
            foreground="#334155"
        )
        self.style.map(
            "TNotebook.Tab",
            background=[("selected", "#2563EB")],
            foreground=[("selected", "#FFFFFF")]
        )

        # Treeview (Table)
        self.style.configure(
            "Treeview",
            font=("Segoe UI", 10),
            rowheight=28,
            background="#FFFFFF",
            fieldbackground="#FFFFFF",
            foreground="#0F172A",
            borderwidth=1,
            relief="solid"
        )
        self.style.configure(
            "Treeview.Heading",
            font=heading_font,
            background="#E2E8F0",
            foreground="#1E293B",
            relief="flat",
            padding=[6, 6]
        )
        self.style.map("Treeview", background=[("selected", "#DBEAFE")], foreground=[("selected", "#1E40AF")])

    # -------------------------------------------------------------
    # UI COMPONENTS
    # -------------------------------------------------------------
    def build_header(self):
        """Top banner with application title and subtitle."""
        header_frame = tk.Frame(self.root, bg="#1E293B", padx=20, pady=12)
        header_frame.pack(fill="x", side="top")

        title_lbl = tk.Label(
            header_frame,
            text="💼 SMART PERSONAL EXPENSE TRACKER",
            font=("Segoe UI", 16, "bold"),
            fg="#FFFFFF",
            bg="#1E293B"
        )
        title_lbl.pack(anchor="w")

        subtitle_lbl = tk.Label(
            header_frame,
            text="Take control of your student budget, track daily spending & monitor financial goals",
            font=("Segoe UI", 9),
            fg="#94A3B8",
            bg="#1E293B"
        )
        subtitle_lbl.pack(anchor="w")

    def build_dashboard_cards(self):
        """Four summary cards showing essential metrics at a glance."""
        cards_container = tk.Frame(self.root, bg="#F1F5F9", padx=16, pady=10)
        cards_container.pack(fill="x")

        # Configure equal grid column weights
        for i in range(4):
            cards_container.columnconfigure(i, weight=1, uniform="card")

        # 1. Total Spent Card
        self.card_spent = self.create_metric_card(
            cards_container, 0, "TOTAL SPENT", "₹ 0.00", "#2563EB", "💰"
        )

        # 2. Transactions Card
        self.card_tx = self.create_metric_card(
            cards_container, 1, "TRANSACTIONS", "0 recorded", "#7C3AED", "📝"
        )

        # 3. Remaining Budget Card
        self.card_budget = self.create_metric_card(
            cards_container, 2, "REMAINING BUDGET", "₹ 0.00", "#059669", "🎯"
        )

        # 4. Top Category Card
        self.card_top_cat = self.create_metric_card(
            cards_container, 3, "TOP CATEGORY", "None (₹0.00)", "#D97706", "🏷️"
        )

    def create_metric_card(self, parent, col, title, initial_val, accent_color, icon):
        """Helper to create a styled summary metric card."""
        frame = tk.Frame(parent, bg="#FFFFFF", relief="solid", bd=1, padx=14, pady=10)
        frame.grid(row=0, column=col, padx=6, sticky="nsew")

        top_line = tk.Frame(frame, bg="#FFFFFF")
        top_line.pack(fill="x")

        icon_lbl = tk.Label(top_line, text=icon, font=("Segoe UI", 13), bg="#FFFFFF")
        icon_lbl.pack(side="left")

        title_lbl = tk.Label(
            top_line,
            text=f"  {title}",
            font=("Segoe UI", 8, "bold"),
            fg="#64748B",
            bg="#FFFFFF"
        )
        title_lbl.pack(side="left")

        val_lbl = tk.Label(
            frame,
            text=initial_val,
            font=("Segoe UI", 13, "bold"),
            fg=accent_color,
            bg="#FFFFFF"
        )
        val_lbl.pack(anchor="w", pady=(6, 0))

        return val_lbl

    def build_alert_banner(self):
        """Dynamic warning banner displayed when budget is exceeded or near limit."""
        self.alert_frame = tk.Frame(self.root, bg="#FEF2F2", relief="solid", bd=1, padx=16, pady=6)
        self.alert_label = tk.Label(
            self.alert_frame,
            text="",
            font=("Segoe UI", 9, "bold"),
            fg="#DC2626",
            bg="#FEF2F2"
        )
        self.alert_label.pack(side="left")

    def build_main_notebook(self):
        """Build the main tabbed container for Expenses and Analysis."""
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=16, pady=(4, 12))

        # Tab 1: Expense Manager (Add Form + History Table)
        self.tab_expenses = tk.Frame(self.notebook, bg="#F8FAFC")
        self.notebook.add(self.tab_expenses, text="  📋 Expense Records  ")

        # Tab 2: Expense Analytics & Visual Charts
        self.tab_analysis = tk.Frame(self.notebook, bg="#F8FAFC")
        self.notebook.add(self.tab_analysis, text="  📊 Category Analytics  ")

        self.setup_expenses_tab()
        self.setup_analysis_tab()

    # -------------------------------------------------------------
    # TAB 1: EXPENSE RECORDS & MANAGEMENT
    # -------------------------------------------------------------
    def setup_expenses_tab(self):
        """Setup split-pane view: Left = Forms (Add/Budget), Right = History Table."""
        container = tk.Frame(self.tab_expenses, bg="#F8FAFC", padx=8, pady=8)
        container.pack(fill="both", expand=True)

        # Left Column: Forms (Width ~330px)
        left_panel = tk.Frame(container, bg="#F8FAFC", width=330)
        left_panel.pack(side="left", fill="y", padx=(0, 10))
        left_panel.pack_propagate(False)

        # Right Column: History Table & Action Controls
        right_panel = tk.Frame(container, bg="#F8FAFC")
        right_panel.pack(side="right", fill="both", expand=True)

        self.build_add_expense_form(left_panel)
        self.build_budget_form(left_panel)
        self.build_history_table(right_panel)

    def build_add_expense_form(self, parent):
        """Form for entering a new expense."""
        card = tk.LabelFrame(
            parent,
            text=" ➕ Add New Expense ",
            font=("Segoe UI", 10, "bold"),
            bg="#FFFFFF",
            fg="#1E293B",
            padx=12,
            pady=10,
            relief="solid",
            bd=1
        )
        card.pack(fill="x", pady=(0, 10))

        # Expense Name
        tk.Label(card, text="Expense Name:", font=("Segoe UI", 9), bg="#FFFFFF", fg="#334155").pack(anchor="w")
        self.entry_name = ttk.Entry(card, font=("Segoe UI", 9))
        self.entry_name.pack(fill="x", pady=(2, 8))
        self.entry_name.bind("<Return>", lambda e: self.handle_add_expense())

        # Amount (₹)
        tk.Label(card, text="Amount (₹):", font=("Segoe UI", 9), bg="#FFFFFF", fg="#334155").pack(anchor="w")
        self.entry_amount = ttk.Entry(card, font=("Segoe UI", 9))
        self.entry_amount.pack(fill="x", pady=(2, 8))
        self.entry_amount.bind("<Return>", lambda e: self.handle_add_expense())

        # Category Combobox
        tk.Label(card, text="Category:", font=("Segoe UI", 9), bg="#FFFFFF", fg="#334155").pack(anchor="w")
        self.combo_category = ttk.Combobox(
            card,
            values=expense_manager.CATEGORIES,
            state="readonly",
            font=("Segoe UI", 9)
        )
        self.combo_category.set(expense_manager.CATEGORIES[0])
        self.combo_category.pack(fill="x", pady=(2, 8))

        # Date Entry with Today default
        tk.Label(card, text="Date (YYYY-MM-DD):", font=("Segoe UI", 9), bg="#FFFFFF", fg="#334155").pack(anchor="w")
        date_frame = tk.Frame(card, bg="#FFFFFF")
        date_frame.pack(fill="x", pady=(2, 10))

        self.entry_date = ttk.Entry(date_frame, font=("Segoe UI", 9))
        self.entry_date.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.entry_date.pack(side="left", fill="x", expand=True)
        self.entry_date.bind("<Return>", lambda e: self.handle_add_expense())

        btn_today = tk.Button(
            date_frame,
            text="Today",
            font=("Segoe UI", 8),
            bg="#E2E8F0",
            fg="#1E293B",
            relief="flat",
            command=self.set_today_date
        )
        btn_today.pack(side="right", padx=(4, 0))

        # Action Buttons
        btn_add = tk.Button(
            card,
            text="✔ Add Expense",
            font=("Segoe UI", 10, "bold"),
            bg="#2563EB",
            fg="#FFFFFF",
            activebackground="#1D4ED8",
            activeforeground="#FFFFFF",
            relief="flat",
            cursor="hand2",
            pady=6,
            command=self.handle_add_expense
        )
        btn_add.pack(fill="x", pady=(4, 4))

        btn_clear = tk.Button(
            card,
            text="Clear Form",
            font=("Segoe UI", 8),
            bg="#F1F5F9",
            fg="#64748B",
            relief="flat",
            command=self.clear_form_inputs
        )
        btn_clear.pack(fill="x")

    def build_budget_form(self, parent):
        """Form for updating the monthly budget limit."""
        card = tk.LabelFrame(
            parent,
            text=" 🎯 Monthly Budget ",
            font=("Segoe UI", 10, "bold"),
            bg="#FFFFFF",
            fg="#1E293B",
            padx=12,
            pady=10,
            relief="solid",
            bd=1
        )
        card.pack(fill="x")

        tk.Label(
            card,
            text="Set Monthly Budget (₹):",
            font=("Segoe UI", 9),
            bg="#FFFFFF",
            fg="#334155"
        ).pack(anchor="w")

        self.entry_budget = ttk.Entry(card, font=("Segoe UI", 9))
        self.entry_budget.insert(0, f"{self.budget:.2f}" if self.budget > 0 else "")
        self.entry_budget.pack(fill="x", pady=(2, 8))
        self.entry_budget.bind("<Return>", lambda e: self.handle_set_budget())

        btn_set_budget = tk.Button(
            card,
            text="💾 Save Budget",
            font=("Segoe UI", 9, "bold"),
            bg="#059669",
            fg="#FFFFFF",
            activebackground="#047857",
            activeforeground="#FFFFFF",
            relief="flat",
            cursor="hand2",
            pady=4,
            command=self.handle_set_budget
        )
        btn_set_budget.pack(fill="x")

    def build_history_table(self, parent):
        """Treeview table displaying all recorded expenses with filtering and actions."""
        card = tk.LabelFrame(
            parent,
            text=" 📜 Expense History ",
            font=("Segoe UI", 10, "bold"),
            bg="#FFFFFF",
            fg="#1E293B",
            padx=10,
            pady=8,
            relief="solid",
            bd=1
        )
        card.pack(fill="both", expand=True)

        # Action toolbar above table
        toolbar = tk.Frame(card, bg="#FFFFFF")
        toolbar.pack(fill="x", pady=(0, 6))

        self.lbl_table_count = tk.Label(
            toolbar,
            text="Total Records: 0",
            font=("Segoe UI", 9, "italic"),
            fg="#64748B",
            bg="#FFFFFF"
        )
        self.lbl_table_count.pack(side="left")

        # Category Filter Dropdown
        filter_frame = tk.Frame(toolbar, bg="#FFFFFF")
        filter_frame.pack(side="left", padx=(16, 0))

        tk.Label(filter_frame, text="Filter:", font=("Segoe UI", 9), bg="#FFFFFF", fg="#475569").pack(side="left")
        self.filter_var = tk.StringVar(value="All")
        filter_options = ["All"] + expense_manager.CATEGORIES
        self.combo_filter = ttk.Combobox(
            filter_frame,
            values=filter_options,
            textvariable=self.filter_var,
            state="readonly",
            width=13,
            font=("Segoe UI", 9)
        )
        self.combo_filter.pack(side="left", padx=(4, 0))
        self.combo_filter.bind("<<ComboboxSelected>>", lambda e: self.refresh_history_table())

        # Buttons on right
        btn_delete = tk.Button(
            toolbar,
            text="🗑️ Delete Selected",
            font=("Segoe UI", 9, "bold"),
            bg="#EF4444",
            fg="#FFFFFF",
            activebackground="#DC2626",
            activeforeground="#FFFFFF",
            relief="flat",
            cursor="hand2",
            padx=8,
            pady=3,
            command=self.handle_delete_expense
        )
        btn_delete.pack(side="right")

        btn_export = tk.Button(
            toolbar,
            text="📥 Export Backup",
            font=("Segoe UI", 9),
            bg="#0284C7",
            fg="#FFFFFF",
            activebackground="#0369A1",
            activeforeground="#FFFFFF",
            relief="flat",
            cursor="hand2",
            padx=8,
            pady=3,
            command=self.handle_export_backup
        )
        btn_export.pack(side="right", padx=(0, 6))

        # Table & Scrollbars
        table_frame = tk.Frame(card, bg="#FFFFFF")
        table_frame.pack(fill="both", expand=True)

        columns = ("date", "name", "category", "amount")
        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse"
        )

        self.tree.heading("date", text="Date")
        self.tree.heading("name", text="Expense Name")
        self.tree.heading("category", text="Category")
        self.tree.heading("amount", text="Amount (₹)")

        self.tree.column("date", width=110, anchor="center")
        self.tree.column("name", width=220, anchor="w")
        self.tree.column("category", width=130, anchor="center")
        self.tree.column("amount", width=120, anchor="e")

        scrollbar_y = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar_y.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar_y.pack(side="right", fill="y")

    # -------------------------------------------------------------
    # TAB 2: SPENDING ANALYSIS & CHARTS
    # -------------------------------------------------------------
    def setup_analysis_tab(self):
        """Setup spending analytics cards and visual bar chart."""
        container = tk.Frame(self.tab_analysis, bg="#F8FAFC", padx=12, pady=10)
        container.pack(fill="both", expand=True)

        # Top summary row: Category stats table & actions
        top_frame = tk.Frame(container, bg="#F8FAFC")
        top_frame.pack(fill="x", pady=(0, 10))

        # Category Breakdown Box
        table_box = tk.LabelFrame(
            top_frame,
            text=" 📊 Category Breakdown ",
            font=("Segoe UI", 10, "bold"),
            bg="#FFFFFF",
            fg="#1E293B",
            padx=10,
            pady=8,
            relief="solid",
            bd=1
        )
        table_box.pack(side="left", fill="both", expand=True, padx=(0, 8))

        columns = ("category", "total", "percentage")
        self.tree_cat = ttk.Treeview(
            table_box,
            columns=columns,
            show="headings",
            height=6,
            selectmode="browse"
        )
        self.tree_cat.heading("category", text="Category")
        self.tree_cat.heading("total", text="Total Spent (₹)")
        self.tree_cat.heading("percentage", text="% of Total")

        self.tree_cat.column("category", width=130, anchor="w")
        self.tree_cat.column("total", width=120, anchor="e")
        self.tree_cat.column("percentage", width=90, anchor="center")
        self.tree_cat.pack(fill="both", expand=True)

        # Matplotlib Action Button Frame (if available)
        ctrl_box = tk.LabelFrame(
            top_frame,
            text=" 📈 Chart Options ",
            font=("Segoe UI", 10, "bold"),
            bg="#FFFFFF",
            fg="#1E293B",
            padx=12,
            pady=10,
            relief="solid",
            bd=1,
            width=240
        )
        ctrl_box.pack(side="right", fill="y")
        ctrl_box.pack_propagate(False)

        status_text = "Matplotlib: Available ✔" if MATPLOTLIB_AVAILABLE else "Matplotlib: Not installed\n(Using built-in Canvas)"
        status_color = "#059669" if MATPLOTLIB_AVAILABLE else "#64748B"
        tk.Label(ctrl_box, text=status_text, font=("Segoe UI", 8), fg=status_color, bg="#FFFFFF").pack(anchor="w", pady=(0, 8))

        if MATPLOTLIB_AVAILABLE:
            btn_mpl = tk.Button(
                ctrl_box,
                text="📊 Open Pie Chart",
                font=("Segoe UI", 9, "bold"),
                bg="#4F46E5",
                fg="#FFFFFF",
                activebackground="#4338CA",
                activeforeground="#FFFFFF",
                relief="flat",
                cursor="hand2",
                pady=4,
                command=self.show_matplotlib_popup
            )
            btn_mpl.pack(fill="x", pady=2)

        btn_refresh_chart = tk.Button(
            ctrl_box,
            text="🔄 Refresh Charts",
            font=("Segoe UI", 9),
            bg="#E2E8F0",
            fg="#1E293B",
            relief="flat",
            cursor="hand2",
            pady=4,
            command=self.refresh_analysis_view
        )
        btn_refresh_chart.pack(fill="x", pady=4)

        # Bottom Frame: Interactive Native Visual Bar Chart
        self.chart_frame = tk.LabelFrame(
            container,
            text=" 🎨 Visual Category Spending Chart ",
            font=("Segoe UI", 10, "bold"),
            bg="#FFFFFF",
            fg="#1E293B",
            padx=10,
            pady=8,
            relief="solid",
            bd=1
        )
        self.chart_frame.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(self.chart_frame, bg="#FFFFFF", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda event: self.draw_canvas_chart())

    # -------------------------------------------------------------
    # EVENT HANDLERS & USER ACTIONS
    # -------------------------------------------------------------
    def set_today_date(self):
        """Reset date entry to current date."""
        self.entry_date.delete(0, tk.END)
        self.entry_date.insert(0, datetime.now().strftime("%Y-%m-%d"))

    def clear_form_inputs(self):
        """Clear all inputs in the Add Expense form."""
        self.entry_name.delete(0, tk.END)
        self.entry_amount.delete(0, tk.END)
        self.combo_category.set(expense_manager.CATEGORIES[0])
        self.set_today_date()
        self.entry_name.focus_set()

    def handle_add_expense(self):
        """Validate, add new expense, save, and update views."""
        name = self.entry_name.get()
        amount_str = self.entry_amount.get()
        category = self.combo_category.get()
        date_str = self.entry_date.get()

        success, message, new_item = expense_manager.add_expense(
            self.expenses, name, amount_str, category, date_str
        )

        if not success:
            messagebox.showerror("Input Validation Error", message)
            return

        # Auto-save changes to CSV
        self.save_all_data()

        # Update GUI
        self.refresh_all_views()
        self.clear_form_inputs()
        messagebox.showinfo("Success", f"Expense '{new_item['name']}' of ₹{new_item['amount']:.2f} added!")

    def handle_delete_expense(self):
        """Delete currently selected row in the history table."""
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Selection Required", "Please click on a row in the Expense History table to select it for deletion.")
            return

        item_id = selected_item[0]
        row_values = self.tree.item(item_id, "values")

        # Find matching item in self.expenses (accurate even when filtered)
        target_index = None
        for idx, exp in enumerate(self.expenses):
            amt_str = f"₹ {float(exp.get('amount', 0)):,.2f}"
            if (exp.get("date") == row_values[0] and
                exp.get("name") == row_values[1] and
                exp.get("category") == row_values[2] and
                amt_str == row_values[3]):
                target_index = idx
                break

        if target_index is None:
            messagebox.showerror("Error", "Could not locate selected expense in memory.")
            return

        # Confirm deletion
        confirm = messagebox.askyesno(
            "Confirm Deletion",
            f"Are you sure you want to delete the expense:\n\n"
            f"• Name: {row_values[1]}\n"
            f"• Category: {row_values[2]}\n"
            f"• Amount: {row_values[3]}\n"
            f"• Date: {row_values[0]}"
        )
        if not confirm:
            return

        success, message, deleted_item = expense_manager.delete_expense(self.expenses, target_index)
        if success:
            self.save_all_data()
            self.refresh_all_views()
            messagebox.showinfo("Deleted", message)
        else:
            messagebox.showerror("Error", message)

    def handle_set_budget(self):
        """Set or update the monthly budget."""
        budget_str = self.entry_budget.get().replace(",", "").strip()
        try:
            val = float(budget_str)
            if val < 0:
                messagebox.showerror("Invalid Budget", "Monthly budget cannot be negative.")
                return
            self.budget = round(val, 2)
            self.save_all_data()
            self.refresh_all_views()
            messagebox.showinfo("Budget Updated", f"Monthly budget set to ₹{self.budget:.2f} successfully!")
        except ValueError:
            messagebox.showerror("Invalid Input", "Please enter a valid numeric budget amount (e.g., 5000 or 12000.50).")

    def handle_export_backup(self):
        """Export a timestamped backup copy of expenses.csv."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"expenses_backup_{timestamp}.csv"
        backup_path = os.path.join(storage.BASE_DIR, backup_filename)

        success = storage.save_expenses(self.expenses, filepath=backup_path)
        if success:
            messagebox.showinfo(
                "Backup Exported",
                f"Successfully exported backup file:\n\n{backup_filename}\n\nLocation: {backup_path}"
            )
        else:
            messagebox.showerror("Export Failed", "Failed to export backup file.")

    # -------------------------------------------------------------
    # VIEW REFRESH & DRAWING
    # -------------------------------------------------------------
    def refresh_all_views(self):
        """Refresh summary cards, table, alerts, and analytics."""
        self.refresh_dashboard_cards()
        self.refresh_alert_banner()
        self.refresh_history_table()
        self.refresh_analysis_view()

    def refresh_dashboard_cards(self):
        """Compute and update dashboard card numbers."""
        total_spent = expense_manager.calculate_total_expenses(self.expenses)
        tx_count = len(self.expenses)
        remaining = expense_manager.calculate_remaining_budget(self.budget, total_spent)
        top_cat, top_amt = expense_manager.get_top_category(self.expenses)

        # Update labels
        self.card_spent.config(text=f"₹ {total_spent:,.2f}")
        self.card_tx.config(text=f"{tx_count} record{'s' if tx_count != 1 else ''}")

        # Budget display with dynamic color
        if self.budget > 0:
            if remaining < 0:
                self.card_budget.config(
                    text=f"Exceeded by ₹ {abs(remaining):,.2f}",
                    fg="#DC2626"
                )
            else:
                self.card_budget.config(
                    text=f"₹ {remaining:,.2f}",
                    fg="#059669"
                )
        else:
            self.card_budget.config(text="Budget Not Set", fg="#64748B")

        # Top category
        if top_cat != "None":
            self.card_top_cat.config(text=f"{top_cat} (₹{top_amt:,.2f})")
        else:
            self.card_top_cat.config(text="None")

    def refresh_alert_banner(self):
        """Show or hide warning banner depending on budget limits."""
        total_spent = expense_manager.calculate_total_expenses(self.expenses)
        if self.budget > 0:
            if total_spent > self.budget:
                over = total_spent - self.budget
                self.alert_label.config(
                    text=f"⚠️ OVER BUDGET WARNING: You have spent ₹{total_spent:,.2f}, exceeding your budget of ₹{self.budget:,.2f} by ₹{over:,.2f}!"
                )
                self.alert_frame.pack(fill="x", padx=16, pady=(0, 6), before=self.notebook)
                return
            elif total_spent >= (self.budget * 0.85):
                pct = (total_spent / self.budget) * 100
                self.alert_label.config(
                    text=f"⚡ BUDGET CAUTION: You have reached {pct:.1f}% of your monthly budget limit (Spent: ₹{total_spent:,.2f} / ₹{self.budget:,.2f})."
                )
                self.alert_frame.pack(fill="x", padx=16, pady=(0, 6), before=self.notebook)
                return

        # Hide banner if within healthy budget
        self.alert_frame.pack_forget()

    def refresh_history_table(self):
        """Reload history table rows from in-memory expense list with optional category filter."""
        for item in self.tree.get_children():
            self.tree.delete(item)

        selected_cat = getattr(self, "filter_var", None)
        active_filter = selected_cat.get() if selected_cat else "All"

        visible_count = 0
        for item in self.expenses:
            cat = item.get("category", "")
            if active_filter != "All" and cat != active_filter:
                continue

            visible_count += 1
            amt_str = f"₹ {float(item.get('amount', 0)):,.2f}"
            self.tree.insert(
                "",
                "end",
                values=(item.get("date", ""), item.get("name", ""), cat, amt_str)
            )

        total_count = len(self.expenses)
        if active_filter == "All":
            self.lbl_table_count.config(text=f"Total Records: {total_count}")
        else:
            self.lbl_table_count.config(text=f"Showing: {visible_count} of {total_count} ({active_filter})")

    def refresh_analysis_view(self):
        """Update category breakdown table and draw canvas chart."""
        category_totals = expense_manager.calculate_category_totals(self.expenses)
        total_spent = expense_manager.calculate_total_expenses(self.expenses)

        # Clear existing rows in breakdown table
        for item in self.tree_cat.get_children():
            self.tree_cat.delete(item)

        for cat in expense_manager.CATEGORIES:
            amt = category_totals.get(cat, 0.0)
            pct = (amt / total_spent * 100) if total_spent > 0 else 0.0
            self.tree_cat.insert(
                "",
                "end",
                values=(cat, f"₹ {amt:,.2f}", f"{pct:.1f}%")
            )

        self.draw_canvas_chart()

    def draw_canvas_chart(self):
        """Draw an attractive, native horizontal bar chart on Tkinter Canvas."""
        self.canvas.delete("all")
        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()

        if width <= 10 or height <= 10:
            return

        category_totals = expense_manager.calculate_category_totals(self.expenses)
        total_spent = expense_manager.calculate_total_expenses(self.expenses)

        # Palette for categories
        colors = {
            "Food": "#EF4444",           # Red
            "Transport": "#3B82F6",      # Blue
            "Education": "#10B981",      # Emerald Green
            "Shopping": "#F59E0B",       # Amber
            "Entertainment": "#8B5CF6",  # Purple
            "Others": "#6B7280"          # Cool Gray
        }

        if total_spent == 0:
            self.canvas.create_text(
                width / 2,
                height / 2,
                text="No expense data available.\nAdd expenses to view the spending breakdown chart.",
                font=("Segoe UI", 11, "italic"),
                fill="#94A3B8",
                justify="center"
            )
            return

        # Draw horizontal bars
        categories = expense_manager.CATEGORIES
        num_cats = len(categories)
        margin_left = 110
        margin_right = 140
        margin_top = 25
        margin_bottom = 20

        usable_height = height - margin_top - margin_bottom
        bar_slot = usable_height / max(num_cats, 1)
        bar_height = max(16, min(28, bar_slot * 0.65))

        max_cat_amount = max(category_totals.values()) if category_totals else 1.0
        if max_cat_amount == 0:
            max_cat_amount = 1.0

        chart_width = width - margin_left - margin_right

        for i, cat in enumerate(categories):
            amt = category_totals.get(cat, 0.0)
            pct = (amt / total_spent * 100) if total_spent > 0 else 0.0

            center_y = margin_top + (i * bar_slot) + (bar_slot / 2)
            top_y = center_y - (bar_height / 2)
            bottom_y = center_y + (bar_height / 2)

            # Category Label
            self.canvas.create_text(
                margin_left - 10,
                center_y,
                text=cat,
                anchor="e",
                font=("Segoe UI", 9, "bold"),
                fill="#334155"
            )

            # Background bar (light gray track)
            self.canvas.create_rectangle(
                margin_left,
                top_y,
                margin_left + chart_width,
                bottom_y,
                fill="#F1F5F9",
                outline="#E2E8F0"
            )

            # Filled bar proportional to max category amount
            fill_width = (amt / max_cat_amount) * chart_width if max_cat_amount > 0 else 0
            if fill_width > 0:
                self.canvas.create_rectangle(
                    margin_left,
                    top_y,
                    margin_left + fill_width,
                    bottom_y,
                    fill=colors.get(cat, "#3B82F6"),
                    outline=""
                )

            # Value label at right of bar
            label_text = f"₹ {amt:,.2f} ({pct:.1f}%)"
            self.canvas.create_text(
                margin_left + chart_width + 10,
                center_y,
                text=label_text,
                anchor="w",
                font=("Segoe UI", 9),
                fill="#0F172A"
            )

    def show_matplotlib_popup(self):
        """Open a dedicated Matplotlib window showing a spending pie chart."""
        if not MATPLOTLIB_AVAILABLE:
            messagebox.showinfo("Matplotlib Info", "Matplotlib is not installed. Enjoying the native Canvas chart!")
            return

        category_totals = expense_manager.calculate_category_totals(self.expenses)
        active_cats = {k: v for k, v in category_totals.items() if v > 0}

        if not active_cats:
            messagebox.showinfo("No Data", "No expenses recorded to plot a pie chart.")
            return

        # Create popup dialog
        popup = tk.Toplevel(self.root)
        popup.title("Category Spending Distribution (Matplotlib)")
        popup.geometry("600x520")

        fig, ax = plt.subplots(figsize=(6, 5), dpi=100)
        labels = list(active_cats.keys())
        amounts = list(active_cats.values())
        colors = ["#EF4444", "#3B82F6", "#10B981", "#F59E0B", "#8B5CF6", "#6B7280"]

        wedges, texts, autotexts = ax.pie(
            amounts,
            labels=labels,
            autopct="%1.1f%%",
            startangle=140,
            colors=colors[:len(labels)],
            textprops={"fontsize": 10}
        )
        for at in autotexts:
            at.set_color("white")
            at.set_weight("bold")

        ax.set_title("Spending Breakdown by Category (₹)", fontsize=13, weight="bold", pad=15)
        fig.tight_layout()

        canvas_mpl = FigureCanvasTkAgg(fig, master=popup)
        canvas_mpl.draw()
        canvas_mpl.get_tk_widget().pack(fill="both", expand=True)


def main():
    root = tk.Tk()
    app = ExpenseTrackerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
