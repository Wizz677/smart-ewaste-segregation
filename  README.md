# ♻ Smart E-Waste Segregation System (Sorting & Classification)

An **Analysis & Design of Algorithms (ADA)** project that classifies and sorts
electronic waste to optimise a recycling workflow and ensure \*\*hazardous waste
is always processed first\*\*.

Built with **Python 3.11+**, a modern **Tkinter + ttkbootstrap** GUI, and
**Matplotlib** charts.

---

## 1. Project Objective

A recycling plant receives e-waste items (mobile phones, batteries, circuit
boards, plastic components, chargers, wires, screens, metal casings). The system:

- Classifies every item by **Waste Category** — _Metal / Plastic / Hazardous_
- Assigns a **Recycling Priority** — _High / Medium / Low_
- Sorts items using four classic algorithms (Counting, Bucket, Merge, Quick)
- Builds a **Greedy processing queue** so hazardous waste is handled first
- Visualises the data and compares algorithm performance

---

## 2. Algorithms Demonstrated

| \\# | Algorithm             | Used for                                                          |
| --- | --------------------- | ----------------------------------------------------------------- |
| 1   | **Counting Sort**     | Sort by category code (Hazardous=0, Metal=1, Plastic=2)           |
| 2   | **Bucket Sort**       | Distribute into Metal / Plastic / Hazardous buckets, then collect |
| 3   | **Merge Sort**        | Sort by recycling priority score (with divide/merge steps)        |
| 4   | **Quick Sort**        | Alternative priority sort (compare timing vs Merge Sort)          |
| 5   | **Greedy Scheduling** | Build the recycling queue, hazardous always first                 |

---

## 3. Installation

### Step 1 — Requirements

- Python **3.11 or newer** (`python --version`)
- `pip` (comes with Python)

### Step 2 — (Optional) create a virtual environment

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate
```

### Step 3 — Install the dependencies

```bash
pip install -r requirements.txt
```

or directly:

```bash
pip install ttkbootstrap matplotlib
```

> **Linux note:** Tkinter ships with Python on Windows/macOS. On some Linux
> distributions you may also need: `sudo apt install python3-tk`

---

## 4. Run the project

From the project folder (or the VS Code integrated terminal):

```bash
python main.py
```

The app opens pre-loaded with a 12-item sample dataset, so every screen has
data immediately.

---

## 5. Project Structure

```
Smart_EWaste_System/
│
├── main.py            # Entry point — creates the themed window
├── models.py          # EWaste class + Inventory manager
├── algorithms.py      # Counting/Bucket/Merge/Quick sort + Greedy + timing
├── gui.py             # Full ttkbootstrap GUI (6 tabs)
├── data_handler.py    # CSV import / export
├── visualization.py   # Matplotlib pie / bar / performance charts
├── sample_data.py     # Sample dataset + random item generator
├── requirements.txt   # pip dependencies
├── README.md          # This file
└── report.md          # Full project report for college submission
```

---

## 6. Features

**Dashboard** — live stat cards (Total, Metal, Plastic, Hazardous) + mini charts.

**Manage Items**

- Add item form (ID, Name, Category dropdown, Priority dropdown, Weight)
- `Add Item` / `Clear` buttons with full input validation
- Data table (Treeview): ID, Name, Category, Priority, Weight
- Search by ID, Delete selected
- Load sample dataset, Add 5 random items
- Import from CSV, Export to CSV

**Sorting** — run any of the four algorithms; shows the sorted result, the
intermediate steps, the algorithm name and the execution time in milliseconds.

**Greedy Queue** — one-click recycling queue; hazardous rows highlighted red.

**Comparison** — runs every algorithm and shows a timing table + bar graph.

**Visualization** — category pie chart and priority bar chart.

Other: object-oriented + modular architecture, error handling/validation,
responsive resizable layout, professional theming.

---

## 7. Sample Screenshots (description)

1. **Dashboard** — four coloured stat cards across the top
   (12 Total / 5 Metal / 3 Plastic / 4 Hazardous), a category **pie chart**
   (Hazardous 33%, Metal 42%, Plastic 25%) and a priority **bar chart**.
2. **Manage Items** — left: the add-item form and data-tool buttons; right: a
   search bar and the inventory table listing all 12 records.
3. **Sorting** — coloured algorithm buttons; the output panel shows the sorted
   list, e.g. _Quick Sort, 12 items, 0.0234 ms_, followed by the partition steps.
4. **Greedy Queue** — a 12-row queue with the four hazardous items (CRT Screen,
   Lithium Battery, Lead-Acid Battery, Capacitor Bank) at the top in red.
5. **Comparison** — a timing table (fastest first) beside a horizontal
   performance bar chart.
6. **Visualization** — full-size category pie and priority bar charts.

---

## 8. CSV format

```csv
item_id,item_name,category,priority,weight
1,Lithium Battery,Hazardous,High,0.25
2,Circuit Board,Metal,High,0.40
```

Category ∈ {Hazardous, Metal, Plastic} · Priority ∈ {High, Medium, Low}

---

## 9. Theme

The default theme is `litera`. To change it, edit one line in `main.py`:

```python
app_window = ttkb.Window(themename="flatly")   # try: cosmo, minty, darkly, superhero
```

---

See **`report.md`** for the full problem statement, system design, algorithm
selection rationale, complexity analysis and viva questions & answers.
