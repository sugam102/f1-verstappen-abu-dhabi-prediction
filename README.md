# Predicting Max Verstappen's finish at the 2026 Abu Dhabi Grand Prix

A small, explainable prediction made **before** the 2026 season finale
(SQLite + SQL window functions, pandas, NumPy, matplotlib).

**Question:** Using only 2026 races since Red Bull's last major upgrade (Baku), where is
Verstappen likely to finish from P4 on the grid, and how uncertain is that?

## Method
1. **Data:** 2026 race results from the Jolpica-F1 API, loaded into SQLite. Only races from
   the Azerbaijan GP (Baku) up to the race before Abu Dhabi are kept, because Red Bull's
   upgrade changed the car.
2. **Model:** `finish = a + b * grid` fitted on every post-Baku finisher, plus a driver/car
   effect (Verstappen's average error since Baku, shrunk towards zero because the sample is small).
3. **Uncertainty:** Monte Carlo simulation with resampled model errors and an empirical DNF chance.
4. **Backtest:** leave-one-race-out, compared with the naive rule "finish where you started".
5. **Driver comparison (SQL):** wins, podiums, points, average finish and places gained since Baku,
   with a head-to-head table (change drivers with `--compare`). Race points only, no sprint points.
6. **Manual overlay (`--pace-shift`):** practice long-run pace is not in the data, so it enters only
   as a clearly labelled, unfitted adjustment (default 0).

## Results
_Fill in after running (see `outputs/prediction.txt` and `charts/`)._

| Item | Value |
|---|---|
| Expected finish | |
| Most likely classified finish | |
| P(podium) / P(win) / P(DNF) | |
| Backtest MAE: model vs finish = grid | |
| Actual result (added after the race) | |

## Run it (Windows PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python src/fetch_data.py
python src/build_db.py
python src/eda_charts.py
python src/predict.py --grid 4
python src/driver_comparison.py
```

## Data and terms
- Data comes from the [Jolpica-F1 API](https://github.com/jolpica/jolpica-f1), the successor to the Ergast API.
  Read its Terms of Use before reusing or publishing results.
- Raw data and the SQLite database are **not included** in this repository (`.gitignore`);
  the scripts download them yourself, cache locally and respect the documented rate limits.
- Unofficial fan project, not affiliated with Formula 1, the FIA or any team.

## Limitations
- Only about eight races (~150 finishes) are used, so estimates are noisy by design.
- Practice and qualifying lap times are not modelled; safety cars, weather, strategy and
  first-lap incidents are treated as random noise.
- Learning project, not betting advice.
