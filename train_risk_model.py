import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import roc_auc_score, classification_report

# 1. Load cleaned dataset
df = pd.read_csv("sba_7a_cleaned.csv")

# 2. Select pre-origination features (exclude post-loan outcomes like ChargeOffAmount or MonthsToDefault!)
features = [
    "GrossApproval",
    "SBA_Guarantee_Pct",
    "TermInMonths",
    "InitialInterestRate",
    "JobsSupported",
    "CollateralInd",
    "RevolverStatus",
    "BusinessType",
    "BusinessAge",
    "NAICS_Sector"
]

model_df = df[features + ["is_default"]].dropna().copy()

# 3. One-hot encode categorical variables
X = pd.get_dummies(model_df[features], drop_first=True)
y = model_df["is_default"]

# 4. Train / Test split (80% train, 20% test, stratified by default rate)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, random_state=42, stratify=y
)

# 5. Train a balanced Random Forest Classifier
rf = RandomForestClassifier(
    n_estimators=150,
    max_depth=12,
    class_weight="balanced",
    random_state=42,
    n_jobs=-1
)
rf.fit(X_train, y_train)

# 6. Evaluate model performance
y_probs = rf.predict_proba(X_test)[:, 1]
y_preds = rf.predict(X_test)
auc = roc_auc_score(y_test, y_probs)

print(f"Model ROC-AUC Score: {auc:.4f}\n")
print("--- CLASSIFICATION REPORT ---")
print(classification_report(y_test, y_preds, target_names=["Paid in Full (0)", "Charged Off (1)"]))

# 7. Extract Top 10 Drivers of Default Risk
importances = pd.DataFrame({
    "Feature": X.columns,
    "Importance": rf.feature_importances_
}).sort_values("Importance", ascending=False).head(10)

print("--- TOP 10 PREDICTORS OF DEFAULT ---")
print(importances.to_string(index=False))

# Export feature importance for dashboard & GitHub
importances.to_csv("model_feature_importance.csv", index=False)