import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from mailflow.history import record_plan, inspect_history
from mailflow.planner import plan
from mailflow.templates import load_catalog


class HistoryTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.db = Path(directory.name) / "history.db"
        self.plan = plan({"0001":"Demo"}, ["0001"], "Dia-Migracion", "2026-12-15")

    def test_replay_and_conflict(self):
        self.assertEqual(record_plan(self.db, self.plan)["created"], 9)
        self.assertEqual(record_plan(self.db, self.plan)["unchanged"], 9)
        self.plan["drafts"][0]["subject"] = "Changed"
        self.assertEqual(record_plan(self.db, self.plan)["conflicts"], 1)
        self.assertEqual(len(inspect_history(self.db)), 9)

    def test_concurrent_replay(self):
        with ThreadPoolExecutor(max_workers=4) as pool:
            results = list(pool.map(lambda _: record_plan(self.db,self.plan), range(8)))
        self.assertEqual(sum(r["created"] for r in results), 9)
        self.assertEqual(sum(r["unchanged"] for r in results), 63)

    def test_reject_real_recipient(self):
        self.plan["drafts"][0]["recipients"] = ["person@example.com"]
        with self.assertRaises(ValueError):
            record_plan(self.db,self.plan)
        self.assertFalse(self.db.exists())

    def test_readonly_missing_history(self):
        with self.assertRaises(Exception):
            inspect_history(self.db)
        self.assertFalse(self.db.exists())

    def test_duplicate_json_keys(self):
        path = self.db.with_suffix(".json")
        path.write_text('{"version":1,"version":1,"templates":{}}')
        with self.assertRaises(ValueError):
            load_catalog(path)
