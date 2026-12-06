import argparse
import json
import time

import requests

from common import FIRST_SEASON, RAW, TARGET_SEASON, ensure_dirs

BASE = "https://api.jolpi.ca/ergast/f1"
HEADERS = {"User-Agent": "f1-portfolio-project (personal learning project)"}
PAUSE = 0.5  # seconds between requests


def get_json(url, params, tries=5):
    for attempt in range(tries):
        resp = requests.get(url, params=params, headers=HEADERS, timeout=30)
        if resp.status_code == 429:
            wait = 5 * 2 ** attempt
            print(f"  rate limited, waiting {wait}s ...")
            time.sleep(wait)
            continue
        resp.raise_for_status()
        return resp.json()
    raise RuntimeError("Too many rate-limit responses. Wait a while and run again.")


def fetch_season(season):
    """Return a list of races, each with all of its results merged across pages."""
    races, offset = {}, 0
    while True:
        data = get_json(f"{BASE}/{season}/results/", {"limit": 100, "offset": offset})
        mr = data["MRData"]
        for race in mr["RaceTable"]["Races"]:
            rnd = int(race["round"])
            if rnd not in races:
                races[rnd] = {k: v for k, v in race.items() if k != "Results"}
                races[rnd]["Results"] = []
            races[rnd]["Results"].extend(race["Results"])
        offset += 100
        if offset >= int(mr["total"]):
            break
        time.sleep(PAUSE)
    return [races[k] for k in sorted(races)]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--refresh", action="store_true")
    args = parser.parse_args()
    ensure_dirs()

    for season in range(FIRST_SEASON, TARGET_SEASON + 1):
        path = RAW / f"results_{season}.json"
        # finished seasons never change, so reuse the cache; always refresh the current one
        if path.exists() and season < TARGET_SEASON and not args.refresh:
            print(f"{season}: cached")
            continue
        races = fetch_season(season)
        path.write_text(json.dumps(races), encoding="utf-8")
        print(f"{season}: saved {len(races)} races")
        time.sleep(PAUSE)
    print("Done. Raw files are in data/raw (kept out of Git on purpose).")


if __name__ == "__main__":
    main()
