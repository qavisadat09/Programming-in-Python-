"""Step 6: data visualisation with Matplotlib and Seaborn.

Every chart function takes the cleaned data (and analysis results) and returns a
matplotlib Figure. The same Figure is saved as a PNG by the pipeline and shown
live inside the LifeLink window, so the report and the app always match.
"""

import numpy as np
import seaborn as sns
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from sklearn.decomposition import PCA
from sklearn.tree import plot_tree

from config import BLOOD_GROUPS, MIN_HEMOGLOBIN, MIN_WEIGHT

RED = "#c0392b"
LIGHT = "#b9c7d9"
GREY = "#555555"
sns.set_theme(style="whitegrid", context="notebook")


def _figure(width=8.4, height=4.8):
    fig = Figure(figsize=(width, height), dpi=100, layout="constrained")
    FigureCanvasAgg(fig)   # gives the figure a renderer (needed by plot_tree) without opening a window
    return fig


def blood_group_chart(df, eda, models):
    table = eda["blood_group_supply"]
    fig = _figure()
    ax = fig.add_subplot()
    x = np.arange(len(table))
    # Lab 8
    ax.bar(x, table["donors"], color=LIGHT, label="Registered")
    ax.bar(x, table["can_donate"], color=RED, label="Can donate now")
    for i, (total, pct) in enumerate(zip(table["donors"], table["share_pct"])):
        ax.text(i, total + 40, f"{pct}%", ha="center", fontsize=9, color=GREY)
    ax.set_xticks(x, table.index)
    ax.set_ylabel("Donors")
    ax.set_title("Donors per blood group (share of all donors on top)")
    ax.legend()
    return fig


def reasons_chart(df, eda, models):
    table = eda["ineligibility_reasons"]
    fig = _figure()
    ax = fig.add_subplot()
    colors = ["#1b7f3b" if name == "Can donate" else RED for name in table.index]
    # Lab 8
    ax.barh(table.index[::-1], table["donors"][::-1], color=colors[::-1])
    for i, (count, pct) in enumerate(zip(table["donors"][::-1], table["pct"][::-1])):
        ax.text(count + 40, i, f"{count} ({pct}%)", va="center", fontsize=9)
    ax.set_xlabel("Donors")
    ax.set_xlim(0, table["donors"].max() * 1.22)
    ax.set_title("Can each donor give blood now? Main reason if not")
    return fig


def hemoglobin_chart(df, eda, models):
    fig = _figure()
    ax = fig.add_subplot()
    # Lab 8
    sns.histplot(data=df[df["gender"] != "Other"], x="hemoglobin", hue="gender", bins=32, element="step",
                 stat="count", common_norm=False, ax=ax, palette={"Female": RED, "Male": "#2c6fbb"})
    ax.axvline(MIN_HEMOGLOBIN, color="black", linestyle="--", linewidth=1)
    ax.text(MIN_HEMOGLOBIN - 0.1, ax.get_ylim()[1] * 0.92, f"minimum {MIN_HEMOGLOBIN} g/dL", ha="right", fontsize=9)
    hb = eda["hemoglobin_by_gender"]
    ax.set_title(f"Hemoglobin by gender: {hb.loc['Female', 'low_hb_pct']}% of women vs "
                 f"{hb.loc['Male', 'low_hb_pct']}% of men are below the limit")
    ax.set_xlabel("Hemoglobin (g/dL)")
    return fig


def age_weight_chart(df, eda, models):
    fig = _figure()
    # Lab 8
    left, right = fig.subplots(1, 2)
    sns.histplot(df["age"], bins=range(18, 67), color=LIGHT, ax=left)
    left.set_title("Age (pile at 18 = probable cut-off)")
    left.set_xlabel("Age (years)")
    sns.histplot(df["weight_kg"], bins=40, color=LIGHT, ax=right)
    right.axvline(MIN_WEIGHT, color=RED, linestyle="--", linewidth=1)
    right.set_title(f"Weight (red line = {MIN_WEIGHT:g} kg minimum)")
    right.set_xlabel("Weight (kg)")
    return fig


def city_heatmap(df, eda, models):
    supply = eda["compatible_supply_by_city"]
    fig = _figure(8.4, 6.0)
    ax = fig.add_subplot()
    sns.heatmap(supply, annot=True, fmt="d", cmap="Reds", cbar_kws={"label": "Donors who could give now"},
                annot_kws={"fontsize": 7.5}, ax=ax)
    ax.set_title("Local donors who could give now, for a patient of each blood group")
    ax.set_xlabel("Patient blood group")
    ax.set_ylabel("")
    return fig


def region_chart(df, eda, models):
    fig = _figure()
    ax = fig.add_subplot()
    table = (df.groupby(["region", "blood_group"])["can_donate_now"].sum().unstack()
             .reindex(columns=["O-", "A-", "B-", "AB-"]))
    # Lab 8
    table.plot(kind="bar", ax=ax, color=["#7b1e1e", RED, "#e07b6a", "#f2b8ae"], rot=0)
    ax.set_title("Rh-negative donors who can give now, by region")
    ax.set_xlabel("")
    ax.set_ylabel("Donors")
    ax.legend(title="Blood group")
    return fig


def activity_chart(df, eda, models):
    trend = eda["trends"]
    fig = _figure()
    # Lab 8
    left, right = fig.subplots(1, 2, width_ratios=[1.6, 1])
    years = trend.loc[2015:]
    # Lab 8
    left.plot(years.index, years["registrations"], marker="o", color="#2c6fbb", label="Registrations")
    left.plot(years.index, years["last_donations"], marker="o", color=RED, label="Last donation in year")
    left.set_title("Registrations and most recent donations per year")
    left.legend(fontsize=8)
    left.set_xticks(years.index[::2])
    act = eda["activity"]
    # Lab 8
    right.pie(act["donors"], labels=[n.split(" (")[0] for n in act.index], autopct="%1.0f%%",
              colors=["#1b7f3b", "#e6a23c", LIGHT], textprops={"fontsize": 8})
    right.set_title("Donor activity")
    return fig


def correlation_chart(df, eda, models):
    fig = _figure(7.2, 5.4)
    ax = fig.add_subplot()
    sns.heatmap(eda["correlations"], annot=True, fmt=".2f", cmap="RdBu_r", vmin=-1, vmax=1, ax=ax)
    ax.set_title("Correlation between numeric variables")
    return fig


def model_comparison_chart(df, eda, models):
    pre = models["prescreen"]
    table = pre["table"][["accuracy", "f1", "roc_auc"]]
    fig = _figure()
    left, right = fig.subplots(1, 2, width_ratios=[1.5, 1])
    # Lab 8
    table.plot(kind="barh", ax=left, color=[LIGHT, RED, "#2c6fbb"])
    left.set_xlim(0, 1.05)
    left.set_title("Pre-screening models (test set)")
    left.legend(loc="upper center", bbox_to_anchor=(0.5, -0.08), ncol=3, fontsize=8)
    left.set_ylabel("")
    cm = np.array(pre["confusion"])
    sns.heatmap(cm, annot=True, fmt="d", cmap="Reds", cbar=False, ax=right,
                xticklabels=["Not eligible", "Eligible"], yticklabels=["Not eligible", "Eligible"])
    right.set_xlabel("Predicted")
    right.set_ylabel("Actual")
    right.set_title(pre["best_name"])
    return fig


def importance_chart(df, eda, models):
    pre = models["prescreen"]
    fig = _figure()
    ax = fig.subplots()
    imp = pre["importances"]
    # Lab 8
    ax.barh(imp.index[::-1], imp.values[::-1], color=RED)
    ax.set_title(f"What the {pre['best_name'].lower()} relies on (drop in F1 when a feature is shuffled)")
    return fig


def segment_chart(df, eda, models):
    seg = models["segments"]
    points = PCA(n_components=2, random_state=0).fit_transform(seg["X"])
    names = seg["profile"]["name"]
    fig = _figure()
    left, right = fig.subplots(1, 2, width_ratios=[1.2, 1])
    palette = sns.color_palette("Set2", seg["k"])
    sample = np.random.default_rng(0).choice(len(points), size=min(3000, len(points)), replace=False)
    for k in range(seg["k"]):
        mask = seg["segment"][sample] == k
        # Lab 8
        left.scatter(points[sample][mask, 0], points[sample][mask, 1], s=6, color=palette[k], label=names[k])
    left.set_title("Donor segments (K-Means, shown with PCA)")
    left.legend(fontsize=7, markerscale=2)
    left.set_xticks([])
    left.set_yticks([])
    ks = list(seg["silhouettes"])
    # Lab 8
    right.plot(ks, list(seg["silhouettes"].values()), marker="o", color=RED)
    right.axvline(seg["k"], color=GREY, linestyle="--", linewidth=1)
    right.set_title("Silhouette score by number of segments")
    right.set_xlabel("k")
    return fig


def overview_chart(df, eda, models):
    """One figure with three subplots: a bar chart, a histogram and a pie chart."""
    fig = _figure(10.5, 4.2)
    # Lab 8
    bars, hist, pie = fig.subplots(1, 3)
    supply = eda["blood_group_supply"]
    bars.bar(supply.index, supply["can_donate"], color=RED)
    bars.set_title("Donors who can give now")
    bars.set_xlabel("Blood group")
    hist.hist(df["weight_kg"], bins=30, color="#2c6fbb", edgecolor="white")
    hist.axvline(MIN_WEIGHT, color=RED, linestyle="--", linewidth=1)
    hist.set_title("Weight distribution")
    hist.set_xlabel("Weight (kg)")
    status = df["health_eligible"].map({True: "Passes health rules", False: "Fails health rules"}).value_counts()
    pie.pie(status.values, labels=status.index, autopct="%1.1f%%", colors=["#1b7f3b", RED],
            textprops={"fontsize": 8}, wedgeprops={"edgecolor": "white"})
    pie.set_title("Health screening result")
    return fig


def outlier_chart(df, eda, models):
    """Box plots with the IQR outlier limits used during cleaning."""
    # Lab 9
    columns = [("age", "Age (years)"), ("weight_kg", "Weight (kg)"), ("hemoglobin", "Hemoglobin (g/dL)"),
               ("total_donations", "Total donations")]
    fig = _figure(10.5, 4.2)
    axes = fig.subplots(1, len(columns))
    for ax, (column, label) in zip(axes, columns):
        ax.boxplot(df[column].dropna(), widths=0.5, patch_artist=True,
                   boxprops={"facecolor": LIGHT}, medianprops={"color": RED},
                   flierprops={"marker": "o", "markersize": 3, "markerfacecolor": RED, "alpha": 0.5})
        count = int(df[f"{column}_outlier"].sum())
        ax.set_title(f"{label}\n{count} outliers (IQR)", fontsize=10)
        ax.set_xticks([])
    fig.suptitle("Outliers by the IQR rule - kept, because they are realistic donors")
    return fig


# (file name, title shown in the app, chart function)
FIGURES = (
    ("01_blood_groups", "Blood group supply", blood_group_chart),
    ("02_eligibility_reasons", "Why donors cannot give", reasons_chart),
    ("03_hemoglobin_gender", "Hemoglobin by gender", hemoglobin_chart),
    ("04_age_weight", "Age and weight distributions", age_weight_chart),
    ("05_city_heatmap", "Supply by city and patient group", city_heatmap),
    ("06_region_negative", "Rh-negative donors by region", region_chart),
    ("07_activity_trends", "Donor activity over time", activity_chart),
    ("08_correlations", "Correlations", correlation_chart),
    ("09_model_comparison", "Pre-screening model results", model_comparison_chart),
    ("10_importance", "Feature importance", importance_chart),
    ("11_overview_three", "Overview (three subplots)", overview_chart),
    ("12_outliers_boxplot", "Outliers (IQR box plots)", outlier_chart),
)


def save_all(df, eda, models, folder):
    folder.mkdir(parents=True, exist_ok=True)
    paths = []
    for name, _title, chart in FIGURES:
        path = folder / f"{name}.png"
        chart(df, eda, models).savefig(path, dpi=150)
        paths.append(path)
    return paths
