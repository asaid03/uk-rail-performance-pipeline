-- Matched operator panel. One vote per operator, regardless of service volume.
WITH pairs AS (
    SELECT newer.entity,
           newer.cancellation_pct - older.cancellation_pct AS cancellations_change,
           p_new.within_3_min_pct - p_old.within_3_min_pct AS punctuality_change
    FROM cancellations newer
    JOIN cancellations older ON older.entity = newer.entity
        AND older.period_number = newer.period_number
        AND older.period_start_year = newer.period_start_year - 1
    JOIN punctuality p_new ON (p_new.entity, p_new.period_start_year, p_new.period_number)
        = (newer.entity, newer.period_start_year, newer.period_number)
    JOIN punctuality p_old ON (p_old.entity, p_old.period_start_year, p_old.period_number)
        = (older.entity, older.period_start_year, older.period_number)
    WHERE newer.period_start_year = 2026 AND newer.period_number = 8
      AND newer.entity <> 'Great Britain'
)
SELECT count(*) AS matched_with_both_rates,
       count(*) FILTER (WHERE cancellations_change > 0) AS cancellations_worsened,
       count(*) FILTER (WHERE punctuality_change < 0) AS punctuality_worsened,
       count(*) FILTER (WHERE cancellations_change > 0 AND punctuality_change < 0) AS both_worsened,
       count(*) FILTER (WHERE cancellations_change < 0 AND punctuality_change > 0) AS both_improved
FROM pairs WHERE cancellations_change IS NOT NULL AND punctuality_change IS NOT NULL;
