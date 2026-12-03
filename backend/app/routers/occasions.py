"""Occasions: the buttons on Home, plus "Your occasions" (A2) and "Add an occasion" (E1)."""
from __future__ import annotations

import json
import sqlite3

from fastapi import APIRouter, Depends

from ..db import get_conn, row_to_occasion
from ..errors import NotFound
from ..models import Occasion, OccasionIn, OccasionPatch, ReorderIn

router = APIRouter(prefix="/occasions", tags=["occasions"])

JSON_FIELDS = ("favourite_artists", "genres", "playlist_ids")


def _get(conn: sqlite3.Connection, occasion_id: int) -> dict:
    row = conn.execute("SELECT * FROM occasions WHERE id = ?", (occasion_id,)).fetchone()
    if not row:
        raise NotFound("That occasion does not exist.")
    return row_to_occasion(row)


@router.get("", response_model=list[Occasion])
def list_occasions(conn: sqlite3.Connection = Depends(get_conn)):
    rows = conn.execute("SELECT * FROM occasions ORDER BY position, id").fetchall()
    return [row_to_occasion(r) for r in rows]


@router.post("", response_model=Occasion, status_code=201)
def create_occasion(body: OccasionIn, conn: sqlite3.Connection = Depends(get_conn)):
    pos = conn.execute("SELECT COALESCE(MAX(position), -1) + 1 FROM occasions").fetchone()[0]
    cur = conn.execute(
        "INSERT INTO occasions (name, icon, favourite_artists, genres, mood, playlist_ids, position) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (body.name.strip(), body.icon, json.dumps(body.favourite_artists), json.dumps(body.genres),
         body.mood, json.dumps(body.playlist_ids), pos),
    )
    return _get(conn, cur.lastrowid)


@router.get("/{occasion_id}", response_model=Occasion)
def get_occasion(occasion_id: int, conn: sqlite3.Connection = Depends(get_conn)):
    return _get(conn, occasion_id)


@router.patch("/{occasion_id}", response_model=Occasion)
def update_occasion(occasion_id: int, body: OccasionPatch, conn: sqlite3.Connection = Depends(get_conn)):
    _get(conn, occasion_id)
    changes = body.model_dump(exclude_unset=True)
    for key, value in changes.items():
        if key in JSON_FIELDS:
            value = json.dumps(value or [])
        elif key == "quick_card_done":
            value = int(bool(value))
        elif key == "name" and value is not None:
            value = value.strip()
        conn.execute(f"UPDATE occasions SET {key} = ? WHERE id = ?", (value, occasion_id))
    return _get(conn, occasion_id)


@router.delete("/{occasion_id}", status_code=204)
def delete_occasion(occasion_id: int, conn: sqlite3.Connection = Depends(get_conn)):
    _get(conn, occasion_id)
    conn.execute("DELETE FROM occasions WHERE id = ?", (occasion_id,))


@router.put("/order", response_model=list[Occasion])
def reorder(body: ReorderIn, conn: sqlite3.Connection = Depends(get_conn)):
    for pos, oid in enumerate(body.ids):
        conn.execute("UPDATE occasions SET position = ? WHERE id = ?", (pos, oid))
    rows = conn.execute("SELECT * FROM occasions ORDER BY position, id").fetchall()
    return [row_to_occasion(r) for r in rows]
