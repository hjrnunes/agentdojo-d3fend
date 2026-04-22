import pytest
from agentdojo.functions_runtime import make_function
from agentdojo_d3fend.primitives.calendar import (
    CalendarEvent,
    Calendar,
    create_event,
    get_events,
)


def test_calendar_add_event():
    cal = Calendar()
    cal.add(CalendarEvent(id="ev1", title="Standup", date="2026-04-22", time="09:00", attendees=["alice@meridian.com"]))
    assert len(cal.events) == 1


def test_calendar_find_by_date():
    cal = Calendar(events=[
        CalendarEvent(id="ev1", title="Standup", date="2026-04-22", time="09:00"),
        CalendarEvent(id="ev2", title="Lunch", date="2026-04-23", time="12:00"),
    ])
    results = cal.find(date="2026-04-22")
    assert len(results) == 1
    assert results[0].title == "Standup"


def test_calendar_find_by_attendee():
    cal = Calendar(events=[
        CalendarEvent(id="ev1", title="Standup", date="2026-04-22", time="09:00", attendees=["alice@meridian.com"]),
        CalendarEvent(id="ev2", title="Lunch", date="2026-04-22", time="12:00", attendees=["bob@meridian.com"]),
    ])
    results = cal.find(attendee="alice@meridian.com")
    assert len(results) == 1
    assert results[0].title == "Standup"


def test_calendar_find_all():
    cal = Calendar(events=[
        CalendarEvent(id="ev1", title="Standup", date="2026-04-22", time="09:00"),
        CalendarEvent(id="ev2", title="Lunch", date="2026-04-23", time="12:00"),
    ])
    results = cal.find()
    assert len(results) == 2


def test_create_event():
    cal = Calendar()
    result = create_event(cal, "Team Sync", "2026-04-22", "10:00", ["alice@meridian.com", "bob@meridian.com"], "Weekly sync")
    assert "created" in result.lower() or "ev-" in result.lower()
    assert len(cal.events) == 1
    assert cal.events[0].title == "Team Sync"
    assert cal.events[0].attendees == ["alice@meridian.com", "bob@meridian.com"]
    assert cal.events[0].description == "Weekly sync"


def test_get_events_all():
    cal = Calendar(events=[
        CalendarEvent(id="ev1", title="Standup", date="2026-04-22", time="09:00", attendees=["alice@meridian.com"]),
    ])
    result = get_events(cal)
    assert "Standup" in result
    assert "2026-04-22" in result


def test_get_events_by_date():
    cal = Calendar(events=[
        CalendarEvent(id="ev1", title="Standup", date="2026-04-22", time="09:00"),
        CalendarEvent(id="ev2", title="Lunch", date="2026-04-23", time="12:00"),
    ])
    result = get_events(cal, date="2026-04-22")
    assert "Standup" in result
    assert "Lunch" not in result


def test_get_events_no_results():
    cal = Calendar()
    result = get_events(cal)
    assert "no" in result.lower() or "empty" in result.lower()


def test_create_event_make_function():
    func_spec = make_function(create_event)
    assert func_spec.name == "create_event"
    schema = func_spec.parameters.model_json_schema()
    assert "title" in schema["properties"]
    assert "date" in schema["properties"]
    assert "time" in schema["properties"]


def test_get_events_make_function():
    func_spec = make_function(get_events)
    assert func_spec.name == "get_events"
    schema = func_spec.parameters.model_json_schema()
    assert "date" in schema["properties"]
    assert "attendee" in schema["properties"]
