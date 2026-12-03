"""Google Calendar (optional, read only).

Placeholder: reports "not connected" so Home can show "Calendar is off. Turn it on in Settings."
Next step: Google OAuth (testing mode expires after 7 days), calendarList.list for the
picker, then events.list for today and upcoming events.
"""
from __future__ import annotations

from fastapi import APIRouter

router = APIRouter(prefix="/calendar", tags=["calendar"])


@router.get("/status")
def status():
    return {"connected": False, "calendars": [], "selected": []}
