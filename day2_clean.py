import pandas as pd
import numpy as np
import os

os.makedirs("data/processed", exist_ok=True)

def save(df, name):
    df.to_csv(f"data/processed/{name}.csv", index=False)
    print(name, df.shape)

# 1. NAV History
nav = pd.read_excel("data/raw/bluestock-02_nav_history.xlsx")
nav["date"] = pd.to_datetime(nav["date"], errors="coerce")
nav["nav"] = pd.to_numeric(nav["nav"], errors="coerce")
nav = nav.dropna(subset=["amfi_code", "date", "nav"])
nav = nav[nav["nav"] > 0].drop_duplicates(["amfi_code", "date"]).sort_values(["amfi_code", "date"])

filled = []
for code, g in nav.groupby("amfi_code"):
    g = g.set_index("date").reindex(pd.date_range(g["date"].min(), g["date"].max(), freq="D"))
    g["amfi_code"] = code
    g["nav"] = g["nav"].ffill()
    filled.append(g.reset_index().rename(columns={"index": "date"}))
nav = pd.concat(filled).sort_values(["amfi_code", "date"])
save(nav, "nav_history")

# 2. Investor Transactions
txn = pd.read_excel("data/raw/bluestock-08_investor_transactions.xlsx")
txn["transaction_date"] = pd.to_datetime(txn["transaction_date"], errors="coerce")
txn["amount_inr"] = pd.to_numeric(txn["amount_inr"], errors="coerce")
mapping = {"sip": "SIP", "lumpsum": "Lumpsum", "lump sum": "Lumpsum", "redemption": "Redemption"}
txn["transaction_type"] = txn["transaction_type"].astype(str).str.strip().str.lower().map(mapping)
txn["kyc_status"] = txn["kyc_status"].astype(str).str.strip().str.title()
txn = txn[txn["kyc_status"].isin(["Verified", "Pending", "Rejected"])]
txn = txn.dropna(subset=["transaction_date", "transaction_type"])
txn = txn[txn["amount_inr"] > 0].drop_duplicates()
save(txn, "investor_transactions")

# 3. Scheme Performance
perf = pd.read_excel("data/raw/bluestock-07_scheme_performance.xlsx")
num_cols = ["return_1yr_pct","return_3yr_pct","return_5yr_pct","benchmark_3yr_pct","alpha","beta","sharpe_ratio","sortino_ratio","std_dev_ann_pct","max_drawdown_pct","aum_crore","expense_ratio_pct"]
for c in num_cols:
    perf[c] = pd.to_numeric(perf[c], errors="coerce")
perf["anomaly_flag"] = np.where(
    (perf["expense_ratio_pct"] < 0.1) | (perf["expense_ratio_pct"] > 2.5) |
    (perf["return_1yr_pct"].abs() > 100) | (perf["return_3yr_pct"].abs() > 100),
    "Anomaly", "OK")
print(perf["anomaly_flag"].value_counts())
perf = perf.drop_duplicates(["amfi_code"])
save(perf, "scheme_performance")

# 4. Remaining 7 files
files = {
    "fund_master": "bluestock1_fund_master.xlsx",
    "aum_by_fund_house": "bluestock-03_aum_by_fund_house.xlsx",
    "monthly_sip_inflows": "bluestock-04_monthly_sip_inflows.xlsx",
    "category_inflows": "bluestock-05_category_inflows.xlsx",
    "industry_folio_count": "bluestock-06_industry_folio_count.xlsx",
    "portfolio_holdings": "bluestock-09_portfolio_holdings.xlsx",
    "benchmark_indices": "bluestock-10_benchmark_indices.xlsx",
}
for name, file in files.items():
    df = pd.read_excel(f"data/raw/{file}")
    df.columns = df.columns.str.strip().str.lower()
    for c in df.columns:
        if "date" in c or c == "month":
            df[c] = pd.to_datetime(df[c], errors="coerce")
    df = df.drop_duplicates()
    save(df, name)

print("Done - 10 cleaned CSVs ready")