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

# ---------------- GET COUNTS ----------------

def get_count(query):

    conn = connect()
    cursor = conn.cursor()

    cursor.execute(query)

    result = cursor.fetchone()[0]

    conn.close()

    return result


# -------------open modules -----------------

def open_module(module_name):
    try:
        module = importlib.import_module(
            f"views.{module_name}"
        )
        
    except Exception as e:
        print("Module Error:", e)

# ---------------- OPEN DASHBOARD ----------------

def open_dashboard():

    window = tk.Tk()

    window.title("Real Estate Dashboard")
    window.geometry("1000x650")


    title = tk.Label(
        window,
        text="Real Estate Management Dashboard",
        font=("Arial",20,"bold")
    )

    title.pack(pady=20)



    # Cards Frame

    frame = tk.Frame(window)
    frame.pack(pady=20)



    buildings = get_count(
        "SELECT COUNT(*) FROM buildings"
    )


    units = get_count(
        "SELECT COUNT(*) FROM units"
    )


    occupied = get_count(
        """
        SELECT COUNT(*)
        FROM units
        WHERE status='Occupied'
        """
    )


    vacant = get_count(
        """
        SELECT COUNT(*)
        FROM units
        WHERE status='Vacant'
        """
    )


    tenants = get_count(
        """
        SELECT COUNT(*)
        FROM tenants
        WHERE status='Active'
        """
    )


    pending = get_count(
        """
        SELECT COUNT(*)
        FROM bills
        WHERE status='Pending'
        """
    )


    cards = [
        ("Buildings","SELECT COUNT(*) FROM buildings"),

        ("Units","SELECT COUNT(*) FROM units"),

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



    # Menu Buttons

    menu = tk.Frame(window)
    menu.pack(pady=30)



    buttons = [
        ("Buildings","buildings"),
        ("Units","units"),
        ("Tenants","tenants"),
        ("Maintenance","maintenance"),
        ("Bills","bills")
    ]



    for text,module in buttons:

        tk.Button(
            menu,
            text=text,
            width=20,
            height=2,
            command=lambda m=module:open_module(m)
        ).pack(
            pady=5
        )



    window.mainloop()