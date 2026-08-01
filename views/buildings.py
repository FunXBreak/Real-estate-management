import tkinter as tk
import sqlite3
from tkinter import messagebox,ttk

window = tk.Tk()
window.title("Building Management")
window.geometry("700x500")

tk.Label(window, text="Building Management",
         font=("Arial",16,"bold")).pack(pady=10)

tk.Label(window, text="Building Name").pack()
entry_name = tk.Entry(window, width=40)
entry_name.pack()

tk.Label(window, text="Address").pack()
entry_address = tk.Entry(window, width=40)
entry_address.pack()

tk.Label(window, text="Floors").pack()
entry_floors = tk.Entry(window, width=40)
entry_floors.pack()

tk.Label(window, text="Total Units").pack()
entry_units = tk.Entry(window, width=40)
entry_units.pack()

def save_building():
    name = entry_name.get()
    address = entry_address.get()
    floors = entry_floors.get()
    units = entry_units.get()

    if name == "":
        messagebox.showerror("Error", "Building Name is required")
        return

    conn = sqlite3.connect("realestate.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO buildings(name, address, floors, total_units)
        VALUES (?, ?, ?, ?)
    """, (name, address, floors, units))

    conn.commit()
    conn.close()

    entry_name.delete(0, tk.END)
    entry_address.delete(0, tk.END)
    entry_floors.delete(0, tk.END)
    entry_units.delete(0, tk.END)

    load_buildings()
    messagebox.showinfo("Success", "Building Saved Successfully")
    

def load_buildings():

    for row in table.get_children():
        table.delete(row)

    conn = sqlite3.connect("realestate.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM buildings"
    )

    rows = cursor.fetchall()

    for row in rows:
        table.insert("", tk.END, values=row)

    conn.close()


def select_building(event):

    selected = table.focus()

    if selected:
        data = table.item(selected)["values"]

        entry_name.delete(0, tk.END)
        entry_name.insert(0, data[1])

        entry_address.delete(0, tk.END)
        entry_address.insert(0, data[2])

        entry_floors.delete(0, tk.END)
        entry_floors.insert(0, data[3])

        entry_units.delete(0, tk.END)
        entry_units.insert(0, data[4])


def update_building():

    selected = table.focus()

    if not selected:
        messagebox.showerror("Error", "Select Building First")
        return

    data = table.item(selected)["values"]

    conn = sqlite3.connect("realestate.db")
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE buildings
        SET name=?, address=?, floors=?, total_units=?
        WHERE id=?
    """,
    (
        entry_name.get(),
        entry_address.get(),
        entry_floors.get(),
        entry_units.get(),
        data[0]
    ))

    conn.commit()
    conn.close()

    load_buildings()
    messagebox.showinfo("Success","Building Updated")

    entry_name.delete(0, tk.END)
    entry_address.delete(0, tk.END)
    entry_floors.delete(0, tk.END)
    entry_units.delete(0, tk.END)

    


def delete_building():

    selected = table.focus()

    if not selected:
        messagebox.showerror("Error","Select Building First")
        return

    data = table.item(selected)["values"]

    conn = sqlite3.connect("realestate.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM buildings WHERE id=?",
        (data[0],)
    )

    conn.commit()
    conn.close()

    load_buildings()
    messagebox.showinfo("Success","Building Deleted")

    entry_name.delete(0, tk.END)
    entry_address.delete(0, tk.END)
    entry_floors.delete(0, tk.END)
    entry_units.delete(0, tk.END)


tk.Button(window, text="Save", width=15, command=save_building).pack(pady=20)
tk.Button(window, text="Update", width=15, command=update_building).pack(pady=5)
tk.Button(window, text="Delete", width=15, command=delete_building).pack(pady=5)

columns = ("ID", "Name","Address","Floors","Units")
table = ttk.Treeview(window, columns=columns, show="headings",height=8)
for col in columns:
    table.heading(col, text=col)
    table.column(col, width=100)
table.pack(pady=20)

table.bind("<ButtonRelease-1>", select_building)

load_buildings()
window.mainloop()