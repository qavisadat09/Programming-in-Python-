
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

DATA_PATH = Path(__file__).parent.parent / "data" / "blood_donation.csv"
"""

"""1.

df = pd.read_csv(DATA_PATH, dtype={"Contact_Number": str}, keep_default_na=False)
print(df.head())
df.info()

# Numerical: Age, Weight_kg, Hemoglobin_g_dL, Total_Donations
# Categorical: Gender, Blood_Group, City, Medical_Condition, Eligible_for_Donation
df["Registration_Year"] = pd.to_datetime(df["Registration_Date"], format="%d-%m-%Y").dt.year

"""
"""
2.

registrations = df["Registration_Year"].value_counts().sort_index().loc[2015:]

plt.plot(registrations.index, registrations.values, marker="o")
plt.title("Donor registrations per year")
plt.xlabel("Year")
plt.ylabel("Number of donors")
plt.show()

"""
"""
3.

plt.scatter(df["Weight_kg"], df["Hemoglobin_g_dL"], s=5, alpha=0.4)
plt.title("Weight vs Hemoglobin")
plt.xlabel("Weight (kg)")
plt.ylabel("Hemoglobin (g/dL)")
plt.show()
"""
"""
4.

group_counts = df["Blood_Group"].value_counts()

plt.bar(group_counts.index, group_counts.values)
plt.title("Number of donors per blood group")
plt.xlabel("Blood group")
plt.ylabel("Number of donors")
plt.show()
"""
"""
5.

plt.hist(df["Age"], bins=24)
plt.title("Distribution of donor age")
plt.xlabel("Age (years)")
plt.ylabel("Frequency")
plt.show()

"""
"""
6.

gender_counts = df["Gender"].value_counts()

plt.pie(gender_counts.values, labels=gender_counts.index, autopct="%1.1f%%")
plt.title("Proportion of donors by gender")
plt.show()

"""
"""
7.

fig, ax = plt.subplots(1, 2, figsize=(12, 4))

ax[0].hist(df["Hemoglobin_g_dL"], bins=30)
ax[0].set_title("Distribution of hemoglobin")

conditions = df["Medical_Condition"].value_counts()
ax[1].bar(conditions.index, conditions.values)
ax[1].set_title("Donors by medical condition")
ax[1].tick_params(axis="x", rotation=45)

plt.tight_layout()
plt.show()
"""


"""
8.

fig, ax = plt.subplots(1, 3, figsize=(15, 4))

ax[0].bar(group_counts.index, group_counts.values)
ax[0].set_title("Donors per blood group")

ax[1].hist(df["Weight_kg"], bins=30)
ax[1].set_title("Distribution of weight")

status = df["Eligible_for_Donation"].value_counts()
ax[2].pie(status.values, labels=status.index, autopct="%1.1f%%")
ax[2].set_title("Eligible for donation")

plt.tight_layout()
plt.show()
"""