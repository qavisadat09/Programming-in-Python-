"""Fixed values and lookup tables shared by every LifeLink module."""

from pathlib import Path

# Tuples: fixed option lists that should never change while the program runs.
BLOOD_GROUPS = ("A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-")
GENDERS = ("Male", "Female", "Other")
MEDICAL_CONDITIONS = ("None", "Anemia", "Asthma", "Cardiac issues", "Diabetes", "Hypertension",
                      "Infection (resolved)", "Recent Surgery")
DONATION_CENTERS = ("Apollo Hospitals Blood Bank", "City Blood Centre", "Community Blood Bank",
                    "Corporate Health Centre", "Fortis Blood Bank", "Government Blood Bank",
                    "Metro Blood Bank", "NABL Blood Centre", "Private Diagnostic Centre", "Red Cross Blood Bank")

# Dictionary: every city in the data file -> the Indian state it belongs to.
COUNTRY = "India"
CITY_STATE = {
    "Ahmedabad": "Gujarat", "Bengaluru": "Karnataka", "Bhopal": "Madhya Pradesh", "Chennai": "Tamil Nadu",
    "Delhi": "Delhi", "Gurgaon": "Haryana", "Hyderabad": "Telangana", "Jaipur": "Rajasthan",
    "Kanpur": "Uttar Pradesh", "Kolkata": "West Bengal", "Lucknow": "Uttar Pradesh", "Mohali": "Punjab",
    "Mumbai": "Maharashtra", "Nagpur": "Maharashtra", "Patna": "Bihar", "Pune": "Maharashtra",
    "Surat": "Gujarat", "Thiruvananthapuram": "Kerala", "Vadodara": "Gujarat",
    "Visakhapatnam": "Andhra Pradesh",
}
CITIES = tuple(sorted(CITY_STATE))
STATES = tuple(sorted(set(CITY_STATE.values())))

# Simplified eligibility rules (a screening aid only, not medical advice).
AGE_RANGE = (18, 65)          # (minimum, maximum) age in years
MIN_WEIGHT = 50.0             # kg needed to donate
WEIGHT_RANGE = (30.0, 200.0)  # kg, anything outside is treated as a typing mistake
MIN_HEMOGLOBIN = 12.5         # g/dL needed to donate
HEMOGLOBIN_RANGE = (5.0, 25.0)
SAFE_CONDITIONS = {"None"}    # set: medical conditions that still allow donation
DONATION_GAP_DAYS = 120       # minimum days between two donations

DATE_FORMAT = "%Y-%m-%d"       # dates typed in the app
FILE_DATE_FORMAT = "%d-%m-%Y"  # dates stored in the CSV file, e.g. 07-10-2025
DATA_FILE = Path(__file__).parent / "data" / "blood_donation.csv"
ID_PREFIX = "DNR"

# Column order of the CSV file (kept exactly as in the original data set).
CSV_COLUMNS = (
    "Donor_ID", "Full_Name", "Gender", "Age", "Blood_Group", "Contact_Number", "Email", "City", "State",
    "Country", "Last_Donation_Date", "Total_Donations", "Eligible_for_Donation", "Medical_Condition",
    "Weight_kg", "Hemoglobin_g_dL", "Donation_Center", "Registration_Date",
)

# Dictionary: patient (recipient) blood group -> set of donor groups that can give to them.
COMPATIBILITY = {
    "O-": {"O-"},
    "O+": {"O-", "O+"},
    "A-": {"O-", "A-"},
    "A+": {"O-", "O+", "A-", "A+"},
    "B-": {"O-", "B-"},
    "B+": {"O-", "O+", "B-", "B+"},
    "AB-": {"O-", "A-", "B-", "AB-"},
    "AB+": set(BLOOD_GROUPS),  # universal recipient
}
