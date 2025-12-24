import mysql.connector

# ---------- DB CONNECTION ----------
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="root",
        database="inventory_db"
    )

# ---------- ADD PRODUCT ----------
def add_product():
    name = input("Product Name: ")
    category = input("Category: ")
    price = float(input("Price: "))
    stock = int(input("Stock Quantity: "))

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO products (product_name, category, price, stock_quantity) VALUES (%s,%s,%s,%s)",
        (name, category, price, stock)
    )
    conn.commit()

    print("Product added successfully")
    conn.close()

# ---------- VIEW PRODUCTS ----------
def view_products():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()

    print("\nID | Name | Category | Price | Stock")
    print("-"*45)
    for p in products:
        print(p)

    conn.close()

# ---------- GENERATE BILL ----------
def generate_bill():
    product_id = int(input("Enter Product ID: "))
    quantity = int(input("Enter Quantity: "))

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT price, stock_quantity FROM products WHERE product_id=%s",
        (product_id,)
    )
    data = cursor.fetchone()

    if data is None:
        print("Product not found")
        conn.close()
        return

    price, stock = data

    if quantity > stock:
        print("Not enough stock")
        conn.close()
        return

    total = price * quantity

    cursor.execute(
        "INSERT INTO sales (product_id, quantity, total_price) VALUES (%s,%s,%s)",
        (product_id, quantity, total)
    )

    cursor.execute(
        "UPDATE products SET stock_quantity = stock_quantity - %s WHERE product_id=%s",
        (quantity, product_id)
    )

    conn.commit()

    print(f"Bill Generated | Total Amount: ₹{total}")
    conn.close()

# ---------- SALES REPORT ----------
def sales_report():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT p.product_name,
               SUM(s.quantity) AS total_qty,
               SUM(s.total_price) AS total_sales
        FROM sales s
        JOIN products p ON s.product_id = p.product_id
        GROUP BY p.product_name
    """)

    report = cursor.fetchall()

    print("\nProduct | Quantity Sold | Total Sales")
    print("-"*45)
    for r in report:
        print(r)

    conn.close()

# ---------- MAIN MENU ----------
while True:
    print("""
===== INVENTORY BILLING SYSTEM =====
1. Add Product
2. View Products
3. Generate Bill
4. Sales Report
5. Exit
""")

    choice = input("Enter choice: ")

    if choice == "1":
        add_product()
    elif choice == "2":
        view_products()
    elif choice == "3":
        generate_bill()
    elif choice == "4":
        sales_report()
    elif choice == "5":
        print("Exiting system")
        break
    else:
        print("Invalid choice")
