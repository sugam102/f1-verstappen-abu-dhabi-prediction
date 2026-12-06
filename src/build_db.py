import argparse
import json
import sqlite3

from common import DB, FIRST_SEASON, RAW, SQL, TARGET_ROUND, TARGET_SEASON, ensure_dirs


def is_dnf(status):
    return 0 if (status == "Finished" or status == "Lapped" or status.startswith("+")) else 1


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--since-round", type=int, default=None,
                   help="first round to keep (default: the 2026 Baku round)")
    args = p.parse_args()
    ensure_dirs()

    f = RAW / f"results_{FIRST_SEASON}.json"
    if not f.exists():
        raise SystemExit("Missing data. Run: python src/fetch_data.py")
    races = json.loads(f.read_text(encoding="utf-8"))

    since = args.since_round
    if since is None:
        baku = [int(r["round"]) for r in races if r["Circuit"]["circuitId"] == "baku"]
        if not baku:
            raise SystemExit("Baku not found in the data. Use --since-round <number>.")
        since = baku[0]
    keep = [r for r in races if since <= int(r["round"]) < TARGET_ROUND]

    con = sqlite3.connect(DB)
    con.executescript((SQL / "schema.sql").read_text(encoding="utf-8"))
    race_rows, result_rows = [], []
    for race in keep:
        season, rnd = int(race["season"]), int(race["round"])
        race_rows.append((season, rnd, race["raceName"], race["Circuit"]["circuitId"], race.get("date")))
        n = len(race["Results"])
        for r in race["Results"]:
            grid = int(r["grid"]) or n          # pit-lane start -> last on the grid
            status = r["status"]
            result_rows.append((season, rnd, r["Driver"]["driverId"],
                                f'{r["Driver"]["givenName"]} {r["Driver"]["familyName"]}',
                                r["Constructor"]["constructorId"], grid, int(r["position"]),
                                status, is_dnf(status), float(r["points"])))
    con.executemany("INSERT INTO races VALUES (?,?,?,?,?)", race_rows)
    con.executemany("INSERT INTO results VALUES (?,?,?,?,?,?,?,?,?,?)", result_rows)
    con.executescript((SQL / "features.sql").read_text(encoding="utf-8"))
    con.commit()
    print(f"Kept {len(keep)} races: rounds {since} to {TARGET_ROUND - 1} of {TARGET_SEASON}")
    print("results rows:", con.execute("SELECT COUNT(*) FROM results").fetchone()[0])
    con.close()


if __name__ == "__main__":
    main()
