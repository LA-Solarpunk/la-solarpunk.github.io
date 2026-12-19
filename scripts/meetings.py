"""Our next meetings, read from CRASH Space's calendar.

data/meetings.yaml names the calendar (an iCal feed) and how to recognise
our events in it. Repeating events, cancelled dates and one-off changes are
all handled by the calendar itself.

Publishes for templates (and for pages with `jinja: true`):

- data.upcoming_meetings: the next few meetings, each
  {"title": "Solarpunk Meetup", "date": "2027-01-21",
   "day": "Thursday, January 21", "short": "Thu, Jan 21, 7pm",
   "time": "7–8pm", "today": False}
- data.next_meeting: the first of them, or None.
- data.meetings_calendar_page: where to see the whole calendar.

If the calendar can't be read (no network, no calendar packages: see
requirements.txt), the build goes on and these are empty, so the pages just
leave the dates out.
"""

import re
import sys
import urllib.request
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from sonne.script_api import get_variable, sonne_var

LA = ZoneInfo("America/Los_Angeles")
config = get_variable("meetings") or {}


def warn(message):
    print(f"meetings.py: {message}", file=sys.stderr)


def clock(moment):
    """7pm, 6:30pm."""
    hour = moment.hour % 12 or 12
    minutes = f":{moment.minute:02d}" if moment.minute else ""
    return f"{hour}{minutes}{'am' if moment.hour < 12 else 'pm'}"


def time_range(start, end):
    """7–8pm, 6:30–9:30pm, 11am–2pm."""
    if not end or end <= start:
        return clock(start)
    a, b = clock(start), clock(end)
    if a[-2:] == b[-2:]:
        a = a[:-2]
    return f"{a}–{b}"


def title_of(event):
    """The event's title without calendar labels like [PUBLIC] or [HYBRID]."""
    title = re.sub(r"\s*\[[^\]]*\]", "", str(event.get("SUMMARY", "")))
    return re.sub(r"\s+", " ", title).strip()


def local(value):
    """A DTSTART/DTEND value as a Los Angeles datetime (all-day = midnight)."""
    if isinstance(value, datetime):
        return value.astimezone(LA) if value.tzinfo else value.replace(tzinfo=LA)
    return datetime(value.year, value.month, value.day, tzinfo=LA)


def upcoming(ics, now):
    import icalendar
    import recurring_ical_events

    pattern = re.compile(str(config.get("match", "solar ?punk")), re.I)
    calendar = icalendar.Calendar.from_ical(ics)
    end = now + timedelta(days=int(config.get("days_ahead", 120)))
    found = []
    for event in recurring_ical_events.of(calendar).between(now, end):
        title = title_of(event)
        if not pattern.search(title) or str(event.get("STATUS", "")).upper() == "CANCELLED":
            continue
        if re.search(r"\bcancel", title, re.I):
            continue
        start = local(event["DTSTART"].dt)
        finish = local(event["DTEND"].dt) if event.get("DTEND") else None
        if (finish or start) < now:
            continue
        all_day = not isinstance(event["DTSTART"].dt, datetime)
        found.append(
            {
                "title": title,
                "date": start.date().isoformat(),
                "start": start.isoformat(),
                "day": f"{start:%A}, {start:%B} {start.day}",
                # For tight spaces: "Thu, Jan 7, 6:30pm".
                "short": f"{start:%a}, {start:%b} {start.day}" + ("" if all_day else f", {clock(start)}"),
                "time": "" if all_day else time_range(start, finish),
                "today": start.date() == now.date(),
            }
        )
    found.sort(key=lambda m: m["start"])
    return found[: int(config.get("show", 4))]


meetings = []
url = config.get("calendar")
if url:
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "sonne-site-build"})
        with urllib.request.urlopen(request, timeout=20) as response:
            meetings = upcoming(response.read(), datetime.now(LA))
    except ImportError:
        warn("the calendar packages aren't installed (pip install -r requirements.txt); no meeting dates")
    except Exception as error:  # a build without dates beats no build
        warn(f"couldn't read the calendar ({error}); no meeting dates")

sonne_var("upcoming_meetings", meetings)
sonne_var("next_meeting", meetings[0] if meetings else None)
sonne_var("meetings_calendar_page", config.get("calendar_page", ""))
