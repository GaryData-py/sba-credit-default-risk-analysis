# Commercial Credit Default & Loan Risk Analysis (SBA 7(a) Portfolio)

**Tools:** Python (`pandas`, `numpy`, `scikit-learn`), SQLite / SQL, Tableau Public  
**Data Source:** U.S. Small Business Administration (SBA) 7(a) FOIA Loan-Level Data (FY2020–Present)  
**Interactive Dashboard:** [View Live Dashboard on Tableau Public]([https://public.tableau.com/app/profile/garrett.haupt/viz/SBA7aCreditDefaultRiskDashboard/Dashboard1?publish=yes])

![SBA 7(a) Commercial Credit Risk Dashboard](dashboard_preview.png)

---

## 1. Executive Summary
This project evaluates commercial credit default risk across **82,801 resolved SBA 7(a) small business loans** (`74,600` Paid in Full vs. `8,202` Charged Off), representing **$1.10 billion in total principal charge-offs** and a **9.91% baseline charge-off rate**. 

By combining SQL portfolio segmentation with a class-balanced Random Forest classifier (**0.9010 ROC-AUC**, **77% default recall**), this analysis identifies how interest rate pricing, collateral requirements, loan maturity terms, and industry exposure drive commercial credit losses—and provides actionable underwriting recommendations to mitigate portfolio risk.

---

## 2. Key Financial Findings

### 1. Interest Rate Shock & Default Acceleration
* **9.5x Default Rate Spike:** Charge-off rates escalate sharply from **3.35%** on loans priced under 6.0% (`29,936` loans) to **31.81%** on loans priced at 12.0%+ (`4,417` loans).
* **Peak Dollar Exposure:** While loans at 12%+ carry the highest default frequency, total dollar losses concentrate in the **6.0%–8.99% rate tier**, accounting for **$519.60 million** (47.3%) of all charge-off dollars due to larger average loan sizes (`$451,873`).

| Interest Rate Tier | Resolved Loans | Avg. Loan Size | Charge-Off Rate | Total Charge-Offs ($M) |
| :--- | :---: | :---: | :---: | :---: |
| **1. Under 6.0%** | 29,936 | $726,958 | 3.35% | $240.28M |
| **2. 6.0% – 8.99%** | 30,069 | $451,873 | 9.89% | $519.60M |
| **3. 9.0% – 11.99%** | 18,379 | $332,438 | 15.33% | $267.05M |
| **4. 12.0%+** | 4,417 | $67,345 | 31.81% | $72.23M |

### 2. The Collateral Cushion on Early-Stage Businesses
* **3.8x Risk Reduction:** Uncollateralized new businesses (`≤2 years old`, `CollateralInd = N`) defaulted at **30.57%** (`4,177` loans), compared to **8.13%** (`10,167` loans) for new businesses that pledged collateral.
* Across existing businesses (`>2 years old`), lacking collateral more than doubled default frequency (**16.62%** vs. **6.85%**).

### 3. High-Risk Industry Sectors (NAICS)
* **Highest Default Frequency:** Transportation & Warehousing (**NAICS 48**) recorded the highest charge-off rate at **17.18%** (`$84.82M` lost), followed by Couriers & Messengers (**NAICS 49**) at **14.23%** and Sporting Goods/Hobby Retail (**NAICS 45**) at **13.89%**.
* **Highest Total Dollar Loss:** Construction (**NAICS 23**) generated **$139.25 million** in total charge-offs across `11,054` resolved loans (`10.59%` default rate), followed by Professional & Technical Services (**NAICS 54**) at **$96.64 million**.

---

## 3. Predictive Default Modeling (`train_risk_model.py`)
To evaluate whether default risk can be flagged at loan origination without data leakage, post-origination outcomes (`GrossChargeOffAmount`, `MonthsToDefault`) were strictly excluded. A stratified 80/20 train-test split was used to train a class-balanced `RandomForestClassifier`.

* **ROC-AUC Score:** `0.9010`
* **Charged-Off Class Recall:** `77%` (identifying more than 3 out of 4 eventual defaults)
* **Overall Accuracy:** `86%`

### Top Pre-Origination Risk Drivers
1. **`TermInMonths` (48.1% importance):** Repayment horizon is the strongest structural predictor of loan survival.
2. **`InitialInterestRate` (17.3% importance):** Reflects risk-based pricing and debt-service burden.
3. **`GrossApproval` (13.9% importance):** Principal exposure and repayment scale.
4. **`CollateralInd_Y` (4.2% importance):** Presence of pledged business/personal collateral.
5. **`JobsSupported` (4.1% importance):** Operational scale of the borrowing business.

---

## 4. Actionable Underwriting Recommendations
1. **Require Collateral or Co-Signers for Early-Stage Borrowers:** Mandate collateral coverage or stricter debt-service coverage ratios (DSCR) for businesses under 2 years old, where uncollateralized loans experience a **30.57%** charge-off rate.
2. **Tighten Pricing & Stress-Testing Above 9% APR:** Apply cash-flow stress testing to variable-rate and high-APR originations (`9.0%+`), where default rates exceed **15%–31%**.
3. **Cap Concentration Limits in High-Loss NAICS Sectors:** Implement enhanced industry-specific underwriting reviews for **Transportation (NAICS 48)** and **Construction (NAICS 23)** to curb both default frequency and dollar severity.

---

## 5. Repository Structure & How to Reproduce
* `clean_sba_loans.py` — Cleans raw SBA 7(a) FOIA CSV records, standardizes agency status whitespace (`"P I F"` vs. `"CHGOFF"`), engineers guarantee ratios and 2-digit NAICS sectors, and exports `sba_7a_cleaned.csv`.
* `run_sql_analysis.py` — Loads cleaned records into a local SQLite database (`sba_risk.db`) and executes analytical SQL queries (CTEs, `CASE` bucketing, and `RANK()` window functions) to output `summary_by_rate_tier.csv` and `summary_by_industry.csv`.
* `train_risk_model.py` — Trains the balanced Random Forest model on pre-origination features, prints classification metrics, and exports `model_feature_importance.csv`.