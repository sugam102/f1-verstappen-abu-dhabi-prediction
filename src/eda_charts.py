import re
import sqlite3

import matplotlib.pyplot as plt
import pandas as pd

from common import CHARTS, DB, OUT, SQL, ensure_dirs


def load_queries():
    text = (SQL / "analysis_queries.sql").read_text(encoding="utf-8")
    parts = re.split(r"^-- name:\s*(\w+)\s*$", text, flags=re.M)
    return {parts[i]: parts[i + 1].strip() for i in range(1, len(parts), 2)}


def main():
    ensure_dirs()
    con = sqlite3.connect(DB)
    d = {name: pd.read_sql(sql, con) for name, sql in load_queries().items()}
    con.close()
    for name, df in d.items():
        df.to_csv(OUT / f"{name}.csv", index=False)

    g = d["avg_finish_by_grid"]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(g["grid"], g["avg_finish"], marker="o", label="Average finish (finishers)")
    ax.plot([1, 20], [1, 20], "--", color="grey", label="Finish = grid")
    ax.set_xlabel("Starting position")
    ax.set_ylabel("Average finishing position")
    ax.set_title("2026, since the Baku upgrade: start vs finish")
    ax.legend()
    fig.tight_layout()
    fig.savefig(CHARTS / "grid_vs_finish.png", dpi=150)
    plt.close(fig)

    b = d["dnf_rate_by_grid_bucket"]
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar(b["grid_bucket"], b["dnf_pct"])
    for i, n in enumerate(b["n"]):
        ax.text(i, b["dnf_pct"].iloc[i], f"n={n}", ha="center", va="bottom", fontsize=8)
    ax.set_xlabel("Starting position bucket")
    ax.set_ylabel("DNF rate (%)")
    ax.set_title("Retirement rate by grid position (small sample)")
    fig.tight_layout()
    fig.savefig(CHARTS / "dnf_by_grid.png", dpi=150)
    plt.close(fig)

    s = d["grid_shuffle_by_race"]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(s["race_name"], s["avg_shuffle"])
    ax.set_ylabel("Average places moved (grid -> finish)")
    ax.set_title("How much the order shuffled in each race since Baku")
    plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
    fig.tight_layout()
    fig.savefig(CHARTS / "grid_shuffle_by_race.png", dpi=150)
    plt.close(fig)

    print(d["winners_since_baku"].to_string(index=False))
    print("Charts saved to charts/")


if __name__ == "__main__":
    main()
