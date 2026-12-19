"""Data model: the Donor class."""

from datetime import date, datetime, timedelta

import validators
from config import (AGE_RANGE, BLOOD_GROUPS, CITIES, CITY_STATE, COUNTRY, DATE_FORMAT, DONATION_GAP_DAYS,
                    FILE_DATE_FORMAT, GENDERS, MEDICAL_CONDITIONS, MIN_HEMOGLOBIN, MIN_WEIGHT, SAFE_CONDITIONS)
from exceptions import ValidationError


def read_file_date(text):
    """Turn a CSV date such as '07-10-2025' into a date; 'Never' or blank becomes None."""
    text = str(text).strip()
    if text in ("", "Never"):
        return None
    return datetime.strptime(text, FILE_DATE_FORMAT).date()


def write_file_date(value):
    return value.strftime(FILE_DATE_FORMAT) if value else "Never"


class Donor:
    """A registered blood donor, their location in India and their donation record."""

    def __init__(self, donor_id, name, gender, age, weight, blood_group, city, hemoglobin=13.5,
                 medical_condition="None", last_donation_date=None, total_donations=0, contact_number="",
                 email="", donation_center="", registration_date=None):
        self.donor_id = donor_id
        self.name = name
        self.gender = gender
        self.age = age
        self.weight = weight
        self.blood_group = blood_group
        self.city = city
        self.hemoglobin = hemoglobin
        self.medical_condition = medical_condition
        self.last_donation_date = last_donation_date   # datetime.date or None
        self.total_donations = total_donations
        self.contact_number = contact_number
        self.email = email
        self.donation_center = donation_center
        self.registration_date = registration_date or date.today()

    @property
    def state(self):
        """The state is looked up from the city, so the two can never disagree."""
        return CITY_STATE[self.city]

    def last_donation(self):
        return self.last_donation_date

    def days_since_last(self, today=None):
        """Days since the most recent donation, or None if the donor has never donated."""
        if self.last_donation_date is None:
            return None
        return ((today or date.today()) - self.last_donation_date).days

    def next_eligible_date(self):
        last = self.last_donation_date
        return None if last is None else last + timedelta(days=DONATION_GAP_DAYS)

    def health_problems(self):
        """List of reasons (other than the donation gap) why this donor cannot give blood."""
        problems = []
        low, high = AGE_RANGE
        if not low <= self.age <= high:
            problems.append(f"age outside {low}-{high}")
        if self.weight < MIN_WEIGHT:
            problems.append(f"weight under {MIN_WEIGHT:g} kg")
        if self.hemoglobin < MIN_HEMOGLOBIN:
            problems.append("low hemoglobin")
        if self.medical_condition not in SAFE_CONDITIONS:
            problems.append(self.medical_condition.lower())
        return problems

    def is_eligible(self, today=None):
        days = self.days_since_last(today)
        rested = days is None or days >= DONATION_GAP_DAYS
        return rested and not self.health_problems()

    def status(self, today=None):
        problems = self.health_problems()
        if problems:
            return "Not eligible: " + ", ".join(problems)
        if not self.is_eligible(today):
            return f"Wait until {self.next_eligible_date().strftime(DATE_FORMAT)}"
        return "Eligible"

    def record_donation(self, donation_date):
        """Record a new donation, rejecting dates too close to (or before) the last one."""
        last = self.last_donation_date
        if last is not None:
            gap = (donation_date - last).days
            if gap == 0:
                raise ValidationError(f"A donation on {last.strftime(DATE_FORMAT)} is already recorded.")
            if gap < 0:
                raise ValidationError(f"This date is before the last recorded donation ({last.strftime(DATE_FORMAT)}).")
            if gap < DONATION_GAP_DAYS:
                raise ValidationError(
                    f"This date is only {gap} days after the donation on {last.strftime(DATE_FORMAT)}. "
                    f"Donations must be at least {DONATION_GAP_DAYS} days apart."
                )
        self.last_donation_date = donation_date
        self.total_donations += 1

    def to_row(self):
        """Convert to a dictionary whose keys are the CSV column names."""
        return {
            "Donor_ID": self.donor_id,
            "Full_Name": self.name,
            "Gender": self.gender,
            "Age": self.age,
            "Blood_Group": self.blood_group,
            "Contact_Number": self.contact_number,
            "Email": self.email,
            "City": self.city,
            "State": self.state,
            "Country": COUNTRY,
            "Last_Donation_Date": write_file_date(self.last_donation_date),
            "Total_Donations": self.total_donations,
            "Eligible_for_Donation": "No" if self.health_problems() else "Yes",
            "Medical_Condition": self.medical_condition,
            "Weight_kg": f"{self.weight:g}",
            "Hemoglobin_g_dL": f"{self.hemoglobin:g}",
            "Donation_Center": self.donation_center,
            "Registration_Date": write_file_date(self.registration_date),
        }

    @classmethod
    def from_row(cls, row):
        """Build a Donor from one CSV row (a dictionary), validating every field.

        Raises KeyError, TypeError, ValueError or ValidationError if the row is malformed.
        """
        if not isinstance(row, dict):
            raise TypeError("Each donor record must be a dictionary.")
        total = int(row["Total_Donations"])
        if total < 0:
            raise ValidationError("Total donations cannot be negative.")
        return cls(
            donor_id=str(row["Donor_ID"]).strip(),
            name=validators.validate_name(row["Full_Name"]),
            gender=validators.validate_choice(row["Gender"], GENDERS, "gender"),
            age=validators.validate_age(row["Age"]),
            weight=validators.validate_weight(row["Weight_kg"]),
            blood_group=validators.validate_choice(row["Blood_Group"], BLOOD_GROUPS, "blood group"),
            city=validators.validate_choice(row["City"], CITIES, "city"),
            hemoglobin=validators.validate_hemoglobin(row["Hemoglobin_g_dL"]),
            medical_condition=validators.validate_choice(row["Medical_Condition"], MEDICAL_CONDITIONS,
                                                         "medical condition"),
            last_donation_date=read_file_date(row["Last_Donation_Date"]),
            total_donations=total,
            contact_number=str(row.get("Contact_Number", "")).strip(),
            email=str(row.get("Email", "")).strip(),
            donation_center=str(row.get("Donation_Center", "")).strip(),
            registration_date=read_file_date(row.get("Registration_Date", "")),
        )

    def __str__(self):
        return f"{self.donor_id} - {self.name} ({self.blood_group}, {self.city})"
