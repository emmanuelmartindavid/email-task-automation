"""Transactional preview ledger; never creates or sends Outlook items."""
import hashlib
import json
import sqlite3
from contextlib import closing


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def draft_identity(date, draft):
    # Same intended task/branch/patch/date remains one logical draft.
    return hashlib.sha256(canonical([date, draft["task"], draft["branches"], draft["patch"]]).encode()).hexdigest()


def record_plan(database, plan):
    if plan.get("mode") != "preview_only":
        raise ValueError("Only offline preview plans are accepted")
    drafts = plan["drafts"]
    candidates = []
    seen = set()
    for draft in drafts:
        if not draft["recipients"] or any(not r.endswith("@example.invalid") for r in draft["recipients"]):
            raise ValueError("Only synthetic recipients are supported")
        key = draft_identity(plan["date"], draft)
        if key in seen:
            raise ValueError("Duplicate logical draft within plan")
        seen.add(key)
        payload = canonical(draft)
        candidates.append((key, hashlib.sha256(payload.encode()).hexdigest(), payload))
    with closing(sqlite3.connect(database, timeout=10)) as db, db:
        db.execute("""CREATE TABLE IF NOT EXISTS drafts (
            id TEXT PRIMARY KEY, digest TEXT NOT NULL, payload TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )""")
        db.execute("BEGIN IMMEDIATE")
        outcomes = {"created": 0, "unchanged": 0, "conflicts": 0}
        for key, digest, payload in candidates:
            previous = db.execute("SELECT digest FROM drafts WHERE id=?", (key,)).fetchone()
            if previous is None:
                db.execute("INSERT INTO drafts(id,digest,payload) VALUES (?,?,?)", (key,digest,payload))
                outcomes["created"] += 1
            elif previous[0] == digest:
                outcomes["unchanged"] += 1
            else:
                outcomes["conflicts"] += 1
        return outcomes


def inspect_history(database):
    from pathlib import Path
    with closing(sqlite3.connect(Path(database).resolve().as_uri() + "?mode=ro", uri=True)) as db:
        return [{"id": row[0], "created_at": row[1], "draft": json.loads(row[2])}
                for row in db.execute("SELECT id,created_at,payload FROM drafts ORDER BY created_at,id")]
