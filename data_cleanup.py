import pandas as pd
import mysql.connector
import os

# --- Setup ---
os.makedirs("data", exist_ok=True)

# --- MySQL Connection ---
conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="admin",
        database="shopweb"
    )

# --- Step 1: Load and Clean Order Data ---
orders = pd.read_sql("SELECT * FROM orders", conn)
products = pd.read_sql("SELECT * FROM products", conn)

# Clean Data Remove rows with null
orders = orders.dropna(subset=["id"])

# Clean Data Remove duplicate rows
orders = orders.drop_duplicates()

# Create lookup maps like LOOKUPVALUE - Pay and Profit calculations
orders["SellPrice"] = orders["product_id"].map(products.set_index("id")["sp"])
orders["CostPrice"] = orders["product_id"].map(products.set_index("id")["cp"])
orders["ProductName"] = orders["product_id"].map(products.set_index("id")["name"])

orders["Pay"] = orders["qty"] * orders["SellPrice"]
orders["Profit"] = orders["qty"] * (orders["SellPrice"] - orders["CostPrice"])


# Save Clean Data
orders.to_excel("data/clean_orders.xlsx", index=False)
print("✅ Cleaned order data saved")