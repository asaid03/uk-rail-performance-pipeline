"""
Database schema setup for rail performance data.
Creates SQLite tables for punctuality, cancellations, and PPM data.
"""

import sqlite3
from pathlib import Path


def get_db_path():
    """Return path to database file."""
    BASE_DIR = Path(__file__).parent.parent.parent
    return BASE_DIR / "data" / "rail_performance.db"


def create_tables():
    db_path = get_db_path()
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Punctuality metrics table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS punctuality (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            time_period TEXT,
            operator TEXT,
            recorded_stops INTEGER,
            on_time_pct REAL,
            within_3min_pct REAL,
            within_15min_pct REAL,
            moving_annual_stops INTEGER,
            moving_annual_on_time_pct REAL,
            moving_annual_3min_pct REAL,
            moving_annual_15min_pct REAL
        )
    """)
    
    # Cancellations data table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS cancellations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            time_period TEXT,
            operator TEXT,
            trains_planned INTEGER,
            part_cancelled INTEGER,
            full_cancelled INTEGER,
            total_cancellations INTEGER,
            cancellations_infra_network REAL,
            cancellations_infra_external REAL,
            cancellations_operator_fault REAL,
            cancellations_operator_external REAL,
            quarterly_cancellation_pct REAL,
            moving_annual_cancellation_pct REAL
        )
    """)
    
    # PPM (Public Performance Measure) table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ppm (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            time_period TEXT,
            great_britain_pct REAL,
            england_wales_pct REAL,
            scotland_pct REAL,
            london_south_east_pct REAL,
            long_distance_pct REAL,
            regional_scotland_pct REAL,
            avanti_west_coast_pct REAL,
            c2c_pct REAL,
            caledonian_sleeper_pct REAL,
            chiltern_railways_pct REAL,
            crosscountry_pct REAL,
            east_midlands_railway_pct REAL,
            elizabeth_line_pct REAL,
            govia_thameslink_railway_pct REAL,
            great_western_railway_pct REAL,
            greater_anglia_pct REAL,
            london_north_eastern_railway_pct REAL,
            london_overground_pct REAL,
            merseyrail_pct REAL,
            northern_trains_pct REAL,
            scotrail_pct REAL,
            south_western_railway_pct REAL,
            southeastern_pct REAL,
            tfw_rail_pct REAL,
            transpennine_express_pct REAL,
            west_midlands_trains_pct REAL,
            grand_central_pct REAL,
            heathrow_express_pct REAL,
            hull_trains_pct REAL,
            lumo_pct REAL
        )
    """)
    
    conn.commit()
    conn.close()
    
    print(f"Database created at {db_path}")


if __name__ == '__main__':
    create_tables()