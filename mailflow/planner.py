"""Build deterministic draft plans with synthetic recipients only."""
import argparse
import csv
import datetime
import json
import re
import sqlite3
from pathlib import Path

GROUPED = {"tarea-notificacion", "tarea-9", "tarea-2", "tarea-4"}
INDIVIDUAL = {"tarea-conforme", "tarea-11"}
MIGRATION = ("13", "14", "15", "17", "18", "19", "26", "27", "28")
TASKS = GROUPED | INDIVIDUAL | {"Dia-Migracion"}
from .templates import DEFAULT_CATALOG, load_catalog, render
from .history import record_plan


def load_branches(path):
    branches = {}
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != ["Sucursal", "Codigo"]:
            raise ValueError("Expected Sucursal,Codigo columns")
        for row in reader:
            name, code = row["Sucursal"].strip(), row["Codigo"].strip()
            if not re.fullmatch(r"[0-9]{4}", code) or code in branches:
                raise ValueError("Invalid or duplicate branch code")
            if not name or len(name) > 100 or any(ord(c) < 32 for c in name):
                raise ValueError("Invalid branch name")
            branches[code] = name
    return branches


def plan(branches, codes, task, date, patches=(), catalog=None):
    catalog = load_catalog(DEFAULT_CATALOG) if catalog is None else catalog
    if task not in TASKS:
        raise ValueError("Unsupported task")
    if datetime.date.fromisoformat(date).isoformat() != date:
        raise ValueError("Use YYYY-MM-DD date")
    codes = sorted(codes)
    if not codes or len(codes) != len(set(codes)) or any(c not in branches for c in codes):
        raise ValueError("Select unique known branch codes")
    patches = sorted(patches)
    if len(patches) != len(set(patches)) or any(not re.fullmatch(r"[A-Za-z0-9_-]{1,40}", p) for p in patches):
        raise ValueError("Invalid or duplicate patch identifiers")
    if patches and task != "Dia-Migracion":
        raise ValueError("Patches are only supported on migration day")
    drafts = []

    def draft(name, selected, patch=None):
        labels = ", ".join(f"{branches[c]} ({c})" for c in selected)
        variables = {"SUCURSAL": labels, "CODIGO": ", ".join(selected), "FECHA": date,
                     "TAREA": name, "PARCHE": patch or "No especificado"}
        template = catalog.get(name, catalog["default"])
        subject = render(template["subject"], variables)
        if any(ord(c) < 32 for c in subject):
            raise ValueError("Subject contains control characters")
        body = render(template["html_body"], variables, escape=True)
        drafts.append({"task": name, "branches": selected, "patch": patch,
                       "subject": subject, "html_body": body,
                       "recipients": [f"branch-{c}@example.invalid" for c in selected]})

    if task == "Dia-Migracion":
        for code in codes:
            for number in MIGRATION:
                for patch in (patches if number == "18" and patches else [None]):
                    draft(f"tarea-{number}", [code], patch)
    elif task in INDIVIDUAL:
        for code in codes:
            draft(task, [code])
    else:
        draft(task, codes)
    return {"mode": "preview_only", "date": date, "drafts": drafts}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--branches", default="sucursales.csv")
    parser.add_argument("--branch", action="append", required=True)
    parser.add_argument("--task", choices=sorted(TASKS), required=True)
    parser.add_argument("--date", required=True)
    parser.add_argument("--patch", action="append", default=[])
    parser.add_argument("--catalog", type=Path, default=DEFAULT_CATALOG)
    parser.add_argument("--history", type=Path, help="Explicitly record offline drafts in a local SQLite ledger")
    args = parser.parse_args()
    try:
        result = plan(load_branches(args.branches), args.branch, args.task, args.date, args.patch, load_catalog(args.catalog))
        if args.history:
            result["history"] = record_plan(args.history, result)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (OSError, ValueError, TypeError, KeyError, sqlite3.Error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
