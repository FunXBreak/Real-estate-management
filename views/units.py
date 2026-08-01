import tkinter as tk
import sqlite3
from tkinter import ttk, messagebox

window = tk.Tk()
window.title("Unit Management")
window.geometry("800x600")


tk.Label(window, text="Unit Management", font=("cambria",18,"bold italic")).pack(pady=10)

#Building
tk.Label(window, text="Building").pack()
building_combo = ttk.Combobox(window, width=40)
building_combo.pack()

#Unit Number
tk.Label(window, text="Unit Number").pack()
entry_unit = tk.Entry(window)
entry_unit.pack()

#Floor
tk.Label(window, text="Floor").pack()
entry_floor = tk.Entry(window)
entry_floor.pack()

#Type
tk.Label(window, text="Type").pack()
entry_type = tk.Entry(window)
entry_type.pack()

#Rent
tk.Label(window, text="Rent").pack()
entry_rent = tk.Entry(window)
entry_rent.pack()

#Status
tk.Label(window, text="Status").pack()
status_combo = ttk.Combobox(window, values=["Vacant","Occupied"])
status_combo.pack()


def load_buildings():
    conn = sqlite3.connect("realestate.db")
    cursor = conn.cursor()

    cursor.execute("SELECT id, name FROM buildings")
    buildings = cursor.fetchall()
    conn.close()
    building_combo["values"] = [f"{b[0]} - {b[1]}" for b in buildings]


def save_unit():

    building = building_combo.get()
    unit_number = entry_unit.get()
    floor = entry_floor.get()
    unit_type = entry_type.get()
    rent = entry_rent.get()
    status = status_combo.get()

    if building == "" or unit_number == "":
        messagebox.showerror("Error", "Building and Unit Number Required")
        return
    
    #remove building ID
    building_id = building.split("-")[0].strip()

    #save in database tables
    conn = sqlite3.connect("realestate.db")
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO units(
            building_id, 
            unit_number, 
            floor, 
            type, 
            rent, 
            status
            )
            VALUES(?,?,?,?,?,?)
        """,
        (
            building_id, 
            unit_number, 
            floor, 
            unit_type, 
            rent, 
            status
        ))
    conn.commit()
    conn.close()
    load_units()
    messagebox.showinfo("Success","Unit Saved Successfully")

    building_combo.set("")
    entry_unit.delete(0, tk.END)
    entry_floor.delete(0, tk.END)
    entry_type.delete(0, tk.END)
    entry_rent.delete(0, tk.END)
    status_combo.set("")
    building_combo.focus()

tk.Button(window,text="Save", command=save_unit).pack(pady=15)

columns = ("Building", "Unit", "Floor", "Type", "Rent","Status")
table = ttk.Treeview(window, columns=columns, show="headings",height=8)
for col in columns:
    table.heading(col, text=col)
    table.column(col, width=100)
table.pack(pady=20)

def load_units():
    for row in table.get_children():
        table.delete(row)
    
    conn = sqlite3.connect("realestate.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            buildings.name,
            units.unit_number,
            units.floor,
            units.type,
            units.rent,
            units.status
        FROM units
        JOIN buildings
        ON units.building_id = buildings.id
    """) 
    rows = cursor.fetchall()

    for row in rows:
        table.insert("", tk.END, values=row)

    conn.close()


load_units()
load_buildings()
window.mainloop()