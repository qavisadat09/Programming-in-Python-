"""DonorManager: keeps the donor list, performs operations, and saves/loads the CSV file."""

import csv
import os
from pathlib import Path

from config import CITY_STATE, COMPATIBILITY, CSV_COLUMNS, DATA_FILE, ID_PREFIX
from exceptions import DonorNotFoundError, DuplicateDonorError, LifeLinkError
from models import Donor

EDITABLE_FIELDS = ("name", "gender", "age", "weight", "hemoglobin", "blood_group", "city",
                   "medical_condition", "donation_center")


class DonorManager:
    """Coordinates all donor records, file handling and searches."""

    def __init__(self, file_path=DATA_FILE):
        self.file_path = Path(file_path)
        self.donors = []        # list of Donor objects
        self.used_ids = set()   # set of IDs, makes duplicate checks fast

    # records

    def generate_next_id(self):
        """Next free ID in the data set's style, e.g. DNR010001."""
        numbers = [int(donor_id[len(ID_PREFIX):]) for donor_id in self.used_ids
                   if donor_id.startswith(ID_PREFIX) and donor_id[len(ID_PREFIX):].isdigit()]
        return f"{ID_PREFIX}{max(numbers, default=0) + 1:06d}"

    def add_donor(self, donor):
        if donor.donor_id in self.used_ids:
            raise DuplicateDonorError(f"Donor ID {donor.donor_id} is already in use.")
        self.donors.append(donor)
        self.used_ids.add(donor.donor_id)

    def get_donor(self, donor_id):
        for donor in self.donors:
            if donor.donor_id == donor_id:
                return donor
        raise DonorNotFoundError(f"No donor found with ID {donor_id}.")

    def find_possible_duplicate(self, name, blood_group, city, ignore_id=None):
        """Return an existing donor with the same name, blood group and city, if any."""
        for donor in self.donors:
            if (donor.donor_id != ignore_id and donor.name.lower() == name.lower()
                    and donor.blood_group == blood_group and donor.city == city):
                return donor
        return None

    def update_donor(self, donor_id, **changes):
        donor = self.get_donor(donor_id)
        for field, value in changes.items():
            if field not in EDITABLE_FIELDS:
                raise LifeLinkError(f"The field '{field}' cannot be edited.")
            setattr(donor, field, value)
        return donor

    def delete_donor(self, donor_id):
        donor = self.get_donor(donor_id)
        self.donors.remove(donor)
        self.used_ids.discard(donor_id)
        return donor

    def record_donation(self, donor_id, donation_date):
        donor = self.get_donor(donor_id)
        donor.record_donation(donation_date)
        return donor

    # searching

    def search(self, text="", blood_group=None, state=None, city=None, eligible_only=False):
        """Filter donors. `text` matches part of a name or an exact ID; empty filters are ignored."""
        text = text.strip().lower()
        results = []
        for donor in self.donors:
            if text and text not in donor.name.lower() and text != donor.donor_id.lower():
                continue
            if blood_group and donor.blood_group != blood_group:
                continue
            if state and donor.state != state:
                continue
            if city and donor.city != city:
                continue
            if eligible_only and not donor.is_eligible():
                continue
            results.append(donor)
        return results

    def find_compatible(self, patient_group, city=None):
        """Eligible donors who can give blood to a patient of `patient_group`.

        Ranking: donors in the patient's city first, then the rest of the same state,
        then an exact group match, then whoever has rested longest since their last donation.
        """
        allowed_groups = COMPATIBILITY[patient_group]
        matches = [d for d in self.donors if d.blood_group in allowed_groups and d.is_eligible()]
        patient_state = CITY_STATE[city] if city else None

        def priority(donor):
            days = donor.days_since_last()
            rested = days if days is not None else float("inf")  # never donated = fully rested
            return (donor.city != city, donor.state != patient_state, donor.blood_group != patient_group, -rested)

        return sorted(matches, key=priority)

    # file handling

    def save(self):
        temp_path = self.file_path.with_suffix(".tmp")
        try:
            self.file_path.parent.mkdir(parents=True, exist_ok=True)
            # Write to a temporary file first so a crash mid-save cannot damage the real file.
            with open(temp_path, "w", encoding="utf-8", newline="") as file:
                writer = csv.DictWriter(file, fieldnames=CSV_COLUMNS)
                writer.writeheader()
                for donor in self.donors:
                    writer.writerow(donor.to_row())
            os.replace(temp_path, self.file_path)
        except OSError as error:
            raise LifeLinkError(f"Could not save donor data: {error}") from error

    def load(self):
        """Load donors from the CSV file and return a message describing what happened."""
        self.donors = []
        self.used_ids = set()

        try:
            with open(self.file_path, encoding="utf-8-sig", newline="") as file:
                reader = csv.DictReader(file)
                columns = set(reader.fieldnames or [])
                rows = list(reader)
        except FileNotFoundError:
            return "No data file found. Starting with an empty donor list."
        except (csv.Error, UnicodeDecodeError):
            return self._set_aside_corrupt_file("it could not be read as CSV")
        except OSError as error:
            return f"Could not read the data file ({error}). Starting with an empty donor list."

        missing = set(CSV_COLUMNS) - columns   # set difference: required columns not in the file
        if missing:
            return self._set_aside_corrupt_file(f"missing columns: {', '.join(sorted(missing))}")

        skipped = 0
        for row in rows:
            try:
                self.add_donor(Donor.from_row(row))
            except (KeyError, TypeError, ValueError, LifeLinkError):
                skipped += 1

        message = f"Loaded {len(self.donors):,} donors from {self.file_path.name}."
        if skipped:
            message += f" Skipped {skipped} invalid or duplicate record(s)."
        return message

    def _set_aside_corrupt_file(self, reason):
        """Rename an unreadable data file so it is kept for inspection but not overwritten."""
        backup = self.file_path.with_name(self.file_path.stem + ".corrupt.csv")
        try:
            os.replace(self.file_path, backup)
        except OSError:
            return f"The data file is damaged ({reason}) and could not be moved. Starting with an empty donor list."
        return (f"The data file was damaged ({reason}), so it was renamed to {backup.name}. "
                "Starting with an empty donor list.")
