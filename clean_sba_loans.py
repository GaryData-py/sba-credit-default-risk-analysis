import pandas as pd
import numpy as np

CSV_FILE = "FOIA_7a_FY2020_Present.csv"  # <-- Update to your exact CSV filename!

df = pd.read_csv(CSV_FILE, low_memory=False)

df["LoanStatus"] = df["LoanStatus"].astype(str).str.strip().str.upper()
print("Raw LoanStatus counts:")
print(df["LoanStatus"].value_counts(), "\n")

resolved_df = df[df["LoanStatus"].isin(["P I F", "CHGOFF"])].copy()
resolved_df["is_default"] = np.where(resolved_df["LoanStatus"] == "CHGOFF", 1, 0)

resolved_df["ApprovalDate"] = pd.to_datetime(resolved_df["ApprovalDate"], errors="coerce")
resolved_df["ApprovalYear"] = resolved_df["ApprovalDate"].dt.year
resolved_df["ChargeOffDate"] = pd.to_datetime(resolved_df["ChargeOffDate"], errors="coerce")
resolved_df["MonthsToDefault"] = ((resolved_df["ChargeOffDate"] - resolved_df["ApprovalDate"]).dt.days / 30.44).round(1)

numeric_cols = ["GrossApproval", "SBAGuaranteedApproval", "TermInMonths", "InitialInterestRate", "GrossChargeOffAmount", "JobsSupported"]
for col in numeric_cols:
    if col in resolved_df.columns:
        resolved_df[col] = pd.to_numeric(resolved_df[col], errors="coerce")

resolved_df["GrossChargeOffAmount"] = resolved_df["GrossChargeOffAmount"].fillna(0)
resolved_df["SBA_Guarantee_Pct"] = (resolved_df["SBAGuaranteedApproval"] / resolved_df["GrossApproval"]).round(4)
resolved_df["NAICS_Sector"] = resolved_df["NaicsCode"].astype(str).str.strip().str[:2]
resolved_df["CollateralInd"] = resolved_df["CollateralInd"].fillna("N").astype(str).str.strip()
resolved_df["RevolverStatus"] = resolved_df["RevolverStatus"].fillna(0)

keep_cols = [
    "BorrName", "BorrState", "ProjectState", "BankName", "ApprovalDate",
    "ApprovalFiscalYear", "ApprovalYear", "GrossApproval", "SBAGuaranteedApproval",
    "SBA_Guarantee_Pct", "TermInMonths", "InitialInterestRate",
    "FixedOrVariableInterestInd", "CollateralInd", "RevolverStatus",
    "BusinessType", "BusinessAge", "NAICS_Sector", "NaicsDescription",
    "JobsSupported", "LoanStatus", "is_default", "GrossChargeOffAmount", "MonthsToDefault"
]
final_cols = [c for c in keep_cols if c in resolved_df.columns]
clean_df = resolved_df[final_cols].dropna(subset=["GrossApproval", "InitialInterestRate", "TermInMonths"])

clean_df.to_csv("sba_7a_cleaned.csv", index=False)
print("Saved", len(clean_df), "resolved loans. Overall Charge-Off Rate:", round(clean_df["is_default"].mean() * 100, 2), "%")