"""
sample_data.py
==============
Generates realistic e-waste records so the system can be demonstrated
without manually typing dozens of rows.

Two public helpers:
    default_dataset()        -> a fixed, curated list (good for screenshots)
    random_items(n, start)   -> n randomly generated EWaste objects
"""

from __future__ import annotations
import random
from typing import List

from models import EWaste

# Realistic item names grouped by the category they usually belong to.
# (These mirror the eight item types from the project brief.)
_ITEM_POOL = {
    "Hazardous": [
        "Lithium Battery", "Lead-Acid Battery", "CRT Screen",
        "Mercury Switch", "Capacitor Bank", "Nickel-Cadmium Cell",
    ],
    "Metal": [
        "Metal Casing", "Copper Wire", "Aluminium Heatsink",
        "Steel Bracket", "Circuit Board", "Connector Pins",
    ],
    "Plastic": [
        "Plastic Cover", "Charger Body", "Keyboard Shell",
        "Cable Insulation", "Mouse Casing", "Plastic Component",
    ],
}

_PRIORITIES = list(EWaste.PRIORITIES)


def default_dataset() -> List[EWaste]:
    """A hand-picked dataset that exercises every category and priority.

    Returns 12 items with deterministic IDs (1..12) so demos and the
    documentation screenshots stay consistent.
    """
    rows = [
        (1,  "Lithium Battery",   "Hazardous", "High",   0.25),
        (2,  "Circuit Board",     "Metal",     "High",   0.40),
        (3,  "Mobile Phone",      "Metal",     "Medium", 0.18),
        (4,  "Plastic Cover",     "Plastic",   "Low",    0.12),
        (5,  "Lead-Acid Battery", "Hazardous", "Medium", 1.20),
        (6,  "Copper Wire",       "Metal",     "Low",    0.30),
        (7,  "CRT Screen",        "Hazardous", "High",   3.50),
        (8,  "Charger Body",      "Plastic",   "Medium", 0.09),
        (9,  "Metal Casing",      "Metal",     "Medium", 0.85),
        (10, "Keyboard Shell",    "Plastic",   "Low",    0.45),
        (11, "Capacitor Bank",    "Hazardous", "Low",    0.22),
        (12, "Aluminium Heatsink","Metal",     "High",   0.60),
    ]
    return [EWaste(*r) for r in rows]


def random_items(n: int = 5, start_id: int = 1) -> List[EWaste]:
    """Create *n* random EWaste records starting from *start_id*.

    Categories and priorities are chosen at random; weights are realistic
    floats between 0.05 kg and 4.0 kg.
    """
    items: List[EWaste] = []
    for offset in range(n):
        category = random.choice(EWaste.CATEGORIES)
        name = random.choice(_ITEM_POOL[category])
        priority = random.choice(_PRIORITIES)
        weight = round(random.uniform(0.05, 4.0), 2)
        items.append(EWaste(start_id + offset, name, category, priority, weight))
    return items
