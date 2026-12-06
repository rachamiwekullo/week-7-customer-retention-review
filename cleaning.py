from pathlib import Path

import pandas as pd

workbook_path = Path(__file__).resolve().with_name("otieno_orders_practice.xlsx")
xl = pd.ExcelFile(workbook_path)
print("Sheets:", xl.sheet_names)
raw = pd.read_excel(xl, sheet_name="Orders", skiprows=2)
print("Shape:", raw.shape)
print(raw.head(3).drop(columns=["Customer"], errors="ignore").to_string())

print()
def audit(df):
    print("Fully blank rows:  ", df.isna().all(axis=1).sum())
    print("Duplicate rows:    ", df.dropna(how="all").duplicated().sum())
    print("Missing county:    ", df.dropna(how="all")["County"].isna().sum())
    print("County spellings:  ", df["County"].nunique())
    print("Price stored as text:", df["Unit Price"].apply(lambda v: isinstance(v, str)).sum())
    print("Negative quantities:", (pd.to_numeric(df["Qty"], errors="coerce") < 0).sum())
audit(raw)

print()

import numpy as np

# Clean the Orders data loaded in the first section
df = raw.copy()

# 1. DROP blank rows (rows where every column is NaN/empty)
df = df.dropna(how="all").copy()

# 2. DROP exact duplicate rows
df = df.drop_duplicates().copy()

# Anonymize customer labels in the derived workbook; keep the source unchanged.
customer_names = sorted(
    df["Customer"].dropna().astype(str).str.strip().loc[lambda values: values.ne("")].unique()
)
customer_aliases = {
    name: f"Customer {index:03d}"
    for index, name in enumerate(customer_names, start=1)
}
df["Customer"] = df["Customer"].astype("string").str.strip().map(customer_aliases)
print(f"Anonymized customer names: {len(customer_aliases)}")

# 3 & 5. FIX County variants and FILL missing counties with "Unknown"
county_map = {
    "nrb": "Nairobi",
    "nairobi": "Nairobi",
    "msa": "Mombasa",
    "mombasa": "Mombasa",
    "ksm": "Kisumu",
    "kisumu": "Kisumu",
    "eldoret": "Eldoret",
    "nakuru": "Nakuru",
    "machakos": "Machakos",
    "bungoma": "Bungoma",
    "nyeri": "Nyeri",
    "kericho": "Kericho",
    "kiambu": "Kiambu",
}


def standardize_county(val):
    if pd.isna(val) or str(val).strip() == "":
        return "Unknown"
    cleaned = str(val).strip().lower()
    return county_map.get(cleaned, str(val).strip().title())


df["County"] = df["County"].apply(standardize_county)

# 4. FIX Unit Price stored as text (e.g., "KES 2,800") -> numeric
df["Unit Price"] = (
    df["Unit Price"]
    .astype(str)
    .str.replace("KES", "", case=False, regex=False)
    .str.replace(",", "", regex=False)
    .str.strip()
)
df["Unit Price"] = pd.to_numeric(df["Unit Price"], errors="coerce")
df["Qty"] = pd.to_numeric(df["Qty"], errors="coerce")
df["Order Date"] = pd.to_datetime(df["Order Date"], errors="coerce")
df["Order No"] = pd.to_numeric(df["Order No"], errors="coerce").astype("Int64")

# 6. FLAG negative quantities (returns) while keeping them in the dataset
df["Return_Flag"] = np.where(df["Qty"] < 0, "RETURN_REVIEW", "NORMAL")

# Optional: calculate line total in KES
df["Line_Total_KES"] = df["Qty"] * df["Unit Price"]

# Save cleaned dataset next to the input workbook
cleaned_file = workbook_path.with_name("otieno_orders_cleaned.xlsx")
try:
    df.to_excel(cleaned_file, index=False)
except PermissionError:
    cleaned_file = workbook_path.with_name("otieno_orders_cleaned_new.xlsx")
    df.to_excel(cleaned_file, index=False)
    print(f"Primary output was locked; saved cleaned data to: {cleaned_file}")
print("Cleaned shape:", df.shape)
print("\nFlagged return rows:")
print(
    df[df["Return_Flag"] == "RETURN_REVIEW"][
        ["Order Date", "Order No", "Customer", "County", "Product", "Qty", "Unit Price", "Return_Flag"]
    ]
)

print("\nCleaned summary:")
print("Rows:", len(df))
print("Orders:", df["Order No"].nunique())
print("Customers:", df["Customer"].nunique())
print(
    "Date range:",
    df["Order Date"].min().strftime("%Y-%m-%d"),
    "to",
    df["Order Date"].max().strftime("%Y-%m-%d"),
)
print(f"Net revenue: KES {df['Line_Total_KES'].sum():,.0f}")
print("Counties:", sorted(df["County"].unique()))
assert df["Order No"].is_unique, "Duplicate order numbers remain"