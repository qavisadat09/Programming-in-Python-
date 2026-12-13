
"""
from pathlib import Path

import pandas as pd

pd.set_option("display.max_columns", 30)
pd.set_option("display.width", 160)

DATA_PATH = Path(__file__).parent.parent / "data" / "blood_donation.csv"

# Series and DataFrame
hemoglobin = pd.Series([13.6, 14.0, 12.5, 14.8])
print(hemoglobin)

donors_example = pd.DataFrame({
    "Name": ["Sangeeta Menon", "Meena Iyer", "Priya Nair"],
    "Age": [38, 49, 29],
    "Blood_Group": ["O+", "B+", "B+"],
})
print(donors_example)

# Load the dataset ("None" in Medical_Condition means no condition, so keep it as text)
df = pd.read_csv(DATA_PATH, dtype={"Contact_Number": str}, keep_default_na=False)


# 1.

print(df.head(10))

print("Shape:", df.shape)

print(df.columns)

print(df.dtypes)
df.info()

print(df.describe())

numerical = df.select_dtypes(include="number").columns.tolist()
categorical = df.select_dtypes(exclude="number").columns.tolist()
print("Numerical:", numerical)
print("Categorical:", categorical)

#2.

print(df["Blood_Group"])
print(df["Age"])


print(df[["Full_Name", "Blood_Group", "City"]])


print(df.loc[0:4, ["Donor_ID", "Full_Name", "Age", "Blood_Group"]])


print(df.iloc[0:5, 0:5])

print(df[df["Hemoglobin_g_dL"] < 12.5])

print(df[df["Blood_Group"] == "O-"])

print(df[(df["Blood_Group"] == "O-") &
         (df["Eligible_for_Donation"] == "Yes") &
         (df["State"] == "Maharashtra")])


#3.


print(df.sort_values(by="Age"))


print(df.sort_values(by="Total_Donations", ascending=False))


print(df.nlargest(10, "Hemoglobin_g_dL"))

print("Mean weight:", df["Weight_kg"].mean())
print("Median weight:", df["Weight_kg"].median())

print("Max age:", df["Age"].max())
print("Min age:", df["Age"].min())


print(df["Blood_Group"].value_counts())


print(df.groupby("Gender")["Hemoglobin_g_dL"].mean())


#4.

print("Records:", df.shape[0], "Attributes:", df.shape[1])


print("Numerical:", numerical)
print("Categorical:", categorical)


print(df[numerical].mean().sort_values(ascending=False))


print(df["Medical_Condition"].value_counts())


print(df.groupby("Gender")["Hemoglobin_g_dL"].agg(["mean", "min", "max"]))

print(df.nlargest(10, "Total_Donations"))

df["is_eligible"] = df["Eligible_for_Donation"] == "Yes"
print(df.groupby("City")["is_eligible"].mean().sort_values(ascending=False).head(5))

rh_negative = df[df["Blood_Group"].str.endswith("-")]
print(rh_negative.groupby("Blood_Group")["is_eligible"].sum())
"""