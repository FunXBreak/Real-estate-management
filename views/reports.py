import tkinter as tk
from tkinter import ttk
import sqlite3

DB = "realestate.db"


def connect():
    return sqlite3.connect(DB)


# ---------------- DATABASE FUNCTIONS ----------------

def get_value(query):

    conn = connect()
    cursor = conn.cursor()

    cursor.execute(query)

    value = cursor.fetchone()[0]

    conn.close()

    if value is None:
        return 0

    return value


# ---------------- SUMMARY ----------------

def load_summary():

    building_var.set(
        get_value(
            "SELECT COUNT(*) FROM buildings"
        )
    )

    unit_var.set(
        get_value(
            "SELECT COUNT(*) FROM units"
        )
    )

    occupied_var.set(
        get_value(
            """
            SELECT COUNT(*)
            FROM units
            WHERE status='Occupied'
            """
        )
    )

    vacant_var.set(
        get_value(
            """
            SELECT COUNT(*)
            FROM units
            WHERE status='Vacant'
            """
        )
    )

    tenant_var.set(
        get_value(
            """
            SELECT COUNT(*)
            FROM tenants
            WHERE status='Active'
            """
        )
    )

    income_var.set(
        get_value(
            """
            SELECT IFNULL(SUM(total),0)
            FROM bills
            WHERE status='Paid'
            """
        )
    )

    expense_var.set(
        get_value(
            """
            SELECT IFNULL(SUM(amount),0)
            FROM expenses
            WHERE status='Paid'
            """
        )
    )

    pending_bill_var.set(
        get_value(
            """
            SELECT COUNT(*)
            FROM bills
            WHERE status='Pending'
            """
        )
    )

    maintenance_var.set(
        get_value(
            """
            SELECT COUNT(*)
            FROM maintenance
            WHERE status='Open'
            """
        )
    )

    profit = (
        float(income_var.get())
        -
        float(expense_var.get())
    )

    profit_var.set(profit)


# ---------------- UI ----------------

window = tk.Tk()

window.title("Reports Dashboard")
window.geometry("1200x700")
window.configure(bg="white")


# Variables

building_var = tk.StringVar()
unit_var = tk.StringVar()
occupied_var = tk.StringVar()
vacant_var = tk.StringVar()
tenant_var = tk.StringVar()

income_var = tk.StringVar()
expense_var = tk.StringVar()
profit_var = tk.StringVar()

pending_bill_var = tk.StringVar()
maintenance_var = tk.StringVar()


title = tk.Label(
    window,
    text="Real Estate Reports Dashboard",
    font=("Arial",22,"bold"),
    bg="white"
)

title.pack(pady=20)


cards = tk.Frame(
    window,
    bg="white"
)

cards.pack()


def create_card(row, col, heading, variable):

    frame = tk.LabelFrame(
        cards,
        text=heading,
        font=("Arial",10,"bold"),
        padx=20,
        pady=20,
        width=220,
        height=110,
        bg="white"
    )

    frame.grid(
        row=row,
        column=col,
        padx=15,
        pady=15
    )

    frame.grid_propagate(False)

    tk.Label(
        frame,
        textvariable=variable,
        font=("Arial",22,"bold"),
        bg="white",
        fg="blue"
    ).pack(expand=True)


create_card(0,0,"Buildings",building_var)
create_card(0,1,"Units",unit_var)
create_card(0,2,"Occupied Units",occupied_var)
create_card(0,3,"Vacant Units",vacant_var)

create_card(1,0,"Active Tenants",tenant_var)
create_card(1,1,"Income",income_var)
create_card(1,2,"Expenses",expense_var)
create_card(1,3,"Profit",profit_var)

create_card(2,0,"Pending Bills",pending_bill_var)
create_card(2,1,"Open Maintenance",maintenance_var)


load_summary()


window.mainloop()