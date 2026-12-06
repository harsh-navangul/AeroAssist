"""Extras: offline sheets, audit CSV export, service worker, offline page. DEMO ONLY."""
import csv
import io
from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import FileResponse, Response

from app.db import audit, get_conn

ROOT = Path(__file__).resolve().parent.parent
router = APIRouter()


def _cell(v) -> str:
    """Spreadsheet-safe cell: a leading = + - @ would run as a formula in Excel."""
    s = "" if v is None else str(v)
    return "'" + s if s[:1] in ("=", "+", "-", "@", "\t", "\r") else s


@router.get("/api/sheets")
def sheets():
    return FileResponse(ROOT / "data" / "sheets.json", media_type="application/json",
                        headers={"Cache-Control": "no-cache"})


@router.get("/api/audit.csv")
def audit_csv():
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT id, timestamp, actor, action, details FROM audit_log ORDER BY id").fetchall()
    finally:
        conn.close()
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["id", "timestamp_utc", "actor", "action", "details"])
    for r in rows:
        w.writerow([r["id"], _cell(r["timestamp"]), _cell(r["actor"]), _cell(r["action"]), _cell(r["details"])])
    return Response(buf.getvalue(), media_type="text/csv",
                    headers={"Content-Disposition": 'attachment; filename="aeroassist-audit-log.csv"'})


@router.post("/api/ground/alerts/clear-acknowledged")
def clear_acknowledged():
    """Hide acknowledged alerts from the incident log. Nothing is deleted: the audit log keeps every record."""
    conn = get_conn()
    try:
        cur = conn.execute("UPDATE alerts SET cleared=1 WHERE status='ACKNOWLEDGED' AND COALESCE(cleared,0)=0")
        conn.commit()
        n = cur.rowcount
    finally:
        conn.close()
    if n:
        audit("ground", "alerts_cleared_from_view", f"count={n}")
    return {"cleared": n}


@router.get("/sw.js")
def service_worker():
    return FileResponse(ROOT / "static" / "sw.js", media_type="application/javascript",
                        headers={"Service-Worker-Allowed": "/", "Cache-Control": "no-cache"})


@router.get("/offline")
def offline_page():
    return FileResponse(ROOT / "static" / "offline.html")
