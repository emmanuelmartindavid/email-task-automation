import unittest
from mailflow.planner import plan, render, load_branches


class PlannerTests(unittest.TestCase):
    def setUp(self):
        self.branches = {"0001": "Demo <One>", "0002": "Demo Two"}
        self.codes = ["0002", "0001"]
        self.date = "2026-12-15"

    def test_grouped_and_escaped(self):
        result = plan(self.branches, self.codes, "tarea-notificacion", self.date)
        self.assertEqual(len(result["drafts"]), 1)
        draft = result["drafts"][0]
        self.assertEqual(draft["branches"], ["0001", "0002"])
        self.assertIn("&lt;One&gt;", draft["html_body"])
        self.assertTrue(all(r.endswith("@example.invalid") for r in draft["recipients"]))

    def test_individual(self):
        self.assertEqual(len(plan(self.branches, self.codes, "tarea-conforme", self.date)["drafts"]), 2)

    def test_migration_day_with_patches(self):
        drafts = plan(self.branches, self.codes, "Dia-Migracion", self.date, ["KB1", "KB2"])["drafts"]
        self.assertEqual(len(drafts), 20)
        self.assertEqual(sum(d["task"] == "tarea-18" for d in drafts), 4)

    def test_reject_invalid_inputs(self):
        for codes, task, date, patches in [
            (["0001", "0001"], "tarea-9", self.date, []),
            (["9999"], "tarea-9", self.date, []),
            (self.codes, "../template", self.date, []),
            (self.codes, "tarea-9", "2026-02-30", []),
            (self.codes, "tarea-9", self.date, ["KB1"]),
        ]:
            with self.assertRaises(ValueError):
                plan(self.branches, codes, task, date, patches)

    def test_missing_template_token(self):
        with self.assertRaises(ValueError):
            render("{{MISSING}}", {})

    def test_fixture(self):
        self.assertIn("0001", load_branches("sucursales.csv"))
