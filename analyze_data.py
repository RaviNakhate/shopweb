import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# --- Step 1: Load Excel file ---
orders = pd.read_excel("data/clean_orders.xlsx")

# --- Step 2: Ensure correct data types ---
orders["MonthYear"] = orders["date"].dt.to_period("M").astype(str)


# --- Bar chart of sales growth by month (Pay) ---
# --- Bar chart of sales growth by month (Pay in Lakhs) ---
# --- Step 3: Generate a full month range from Apr 2024 to Mar 2025 ---
month_range = pd.period_range(start="2024-04", end="2025-03", freq="M").astype(str)
monthly_sales = orders.groupby("MonthYear")["Pay"].sum().reindex(month_range, fill_value=0).reset_index()
monthly_sales.columns = ["MonthYear", "Pay"]
monthly_sales["Pay_Lakhs"] = monthly_sales["Pay"] / 1e5  # Convert to Lakhs

# --- Step 4: Plotting ---
plt.figure(figsize=(12, 6))
bars = plt.bar(monthly_sales["MonthYear"], monthly_sales["Pay_Lakhs"], color='skyblue')

plt.title("📊 Monthly Sales Growth (in ₹ Lakhs)")
plt.xlabel("Month-Year")
plt.ylabel("Total Pay (₹ in Lakhs)")
plt.xticks(rotation=45)
plt.grid(axis='y', linestyle='--', alpha=0.7)

# Add ₹ value labels on each bar
for bar in bars:
    height = bar.get_height()
    plt.annotate(f"₹{height:.2f}L",
                 xy=(bar.get_x() + bar.get_width() / 2, height),
                 xytext=(0, 3),
                 textcoords="offset points",
                 ha='center', va='bottom', fontsize=8)

plt.tight_layout()
plt.show()



# --- Step 4: Income Statement Matrix ---
def format_rupee(val):
    return f"₹ {val}"


total_sales = np.sum(orders["Pay"])
net_sales = np.sum(orders["Profit"])
total_income = net_sales
tax = 0.30 * total_income
profit_after_tax = total_income - tax

income_statement = pd.DataFrame({
    "Metric": ["Total Sales", "Net Sales", "Total Income", "Tax (30%)", "Profit After Tax"],
    "Amount (₹)": list(map(format_rupee, [total_sales, net_sales, total_income, tax, profit_after_tax]))
})


print("\n📊 Income Statement")
print(income_statement.to_string(index=False))

# --- Step 5: Monthly Top 1 Product by Profit ---

# Group by MonthYear, product_id and ProductName to get total monthly profit per product
top_products = (
    orders.groupby(["MonthYear", "product_id", "ProductName"])["Profit"]
    .sum()
    .reset_index()
)

# Sort by MonthYear and Profit descending
top_products = top_products.sort_values(["MonthYear", "Profit"], ascending=[True, False])

# Get top 1 product per MonthYear
top1 = top_products.groupby("MonthYear").head(1)

# Format Profit with ₹ symbol
top1["Profit"] = top1["Profit"].apply(lambda x: f"₹ {x:,.2f}")

# Display
print("\n🏆 Monthly Top 1 Product by Profit")
print(top1[["MonthYear", "ProductName", "Profit"]].to_string(index=False))



