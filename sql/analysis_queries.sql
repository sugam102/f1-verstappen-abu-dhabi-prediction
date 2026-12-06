-- name: avg_finish_by_grid
SELECT grid, ROUND(AVG(finish_pos), 2) AS avg_finish, COUNT(*) AS n
FROM results
WHERE is_dnf = 0 AND grid BETWEEN 1 AND 20
GROUP BY grid
ORDER BY grid;

-- name: dnf_rate_by_grid_bucket
SELECT CASE WHEN grid <= 3 THEN '1-3'
            WHEN grid <= 6 THEN '4-6'
            WHEN grid <= 10 THEN '7-10'
            ELSE '11+' END AS grid_bucket,
       ROUND(100.0 * AVG(is_dnf), 1) AS dnf_pct,
       COUNT(*) AS n
FROM results
GROUP BY grid_bucket
ORDER BY MIN(grid);

-- name: winners_since_baku
SELECT r.round, ra.race_name, r.driver_name, r.constructor_id AS team, r.grid AS winner_grid
FROM results r
JOIN races ra ON ra.season = r.season AND ra.round = r.round
WHERE r.finish_pos = 1
ORDER BY r.round;

-- name: grid_shuffle_by_race
-- Average absolute difference between grid and finish (lower = harder to pass)
SELECT ra.round, ra.race_name,
       ROUND(AVG(ABS(r.grid - r.finish_pos)), 2) AS avg_shuffle,
       COUNT(*) AS n
FROM results r
JOIN races ra ON ra.season = r.season AND ra.round = r.round
WHERE r.is_dnf = 0
GROUP BY ra.round, ra.race_name
ORDER BY ra.round;
