import sqlite3
import pandas as pd

# 1. Load your cleaned CSV into a local SQLite database
df = pd.read_csv("sba_7a_cleaned.csv")
conn = sqlite3.connect("sba_risk.db")
df.to_sql("sba_loans", conn, if_exists="replace", index=False)

print(f"Loaded {len(df):,} loans into SQLite database 'sba_risk.db'.\n")

# Query 1: Overall Portfolio Summary & Charge-Off Rate by Interest Rate Tier
q1 = """
SELECT 
    CASE 
        WHEN InitialInterestRate < 6.0 THEN '1. Under 6%'
        WHEN InitialInterestRate BETWEEN 6.0 AND 8.99 THEN '2. 6.0% - 8.99%'
        WHEN InitialInterestRate BETWEEN 9.0 AND 11.99 THEN '3. 9.0% - 11.99%'
        ELSE '4. 12%+'
    END AS rate_tier,
    COUNT(*) AS resolved_loans,
    ROUND(AVG(GrossApproval), 0) AS avg_loan_size,
    ROUND(SUM(is_default) * 100.0 / COUNT(*), 2) AS charge_off_rate_pct,
    ROUND(SUM(GrossChargeOffAmount) / 1000000.0, 2) AS total_chargeoff_millions
FROM sba_loans
GROUP BY rate_tier
ORDER BY rate_tier;
"""

# Query 2: Top 10 Highest-Risk Industry Sectors (Window Function Ranking)
q2 = """
WITH sector_summary AS (
    SELECT 
        NAICS_Sector,
        COUNT(*) AS total_loans,
        SUM(is_default) AS defaulted_loans,
        ROUND(SUM(is_default) * 100.0 / COUNT(*), 2) AS default_rate_pct,
        ROUND(SUM(GrossChargeOffAmount) / 1000000.0, 2) AS total_loss_millions
    FROM sba_loans
    WHERE NAICS_Sector IS NOT NULL AND NAICS_Sector != 'na' AND NAICS_Sector != 'No'
    GROUP BY NAICS_Sector
    HAVING COUNT(*) >= 100
)
SELECT 
    NAICS_Sector,
    total_loans,
    default_rate_pct,
    total_loss_millions,
    RANK() OVER (ORDER BY default_rate_pct DESC) AS risk_rank
FROM sector_summary
ORDER BY risk_rank
LIMIT 10;
"""

# Query 3: Impact of Collateral & Business Age on Default Risk
q3 = """
SELECT 
    BusinessAge,
    CollateralInd,
    COUNT(*) AS loan_count,
    ROUND(SUM(is_default) * 100.0 / COUNT(*), 2) AS default_rate_pct,
    ROUND(AVG(MonthsToDefault), 1) AS avg_months_to_default
FROM sba_loans
WHERE BusinessAge IS NOT NULL
GROUP BY BusinessAge, CollateralInd
ORDER BY default_rate_pct DESC;
"""

for i, query in enumerate([q1, q2, q3], start=1):
    print(f"--- QUERY {i} RESULTS ---")
    result_df = pd.read_sql_query(query, conn)
    print(result_df.to_string(index=False))
    print("\n")

# Export Query 1 and Query 2 results as CSVs for your dashboard later
pd.read_sql_query(q1, conn).to_csv("summary_by_rate_tier.csv", index=False)
pd.read_sql_query(q2, conn).to_csv("summary_by_industry.csv", index=False)

conn.close()