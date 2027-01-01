#!/usr/bin/env python3
"""Read-only structural production gate. Evidence claims still need human review."""
import argparse
import hashlib
import json
from pathlib import Path

GATES = ("specification", "regression", "quality", "handoff")

def inspect(root, record):
    errors = []
    root = Path(root).resolve()
    def present(value):
        return isinstance(value, str) and bool(value.strip())
    for key in ("objective", "approved_spec", "revision", "producer", "reviewer", "next_action"):
        if not present(record.get(key)):
            errors.append("missing: " + key)
    if str(record.get("producer", "")).strip().casefold() == str(record.get("reviewer", "")).strip().casefold():
        errors.append("reviewer must differ from producer")
    gates = record.get("gates", {})
    for name in GATES:
        gate = gates.get(name, {})
        if gate.get("status") != "PASS" or not present(gate.get("evidence")):
            errors.append("unverified gate: " + name)
    for task in record.get("tasks", []):
        if task.get("status") != "completed" or not present(task.get("evidence")):
            errors.append("unfinished task: " + str(task.get("id")))
    if not record.get("tasks"):
        errors.append("no completion tasks")
    for incident in record.get("incidents", []):
        if not present(incident.get("regression_evidence")) or incident.get("status") != "PASS":
            errors.append("unverified incident: " + str(incident.get("id")))
    if record.get("instruction_conflicts") != []:
        errors.append("instruction conflicts unresolved or not checked")
    if not record.get("protected_assets"):
        errors.append("no protected asset baseline")
    seen = set()
    for asset in record.get("protected_assets", []):
        name = asset.get("path", "")
        if not present(name):
            errors.append("missing asset path")
            continue
        path = (root / name).resolve()
        if not path.is_relative_to(root) or Path(name).is_absolute() or path in seen:
            errors.append("invalid or duplicate asset: " + name)
            continue
        seen.add(path)
        if not present(asset.get("approval")):
            errors.append("missing approval reference: " + name)
        if not path.is_file():
            errors.append("missing asset: " + name)
            continue
        with path.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        if digest != asset.get("sha256"):
            errors.append("asset changed: " + name)
    return errors

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    try:
        errors = inspect(args.root, json.loads(args.record.read_text(encoding="utf-8")))
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        errors = ["invalid record: " + str(exc)]
    print(json.dumps({"status": "BLOCKED" if errors else "STRUCTURAL PASS",
                      "errors": errors, "publication_authorized": False}, ensure_ascii=False))
    return int(bool(errors))

if __name__ == "__main__":
    raise SystemExit(main())
