import argparse
import sqlite3
from datetime import datetime

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from common import CHARTS, DB, FIELD_SIZE, OUT, TARGET_ROUND, TARGET_SEASON, ensure_dirs

SHRINK_K = 4


def fit_grid(rows):
    X = np.column_stack([np.ones(len(rows)), rows["grid"]])
    y = rows["finish_pos"].to_numpy(float)
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    return beta, y - X @ beta


def simulate(pred, resid, p_dnf, n, rng):
    finish = np.clip(np.rint(pred + rng.choice(resid, n)), 1, FIELD_SIZE).astype(int)
    finish[rng.random(n) < p_dnf] = 0          # 0 = DNF
    return finish


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--driver", default="verstappen", help="part of the Jolpica driverId")
    p.add_argument("--grid", type=int, required=True, help="starting position")
    p.add_argument("--pace-shift", type=float, default=0.0,
                   help="MANUAL judgement overlay in positions (+ = expect to gain places). "
                        "Not fitted from data.")
    p.add_argument("--sims", type=int, default=50000)
    p.add_argument("--seed", type=int, default=42)
    args = p.parse_args()
    ensure_dirs()

    con = sqlite3.connect(DB)
    df = pd.read_sql("SELECT * FROM features", con)
    con.close()
    if df.empty:
        raise SystemExit("Database is empty. Run fetch_data.py and build_db.py first.")
    first, last = int(df["round"].min()), int(df["round"].max())

    fin = df[df["is_dnf"] == 0]
    beta, resid = fit_grid(fin)

    mine = df[df["driver_id"].str.contains(args.driver, case=False)].sort_values("round")
    if mine.empty:
        raise SystemExit(f"No post-Baku results for '{args.driver}'.")
    name, team = mine.iloc[-1]["driver_name"], mine.iloc[-1]["constructor_id"]
    mine_fin = mine[mine["is_dnf"] == 0]
    errs = mine_fin["finish_pos"].to_numpy(float) - (beta[0] + beta[1] * mine_fin["grid"].to_numpy(float))
    n_r = len(errs)
    effect = float(np.median(errs) * n_r / (n_r + SHRINK_K)) if n_r else 0.0

    pred = float(beta[0] + beta[1] * args.grid) + effect - args.pace_shift
    near = df[(df["grid"] - args.grid).abs() <= 2]
    p_dnf = float(near["is_dnf"].mean())

    rng = np.random.default_rng(args.seed)
    n = args.sims
    sim = simulate(pred, resid, p_dnf, n, rng)
    pct = lambda m: round(float(100 * m.mean()), 1)
    summary = {
        "median_finish_if_classified": int(np.median(sim[sim > 0])),
        "p_win_pct": pct(sim == 1),
        "p_podium_pct": pct((sim >= 1) & (sim <= 3)),
        "p_top5_pct": pct((sim >= 1) & (sim <= 5)),
        "p_dnf_pct": pct(sim == 0),
    }

    s = pd.Series(sim).value_counts(normalize=True).sort_index() * 100
    table = pd.DataFrame({"outcome": [("DNF" if i == 0 else f"P{i}") for i in s.index],
                          "probability_pct": s.values.round(1)})
    table.to_csv(OUT / "prediction_distribution.csv", index=False)

    # leave-one-race-out backtest
    errs_m, errs_g = [], []
    for r in sorted(fin["round"].unique()):
        tr, te = fin[fin["round"] != r], fin[fin["round"] == r]
        b, _ = fit_grid(tr)
        errs_m += list(np.abs(b[0] + b[1] * te["grid"] - te["finish_pos"]))
        errs_g += list(np.abs(te["grid"] - te["finish_pos"]))
    bt = (f"Leave-one-race-out backtest on {len(errs_m)} finishes: model MAE = {np.mean(errs_m):.2f} "
          f"positions, 'finish = grid' MAE = {np.mean(errs_g):.2f} positions.")

    hist = mine[["round", "grid", "finish_pos", "is_dnf"]].copy()
    hist["places_gained"] = hist["grid"] - hist["finish_pos"]

    lines = [f"Prediction made: {datetime.now():%Y-%m-%d %H:%M} (local time of this machine)",
             f"Target: {TARGET_SEASON} round {TARGET_ROUND} (Abu Dhabi GP)",
             f"Data: 2026 rounds {first}-{last} only (since the Baku upgrade)",
             f"Driver: {name} ({team}), starts P{args.grid}",
             f"Grid-only fit: finish = {beta[0]:.2f} + {beta[1]:.2f} x grid",
             f"Driver/car effect since Baku (shrunk, {n_r} finishes): {effect:+.2f} positions",
             f"Manual pace shift: {args.pace_shift}",
             f"Expected finish: {pred:.2f}", str(summary), "", bt, "",
             f"{name} since Baku:", hist.to_string(index=False), "", table.to_string(index=False)]
    (OUT / "prediction.txt").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))

    top = table[table["outcome"].isin(["DNF"] + [f"P{i}" for i in range(1, 11)])]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(top["outcome"], top["probability_pct"])
    ax.set_ylabel("Probability (%)")
    ax.set_title(f"{name}: simulated finish, Abu Dhabi GP {TARGET_SEASON} (starts P{args.grid})")
    fig.tight_layout()
    fig.savefig(CHARTS / "finish_distribution.png", dpi=150)
    plt.close(fig)

    grids = np.arange(1, 9)
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(grids, [beta[0] + beta[1] * g + effect - args.pace_shift for g in grids], marker="o")
    ax.axvline(args.grid, color="red", ls="--", label=f"actual grid P{args.grid}")
    ax.set_xlabel("Starting position")
    ax.set_ylabel("Expected finish")
    ax.set_title("Sensitivity to starting position")
    ax.legend()
    fig.tight_layout()
    fig.savefig(CHARTS / "grid_sensitivity.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
