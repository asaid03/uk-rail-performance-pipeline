-- Compare each operator with itself in Period 08. Keep ties at the same rank.
WITH rates AS (
    SELECT entity, period_start_year, 'Cancellations' AS metric, cancellation_pct AS rate
    FROM cancellations
    WHERE period_number = 8 AND period_start_year IN (2025, 2026) AND entity <> 'Great Britain'
    UNION ALL
    SELECT entity, period_start_year, 'Three-minute punctuality', within_3_min_pct
    FROM punctuality
    WHERE period_number = 8 AND period_start_year IN (2025, 2026) AND entity <> 'Great Britain'
    UNION ALL
    SELECT entity, period_start_year, 'PPM', ppm_pct
    FROM ppm
    WHERE period_number = 8 AND period_start_year IN (2025, 2026) AND entity_level = 'operator'
), changes AS (
    SELECT metric, newer.entity, older.rate AS rate_2025_pct, newer.rate AS rate_2026_pct,
           newer.rate - older.rate AS change_pp,
           CASE WHEN metric = 'Cancellations' THEN older.rate - newer.rate
                ELSE newer.rate - older.rate END AS improvement_pp
    FROM rates older JOIN rates newer USING (metric, entity)
    WHERE older.period_start_year = 2025 AND newer.period_start_year = 2026
      AND older.rate IS NOT NULL AND newer.rate IS NOT NULL
)
SELECT metric, entity, rate_2025_pct, rate_2026_pct, change_pp,
       CASE WHEN improvement_pp > 0 THEN 'Improved'
            WHEN improvement_pp < 0 THEN 'Worsened' ELSE 'Unchanged' END AS outcome,
       dense_rank() OVER (PARTITION BY metric ORDER BY improvement_pp DESC) AS rank_best_change,
       dense_rank() OVER (PARTITION BY metric ORDER BY improvement_pp ASC) AS rank_worst_change
FROM changes
ORDER BY metric, rank_best_change, entity;
