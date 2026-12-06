-- Season stats per driver for races with round >= :since_round and round < :target_round.
-- Run once with :since_round = 1 (whole season) and once with the Baku round (post-upgrade).
-- avg_places_gained = average of (grid - finish): positive = moves forward in races.
SELECT r.driver_id,
       r.driver_name,
       (SELECT r2.constructor_id FROM results r2
         WHERE r2.driver_id = r.driver_id AND r2.season = :season
         ORDER BY r2.round DESC LIMIT 1)            AS team,
       COUNT(*)                                      AS races,
       SUM(r.finish_pos = 1)                         AS wins,
       SUM(r.finish_pos <= 3)                        AS podiums,
       ROUND(SUM(r.points), 1)                       AS points,
       ROUND(AVG(r.finish_pos), 2)                   AS avg_finish,
       ROUND(AVG(r.grid), 2)                         AS avg_grid,
       ROUND(AVG(r.grid - r.finish_pos), 2)          AS avg_places_gained,
       SUM(r.is_dnf)                                 AS dnfs
FROM results r
WHERE r.season = :season
  AND r.round >= :since_round
  AND r.round <  :target_round
GROUP BY r.driver_id, r.driver_name
ORDER BY points DESC, wins DESC;
