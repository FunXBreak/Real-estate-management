import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import date


DB = "realestate.db"


def connect():
    return sqlite3.connect(DB)


# ---------------- LOAD TENANTS ----------------

def load_tenants():

    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, tenant_name
        FROM tenants
        WHERE status='Active'
    """)

    data = cursor.fetchall()

    tenant_combo["values"] = [
        f"{row[0]} - {row[1]}"
        for row in data
    ]

    conn.close()



# ---------------- LOAD TENANT DETAILS ----------------

def load_tenant_details(event=None):

    if tenant_combo.get() == "":
        return

    tenant_id = tenant_combo.get().split("-")[0].strip()


    conn = connect()
    cursor = conn.cursor()


    cursor.execute("""
        SELECT 
            tenants.monthly_rent,
            buildings.name,
            units.unit_number

        FROM tenants

        JOIN buildings
        ON tenants.building_id = buildings.id

        JOIN units
        ON tenants.unit_id = units.id

        WHERE tenants.id=?
    """,(tenant_id,))


    data = cursor.fetchone()


    if data:

        rent_entry.delete(0,tk.END)
        rent_entry.insert(0,data[0])

        building_label.config(
            text="Building : " + data[1]
        )

        unit_label.config(
            text="Unit : " + data[2]
        )


    conn.close()



# ---------------- LOAD MAINTENANCE ----------------

def get_maintenance_amount(tenant_id):

    conn = connect()
    cursor = conn.cursor()


    cursor.execute("""
        SELECT SUM(cost)

        FROM maintenance

        WHERE tenant_id=?

        AND charge_to='Tenant'

        AND status='Completed'

        AND billed=0

    """,(tenant_id,))


    result = cursor.fetchone()

    conn.close()


    if result[0]:
        return result[0]

    return 0



# ---------------- CALCULATE TOTAL ----------------

def calculate_total():

    try:
        rent = float(rent_entry.get() or 0)
        utilities = float(utilities_entry.get() or 0)

    except:
        messagebox.showerror(
            "Error",
            "Enter valid amount"
        )
        return


    tenant_id = tenant_combo.get().split("-")[0].strip()

    maintenance = get_maintenance_amount(
        tenant_id
    )


    maintenance_entry.config(
        state="normal"
    )

    maintenance_entry.delete(
        0,
        tk.END
    )

    maintenance_entry.insert(
        0,
        maintenance
    )

    maintenance_entry.config(
        state="readonly"
    )


    total = rent + utilities + maintenance


    total_entry.config(
        state="normal"
    )

    total_entry.delete(
        0,
        tk.END
    )

    total_entry.insert(
        0,
        total
    )

    total_entry.config(
        state="readonly"
    )



# ---------------- CHECK DUPLICATE BILL ----------------

def check_duplicate_bill(
        tenant_id,
        month):

    conn = connect()
    cursor = conn.cursor()


    cursor.execute("""
        SELECT id
        FROM bills
        WHERE tenant_id=?
        AND bill_month=?

    """,
    (
        tenant_id,
        month
    ))


    result = cursor.fetchone()

    conn.close()


    return result



# ---------------- SAVE BILL ----------------

def save_bill():

    if tenant_combo.get()=="":
        messagebox.showerror(
            "Error",
            "Select Tenant"
        )
        return


    tenant_id = tenant_combo.get().split("-")[0].strip()


    month = month_entry.get()


    if check_duplicate_bill(
        tenant_id,
        month
    ):

        messagebox.showerror(
            "Error",
            "This month's bill already exists"
        )

        return



    conn = connect()
    cursor = conn.cursor()


    cursor.execute("""
        INSERT INTO bills(
            tenant_id,
            bill_month,
            rent,
            utilities,
            maintenance,
            total,
            status,
            payment_date,
            receipt_number
        )

        VALUES(?,?,?,?,?,?,?,?,?)

    """,
    (
        tenant_id,
        month,
        rent_entry.get(),
        utilities_entry.get(),
        maintenance_entry.get(),
        total_entry.get(),
        status_combo.get(),
        payment_date_entry.get(),
        "RCP-"+date.today().strftime("%Y%m%d%H%M%S")
    ))


    # Mark maintenance as billed

    cursor.execute("""
        UPDATE maintenance

        SET billed=1

        WHERE tenant_id=?

        AND charge_to='Tenant'

        AND status='Completed'

        AND billed=0

    """,
    (tenant_id,))


    conn.commit()
    conn.close()


    messagebox.showinfo(
        "Success",
        "Bill Generated Successfully"
    )


    load_bills()



# ---------------- LOAD BILLS TABLE ----------------

def load_bills():

    for row in bill_table.get_children():
        bill_table.delete(row)


    conn = connect()
    cursor = conn.cursor()


    cursor.execute("""
        SELECT

        bills.id,
        tenants.tenant_name,
        bills.bill_month,
        bills.rent,
        bills.utilities,
        bills.maintenance,
        bills.total,
        bills.status,
        bills.receipt_number


        FROM bills


        JOIN tenants

        ON bills.tenant_id = tenants.id

        ORDER BY bills.id DESC

    """)


    data = cursor.fetchall()


    for row in data:

        bill_table.insert(
            "",
            tk.END,
            values=row
        )


    conn.close()



# ---------------- SELECT BILL ----------------

selected_bill = None


def select_bill(event):

    global selected_bill

    row = bill_table.focus()

    if row:

        data = bill_table.item(row)["values"]

        selected_bill = data[0]

        status_combo.set(
            data[7]
        )



# ---------------- UPDATE BILL STATUS ----------------

def update_bill():

    if selected_bill is None:

        messagebox.showerror(
            "Error",
            "Select Bill First"
        )

        return


    conn = connect()
    cursor = conn.cursor()


    cursor.execute("""
        UPDATE bills

        SET status=?

        WHERE id=?

    """,
    (
        status_combo.get(),
        selected_bill
    ))


    conn.commit()
    conn.close()


    messagebox.showinfo(
        "Success",
        "Bill Updated"
    )


    load_bills()



# ---------------- DELETE BILL ----------------

def delete_bill():

    if selected_bill is None:

        messagebox.showerror(
            "Error",
            "Select Bill First"
        )

        return


    answer = messagebox.askyesno(
        "Confirm",
        "Delete this bill?"
    )


    if answer:

        conn = connect()
        cursor = conn.cursor()


        cursor.execute(
            "DELETE FROM bills WHERE id=?",
            (selected_bill,)
        )


        conn.commit()
        conn.close()


        messagebox.showinfo(
            "Success",
            "Bill Deleted"
        )


        load_bills()



# ---------------- UI ----------------

window = tk.Tk()

window.title("Monthly Bills Management")
window.geometry("1100x750")


title = tk.Label(
    window,
    text="Monthly Bills Management",
    font=("Arial",18,"bold")
)

title.pack(pady=10)



# Tenant

tk.Label(
    window,
    text="Tenant"
).pack()

tenant_combo = ttk.Combobox(
    window,
    width=40
)

tenant_combo.pack()

tenant_combo.bind(
    "<<ComboboxSelected>>",
    load_tenant_details
)



# Auto Details

building_label = tk.Label(
    window,
    text="Building : "
)

building_label.pack()


unit_label = tk.Label(
    window,
    text="Unit : "
)

unit_label.pack()



# Month

tk.Label(
    window,
    text="Bill Month"
).pack()

month_entry = tk.Entry(
    window,
    width=40
)

month_entry.pack()



# Rent

tk.Label(
    window,
    text="Rent"
).pack()

rent_entry = tk.Entry(
    window,
    width=40
)

rent_entry.pack()



# Utilities

tk.Label(
    window,
    text="Utilities (Water + Electricity)"
).pack()


utilities_entry = tk.Entry(
    window,
    width=40
)

utilities_entry.pack()



# Maintenance

tk.Label(
    window,
    text="Maintenance"
).pack()


maintenance_entry = tk.Entry(
    window,
    width=40,
    state="readonly"
)

maintenance_entry.pack()



# Total

tk.Label(
    window,
    text="Total"
).pack()


total_entry = tk.Entry(
    window,
    width=40,
    state="readonly"
)

total_entry.pack()



# Status

tk.Label(
    window,
    text="Status"
).pack()


status_combo = ttk.Combobox(
    window,
    values=[
        "Pending",
        "Paid"
    ],
    width=37
)

status_combo.pack()

status_combo.set("Pending")



# Payment Date

tk.Label(
    window,
    text="Payment Date"
).pack()


payment_date_entry = tk.Entry(
    window,
    width=40
)

payment_date_entry.pack()



# Buttons

tk.Button(
    window,
    text="Calculate Total",
    command=calculate_total
).pack(pady=5)


tk.Button(
    window,
    text="Generate Bill",
    command=save_bill
).pack(pady=5)


tk.Button(
    window,
    text="Update Bill",
    command=update_bill
).pack(pady=5)


tk.Button(
    window,
    text="Delete Bill",
    command=delete_bill
).pack(pady=5)



# ---------------- BILL TABLE ----------------


columns = (
    "ID",
    "Tenant",
    "Month",
    "Rent",
    "Utilities",
    "Maintenance",
    "Total",
    "Status",
    "Receipt"
)


bill_table = ttk.Treeview(
    window,
    columns=columns,
    show="headings"
)


for col in columns:

    bill_table.heading(
        col,
        text=col
    )

    bill_table.column(
        col,
        width=110
    )


bill_table.pack(
    pady=20,
    fill="both",
    expand=True
)


bill_table.bind(
    "<ButtonRelease-1>",
    select_bill
)



# Load Data

load_tenants()

load_bills()



window.mainloop()