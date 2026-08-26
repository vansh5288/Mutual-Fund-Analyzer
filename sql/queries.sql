SELECT COUNT(*) FROM fact_nav;

SELECT AVG(nav) FROM fact_nav;

SELECT MAX(nav) FROM fact_nav;

SELECT MIN(nav) FROM fact_nav;

SELECT COUNT(*) FROM fact_transactions;

SELECT AVG(amount_inr) FROM fact_transactions;

SELECT transaction_type, COUNT(*)
FROM fact_transactions
GROUP BY transaction_type;

SELECT COUNT(*) FROM fact_performance;

SELECT AVG(return_1yr_pct)
FROM fact_performance;

SELECT AVG(return_3yr_pct)
FROM fact_performance;