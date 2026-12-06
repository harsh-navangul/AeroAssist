"""Authenticated, pilot-initiated alerts (demo). The AI model never triggers alerts.

DEMO ONLY: crew PINs are fake. Production would use the airline's identity provider.
"""
import hashlib
import hmac
import secrets
import time

from app.db import get_conn

SALT = "aeroassist-demo-salt"


def _h(pin: str) -> str:
    return hashlib.sha256((SALT + pin).encode()).hexdigest()


CREW = {
    "CAPT-001": {"name": "Capt. One", "pin_hash": _h("4721")},
    "FO-002": {"name": "F/O Two", "pin_hash": _h("5832")},
}
APPROVED_ALERTS = {
    "ASSIST_SECURITY": "Request security assistance",
    "ASSIST_MEDICAL": "Request medical assistance",
    "ASSIST_TECHNICAL": "Request technical ground support",
}
TOKEN_TTL = 300                      # seconds a login stays valid
MAX_FAILS, LOCK_SECONDS = 3, 60      # lockout after 3 wrong PINs
_sessions = {}                       # token -> (crew_id, expiry)
_fails = {}                          # crew_id -> (fail_count, locked_until)


def _audit(actor: str, action: str, details: str = "") -> None:
    conn = get_conn()
    conn.execute("INSERT INTO audit_log (actor, action, details) VALUES (?, ?, ?)",
                 (actor, action, details))
    conn.commit()
    conn.close()


def authenticate(crew_id: str, pin: str):
    """Return (token, reason). reason is ok | invalid | locked. PINs are never logged."""
    now = time.time()
    count, locked_until = _fails.get(crew_id, (0, 0))
    if locked_until > now:
        _audit(crew_id, "alert_login_locked")
        return None, "locked"
    crew = CREW.get(crew_id)
    if crew is None or not hmac.compare_digest(crew["pin_hash"], _h(pin)):
        count += 1
        locked = now + LOCK_SECONDS if count >= MAX_FAILS else 0
        _fails[crew_id] = (0 if locked else count, locked)
        _audit(crew_id, "alert_login_failed")
        return None, "invalid"
    _fails.pop(crew_id, None)
    token = secrets.token_urlsafe(16)
    _sessions[token] = (crew_id, now + TOKEN_TTL)
    _audit(crew_id, "alert_login_ok")
    return token, "ok"


def crew_name(crew_id: str) -> str:
    return CREW[crew_id]["name"]


def crew_for(token: str):
    sess = _sessions.get(token)
    if not sess or sess[1] < time.time():
        _sessions.pop(token, None)
        return None
    return sess[0]


def send_alert(token: str, alert_type: str):
    """Return (alert dict, reason). reason is ok | unauthenticated | unknown_alert_type."""
    crew_id = crew_for(token)
    if not crew_id:
        return None, "unauthenticated"
    if alert_type not in APPROVED_ALERTS:
        return None, "unknown_alert_type"
    conn = get_conn()
    _fl = get_flight(crew_id)
    cur = conn.execute("INSERT INTO alerts (crew_id, alert_type, status, flight_name, flight_id) VALUES (?, ?, 'SENT', ?, ?)",
                       (crew_id, alert_type, _fl["name"], _fl["id"]))
    alert_id = cur.lastrowid
    conn.commit()
    conn.close()
    _audit(crew_id, "alert_sent", f"id={alert_id} type={alert_type}")
    return dict(id=alert_id, status="SENT"), "ok"


def get_alert(alert_id: int):
    conn = get_conn()
    row = conn.execute("SELECT * FROM alerts WHERE id=?", (alert_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def list_alerts(limit: int = 20) -> list:
    conn = get_conn()
    rows = conn.execute("SELECT * FROM alerts ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def acknowledge_alert(alert_id: int, ack_by: str) -> bool:
    conn = get_conn()
    cur = conn.execute("UPDATE alerts SET status='ACKNOWLEDGED', acknowledged_by=?, "
                       "acknowledged_at=datetime('now') WHERE id=? AND status='SENT'",
                       (ack_by, alert_id))
    conn.commit()
    changed = cur.rowcount
    conn.close()
    if changed:
        _audit(ack_by, "alert_acknowledged", f"id={alert_id}")
    return bool(changed)

def authenticate_voice(crew_id: str) -> str:
    """Start a session after the spoken passphrase was matched by app.voice_codes (not by AI)."""
    token = secrets.token_urlsafe(16)
    _sessions[token] = (crew_id, time.time() + TOKEN_TTL)
    _audit(crew_id, "alert_login_ok", "voice passphrase")
    return token


# ---------------- alert report (shown in the popup and the report window) ----------------
ALERT_INFO = {
    "ASSIST_SECURITY": dict(
        label="Security assistance request", priority="CRITICAL", team="Ground Security Desk",
        summary="The flight crew has requested security assistance. Immediate ground response is required.",
        actions=["Ground Security Desk to acknowledge the alert immediately.",
                 "Establish contact with the flight crew on the secure channel.",
                 "Notify airport security and operations control.",
                 "Do not discuss the alert on open frequencies."]),
    "ASSIST_MEDICAL": dict(
        label="Medical assistance request", priority="HIGH", team="Medical Support Desk",
        summary="The flight crew has requested medical assistance for a person on board.",
        actions=["Medical Support Desk to acknowledge the alert.",
                 "Contact the crew to confirm the number of people affected and their condition.",
                 "Arrange medical personnel and an ambulance at the destination or diversion airport.",
                 "Inform operations control of a possible diversion."]),
    "ASSIST_TECHNICAL": dict(
        label="Technical ground support request", priority="MEDIUM", team="Maintenance Control",
        summary="The flight crew has requested technical support from the ground.",
        actions=["Maintenance Control to acknowledge the alert.",
                 "Contact the crew to collect the ECAM messages and fault indications.",
                 "Prepare maintenance personnel and parts at the arrival station.",
                 "Inform operations control of any possible schedule impact."]),
}


def describe_alert(alert_id: int):
    """Full report for one alert (or None). Used by the popup and the report page."""
    row = get_alert(alert_id)
    if not row:
        return None
    info = ALERT_INFO.get(row["alert_type"], dict(
        label=APPROVED_ALERTS.get(row["alert_type"], row["alert_type"]), priority="HIGH",
        team="Ground Desk", summary="The flight crew has raised an alert.", actions=[]))
    crew = CREW.get(row["crew_id"])
    timeline = [dict(time=row["timestamp"], event="Alert raised",
                     by=(crew["name"] if crew else row["crew_id"]))]
    if row["status"] == "ACKNOWLEDGED":
        timeline.append(dict(time=row["acknowledged_at"], event="Acknowledged by ground",
                             by=row["acknowledged_by"]))
    return dict(id=row["id"], alert_type=row["alert_type"], label=info["label"],
                priority=info["priority"], team=info["team"], summary=info["summary"],
                actions=info["actions"], crew_id=row["crew_id"],
                crew_name=(crew["name"] if crew else row["crew_id"]),
                raised_at=row["timestamp"], status=row["status"],
                acknowledged_by=row["acknowledged_by"], acknowledged_at=row["acknowledged_at"],
                timeline=timeline)


# ===== FLIGHT-ALERTS: flight name / flight ID on every alert + automatic checklist-failure alert =====
def set_flight(name: str, flight_id: str) -> dict:
    name, flight_id = (name or "").strip()[:40], (flight_id or "").strip().upper()[:20]
    conn = get_conn()
    conn.execute("INSERT OR REPLACE INTO kv (k, v) VALUES ('flight_name', ?)", (name,))
    conn.execute("INSERT OR REPLACE INTO kv (k, v) VALUES ('flight_id', ?)", (flight_id,))
    conn.commit()
    conn.close()
    _audit("pilot", "flight_set", f"{name} | {flight_id}")
    return dict(name=name, id=flight_id)


# Flight comes from the crew roster / dispatch feed, never from the pilot's keyboard.
# DEMO: fixed roster. In production, replace get_flight() with a call to the airline's OFP / ACARS / dispatch system.
ACTIVE_FLIGHT = dict(name="Meridian 214", id="MXA214")
FLIGHT_ROSTER = {
    "CAPT-001": dict(name="Meridian 214", id="MXA214"),
    "FO-002": dict(name="Meridian 214", id="MXA214"),
}


def get_flight(crew_id: str = None) -> dict:
    fl = FLIGHT_ROSTER.get(crew_id) or ACTIVE_FLIGHT
    return dict(name=fl["name"], id=fl["id"])


def send_auto_alert(alert_type: str, details: str, source: str = "AEROASSIST-AUTO") -> dict:
    """Alert raised by the checklist engine (deterministic rule, not by the model). Carries flight name and ID."""
    fl = get_flight()
    conn = get_conn()
    cur = conn.execute("INSERT INTO alerts (crew_id, alert_type, status, flight_name, flight_id, details) "
                       "VALUES (?, ?, 'SENT', ?, ?, ?)", (source, alert_type, fl["name"], fl["id"], details))
    alert_id = cur.lastrowid
    conn.commit()
    conn.close()
    _audit(source, "alert_sent_auto", f"id={alert_id} type={alert_type} flight={fl['name']}/{fl['id']}")
    return dict(id=alert_id, status="SENT", flight_name=fl["name"], flight_id=fl["id"])


ALERT_INFO["AUTO_CHECKLIST_FAIL"] = dict(
    label="Automatic alert: checklist failure", priority="CRITICAL", team="Ground Operations Team",
    summary="AEROASSIST raised this alert automatically because most checklist steps failed.",
    actions=["Ground Operations Team to acknowledge the alert immediately.",
             "Contact the flight crew and confirm the situation, using the flight name and ID shown.",
             "Inform operations control, the nearest suitable airports and emergency services.",
             "Keep the crew's frequency clear; do not ask for non-essential information."])

_describe_before_flight = describe_alert


def describe_alert(alert_id: int):
    rep = _describe_before_flight(alert_id)
    if rep:
        row = get_alert(alert_id) or {}
        rep.update(flight_name=row.get("flight_name") or "", flight_id=row.get("flight_id") or "",
                   details=row.get("details") or "")
        if rep["alert_type"] == "AUTO_CHECKLIST_FAIL" and rep["details"]:
            rep["summary"] = rep["details"]
    return rep
