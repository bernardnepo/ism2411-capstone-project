# ISM2411 Capstone - Retail Store Sales Analysis
# Name: Bernard N.Bezerra
# Date: December 6, 2026
# AI Disclosure: I used ChatGPT to help translate my analytical ideas and data-cleaning decisions into Python code.
# It assisted me with generating code that I wasn't sure how to properly structure and organize.
# The business questions and data-cleaning decisions were my own.

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


# 1. LOAD

df = pd.read_csv("data/capstone_retail.csv")

print(df.shape)
print(df.head())
df.info()
print(df.isnull().sum())
print(df.describe())


# 2. CLEAN

# Standardize column names
df.columns = df.columns.str.lower().str.replace(" ", "_")

# Inspect product categories
print(df["product_category"].value_counts())

# Standardize product categories
df["product_category"] = df["product_category"].str.strip().str.title()

# Correct misspellings
df["product_category"] = df["product_category"].replace({
    "Electronix": "Electronics",
    "Furnitu Re": "Furniture"
})

print(df["product_category"].value_counts())

# Convert unit prices to numerical values
df["unit_price"] = df["unit_price"].str.replace("$", "", regex=False)
df["unit_price"] = df["unit_price"].str.replace(",", "", regex=False)
df["unit_price"] = df["unit_price"].astype(float)

# Convert order dates
df["order_date"] = pd.to_datetime(
    df["order_date"], format="mixed", errors="coerce"
)

# Keep missing dates because these records can still
# contribute to non-time-based revenue analysis

# Replace missing regions with Unknown
df["region"] = df["region"].fillna("Unknown")

# Remove missing quantities to avoid estimating revenue
df = df.dropna(subset=["quantity_sold"])

# Inspect unusually large quantities
print(df[df["quantity_sold"] == 9999])

# Remove extreme quantity outliers
df = df[df["quantity_sold"] != 9999]

# Inspect potential duplicates
print("Duplicates:", df.duplicated().sum())

# Preserve potential duplicates because there are no
# unique order IDs to verify whether they are separate purchases

# Verify cleaned data
print(df.shape)
print(df.isnull().sum())


# 3. DERIVED COLUMNS

# Calculate net revenue
df["revenue"] = (df["unit_price"] * df["quantity_sold"]).round(2)

# Identify product returns
df["is_return"] = df["unit_price"] < 0

# Extract month and quarter
df["month"] = df["order_date"].dt.month
df["quarter"] = df["order_date"].dt.quarter


# 4. DESCRIPTIVE SUMMARY

print(df.describe())
print(df.head())

print("Total net revenue:", df["revenue"].sum())
print("Sales and return records:")
print(df["is_return"].value_counts())


# 5. BUSINESS QUESTION 1

# Which region generates the most net revenue,
# and what percentage of total revenue does each represent?

# Calculate revenue by region
region_revenue = df.groupby("region")["revenue"].sum()
region_revenue = region_revenue.sort_values(ascending=False)

# Calculate percentage of total net revenue
region_percentage = (region_revenue / region_revenue.sum() * 100).round(2)

print("Revenue by region:")
print(region_revenue)

print("Percentage of total revenue:")
print(region_percentage)

# Create bar chart
plt.figure(figsize=(10, 6))
plt.bar(region_revenue.index, region_revenue.values, color="steelblue")
plt.title("Net Revenue by Region")
plt.xlabel("Region")
plt.ylabel("Net Revenue ($)")
plt.tight_layout()
plt.savefig("charts/revenue_by_region.png", dpi=150)
plt.close()

# Finding:
# The South generated the highest net revenue at $600,668.66,
# representing 30.46% of total net revenue, followed by the West
# at 27.67%, North at 21.87%, and East at 17.24%.
# Records with unidentified regions represented the remaining 2.76%.


# 6. BUSINESS QUESTION 2

# What are the two highest-revenue product categories
# in each region?

# Exclude unidentified regions from this comparison
known_regions = df[df["region"] != "Unknown"]

# Calculate revenue by region and product category
category_revenue = known_regions.groupby(
    ["region", "product_category"]
)["revenue"].sum().reset_index()

# Rank categories by revenue
category_revenue = category_revenue.sort_values(
    "revenue", ascending=False
)

# Select the top two categories in each region
top_two = category_revenue.groupby("region").head(2)

print("Top two product categories by region:")
print(top_two)

# Create bar chart
plt.figure(figsize=(10, 6))

sns.barplot(
    data=top_two,
    x="region",
    y="revenue",
    hue="product_category"
)

plt.title("Top Two Product Categories by Region")
plt.xlabel("Region")
plt.ylabel("Net Revenue ($)")
plt.tight_layout()
plt.savefig("charts/top_products_by_region.png", dpi=150)
plt.close()

# Finding:
# Electronics generated the highest net revenue in all four regions.
# Furniture was the second highest-revenue category in the South,
# West, and East, while Appliances ranked second in the North.


# 7. BUSINESS QUESTION 3

# Which product categories have the most returns,
# and what is their financial impact?

# Select return records
returns = df[df["is_return"] == True]

# Calculate return statistics by product category
return_summary = returns.groupby("product_category").agg({
    "is_return": "count",
    "quantity_sold": "sum",
    "revenue": "sum"
})

# Rename columns for clarity
return_summary = return_summary.rename(columns={
    "is_return": "return_records",
    "quantity_sold": "units_returned",
    "revenue": "refund_value"
})

# Display refunds as positive values
return_summary["refund_value"] = -return_summary["refund_value"]

# Rank categories by returned units
return_summary = return_summary.sort_values(
    "units_returned", ascending=False
)

print("Product returns by category:")
print(return_summary)

print("Total units returned:", return_summary["units_returned"].sum())
print("Total refunds:", return_summary["refund_value"].sum())

# Create bar chart
plt.figure(figsize=(10, 6))

plt.bar(
    return_summary.index,
    return_summary["units_returned"],
    color="indianred"
)

plt.title("Units Returned by Product Category")
plt.xlabel("Product Category")
plt.ylabel("Units Returned")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("charts/product_returns.png", dpi=150)
plt.close()

# Finding:
# Despite being one of the highest-revenue product categories,
# Furniture had the highest number of returns, with 53 return
# records, 67 units returned, and nearly $21,000 in refunds.

# FINAL BUSINESS RECOMMENDATION:
# I recommend investigating the reasons behind furniture returns.
# Despite generating significant revenue, furniture accounts for
# the largest refund amount among all product categories.

# The business should investigate whether these returns are driven
# by manufacturing issues, product quality, or customer dissatisfaction.
# Understanding the causes of these returns could help the business
# reduce refunds and improve customer satisfaction.


# 8. SAVE CLEAN DATA

df.to_csv("data/clean_data.csv", index=False)

print("Final dataset shape:", df.shape)