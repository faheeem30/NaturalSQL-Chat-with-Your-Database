import sqlite3
import os

DB_PATH = "./sample_store.db"

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

# Products table
cur.execute("""
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    category TEXT,
    price REAL,
    stock INTEGER
)""")

# Customers table
cur.execute("""
CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT,
    city TEXT,
    joined_date TEXT
)""")

# Orders table
cur.execute("""
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER,
    product_id INTEGER,
    quantity INTEGER,
    total_amount REAL,
    order_date TEXT,
    status TEXT,
    FOREIGN KEY(customer_id) REFERENCES customers(id),
    FOREIGN KEY(product_id) REFERENCES products(id)
)""")

# Insert products
products = [
    (1, "Laptop Pro 15",    "Electronics", 1299.99, 45),
    (2, "Wireless Mouse",   "Electronics",   29.99, 200),
    (3, "USB-C Hub",        "Electronics",   49.99, 150),
    (4, "Standing Desk",    "Furniture",    399.99,  20),
    (5, "Ergonomic Chair",  "Furniture",    299.99,  35),
    (6, "Notebook A5",      "Stationery",     4.99, 500),
    (7, "Ballpoint Pens x10","Stationery",    7.99, 300),
    (8, "Monitor 27in",     "Electronics",  349.99,  60),
    (9, "Keyboard Mech",    "Electronics",   89.99, 120),
    (10,"Webcam HD",        "Electronics",   79.99,  85),
]
cur.executemany("INSERT OR REPLACE INTO products VALUES (?,?,?,?,?)", products)

# Insert customers
customers = [
    (1,  "Alice Johnson",  "alice@email.com",   "New York",    "2023-01-15"),
    (2,  "Bob Smith",      "bob@email.com",     "Los Angeles", "2023-02-20"),
    (3,  "Carol White",    "carol@email.com",   "Chicago",     "2023-03-10"),
    (4,  "David Brown",    "david@email.com",   "Houston",     "2023-04-05"),
    (5,  "Emma Davis",     "emma@email.com",    "Phoenix",     "2023-05-18"),
    (6,  "Frank Wilson",   "frank@email.com",   "Philadelphia","2023-06-22"),
    (7,  "Grace Lee",      "grace@email.com",   "San Antonio", "2023-07-30"),
    (8,  "Henry Taylor",   "henry@email.com",   "San Diego",   "2023-08-14"),
    (9,  "Isla Martinez",  "isla@email.com",    "Dallas",      "2023-09-01"),
    (10, "Jack Anderson",  "jack@email.com",    "San Jose",    "2023-10-11"),
]
cur.executemany("INSERT OR REPLACE INTO customers VALUES (?,?,?,?,?)", customers)

# Insert orders
orders = [
    (1,  1, 1, 1, 1299.99, "2024-01-10", "delivered"),
    (2,  2, 2, 2,   59.98, "2024-01-12", "delivered"),
    (3,  3, 4, 1,  399.99, "2024-01-15", "delivered"),
    (4,  4, 8, 1,  349.99, "2024-01-20", "delivered"),
    (5,  5, 3, 3,  149.97, "2024-02-01", "delivered"),
    (6,  6, 9, 1,   89.99, "2024-02-05", "delivered"),
    (7,  7, 5, 1,  299.99, "2024-02-10", "shipped"),
    (8,  8, 10,1,   79.99, "2024-02-14", "shipped"),
    (9,  9, 6, 5,   24.95, "2024-02-18", "processing"),
    (10, 10,7, 3,   23.97, "2024-02-20", "processing"),
    (11, 1, 2, 1,   29.99, "2024-03-01", "delivered"),
    (12, 2, 9, 1,   89.99, "2024-03-05", "delivered"),
    (13, 3, 1, 1, 1299.99, "2024-03-10", "shipped"),
    (14, 4, 3, 2,   99.98, "2024-03-15", "processing"),
    (15, 5, 8, 1,  349.99, "2024-03-20", "delivered"),
]
cur.executemany("INSERT OR REPLACE INTO orders VALUES (?,?,?,?,?,?,?)", orders)

conn.commit()
conn.close()
print(f"Sample database created: {DB_PATH}")
print("Tables: products, customers, orders")
print("Try questions like:")
print("  - What are the top 3 best-selling products?")
print("  - How much revenue did we make in January 2024?")
print("  - Which customers have not received their orders yet?")
print("  - What is the average order value by category?")
