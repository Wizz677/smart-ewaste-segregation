"""
models.py
=========
Core data structures for the Smart E-Waste Segregation System.

Contains:
    * EWaste        -> a single e-waste record (the required EWaste class)
    * Inventory     -> a manager that stores EWaste records in a list and
                       supports dynamic insertion, deletion and search.

Design notes
------------
The whole project is built around two small enumerations:

    Category  : Hazardous | Metal | Plastic   (what the item is made of)
    Priority  : High      | Medium| Low        (how urgently it must be processed)

Counting Sort needs a small integer key, so each category is mapped to a
"category code":

    Hazardous = 0
    Metal     = 1
    Plastic   = 2

For the Greedy scheduler and the Merge/Quick sorts we need a single numeric
score. Hazardous waste must ALWAYS be processed before anything else, so we
give it a large bonus that no ordinary priority can overcome:

    priority_score = HAZARD_BONUS (if hazardous) + priority_value

This guarantees that even a "Low" priority hazardous item outranks a "High"
priority metal item.
"""

from __future__ import annotations
from typing import Dict, List, Optional


class EWaste:
    """A single electronic-waste item.

    Attributes
    ----------
    item_id   : int   -> unique identifier
    item_name : str   -> human readable name (e.g. "Lithium Battery")
    category  : str   -> one of CATEGORIES
    priority  : str   -> one of PRIORITIES
    weight    : float -> weight in kilograms
    """

    # ---- allowed values --------------------------------------------------
    CATEGORIES = ("Hazardous", "Metal", "Plastic")
    PRIORITIES = ("High", "Medium", "Low")

    # ---- mappings used by the algorithms ---------------------------------
    CATEGORY_CODE: Dict[str, int] = {"Hazardous": 0, "Metal": 1, "Plastic": 2}
    PRIORITY_VALUE: Dict[str, int] = {"High": 3, "Medium": 2, "Low": 1}

    # A hazardous item always beats a non-hazardous one in the queue.
    HAZARD_BONUS = 10

    def __init__(self, item_id, item_name, category, priority, weight):
        # --- validation (raises ValueError on bad input) -----------------
        self.item_id = self._validate_id(item_id)
        self.item_name = self._validate_name(item_name)
        self.category = self._validate_choice(category, self.CATEGORIES, "category")
        self.priority = self._validate_choice(priority, self.PRIORITIES, "priority")
        self.weight = self._validate_weight(weight)

    # ------------------------------------------------------------------ #
    #  Validation helpers
    # ------------------------------------------------------------------ #
    @staticmethod
    def _validate_id(value) -> int:
        try:
            value = int(value)
        except (TypeError, ValueError):
            raise ValueError("Item ID must be an integer.")
        if value <= 0:
            raise ValueError("Item ID must be a positive integer.")
        return value

    @staticmethod
    def _validate_name(value) -> str:
        name = str(value).strip()
        if not name:
            raise ValueError("Item name cannot be empty.")
        return name

    @staticmethod
    def _validate_choice(value, allowed, field) -> str:
        value = str(value).strip().capitalize()
        # accept exact match against the allowed tuple (case-insensitive)
        for option in allowed:
            if value.lower() == option.lower():
                return option
        raise ValueError(f"Invalid {field} '{value}'. Allowed: {', '.join(allowed)}")

    @staticmethod
    def _validate_weight(value) -> float:
        try:
            weight = float(value)
        except (TypeError, ValueError):
            raise ValueError("Weight must be a number.")
        if weight <= 0:
            raise ValueError("Weight must be greater than 0.")
        return round(weight, 3)

    # ------------------------------------------------------------------ #
    #  Derived (computed) properties used by the algorithms
    # ------------------------------------------------------------------ #
    @property
    def category_code(self) -> int:
        """Integer key for Counting Sort (0..2)."""
        return self.CATEGORY_CODE[self.category]

    @property
    def priority_value(self) -> int:
        """Numeric value of the priority label (High=3 .. Low=1)."""
        return self.PRIORITY_VALUE[self.priority]

    @property
    def priority_score(self) -> int:
        """Combined score used by Merge/Quick sort and the Greedy queue.

        Hazardous items receive HAZARD_BONUS so they always rank first.
        """
        bonus = self.HAZARD_BONUS if self.category == "Hazardous" else 0
        return bonus + self.priority_value

    @property
    def is_hazardous(self) -> bool:
        return self.category == "Hazardous"

    # ------------------------------------------------------------------ #
    #  Serialisation helpers (used for CSV import / export)
    # ------------------------------------------------------------------ #
    def to_dict(self) -> Dict[str, str]:
        return {
            "item_id": self.item_id,
            "item_name": self.item_name,
            "category": self.category,
            "priority": self.priority,
            "weight": self.weight,
        }

    @classmethod
    def from_dict(cls, row: Dict[str, str]) -> "EWaste":
        return cls(
            item_id=row["item_id"],
            item_name=row["item_name"],
            category=row["category"],
            priority=row["priority"],
            weight=row["weight"],
        )

    def as_row(self) -> tuple:
        """Tuple used to populate the Treeview table."""
        return (self.item_id, self.item_name, self.category,
                self.priority, f"{self.weight:.2f}")

    def __repr__(self) -> str:
        return (f"EWaste(id={self.item_id}, name='{self.item_name}', "
                f"category='{self.category}', priority='{self.priority}', "
                f"weight={self.weight})")


class Inventory:
    """Holds all EWaste records and provides CRUD-style operations.

    Records are kept in a plain Python list (as required by the brief),
    which keeps the time-complexity of each algorithm easy to reason about.
    """

    def __init__(self):
        self._items: List[EWaste] = []

    # ---- basic accessors -------------------------------------------------
    @property
    def items(self) -> List[EWaste]:
        return self._items

    def __len__(self) -> int:
        return len(self._items)

    def __iter__(self):
        return iter(self._items)

    def clear(self) -> None:
        self._items.clear()

    # ---- create ----------------------------------------------------------
    def add(self, item: EWaste) -> None:
        """Insert a record, rejecting duplicate IDs."""
        if self.find_by_id(item.item_id) is not None:
            raise ValueError(f"An item with ID {item.item_id} already exists.")
        self._items.append(item)

    def add_many(self, items: List[EWaste]) -> int:
        """Bulk insert, silently skipping duplicate IDs. Returns count added."""
        added = 0
        for it in items:
            if self.find_by_id(it.item_id) is None:
                self._items.append(it)
                added += 1
        return added

    # ---- read ------------------------------------------------------------
    def find_by_id(self, item_id) -> Optional[EWaste]:
        try:
            item_id = int(item_id)
        except (TypeError, ValueError):
            return None
        for item in self._items:
            if item.item_id == item_id:
                return item
        return None

    def next_id(self) -> int:
        """Suggest the next free ID (max existing + 1)."""
        if not self._items:
            return 1
        return max(it.item_id for it in self._items) + 1

    # ---- delete ----------------------------------------------------------
    def delete_by_id(self, item_id) -> bool:
        item = self.find_by_id(item_id)
        if item is None:
            return False
        self._items.remove(item)
        return True

    # ---- statistics for the dashboard -----------------------------------
    def counts_by_category(self) -> Dict[str, int]:
        result = {c: 0 for c in EWaste.CATEGORIES}
        for item in self._items:
            result[item.category] += 1
        return result

    def counts_by_priority(self) -> Dict[str, int]:
        result = {p: 0 for p in EWaste.PRIORITIES}
        for item in self._items:
            result[item.priority] += 1
        return result

    def total_weight(self) -> float:
        return round(sum(it.weight for it in self._items), 3)
