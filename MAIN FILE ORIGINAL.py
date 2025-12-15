import sqlite3
conn = sqlite3.connect("restaurant.db")
cursor= conn.cursor()

def create_tables():
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS categories (
        category_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS menu_items (
        item_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        price REAL NOT NULL,
        category_id INTEGER NOT NULL,
        FOREIGN KEY (category_id) REFERENCES categories(category_id)
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        order_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_name TEXT NOT NULL,
        item_name TEXT NOT NULL,
        price REAL NOT NULL
    );
    """)

    conn.commit()

def register_user():
    print("\n--- Register New User ---")
    username = input("Enter username: ")
    password = input("Enter password: ")
    try:
        cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
        conn.commit()
        print("User registered successfully!")
    except sqlite3.IntegrityError:
        print("Username already exists!")

def login_user():
    print("\n--- Login ---")
    print('1. User')
    print('2. Admin')
    ans =int(input("Enter your choice: "))
    if ans==2:
        username = input("Admin Username: ")
        password = input("Password: ")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = cursor.fetchone()
        if user:
            print(f"\nWelcome back, {username}!")
            admin_restaurant_menu()
            return True
        else:
            print("Invalid username or password!")
            return False
    else:
        username = input("Username: ")
        password = input("Password: ")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = cursor.fetchone()
        if user:
            print(f"\nWelcome back, {username}!")
            user_restaurant_menu(username)
            return True
        else:
            print("Invalid username or password!")
            return False

def add_category():
    name = input("Enter category name: ")
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO categories (name) VALUES (?)", (name,))
        conn.commit()
        print("Category added successfully!")
    except sqlite3.IntegrityError:
        print("Category already exists!")

def view_categories():
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM categories")
    rows = cursor.fetchall()
    print("\n--- Categories ---")
    for row in rows:
        print(row)

def add_menu_item():
    name = input("Item name: ")
    try:
        price = float(input("Price: "))
    except ValueError:
        print("Invalid price!")
        return
    view_categories()
    try:
        category_id = int(input("Choose category ID: "))
    except ValueError:
        print("Invalid category ID!")
        return
    cursor.execute(
        "SELECT category_id FROM categories WHERE category_id = ?",
        (category_id,)
    )
    if cursor.fetchone() is None:
        print("Invalid category ID!")
        return
    cursor.execute(
        "INSERT INTO menu_items (name, price, category_id) VALUES (?, ?, ?)",
        (name, price, category_id)
    )
    conn.commit()
    print("Menu item added successfully!")

def view_menu_items():
    cursor.execute("""
        SELECT menu_items.item_id,
               menu_items.name,
               menu_items.price,
               categories.name
        FROM menu_items
        JOIN categories ON menu_items.category_id = categories.category_id
    """)
    rows = cursor.fetchall()
    if not rows:
        print("\n--- No Menu Items Found ---")
        return
    print("\n--- Menu Items ---")
    for row in rows:
        print(f"ID: {row[0]} | Name: {row[1]} | Price: {row[2]} | Category: {row[3]}")

def update_menu_item():
    view_menu_items()
    try:
        item_id = int(input("Enter Item ID to update: "))
    except ValueError:
        print("Invalid ID!")
        return
    cursor.execute(
        "SELECT item_id FROM menu_items WHERE item_id = ?",
        (item_id,)
    )
    if cursor.fetchone() is None:
        print("Item does not exist!")
        return
    new_name = input("New name: ")
    try:
        new_price = float(input("New price: "))
    except ValueError:
        print("Invalid price!")
        return
    cursor.execute(
        "UPDATE menu_items SET name = ?, price = ? WHERE item_id = ?",
        (new_name, new_price, item_id)
    )
    conn.commit()
    print("Item updated successfully!")

def delete_menu_item():
    view_menu_items()
    try:
        item_id = int(input("Enter Item ID to delete: "))
    except ValueError:
        print("Invalid ID!")
        return
    cursor.execute(
        "SELECT item_id FROM menu_items WHERE item_id = ?",
        (item_id,)
    )
    if cursor.fetchone() is None:
        print("Item does not exist!")
        return
    cursor.execute(
        "DELETE FROM menu_items WHERE item_id = ?",
        (item_id,)
    )
    conn.commit()
    print("Item deleted successfully!")

def admin_restaurant_menu():
    while True:
        print("\n--- Restaurant Menu System ---")
        print("1. Add Category")
        print("2. View Categories")
        print("3. Add Menu Item")
        print("4. View Menu Items")
        print("5. Update Menu Item")
        print("6. Delete Menu Item")
        print("0. Logout")
        choice = input("Choose an option: ")
        if choice == "1":
            add_category()
        elif choice == "2":
            view_categories()
        elif choice == "3":
            add_menu_item()
        elif choice == "4":
            view_menu_items()
        elif choice == "5":
            update_menu_item()
        elif choice == "6":
            delete_menu_item()
        elif choice == "0":
            print("Logging out...")
            break
        else:
            print("Invalid option!")

def user_restaurant_menu(username):
    while True:
        print("\n--- Restaurant Menu System ---")
        print("1. View Categories")
        print("2. View Menu Items")
        print("3. Order Item")
        print("4. Generate Bill")
        print("0. Logout")
        choice = input("Choose an option: ")
        if choice == "1":
            view_categories()
        elif choice == "2":
            view_menu_items()
        elif choice == "3":
            place_order(username)
        elif choice == "4":
            generate_bill(username)
        elif choice == "0":
            print("Logging out...")
            break
        else:
            print("Invalid option!")

def place_order(username):
    view_menu_items()
    try:
        item_id = int(input("Enter Item ID to order: "))
    except ValueError:
        print("Invalid ID!")
        return

    cursor.execute("""
        SELECT name, price FROM menu_items WHERE item_id = ?
    """, (item_id,))
    item = cursor.fetchone()

    if not item:
        print("Item not found!")
        return

    cursor.execute("""
        INSERT INTO orders (user_name, item_name, price)
        VALUES (?, ?, ?)
    """, (username, item[0], item[1]))
    conn.commit()

    print(f"{item[0]} added to bill successfully!")


def generate_bill(username):
    cursor.execute("""
        SELECT item_name, price FROM orders WHERE user_name = ?
    """, (username,))
    items = cursor.fetchall()

    if not items:
        print("No items ordered yet!")
        return

    total = 0
    print("\n----- RECEIPT -----")
    print(f"Customer: {username}")
    print("-------------------")
    for item in items:
        print(f"{item[0]} - ₹{item[1]}")
        total += item[1]

    print("-------------------")
    print(f"Total Amount: ₹{total}")
    print("Thank you!")


def main():
    create_tables()
    print("\n----- WELCOME TO THE RESTAURANT MENU SYSTEM ------")
    while True:
        print("\n--- Main Menu ---")
        print("1. Register New User")
        print("2. Login")
        print("0. Exit")
        choice = input("Choose an option: ")
        if choice == "1":
            register_user()
        elif choice == "2":
            login_user()
        elif choice == "0":
            print("Goodbye!")
            break
        else:
            print("Invalid option!")

main()