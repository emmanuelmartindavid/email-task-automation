"""Strict, trusted local template catalog. Variables are never executable."""
import html
import json
import re
from pathlib import Path

TOKEN = re.compile(r"\{\{([A-Z_]+)\}\}")
FIELDS = {"SUCURSAL", "CODIGO", "FECHA", "TAREA", "PARCHE"}


def render(template, variables, escape=False):
    def replace(match):
        key = match.group(1)
        if key not in variables:
            raise ValueError(f"Unknown or missing template variable: {key}")
        value = variables[key]
        return html.escape(value, quote=True) if escape else value
    result = TOKEN.sub(replace, template)
    if "{{" in result or "}}" in result:
        raise ValueError("Unresolved template token")
    return result


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def load_catalog(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=unique_object)
    if not isinstance(data, dict) or set(data) != {"version", "templates"} or data["version"] != 1:
        raise ValueError("Unsupported template catalog")
    templates = data["templates"]
    if not isinstance(templates, dict) or "default" not in templates:
        raise ValueError("Default template required")
    for name, item in templates.items():
        if not re.fullmatch(r"default|tarea-[a-z0-9-]+", name):
            raise ValueError("Invalid template name")
        if not isinstance(item, dict) or set(item) != {"subject", "html_body"}:
            raise ValueError("Invalid template fields")
        for field, value in item.items():
            if not isinstance(value, str) or not value.strip() or len(value) > 50000:
                raise ValueError("Invalid template content")
            if field == "subject" and any(ord(c) < 32 for c in value):
                raise ValueError("Subject contains control characters")
            render(value, {key: "demo" for key in FIELDS})
    return templates


DEFAULT_CATALOG = Path(__file__).resolve().parent / "demo_templates.json"
