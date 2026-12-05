import pandas as pd

with open ("data/capstone_accounting.csv") as f:
    df = pd.read_csv(f)

#print(df.head())
#df.info()
#print(df.describe())

# Data quality issues:
#
# - General:
# -- Duplicate rows
#
# - Invoice Date:
# -- Should be invoice_date
# -- String, should be date
# -- 29 missing entries
# -- Some are not in yyyy-mm-dd format
#
# - Expense Category:
# -- Should be expense_category
# -- Capitalization should be standardized
# -- Misplaced spaces should be removed
# -- Typos should be fixed
#
# - Department:
# -- Should be department
# -- 103 missing entries
#
# - Amount:
# -- Should be amount
# -- Dollar signs and commas should not be present
# -- String, should be float
# 
# - Payment Terms:
# -- Should be payment_terms
#
# - Days to Pay:
# -- Should be day_to_pay
# -- Should be integer


# Standardize
df = df.drop_duplicates()
df.columns = df.columns.str.replace(" ", "_").str.lower()

#print(df.isnull().sum())

# Invoice Date
df["invoice_date"] = pd.to_datetime(df["invoice_date"], errors="coerce")
df["invoice_date"] = df["invoice_date"].interpolate()
df["invoice_date"] = df["invoice_date"].dt.normalize()

# Expense category
df["expense_category"] = (df["expense_category"].str.title().str.strip()
.str.replace("Sofware", "Software")
.str.replace("Office Suplies", "Office Supplies"))

# Department
# There was no way to fill them in so I was not sure how I should handle it. I just gave the user the option. The default includes them as Unlisted.
dept_input_yn = input(f"There are {df['department'].isnull().sum()} departments unlisted. Would you like them included in the csv? (y/n): ").lower()
if dept_input_yn == "n":
    df = df.dropna(subset=["department"])
else:
    df["department"] = df["department"].fillna("Unlisted")

# Amount
df["amount"] = df["amount"].str.replace("$", "").str.replace(",", "").astype(float)

# Days to pay
df["days_to_pay"] = df["days_to_pay"].astype("Int64")
# There was no way to fill them in so I was not sure how I should handle it. I just gave the user the option. The default option includes them as the mean days to pay.
daypay_input_yn = input(f"There are {df['days_to_pay'].isnull().sum()} entries in the days to pay column unlisted. Would you like them included in the csv as the average? (y/n): ").lower()
if daypay_input_yn == "n":
    df = df.dropna(subset=["days_to_pay"])
else:
    df["days_to_pay"] = df["days_to_pay"].fillna(int(df["days_to_pay"].mean()))

# Completion

print(df.isnull().sum())
print(df.head())
df.info()
print(df.describe())

credit_memo_total = df.loc[df["amount"] < 0, "amount"].sum()
credit_memo_occurences = (df["amount"] < 0).sum()

print(f"\nThere are {credit_memo_occurences} credit memos, which sum to -${abs(credit_memo_total):,.2f}.")
print(f"Total invoice amount: ${df["amount"].sum():,.2f}")

df.to_csv("data/cleaned_capstone_accounting.csv", index=False)
print("Output at data/cleaned_capstone_accounting.csv\n")