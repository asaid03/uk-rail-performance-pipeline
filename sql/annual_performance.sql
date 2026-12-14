-- Complete financial years only. Use service volume as the denominator.
-- The stop-weighted estimate uses source percentages rounded to two decimals.
SELECT c.entity, c.period_start_year, sum(c.trains_planned) AS planned_trains,
       sum(c.full_cancelled) AS full_cancelled, sum(c.part_cancelled) AS part_cancelled,
       round(100 * sum(c.full_cancelled + 0.5 * c.part_cancelled)
                 / nullif(sum(c.trains_planned), 0), 2) AS estimated_cancellation_pct,
       round(sum(p.within_3_min_pct * p.recorded_station_stops)
                 / nullif(sum(p.recorded_station_stops), 0), 2) AS estimated_within_3_min_pct
FROM cancellations c
JOIN punctuality p USING (entity, period_start_year, period_number)
WHERE c.entity IN ('Northern Trains', 'Great Britain')
GROUP BY c.entity, c.period_start_year
HAVING count(*) = 13
   AND count(c.trains_planned + c.full_cancelled + c.part_cancelled) = 13
   AND count(p.within_3_min_pct * p.recorded_station_stops) = 13
ORDER BY c.entity DESC, c.period_start_year;
