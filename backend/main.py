import random
import math
from datetime import datetime, timedelta
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from database import get_db, init_db
from models import MessageCreate

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup():
    init_db()

@app.get("/messages")
def get_messages(lat: float, lng: float, radius_miles: float = 1.0):
    conn = get_db()
    now = datetime.utcnow()
    rows = conn.execute("""
        SELECT * FROM messages
        WHERE expires_at > ? AND parent_id IS NULL
    """, (now,)).fetchall()
    conn.close()

    def within_radius(row):
        dlat = row["lat"] - lat
        dlng = row["lng"] - lng
        dist = math.sqrt(dlat**2 + dlng**2) * 69
        return dist <= radius_miles

    return [dict(r) for r in rows if within_radius(r)]

@app.post("/messages")
def create_message(msg: MessageCreate):
    angle = random.uniform(0, 2 * math.pi)
    speed = random.uniform(0.2, 0.6)
    drift_dx = math.cos(angle) * speed
    drift_dy = math.sin(angle) * speed
    expires_at = datetime.utcnow() + timedelta(hours=24)

    conn = get_db()
    cursor = conn.execute("""
        INSERT INTO messages (text, lat, lng, color, drift_dx, drift_dy, expires_at, parent_id)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (msg.text, msg.lat, msg.lng, msg.color, drift_dx, drift_dy,
          expires_at, msg.parent_id))

    if msg.parent_id:
        conn.execute("UPDATE messages SET reply_count = reply_count + 1 WHERE id = ?",
                     (msg.parent_id,))

    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return {"id": new_id, "drift_dx": drift_dx, "drift_dy": drift_dy}

@app.get("/messages/{message_id}/replies")
def get_replies(message_id: int):
    conn = get_db()
    rows = conn.execute("""
        SELECT * FROM messages WHERE parent_id = ?
    """, (message_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]