# Smart E-Waste Segregation System (Sorting & Classification)

### A Project Report — Analysis & Design of Algorithms (ADA)

---

**Course:** Analysis & Design of Algorithms
**Program:** Master of Computer Applications (MCA)
**Project Type:** Algorithm Implementation & Visualization
**Technology Stack:** Python 3.11+, Tkinter, ttkbootstrap, Matplotlib

> _Name / USN / Section / Guide: \_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_ (fill before submission)_

---

## Table of Contents

1. Problem Statement
2. Objectives
3. System Design
4. Data Structure Design
5. Algorithm Selection & Justification
6. Complexity Analysis
7. Implementation Details
8. Modules Overview
9. Results & Sample Output
10. Conclusion
11. Future Enhancements
12. Viva Questions & Answers

---

## 1. Problem Statement

A recycling plant receives a continuous stream of electronic waste (e-waste)
items — mobile phones, batteries, circuit boards, plastic components, chargers,
wires, screens and metal casings. Processing this waste efficiently requires the
plant to:

1. **Classify** each item by material category — _Metal_, _Plastic_ or
   _Hazardous_.
2. **Prioritise** each item for recycling — _High_, _Medium_ or _Low_.
3. **Sort** the items so that workers/machines receive an organised stream.
4. **Schedule** the work so that **hazardous waste is always processed first**,
   because it poses environmental and safety risks if left unattended.

Doing this manually is slow and error-prone. The goal of this project is to build
a software system that automates classification, sorting and scheduling using
well-known algorithm-design techniques, and presents the results through a clear,
interactive GUI.

---

## 2. Objectives

- Apply **Counting Sort** and **Bucket Sort** to category-based classification.
- Apply **Merge Sort** and **Quick Sort** to priority-based ordering and compare
  their execution times.
- Apply a **Greedy scheduling** strategy to generate a recycling processing
  queue that respects the hazardous-first safety rule.
- Demonstrate the algorithms with intermediate steps, timing and visual charts.
- Provide a professional, modular, object-oriented implementation.

---

## 3. System Design

The system follows a **modular, layered architecture** that separates data,
logic and presentation:

                    ┌────────────────────────────────────┐
                    │            Presentation             │
                    │   gui.py  (Tkinter + ttkbootstrap)  │
                    │   visualization.py (Matplotlib)     │
                    └───────────────┬────────────────────┘
                                    │ calls
                    ┌───────────────▼────────────────────┐
                    │            Logic Layer              │
                    │   algorithms.py  (sorting + greedy) │
                    │   data_handler.py (CSV import/export)│
                    │   sample_data.py  (data generation) │
                    └───────────────┬────────────────────┘
                                    │ operates on
                    ┌───────────────▼────────────────────┐
                    │             Data Layer              │
                    │   models.py  (EWaste, Inventory)    │
                    └─────────────────────────────────────┘

**Design principles applied**

- **Separation of concerns** — each module has one clear responsibility.
- **Single source of truth** — all records live in one `Inventory` object.
- **Pure algorithm functions** — sorting functions never mutate their input and
  return a new list, which keeps complexity analysis clean and makes the code
  easy to test.
- **Reusability** — the visualization and algorithm modules have no GUI
  dependency and can be reused or unit-tested independently.

---

## 4. Data Structure Design

The core entity is the `EWaste` class:

| Field       | Type  | Description                 |
| ----------- | ----- | --------------------------- |
| `item_id`   | int   | Unique identifier           |
| `item_name` | str   | Human-readable name         |
| `category`  | str   | Hazardous / Metal / Plastic |
| `priority`  | str   | High / Medium / Low         |
| `weight`    | float | Weight in kilograms         |

**Derived keys used by the algorithms**

| Mapping                             | Values                                      |
| ----------------------------------- | ------------------------------------------- |
| `category_code` (Counting Sort key) | Hazardous = 0, Metal = 1, Plastic = 2       |
| `priority_value`                    | High = 3, Medium = 2, Low = 1               |
| `priority_score`                    | `priority_value` + (10 if Hazardous else 0) |

The **+10 hazard bonus** is the key design decision: it guarantees that _any_
hazardous item outranks _every_ non-hazardous item (e.g. a Low hazardous item
scores 11, which still beats a High metal item scoring 3). This is what enforces
the hazardous-first rule in the greedy queue.

Records are stored in a Python **list** inside an `Inventory` manager class that
supports dynamic **insertion** (`add`, `add_many`), **deletion** (`delete_by_id`),
**search** (`find_by_id`) and **statistics** (`counts_by_category`,
`counts_by_priority`).

---

## 5. Algorithm Selection & Justification

### 5.1 Counting Sort — _why it is suitable_

The category key has only **three** possible values (a tiny, fixed range _k_).
Counting Sort runs in **O(n + k)** — linear time — by counting occurrences and
placing items directly, with no comparisons. For a small fixed key range this is
strictly faster than any O(n log n) comparison sort, making it the natural choice
for category classification. It is also **stable**, preserving the relative order
of equal-category items.

### 5.2 Bucket Sort — _why it is suitable_

Bucket Sort matches the recycling-plant mental model perfectly: create one
physical **bucket per category**, scatter every item into its bucket, sort the
contents of each bucket by priority, then gather the buckets in order. Because the
items are already grouped by a known finite set of categories, distribution is
**O(n)** and the overall cost is **O(n + k)**. It directly visualises the
"segregation" idea the project is about.

### 5.3 Merge Sort — _why it is used_

When ordering by **recycling priority score**, we need a reliable general-purpose
sort. Merge Sort gives a **guaranteed O(n log n)** worst case and is **stable**,
so two items with the same priority keep their original order. It also produces
clear **divide-and-conquer steps**, which is ideal for an educational ADA project.

### 5.4 Quick Sort — _why it is used_

Quick Sort is offered as an **alternative** priority sort so the two can be
benchmarked. Its average case is **O(n log n)** with very low constant factors and
**in-place** operation (O(log n) extra space), so it is typically the fastest in
practice. Using the **middle element as pivot** avoids the O(n²) worst case on
already-sorted input. Comparing Merge vs Quick teaches the classic
_stability/guarantee vs speed/space_ trade-off.

### 5.5 Greedy Scheduling — _why it is appropriate_

Building the processing queue is an **optimisation/scheduling** problem where the
locally optimal choice ("always process the highest-priority remaining item") also
yields the globally desired order. This is the textbook condition for a \*\*greedy
algorithm\*\*. The greedy choice is realised by sorting on the composite greedy key
`(priority_score, priority_value, weight)` in descending order, giving an
efficient **O(n log n)** schedule that always front-loads hazardous waste.

---

## 6. Complexity Analysis

| Algorithm         | Best       | Average    | Worst      | Time Complexity    | Space Complexity |
| ----------------- | ---------- | ---------- | ---------- | ------------------ | ---------------- |
| **Counting Sort** | O(n+k)     | O(n+k)     | O(n+k)     | **O(n + k)**       | O(n + k)         |
| **Bucket Sort**   | O(n+k)     | O(n+k)     | O(n²)\*    | **O(n + k)**       | O(n + k)         |
| **Merge Sort**    | O(n log n) | O(n log n) | O(n log n) | **O(n log n)**     | O(n)             |
| **Quick Sort**    | O(n log n) | O(n log n) | O(n²)      | **O(n log n) avg** | O(log n)         |
| **Greedy Queue**  | O(n log n) | O(n log n) | O(n log n) | **O(n log n)**     | O(n)             |

\* \*Bucket Sort degrades to O(n²) only if all items fall in one bucket and a
quadratic intra-bucket sort is used. Here buckets are bounded by a fixed number of
categories, so practical behaviour is linear.\*

**Where:** `n` = number of e-waste items, `k` = number of distinct keys
(3 categories for Counting/Bucket sort).

---

## 7. Implementation Details

- **Language:** Python 3.11+ (object-oriented and modular).
- **GUI:** Tkinter themed with **ttkbootstrap** for a modern flat look.
- **Charts:** Matplotlib figures embedded via `FigureCanvasTkAgg`.
- **Timing:** `time.perf_counter()` — the highest-resolution timer available —
  wraps each algorithm to report milliseconds.
- **Validation:** every field is validated in the `EWaste` constructor; invalid
  input raises a `ValueError` that the GUI catches and shows as a friendly dialog.
- **Persistence:** CSV import/export through Python's built-in `csv` module.

---

## 8. Modules Overview

| File               | Responsibility                                              |
| ------------------ | ----------------------------------------------------------- |
| `main.py`          | Creates the themed window and launches the app              |
| `models.py`        | `EWaste` record + `Inventory` manager (CRUD, stats)         |
| `algorithms.py`    | Counting/Bucket/Merge/Quick sort, Greedy, timing, benchmark |
| `gui.py`           | Six-tab GUI controller wiring everything together           |
| `data_handler.py`  | CSV import (with row-level validation) and export           |
| `visualization.py` | Category pie, priority bar, performance bar charts          |
| `sample_data.py`   | Curated 12-item dataset + random item generator             |

---

## 9. Results & Sample Output

**Sample dataset (12 items)** — categories: Hazardous 4, Metal 5, Plastic 3.

**Counting Sort (by category):** Hazardous items first, then Metal, then Plastic.

**Greedy Recycling Queue (hazardous first):** 1. CRT Screen High Hazardous score=13 2. Lithium Battery High Hazardous score=13 3. Lead-Acid Battery Medium Hazardous score=12 4. Capacitor Bank Low Hazardous score=11 5. Aluminium Heatsink High Metal score=3 6. Circuit Board High Metal score=3 7. Metal Casing Medium Metal score=2
...
All four hazardous items appear before any non-hazardous item — even the
_Low_-priority Capacitor Bank — confirming the safety rule.

**Algorithm comparison (illustrative timings on the 12-item dataset):**
Greedy Queue 0.0097 ms (fastest)
Quick Sort 0.0147 ms
Counting Sort 0.0167 ms
Bucket Sort 0.0207 ms
Merge Sort 0.0258 ms
_(Exact numbers vary per machine; the relative ranking is what matters.)_

---

## 10. Conclusion

The Smart E-Waste Segregation System successfully demonstrates four fundamental
sorting algorithms and a greedy scheduling strategy applied to a realistic,
socially relevant problem. The project shows how the \*\*right algorithm depends on
the data\*\*: Counting and Bucket sort exploit the small fixed category range for
linear-time classification, while Merge and Quick sort handle general priority
ordering with O(n log n) guarantees. The greedy scheduler turns the safety
requirement (hazardous-first) into a simple, provably-correct key. The modular,
object-oriented design and interactive GUI make the algorithmic behaviour easy to
observe, benchmark and explain.

---

## 11. Future Enhancements

- Persist data to a database (SQLite) instead of CSV.
- Add real-time conveyor-belt simulation with animation.
- Support more granular sub-categories and weight-based capacity limits.
- Add a knapsack-style optimiser for batch processing under capacity constraints.

---

## 12. Viva Questions & Answers (ADA)

**Q1. Why is Counting Sort used for categories instead of Merge Sort?**
Because the category key has only 3 possible values (a small fixed range _k_).
Counting Sort runs in O(n + k) linear time with no comparisons, which is faster
than Merge Sort's O(n log n) for such a small fixed key range. It is also stable.

**Q2. What is the time and space complexity of Counting Sort?**
Time O(n + k) and space O(n + k), where _n_ is the number of items and _k_ is the
range of keys.

**Q3. Is Counting Sort a comparison sort?**
No. It is a **non-comparison** (distribution) sort — it counts key occurrences and
computes positions directly, so it is not bound by the Ω(n log n) lower bound that
applies to comparison sorts.

**Q4. How does Bucket Sort work in this project?**
Each category gets one bucket. Items are _scattered_ into their category bucket,
each bucket is sorted internally by priority, and the buckets are _gathered_ in
the order Hazardous → Metal → Plastic.

**Q5. When does Bucket Sort perform poorly?**
When data is unevenly distributed and most items fall into a single bucket; the
intra-bucket sort then dominates and it degrades toward O(n²). Here buckets are
bounded by a fixed number of categories, so this does not happen.

**Q6. Why is Merge Sort preferred when a guarantee is needed?**
Merge Sort has a guaranteed O(n log n) worst case and is stable, unlike Quick
Sort which can hit O(n²) in the worst case.

**Q7. What is the space complexity of Merge Sort, and why?**
O(n), because merging requires an auxiliary array to hold the combined result of
the two halves.

**Q8. What is Quick Sort's worst case and how is it avoided here?**
O(n²), which occurs on poor pivot choices (e.g. always smallest/largest). We pick
the **middle element** as pivot, which avoids the worst case on already-sorted
input. Median-of-three or random pivots are other common mitigations.

**Q9. Compare Merge Sort and Quick Sort.**
Both average O(n log n). Merge Sort is stable, guaranteed O(n log n), but needs
O(n) extra space. Quick Sort is usually faster in practice, in-place (O(log n)
stack space), but unstable with an O(n²) worst case. It is the classic
_stability/guarantee vs speed/space_ trade-off.

**Q10. Is Quick Sort stable?**
No. The partitioning step can swap equal elements past each other, so their
relative order is not preserved.

**Q11. What makes the scheduling problem a "greedy" problem?**
The locally optimal choice — always process the highest-priority remaining item —
directly produces the globally desired ordering, which is the defining condition
for a greedy strategy.

**Q12. How does the system guarantee hazardous waste is processed first?**
Each hazardous item receives a fixed bonus of +10 in its `priority_score`. Since
the maximum non-hazardous score is 3 (High), even a Low hazardous item (score 11)
outranks every non-hazardous item, so hazardous items always sort to the front.

**Q13. What is the complexity of the greedy queue, and why?**
O(n log n), because the greedy choice is realised by sorting all items once on the
composite greedy key.

**Q14. What is the difference between a stable and an unstable sort?**
A stable sort preserves the relative order of records with equal keys; an unstable
sort may reorder them. Counting, Bucket and Merge sort here are stable; Quick Sort
is not.

**Q15. Why is `time.perf_counter()` used to measure execution time?**
It is the highest-resolution monotonic timer available in Python and is the
recommended way to benchmark short code intervals, unaffected by system clock
adjustments.

**Q16. What is divide and conquer? Which algorithms here use it?**
A technique that splits a problem into smaller sub-problems, solves them
recursively, and combines the results. **Merge Sort** and **Quick Sort** are
divide-and-conquer algorithms.

**Q17. Why store records in a list rather than a dictionary?**
A list preserves insertion order and makes the cost of each algorithm easy to
reason about (linear scans, explicit sorts). Lookup by ID is O(n) here, which is
acceptable for the project's data size; a dictionary keyed by ID would give O(1)
lookup as a future optimisation.

**Q18. What is the asymptotic lower bound for comparison-based sorting?**
Ω(n log n). Counting and Bucket sort beat this only because they are
non-comparison (distribution) sorts.
