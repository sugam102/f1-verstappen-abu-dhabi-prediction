DROP TABLE IF EXISTS results;
DROP TABLE IF EXISTS races;

CREATE TABLE races (
    season       INTEGER NOT NULL,
    round        INTEGER NOT NULL,
    race_name    TEXT,
    circuit_id   TEXT,
    race_date    TEXT,
    PRIMARY KEY (season, round)
);

CREATE TABLE results (
    season         INTEGER NOT NULL,
    round          INTEGER NOT NULL,
    driver_id      TEXT NOT NULL,
    driver_name    TEXT,
    constructor_id TEXT,
    grid           INTEGER,      -- starting position (pit-lane start stored as last place)
    finish_pos     INTEGER,      -- classified position (retirements are ranked by laps completed)
    status         TEXT,
    is_dnf         INTEGER,      -- 1 = did not finish, 0 = finished or classified a lap down
    points         REAL,
    PRIMARY KEY (season, round, driver_id),
    FOREIGN KEY (season, round) REFERENCES races (season, round)
);

CREATE INDEX idx_results_driver ON results (driver_id, season, round);
