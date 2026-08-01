import tkinter as tk
from tkinter import ttk
import sqlite3
import importlib

DB = "realestate.db"


def connect():
    return sqlite3.connect(DB)


def get_value(query):

    conn = connect()
    cursor = conn.cursor()

    cursor.execute(query)

    result = cursor.fetchone()[0]

    conn.close()

    return result if result else 0


def open_module(module_name):

    try:

        module = importlib.import_module(
            f"views.{module_name}"
        )

    except Exception as e:

        print("Module Error:", e)

        

def open_dashboard():

    window = tk.Tk()

    window.title(
        "Real Estate Management System"
    )

    window.geometry(
        "1200x700"
    )


    # ---------------- SIDEBAR ----------------

    sidebar = tk.Frame(
        window,
        width=220,
        bg="#1f2937"
    )

    sidebar.pack(
        side="left",
        fill="y"
    )


    logo = tk.Label(
        sidebar,
        text="REAL ESTATE\nSYSTEM",
        font=("Arial",16,"bold"),
        bg="#1f2937",
        fg="white"
    )

    logo.pack(
        pady=30
    )


    menu_items = [
    ("Dashboard", None),
    ("Buildings", "buildings"),
    ("Units", "units"),
    ("Tenants", "tenants"),
    ("Bills", "bills"),
    ("Maintenance", "maintenance"),
    ("Expenses", "expenses"),
    ("Reports", "reports"),
    ("Settings", "settings")
    ]


    for text, module in menu_items:

        tk.Button(
            sidebar,
            text=text,
            width=20,
            height=2,
            command=lambda m=module: open_module(m)
            if m else None
        ).pack(
            pady=5,
            padx=10
        )



# ---------------- MAIN AREA ----------------

    main = tk.Frame(window,bg="white")
    main.pack(
            side="left",
            fill="both",
            expand=True
        )   



    header = tk.Label(
        main,
        text="Dashboard",
        font=("Arial",24,"bold"),
        bg="white"
    )

    header.pack(
        anchor="w",
        padx=30,
        pady=30
    )



    content = tk.Frame(
        main,
        bg="white"
    )

    content.pack(
        padx=30
    )


    cards = [
    ("Buildings",
        "SELECT COUNT(*) FROM buildings"),

    ("Units",
        "SELECT COUNT(*) FROM units"),

    ("Tenants",
        """
        SELECT COUNT(*)
        FROM tenants
        WHERE status='Active'
    """),

    ("Bills",
        """
        SELECT IFNULL(SUM(total),0)
        FROM bills
        WHERE status='Paid'
    """),

    ("Expenses",
        """
        SELECT IFNULL(SUM(amount),0)
        FROM expenses
        WHERE status='Paid'
    """),

    ("Profit",
        """
        SELECT
        (
        (SELECT IFNULL(SUM(total),0)
        FROM bills
        WHERE status='Paid')

        -

        (SELECT IFNULL(SUM(amount),0)
        FROM expenses
        WHERE status='Paid')
        )
    """)
    ]
        

    for i,(card,query) in enumerate(cards):

        box = tk.LabelFrame(
            content,
            text=card,
            width=200,
            height=120
        )

        box.grid(
            row=i//3,
            column=i%3,
            padx=20,
            pady=20
        )

        box.grid_propagate(False)


        tk.Label(
            box,
            text=str(get_value(query)),
            font=("Arial",25,"bold")
        ).pack(
                expand=True
        )

    # ---------------- RECENT BILLS ----------------

    recent_frame = tk.LabelFrame(
        main,
        text="Recent Bills",
        font=("Arial",12,"bold")
    )

    recent_frame.pack(
        padx=30,
        pady=20,
        fill="x"
    )


    bill_columns = (
        "Tenant",
        "Month",
        "Amount",
        "Status"
    )


    bill_table = ttk.Treeview(
        recent_frame,
        columns=bill_columns,
        show="headings",
        height=5
    )


    for col in bill_columns:

        bill_table.heading(
            col,
            text=col
        )

        bill_table.column(
            col,
            width=150
        )


    bill_table.pack(
        fill="x"
    )



def load_recent_bills():

    conn = connect()
    cursor = conn.cursor()


    cursor.execute("""
        SELECT

        tenants.tenant_name,
        bills.bill_month,
        bills.total,
        bills.status

        FROM bills

        JOIN tenants

        ON bills.tenant_id = tenants.id

        ORDER BY bills.id DESC

        LIMIT 5

    """)


    data = cursor.fetchall()


    for row in data:

        bill_table.insert(
            "",
            tk.END,
            values=row
        )


    conn.close()

    # ---------------- RECENT EXPENSES ----------------

    expense_frame = tk.LabelFrame(
        main,
        text="Recent Expenses",
        font=("Arial",12,"bold")
    )

    expense_frame.pack(
        padx=30,
        pady=10,
        fill="x"
    )


    expense_columns = (
        "Date",
        "Category",
        "Description",
        "Amount"
    )


    expense_table = ttk.Treeview(
        expense_frame,
        columns=expense_columns,
        show="headings",
        height=5
    )


    for col in expense_columns:

        expense_table.heading(
            col,
            text=col
        )

        expense_table.column(
            col,
            width=150
        )


    expense_table.pack(
        fill="x"
    )



def load_recent_expenses():

    conn = connect()
    cursor = conn.cursor()


    cursor.execute("""
        SELECT

        expense_date,
        category,
        description,
        amount

        FROM expenses

        ORDER BY id DESC

        LIMIT 5

    """)


    data = cursor.fetchall()
    print(data)


    for row in data:

        expense_table.insert(
            "",
            tk.END,
            values=row
        )


    conn.close()



    load_recent_bills()
    load_recent_expenses()
    window.mainloop()



if __name__ == "__main__":
    open_dashboard()