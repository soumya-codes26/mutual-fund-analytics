import pandas as pd
from sqlalchemy import create_engine, text

engine = create_engine("sqlite:///bluestock_mf.db")

with open("schema.sql") as f:
    with engine.connect() as conn:
        for stmt in f.read().split(";"):
            if stmt.strip():
                conn.execute(text(stmt))
        conn.commit()

fund = pd.read_csv("data/processed/fund_master.csv")
fund = fund[["amfi_code","scheme_name","fund_house","category","sub_category","plan","benchmark","expense_ratio_pct","fund_manager","risk_category"]].drop_duplicates("amfi_code")
fund.to_sql("dim_fund", engine, if_exists="replace", index=False)

nav = pd.read_csv("data/processed/nav_history.csv", parse_dates=["date"])
dates = pd.DataFrame({"date": pd.date_range(nav["date"].min(), nav["date"].max())})
dates["year"] = dates["date"].dt.year
dates["month"] = dates["date"].dt.month
dates["quarter"] = dates["date"].dt.quarter
dates["month_name"] = dates["date"].dt.month_name()
dates["is_weekend"] = dates["date"].dt.weekday.isin([5,6]).astype(int)
dates.to_sql("dim_date", engine, if_exists="replace", index=False)

nav.to_sql("fact_nav", engine, if_exists="replace", index=False)

txn = pd.read_csv("data/processed/investor_transactions.csv")
txn.to_sql("fact_transactions", engine, if_exists="replace", index=False)

perf = pd.read_csv("data/processed/scheme_performance.csv")
cols = ["amfi_code","return_1yr_pct","return_3yr_pct","return_5yr_pct","alpha","beta","sharpe_ratio","sortino_ratio","std_dev_ann_pct","max_drawdown_pct","aum_crore","expense_ratio_pct","anomaly_flag"]
perf[cols].to_sql("fact_performance", engine, if_exists="replace", index=False)

aum = pd.read_csv("data/processed/aum_by_fund_house.csv")
aum[["date","fund_house","aum_crore","num_schemes"]].to_sql("fact_aum", engine, if_exists="replace", index=False)

with engine.connect() as conn:
    for t in ["dim_fund","dim_date","fact_nav","fact_transactions","fact_performance","fact_aum"]:
        print(t, conn.execute(text(f"SELECT COUNT(*) FROM {t}")).fetchone()[0])
print("DB loaded: bluestock_mf.db")