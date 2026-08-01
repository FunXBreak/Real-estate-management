import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3


#Loading Buildings
def load_buildings():
    conn = sqlite3.connect("realestate.db")
    cursor = conn.cursor()

    cursor.execute("SELECT id, name FROM buildings")
    buildings = cursor.fetchall()
    building_combo["values"] = [f"{b[0]} - {b[1]}" for b in buildings]

    conn.close()


#Loading Vacant Units
def load_units(event=None):
    building = building_combo.get()
    if building == "":
        return
    building_id = building.split(" - ")[0]
    
    conn = sqlite3.connect("realestate.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, unit_number FROM units
        WHERE building_id=? AND status='Vacant'
    """, (building_id,))
    units = cursor.fetchall()
    units_combo["values"] = [f"{u[1]}" for u in units]

    conn.close()

#fill all details
#def fill():
    
#Save Tenants
def save_tenants():
    
    building_id = building_combo.get().split(" - ")[0]
    unit_id = units_combo.get().split(" - ")[0]

    conn = sqlite3.connect("realestate.db")
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT INTO tenants(
            building_id,
            unit_id,
            tenant_name,
            phone,
            email,
            id_number,
            monthly_rent,
            advance_amount,
            move_in_date, status
        ) VALUES(?,?,?,?,?,?,?,?,?,?)
    """,
        (
            building_id,
            unit_id,
            entry_name.get(),
            entry_phone.get(),
            entry_email.get(),
            entry_id.get(),
            entry_rent.get(),
            entry_advance.get(),
            entry_date.get(),
            "Active"
        ))

    #Change unit from vacant to occupied
    cursor.execute("""
        UPDATE units
        SET status='Occupied'
        WHERE id=?
    """,(unit_id,))
    print(unit_id, "hi")

    conn.commit()
    conn.close()

    #clear_form()
    load_units()
    #load_tenants()




window = tk.Tk()
window.title("Tenant Management")
window.geometry("900x700")

tk.Label(window, text = "Tenant Management",font = ("cambria",18,"bold italic")).pack(pady = 10)

#Building
tk.Label(window, text = "Building").pack()
building_combo = ttk.Combobox(window, width=40)
building_combo.pack()

building_combo.bind("<<ComboboxSelected>>", load_units)

#Unit
tk.Label(window, text = "Units").pack()
units_combo = ttk.Combobox(window, width=40)
units_combo.pack()

#Tenants
tk.Label(window, text="Tenant Name").pack()
entry_name = tk.Entry(window, width=44)
entry_name.pack()

#Phone
tk.Label(window, text="Phone No.").pack()
entry_phone = tk.Entry(window, width=44)
entry_phone.pack()

#Email
tk.Label(window, text="Email Id").pack()
entry_email = tk.Entry(window, width=44)
entry_email.pack()

#EID
tk.Label(window, text="EID").pack()
entry_id = tk.Entry(window, width=44)
entry_id.pack()

#Monthly Rent
tk.Label(window, text = "Monthly Rent").pack()
entry_rent = tk.Entry(window, width = 44)
entry_rent.pack()

#Advance Amount
tk.Label(window, text = "Advance Amount").pack()
entry_advance = tk.Entry(window, width=44)
entry_advance.pack()

#Move In Date
tk.Label(window, text="Move In Date").pack()
entry_date = tk.Entry(window, width = 44)
entry_date.pack()

tk.Button(window, text="Save Tenant", width=20, command=save_tenants).pack(pady=20)


load_buildings()
#load_tenants()


window.mainloop()