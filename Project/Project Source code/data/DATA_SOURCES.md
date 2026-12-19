# Data sources

| File | What it is | Source |
|------|------------|--------|
| `blood_donation.csv` | Raw dataset: 10,000 blood donors in 20 Indian cities, 18 columns. Also the file the LifeLink app reads and writes. | Kaggle: [Kaggle dataset link] |
| `processed/blood_donation_clean.csv` | Cleaned dataset made by `python analyze.py`: types fixed, quality flags, new features (days since last donation, region, eligibility reasons, activity, donor segment). Names, phone numbers and emails removed. | Produced by `data_science/clean.py` and `data_science/model.py` |

The latest date in the raw data (2025-11-07) is used as the snapshot date for every
time-based measure in the analysis.
