"""UI-independent preview session with explicit persistence."""
import copy
from pathlib import Path

from .history import record_plan
from .planner import plan


class PreviewSession:
    def __init__(self, branches):
        self.branches = dict(branches)
        self._preview = None

    def invalidate(self):
        self._preview = None

    @property
    def preview(self):
        return copy.deepcopy(self._preview)

    def generate(self, codes, task, date, patches=()):
        self.invalidate()
        self._preview = plan(self.branches, codes, task, date, patches)
        return self.preview

    def record(self, database):
        if self._preview is None:
            raise ValueError("Generate a valid preview first")
        database = Path(database)
        database.parent.mkdir(parents=True, exist_ok=True)
        return record_plan(database, self._preview)
