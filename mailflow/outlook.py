"""Explicit, draft-only classic Outlook adapter. Never sends mail."""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

from .history import canonical, draft_identity

IDENTITY = "MailFlowPreviewId"
DIGEST = "MailFlowPreviewDigest"
RECIPIENT = re.compile(r"branch-[0-9]{4}@example\.invalid")


def prepare(plan):
    if plan.get("mode") != "preview_only":
        raise ValueError("Only synthetic preview plans are supported")
    candidates = []
    seen = set()
    for draft in plan["drafts"]:
        recipients = draft["recipients"]
        if not recipients or any(not RECIPIENT.fullmatch(r) for r in recipients):
            raise ValueError("Only synthetic branch recipients are allowed")
        if any(ord(c) < 32 for c in draft["subject"]):
            raise ValueError("Invalid subject")
        key = draft_identity(plan["date"], draft)
        if key in seen:
            raise ValueError("Duplicate logical draft")
        seen.add(key)
        candidates.append((key, hashlib.sha256(canonical(draft).encode()).hexdigest(), draft))
    if not candidates:
        raise ValueError("No drafts selected")
    return candidates


def save_drafts(folder, plan, *, confirmed=False):
    """Save only in the explicitly supplied drafts folder, never deliver."""
    if not confirmed:
        raise ValueError("Explicit draft creation confirmation required")
    candidates = prepare(plan)
    existing = {}
    for item in folder.Items:
        key = item.UserProperties.Find(IDENTITY) if item.Class == 43 else None
        if key is not None:
            digest = item.UserProperties.Find(DIGEST)
            existing.setdefault(key.Value, []).append(digest.Value if digest is not None else None)
    result = {"created": 0, "unchanged": 0, "conflicts": 0, "failed": 0}
    for key, digest, draft in candidates:
        if key in existing:
            result["unchanged" if existing[key] == [digest] else "conflicts"] += 1
            continue
        try:
            item = folder.Items.Add("IPM.Note")
            item.To = ";".join(draft["recipients"])
            item.Subject = draft["subject"]
            item.HTMLBody = draft["html_body"]
            item.UserProperties.Add(IDENTITY, 1).Value = key
            item.UserProperties.Add(DIGEST, 1).Value = digest
            item.Save()
            result["created"] += 1
        except Exception:
            # A COM failure may occur after persistence. Stop rather than
            # continue with uncertain state; inspect drafts before retrying.
            result["failed"] += 1
            break
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("preview", type=Path)
    parser.add_argument("--confirm-create-drafts", action="store_true",
                        help="Explicitly save synthetic items in the default Outlook Drafts folder")
    args = parser.parse_args()
    if not args.confirm_create_drafts:
        parser.error("Explicit confirmation required; no Outlook connection opened")
    if sys.platform != "win32":
        parser.error("Classic Outlook COM requires Windows")
    try:
        plan = json.loads(args.preview.read_text(encoding="utf-8-sig"))
        prepare(plan)
        import win32com.client
        outlook = win32com.client.Dispatch("Outlook.Application")
        folder = outlook.GetNamespace("MAPI").GetDefaultFolder(16)
        result = save_drafts(folder, plan, confirmed=True)
        print(json.dumps(result, indent=2))
        return int(bool(result["failed"] or result["conflicts"]))
    except Exception as exc:
        parser.error(f"Draft creation stopped: {type(exc).__name__}; inspect Outlook before retrying")


if __name__ == "__main__":
    sys.exit(main())
