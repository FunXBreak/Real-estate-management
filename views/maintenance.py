import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3


DB = "realestate.db"


def connect():
    return sqlite3.connect(DB)


# ---------------- LOAD BUILDINGS ----------------

def load_buildings():

    conn = connect()
    cursor = conn.cursor()

    cursor.execute("SELECT id, name FROM buildings")

    data = cursor.fetchall()

    building_combo["values"] = [
        f"{row[0]} - {row[1]}" for row in data
    ]

    conn.close()



# ---------------- LOAD UNITS ----------------

def load_units(event=None):

    if building_combo.get() == "":
        return

    building_id = building_combo.get().split("-")[0].strip()

    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, unit_number
        FROM units
        WHERE building_id=? AND status='Occupied'
    """,(building_id,))


    data = cursor.fetchall()

    unit_combo["values"] = [
        f"{row[0]} - {row[1]}" for row in data
    ]

    conn.close()



# ---------------- LOAD TENANTS ----------------

def load_tenants(event=None):

    if unit_combo.get() == "":
        return

    unit_id = unit_combo.get().split("-")[0].strip()


    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, tenant_name
        FROM tenants
        WHERE unit_id=? AND status='Active'
    """,(unit_id,))


    data = cursor.fetchall()


    tenant_combo["values"] = [
        f"{row[0]} - {row[1]}" for row in data
    ]

    conn.close()



# ---------------- SAVE MAINTENANCE ----------------

def save_maintenance():

    if complaint_entry.get()=="":
        messagebox.showerror(
            "Error",
            "Complaint required"
        )
        return


    building_id = building_combo.get().split("-")[0].strip()
    unit_id = unit_combo.get().split("-")[0].strip()
    tenant_id = tenant_combo.get().split("-")[0].strip()


    conn = connect()
    cursor = conn.cursor()


    cursor.execute("""
        INSERT INTO maintenance(
            tenant_id,
            building_id,
            unit_id,
            complaint_date,
            complaint,
            cost,
            charge_to,
            status
        )
        VALUES(?,?,?,?,?,?,?,?)
    """,
    (
        tenant_id,
        building_id,
        unit_id,
        date_entry.get(),
        complaint_entry.get(),
        cost_entry.get(),
        charge_combo.get(),
        status_combo.get()
    ))


    conn.commit()
    conn.close()


    messagebox.showinfo(
        "Success",
        "Maintenance Saved"
    )


    load_maintenance()



# ---------------- LOAD TABLE ----------------

def load_maintenance():

    for row in table.get_children():
        table.delete(row)


    conn = connect()
    cursor = conn.cursor()


    cursor.execute("""
        SELECT
        maintenance.id,
        buildings.name,
        units.unit_number,
        tenants.tenant_name,
        maintenance.complaint,
        maintenance.cost,
        maintenance.charge_to,
        maintenance.status

        FROM maintenance

        JOIN buildings
        ON maintenance.building_id=buildings.id

        JOIN units
        ON maintenance.unit_id=units.id

        JOIN tenants
        ON maintenance.tenant_id=tenants.id

    """)


    data = cursor.fetchall()


    for row in data:
        table.insert(
            "",
            tk.END,
            values=row
        )


    conn.close()



# ---------------- UI ----------------

window = tk.Tk()

window.title("Maintenance Management")
window.geometry("1000x700")


tk.Label(
    window,
    text="Maintenance Management",
    font=("Arial",18,"bold")
).pack(pady=10)



tk.Label(window,text="Building").pack()

building_combo=ttk.Combobox(
    window,
    width=40
)
building_combo.pack()

building_combo.bind(
    "<<ComboboxSelected>>",
    load_units
)



tk.Label(window,text="Unit").pack()

unit_combo=ttk.Combobox(
    window,
    width=40
)
unit_combo.pack()

unit_combo.bind(
    "<<ComboboxSelected>>",
    load_tenants
)



tk.Label(window,text="Tenant").pack()

tenant_combo=ttk.Combobox(
    window,
    width=40
)
tenant_combo.pack()



tk.Label(window,text="Date").pack()

date_entry=tk.Entry(window,width=40)
date_entry.pack()



tk.Label(window,text="Complaint").pack()

complaint_entry=tk.Entry(window,width=40)
complaint_entry.pack()



tk.Label(window,text="Cost").pack()

cost_entry=tk.Entry(window,width=40)
cost_entry.pack()



tk.Label(window,text="Charge To").pack()

charge_combo=ttk.Combobox(
    window,
    values=[
        "Tenant",
        "Owner"
    ],
    width=37
)

charge_combo.pack()



tk.Label(window,text="Status").pack()

status_combo=ttk.Combobox(
    window,
    values=[
        "Open",
        "In Progress",
        "Completed"
    ],
    width=37
)

status_combo.pack()



tk.Button(
    window,
    text="Save Maintenance",
    command=save_maintenance
).pack(pady=10)



# TABLE

columns=(
    "ID",
    "Building",
    "Unit",
    "Tenant",
    "Complaint",
    "Cost",
    "Charge",
    "Status"
)

table=ttk.Treeview(
    window,
    columns=columns,
    show="headings"
)

for col in columns:
    table.heading(col,text=col)
    table.column(col,width=120)

table.pack(pady=20)



load_buildings()
load_maintenance()


window.mainloop()