import argparse
import sqlite3

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from common import CHARTS, DB, OUT, SQL, TARGET_ROUND, TARGET_SEASON, ensure_dirs

DEFAULT_COMPARE = "verstappen,russell,antonelli,hamilton,norris,hadjar"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--compare", default=DEFAULT_COMPARE)
    args = p.parse_args()
    ensure_dirs()

    con = sqlite3.connect(DB)
    since = int(con.execute("SELECT MIN(round) FROM races").fetchone()[0])
    sql = (SQL / "driver_comparison.sql").read_text(encoding="utf-8")
    post = pd.read_sql(sql, con, params={"season": TARGET_SEASON, "since_round": since,
                                         "target_round": TARGET_ROUND})
    con.close()
    post.to_csv(OUT / "driver_stats_post_baku.csv", index=False)

    print(f"=== 2026, rounds {since}-{TARGET_ROUND - 1} (race points only) ===")
    print(post.head(12).to_string(index=False))
    w = post[post["wins"] > 0][["driver_name", "team", "wins"]]
    print("\nRace winners since Baku:")
    print(w.to_string(index=False) if len(w) else "none")

    rows = []
    for key in [k.strip() for k in args.compare.split(",") if k.strip()]:
        m = post[post["driver_id"].str.contains(key, case=False)]
        if m.empty:
            print(f"warning: no post-Baku data for '{key}' - skipped")
            continue
        rows.append(m.iloc[0])
    h2h = pd.DataFrame(rows)
    h2h.to_csv(OUT / "head_to_head.csv", index=False)
    print("\n=== Head to head ===")
    print(h2h.drop(columns=["driver_id"]).to_string(index=False))

    top = post.head(12).iloc[::-1]
    colors = ["tab:red" if "verstappen" in d.lower() else "tab:blue" for d in top["driver_id"]]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.barh(top["driver_name"], top["points"], color=colors)
    ax.set_xlabel("Race points")
    ax.set_title(f"Points since the Baku upgrade (rounds {since}-{TARGET_ROUND - 1}), Verstappen in red")
    fig.tight_layout()
    fig.savefig(CHARTS / "post_baku_points.png", dpi=150)
    plt.close(fig)

    if len(h2h):
        x = np.arange(len(h2h))
        fig, ax = plt.subplots(figsize=(9, 4.5))
        ax.bar(x - 0.2, h2h["avg_finish"], 0.4, label="Average finish (lower = better)")
        ax.bar(x + 0.2, h2h["avg_places_gained"], 0.4, label="Average places gained")
        ax.set_xticks(x, h2h["driver_name"], rotation=20, ha="right")
        ax.set_title("Head to head since Baku")
        ax.legend()
        fig.tight_layout()
        fig.savefig(CHARTS / "head_to_head.png", dpi=150)
        plt.close(fig)
    print("\nSaved CSVs to outputs/ and charts to charts/")


if __name__ == "__main__":
    main()
