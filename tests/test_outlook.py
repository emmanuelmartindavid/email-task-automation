import unittest
from mailflow.outlook import save_drafts
from mailflow.planner import plan


class Property:
    def __init__(self):
        self.Value = None


class Properties:
    def __init__(self):
        self.values = {}

    def Find(self, name):
        return self.values.get(name)

    def Add(self, name, kind):
        self.values[name] = Property()
        return self.values[name]


class Item:
    Class = 43

    def __init__(self, folder):
        self.folder = folder
        self.UserProperties = Properties()

    def Save(self):
        self.folder.Items.saved.append(self)


class Items:
    def __init__(self, folder):
        self.folder = folder
        self.saved = []

    def __iter__(self):
        return iter(self.saved)

    def Add(self, kind):
        assert kind == "IPM.Note"
        return Item(self.folder)


class Folder:
    def __init__(self):
        self.Items = Items(self)


class OutlookTests(unittest.TestCase):
    def setUp(self):
        self.folder = Folder()
        self.plan = plan({"0001":"Demo","0002":"Demo two"}, ["0001","0002"], "tarea-conforme", "2026-12-15")

    def test_requires_confirmation(self):
        with self.assertRaises(ValueError):
            save_drafts(self.folder, self.plan)
        self.assertEqual(self.folder.Items.saved, [])

    def test_only_drafts_and_replay(self):
        self.assertEqual(save_drafts(self.folder, self.plan, confirmed=True)["created"], 2)
        self.assertEqual(save_drafts(self.folder, self.plan, confirmed=True)["unchanged"], 2)
        self.assertEqual(len(self.folder.Items.saved), 2)
        self.assertEqual(self.folder.Items.saved[0].To, "branch-0001@example.invalid")

    def test_conflicting_content(self):
        save_drafts(self.folder,self.plan,confirmed=True)
        self.plan["drafts"][0]["subject"] = "Changed"
        self.assertEqual(save_drafts(self.folder,self.plan,confirmed=True)["conflicts"], 1)
        self.assertEqual(len(self.folder.Items.saved), 2)

    def test_validate_all_before_create(self):
        self.plan["drafts"][1]["recipients"] = ["person@example.com"]
        with self.assertRaises(ValueError):
            save_drafts(self.folder,self.plan,confirmed=True)
        self.assertEqual(self.folder.Items.saved, [])

    def test_stop_after_uncertain_save(self):
        class BrokenItem(Item):
            def Save(self):
                super().Save()
                raise RuntimeError("uncertain COM result")
        self.folder.Items.Add = lambda kind: BrokenItem(self.folder)
        result = save_drafts(self.folder,self.plan,confirmed=True)
        self.assertEqual(result["failed"], 1)
        self.assertEqual(len(self.folder.Items.saved), 1)
