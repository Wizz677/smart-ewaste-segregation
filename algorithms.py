"""
algorithms.py
=============
All the Analysis & Design of Algorithms (ADA) content lives here.

Every function is written to operate on a list of EWaste objects and to
return a NEW sorted list (the input list is never mutated). Where the brief
asks for it, the functions also return a list of human-readable "steps" so
the GUI can show the intermediate working of the algorithm.

Algorithms implemented
-----------------------
    counting_sort   -> sort by category code           O(n + k)
    bucket_sort     -> distribute into category buckets O(n + k)
    merge_sort      -> sort by priority score           O(n log n)
    quick_sort      -> sort by priority score           O(n log n) avg
    greedy_schedule -> build the recycling queue         O(n log n)

A small `timed()` helper measures execution time in milliseconds so the
Algorithm Comparison panel can rank the algorithms.
"""

from __future__ import annotations
import time
from typing import Callable, Dict, List, Tuple

from models import EWaste


# ====================================================================== #
#  Timing helper
# ====================================================================== #
def timed(func: Callable, *args, **kwargs) -> Tuple[object, float]:
    """Run *func* and return (result, elapsed_milliseconds).

    Uses time.perf_counter() which is the highest-resolution timer
    available and is the recommended way to benchmark short code blocks.
    """
    start = time.perf_counter()
    result = func(*args, **kwargs)
    elapsed_ms = (time.perf_counter() - start) * 1000.0
    return result, elapsed_ms


# ====================================================================== #
#  1. COUNTING SORT  -- sort items by category code (Hazardous<Metal<Plastic)
# ====================================================================== #
def counting_sort(items: List[EWaste], collect_steps: bool = False):
    """Stable Counting Sort on the category code (0..2).

    Counting Sort is ideal here because the key range k is tiny and fixed
    (only 3 categories), giving a linear O(n + k) sort that beats any
    comparison sort for this specific job.

    Returns
    -------
    (sorted_items, steps)
    """
    steps: List[str] = []
    k = len(EWaste.CATEGORIES)          # number of distinct keys (3)
    n = len(items)

    # 1) count occurrences of each key
    count = [0] * k
    for it in items:
        count[it.category_code] += 1

    if collect_steps:
        readable = {EWaste.CATEGORY_CODE[c]: c for c in EWaste.CATEGORIES}
        steps.append("Step 1 - Count items per category:")
        for code in range(k):
            steps.append(f"    {readable[code]} (code {code}) : {count[code]}")

    # 2) cumulative counts -> final position boundaries
    cumulative = count[:]
    for i in range(1, k):
        cumulative[i] += cumulative[i - 1]
    if collect_steps:
        steps.append(f"Step 2 - Cumulative counts: {cumulative}")

    # 3) place each item into its sorted slot (iterate backwards for stability)
    output: List[EWaste] = [None] * n          # type: ignore
    for it in reversed(items):
        code = it.category_code
        cumulative[code] -= 1
        output[cumulative[code]] = it

    if collect_steps:
        steps.append("Step 3 - Items placed into sorted output array.")
        steps.append("Sorted order (by category): " +
                     ", ".join(f"{it.item_name}[{it.category}]" for it in output))

    return output, steps


# ====================================================================== #
#  2. BUCKET SORT -- distribute into Metal / Plastic / Hazardous buckets
# ====================================================================== #
def bucket_sort(items: List[EWaste], collect_steps: bool = False):
    """Bucket Sort using one bucket per category.

    Each bucket is then internally ordered by priority_score (highest first)
    using insertion sort, and finally the buckets are concatenated in the
    fixed order Hazardous -> Metal -> Plastic.

    Returns
    -------
    (sorted_items, steps)
    """
    steps: List[str] = []

    # 1) create an empty bucket for every category
    buckets: Dict[str, List[EWaste]] = {c: [] for c in EWaste.CATEGORIES}

    # 2) scatter: drop each item into its category bucket
    for it in items:
        buckets[it.category].append(it)

    if collect_steps:
        steps.append("Step 1 - Distribute items into buckets:")
        for cat in EWaste.CATEGORIES:
            names = ", ".join(b.item_name for b in buckets[cat]) or "(empty)"
            steps.append(f"    {cat} bucket: {names}")

    # 3) sort inside each bucket by priority_score (desc) using insertion sort
    for cat in EWaste.CATEGORIES:
        _insertion_sort_desc(buckets[cat], key=lambda x: x.priority_score)

    if collect_steps:
        steps.append("Step 2 - Sort each bucket by priority (High -> Low):")
        for cat in EWaste.CATEGORIES:
            names = ", ".join(f"{b.item_name}({b.priority})"
                              for b in buckets[cat]) or "(empty)"
            steps.append(f"    {cat} bucket: {names}")

    # 4) gather: concatenate buckets in priority category order
    output: List[EWaste] = []
    for cat in EWaste.CATEGORIES:
        output.extend(buckets[cat])

    if collect_steps:
        steps.append("Step 3 - Collect buckets in order Hazardous -> Metal -> Plastic.")

    return output, steps


def _insertion_sort_desc(arr: List[EWaste], key) -> None:
    """In-place insertion sort, descending by *key*. Used inside buckets."""
    for i in range(1, len(arr)):
        current = arr[i]
        j = i - 1
        while j >= 0 and key(arr[j]) < key(current):
            arr[j + 1] = arr[j]
            j -= 1
        arr[j + 1] = current


# ====================================================================== #
#  3. MERGE SORT -- sort by priority_score (descending => highest first)
# ====================================================================== #
def merge_sort(items: List[EWaste], collect_steps: bool = False):
    """Top-down Merge Sort ordered by priority_score (descending).

    Merge Sort is a stable, guaranteed O(n log n) divide-and-conquer sort,
    which makes it a safe default for ordering the recycling priority.

    Returns
    -------
    (sorted_items, steps)
    """
    steps: List[str] = []

    def _merge_sort(sub: List[EWaste], depth: int) -> List[EWaste]:
        if len(sub) <= 1:
            return sub
        mid = len(sub) // 2
        if collect_steps:
            steps.append(f"{'  ' * depth}Divide: "
                         f"{[x.item_name for x in sub]}")
        left = _merge_sort(sub[:mid], depth + 1)
        right = _merge_sort(sub[mid:], depth + 1)
        merged = _merge(left, right)
        if collect_steps:
            steps.append(f"{'  ' * depth}Merge -> "
                         f"{[x.item_name for x in merged]}")
        return merged

    def _merge(left: List[EWaste], right: List[EWaste]) -> List[EWaste]:
        result: List[EWaste] = []
        i = j = 0
        # descending: take the larger priority_score first
        while i < len(left) and j < len(right):
            if left[i].priority_score >= right[j].priority_score:
                result.append(left[i]); i += 1
            else:
                result.append(right[j]); j += 1
        result.extend(left[i:])
        result.extend(right[j:])
        return result

    output = _merge_sort(list(items), 0)
    return output, steps


# ====================================================================== #
#  4. QUICK SORT -- alternative sort by priority_score (descending)
# ====================================================================== #
def quick_sort(items: List[EWaste], collect_steps: bool = False):
    """Quick Sort ordered by priority_score (descending).

    Uses the middle element as pivot to avoid worst-case behaviour on
    already-sorted input. Average time is O(n log n); the user can pick
    Quick Sort vs Merge Sort in the GUI and compare timings.

    Returns
    -------
    (sorted_items, steps)
    """
    steps: List[str] = []
    work = list(items)

    def _quick(lo: int, hi: int, depth: int) -> None:
        if lo >= hi:
            return
        pivot = work[(lo + hi) // 2].priority_score
        i, j = lo, hi
        if collect_steps:
            steps.append(f"{'  ' * depth}Partition [{lo}..{hi}] "
                         f"pivot score={pivot}")
        while i <= j:
            while work[i].priority_score > pivot:
                i += 1
            while work[j].priority_score < pivot:
                j -= 1
            if i <= j:
                work[i], work[j] = work[j], work[i]
                i += 1
                j -= 1
        _quick(lo, j, depth + 1)
        _quick(i, hi, depth + 1)

    _quick(0, len(work) - 1, 0)
    return work, steps


# ====================================================================== #
#  5. GREEDY SCHEDULER -- build the recycling processing queue
# ====================================================================== #
def greedy_schedule(items: List[EWaste], collect_steps: bool = False):
    """Greedy strategy: always pick the highest-priority item next.

    The greedy choice is "process the item with the largest priority_score
    that remains". Because hazardous items carry HAZARD_BONUS, every
    hazardous item is scheduled before any non-hazardous one, satisfying the
    safety rule. Ties are broken by priority value, then by weight.

    Implemented by sorting on the greedy key, which is the standard and
    most efficient realisation of this greedy choice -> O(n log n).

    Returns
    -------
    (queue, steps)
    """
    steps: List[str] = []

    # The greedy key: hazardous-first, then priority, then heavier first.
    def greedy_key(it: EWaste):
        return (it.priority_score, it.priority_value, it.weight)

    queue = sorted(items, key=greedy_key, reverse=True)

    if collect_steps:
        steps.append("Greedy choice = repeatedly take the item with the "
                     "highest priority score (hazardous always wins).")
        for pos, it in enumerate(queue, start=1):
            tag = "HAZARDOUS" if it.is_hazardous else it.category
            steps.append(f"{pos:>2}. {it.item_name} "
                         f"({it.priority}, {tag}, score={it.priority_score})")

    return queue, steps


# ====================================================================== #
#  Convenience: run every algorithm once and collect timings
# ====================================================================== #
def benchmark_all(items: List[EWaste]) -> Dict[str, float]:
    """Run each algorithm once and return {name: milliseconds}.

    Used by the Algorithm Comparison panel and the performance bar chart.
    """
    results: Dict[str, float] = {}

    _, t = timed(counting_sort, items)
    results["Counting Sort"] = t
    _, t = timed(bucket_sort, items)
    results["Bucket Sort"] = t
    _, t = timed(merge_sort, items)
    results["Merge Sort"] = t
    _, t = timed(quick_sort, items)
    results["Quick Sort"] = t
    _, t = timed(greedy_schedule, items)
    results["Greedy Queue"] = t

    return results
