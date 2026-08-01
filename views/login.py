import tkinter as tk
from tkinter import messagebox
import sqlite3


def login():
    username = username_entry.get()
    password = password_entry.get()

    conn = sqlite3.connect("realestate.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM users WHERE username=? AND password=?",
        (username, password)
    )

    user = cursor.fetchone()
    conn.close()

    if user:
        messagebox.showinfo("Success", "Login Successful")
        root.destroy()

        from views import dashboard
        dashboard.open_dashboard()

    else:
        messagebox.showerror("Error", "Invalid Username or Password")


root = tk.Tk()
root.title("Real Estate Management - Login")
root.geometry("400x300")


tk.Label(root, text="Username").pack(pady=5)
username_entry = tk.Entry(root)
username_entry.pack()


tk.Label(root, text="Password").pack(pady=5)
password_entry = tk.Entry(root, show="*")
password_entry.pack()


tk.Button(
    root,
    text="Login",
    command=login
).pack(pady=20)


root.mainloop()