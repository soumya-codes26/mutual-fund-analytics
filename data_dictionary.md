# Data Dictionary - Mutual Fund Analytics

## dim_fund
- amfi_code: Unique AMFI code (Primary Key)
- scheme_name: Fund scheme name
- fund_house: AMC / Fund house name
- category: Equity / Debt / Hybrid
- sub_category: Large Cap / Mid Cap / Small Cap etc.
- plan: Direct / Regular
- benchmark: Benchmark index name
- expense_ratio_pct: Annual expense ratio %
- fund_manager: Fund manager name
- risk_category: Moderate / High etc.

## dim_date
- date: Calendar date (Primary Key)
- year, month, quarter, month_name
- is_weekend: 1 if Saturday/Sunday, else 0

## fact_nav
- amfi_code + date: Primary Key
- nav: Daily NAV value

## fact_transactions
- investor_id: Investor ID
- transaction_date, amfi_code
- transaction_type: SIP / Lumpsum / Redemption
- amount_inr: Transaction amount
- state, city, city_tier, age_group, gender
- kyc_status: Verified / Pending / Rejected

## fact_performance
- amfi_code: Primary Key
- return_1yr_pct, return_3yr_pct, return_5yr_pct
- alpha, beta, sharpe_ratio, sortino_ratio
- std_dev_ann_pct, max_drawdown_pct
- aum_crore, expense_ratio_pct
- anomaly_flag: OK / Anomaly

## fact_aum
- date + fund_house: Primary Key
- aum_crore: AUM in crore
- num_schemes: Number of schemes