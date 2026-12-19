"""Step 5: data cleaning and preparation.

clean() returns the cleaned table and a log: one entry per check, with how many
rows it affected, so the report can show exactly what was done to the data.
"""

import numpy as np
import pandas as pd

from config import (AGE_RANGE, BLOOD_GROUPS, CITY_STATE, DONATION_GAP_DAYS, FILE_DATE_FORMAT, GENDERS,
                    HEMOGLOBIN_RANGE, MEDICAL_CONDITIONS, MIN_HEMOGLOBIN, MIN_WEIGHT, SAFE_CONDITIONS,
                    WEIGHT_RANGE)
from data_science.settings import (ACTIVE_DAYS, AGE_BINS, AGE_LABELS, COLUMN_NAMES, PERSONAL_COLUMNS,
                                   STATE_REGION)

INDIAN_MOBILE = r"^[6-9]\d{9}$"   # 10 digits starting with 6, 7, 8 or 9


IQR_COLUMNS = ("age", "weight_kg", "hemoglobin", "total_donations")


# Lab 9
def iqr_bounds(values):
    """Lower and upper outlier limits of the IQR rule: Q1 - 1.5*IQR and Q3 + 1.5*IQR."""
    q1, q3 = values.quantile(0.25), values.quantile(0.75)
    iqr = q3 - q1
    return q1 - 1.5 * iqr, q3 + 1.5 * iqr


class CleaningLog:
    """Collects what each cleaning step found and did."""

    def __init__(self):
        self.steps = []

    def add(self, step, found, action):
        self.steps.append({"step": step, "rows": int(found), "action": action})


def _standardise_text(df):
    """Trim spaces everywhere and put category values into one consistent spelling."""
    df = df.apply(lambda col: col.str.strip())
    df["gender"] = df["gender"].str.title()
    df["blood_group"] = df["blood_group"].str.upper().str.replace(" ", "")
    df["city"] = df["city"].str.title()
    df["eligible_label"] = df["eligible_label"].str.title()
    return df


def clean(raw):
    log = CleaningLog()
    # Lab 9
    df = raw.rename(columns=COLUMN_NAMES).copy()
    # Lab 9
    df = _standardise_text(df)

    # Lab 9
    # 1. Missing values: blanks become real missing values (NaN).
    df = df.replace({"": np.nan})
    missing = int(df.isna().sum().sum())
    log.add("Missing values", missing, "Counted blanks in every column; none can be used as-is")

    # Lab 9
    # 2. Duplicates.
    exact = df.duplicated()
    log.add("Exact duplicate rows", exact.sum(), "Removed")
    df = df[~exact]
    same_id = df["donor_id"].duplicated()
    log.add("Repeated donor IDs", same_id.sum(), "Kept the first record of each ID")
    df = df[~same_id]
    shared_email = df["email"].notna() & df["email"].duplicated(keep=False)
    log.add("Same email on two different donors", shared_email.sum(),
            "Kept both (age, city and group differ, so they are different people); flagged")
    df["shared_email"] = shared_email

    # Lab 9
    # 3. Data types: text -> numbers and dates (anything unreadable becomes missing).
    for column in ("age", "total_donations", "weight_kg", "hemoglobin"):
        df[column] = pd.to_numeric(df[column], errors="coerce")
    never = df["last_donation_date"].eq("Never")
    df["last_donation_date"] = pd.to_datetime(df["last_donation_date"].where(~never), format=FILE_DATE_FORMAT,
                                              errors="coerce")
    df["registration_date"] = pd.to_datetime(df["registration_date"], format=FILE_DATE_FORMAT, errors="coerce")
    df["has_donated"] = ~never

    # Lab 7, Lab 9
    # 4. Invalid categories and required fields: rows we cannot use are removed.
    bad_category = (~df["gender"].isin(GENDERS) | ~df["blood_group"].isin(BLOOD_GROUPS)
                    | ~df["city"].isin(CITY_STATE) | ~df["medical_condition"].isin(MEDICAL_CONDITIONS))
    log.add("Unknown gender, blood group, city or condition", bad_category.sum(), "Removed")
    df = df[~bad_category]

    # Lab 9
    # 5. Out-of-range or unreadable numbers: set to missing, then filled with the median.
    rules = {"age": AGE_RANGE, "weight_kg": WEIGHT_RANGE, "hemoglobin": HEMOGLOBIN_RANGE}
    for column, (low, high) in rules.items():
        bad = df[column].isna() | ~df[column].between(low, high)
        # Lab 7
        df.loc[bad, column] = np.nan
        if column == "hemoglobin":   # hemoglobin differs a lot by gender, so fill within each gender
            # Lab 7
            df[column] = df[column].fillna(df.groupby("gender")[column].transform("median"))
        else:
            df[column] = df[column].fillna(df[column].median())
        log.add(f"Missing or impossible {column}", bad.sum(), "Filled with the median")
    bad_total = df["total_donations"].isna() | (df["total_donations"] < 0)
    df.loc[bad_total, "total_donations"] = np.nan
    log.add("Missing or negative total donations", bad_total.sum(), "Filled from the donation date (0 or 1)")
    df["total_donations"] = df["total_donations"].fillna(df["has_donated"].astype(int))
    df[["age", "total_donations"]] = df[["age", "total_donations"]].astype(int)

    # Lab 9
    # 6. Consistency between columns.
    mismatch = (df["total_donations"] == 0) != ~df["has_donated"]
    log.add("Total donations disagrees with 'Never'", mismatch.sum(), "Fixed so the two agree")
    df.loc[mismatch & df["has_donated"], "total_donations"] = 1
    df.loc[mismatch & ~df["has_donated"], "total_donations"] = 0
    wrong_state = df["state"] != df["city"].map(CITY_STATE)
    log.add("State does not match the city", wrong_state.sum(), "State re-derived from the city")
    df["state"] = df["city"].map(CITY_STATE)
    before_reg = df["last_donation_date"] < df["registration_date"]
    log.add("Last donation earlier than registration", before_reg.sum(),
            "Kept (may have donated before joining); flagged")
    df["donated_before_registration"] = before_reg

    # Lab 9
    # 7. Suspicious piles of identical values at the edge of a range (likely cut-off values).
    floor_date = df["last_donation_date"].min()
    flags = {
        "age_at_minimum": df["age"] == df["age"].min(),
        "weight_at_minimum": df["weight_kg"] == df["weight_kg"].min(),
        "date_at_minimum": df["last_donation_date"] == floor_date,
    }
    for name, mask in flags.items():
        df[name] = mask
    log.add("Piles of values at the minimum (age, weight, oldest date)",
            sum(int(mask.sum()) for mask in flags.values()),
            "Kept but flagged as probable cut-off values; treated with care in the analysis")

    # Lab 9
    # 7b. Outliers with the IQR method: below Q1 - 1.5*IQR or above Q3 + 1.5*IQR.
    #     They are kept (flagged), because these are realistic donors, not data errors.
    outlier_rows = pd.Series(False, index=df.index)
    for column in IQR_COLUMNS:
        low, high = iqr_bounds(df[column])
        outliers = (df[column] < low) | (df[column] > high)
        df[f"{column}_outlier"] = outliers
        outlier_rows |= outliers
    log.add("Outliers by the IQR rule (age, weight, hemoglobin, donations)", outlier_rows.sum(),
            "Kept but flagged: values are realistic, so removing them would lose real donors")

    invalid_phone = ~df["contact_number"].fillna("").str.match(INDIAN_MOBILE)
    log.add("Contact number is not a valid Indian mobile", invalid_phone.sum(),
            "Counted only; contact details are removed from the processed file")

    # Lab 9
    # 8. Privacy: personal identifiers are not needed for analysis.
    df = df.drop(columns=list(PERSONAL_COLUMNS))
    log.add("Personal columns (name, phone, email)", len(df), "Dropped from the processed dataset")

    # Lab 9
    # 9. New features for analysis.
    snapshot = max(df["last_donation_date"].max(), df["registration_date"].max())
    df["snapshot_date"] = snapshot
    df["days_since_last"] = (snapshot - df["last_donation_date"]).dt.days
    df["years_registered"] = ((snapshot - df["registration_date"]).dt.days / 365.25).round(1)
    # Lab 9
    df["age_group"] = pd.cut(df["age"], bins=AGE_BINS, labels=AGE_LABELS)
    df["region"] = df["state"].map(STATE_REGION)
    df["low_hemoglobin"] = df["hemoglobin"] < MIN_HEMOGLOBIN
    df["low_weight"] = df["weight_kg"] < MIN_WEIGHT
    df["has_condition"] = ~df["medical_condition"].isin(SAFE_CONDITIONS)
    df["health_eligible"] = ~(df["low_hemoglobin"] | df["low_weight"] | df["has_condition"])
    df["rested"] = df["days_since_last"].isna() | (df["days_since_last"] >= DONATION_GAP_DAYS)
    df["can_donate_now"] = df["health_eligible"] & df["rested"]
    df["ineligible_reason"] = np.select(
        [df["has_condition"], df["low_hemoglobin"] & df["low_weight"], df["low_hemoglobin"], df["low_weight"],
         ~df["rested"]],
        ["Medical condition", "Low hemoglobin + weight", "Low hemoglobin", "Weight under 50 kg",
         "Donated < 120 days ago"],
        default="Can donate",
    )
    df["activity"] = np.select(
        [~df["has_donated"], df["days_since_last"] <= ACTIVE_DAYS],
        ["Never donated", "Active (last 12 months)"], default="Lapsed (over 12 months)",
    )
    # Lab 9
    label_mismatch = (df["eligible_label"] == "Yes") != df["health_eligible"]
    log.add("Our eligibility rules vs the dataset's 'Eligible' column", label_mismatch.sum(),
            "Disagreements (0 means our rules reproduce the label exactly)")
    return df.reset_index(drop=True), log.steps
