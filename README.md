# Global Terrorism Database Analysis

An exploration of the [Global Terrorism Database](https://www.start.umd.edu/gtd/) (GTD), which records more than 180,000 terrorist attacks worldwide from 1970 to 2017. It looks at how attacks changed over time, where they happened, and which attack types caused the most casualties. It also compares pandas with Dask.

![Line chart of attacks per year, rising to a peak in 2014](docs/attacks_per_year.png)

*GTD has no records for 1993, so the line simply joins 1992 and 1994.*

## Findings

These come from the notebook, which keeps 150,421 of the 181,691 records after cleaning.

- **Over time:** attacks peaked in 2014 and then fell each year to 2017.
- **Regions:** the Middle East & North Africa (43,543) and South Asia (40,685) account for more than half of all attacks.
- **Countries:** Iraq (21,675), Pakistan (13,141), Afghanistan (11,484) and India (10,887) have the most.
- **Groups:** almost half of the attacks have no known group. The Taliban (6,616) and ISIL (4,256) are the most frequent named groups.
- **Methods:** bombings are the most common attack type, and private citizens and property the most common target.
- **Casualties:** more than half of the attacks killed no one. The mean is 2.2 killed and 3.4 wounded per attack, pulled up by a few very large attacks.

![Bar chart of attacks by region, led by the Middle East and North Africa and South Asia](docs/attacks_by_region.png)

### Limitations

- **The notebook removes too many records.** It drops the unique `eventid` and then deletes 8,897 "duplicates", which may be separate attacks on the same day and place. It also drops every attack with a missing value, such as an unknown number of wounded. The counts above are therefore too low, and some countries may be affected more than others. `analyze.py` fixes this.
- **Trends partly reflect how the data was collected.** GTD's collection methods changed over the years, so a rise in recorded attacks is not only a rise in attacks.
- **The data stops in 2017.**

### Corrections to the report

[pythonadv.pdf](pythonadv.pdf) contains a few statements that the notebook outputs do not support:

- **Deadliest attack types:** only one bombing passes 4,000 casualties, not several. The highest counts are a hijacking (9,574, the September 11 attacks in New York) and an unarmed assault (5,513, Tokyo 1995), which the report describes as having few casualties.
- **pandas and Dask:** the report says Dask was slower, while the saved notebook run shows it faster (0.02 s against 0.45 s). Neither settles it, because in the notebook only pandas has to read the file during the timing. `benchmark.py` times the same work for both.
- **Standard deviation of people killed:** 10.03, not 10.33.

## Usage

The data is **not included**. Request it from the [GTD website](https://www.start.umd.edu/gtd/) and follow its terms of use. The notebook uses the file `globalterrorismdb_0718dist.csv`.

```bash
git clone https://github.com/FrozenWanderer/data-analysis-GTDB.git
cd data-analysis-GTDB
pip install -r requirements.txt
python analyze.py path/to/globalterrorismdb_0718dist.csv
python benchmark.py
```

`analyze.py` accepts the CSV or Excel version and writes a cleaned CSV, summary tables and charts to `output/`. `benchmark.py` then uses that cleaned CSV. Neither has been run on the real data yet, so expect counts higher than those above.

To run the notebook, also install `seaborn`, `plotly` and `memory_profiler`, and put the CSV next to it. Its Dask section needs `terror_database_clean.csv`, which you create by uncommenting the `to_csv` line.

Run the tests with `pytest`.

## Repository layout

| Path | Contents |
|---|---|
| `pythonadv.ipynb` | The original analysis with its outputs |
| `pythonadv.pdf` | Project report |
| `analyze.py` | Corrected cleaning, summary tables and charts |
| `benchmark.py` | Like-for-like timing of pandas and Dask |
| `tests/` | Tests for both scripts |
