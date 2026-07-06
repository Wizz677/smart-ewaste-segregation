"""
gui.py
======
The full graphical interface for the Smart E-Waste Segregation System,
built with Tkinter + ttkbootstrap for a modern, themed look.

Layout (a tabbed Notebook):
    Dashboard      : live stat cards + mini charts
    Manage Items   : add form, data table, search / delete / CSV / sample
    Sorting        : Counting / Bucket / Merge / Quick sort with timings
    Greedy Queue   : the recycling processing queue
    Comparison     : algorithm timing table + performance graph
    Visualization  : category pie + priority bar charts

The class `EWasteApp` wires the GUI to the data model (Inventory),
the algorithms module and the visualization module.
"""

from __future__ import annotations
from typing import Dict, Optional

import tkinter as tk
from tkinter import messagebox, filedialog

import ttkbootstrap as ttkb
from ttkbootstrap.constants import *

# Embed Matplotlib figures inside Tkinter.
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from models import EWaste, Inventory
import algorithms as alg
import visualization as viz
import data_handler as dh
import sample_data as sd


class EWasteApp:
    """Top-level application controller."""

    def __init__(self, root: ttkb.Window):
        self.root = root
        self.root.title("Smart E-Waste Segregation System")
        self.root.geometry("1180x760")
        self.root.minsize(1000, 660)

        # --- shared state -------------------------------------------------
        self.inventory = Inventory()
        self.last_timings: Dict[str, float] = {}
        self._canvases = {}   # keep references so charts are not garbage-collected

        # --- build the interface -----------------------------------------
        self._build_header()
        self.notebook = ttkb.Notebook(self.root, bootstyle="primary")
        self.notebook.pack(fill=BOTH, expand=YES, padx=12, pady=(0, 12))

        self._build_dashboard_tab()
        self._build_manage_tab()
        self._build_sorting_tab()
        self._build_queue_tab()
        self._build_comparison_tab()
        self._build_visualization_tab()

        # --- preload a sample dataset so the app is never empty ----------
        self.inventory.add_many(sd.default_dataset())
        self.refresh_all()

    # ================================================================== #
    #  Header
    # ================================================================== #
    def _build_header(self):
        header = ttkb.Frame(self.root, padding=(16, 12))
        header.pack(fill=X)
        ttkb.Label(
            header, text="♻  Smart E-Waste Segregation System",
            font=("Segoe UI", 20, "bold"), bootstyle="inverse-primary",
        ).pack(side=LEFT, ipadx=10, ipady=6)
        ttkb.Label(
            header,
            text="Sorting & Classification  |  Analysis & Design of Algorithms",
            font=("Segoe UI", 10), bootstyle="secondary",
        ).pack(side=LEFT, padx=14)

    # ================================================================== #
    #  Tab 1 : Dashboard
    # ================================================================== #
    def _build_dashboard_tab(self):
        tab = ttkb.Frame(self.notebook, padding=16)
        self.notebook.add(tab, text="  Dashboard  ")

        # ---- stat cards row ---------------------------------------------
        cards = ttkb.Frame(tab)
        cards.pack(fill=X)
        for i in range(4):
            cards.columnconfigure(i, weight=1, uniform="cards")

        self.card_total = self._make_stat_card(cards, 0, "Total Items", "primary")
        self.card_metal = self._make_stat_card(cards, 1, "Metal", "info")
        self.card_plastic = self._make_stat_card(cards, 2, "Plastic", "success")
        self.card_hazard = self._make_stat_card(cards, 3, "Hazardous", "danger")

        # ---- mini charts row --------------------------------------------
        charts = ttkb.Frame(tab)
        charts.pack(fill=BOTH, expand=YES, pady=(18, 0))
        charts.columnconfigure(0, weight=1)
        charts.columnconfigure(1, weight=1)
        charts.rowconfigure(0, weight=1)

        self.dash_pie_holder = ttkb.Labelframe(
            charts, text="Category Distribution", padding=8, bootstyle="primary")
        self.dash_pie_holder.grid(row=0, column=0, sticky=NSEW, padx=(0, 8))

        self.dash_bar_holder = ttkb.Labelframe(
            charts, text="Priority Distribution", padding=8, bootstyle="primary")
        self.dash_bar_holder.grid(row=0, column=1, sticky=NSEW, padx=(8, 0))

    def _make_stat_card(self, parent, col, title, style):
        """Create a coloured stat card; returns the value Label to update."""
        card = ttkb.Frame(parent, padding=18, bootstyle=style)
        card.grid(row=0, column=col, sticky=NSEW, padx=6)
        value = ttkb.Label(card, text="0", font=("Segoe UI", 28, "bold"),
                           bootstyle=f"inverse-{style}")
        value.pack()
        ttkb.Label(card, text=title, font=("Segoe UI", 11),
                   bootstyle=f"inverse-{style}").pack()
        return value

    # ================================================================== #
    #  Tab 2 : Manage Items (add form + table + tools)
    # ================================================================== #
    def _build_manage_tab(self):
        tab = ttkb.Frame(self.notebook, padding=16)
        self.notebook.add(tab, text="  Manage Items  ")

        tab.columnconfigure(0, weight=0)   # form column (fixed)
        tab.columnconfigure(1, weight=1)   # table column (stretch)
        tab.rowconfigure(0, weight=1)

        # ---- LEFT: add-item form ----------------------------------------
        form = ttkb.Labelframe(tab, text="Add E-Waste Item", padding=16,
                               bootstyle="primary")
        form.grid(row=0, column=0, sticky=NSEW, padx=(0, 12))

        ttkb.Label(form, text="Item ID").grid(row=0, column=0, sticky=W, pady=4)
        self.var_id = tk.StringVar()
        ttkb.Entry(form, textvariable=self.var_id, width=22).grid(
            row=0, column=1, pady=4)

        ttkb.Label(form, text="Item Name").grid(row=1, column=0, sticky=W, pady=4)
        self.var_name = tk.StringVar()
        ttkb.Entry(form, textvariable=self.var_name, width=22).grid(
            row=1, column=1, pady=4)

        ttkb.Label(form, text="Category").grid(row=2, column=0, sticky=W, pady=4)
        self.var_category = tk.StringVar(value=EWaste.CATEGORIES[0])
        ttkb.Combobox(form, textvariable=self.var_category,
                      values=list(EWaste.CATEGORIES), state="readonly",
                      width=20).grid(row=2, column=1, pady=4)

        ttkb.Label(form, text="Priority").grid(row=3, column=0, sticky=W, pady=4)
        self.var_priority = tk.StringVar(value=EWaste.PRIORITIES[0])
        ttkb.Combobox(form, textvariable=self.var_priority,
                      values=list(EWaste.PRIORITIES), state="readonly",
                      width=20).grid(row=3, column=1, pady=4)

        ttkb.Label(form, text="Weight (kg)").grid(row=4, column=0, sticky=W, pady=4)
        self.var_weight = tk.StringVar()
        ttkb.Entry(form, textvariable=self.var_weight, width=22).grid(
            row=4, column=1, pady=4)

        btns = ttkb.Frame(form)
        btns.grid(row=5, column=0, columnspan=2, pady=(14, 4))
        ttkb.Button(btns, text="Add Item", bootstyle="success",
                    command=self.add_item, width=12).pack(side=LEFT, padx=4)
        ttkb.Button(btns, text="Clear", bootstyle="secondary-outline",
                    command=self.clear_form, width=12).pack(side=LEFT, padx=4)

        ttkb.Separator(form).grid(row=6, column=0, columnspan=2,
                                  sticky=EW, pady=12)

        # ---- data tools (sample / random / CSV) -------------------------
        ttkb.Label(form, text="Data Tools", font=("Segoe UI", 10, "bold")
                   ).grid(row=7, column=0, columnspan=2, sticky=W)
        ttkb.Button(form, text="Load Sample Dataset", bootstyle="info-outline",
                    command=self.load_sample).grid(
            row=8, column=0, columnspan=2, sticky=EW, pady=3)
        ttkb.Button(form, text="Add 5 Random Items", bootstyle="info-outline",
                    command=self.add_random).grid(
            row=9, column=0, columnspan=2, sticky=EW, pady=3)
        ttkb.Button(form, text="Import from CSV", bootstyle="warning-outline",
                    command=self.import_csv).grid(
            row=10, column=0, columnspan=2, sticky=EW, pady=3)
        ttkb.Button(form, text="Export to CSV", bootstyle="warning-outline",
                    command=self.export_csv).grid(
            row=11, column=0, columnspan=2, sticky=EW, pady=3)

        # ---- RIGHT: search bar + table + delete -------------------------
        right = ttkb.Frame(tab)
        right.grid(row=0, column=1, sticky=NSEW)
        right.rowconfigure(1, weight=1)
        right.columnconfigure(0, weight=1)

        search_bar = ttkb.Frame(right)
        search_bar.grid(row=0, column=0, sticky=EW, pady=(0, 8))
        ttkb.Label(search_bar, text="Search by ID:").pack(side=LEFT)
        self.var_search = tk.StringVar()
        ttkb.Entry(search_bar, textvariable=self.var_search, width=14).pack(
            side=LEFT, padx=6)
        ttkb.Button(search_bar, text="Search", bootstyle="primary",
                    command=self.search_item).pack(side=LEFT)
        ttkb.Button(search_bar, text="Show All", bootstyle="secondary-outline",
                    command=self.refresh_table).pack(side=LEFT, padx=6)
        ttkb.Button(search_bar, text="Delete Selected", bootstyle="danger",
                    command=self.delete_selected).pack(side=RIGHT)

        # data table (Treeview)
        table_frame = ttkb.Labelframe(right, text="Inventory Records",
                                      padding=6, bootstyle="primary")
        table_frame.grid(row=1, column=0, sticky=NSEW)
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        columns = ("ID", "Name", "Category", "Priority", "Weight")
        self.tree = ttkb.Treeview(table_frame, columns=columns,
                                  show="headings", bootstyle="primary")
        widths = (60, 200, 110, 90, 90)
        for col, w in zip(columns, widths):
            self.tree.heading(col, text=col)
            anchor = W if col == "Name" else CENTER
            self.tree.column(col, width=w, anchor=anchor)
        self.tree.grid(row=0, column=0, sticky=NSEW)

        yscroll = ttkb.Scrollbar(table_frame, orient=VERTICAL,
                                 command=self.tree.yview, bootstyle="round")
        yscroll.grid(row=0, column=1, sticky=NS)
        self.tree.configure(yscrollcommand=yscroll.set)

    # ================================================================== #
    #  Tab 3 : Sorting
    # ================================================================== #
    def _build_sorting_tab(self):
        tab = ttkb.Frame(self.notebook, padding=16)
        self.notebook.add(tab, text="  Sorting  ")
        tab.rowconfigure(1, weight=1)
        tab.columnconfigure(0, weight=1)

        bar = ttkb.Frame(tab)
        bar.grid(row=0, column=0, sticky=EW, pady=(0, 10))
        ttkb.Label(bar, text="Choose an algorithm:",
                   font=("Segoe UI", 11, "bold")).pack(side=LEFT, padx=(0, 12))
        ttkb.Button(bar, text="Counting Sort", bootstyle="danger",
                    command=lambda: self.run_sort("Counting Sort")
                    ).pack(side=LEFT, padx=4)
        ttkb.Button(bar, text="Bucket Sort", bootstyle="info",
                    command=lambda: self.run_sort("Bucket Sort")
                    ).pack(side=LEFT, padx=4)
        ttkb.Button(bar, text="Merge Sort", bootstyle="success",
                    command=lambda: self.run_sort("Merge Sort")
                    ).pack(side=LEFT, padx=4)
        ttkb.Button(bar, text="Quick Sort", bootstyle="warning",
                    command=lambda: self.run_sort("Quick Sort")
                    ).pack(side=LEFT, padx=4)

        result_frame = ttkb.Labelframe(tab, text="Sorting Result", padding=8,
                                       bootstyle="primary")
        result_frame.grid(row=1, column=0, sticky=NSEW)
        result_frame.rowconfigure(0, weight=1)
        result_frame.columnconfigure(0, weight=1)

        self.sort_output = tk.Text(result_frame, wrap="word", font=("Consolas", 10),
                                   relief="flat")
        self.sort_output.grid(row=0, column=0, sticky=NSEW)
        sscroll = ttkb.Scrollbar(result_frame, orient=VERTICAL,
                                 command=self.sort_output.yview, bootstyle="round")
        sscroll.grid(row=0, column=1, sticky=NS)
        self.sort_output.configure(yscrollcommand=sscroll.set)
        self._set_text(self.sort_output,
                       "Pick a sorting algorithm above to see the sorted "
                       "result, the steps and the execution time.")

    # ================================================================== #
    #  Tab 4 : Greedy Queue
    # ================================================================== #
    def _build_queue_tab(self):
        tab = ttkb.Frame(self.notebook, padding=16)
        self.notebook.add(tab, text="  Greedy Queue  ")
        tab.rowconfigure(1, weight=1)
        tab.columnconfigure(0, weight=1)

        bar = ttkb.Frame(tab)
        bar.grid(row=0, column=0, sticky=EW, pady=(0, 10))
        ttkb.Label(
            bar,
            text="Greedy scheduler: hazardous waste is always processed first.",
            font=("Segoe UI", 11)).pack(side=LEFT)
        ttkb.Button(bar, text="Generate Recycling Queue", bootstyle="primary",
                    command=self.generate_queue).pack(side=RIGHT)

        queue_frame = ttkb.Labelframe(tab, text="Processing Queue", padding=6,
                                      bootstyle="primary")
        queue_frame.grid(row=1, column=0, sticky=NSEW)
        queue_frame.rowconfigure(0, weight=1)
        queue_frame.columnconfigure(0, weight=1)

        columns = ("Order", "Item", "Priority", "Category", "Score")
        self.queue_tree = ttkb.Treeview(queue_frame, columns=columns,
                                        show="headings", bootstyle="primary")
        for col, w in zip(columns, (70, 220, 100, 120, 80)):
            self.queue_tree.heading(col, text=col)
            self.queue_tree.column(col, width=w,
                                   anchor=W if col == "Item" else CENTER)
        self.queue_tree.grid(row=0, column=0, sticky=NSEW)
        qscroll = ttkb.Scrollbar(queue_frame, orient=VERTICAL,
                                 command=self.queue_tree.yview, bootstyle="round")
        qscroll.grid(row=0, column=1, sticky=NS)
        self.queue_tree.configure(yscrollcommand=qscroll.set)

        # colour hazardous rows red for emphasis
        self.queue_tree.tag_configure("hazard", foreground="#e74c3c")

    # ================================================================== #
    #  Tab 5 : Comparison
    # ================================================================== #
    def _build_comparison_tab(self):
        tab = ttkb.Frame(self.notebook, padding=16)
        self.notebook.add(tab, text="  Comparison  ")
        tab.rowconfigure(1, weight=1)
        tab.columnconfigure(0, weight=1)
        tab.columnconfigure(1, weight=1)

        bar = ttkb.Frame(tab)
        bar.grid(row=0, column=0, columnspan=2, sticky=EW, pady=(0, 10))
        ttkb.Label(bar, text="Run every algorithm once and compare timings.",
                   font=("Segoe UI", 11)).pack(side=LEFT)
        ttkb.Button(bar, text="Run Comparison", bootstyle="primary",
                    command=self.run_comparison).pack(side=RIGHT)

        # left: timing table
        table_frame = ttkb.Labelframe(tab, text="Execution Times", padding=6,
                                      bootstyle="primary")
        table_frame.grid(row=1, column=0, sticky=NSEW, padx=(0, 8))
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        self.cmp_tree = ttkb.Treeview(table_frame, columns=("Algorithm", "Time"),
                                      show="headings", bootstyle="primary")
        self.cmp_tree.heading("Algorithm", text="Algorithm")
        self.cmp_tree.heading("Time", text="Time (ms)")
        self.cmp_tree.column("Algorithm", width=160, anchor=W)
        self.cmp_tree.column("Time", width=120, anchor=CENTER)
        self.cmp_tree.grid(row=0, column=0, sticky=NSEW)

        # right: performance graph
        self.cmp_chart_holder = ttkb.Labelframe(
            tab, text="Performance Graph", padding=8, bootstyle="primary")
        self.cmp_chart_holder.grid(row=1, column=1, sticky=NSEW, padx=(8, 0))

    # ================================================================== #
    #  Tab 6 : Visualization
    # ================================================================== #
    def _build_visualization_tab(self):
        tab = ttkb.Frame(self.notebook, padding=16)
        self.notebook.add(tab, text="  Visualization  ")
        tab.rowconfigure(0, weight=1)
        tab.columnconfigure(0, weight=1)
        tab.columnconfigure(1, weight=1)

        self.viz_pie_holder = ttkb.Labelframe(
            tab, text="Category Distribution", padding=8, bootstyle="primary")
        self.viz_pie_holder.grid(row=0, column=0, sticky=NSEW, padx=(0, 8))

        self.viz_bar_holder = ttkb.Labelframe(
            tab, text="Priority Distribution", padding=8, bootstyle="primary")
        self.viz_bar_holder.grid(row=0, column=1, sticky=NSEW, padx=(8, 0))

    # ================================================================== #
    #  Refresh helpers
    # ================================================================== #
    def refresh_all(self):
        self.refresh_dashboard()
        self.refresh_table()
        self.refresh_charts()

    def refresh_dashboard(self):
        cats = self.inventory.counts_by_category()
        self.card_total.configure(text=str(len(self.inventory)))
        self.card_metal.configure(text=str(cats["Metal"]))
        self.card_plastic.configure(text=str(cats["Plastic"]))
        self.card_hazard.configure(text=str(cats["Hazardous"]))

    def refresh_table(self):
        self.tree.delete(*self.tree.get_children())
        for item in self.inventory:
            self.tree.insert("", END, values=item.as_row())

    def refresh_charts(self):
        # dashboard + visualization tab share the same figures
        self._embed(self.dash_pie_holder, "dash_pie",
                    viz.category_pie(self.inventory))
        self._embed(self.dash_bar_holder, "dash_bar",
                    viz.priority_bar(self.inventory))
        self._embed(self.viz_pie_holder, "viz_pie",
                    viz.category_pie(self.inventory))
        self._embed(self.viz_bar_holder, "viz_bar",
                    viz.priority_bar(self.inventory))

    def _embed(self, holder, key, figure):
        """Replace the figure inside *holder*, keeping a canvas reference."""
        old = self._canvases.get(key)
        if old is not None:
            old.get_tk_widget().destroy()
        canvas = FigureCanvasTkAgg(figure, master=holder)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=BOTH, expand=YES)
        self._canvases[key] = canvas

    # ================================================================== #
    #  Form / data actions
    # ================================================================== #
    def add_item(self):
        try:
            item = EWaste(
                item_id=self.var_id.get() or self.inventory.next_id(),
                item_name=self.var_name.get(),
                category=self.var_category.get(),
                priority=self.var_priority.get(),
                weight=self.var_weight.get(),
            )
            self.inventory.add(item)
        except ValueError as exc:
            messagebox.showerror("Invalid input", str(exc))
            return
        self.clear_form()
        self.refresh_all()
        self._notify(f"Added item #{item.item_id} ({item.item_name}).")

    def clear_form(self):
        self.var_id.set("")
        self.var_name.set("")
        self.var_category.set(EWaste.CATEGORIES[0])
        self.var_priority.set(EWaste.PRIORITIES[0])
        self.var_weight.set("")

    def load_sample(self):
        self.inventory.clear()
        self.inventory.add_many(sd.default_dataset())
        self.refresh_all()
        self._notify("Sample dataset loaded (12 items).")

    def add_random(self):
        added = self.inventory.add_many(
            sd.random_items(5, start_id=self.inventory.next_id()))
        self.refresh_all()
        self._notify(f"Added {added} random item(s).")

    def search_item(self):
        item = self.inventory.find_by_id(self.var_search.get())
        if item is None:
            messagebox.showinfo("Search",
                                f"No item found with ID {self.var_search.get()!r}.")
            return
        self.tree.delete(*self.tree.get_children())
        self.tree.insert("", END, values=item.as_row())

    def delete_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Delete", "Select a row in the table first.")
            return
        ids = [self.tree.item(s, "values")[0] for s in selected]
        if not messagebox.askyesno("Confirm delete",
                                   f"Delete {len(ids)} selected item(s)?"):
            return
        for item_id in ids:
            self.inventory.delete_by_id(item_id)
        self.refresh_all()
        self._notify(f"Deleted {len(ids)} item(s).")

    def import_csv(self):
        path = filedialog.askopenfilename(
            title="Import e-waste CSV",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")])
        if not path:
            return
        try:
            items, errors = dh.import_from_csv(path)
        except (ValueError, OSError) as exc:
            messagebox.showerror("Import failed", str(exc))
            return
        added = self.inventory.add_many(items)
        self.refresh_all()
        msg = f"Imported {added} new item(s)."
        if errors:
            msg += f"\n\nSkipped {len(errors)} bad row(s):\n" + "\n".join(errors[:8])
        messagebox.showinfo("Import complete", msg)

    def export_csv(self):
        if len(self.inventory) == 0:
            messagebox.showinfo("Export", "There is nothing to export.")
            return
        path = filedialog.asksaveasfilename(
            title="Export e-waste CSV", defaultextension=".csv",
            initialfile="ewaste_records.csv",
            filetypes=[("CSV files", "*.csv")])
        if not path:
            return
        try:
            count = dh.export_to_csv(self.inventory.items, path)
        except OSError as exc:
            messagebox.showerror("Export failed", str(exc))
            return
        messagebox.showinfo("Export complete", f"Wrote {count} records to:\n{path}")

    # ================================================================== #
    #  Algorithm actions
    # ================================================================== #
    def run_sort(self, name: str):
        if len(self.inventory) == 0:
            messagebox.showinfo("Sorting", "Add some items first.")
            return

        func = {
            "Counting Sort": alg.counting_sort,
            "Bucket Sort": alg.bucket_sort,
            "Merge Sort": alg.merge_sort,
            "Quick Sort": alg.quick_sort,
        }[name]

        (sorted_items, steps), elapsed = alg.timed(
            func, self.inventory.items, collect_steps=True)
        self.last_timings[name] = elapsed

        lines = [f"Algorithm   : {name}",
                 f"Items sorted: {len(sorted_items)}",
                 f"Execution   : {elapsed:.4f} ms",
                 "-" * 60, "SORTED RESULT", "-" * 60]
        if name in ("Counting Sort", "Bucket Sort"):
            for i, it in enumerate(sorted_items, 1):
                lines.append(f"{i:>2}. {it.item_name:<22} "
                             f"{it.category:<10} {it.priority}")
        else:
            for i, it in enumerate(sorted_items, 1):
                lines.append(f"{i:>2}. {it.item_name:<22} "
                             f"{it.priority:<7} score={it.priority_score}")

        lines += ["", "-" * 60, "ALGORITHM STEPS", "-" * 60]
        lines += steps if steps else ["(no intermediate steps recorded)"]

        self._set_text(self.sort_output, "\n".join(lines))
        self.notebook.select(2)   # jump to the Sorting tab

    def generate_queue(self):
        if len(self.inventory) == 0:
            messagebox.showinfo("Queue", "Add some items first.")
            return
        queue, _ = alg.greedy_schedule(self.inventory.items, collect_steps=False)
        self.queue_tree.delete(*self.queue_tree.get_children())
        for pos, it in enumerate(queue, 1):
            tag = ("hazard",) if it.is_hazardous else ()
            self.queue_tree.insert(
                "", END, tags=tag,
                values=(pos, it.item_name, it.priority, it.category,
                        it.priority_score))
        self._notify("Recycling queue generated (hazardous first).")

    def run_comparison(self):
        if len(self.inventory) == 0:
            messagebox.showinfo("Comparison", "Add some items first.")
            return
        timings = alg.benchmark_all(self.inventory.items)
        self.last_timings.update(timings)

        # fill the table (fastest first)
        self.cmp_tree.delete(*self.cmp_tree.get_children())
        for name, ms in sorted(timings.items(), key=lambda kv: kv[1]):
            self.cmp_tree.insert("", END, values=(name, f"{ms:.4f}"))

        # draw the performance graph
        self._embed(self.cmp_chart_holder, "cmp_chart",
                    viz.performance_bar(timings))
        self._notify("Comparison complete.")

    # ================================================================== #
    #  Small utilities
    # ================================================================== #
    def _set_text(self, widget: tk.Text, content: str):
        widget.configure(state="normal")
        widget.delete("1.0", END)
        widget.insert("1.0", content)
        widget.configure(state="disabled")

    def _notify(self, message: str):
        """Lightweight status feedback via the window title bar."""
        self.root.title(f"Smart E-Waste Segregation System  -  {message}")
