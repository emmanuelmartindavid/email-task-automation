"""Reproducible synthetic scale benchmark without a mailbox."""
import argparse
import json
import tempfile
import time
from pathlib import Path

from .planner import plan
from .history import record_plan, inspect_history


def exercise(branch_count=500):
    if not 1 <= branch_count <= 9999:
        raise ValueError("Choose 1 to 9999 synthetic branches")
    branches = {f"{i:04d}": f"Demo branch {i:04d}" for i in range(1, branch_count + 1)}
    codes = list(branches)
    start = time.perf_counter()
    preview = plan(branches, codes, "Dia-Migracion", "2026-12-15", ["KB-DEMO-1", "KB-DEMO-2"])
    planned = time.perf_counter()
    expected = branch_count * 10
    assert len(preview["drafts"]) == expected
    with tempfile.TemporaryDirectory() as directory:
        db = Path(directory) / "history.db"
        first = record_plan(db, preview)
        recorded = time.perf_counter()
        replay = record_plan(db, plan(branches, reversed(codes), "Dia-Migracion", "2026-12-15", ["KB-DEMO-2", "KB-DEMO-1"]))
        replayed = time.perf_counter()
        assert first == {"created": expected, "unchanged": 0, "conflicts": 0}
        assert replay == {"created": 0, "unchanged": expected, "conflicts": 0}
        preview["drafts"][0]["subject"] += " (changed demo)"
        conflict = record_plan(db, preview)
        assert conflict == {"created": 0, "unchanged": expected - 1, "conflicts": 1}
        assert len(inspect_history(db)) == expected
    return {"mode": "preview_only", "synthetic_branches": branch_count,
            "unique_drafts": expected, "first": first, "replay": replay, "conflict": conflict,
            "timing_seconds": {"planning": round(planned-start, 4),
                               "recording": round(recorded-planned, 4),
                               "replanning_and_replay": round(replayed-recorded, 4)}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--branches", type=int, default=500)
    parser.add_argument("--output", type=Path, default=Path("artifacts/scale.json"))
    args = parser.parse_args()
    result = exercise(args.branches)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(result, indent=2)
    args.output.write_text(payload + "\n", encoding="utf-8")
    print(payload)


if __name__ == "__main__":
    main()
