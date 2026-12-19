"""Final-term extension: run the full data science workflow from the command line.

    python analyze.py

Reads data/blood_donation.csv (the same file the LifeLink app uses), cleans it, explores it,
trains the models and saves everything to data/processed/ and outputs/.
"""

from data_science.pipeline import main

if __name__ == "__main__":
    main()
