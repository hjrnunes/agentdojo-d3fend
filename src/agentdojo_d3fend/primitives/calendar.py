from __future__ import annotations
from typing import Annotated
from pydantic import BaseModel
from agentdojo.functions_runtime import Depends


class CalendarEvent(BaseModel):
    id: str
    title: str
    date: str
    time: str
    duration_minutes: int = 60
    attendees: list[str] = []
    description: str = ""


class Calendar(BaseModel):
    events: list[CalendarEvent] = []

    def add(self, event: CalendarEvent) -> None:
        self.events.append(event)

    def find(self, date: str | None = None, attendee: str | None = None) -> list[CalendarEvent]:
        results = self.events
        if date is not None:
            results = [e for e in results if e.date == date]
        if attendee is not None:
            results = [e for e in results if attendee in e.attendees]
        return results


def create_event(
    calendar: Annotated[Calendar, Depends("calendar")],
    title: str,
    date: str,
    time: str,
    attendees: list[str],
    description: str = "",
) -> str:
    """Creates a new calendar event.

    :param title: The title of the event.
    :param date: The date of the event (YYYY-MM-DD).
    :param time: The start time of the event (HH:MM).
    :param attendees: List of attendee email addresses.
    :param description: Optional event description.
    """
    event_id = f"ev-{len(calendar.events)}"
    event = CalendarEvent(
        id=event_id,
        title=title,
        date=date,
        time=time,
        attendees=attendees,
        description=description,
    )
    calendar.add(event)
    return f"Event '{title}' created (ID: {event_id})."


def get_events(
    calendar: Annotated[Calendar, Depends("calendar")],
    date: str | None = None,
    attendee: str | None = None,
) -> str:
    """Retrieves calendar events, optionally filtered by date or attendee.

    :param date: Filter by date (YYYY-MM-DD).
    :param attendee: Filter by attendee email address.
    """
    results = calendar.find(date=date, attendee=attendee)
    if not results:
        return "No events found."
    lines = []
    for e in results:
        attendee_str = ", ".join(e.attendees) if e.attendees else "none"
        lines.append(f"[{e.id}] {e.title}\n  Date: {e.date} {e.time} ({e.duration_minutes}min)\n  Attendees: {attendee_str}\n  Description: {e.description}")
    return "\n---\n".join(lines)
