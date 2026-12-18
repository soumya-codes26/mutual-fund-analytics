import pandas as pd

fund = pd.read_excel("Data/raw/bluestock1_fund_master.xlsx")
nav = pd.read_excel("Data/raw/bluestock-02_nav_history.xlsx")

print("Fund Houses:")
print(fund['fund_house'].unique())
print("\nCategories:")
print(fund['category'].unique())
print("\nSub-Categories:")
print(fund['sub_category'].unique())
print("\nRisk Categories:")
print(fund['risk_category'].unique())

print("\n--- AMFI Code Validation ---")
fund_codes = set(fund['amfi_code'])
nav_codes = set(nav['amfi_code'])
print(f"Fund Master codes: {len(fund_codes)}")
print(f"NAV History codes: {len(nav_codes)}")
print(f"Fund lo undi NAV lo lenivi: {fund_codes - nav_codes}")
print(f"NAV lo undi Fund lo lenivi: {nav_codes - fund_codes}")