"""The next meetings, worked out from data/meetings.yaml.

Publishes for templates (and for pages with `jinja: true`):

- data.next_meeting: {"date": "2026-12-24", "label": "Thursday, December 24",
  "today": False}, or None when the schedule gives no date.
- data.upcoming_meetings: the next four, in the same form.

Dates are counted in Los Angeles time, from the day the site is built.
"""

import calendar
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from sonne.script_api import get_variable, sonne_var

WEEKDAYS = [name.lower() for name in calendar.day_name]


def _as_date(value):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value))


def scheduled(start, end, weekday, weeks):
    """Every date from start to end that is one of the given weeks' weekday."""
    day = start
    while day <= end:
        if day.weekday() == weekday and (day.day - 1) // 7 + 1 in weeks:
            yield day
        day += timedelta(days=1)


def entry(day, today):
    return {
        "date": day.isoformat(),
        "label": f"{day:%A}, {day:%B} {day.day}",
        "today": day == today,
    }


config = get_variable("meetings") or {}
today = datetime.now(ZoneInfo("America/Los_Angeles")).date()
horizon = today + timedelta(days=120)

weekday = WEEKDAYS.index(str(config.get("weekday", "Thursday")).lower())
weeks = {int(w) for w in config.get("weeks", [2, 4])}
cancelled = {_as_date(d) for d in config.get("cancelled") or []}
extra = {_as_date(d) for d in config.get("extra") or []}

days = set(scheduled(today, horizon, weekday, weeks)) | {d for d in extra if today <= d <= horizon}
upcoming = [entry(d, today) for d in sorted(days - cancelled)][:4]

sonne_var("upcoming_meetings", upcoming)
sonne_var("next_meeting", upcoming[0] if upcoming else None)
