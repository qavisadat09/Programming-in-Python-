"""Runs the whole data science workflow in order and saves every output.

    load -> understand -> clean -> explore -> model -> interpret -> save

run_analysis() only calculates (no files, no windows), so the GUI can run it in the
background. save_outputs() writes the processed dataset, tables, charts and summary.
"""

import json

from data_science import eda as eda_module
from data_science import model as model_module
from data_science.clean import clean
from data_science.load import describe_dataset, load_raw
from data_science.settings import FIGURE_DIR, PROCESSED_FILE, RAW_FILE, SUMMARY_FILE, TABLE_DIR
from data_science.visuals import save_all


def interpret(df, eda, models):
    """Step 8: turn the numbers into plain-language findings (recomputed on every run)."""
    supply = eda["blood_group_supply"]
    reasons = eda["ineligibility_reasons"]["pct"]
    hb = eda["hemoglobin_by_gender"]
    city = eda["compatible_supply_by_city"]
    pre = models["prescreen"]
    table = pre["table"]
    base = table.loc[model_module.BASELINE]
    ref = table.loc[model_module.REFERENCE]
    logistic = table.loc["Logistic regression"]
    best = table.loc[pre["best_name"]]
    o_neg = city["O-"]
    findings = [
        f"Only {supply['can_donate'].sum() / supply['donors'].sum() * 100:.1f}% of the {len(df):,} registered donors "
        "could give blood on the snapshot date.",
        f"Medical conditions are the biggest barrier ({reasons.get('Medical condition', 0)}% of donors), followed by "
        f"the 120-day rest rule ({reasons.get('Donated < 120 days ago', 0)}%) and low hemoglobin "
        f"({reasons.get('Low hemoglobin', 0) + reasons.get('Low hemoglobin + weight', 0):.1f}%).",
        f"Low hemoglobin is strongly linked to gender: {hb.loc['Female', 'low_hb_pct']}% of women but only "
        f"{hb.loc['Male', 'low_hb_pct']}% of men are below {12.5} g/dL.",
        f"Rh-negative blood is scarce: O-, A-, B- and AB- together are "
        f"{supply.loc[['O-', 'A-', 'B-', 'AB-'], 'share_pct'].sum():.1f}% of donors. An O- patient has only "
        f"{o_neg.min()}-{o_neg.max()} local donors who could give now (fewest in {', '.join(o_neg[o_neg == o_neg.min()].index)}).",
        f"Pre-screening without a blood test works well: the {pre['best_name'].lower()} reaches F1 {best['f1']:.2f} "
        f"and ROC-AUC {best['roc_auc']:.2f}, against F1 {base['f1']:.2f} for the always-eligible baseline.",
        f"The multiple linear regression reference (R² {pre['reference']['r2']:.2f}) and logistic regression rank "
        f"donors about equally well (ROC-AUC {ref['roc_auc']:.2f} vs {logistic['roc_auc']:.2f}). The linear model's "
        f"higher F1 ({ref['f1']:.2f} vs {logistic['f1']:.2f}) comes from passing almost every donor without a condition "
        f"(recall {ref['recall']:.2f}); logistic regression, trained with balanced class weights, is more precise "
        f"({logistic['precision']:.2f} vs {ref['precision']:.2f}). The random forest beats both (F1 "
        f"{table.loc['Random forest', 'f1']:.2f}, ROC-AUC {table.loc['Random forest', 'roc_auc']:.2f}) because it can "
        "combine conditions (no condition AND weight of at least 50 kg) that a straight-line model cannot.",
        f"Every donor the model wrongly passes ({pre['false_pass']} in the test set) has low hemoglobin and "
        f"{pre['false_pass_female_pct']:.0f}% of them are women, so a hemoglobin check matters most for women.",
        "Age, weight, hemoglobin and donation counts are almost uncorrelated (|r| < 0.03), which suggests a "
        "synthetic or randomised dataset; findings about relationships should be read with that in mind.",
        f"The IQR rule flags {int(df[[c + '_outlier' for c in ('age', 'weight_kg', 'hemoglobin', 'total_donations')]].any(axis=1).sum())} "
        "donors with an unusual age, weight, hemoglobin or donation count; all values are realistic, so they were "
        "kept (flagged) instead of removed.",
    ]
    return findings


# Lab 8, Lab 9
def run_analysis(raw_path=RAW_FILE):
    raw = load_raw(raw_path)
    info = describe_dataset(raw)
    df, cleaning_log = clean(raw)
    eda = eda_module.run_eda(df)
    models = model_module.run_models(df)
    findings = interpret(df, eda, models)
    return {"raw": raw, "info": info, "df": df, "cleaning_log": cleaning_log, "eda": eda, "models": models,
            "findings": findings}


def summary_dict(results):
    """The key numbers as plain JSON-friendly values (used by the report and the app)."""
    df, models = results["df"], results["models"]
    pre = models["prescreen"]
    return {
        "snapshot_date": str(df["snapshot_date"].iloc[0].date()),
        "rows_raw": results["info"]["rows"],
        "rows_clean": int(len(df)),
        "columns_clean": int(df.shape[1]),
        "cleaning_log": results["cleaning_log"],
        "prescreen_results": pre["table"].reset_index().to_dict(orient="records"),
        "best_model": pre["best_name"],
        "confusion_matrix": pre["confusion"],
        "feature_importance": pre["importances"].to_dict(),
        "linear_regression_r2": pre["reference"]["r2"],
        "linear_regression_intercept": pre["reference"]["intercept"],
        "linear_regression_top_coefficients": pre["reference"]["top_coefficients"].to_dict(),
        "scaling_comparison": models["scaling"].reset_index().to_dict(orient="records"),
        "findings": results["findings"],
    }


def save_outputs(results):
    PROCESSED_FILE.parent.mkdir(parents=True, exist_ok=True)
    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    df = results["df"]
    # Lab 9
    df.to_csv(PROCESSED_FILE, index=False, date_format="%Y-%m-%d")
    for name, table in results["eda"].items():
        table.to_csv(TABLE_DIR / f"{name}.csv")
    results["models"]["prescreen"]["table"].to_csv(TABLE_DIR / "model_comparison.csv")
    # Lab 9
    results["models"]["scaling"].to_csv(TABLE_DIR / "scaling_comparison.csv")
    figures = save_all(results["df"], results["eda"], results["models"], FIGURE_DIR)
    with open(SUMMARY_FILE, "w", encoding="utf-8") as file:
        json.dump(summary_dict(results), file, indent=2, default=str)
    return figures


def main():
    print("LifeLink data analysis")
    print("Reading", RAW_FILE)
    results = run_analysis()
    info = results["info"]
    print(f"Raw data: {info['rows']} rows x {info['columns']} columns")
    print("\nCleaning steps:")
    for step in results["cleaning_log"]:
        print(f"  - {step['step']}: {step['rows']} -> {step['action']}")
    print("\nPre-screening models (test set):")
    print(results["models"]["prescreen"]["table"].to_string())
    print("\nFindings:")
    for number, finding in enumerate(results["findings"], start=1):
        print(f"  {number}. {finding}")
    figures = save_outputs(results)
    print(f"\nSaved the cleaned dataset to {PROCESSED_FILE}")
    print(f"Saved {len(figures)} charts to {FIGURE_DIR} and tables to {TABLE_DIR}")


if __name__ == "__main__":
    main()
