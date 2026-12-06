from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RAW = DATA / "raw"
DB = DATA / "f1.db"
SQL = ROOT / "sql"
CHARTS = ROOT / "charts"
OUT = ROOT / "outputs"

FIRST_SEASON = 2026        # this season only
TARGET_SEASON = 2026
TARGET_ROUND = 23          # Abu Dhabi GP, the 2026 season finale
FIELD_SIZE = 22            # 11 teams x 2 cars in 2026


def ensure_dirs():
    for p in (RAW, CHARTS, OUT):
        p.mkdir(parents=True, exist_ok=True)


def detect_since_round(con):
    """Round number of the 2026 Azerbaijan GP (Baku) - Red Bull's last big upgrade."""
    row = con.execute("SELECT round FROM races WHERE season = ? AND circuit_id = 'baku'",
                      (TARGET_SEASON,)).fetchone()
    if row is None:
        raise SystemExit("Could not find the 2026 Baku round. Pass it yourself, "
                         "e.g. --since-round 15")
    return int(row[0])
