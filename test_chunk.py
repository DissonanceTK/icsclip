from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).with_name("icsclip.py")


class ChunkSizeTests(unittest.TestCase):
    def test_invalid_size_stops_before_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "in.ics"
            source.write_text("BEGIN:VCALENDAR\nVERSION:2.0\nEND:VCALENDAR\n",
                              encoding="utf-8")
            for value in ("0", "-1"):
                with self.subTest(value=value):
                    result = subprocess.run(
                        [sys.executable, str(SCRIPT), str(source), "--timezone", "UTC",
                         "--cancel-chunk", value], capture_output=True, text=True,
                    )
                    self.assertEqual(result.returncode, 2)
                    self.assertIn("--cancel-chunk", result.stderr)
                    self.assertNotIn("Traceback", result.stderr)
                    self.assertFalse((Path(tmp) / "updated_in.ics").exists())
