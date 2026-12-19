"""Step 4: exploratory data analysis. Each function answers one analytical question with a table."""

import pandas as pd

from config import BLOOD_GROUPS, COMPATIBILITY

NUMERIC = ["age", "weight_kg", "hemoglobin", "total_donations", "days_since_last", "years_registered"]


def blood_group_supply(df):
    """Q1: how many donors of each blood group exist, and how many can give right now?"""
    # Lab 7
    table = df.groupby("blood_group").agg(donors=("donor_id", "size"), can_donate=("can_donate_now", "sum"))
    table = table.reindex(BLOOD_GROUPS)
    table["share_pct"] = (table["donors"] / table["donors"].sum() * 100).round(1)
    table["can_donate_pct"] = (table["can_donate"] / table["donors"] * 100).round(1)
    return table


def ineligibility_reasons(df):
    """Q2: why can donors not give blood?"""
    # Lab 7
    counts = df["ineligible_reason"].value_counts()
    return pd.DataFrame({"donors": counts, "pct": (counts / len(df) * 100).round(1)})


def hemoglobin_by_gender(df):
    """Q3: is low hemoglobin linked to gender?"""
    # Lab 7
    table = df.groupby("gender").agg(donors=("donor_id", "size"), mean_hb=("hemoglobin", "mean"),
                                     low_hb=("low_hemoglobin", "sum"))
    table["low_hb_pct"] = (table["low_hb"] / table["donors"] * 100).round(1)
    table["mean_hb"] = table["mean_hb"].round(2)
    return table


def condition_by_age(df):
    """Share of each age group that has a medical condition."""
    # Lab 7
    table = df.groupby("age_group", observed=True).agg(donors=("donor_id", "size"),
                                                       with_condition=("has_condition", "sum"))
    table["pct"] = (table["with_condition"] / table["donors"] * 100).round(1)
    return table


def compatible_supply_by_city(df):
    """Q4: for a patient of each blood group in each city, how many local donors could give now?"""
    # Lab 7
    ready = df[df["can_donate_now"]]
    counts = pd.crosstab(ready["city"], ready["blood_group"]).reindex(columns=list(BLOOD_GROUPS), fill_value=0)
    supply = pd.DataFrame({patient: counts[sorted(donors)].sum(axis=1)
                           for patient, donors in COMPATIBILITY.items()})
    return supply[list(BLOOD_GROUPS)]


def city_overview(df):
    # Lab 7
    table = df.groupby(["city", "state", "region"]).agg(
        donors=("donor_id", "size"), can_donate=("can_donate_now", "sum"),
        o_negative_ready=("blood_group", lambda s: int(((s == "O-") & df.loc[s.index, "can_donate_now"]).sum())))
    table["can_donate_pct"] = (table["can_donate"] / table["donors"] * 100).round(1)
    # Lab 7
    return table.sort_values("can_donate", ascending=False)


def activity_overview(df):
    """Q5: how active are donors (donated in the last year, lapsed, never)?"""
    # Lab 7
    counts = df["activity"].value_counts()
    return pd.DataFrame({"donors": counts, "pct": (counts / len(df) * 100).round(1)})


def trends(df):
    """Donations (last donation dates) and registrations per year."""
    # Lab 7, Lab 8
    donations = df["last_donation_date"].dt.year.value_counts().sort_index()
    registrations = df["registration_date"].dt.year.value_counts().sort_index()
    table = pd.DataFrame({"last_donations": donations, "registrations": registrations}).fillna(0).astype(int)
    table.index = table.index.astype(int)
    return table


def correlations(df):
    # Lab 7
    return df[NUMERIC].corr().round(3)


def top_donors(df, how_many=10):
    """The donors with the most donations (ties broken by the most recent donation)."""
    # Lab 7
    top = df.nlargest(how_many, "total_donations")
    return top[["donor_id", "gender", "age", "blood_group", "city", "total_donations", "last_donation_date"]] \
        .set_index("donor_id")


def run_eda(df):
    """All EDA tables in one dictionary (name -> DataFrame)."""
    return {
        "blood_group_supply": blood_group_supply(df),
        "ineligibility_reasons": ineligibility_reasons(df),
        "hemoglobin_by_gender": hemoglobin_by_gender(df),
        "condition_by_age": condition_by_age(df),
        "compatible_supply_by_city": compatible_supply_by_city(df),
        "city_overview": city_overview(df),
        "activity": activity_overview(df),
        "trends": trends(df),
        "correlations": correlations(df),
        "top_donors": top_donors(df),
    }
