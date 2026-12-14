SELECT p.entity, p.period_start_year, p.recorded_station_stops,
       p.within_3_min_pct,
       p.within_3_min_pct - lag(p.within_3_min_pct) OVER history AS punctuality_change_pp,
       c.cancellation_pct,
       c.cancellation_pct - lag(c.cancellation_pct) OVER history AS cancellation_change_pp
FROM punctuality AS p
JOIN cancellations AS c USING (period_start_year, period_number, entity)
WHERE p.period_number = 8 AND p.period_start_year IN (2025, 2026)
  AND p.entity IN ('Northern Trains', 'Great Britain')
WINDOW history AS (PARTITION BY p.entity ORDER BY p.period_start_year)
ORDER BY p.entity DESC, p.period_start_year;
