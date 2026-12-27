#!/usr/bin/env python3
"""Create the public calendar of the Lördagskurserna.

Converts the table in 'docs/veckoschemat.md'
to an iCalendar file, 'docs/veckoschemat.ics',
that people can subscribe to.
Run this before 'zensical build'.

- Regular course days use the regular course hours, at Uppsala Makerspace
- Days that link to a page in 'verksamheter' use the time ('Tiderna')
  and location ('Var') in that page, if present
- Days without a course ('Ej kurs') are all-day events
- Activities with a question mark are marked as preliminary

Usage:

  ./scripts/create_calendar.py
"""

import datetime
import pathlib
import re
import sys

DOCS_FOLDER = pathlib.Path(__file__).resolve().parent.parent / "docs"
SCHEDULE_FILE = DOCS_FOLDER / "veckoschemat.md"
CALENDAR_FILE = DOCS_FOLDER / "veckoschemat.ics"
WEBSITE_URL = "https://uppsala-makerspace.github.io/loerdagskurser/"
SCHEDULE_URL = WEBSITE_URL + "veckoschemat/"

# From 'docs/dagschemat.md': first course starts, last course ends
REGULAR_START_TIME = "0900"
REGULAR_END_TIME = "1500"
REGULAR_LOCATION = "Uppsala Makerspace, Ekeby Bruk 6M, 752 63 Uppsala"

TIMEZONE_LINES = """BEGIN:VTIMEZONE
TZID:Europe/Stockholm
BEGIN:DAYLIGHT
TZOFFSETFROM:+0100
TZOFFSETTO:+0200
TZNAME:CEST
DTSTART:19700329T020000
RRULE:FREQ=YEARLY;BYMONTH=3;BYDAY=-1SU
END:DAYLIGHT
BEGIN:STANDARD
TZOFFSETFROM:+0200
TZOFFSETTO:+0100
TZNAME:CET
DTSTART:19701025T030000
RRULE:FREQ=YEARLY;BYMONTH=10;BYDAY=-1SU
END:STANDARD
END:VTIMEZONE""".split("\n")


def remove_links(text):
    """Replace Markdown links by their text."""
    return re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)


def escape_text(text):
    """Escape text as required by iCalendar (RFC 5545)."""
    for character in "\\;,":
        text = text.replace(character, "\\" + character)
    return text.replace("\n", "\\n")


def fold_line(line):
    """Split a line in parts of at most 75 bytes, as required by RFC 5545."""
    parts = [""]
    for character in line:
        if len((parts[-1] + character).encode()) > 73:
            parts.append("")
        parts[-1] += character
    return "\r\n ".join(parts)


def read_field(page_text, field_name):
    """Read a '- Name: value' field, that may span multiple lines."""
    match = re.search(
        rf"^- {field_name}: (.*(?:\n  +\S.*)*)", page_text, re.MULTILINE
    )
    if not match:
        return None
    return " ".join(remove_links(match.group(1)).split())


def read_schedule(schedule_text):
    """Read the (date, activity) pairs from the table in the schedule."""
    rows = re.findall(
        r"^[^|\n]*\|\s*(\d{4}-\d{2}-\d{2})\s*\|(.*)$",
        schedule_text,
        re.MULTILINE,
    )
    if not rows:
        sys.exit(f"ERROR: no dates found in {SCHEDULE_FILE}")
    return [
        (datetime.date.fromisoformat(date), activity.strip())
        for date, activity in rows
    ]


def create_event(date, activity, timestamp):
    """Create the lines of one calendar event."""
    day = date.strftime("%Y%m%d")
    is_course = not activity.startswith("Ej kurs")
    is_preliminary = "?" in activity
    title = remove_links(activity).replace("?", "").strip()
    if re.fullmatch(r"\d+\.", title):
        title = f"Lektion {title[:-1]}"
    if is_preliminary:
        title += " (preliminärt)"

    url = SCHEDULE_URL
    start_time, end_time = REGULAR_START_TIME, REGULAR_END_TIME
    location = REGULAR_LOCATION
    link = re.search(r"\((verksamheter/[^)]*)README\.md\)", activity)
    if link:
        url = WEBSITE_URL + link.group(1)
        page_file = DOCS_FOLDER / link.group(1) / "README.md"
        page_text = page_file.read_text(encoding="utf-8")
        times = re.match(
            r"(\d{1,2})[.:](\d{2}) ?[-–] ?(\d{1,2})[.:](\d{2})",
            read_field(page_text, "Tiderna") or "",
        )
        if times:
            hours = [int(number) for number in times.groups()]
            start_time = f"{hours[0]:02}{hours[1]:02}"
            end_time = f"{hours[2]:02}{hours[3]:02}"
        page_location = read_field(page_text, "Var")
        if page_location and "Uppsala Makerspace" not in page_location:
            location = page_location

    lines = [
        "BEGIN:VEVENT",
        f"UID:{day}@loerdagskurser.uppsala-makerspace.github.io",
        f"DTSTAMP:{timestamp}",
        f"SUMMARY:{escape_text('Lördagskurserna: ' + title)}",
        f"DESCRIPTION:{escape_text('Mer information / More information: ' + url)}",
        f"URL:{url}",
    ]
    if is_course:
        lines += [
            f"DTSTART;TZID=Europe/Stockholm:{day}T{start_time}00",
            f"DTEND;TZID=Europe/Stockholm:{day}T{end_time}00",
            f"LOCATION:{escape_text(location)}",
        ]
    else:
        next_day = (date + datetime.timedelta(days=1)).strftime("%Y%m%d")
        lines += [
            f"DTSTART;VALUE=DATE:{day}",
            f"DTEND;VALUE=DATE:{next_day}",
            "TRANSP:TRANSPARENT",
        ]
    lines.append("STATUS:TENTATIVE" if is_preliminary else "STATUS:CONFIRMED")
    lines.append("END:VEVENT")
    return lines


def main():
    """Create the calendar file."""
    schedule = read_schedule(SCHEDULE_FILE.read_text(encoding="utf-8"))
    now = datetime.datetime.now(datetime.timezone.utc)
    timestamp = now.strftime("%Y%m%dT%H%M%SZ")
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Uppsala Makerspace//Lördagskurserna//SV",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        "X-WR-CALNAME:Lördagskurserna",
        "X-WR-TIMEZONE:Europe/Stockholm",
        "REFRESH-INTERVAL;VALUE=DURATION:P1D",
        "X-PUBLISHED-TTL:P1D",
        *TIMEZONE_LINES,
    ]
    for date, activity in schedule:
        lines += create_event(date, activity, timestamp)
    lines.append("END:VCALENDAR")
    text = "".join(fold_line(line) + "\r\n" for line in lines)
    CALENDAR_FILE.write_bytes(text.encode("utf-8"))
    print(f"Created {CALENDAR_FILE} with {len(schedule)} events")


if __name__ == "__main__":
    main()
