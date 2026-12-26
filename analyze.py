"""Clean the Global Terrorism Database and write summary tables and charts.

Unlike the notebook, incidents are identified by `eventid`, so separate attacks that
look alike are kept, and rows with missing values are only left out of the figures
that need those values.
"""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

COLUMNS = {
    "eventid": "event_id",
    "iyear": "year",
    "imonth": "month",
    "iday": "day",
    "country_txt": "country",
    "region_txt": "region",
    "city": "city",
    "latitude": "latitude",
    "longitude": "longitude",
    "attacktype1_txt": "attack_type",
    "targtype1_txt": "target_type",
    "weaptype1_txt": "weapon_type",
    "gname": "group",
    "nkill": "killed",
    "nwound": "wounded",
}


def load(path):
    """Read the needed columns from the GTD CSV or Excel file."""
    if Path(path).suffix.lower() == ".xlsx":
        df = pd.read_excel(path, usecols=list(COLUMNS))
    else:
        df = pd.read_csv(path, usecols=list(COLUMNS), encoding="ISO-8859-1")
    return df[list(COLUMNS)].rename(columns=COLUMNS)


def clean(df):
    """Remove repeated events, mark impossible values as missing, add casualties."""
    df = df.drop_duplicates("event_id").copy()
    # GTD uses 0 for an unknown month or day.
    for column in ("month", "day"):
        df[column] = df[column].where(df[column] > 0).astype("Int64")
    valid = df["latitude"].between(-90, 90) & df["longitude"].between(-180, 180)
    df[["latitude", "longitude"]] = df[["latitude", "longitude"]].where(valid)
    # Missing if either count is missing, so that unknown is not mistaken for zero.
    df["casualties"] = df["killed"] + df["wounded"]
    return df.reset_index(drop=True)


def attacks_per_year(df):
    """Count attacks per year, leaving years without any data (1993) empty."""
    counts = df["year"].value_counts().sort_index()
    return counts.reindex(range(counts.index.min(), counts.index.max() + 1)).rename("attacks")


def casualties_by(df, column):
    """Summarize attacks and known casualties for each value of `column`."""
    return (
        df.groupby(column)
        .agg(
            attacks=("event_id", "size"),
            killed=("killed", "sum"),
            wounded=("wounded", "sum"),
            mean_casualties=("casualties", "mean"),
            max_casualties=("casualties", "max"),
        )
        .sort_values("attacks", ascending=False)
    )


def save_chart(data, path, title, kind="barh"):
    fig, ax = plt.subplots(figsize=(10, 5))
    if kind == "barh":
        data = data[::-1]
    data.plot(kind=kind, ax=ax, title=title)
    ax.set_xlabel("Attacks" if kind == "barh" else "Year")
    ax.set_ylabel("" if kind == "barh" else "Attacks")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description="Clean and summarize the GTD.")
    parser.add_argument("data", help="GTD file (.csv or .xlsx)")
    parser.add_argument("--out", type=Path, default=Path("output"))
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    raw = load(args.data)
    df = clean(raw)
    print(f"{len(raw)} rows read, {len(raw) - len(df)} repeated events removed")
    print(f"Casualties unknown for {df['casualties'].isna().mean():.1%} of attacks")
    df.to_csv(args.out / "gtd_clean.csv", index=False)

    yearly = attacks_per_year(df)
    yearly.to_csv(args.out / "attacks_per_year.csv")
    save_chart(yearly, args.out / "attacks_per_year.png", "Attacks per year", kind="line")

    for column in ("region", "country", "group", "attack_type", "target_type", "weapon_type"):
        table = casualties_by(df, column)
        table.to_csv(args.out / f"by_{column}.csv")
        label = column.replace("_", " ")
        save_chart(table["attacks"].head(10), args.out / f"by_{column}.png", f"Attacks by {label} (top 10)")
        print(f"\nTop 5 by {label}\n{table.head(5).round(1).to_string()}")
    print(f"\nTables and charts written to {args.out}")


if __name__ == "__main__":
    main()
