from contextlib import closing

from fastapi import FastAPI, HTTPException
from psycopg2.extras import RealDictCursor

from src.database.load import connect

app = FastAPI(title="Rail performance")


@app.get("/cancellations/{operator}")
def cancellations(operator: str):
    return operator_series(operator, """
            SELECT period_start_year, period_number, trains_planned,
                   part_cancelled, full_cancelled, cancellation_pct
            FROM cancellations WHERE entity = %s
            ORDER BY period_start_year DESC, period_number DESC
        """)


@app.get("/punctuality/{operator}")
def punctuality(operator: str):
    return operator_series(operator, """
        SELECT period_start_year, period_number, recorded_station_stops,
               on_time_pct, within_3_min_pct, within_15_min_pct
        FROM punctuality WHERE entity = %s
        ORDER BY period_start_year DESC, period_number DESC
    """)


@app.get("/ppm/{operator}")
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
