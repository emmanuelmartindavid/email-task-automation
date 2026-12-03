"""Build deterministic draft plans with synthetic recipients only."""
import argparse
import csv
import datetime
import html
import json
import re
from pathlib import Path

GROUPED = {"tarea-notificacion", "tarea-9", "tarea-2", "tarea-4"}
INDIVIDUAL = {"tarea-conforme", "tarea-11"}
MIGRATION = ("13", "14", "15", "17", "18", "19", "26", "27", "28")
TASKS = GROUPED | INDIVIDUAL | {"Dia-Migracion"}
TOKEN = re.compile(r"\{\{([A-Z_]+)\}\}")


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


def render(template, variables, escape=False):
    def replace(match):
        key = match.group(1)
        if key not in variables:
            raise ValueError(f"Unknown or missing template variable: {key}")
        value = variables[key]
        return html.escape(value) if escape else value
    result = TOKEN.sub(replace, template)
    if "{{" in result or "}}" in result:
        raise ValueError("Unresolved template token")
    return result


def plan(branches, codes, task, date, patches=()):
    if task not in TASKS:
        raise ValueError("Unsupported task")
    if datetime.date.fromisoformat(date).isoformat() != date:
        raise ValueError("Use YYYY-MM-DD date")
    codes = sorted(codes)
    if not codes or len(codes) != len(set(codes)) or any(c not in branches for c in codes):
        raise ValueError("Select unique known branch codes")
    patches = list(patches)
    if len(patches) != len(set(patches)) or any(not re.fullmatch(r"[A-Za-z0-9_-]{1,40}", p) for p in patches):
        raise ValueError("Invalid or duplicate patch identifiers")
    if patches and task != "Dia-Migracion":
        raise ValueError("Patches are only supported on migration day")
    drafts = []

    def draft(name, selected, patch=None):
        labels = ", ".join(f"{branches[c]} ({c})" for c in selected)
        variables = {"SUCURSAL": labels, "CODIGO": ", ".join(selected), "FECHA": date,
                     "TAREA": name, "PARCHE": patch or "No especificado"}
        subject = render("{{TAREA}} | {{SUCURSAL}} | {{FECHA}}", variables)
        body = render("<p>Task: {{TAREA}}</p><p>Branches: {{SUCURSAL}}</p><p>Date: {{FECHA}}</p><p>Patch: {{PARCHE}}</p>", variables, escape=True)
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
    args = parser.parse_args()
    try:
        print(json.dumps(plan(load_branches(args.branches), args.branch, args.task, args.date, args.patch), ensure_ascii=False, indent=2))
    except (OSError, ValueError, TypeError, KeyError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
