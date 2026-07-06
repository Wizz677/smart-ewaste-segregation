"""
data_handler.py
===============
CSV persistence for the inventory: import records from a CSV file and
export the current inventory back to disk.

The CSV format is simple and human-editable:

    item_id,item_name,category,priority,weight
    1,Lithium Battery,Hazardous,High,0.25
    ...
"""

from __future__ import annotations
import csv
from typing import List, Tuple

from models import EWaste

FIELDNAMES = ["item_id", "item_name", "category", "priority", "weight"]


def export_to_csv(items: List[EWaste], path: str) -> int:
    """Write *items* to *path* as CSV. Returns the number of rows written."""
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDNAMES)
        writer.writeheader()
        for it in items:
            writer.writerow(it.to_dict())
    return len(items)


def import_from_csv(path: str) -> Tuple[List[EWaste], List[str]]:
    """Read EWaste records from *path*.

    Returns
    -------
    (items, errors)
        items  : successfully parsed EWaste objects
        errors : human-readable messages for rows that failed validation
    """
    items: List[EWaste] = []
    errors: List[str] = []

    with open(path, "r", newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)

        # Guard against a completely wrong file being selected.
        if reader.fieldnames is None or not set(FIELDNAMES).issubset(
                {(f or "").strip() for f in reader.fieldnames}):
            raise ValueError(
                "CSV is missing required columns. Expected header: "
                + ",".join(FIELDNAMES)
            )

        for line_no, row in enumerate(reader, start=2):  # line 1 is the header
            try:
                clean = {k: (row.get(k) or "").strip() for k in FIELDNAMES}
                items.append(EWaste.from_dict(clean))
            except (ValueError, KeyError) as exc:
                errors.append(f"Line {line_no}: {exc}")

    return items, errors
