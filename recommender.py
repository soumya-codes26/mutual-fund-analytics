import pandas as pd

perf = pd.read_csv("data/processed/scheme_performance.csv")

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
    top3 = filtered.nlargest(3, "sharpe_ratio")[["scheme_name", "category", "return_3yr_pct", "sharpe_ratio", "std_dev_ann_pct"]]
    print(f"\nTop 3 Funds for {risk_appetite} risk:")
    print(top3.to_string(index=False))
    return top3

if __name__ == "__main__":
    risk = input("Enter risk appetite: ")
    recommend_funds(risk)