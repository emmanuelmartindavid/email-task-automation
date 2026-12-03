import tempfile
import unittest
from pathlib import Path
from mailflow.session import PreviewSession


class SessionTests(unittest.TestCase):
    def setUp(self):
        self.session = PreviewSession({"0001":"Demo One"})
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.db = Path(directory.name) / "history.db"

    def test_preview_no_write_and_explicit_record(self):
        self.session.generate(["0001"], "tarea-conforme", "2026-12-15")
        self.assertFalse(self.db.exists())
        self.assertEqual(self.session.record(self.db)["created"], 1)
        self.assertEqual(self.session.record(self.db)["unchanged"], 1)

    def test_failed_generation_clears_previous(self):
        self.session.generate(["0001"], "tarea-conforme", "2026-12-15")
        with self.assertRaises(ValueError):
            self.session.generate([], "tarea-conforme", "2026-12-15")
        with self.assertRaises(ValueError):
            self.session.record(self.db)

    def test_preview_is_defensive_copy(self):
        preview = self.session.generate(["0001"], "tarea-conforme", "2026-12-15")
        preview["drafts"][0]["recipients"] = ["real@example.com"]
        self.assertEqual(self.session.preview["drafts"][0]["recipients"], ["branch-0001@example.invalid"])
