"""Paths and constants for the data science part of LifeLink."""

from pathlib import Path

from config import DATA_FILE

PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_FILE = DATA_FILE                                   # the file the LifeLink app reads and writes
PROCESSED_FILE = PROJECT_DIR / "data" / "processed" / "blood_donation_clean.csv"
OUTPUT_DIR = PROJECT_DIR / "outputs"
FIGURE_DIR = OUTPUT_DIR / "figures"
TABLE_DIR = OUTPUT_DIR / "tables"
SUMMARY_FILE = OUTPUT_DIR / "summary.json"

RANDOM_STATE = 42          # fixed seed so every run gives the same split, model and clusters
TEST_SIZE = 0.2

# Original column name -> tidy snake_case name used in the analysis.
COLUMN_NAMES = {
    "Donor_ID": "donor_id", "Full_Name": "full_name", "Gender": "gender", "Age": "age",
    "Blood_Group": "blood_group", "Contact_Number": "contact_number", "Email": "email", "City": "city",
    "State": "state", "Country": "country", "Last_Donation_Date": "last_donation_date",
    "Total_Donations": "total_donations", "Eligible_for_Donation": "eligible_label",
    "Medical_Condition": "medical_condition", "Weight_kg": "weight_kg", "Hemoglobin_g_dL": "hemoglobin",
    "Donation_Center": "donation_center", "Registration_Date": "registration_date",
}

# Direct identifiers removed from the processed dataset (we do not need them for analysis).
PERSONAL_COLUMNS = ("full_name", "contact_number", "email")

# Dictionary: state -> region of India, used to compare parts of the country.
STATE_REGION = {
    "Delhi": "North", "Haryana": "North", "Punjab": "North", "Rajasthan": "North", "Uttar Pradesh": "North",
    "Karnataka": "South", "Tamil Nadu": "South", "Telangana": "South", "Kerala": "South",
    "Andhra Pradesh": "South", "West Bengal": "East", "Bihar": "East", "Gujarat": "West",
    "Maharashtra": "West", "Madhya Pradesh": "Central",
}

AGE_BINS = (17, 25, 35, 45, 55, 65)
AGE_LABELS = ("18-25", "26-35", "36-45", "46-55", "56-65")
ACTIVE_DAYS = 365          # donated within the last year = active donor
