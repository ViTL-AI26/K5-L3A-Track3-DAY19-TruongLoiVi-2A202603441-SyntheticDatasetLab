from __future__ import annotations
import csv, json
from pathlib import Path

def write_json(path, value):
    Path(path).parent.mkdir(parents=True, exist_ok=True); Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")
def write_jsonl(path, rows):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
def write_csv(path, rows):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    rows = list(rows); fields = sorted({k for row in rows for k in row}) if rows else []
    with Path(path).open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields); writer.writeheader(); writer.writerows(rows)
