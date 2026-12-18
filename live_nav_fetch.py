import requests
import pandas as pd
import time

funds = {
    "HDFC Top 100": "125497",
    "SBI Bluechip": "119551",
    "ICICI Bluechip": "120503",
    "Nippon Large Cap": "118632",
    "Axis Bluechip": "119092",
    "Kotak Bluechip": "120841"
}

rows = []
for name, code in funds.items():
    for attempt in range(3):
        try:
            url = f"https://api.mfapi.in/mf/{code}"
            data = requests.get(url, timeout=60).json()
            for item in data["data"]:
                rows.append({"scheme_name": name, "amfi_code": code,
                             "date": item["date"], "nav": item["nav"]})
            print(f"{name} done")
            break
        except Exception as e:
            print(f"{name} try {attempt+1} failed, retrying...")
            time.sleep(5)

df = pd.DataFrame(rows)
df.to_csv("Data/processed/live_nav.csv", index=False)
print(f"Saved {len(df)} rows to Data/processed/live_nav.csv")