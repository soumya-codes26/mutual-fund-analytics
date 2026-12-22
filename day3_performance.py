import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import linregress
import os

os.makedirs("reports", exist_ok=True)
Rf = 0.065

nav = pd.read_csv("data/processed/nav_history.csv", parse_dates=["date"])
bench = pd.read_csv("data/processed/benchmark_indices.csv", parse_dates=["date"])
funds = pd.read_csv("data/processed/fund_master.csv")
perf = pd.read_csv("data/processed/scheme_performance.csv")

nav = nav.sort_values(["amfi_code", "date"])
nav["daily_return"] = nav.groupby("amfi_code")["nav"].pct_change()
print(nav["daily_return"].describe())

def cagr(g, years):
    end = g["date"].max()
    sub = g[g["date"] >= end - pd.DateOffset(years=years)]
    if len(sub) < 10:
        return np.nan
    n = (sub["date"].max() - sub["date"].min()).days / 365.25
    return (sub["nav"].iloc[-1] / sub["nav"].iloc[0]) ** (1/n) - 1

# Benchmark returns - NIFTY100 for alpha/beta
b100 = bench[bench["index_name"] == "NIFTY100"].sort_values("date").copy()
b100["bench_ret"] = b100["close_value"].pct_change()

rows = []
for code, g in nav.groupby("amfi_code"):
    daily = g["daily_return"].dropna()
    ann_ret = daily.mean() * 252
    ann_vol = daily.std() * np.sqrt(252)
    sharpe = (ann_ret - Rf) / ann_vol if ann_vol else np.nan
    downside_dev = daily[daily < 0].std() * np.sqrt(252)
    sortino = (ann_ret - Rf) / downside_dev if downside_dev else np.nan

    dd = g["nav"] / g["nav"].cummax() - 1
    max_dd = dd.min()
    worst_date = g.loc[dd.idxmin(), "date"]

    m = pd.merge(g[["date", "daily_return"]], b100[["date", "bench_ret"]], on="date", how="inner").dropna()
    if len(m) > 30:
        beta, intercept, _, _, _ = linregress(m["bench_ret"], m["daily_return"])
        alpha = intercept * 252
        te = (m["daily_return"] - m["bench_ret"]).std() * np.sqrt(252)
    else:
        alpha, beta, te = np.nan, np.nan, np.nan

    rows.append({
        "amfi_code": code,
        "cagr_1yr_pct": cagr(g, 1) * 100,
        "cagr_3yr_pct": cagr(g, 3) * 100,
        "cagr_5yr_pct": cagr(g, 5) * 100,
        "sharpe_ratio_calc": sharpe,
        "sortino_ratio_calc": sortino,
        "alpha_calc": alpha,
        "beta_calc": beta,
        "max_drawdown_calc_pct": max_dd * 100,
        "worst_drawdown_date": worst_date,
        "tracking_error": te
    })

result = pd.DataFrame(rows)
df = perf.merge(result, on="amfi_code", how="left")
df = df.merge(funds[["amfi_code", "scheme_name"]], on="amfi_code", how="left", suffixes=("", "_master"))
if "scheme_name_master" in df.columns:
    df["scheme_name"] = df["scheme_name"].fillna(df["scheme_name_master"])

def rank_score(s, ascending=True):
    return s.rank(pct=True, ascending=ascending) * 100

df["score"] = (
    0.30 * rank_score(df["cagr_3yr_pct"], True) +
    0.25 * rank_score(df["sharpe_ratio_calc"], True) +
    0.20 * rank_score(df["alpha_calc"], True) +
    0.15 * rank_score(df["expense_ratio_pct"], False) +
    0.10 * rank_score(df["max_drawdown_calc_pct"], False)
)
df = df.sort_values("score", ascending=False).reset_index(drop=True)
df["rank"] = df.index + 1

df.to_csv("fund_scorecard.csv", index=False)
df[["amfi_code", "scheme_name", "alpha_calc", "beta_calc"]].to_csv("alpha_beta.csv", index=False)
print(df[["rank", "scheme_name", "cagr_3yr_pct", "sharpe_ratio_calc", "alpha_calc", "beta_calc", "score"]].head(10).to_string())

# Chart: Top 5 vs NIFTY50 & NIFTY100, 3 years
top5 = df.head(5)["amfi_code"].tolist()
cutoff = nav["date"].max() - pd.DateOffset(years=3)
plt.figure(figsize=(12, 6))
for code in top5:
    g = nav[(nav["amfi_code"] == code) & (nav["date"] >= cutoff)].copy()
    g["rebased"] = g["nav"] / g["nav"].iloc[0] * 100
    name = df.loc[df["amfi_code"] == code, "scheme_name"].values[0][:35]
    plt.plot(g["date"], g["rebased"], label=name)

for idx in ["NIFTY50", "NIFTY100"]:
    b = bench[(bench["index_name"] == idx) & (bench["date"] >= cutoff)].copy()
    b["rebased"] = b["close_value"] / b["close_value"].iloc[0] * 100
    plt.plot(b["date"], b["rebased"], label=idx, linestyle="--", linewidth=2)

plt.title("Top 5 Funds vs NIFTY50 & NIFTY100 (3 Years)")
plt.ylabel("Rebased to 100")
plt.legend(fontsize=7)
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig("benchmark_comparison.png", dpi=150)
print("Done: fund_scorecard.csv, alpha_beta.csv, benchmark_comparison.png")