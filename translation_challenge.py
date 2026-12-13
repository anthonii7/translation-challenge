import sqlite3

import pandas as pd

sales_data = [
    ("Widget A", "Electronics", 29.99, 150, "2025-Q1"),
    ("Widget B", "Electronics", 49.99, 89, "2025-Q1"),
    ("Gadget X", "Accessories", 15.99, 300, "2025-Q1"),
    ("Widget A", "Electronics", 29.99, 200, "2025-Q2"),
    ("Gadget Y", "Accessories", 22.99, 175, "2025-Q2"),
    ("Widget C", "Electronics", 79.99, 50, "2025-Q2"),
    ("Gadget X", "Accessories", 15.99, 280, "2025-Q2"),
    ("Widget B", "Electronics", 49.99, 120, "2025-Q3"),
]
columns = ["product", "category", "unit_price", "quantity", "quarter"]

# --- SQLite database ---
conn = sqlite3.connect(":memory:")
cursor = conn.cursor()
cursor.execute("""
    CREATE TABLE sales (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product TEXT NOT NULL,
        category TEXT NOT NULL,
        unit_price REAL NOT NULL,
        quantity INTEGER NOT NULL,
        quarter TEXT NOT NULL
    )
""")
cursor.executemany(
    "INSERT INTO sales (product, category, unit_price, quantity, quarter) VALUES (?, ?, ?, ?, ?)",
    sales_data,
)
conn.commit()

# --- same data as a DataFrame ---
df = pd.DataFrame(sales_data, columns=columns)
df["revenue"] = df["unit_price"] * df["quantity"]

print("Data loaded in both SQL and pandas!")


# Q1: total revenue per product
print("\n=== Q1: Total Revenue per Product ===")
print("SQL:")
cursor.execute("""
    SELECT product, ROUND(SUM(unit_price * quantity), 2) AS revenue
    FROM sales
    GROUP BY product
    ORDER BY revenue DESC
""")
for product, revenue in cursor.fetchall():
    print(f"  {product}: ${revenue:,.2f}")

print("pandas:")
revenue_by_product = df.groupby("product")["revenue"].sum().sort_values(ascending=False)
for product, revenue in revenue_by_product.items():
    print(f"  {product}: ${revenue:,.2f}")


# Q2: quarter with the highest total quantity
print("\n=== Q2: Quarter With the Most Units Sold ===")
print("SQL:")
cursor.execute("""
    SELECT quarter, SUM(quantity) AS total_qty
    FROM sales
    GROUP BY quarter
    ORDER BY total_qty DESC
    LIMIT 1
""")
quarter, total = cursor.fetchone()
print(f"  {quarter}: {total} units")

print("pandas:")
qty_by_quarter = df.groupby("quarter")["quantity"].sum()
print(f"  {qty_by_quarter.idxmax()}: {qty_by_quarter.max()} units")


# Q3: average unit price per category
print("\n=== Q3: Average Unit Price per Category ===")
print("SQL:")
cursor.execute("""
    SELECT category, ROUND(AVG(unit_price), 2) AS avg_price
    FROM sales
    GROUP BY category
    ORDER BY avg_price DESC
""")
for category, avg_price in cursor.fetchall():
    print(f"  {category}: ${avg_price:.2f}")

print("pandas:")
avg_price = df.groupby("category")["unit_price"].mean().sort_values(ascending=False)
for category, price in avg_price.items():
    print(f"  {category}: ${price:.2f}")


# Q4: products with total quantity over 200
print("\n=== Q4: Products With Over 200 Units Total ===")
print("SQL:")
cursor.execute("""
    SELECT product, SUM(quantity) AS total_qty
    FROM sales
    GROUP BY product
    HAVING total_qty > 200
    ORDER BY total_qty DESC
""")
for product, total in cursor.fetchall():
    print(f"  {product}: {total} units")

print("pandas:")
qty_by_product = df.groupby("product")["quantity"].sum()
big_sellers = qty_by_product[qty_by_product > 200].sort_values(ascending=False)
for product, total in big_sellers.items():
    print(f"  {product}: {total} units")


# BONUS: run the Q1 SQL with pd.read_sql() and get a DataFrame back
print("\n=== BONUS: pd.read_sql() ===")
query = """
    SELECT product, category, SUM(quantity) AS total_qty,
           ROUND(SUM(unit_price * quantity), 2) AS revenue
    FROM sales
    GROUP BY product
    ORDER BY revenue DESC
"""
result_df = pd.read_sql(query, conn)
print(result_df.to_string(index=False))

conn.close()
