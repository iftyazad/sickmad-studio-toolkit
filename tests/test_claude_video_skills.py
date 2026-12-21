import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest


SKILLS = Path(__file__).resolve().parents[1] / ".claude/skills"
EXPORT = SKILLS / "audit-video-export/scripts/audit_export.py"
LEDGER_ROOT = SKILLS / "resume-video-generation"
LEDGER = LEDGER_ROOT / "scripts/check_ledger.py"


def run_script(script, *args):
    return subprocess.run(
        [sys.executable, "-B", str(script), *map(str, args)],
        capture_output=True, encoding="utf-8", check=False,
    )


class ExportAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
            raise unittest.SkipTest("export integration tests need FFmpeg and FFprobe")
        temp = TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.movie = Path(temp.name) / "test.mp4"
        subprocess.run(
            ["ffmpeg", "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i",
             "color=blue:size=48x80:rate=30000/1001", "-frames:v", "24", "-c:v", "mpeg4", cls.movie],
            check=True,
        )

    def audit(self, frames=24, audio="absent"):
        return run_script(
            EXPORT, self.movie, "--width", 48, "--height", 80, "--fps",
            "30000/1001", "--frames", frames, "--audio", audio,
        )

    def test_real_export_matches_fractional_rate_and_decoded_count(self):
        check = self.audit()
        self.assertEqual(check.returncode, 0, check.stderr)
        observed = json.loads(check.stdout)["observed"]
        self.assertEqual(observed["average_fps"], "30000/1001")
        self.assertEqual(observed["decoded_frames"], 24)
        self.assertEqual(observed["audio_tracks"], 0)

    def test_mismatches_report_both_frame_count_and_absent_audio(self):
        check = self.audit(frames=25, audio="required")
        self.assertEqual(check.returncode, 1, check.stderr)
        self.assertEqual(len(json.loads(check.stdout)["mismatches"]), 2)

    def test_validates_phone_rotation_and_ignores_attached_cover(self):
        spec = importlib.util.spec_from_file_location("audit_export", EXPORT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        probe = {"streams": [
            {"codec_type": "video", "disposition": {"attached_pic": 1}},
            {"codec_type": "video", "width": 80, "height": 48, "avg_frame_rate": "30",
             "nb_read_frames": "24", "side_data_list": [{"rotation": -90}]},
        ]}
        desired = SimpleNamespace(width=48, height=80, fps=30, frames=24, audio="absent")
        self.assertEqual(module.audit(probe, desired)["mismatches"], [])


class GenerationLedgerTests(unittest.TestCase):
    def case(self, data, *extra):
        with TemporaryDirectory() as temporary:
            file = Path(temporary) / "ledger.json"
            file.write_text(json.dumps(data), encoding="utf-8")
            return run_script(LEDGER, file, *extra)

    def test_example_keeps_unknown_outcome_reserved(self):
        check = run_script(LEDGER, LEDGER_ROOT / "examples/project-ledger.json", "--consider", "insert")
        self.assertEqual(check.returncode, 0, check.stderr)
        report = json.loads(check.stdout)
        self.assertEqual(report["remaining_units"], 10)
        self.assertEqual(report["unresolved_job_ids"], ["close"])
        self.assertTrue(report["candidate"]["fits_remaining_budget"])
        self.assertTrue(report["candidate"]["requires_reconciliation"])

    def test_rejects_duplicate_provider_receipt(self):
        repeated = {"quoted_units": 3, "provider_job_id": "demo-1", "state": "submitted"}
        check = self.case({"budget_units": 20, "jobs": [
            {"id": "one", **repeated}, {"id": "two", **repeated},
        ]})
        self.assertEqual(check.returncode, 2)
        self.assertIn("assigned to more than one take", check.stderr)

    def test_actual_overage_counts_and_void_releases_hold(self):
        jobs = [
            {"id": "first", "state": "settled", "quoted_units": 3, "charged_units": 6},
            {"id": "voided", "state": "void", "quoted_units": 3},
            {"id": "next", "state": "draft", "quoted_units": 1},
        ]
        check = self.case({"budget_units": 5, "jobs": jobs}, "--consider", "next")
        self.assertEqual(check.returncode, 0, check.stderr)
        report = json.loads(check.stdout)
        self.assertEqual(report["reserved_units"], 0)
        self.assertEqual(report["remaining_units"], -1)
        self.assertFalse(report["candidate"]["fits_remaining_budget"])

    def test_submitted_job_without_receipt_requires_uncertain_state(self):
        check = self.case({"budget_units": 10, "jobs": [
            {"id": "lost", "state": "submitted", "quoted_units": 3},
        ]})
        self.assertEqual(check.returncode, 2)
        self.assertIn("needs a provider job id", check.stderr)


if __name__ == "__main__":
    unittest.main()
