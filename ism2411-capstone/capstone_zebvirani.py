"""
ISM2411 Capstone- Small Buisness Loan Portfolio Analysis
Author: Zeb Virani
Date: December 4th and 5th, 2026

Buisness Questions:
1. Which industries have the highest loan default rates?
2. How does borrower credit score relate to loan default rates.
3. Which industries generate the highest and lowest profits?

AI Disclosure: ChatGPT assisted with code syntax and presentation preperation along with mathplot
"""
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

#--1. Load ------
DATA_FILE = "data/capstone_finance.csv"
df = pd.read_csv(DATA_FILE) 

print("Raw shape:", df.shape)
print(df.head())
df.info()
print(df.isnull().sum())
print(df.describe())

print("Duplicate rows:", df.duplicated().sum())
print(df["Industry"].value_counts())

#data observations:
# 40 duplicate rows
#128 missing region value
# 91 missing values for credit score
# there is a nonrealistic value of 9999 employees

#--2 clean--
# standardize column names for easier analysis.
df.columns = df.columns.str.lower().str.replace(" ", "_")

#remove duplicate rows to avoid countingvalues twice.
df = df.drop_duplicates()

# convert dates into a consistent format.
df["application_date"] = pd.to_datetime(df["application_date"], format="mixed", errors="coerce")

#remove missing and invalid dates 
df = df.dropna(subset=["application_date"])

#remove dollar signs and commas so loan amounts can be used in financial calculations.
df["loan_amount"] = df["loan_amount"].str.replace("$", "", regex=False)
df["loan_amount"] = df["loan_amount"].str.replace(",", "", regex=False).astype(float)

#convert profit into number values for analysis.
df["profit"] = df["profit"].str.replace("$", "", regex=False)
df["profit"] = df["profit"].str.replace(",", "", regex=False).astype(float)

#remove employee counts of 9999 because they look like placeholder values
df = df[df["employees"] != 9999]

# standardize capitalization and remove extra spaces so identical industries are grouped together
df["industry"] = df["industry"].str.strip().str.title()
print(df["industry"].value_counts())

#correct industry names.
df["industry"] = df["industry"].replace({"Resturants": "Restaurants","Constrction": "Construction"})

#label missing regions as NA to preserve loans that still contain financial information.
df["region"] = df["region"].fillna("NA")

print("Clean shape:", df.shape)
print(df.isnull().sum())
print(df.describe())
print(df["industry"].value_counts())

print("Clean shape:", df.shape)
print(df.isnull().sum())
print(df.describe())
print(df["industry"].value_counts())

#--3. Derived COlumns
df["month"] = df["application_date"].dt.month
df["quarter"] = df["application_date"].dt.quarter

#created a default indicator for calculating default rates. Default = 1 all other status = 0
df["defaulted"] = (df["loan_status"] == "Default").astype(int)

#group borrowers by credit score
df["credit_group"] = pd.cut(df["credit_score"],bins=[299, 579, 669, 739, 799, 850],labels=["Poor", "Fair", "Good", "Very Good", "Excellent"])

# -- 4/Descriptive summary
# ── 4. DESCRIPTIVE SUMMARY ─────────────────────

print("Descriptive statistics:")
print(df.describe())

print("Total loans:", len(df))

print(f"Total loan amount: ${df['loan_amount'].sum():,.2f}")

print(f"Total profit: ${df['profit'].sum():,.2f}")

print("Total defaulted loans:", df["defaulted"].sum())

print(f"Overall default rate: {df['defaulted'].mean() * 100:.2f}%")

print("Loan status counts:")
print(df["loan_status"].value_counts())

print("Profit by industry:")
print(df.groupby("industry")["profit"].sum())

#5. Buisness Question 1: Which Industires have the Highest Loan default rate?
industry_defaults = (df.groupby("industry")["defaulted"].mean().mul(100).sort_values(ascending=False))

print("default rates by industry:")
print(industry_defaults.round(2))

industry_defaults.plot(kind="bar", color="steelblue")

plt.title("Loan Default Rates by Industry")
plt.xlabel("Industry")
plt.ylabel("Default Rate (%)")
plt.xticks(rotation=30, ha="right")
plt.tight_layout()

plt.savefig("charts/question1.png", dpi=150, bbox_inches="tight")
plt.show()
plt.close()

#Findings: resturants have the highest default rate at 19.88%. Banks should review resturant lending practices.
#6. BQ2: How does credit score relate to loan default rates?
credit_defaults = (df.groupby("credit_group", observed=True)["defaulted"].mean().mul(100))

print("\nDefault rates by credit score group:")
print(credit_defaults.round(2))

credit_defaults.plot(kind="bar", color="darkorange")

plt.title("Loan Default Rates by Credit Score")
plt.xlabel("Credit Score Group")
plt.ylabel("Default Rate (%)")
plt.xticks(rotation=0)
plt.tight_layout()

plt.savefig("charts/question2.png", dpi=150, bbox_inches="tight")
plt.show()
plt.close()
#Finding: borrowers with poor credit scores have a high default rate of 27.45 %

#---BQ3: Which industries generate the highest and lowest Profits?
industry_profit = (df.groupby("industry")["profit"].sum().sort_values(ascending=False))

print("Total profit by industry:")
print(industry_profit.round(2))

industry_profit.plot(kind="bar", color="seagreen")

plt.title("Total Loan Profit by Industry")
plt.xlabel("Industry")
plt.ylabel("Total Profit ($)")
plt.axhline(0, color="black")
plt.ticklabel_format(style="plain", axis="y")
plt.xticks(rotation=30, ha="right")
plt.tight_layout()

plt.savefig("charts/question3.png", dpi=150, bbox_inches="tight")
plt.show()
plt.close()
#Finding: technology generated the highest profit of $1.92 million while resturants generated the largest loss of 4.55 Million

#--8. Save clean data
df.to_csv("data/clean_data.csv", index=False)

print("Capstone complete. Clean data saved to data/clean_data.csv")