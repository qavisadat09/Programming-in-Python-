"""Step 2-3: data collection and data understanding."""

import pandas as pd


def load_raw(path):
    """Read the donor CSV exactly as stored (every column as text, nothing guessed yet).

    Raises FileNotFoundError if the file is missing and ValueError if it is empty.
    """
    # Lab 7
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    if df.empty:
        raise ValueError(f"{path} has no records.")
    return df


def describe_dataset(raw):
    """Structure of the raw data: size, columns, missing values and distinct values."""
    # Lab 7
    numeric = raw[["Age", "Weight_kg", "Hemoglobin_g_dL", "Total_Donations"]].apply(pd.to_numeric, errors="coerce")
    # Lab 9
    blank = raw.apply(lambda col: col.str.strip().eq("").sum())
    columns = []
    # Lab 7
    for name in raw.columns:
        columns.append({
            "column": name,
            # Lab 7
            "type": "number" if name in numeric.columns else ("date" if name.endswith("Date") else "text"),
            "missing": int(blank[name]),
            "distinct": int(raw[name].nunique()),
            # Lab 7
            "example": raw[name].iloc[0],
        })
    # Lab 7
    stats = numeric.describe().round(2)
    return {
        # Lab 7
        "rows": int(len(raw)),
        "columns": int(raw.shape[1]),
        "column_info": columns,
        "numeric_summary": stats.to_dict(),
    }
