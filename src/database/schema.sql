CREATE TABLE IF NOT EXISTS cancellation_snapshots (
    digest text PRIMARY KEY,
    source_url text NOT NULL,
    first_loaded_at timestamptz NOT NULL DEFAULT now(),
    response_body bytea NOT NULL
);

CREATE TABLE IF NOT EXISTS cancellations (
    period_start_year integer NOT NULL,
    period_number smallint NOT NULL CHECK (period_number BETWEEN 1 AND 13),
    entity text NOT NULL,
    trains_planned numeric CHECK (trains_planned >= 0),
    part_cancelled numeric CHECK (part_cancelled >= 0),
    full_cancelled numeric CHECK (full_cancelled >= 0),
    cancellation_pct numeric CHECK (cancellation_pct BETWEEN 0 AND 100),
    snapshot_digest text NOT NULL REFERENCES cancellation_snapshots(digest),
    PRIMARY KEY (period_start_year, period_number, entity)
);

CREATE TABLE IF NOT EXISTS punctuality_snapshots (
    digest text PRIMARY KEY,
    source_url text NOT NULL,
    first_loaded_at timestamptz NOT NULL DEFAULT now(),
    response_body bytea NOT NULL
);

CREATE TABLE IF NOT EXISTS ppm_snapshots (
    digest text PRIMARY KEY,
    source_url text NOT NULL,
    first_loaded_at timestamptz NOT NULL DEFAULT now(),
    response_body bytea NOT NULL
);

CREATE TABLE IF NOT EXISTS ppm (
    period_start_year integer NOT NULL,
    period_number smallint NOT NULL CHECK (period_number BETWEEN 1 AND 13),
    entity_level text NOT NULL CHECK (entity_level IN ('operator', 'national', 'geography', 'sector')),
    entity text NOT NULL,
    ppm_pct numeric CHECK (ppm_pct BETWEEN 0 AND 100),
    snapshot_digest text NOT NULL REFERENCES ppm_snapshots(digest),
    PRIMARY KEY (period_start_year, period_number, entity_level, entity)
);

CREATE TABLE IF NOT EXISTS punctuality (
    period_start_year integer NOT NULL,
    period_number smallint NOT NULL CHECK (period_number BETWEEN 1 AND 13),
    entity text NOT NULL,
    recorded_station_stops bigint CHECK (recorded_station_stops >= 0),
    on_time_pct numeric CHECK (on_time_pct BETWEEN 0 AND 100),
    within_3_min_pct numeric CHECK (within_3_min_pct BETWEEN 0 AND 100),
    within_15_min_pct numeric CHECK (within_15_min_pct BETWEEN 0 AND 100),
    snapshot_digest text NOT NULL REFERENCES punctuality_snapshots(digest),
    PRIMARY KEY (period_start_year, period_number, entity)
);
