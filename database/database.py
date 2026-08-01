import sqlite3

DB_NAME = "realestate.db"

def create_connection():
    conn = sqlite3.connect(DB_NAME)
    return conn


def create_tables():
    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT,
        role TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS buildings(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        address TEXT,
        floors INTEGER,
        total_units INTEGER
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS units(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        building_id INTEGER,
        unit_number TEXT,
        floor INTEGER,
        type TEXT,
        rent REAL,
        status TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS tenants(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        building_id INTEGER,
        unit_id INTEGER,
        tenant_name TEXT NOT NULL,
        phone TEXT,
        email TEXT,
        id_number TEXT,
        monthly_rent REAL,
        advance_amount REAL,
        move_in_date TEXT,
        move_out_date TEXT,
        status TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS maintenance(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        tenant_id INTEGER,
        building_id INTEGER,
        unit_id INTEGER,

        complaint_date TEXT,
        complaint TEXT,

        cost REAL DEFAULT 0,

        charge_to TEXT,

        status TEXT,

        billed INTEGER DEFAULT 0
    )
    """)


    cursor.execute("""
    CREATE TABLE IF NOT EXISTS bills(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        tenant_id INTEGER,
        bill_month TEXT,
        rent REAL,
        utilities REAL,
        maintenance REAL,
        total REAL,
        status TEXT,
        payment_date TEXT,
        receipt_number TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS expenses(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        expense_date TEXT,
        expense_type TEXT,
        building_id INTEGER,
        unit_id INTEGER,
        tenant_id INTEGER,
        category TEXT,
        description TEXT,
        amount REAL,
        status TEXT,
        payment_date TEXT,
        attachment TEXT
    )
    """)
    
    conn.commit()
    conn.close()

#def create_admin():
#    conn = create_connection()
#    cursor = conn.cursor()

#    cursor.execute(
#        "INSERT INTO users(username,password,role) VALUES(?,?,?)",
#        ("azhar","1111","Admin")
#    )

#    conn.commit()
#    conn.close()

if __name__ == "__main__":
    create_tables()
    print("Database Created Successfully")
    #create_admin()
