"""
FastAPI application for UK Rail Performance Pipeline.
Provides REST endpoints to query rail performance data.
"""

from fastapi import FastAPI, HTTPException
import sqlite3
from pathlib import Path
from typing import List, Dict, Any


app = FastAPI(
    title="UK Rail Performance API",
    description="API for querying UK rail punctuality and cancellation data",
    version="1.0.0"
)


def get_db_connection():
    """Get database connection."""
    BASE_DIR = Path(__file__).parent.parent.parent
    db_path = BASE_DIR / "data" / "rail_performance.db"
    return sqlite3.connect(db_path)


def query_db(query: str, params: tuple = ()) -> List[Dict[str, Any]]:
    """Execute query and return results as list of dicts."""
    conn = get_db_connection()
    conn.row_factory = sqlite3.Row #
    cursor = conn.cursor()
    cursor.execute(query, params)
    results = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return results


@app.get("/")
def root():
    """Root endpoint with API info."""
    return {
        "message": "UK Rail Performance API",
        "endpoints": [
            "/operators",
            "/punctuality/{operator}",
            "/cancellations/{operator}",
            "/ppm",
            "/metrics/summary"
        ]
    }


@app.get("/operators")
def get_operators():
    """Get list of all train operators."""
    query = """
        SELECT DISTINCT national_or_operator 
        FROM punctuality 
        WHERE national_or_operator != 'Great Britain' 
        ORDER BY national_or_operator
    """
    results = query_db(query)
    operators = [row['national_or_operator'] for row in results]
    return {"operators": operators, "count": len(operators)}


@app.get("/punctuality/{operator}")
def get_punctuality(operator: str):
    """Get punctuality data for a specific operator."""
    query = """
        SELECT time_period, national_or_operator, 
               trains_arriving_within_59_seconds_percentage as on_time_pct,
               trains_arriving_within_3_minutes_percentage as within_3min_pct,
               trains_arriving_within_15_minutes_percentage as within_15min_pct
        FROM punctuality 
        WHERE national_or_operator = ?
        ORDER BY time_period DESC
    """
    results = query_db(query, (operator,))
    
    if not results:
        raise HTTPException(status_code=404, detail=f"Operator '{operator}' not found")
    
    return {"operator": operator, "data": results, "count": len(results)}


@app.get("/cancellations/{operator}")
def get_cancellations(operator: str):
    """Get cancellation data for a specific operator."""
    query = """
        SELECT time_period, national_or_operator, 
               number_of_trains_planned as trains_planned,
               cancellations as total_cancellations,
               quarterly_cancellationspercentage as cancellation_pct
        FROM cancellations 
        WHERE national_or_operator = ?
        ORDER BY time_period DESC
    """
    results = query_db(query, (operator,))
    
    if not results:
        raise HTTPException(status_code=404, detail=f"Operator '{operator}' not found")
    
    return {"operator": operator, "data": results, "count": len(results)}


@app.get("/ppm")
def get_ppm_data():
    """Get all PPM (Public Performance Measure) data."""
    query = """
        SELECT time_period, 
               great_britain_percentage as gb_pct,
               avanti_west_coast_percentage as avanti_pct,
               c2c_percentage as c2c_pct
        FROM ppm
        ORDER BY time_period DESC
    """
    results = query_db(query)
    return {"data": results, "count": len(results)}


@app.get("/metrics/summary")
def get_metrics_summary():
    """Get summary statistics across all operators."""
    query = """
        SELECT 
            COUNT(DISTINCT national_or_operator) as total_operators,
            AVG(trains_arriving_within_59_seconds_percentage) as avg_on_time_pct,
            MIN(trains_arriving_within_59_seconds_percentage) as worst_on_time_pct,
            MAX(trains_arriving_within_59_seconds_percentage) as best_on_time_pct
        FROM punctuality
        WHERE national_or_operator != 'Great Britain'
    """
    results = query_db(query)
    return results[0] if results else {}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)