from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1]


class CueSheetTests(unittest.TestCase):
    def run_sheet(self, rows, rate="24000/1001", frames=240):
        with TemporaryDirectory() as directory:
            sheet = Path(directory) / "cues.csv"
            sheet.write_text("start_frame,end_frame,text\n" + rows, encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(ROOT / "cue_sheet.py"), str(sheet), "--fps",
                 rate, "--frames", str(frames)], capture_output=True, encoding="utf-8",
            )

    def test_fractional_rate_and_adjacent_cues(self):
        run = self.run_sheet("0,24,প্রথম দৃশ্য\n24,240,End\n")
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn("00:00:00,000 --> 00:00:01,001\nপ্রথম দৃশ্য", run.stdout)
        self.assertIn("00:00:01,001 --> 00:00:10,010\nEnd", run.stdout)

    def test_whole_rate_and_multiple_caption_lines(self):
        run = self.run_sheet('30,60,"First line\nSecond line"\n', rate="30")
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn("00:00:01,000 --> 00:00:02,000\nFirst line\nSecond line", run.stdout)

    def test_invalid_cue_sheets_produce_no_output(self):
        for rows in ("0,4,One\n3,12,Two\n", "4,4,One\n", "4,241,One\n", '0,30,"one\n\ntwo"\n'):
            with self.subTest(rows=rows):
                run = self.run_sheet(rows)
                self.assertEqual(run.returncode, 2)
                self.assertEqual(run.stdout, "")

    def test_invalid_frame_rate(self):
        self.assertEqual(self.run_sheet("0,24,Scene\n", rate="24000/0").returncode, 2)
