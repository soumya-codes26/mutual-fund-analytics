import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

os.makedirs("reports/charts", exist_ok=True)
plt.rcParams["figure.figsize"] = (12, 6)

def save(name):
    plt.tight_layout()
    plt.savefig(f"reports/charts/{name}.png", dpi=150)
    plt.close()
    print(name)

nav = pd.read_csv("data/processed/nav_history.csv", parse_dates=["date"])
aum = pd.read_csv("data/processed/aum_by_fund_house.csv", parse_dates=["date"])
sip = pd.read_csv("data/processed/monthly_sip_inflows.csv")
cat = pd.read_csv("data/processed/category_inflows.csv")
inv = pd.read_csv("data/processed/investor_transactions.csv", parse_dates=["transaction_date"])
folio = pd.read_csv("data/processed/industry_folio_count.csv")
port = pd.read_csv("data/processed/portfolio_holdings.csv")
perf = pd.read_csv("data/processed/scheme_performance.csv")
funds = pd.read_csv("data/processed/fund_master.csv")

# 1. Daily NAV trend - top 5 funds by AUM
top5 = perf.nlargest(5, "aum_crore")
for _, r in top5.iterrows():
    g = nav[nav["amfi_code"] == r["amfi_code"]]
    plt.plot(g["date"], g["nav"], label=r["scheme_name"][:35])
plt.title("Daily NAV Trend (Top 5 Funds)"); plt.ylabel("NAV"); plt.legend(fontsize=7); plt.grid(alpha=.3); save("01_nav_trend")

# 2. AUM growth by fund house
for house, g in aum.groupby("fund_house"):
    plt.plot(g["date"], g["aum_lakh_crore"], label=house)
plt.title("AUM Growth by Fund House"); plt.ylabel("AUM (Lakh Crore)"); plt.legend(fontsize=7); plt.grid(alpha=.3); save("02_aum_growth")

# 3. AUM bar chart - latest year
latest = aum[aum["date"] == aum["date"].max()].sort_values("aum_crore")
plt.barh(latest["fund_house"], latest["aum_crore"])
plt.title(f"AUM by Fund House ({aum['date'].max().year})"); plt.xlabel("AUM (Crore)"); save("03_aum_bar_latest")

# 4. SIP inflow time-series + YoY growth
sip["month"] = pd.to_datetime(sip["month"])
fig, ax1 = plt.subplots(figsize=(12,6))
ax1.plot(sip["month"], sip["sip_inflow_crore"], marker="o", label="SIP Inflow")
ax1.set_ylabel("SIP Inflow (Crore)")
ax2 = ax1.twinx()
ax2.plot(sip["month"], sip["yoy_growth_pct"], color="orange", marker="s", label="YoY Growth %")
ax2.set_ylabel("YoY Growth %")
plt.title("Monthly SIP Inflow & YoY Growth"); fig.tight_layout(); plt.savefig("reports/charts/04_sip_inflow_yoy.png", dpi=150); plt.close(); print("04_sip_inflow_yoy")

# 5. Category inflow heatmap
pivot = cat.pivot_table(index="category", columns="month", values="net_inflow_crore", aggfunc="sum").fillna(0)
plt.figure(figsize=(14,6)); plt.imshow(pivot, aspect="auto", cmap="RdYlGn")
plt.colorbar(label="Net Inflow (Crore)"); plt.yticks(range(len(pivot)), pivot.index)
plt.xticks(range(len(pivot.columns)), pivot.columns, rotation=90, fontsize=7)
plt.title("Category Inflow Heatmap"); save("05_category_heatmap")

# 6. Investor age distribution
inv["age_group"].value_counts().plot(kind="bar")
plt.title("Investor Age Group Distribution"); plt.ylabel("Transactions"); plt.xticks(rotation=0); save("06_age_distribution")

# 7. SIP amount box plot by age group
sip_inv = inv[inv["transaction_type"].str.contains("SIP", case=False, na=False)]
groups = [g["amount_inr"].values for _, g in sip_inv.groupby("age_group")]
plt.boxplot(groups, tick_labels=sorted(sip_inv["age_group"].unique()))
plt.title("SIP Amount by Age Group"); plt.ylabel("Amount (INR)"); plt.yscale("log"); save("07_sip_amount_age_box")

# 8. Gender split pie
inv["gender"].value_counts().plot(kind="pie", autopct="%1.1f%%")
plt.title("Gender Split"); plt.ylabel(""); save("08_gender_pie")

# 9. Geographic distribution - state bar
inv["state"].value_counts().head(15).sort_values().plot(kind="barh")
plt.title("Transactions by State (Top 15)"); plt.xlabel("Transactions"); save("09_state_distribution")

# 10. City tier pie (T30 vs B30)
inv["city_tier"].value_counts().plot(kind="pie", autopct="%1.1f%%")
plt.title("City Tier Distribution (T30 vs B30)"); plt.ylabel(""); save("10_city_tier_pie")

# 11. Folio count growth
folio["month"] = pd.to_datetime(folio["month"])
plt.plot(folio["month"], folio["total_folios_crore"], marker="o")
plt.title("Total Folio Count Growth"); plt.ylabel("Folios (Crore)"); plt.grid(alpha=.3); save("11_folio_growth")

# 12. Folio stacked area
plt.stackplot(folio["month"], folio["equity_folios_crore"], folio["debt_folios_crore"],
              folio["hybrid_folios_crore"], folio["others_folios_crore"],
              labels=["Equity","Debt","Hybrid","Others"])
plt.title("Folio Count by Category"); plt.ylabel("Folios (Crore)"); plt.legend(); save("12_folio_stacked")

# 13. NAV return distribution
nav = nav.sort_values(["amfi_code","date"])
nav["daily_return"] = nav.groupby("amfi_code")["nav"].pct_change()
plt.hist(nav["daily_return"].dropna(), bins=100)
plt.title("Daily NAV Return Distribution"); plt.xlabel("Daily Return"); plt.ylabel("Frequency"); save("13_return_distribution")

# 14. Risk vs Return scatter
plt.scatter(perf["std_dev_ann_pct"], perf["return_3yr_pct"])
for _, r in perf.iterrows():
    plt.annotate(str(r["amfi_code"]), (r["std_dev_ann_pct"], r["return_3yr_pct"]), fontsize=6)
plt.title("Risk vs Return (3 Year)"); plt.xlabel("Std Dev % (Risk)"); plt.ylabel("Return 3yr %"); plt.grid(alpha=.3); save("14_risk_return_scatter")

# 15. Sector allocation donut
sector = port.groupby("sector")["weight_pct"].sum().sort_values(ascending=False)
plt.pie(sector, labels=sector.index, autopct="%1.1f%%", wedgeprops=dict(width=0.45), textprops={"fontsize":8})
plt.title("Sector Allocation"); save("15_sector_donut")

# 16. Correlation matrix - numeric performance metrics
num = perf.select_dtypes(include="number")
corr = num.corr()
plt.figure(figsize=(10,8)); plt.imshow(corr, cmap="coolwarm", vmin=-1, vmax=1); plt.colorbar()
plt.xticks(range(len(corr)), corr.columns, rotation=90, fontsize=7)
plt.yticks(range(len(corr)), corr.columns, fontsize=7)
plt.title("Correlation Matrix"); save("16_correlation_heatmap")

# 17. Transaction amount by type & payment mode
inv.groupby("transaction_type")["amount_inr"].sum().plot(kind="bar")
plt.title("Total Amount by Transaction Type"); plt.ylabel("Amount (INR)"); plt.xticks(rotation=30); save("17_transaction_type_amount")

# Key findings
findings = f"""EDA Key Findings
1. NAV data covers {nav['date'].min().date()} to {nav['date'].max().date()} for {nav['amfi_code'].nunique()} funds.
2. Latest AUM leader is {latest.iloc[-1]['fund_house']} with Rs {latest.iloc[-1]['aum_crore']:,.0f} crore.
3. SIP inflow reached Rs {sip['sip_inflow_crore'].max():,.0f} crore in {sip.loc[sip['sip_inflow_crore'].idxmax(),'month'].date()}.
4. Most transactions are from age group {inv['age_group'].mode()[0]}.
5. Top state by transactions is {inv['state'].mode()[0]}.
6. City tier split: {inv['city_tier'].value_counts(normalize=True).mul(100).round(1).to_dict()}.
7. Gender split: {inv['gender'].value_counts(normalize=True).mul(100).round(1).to_dict()}.
8. Total folios grew from {folio['total_folios_crore'].iloc[0]} crore to {folio['total_folios_crore'].iloc[-1]} crore.
9. Highest 3yr return fund is {perf.loc[perf['return_3yr_pct'].idxmax(),'scheme_name']} at {perf['return_3yr_pct'].max():.1f}%.
10. Largest sector allocation is {sector.index[0]} at {sector.iloc[0]:.1f}% total weight.
"""
open("reports/eda_findings.txt","w").write(findings)
print(findings)
print("EDA Done: 17 charts in reports/charts/")