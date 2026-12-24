import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

os.makedirs("reports/charts", exist_ok=True)

nav = pd.read_csv("data/processed/nav_history.csv", parse_dates=["date"])
inv = pd.read_csv("data/processed/investor_transactions.csv", parse_dates=["transaction_date"])
port = pd.read_csv("data/processed/portfolio_holdings.csv")
perf = pd.read_csv("data/processed/scheme_performance.csv")
funds = pd.read_csv("data/processed/fund_master.csv")

nav = nav.sort_values(["amfi_code", "date"])
nav["daily_return"] = nav.groupby("amfi_code")["nav"].pct_change()

# 1. Historical VaR (95%) & CVaR
rows = []
for code, g in nav.groupby("amfi_code"):
    r = g["daily_return"].dropna()
    var95 = np.percentile(r, 5)
    cvar95 = r[r <= var95].mean()
    rows.append({"amfi_code": code, "VaR_95_pct": var95*100, "CVaR_95_pct": cvar95*100})

var_df = pd.DataFrame(rows).merge(perf[["amfi_code","scheme_name"]], on="amfi_code", how="left")
var_df = var_df.sort_values("VaR_95_pct")
var_df.to_csv("var_cvar_report.csv", index=False)
print("\nVaR/CVaR Report:")
print(var_df.to_string())

plt.figure(figsize=(12,6))
plt.barh(var_df["scheme_name"].str[:35], var_df["VaR_95_pct"])
plt.title("Historical VaR 95% by Fund"); plt.xlabel("VaR %")
plt.tight_layout(); plt.savefig("reports/charts/18_var_chart.png", dpi=150); plt.close()

# 2. Rolling 90-day Sharpe Ratio - Top 5 funds
top5 = perf.nlargest(5, "sharpe_ratio")
plt.figure(figsize=(12,6))
for _, row in top5.iterrows():
    g = nav[nav["amfi_code"] == row["amfi_code"]].copy()
    g["rolling_sharpe"] = (g["daily_return"].rolling(90).mean() / g["daily_return"].rolling(90).std()) * np.sqrt(252)
    plt.plot(g["date"], g["rolling_sharpe"], label=row["scheme_name"][:35])
plt.title("Rolling 90-Day Sharpe Ratio (Top 5 Funds)"); plt.ylabel("Sharpe Ratio")
plt.legend(fontsize=7); plt.grid(alpha=.3)
plt.tight_layout(); plt.savefig("reports/charts/19_rolling_sharpe.png", dpi=150); plt.close()

# 3. Investor Cohort Analysis
inv["year"] = inv["transaction_date"].dt.year
first_year = inv.groupby("investor_id")["year"].min().rename("cohort_year")
inv = inv.merge(first_year, on="investor_id", how="left")

sip_inv = inv[inv["transaction_type"].str.contains("SIP", case=False, na=False)]
cohort = sip_inv.groupby("cohort_year").agg(
    avg_sip_amount=("amount_inr", "mean"),
    total_invested=("amount_inr", "sum"),
    num_investors=("investor_id", "nunique"),
    num_transactions=("amount_inr", "count")
).reset_index()
cohort.to_csv("cohort_analysis.csv", index=False)
print("\nCohort Analysis:")
print(cohort.to_string())

plt.figure(figsize=(10,6))
plt.bar(cohort["cohort_year"].astype(str), cohort["avg_sip_amount"])
plt.title("Average SIP Amount by Investor Cohort"); plt.ylabel("Avg SIP Amount (INR)")
plt.tight_layout(); plt.savefig("reports/charts/20_cohort_avg_sip.png", dpi=150); plt.close()

plt.figure(figsize=(10,6))
plt.bar(cohort["cohort_year"].astype(str), cohort["total_invested"])
plt.title("Total Invested by Investor Cohort"); plt.ylabel("Total Invested (INR)")
plt.tight_layout(); plt.savefig("reports/charts/21_cohort_total.png", dpi=150); plt.close()

# 4. SIP Continuity Analysis
continuity = []
for investor, g in sip_inv.sort_values("transaction_date").groupby("investor_id"):
    if len(g) >= 6:
        gaps = g["transaction_date"].diff().dt.days.dropna()
        avg_gap = gaps.mean()
        continuity.append({
            "investor_id": investor,
            "sip_count": len(g),
            "avg_gap_days": avg_gap,
            "at_risk": avg_gap > 35
        })

cont_df = pd.DataFrame(continuity)
cont_df.to_csv("sip_continuity.csv", index=False)
at_risk = cont_df[cont_df["at_risk"]]
print(f"\nSIP Continuity: {len(cont_df)} investors with 6+ SIPs")
print(f"At-risk investors (avg gap > 35 days): {len(at_risk)} ({len(at_risk)/len(cont_df)*100:.1f}%)")

plt.figure(figsize=(10,6))
plt.hist(cont_df["avg_gap_days"], bins=30)
plt.axvline(35, color="red", linestyle="--", label="35 days threshold")
plt.title("SIP Gap Distribution"); plt.xlabel("Avg Gap Days"); plt.legend()
plt.tight_layout(); plt.savefig("reports/charts/22_sip_continuity.png", dpi=150); plt.close()

# 5. Fund Recommender
def recommend_funds(risk_appetite):
    risk_appetite = risk_appetite.lower()
    if risk_appetite == "low":
        filtered = perf[perf["std_dev_ann_pct"] < 10]
    elif risk_appetite == "moderate":
        filtered = perf[(perf["std_dev_ann_pct"] >= 10) & (perf["std_dev_ann_pct"] <= 18)]
    elif risk_appetite == "high":
        filtered = perf[perf["std_dev_ann_pct"] > 18]
    else:
        print("Enter low / moderate / high")
        return
    top3 = filtered.nlargest(3, "sharpe_ratio")[["scheme_name","category","return_3yr_pct","sharpe_ratio","std_dev_ann_pct"]]
    print(f"\nTop 3 Funds for {risk_appetite} risk:")
    print(top3.to_string(index=False))
    return top3

for risk in ["low", "moderate", "high"]:
    recommend_funds(risk)

# 6. Sector Concentration (HHI)
hhi_rows = []
for code, g in port.groupby("amfi_code"):
    weights = g.groupby("sector")["weight_pct"].sum() / 100
    hhi = (weights ** 2).sum()
    hhi_rows.append({"amfi_code": code, "HHI": hhi})

hhi_df = pd.DataFrame(hhi_rows).merge(perf[["amfi_code","scheme_name"]], on="amfi_code", how="left")
hhi_df = hhi_df.sort_values("HHI", ascending=False)
hhi_df.to_csv("sector_hhi.csv", index=False)
print("\nSector HHI (higher = more concentrated):")
print(hhi_df.to_string())

plt.figure(figsize=(12,6))
plt.barh(hhi_df["scheme_name"].str[:35], hhi_df["HHI"])
plt.title("Sector Concentration (HHI) by Fund"); plt.xlabel("HHI")
plt.tight_layout(); plt.savefig("reports/charts/23_sector_hhi.png", dpi=150); plt.close()

print("\nAdvanced Analytics Done!")