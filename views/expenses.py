import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import date


DB = "realestate.db"


def connect():
    return sqlite3.connect(DB)



# ---------------- LOAD BUILDINGS ----------------

def load_buildings():

    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, name
        FROM buildings
    """)

    data = cursor.fetchall()

    building_combo["values"] = [
        f"{row[0]} - {row[1]}"
        for row in data
    ]

    conn.close()



# ---------------- LOAD UNITS ----------------

def load_units(event=None):

    if building_combo.get()=="":
        return


    building_id = building_combo.get().split("-")[0].strip()


    conn = connect()
    cursor = conn.cursor()


    cursor.execute("""
        SELECT id, unit_number
        FROM units
        WHERE building_id=?
    """,
    (building_id,))


    data = cursor.fetchall()


    unit_combo["values"] = [
        f"{row[0]} - {row[1]}"
        for row in data
    ]


    conn.close()



# ---------------- LOAD TENANTS ----------------

def load_tenants(event=None):

    if unit_combo.get()=="":
        return


    unit_id = unit_combo.get().split("-")[0].strip()


    conn = connect()
    cursor = conn.cursor()


    cursor.execute("""
        SELECT id, tenant_name
        FROM tenants
        WHERE unit_id=?
        AND status='Active'
    """,
    (unit_id,))


    data = cursor.fetchall()


    tenant_combo["values"] = [
        f"{row[0]} - {row[1]}"
        for row in data
    ]


    conn.close()



# ---------------- SAVE EXPENSE ----------------

def save_expense():

    if expense_type_combo.get() == "":
        messagebox.showerror(
            "Error",
            "Select Expense Type"
        )
        return


    if category_entry.get() == "":
        messagebox.showerror(
            "Error",
            "Enter Category"
        )
        return


    if amount_entry.get() == "":
        messagebox.showerror(
            "Error",
            "Enter Amount"
        )
        return



    building_id = None
    unit_id = None
    tenant_id = None



    if building_combo.get():

        building_id = (
            building_combo.get()
            .split("-")[0]
            .strip()
        )


    if unit_combo.get():

        unit_id = (
            unit_combo.get()
            .split("-")[0]
            .strip()
        )


    if tenant_combo.get():

        tenant_id = (
            tenant_combo.get()
            .split("-")[0]
            .strip()
        )



    conn = connect()
    cursor = conn.cursor()



    cursor.execute("""
        INSERT INTO expenses(

            expense_date,
            expense_type,
            building_id,
            unit_id,
            tenant_id,
            category,
            description,
            amount,
            status,
            payment_date,
            attachment

        )

        VALUES(?,?,?,?,?,?,?,?,?,?,?)

    """,

    (
        date.today().strftime("%d-%m-%y"),
        expense_type_combo.get(),
        building_id,
        unit_id,
        tenant_id,
        category_entry.get(),
        description_entry.get(),
        amount_entry.get(),
        status_combo.get(),
        payment_date_entry.get(),
        ""
    ))

    conn.commit()
    conn.close()



    messagebox.showinfo(
        "Success",
        "Expense Saved Successfully"
    )


    load_expenses()



# ---------------- LOAD EXPENSES ----------------

def load_expenses():

    for row in expense_table.get_children():
        expense_table.delete(row)


    conn = connect()
    cursor = conn.cursor()


    cursor.execute("""
        SELECT

        id,
        expense_date,
        expense_type,
        category,
        description,
        amount,
        status

        FROM expenses

        ORDER BY id DESC

    """)


    data = cursor.fetchall()


    for row in data:

        expense_table.insert(
            "",
            tk.END,
            values=row
        )


    conn.close()



# ---------------- SELECT EXPENSE ----------------

selected_expense = None


def select_expense(event):

    global selected_expense


    row = expense_table.focus()


    if row:

        data = expense_table.item(row)["values"]

        selected_expense = data[0]



# ---------------- UPDATE EXPENSE ----------------

def update_expense():

    if selected_expense is None:

        messagebox.showerror(
            "Error",
            "Select Expense First"
        )

        return



    conn = connect()
    cursor = conn.cursor()



    cursor.execute("""
        UPDATE expenses

        SET

        category=?,
        description=?,
        amount=?,
        status=?

        WHERE id=?

    """,

    (
        category_entry.get(),
        description_entry.get(),
        amount_entry.get(),
        status_combo.get(),
        selected_expense
    ))

    conn.commit()
    conn.close()



    messagebox.showinfo(
        "Success",
        "Expense Updated"
    )


    load_expenses()



# ---------------- DELETE EXPENSE ----------------

def delete_expense():

    if selected_expense is None:

        messagebox.showerror(
            "Error",
            "Select Expense First"
        )

        return



    answer = messagebox.askyesno(
        "Confirm",
        "Delete this expense?"
    )


    if answer:

        conn = connect()

        cursor = conn.cursor()


        cursor.execute(
            "DELETE FROM expenses WHERE id=?",
            (selected_expense,)
        )


        conn.commit()

        conn.close()



        messagebox.showinfo(
            "Success",
            "Expense Deleted"
        )


        load_expenses()



# ---------------- UI ----------------

window = tk.Tk()

window.title("Expense Management")
window.geometry("1100x700")


title = tk.Label(
    window,
    text="Expense Management",
    font=("Arial",20,"bold")
)

title.pack(pady=10)



# Expense Type

tk.Label(
    window,
    text="Expense Type"
).pack()


expense_type_combo = ttk.Combobox(
    window,
    values=[
        "Building",
        "Unit",
        "Tenant",
        "General"
    ],
    width=35
)

expense_type_combo.pack()



# Building

tk.Label(
    window,
    text="Building"
).pack()


building_combo = ttk.Combobox(
    window,
    width=35
)

building_combo.pack()


building_combo.bind(
    "<<ComboboxSelected>>",
    load_units
)



# Unit

tk.Label(
    window,
    text="Unit"
).pack()


unit_combo = ttk.Combobox(
    window,
    width=35
)

unit_combo.pack()


unit_combo.bind(
    "<<ComboboxSelected>>",
    load_tenants
)



# Tenant

tk.Label(
    window,
    text="Tenant"
).pack()


tenant_combo = ttk.Combobox(
    window,
    width=35
)

tenant_combo.pack()



# Category

tk.Label(
    window,
    text="Category"
).pack()


category_entry = tk.Entry(
    window,
    width=38
)

category_entry.pack()



# Description

tk.Label(
    window,
    text="Description"
).pack()


description_entry = tk.Entry(
    window,
    width=38
)

description_entry.pack()



# Amount

tk.Label(
    window,
    text="Amount"
).pack()


amount_entry = tk.Entry(
    window,
    width=38
)

amount_entry.pack()



# Status

tk.Label(
    window,
    text="Status"
).pack()


status_combo = ttk.Combobox(
    window,
    values=[
        "Paid",
        "Pending"
    ],
    width=35
)

status_combo.pack()

status_combo.set("Paid")



# Payment Date

tk.Label(
    window,
    text="Payment Date"
).pack()


payment_date_entry = tk.Entry(
    window,
    width=38
)

payment_date_entry.pack()



# Buttons

tk.Button(
    window,
    text="Save Expense",
    command=save_expense
).pack(pady=5)



tk.Button(
    window,
    text="Update",
    command=update_expense
).pack(pady=5)



tk.Button(
    window,
    text="Delete",
    command=delete_expense
).pack(pady=5)




# ---------------- TABLE ----------------


columns = (

    "ID",
    "Date",
    "Type",
    "Category",
    "Description",
    "Amount",
    "Status"

)



expense_table = ttk.Treeview(
    window,
    columns=columns,
    show="headings"
)



for col in columns:

    expense_table.heading(
        col,
        text=col
    )

    expense_table.column(
        col,
        width=120
    )


expense_table.pack(
    pady=20,
    fill="both",
    expand=True
)



expense_table.bind(
    "<ButtonRelease-1>",
    select_expense
)



# Load Data

load_buildings()

load_expenses()



window.mainloop()