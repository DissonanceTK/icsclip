from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from icalendar import Calendar


SCRIPT = Path(__file__).with_name("icsclip.py")


class MovedOccurrenceTests(unittest.TestCase):
    def test_busy_titles_do_not_collapse_unrelated_meetings(self):
        for title, moved in (("Practice", False), ("Planning", True)):
            with self.subTest(title=title), tempfile.TemporaryDirectory() as tmp:
                source = Path(tmp) / "in.ics"
                source.write_text(
                    "BEGIN:VCALENDAR\nVERSION:2.0\n"
                    "BEGIN:VEVENT\nUID:series\nSUMMARY:Planning\n"
                    "DTSTART:20260110T090000Z\nRRULE:FREQ=MONTHLY;COUNT=4\nEND:VEVENT\n"
                    f"BEGIN:VEVENT\nUID:single\nSUMMARY:{title}\n"
                    "DTSTART:20260211T090000Z\nEND:VEVENT\nEND:VCALENDAR\n",
                    encoding="utf-8",
                )
                subprocess.run([sys.executable, str(SCRIPT), str(source), "--title", "busy",
                                "--since", "2026-01-01", "--timezone", "UTC"], check=True)
                calendar = Calendar.from_ical((Path(tmp) / "updated_in.ics").read_bytes())
                series, single = calendar.walk("VEVENT")
                self.assertEqual("EXDATE" in series, moved)
                self.assertEqual([str(e["SUMMARY"]) for e in (series, single)], ["Busy", "Busy"])
