import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parents[1]))
from analyze import COLUMNS, attacks_per_year, casualties_by, clean, load
from benchmark import with_dask, with_pandas


@pytest.fixture
def raw():
    base = dict.fromkeys(COLUMNS, "x") | {
        "iyear": 1992, "imonth": 5, "iday": 1, "latitude": 10.0, "longitude": 20.0,
        "nkill": 1.0, "nwound": 2.0, "extra": "ignored",
    }  # fmt: skip
    return pd.DataFrame([
        base | {"eventid": 1},
        base | {"eventid": 2},  # a separate attack with the same details
        base | {"eventid": 2},  # the same event repeated
        base | {"eventid": 3, "iyear": 1994, "imonth": 0, "iday": 0, "nwound": None},
        base | {"eventid": 4, "iyear": 1994, "longitude": -86185896.0, "city": "Bogotá"},
    ])


@pytest.fixture
def df(raw, tmp_path):
    raw.to_csv(tmp_path / "gtd.csv", index=False, encoding="ISO-8859-1")
    return clean(load(tmp_path / "gtd.csv"))


def test_only_repeated_events_are_removed(df):
    assert df["event_id"].tolist() == [1, 2, 3, 4]


def test_unknown_and_impossible_values_become_missing(df):
    assert df["month"].isna().tolist() == [False, False, True, False]
    assert df["longitude"].isna().tolist() == [False, False, False, True]
    assert df["casualties"].isna().tolist() == [False, False, True, False]
    assert df["city"].iloc[3] == "Bogotá"


def test_years_without_data_are_empty_not_zero(df):
    yearly = attacks_per_year(df)
    assert yearly[1992] == 2 and yearly[1994] == 2 and pd.isna(yearly[1993])


def test_casualty_summary(df):
    row = casualties_by(df, "region").loc["x"]
    assert (row["attacks"], row["killed"], row["wounded"]) == (4, 4, 6)
    assert row["mean_casualties"] == row["max_casualties"] == 3


def test_excel_and_csv_load_alike(raw, tmp_path):
    raw.to_excel(tmp_path / "gtd.xlsx", index=False)
    raw.to_csv(tmp_path / "gtd.csv", index=False, encoding="ISO-8859-1")
    pd.testing.assert_frame_equal(
        load(tmp_path / "gtd.xlsx"), load(tmp_path / "gtd.csv"), check_dtype=False
    )


def test_benchmark_jobs_agree(df, tmp_path):
    df.to_csv(tmp_path / "clean.csv", index=False)
    path = str(tmp_path / "clean.csv")
    assert with_pandas(path).to_dict() == with_dask(path).to_dict() == {1992: 2, 1994: 2}
