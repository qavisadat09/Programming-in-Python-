"""Statistics about the donor list, calculated with NumPy."""

import numpy as np

from config import BLOOD_GROUPS, MIN_HEMOGLOBIN


def blood_group_counts(donors, eligible_only=False):
    """Return a NumPy array of donor counts, one per group, in BLOOD_GROUPS order."""
    if eligible_only:
        donors = [d for d in donors if d.is_eligible()]
    if not donors:
        return np.zeros(len(BLOOD_GROUPS), dtype=int)
    groups = np.array([d.blood_group for d in donors])
    return np.array([np.sum(groups == group) for group in BLOOD_GROUPS])


def age_statistics(donors):
    if not donors:
        return None
    ages = np.array([d.age for d in donors])
    return {
        "mean": float(np.mean(ages)),
        "median": float(np.median(ages)),
        "min": int(np.min(ages)),
        "max": int(np.max(ages)),
        "std": float(np.std(ages)),
    }


def days_since_statistics(donors):
    """Mean and median days since last donation, for donors who have donated at least once."""
    days = np.array([d.days_since_last() for d in donors if d.last_donation_date])
    if days.size == 0:
        return None
    return {"mean": float(np.mean(days)), "median": float(np.median(days)), "count": int(days.size)}


def donation_statistics(donors):
    """Total donations given, the average per donor, and how many donors never gave."""
    if not donors:
        return None
    totals = np.array([d.total_donations for d in donors])
    return {"sum": int(np.sum(totals)), "mean": float(np.mean(totals)), "never": int(np.sum(totals == 0))}


def hemoglobin_statistics(donors):
    if not donors:
        return None
    values = np.array([d.hemoglobin for d in donors])
    return {"mean": float(np.mean(values)), "low": int(np.sum(values < MIN_HEMOGLOBIN))}


def top_cities(donors, how_many=5):
    """Cities with the most eligible donors, as a list of (city, count) tuples."""
    eligible = [d.city for d in donors if d.is_eligible()]
    if not eligible:
        return []
    cities, counts = np.unique(np.array(eligible), return_counts=True)
    order = np.argsort(-counts)[:how_many]
    return [(str(cities[i]), int(counts[i])) for i in order]


def eligibility_rate(donors):
    """Percentage of donors who can donate today."""
    if not donors:
        return 0.0
    eligible = np.array([d.is_eligible() for d in donors])
    return float(np.mean(eligible) * 100)


def shortage_groups(donors):
    """Blood groups with the fewest eligible donors right now (ties are all returned)."""
    counts = blood_group_counts(donors, eligible_only=True)
    lowest = counts.min()
    return [group for group, count in zip(BLOOD_GROUPS, counts) if count == lowest], int(lowest)


def full_report(donors):
    """Collect every statistic in one dictionary for the interface to display."""
    return {
        "total": len(donors),
        "eligible": sum(1 for d in donors if d.is_eligible()),
        "eligibility_rate": eligibility_rate(donors),
        "group_counts": blood_group_counts(donors),
        "eligible_group_counts": blood_group_counts(donors, eligible_only=True),
        "age": age_statistics(donors),
        "days_since": days_since_statistics(donors),
        "donations": donation_statistics(donors),
        "hemoglobin": hemoglobin_statistics(donors),
        "top_cities": top_cities(donors),
        "shortage": shortage_groups(donors),
    }
