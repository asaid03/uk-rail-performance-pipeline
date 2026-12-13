from contextlib import closing

from fastapi import FastAPI, HTTPException
from psycopg2.extras import RealDictCursor

from src.database.load import connect

app = FastAPI(title="Rail cancellations")


@app.get("/cancellations/{operator}")
def cancellations(operator: str):
    with closing(connect()) as conn, conn.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute("""
            SELECT period_start_year, period_number, trains_planned,
                   part_cancelled, full_cancelled, cancellation_pct
            FROM cancellations WHERE entity = %s
            ORDER BY period_start_year DESC, period_number DESC
        """, (operator,))
        rows = cur.fetchall()
    if not rows:
        raise HTTPException(status_code=404, detail="No records for this operator")
    return {"operator": operator, "count": len(rows), "data": rows}
