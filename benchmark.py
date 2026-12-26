"""Time the same job, reading the cleaned CSV and counting attacks per year, in pandas and Dask."""

import argparse
import time

import dask.dataframe as dd
import pandas as pd


def with_pandas(path):
    return pd.read_csv(path, usecols=["year"]).groupby("year").size()


def with_dask(path):
    return dd.read_csv(path, usecols=["year"]).groupby("year").size().compute()


def best_time(job, path, repeats):
    times = []
    for _ in range(repeats):
        start = time.perf_counter()
        job(path)
        times.append(time.perf_counter() - start)
    return min(times)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", nargs="?", default="output/gtd_clean.csv")
    parser.add_argument("--repeats", type=int, default=5)
    args = parser.parse_args()
    for name, job in (("pandas", with_pandas), ("Dask", with_dask)):
        print(f"{name}: {best_time(job, args.csv, args.repeats):.3f} s (best of {args.repeats})")
