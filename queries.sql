-- 1. Top 5 funds by AUM
SELECT f.scheme_name, p.aum_crore
FROM fact_performance p
JOIN dim_fund f ON p.amfi_code = f.amfi_code
ORDER BY p.aum_crore DESC LIMIT 5;

-- 2. Average NAV per month
SELECT strftime('%Y-%m', date) AS month, AVG(nav) AS avg_nav
FROM fact_nav GROUP BY month ORDER BY month;

-- 3. Total AUM by year
SELECT strftime('%Y', date) AS year, SUM(aum_crore) AS total_aum
FROM fact_aum GROUP BY year;

-- 4. Transactions by state
SELECT state, COUNT(*) AS txn_count, SUM(amount_inr) AS total_amt
FROM fact_transactions GROUP BY state ORDER BY total_amt DESC;

-- 5. Funds with expense ratio < 1%
SELECT scheme_name, expense_ratio_pct
FROM dim_fund WHERE expense_ratio_pct < 1;

-- 6. Top 5 funds by 3yr return
SELECT f.scheme_name, p.return_3yr_pct
FROM fact_performance p
JOIN dim_fund f ON p.amfi_code = f.amfi_code
ORDER BY p.return_3yr_pct DESC LIMIT 5;

-- 7. Transactions by type
SELECT transaction_type, COUNT(*) AS txn_count, SUM(amount_inr) AS total_amt
FROM fact_transactions GROUP BY transaction_type;

-- 8. Average Sharpe ratio by category
SELECT f.category, AVG(p.sharpe_ratio) AS avg_sharpe
FROM fact_performance p
JOIN dim_fund f ON p.amfi_code = f.amfi_code
GROUP BY f.category;

-- 9. KYC status count
SELECT kyc_status, COUNT(*) AS count
FROM fact_transactions GROUP BY kyc_status;

-- 10. Funds with anomaly flag
SELECT f.scheme_name, p.anomaly_flag
FROM fact_performance p
JOIN dim_fund f ON p.amfi_code = f.amfi_code
WHERE p.anomaly_flag = 'Anomaly';