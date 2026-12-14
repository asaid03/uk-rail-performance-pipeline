-- Period 08, fiscal years starting April 2025 and April 2026.
-- Each source contributes one observation per entity and railway period.
SELECT c.entity, c.period_start_year, c.trains_planned, c.part_cancelled, c.full_cancelled,
       p.recorded_station_stops, c.cancellation_pct, p.within_3_min_pct, m.ppm_pct,
       c.cancellation_pct - lag(c.cancellation_pct) OVER history AS cancellations_change_pp,
       p.within_3_min_pct - lag(p.within_3_min_pct) OVER history AS punctuality_change_pp,
       m.ppm_pct - lag(m.ppm_pct) OVER history AS ppm_change_pp
FROM cancellations c
JOIN punctuality p USING (entity, period_start_year, period_number)
JOIN ppm m USING (entity, period_start_year, period_number)
WHERE c.period_number = 8 AND c.period_start_year IN (2025, 2026)
  AND c.entity IN ('Northern Trains', 'Great Britain')
  AND m.entity_level IN ('operator', 'national')
WINDOW history AS (PARTITION BY c.entity ORDER BY c.period_start_year)
ORDER BY c.entity DESC, c.period_start_year;
