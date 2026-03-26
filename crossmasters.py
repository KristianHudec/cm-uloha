import pandas as pd
from collections import Counter
# načtení dat z excelu
df_transaction = pd.read_excel("Data.xlsx", sheet_name=0)
df_products = pd.read_excel("Data.xlsx", sheet_name=1)


# výpočet obratu z položky
df = df_transaction.merge(df_products, on="Product name")
df["obrat"] = df["Quantity"] * df["Price"]

# výpočet obratu z kategorie
category_obrat = (
    df.groupby("Category")["obrat"]
    .sum()
    .sort_values(ascending=False)
)

print(category_obrat)

df["Date"] = pd.to_datetime(df["Date"])
df["Month"] = df["Date"].dt.to_period("M")
monthly_category = (
    df.groupby(["Month", "Category"])["obrat"]
    .sum()
    .reset_index()
)
pivot = monthly_category.pivot(
    index="Month",
    columns="Category",
    values="obrat"
)

print(pivot)

basket = df.groupby("Transaction ID")["Category"].apply(list)


co_occurrence = Counter()

for categories in basket:
    if "Televize" in categories:
        for cat in categories:
            if cat != "Televize":
                co_occurrence[cat] += 1

# seřazení od nejčastějších
most_common = co_occurrence.most_common()
print(most_common)

# den v týdnu
df["Weekday"] = df["Date"].dt.day_name()

# počet objednávek za den
orders_per_day = (
    df.groupby("Weekday")["Transaction ID"]
    .nunique()
    .sort_values(ascending=False)
)

print(orders_per_day)

# rozdělení intervalů po zvýšení budgetu
mez = pd.to_datetime("2022-03-18")

before = df[df["Date"] < mez]
after = df[df["Date"] >= mez]

# obrat a počet objednávek před a po
orders_before = before["Transaction ID"].nunique()
orders_after = after["Transaction ID"].nunique()

obrat_before = before["obrat"].sum()
obrat_after = after["obrat"].sum()
# velikost intervalů
days_before = (before["Date"].max() - before["Date"].min()).days
days_after = (after["Date"].max() - after["Date"].min()).days
# zohlednění velikosti intervalů
orders_per_day_before = orders_before / days_before
orders_per_day_after = orders_after / days_after
obrat_per_day_before = obrat_before / days_before
obrat_per_day_after = obrat_after / days_after
# změna počtu objednávek a obratu po zvýšení budgetu
print((orders_per_day_after / orders_per_day_before - 1) * 100)
print((obrat_per_day_after/obrat_per_day_before -1) * 100)

#print do excelu
with pd.ExcelWriter("report.xlsx") as writer:
    category_obrat.to_excel(writer, sheet_name="Kategorie")
    pivot.to_excel(writer, sheet_name="Mesice_kategorie")
    orders_per_day.to_excel(writer, sheet_name="Dny_v_tydnu")