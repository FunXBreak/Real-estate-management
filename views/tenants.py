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


# ---------------- LOAD VACANT UNITS ----------------

def load_units(event=None):

    if building_combo.get() == "":
        return

    building_id = building_combo.get().split("-")[0].strip()

    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, unit_number
        FROM units
        WHERE building_id=? 
        AND status='Vacant'
    """, (building_id,))

    data = cursor.fetchall()

    unit_combo["values"] = [
        f"{row[0]} - {row[1]}" for row in data
    ]

    conn.close()


# ---------------- SAVE TENANT ----------------

def save_tenant():

    if entry_name.get() == "" or unit_combo.get() == "":
        messagebox.showerror(
            "Error",
            "Tenant Name and Unit Required"
        )
        return

    building_id = building_combo.get().split("-")[0].strip()
    unit_id = unit_combo.get().split("-")[0].strip()

    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO tenants(
            building_id,
            unit_id,
            tenant_name,
            phone,
            monthly_rent,
            advance_amount,
            move_in_date,
            status
        )
        VALUES(?,?,?,?,?,?,?,?)
    """,
    (
        building_id,
        unit_id,
        entry_name.get(),
        entry_phone.get(),
        entry_rent.get(),
        entry_advance.get(),
        entry_date.get(),
        "Active"
    ))


    # Unit occupied
    cursor.execute("""
        UPDATE units
        SET status='Occupied'
        WHERE id=?
    """,(unit_id,))


    conn.commit()
    conn.close()


    messagebox.showinfo(
        "Success",
        "Tenant Added Successfully"
    )


    clear_form()
    load_tenants()
    load_units()



# ---------------- LOAD TENANTS ----------------

def load_tenants():
    
    for row in table.get_children():
        table.delete(row)

    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
        tenants.id,
        buildings.name,
        units.unit_number,
        tenants.tenant_name,
        tenants.phone,
        tenants.monthly_rent,
        tenants.status

        FROM tenants

        JOIN buildings
        ON tenants.building_id = buildings.id

        JOIN units
        ON tenants.unit_id = units.id

    """)

    data = cursor.fetchall()

    for row in data:
        table.insert(
            "",
            tk.END,
            values=row
        )
    conn.close()
    clear_form()

def select_tenant(event):

    selected = table.focus()

    if selected:
        data = table.item(selected)["values"]

        selected_id.set(data[0])

        entry_name.delete(0, tk.END)
        entry_name.insert(0, data[3])

        entry_phone.delete(0, tk.END)
        entry_phone.insert(0, data[4])

        entry_rent.delete(0, tk.END)
        entry_rent.insert(0, data[5])

def update_tenant():

    if selected_id.get()=="":
        messagebox.showerror(
            "Error",
            "Select Tenant First"
        )
        return

    conn=connect()
    cursor=conn.cursor()

    cursor.execute("""
        UPDATE tenants
        SET tenant_name=?,
            phone=?,
            monthly_rent=?
        WHERE id=?
    """,
    (
        entry_name.get(),
        entry_phone.get(),
        entry_rent.get(),
        selected_id.get()
    ))

    conn.commit()
    conn.close()

    load_tenants()
    messagebox.showinfo(
        "Success",
        "Tenant Updated"
    )
    clear_form()
    

def delete_tenant():

    if selected_id.get()=="":
        messagebox.showerror(
            "Error",
            "Select Tenant First"
        )
        return

    conn=connect()
    cursor=conn.cursor()

    cursor.execute(
        "DELETE FROM tenants WHERE id=?",
        (selected_id.get(),)
    )

    conn.commit()
    conn.close()

    load_tenants()
    messagebox.showinfo(
        "Success",
        "Tenant Deleted"
    )
    clear_form()
    
def move_out_tenant():

    if selected_id.get() == "":
        messagebox.showerror(
            "Error",
            "Select Tenant First"
        )
        return

    conn = connect()
    cursor = conn.cursor()

    # Tenant inactive
    cursor.execute("""
        UPDATE tenants
        SET status='Inactive'
        WHERE id=?
    """,
    (selected_id.get(),))


    # Unit vacant karna
    cursor.execute("""
        UPDATE units
        SET status='Vacant'
        WHERE id=(
            SELECT unit_id
            FROM tenants
            WHERE id=?
        )
    """,
    (selected_id.get(),))


    conn.commit()
    conn.close()

    messagebox.showinfo(
        "Success",
        "Tenant Moved Out Successfully"
    )
    clear_form()

    load_tenants()


def clear_form():

    entry_name.delete(0,tk.END)
    entry_phone.delete(0,tk.END)
    entry_rent.delete(0,tk.END)
    entry_advance.delete(0,tk.END)
    entry_date.delete(0,tk.END)
    building_combo.set == ""
    unit_combo.set == ""



# ---------------- UI ----------------

window = tk.Tk()
selected_id = tk.StringVar()

window.title("Tenant Management")
window.geometry("950x650")


tk.Label(
    window,
    text="Tenant Management",
    font=("Arial",18,"bold")
).pack(pady=10)



tk.Label(window,text="Building").pack()

building_combo = ttk.Combobox(
    window,
    width=40
)

building_combo.pack()

building_combo.bind(
    "<<ComboboxSelected>>",
    load_units
)



tk.Label(window,text="Unit").pack()

unit_combo = ttk.Combobox(
    window,
    width=40
)

unit_combo.pack()



tk.Label(window,text="Tenant Name").pack()

entry_name=tk.Entry(window,width=40)
entry_name.pack()



tk.Label(window,text="Phone").pack()

entry_phone=tk.Entry(window,width=40)
entry_phone.pack()



tk.Label(window,text="Monthly Rent").pack()

entry_rent=tk.Entry(window,width=40)
entry_rent.pack()



tk.Label(window,text="Advance").pack()

entry_advance=tk.Entry(window,width=40)
entry_advance.pack()



tk.Label(window,text="Move In Date").pack()

entry_date=tk.Entry(window,width=40)
entry_date.pack()



tk.Button(
    window,
    text="Save Tenant",
    command=save_tenant
).pack(pady=10)

tk.Button(
    window,
    text="Update Tenant",
    command=update_tenant
).pack(pady=5)


tk.Button(
    window,
    text="Delete Tenant",
    command=delete_tenant
).pack(pady=5)

tk.Button(
    window,
    text="Move Out",
    command=move_out_tenant
).pack(pady=15)

# TABLE

columns=(
    "ID",
    "Building",
    "Unit",
    "Tenant",
    "Phone",
    "Rent",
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

table.bind("<ButtonRelease-1>",select_tenant)



load_buildings()
load_tenants()


window.mainloop()