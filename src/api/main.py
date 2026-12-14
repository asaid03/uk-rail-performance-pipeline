from contextlib import closing

from fastapi import FastAPI, HTTPException
from psycopg2.extras import RealDictCursor
from src.api.models import Cancellation, DestinationPerformance, Punctuality, Series

from src.database.load import connect

app = FastAPI(
    title="Great Britain rail performance",
    description="Railway-period histories from ORR. Percentages range from 0 to 100. "
                "Source values marked not applicable are returned as null.",
    version="2.0",
)


@app.get("/operators", response_model=list[str])
def operators():
    """List operator labels available for cancellation comparisons."""
    with closing(connect()) as conn, conn.cursor() as cur:
        cur.execute("""
            SELECT DISTINCT entity FROM cancellations
            WHERE entity <> 'Great Britain' ORDER BY entity
        """)
        return [row[0] for row in cur.fetchall()]


@app.get("/cancellations/{operator}", response_model=Series[Cancellation])
def cancellations(operator: str):
    return operator_series(operator, """
            SELECT period_start_year, period_number, trains_planned,
                   part_cancelled, full_cancelled, cancellation_pct
            FROM cancellations WHERE entity = %s
            ORDER BY period_start_year DESC, period_number DESC
        """)


@app.get("/punctuality/{operator}", response_model=Series[Punctuality])
def punctuality(operator: str):
    return operator_series(operator, """
        SELECT period_start_year, period_number, recorded_station_stops,
               on_time_pct, within_3_min_pct, within_15_min_pct
        FROM punctuality WHERE entity = %s
        ORDER BY period_start_year DESC, period_number DESC
    """)


@app.get("/ppm/{operator}", response_model=Series[DestinationPerformance])
def ppm(operator: str):
    return operator_series(operator, """
        SELECT period_start_year, period_number, entity_level, ppm_pct
        FROM ppm WHERE entity = %s
        ORDER BY period_start_year DESC, period_number DESC
    """)


def operator_series(operator, query):
    with closing(connect()) as conn, conn.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute(query, (operator,))
        rows = cur.fetchall()
    if not rows:
        raise HTTPException(status_code=404, detail="No records for this operator")
    return {"operator": operator, "count": len(rows), "data": rows}
