import mysql.connector
import tkinter as tk
from tkinter import ttk, messagebox
import random
from datetime import datetime, date

# Connect to MySQL
conn = mysql.connector.connect(
    host='localhost',
    user='root',
    password='admin',
    database='shopweb'
)
cursor = conn.cursor()

# Fetch product data
cursor.execute("SELECT id, name, category, cp, sp FROM products")
products = cursor.fetchall()
product_dict = {}
for id, name, category, cp, sp in products:
    product_key = f"{name} ({category}) - ₹{sp}"
    product_dict[product_key] = (id, name, category, cp, sp)

product_options = list(product_dict.keys())
product_options.sort()

# GUI setup
root = tk.Tk()
root.title("Shopping Order Entry")
root.minsize(700, 450)

selected_product = tk.StringVar()
qty_var = tk.IntVar(value=1)
cart = []
total_var = tk.StringVar(value="Total: ₹ 0")
order_id = None

def update_total():
    total = sum(row[6] for row in cart)
    total_var.set(f"Total: ₹ {total}")

def add_to_cart():
    global order_id

    product_key = selected_product.get()
    if product_key not in product_dict:
        messagebox.showerror("Error", "Invalid product selected.")
        return
    qty = qty_var.get()
    if qty <= 0:
        messagebox.showerror("Error", "Quantity must be greater than 0.")
        return

    if order_id is None:
        order_id = random.randint(10000, 99999)

    prod_id, name, category, cp, sp = product_dict[product_key]
    date_now = datetime.now().date().strftime("%d-%m-%Y")
    subtotal = qty * sp
    cart.append((order_id, prod_id, name, qty, date_now, category, subtotal))
    tree.insert('', tk.END, values=(name, category, qty, f"₹{subtotal}"))
    update_total()

def delete_selected():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Warning", "Select a row to delete.")
        return
    index = tree.index(selected[0])
    tree.delete(selected[0])
    del cart[index]
    update_total()

def place_order():
    global order_id
    
    if not cart:
        messagebox.showwarning("Cart Empty", "Add some products before placing order.")
        return

    order_date = date.today()

    for item in cart:
        product_id = item[1]
        qty = item[3]
        cursor.execute(
            "INSERT INTO orders (order_id, product_id, qty, date) VALUES (%s, %s, %s, %s)",
            (order_id, product_id, qty, order_date)
        )
    conn.commit()
    messagebox.showinfo("Success", "Order placed successfully")
    cart.clear()
    for item in tree.get_children():
        tree.delete(item)
    order_id = None
    update_total()

# Layout
frame = tk.Frame(root)
frame.pack(pady=10)

tk.Label(frame, text="Product:").grid(row=0, column=0, padx=5, pady=5)
product_dropdown = ttk.Combobox(frame, textvariable=selected_product, values=product_options, width=50)
product_dropdown.grid(row=0, column=1, padx=5, pady=5)

tk.Label(frame, text="Quantity:").grid(row=1, column=0, padx=5, pady=5)
tk.Entry(frame, textvariable=qty_var, width=10, justify='center').grid(row=1, column=1, sticky='w')

btn_frame = tk.Frame(root)
btn_frame.pack(pady=10)

tk.Button(btn_frame, text="Add to Cart", command=add_to_cart).grid(row=0, column=0, padx=10)
tk.Button(btn_frame, text="Delete Selected", command=delete_selected).grid(row=0, column=1, padx=10)
tk.Button(btn_frame, text="Place Order", command=place_order).grid(row=0, column=2, padx=10)

# Treeview for cart (Table Layout)
tree_frame = tk.Frame(root, width=400, height=180)
tree_frame.pack(padx=10, pady=10, fill='both', expand=True)

scrollbar = ttk.Scrollbar(tree_frame, orient="vertical")
scrollbar.pack(side='right', fill='y')

tree = ttk.Treeview(tree_frame, columns=('Name', 'Category', 'Qty', 'Subtotal'), show='headings', yscrollcommand=scrollbar.set, height=8)
scrollbar.config(command=tree.yview)

# Table Headings
tree.heading('Name', text='Product Name')
tree.heading('Category', text='Category')
tree.heading('Qty', text='Quantity')
tree.heading('Subtotal', text='Subtotal (₹)')

# Table Center all columns & data
tree.column('Name', width=150, anchor='center')
tree.column('Category', width=100, anchor='center')
tree.column('Qty', width=80, anchor='center')
tree.column('Subtotal', width=100, anchor='center')

tree.pack(fill='both', expand=True)

# Total Sub-total label
total_label = tk.Label(root, textvariable=total_var, font=('Arial', 12, 'bold'))
total_label.pack(pady=5)

root.mainloop()
