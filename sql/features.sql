-- Rolling "form" features built with SQL window functions.
-- The frame ROWS BETWEEN 5 PRECEDING AND 1 PRECEDING looks at the previous 5 races
-- of the same season and never includes the current race (no data leakage).
-- Partitioning by season matters: the 2026 rules reset car performance.

DROP TABLE IF EXISTS features;

CREATE TABLE features AS
WITH team_race AS (
    SELECT season, round, constructor_id,
           AVG(finish_pos) AS team_avg_finish
    FROM results
    GROUP BY season, round, constructor_id
),
team_form AS (
    SELECT season, round, constructor_id,
           AVG(team_avg_finish) OVER (
               PARTITION BY season, constructor_id
               ORDER BY round
               ROWS BETWEEN 5 PRECEDING AND 1 PRECEDING
           ) AS team_form
    FROM team_race
),
driver_form AS (
    SELECT season, round, driver_id,
           AVG(finish_pos) OVER (
               PARTITION BY season, driver_id
               ORDER BY round
               ROWS BETWEEN 5 PRECEDING AND 1 PRECEDING
           ) AS driver_form
    FROM results
)
SELECT r.season, r.round, ra.circuit_id,
       r.driver_id, r.driver_name, r.constructor_id,
       r.grid, r.finish_pos, r.is_dnf,
       tf.team_form, df.driver_form
FROM results r
JOIN races ra        ON ra.season = r.season AND ra.round = r.round
LEFT JOIN team_form tf   ON tf.season = r.season AND tf.round = r.round
                        AND tf.constructor_id = r.constructor_id
LEFT JOIN driver_form df ON df.season = r.season AND df.round = r.round
                        AND df.driver_id = r.driver_id;
