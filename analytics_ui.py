"""Tkinter analytics dashboard for per-video CSV exports."""
import csv
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from analytics import summarize
from studio_csv import normalize
from recommendations import recommend

def open_dashboard(parent):
    window = tk.Toplevel(parent)
    window.title("CreatorOps — Analytics")
    window.geometry("850x520")
    summary = tk.StringVar(value="Import one reporting period of per-video analytics.")
    ttk.Label(window, textvariable=summary, wraplength=800).pack(pady=15)
    columns = ("title", "views", "impressions", "ctr_percent", "watch_hours")
    table = ttk.Treeview(window, columns=columns, show="headings")
    for field in columns:
        table.heading(field, text=field.replace("_", " ").title())
        table.column(field, width=300 if field == "title" else 120)
    def fmt(value):
        return "Unknown" if value is None else f"{value:,.2f}".rstrip("0").rstrip(".")
    rows = []
    def load():
        nonlocal rows
        path = filedialog.askopenfilename(parent=window, filetypes=[("CSV files", "*.csv")])
        if not path:
            return
        try:
            with open(path, encoding="utf-8-sig", newline="") as source:
                imported = list(normalize(csv.DictReader(source)))
                report = summarize(imported)
        except (OSError, ValueError, csv.Error) as exc:
            messagebox.showerror("Analytics import failed", str(exc), parent=window)
            return
        rows = imported
        optimize_button.config(state="normal")
        totals = report["totals"]
        coverage = report["metric_coverage"]
        summary.set(f'{report["videos"]} videos | Views: {fmt(totals["views"])} ({coverage["views"]} covered) | Impressions: {fmt(totals["impressions"])} ({coverage["impressions"]} covered)\nWatch hours: {fmt(totals["watch_hours"])} ({coverage["watch_hours"]} covered) | Estimated weighted CTR: {fmt(report["weighted_ctr_percent"])}% | CTR impressions covered: {fmt(report["ctr_covered_impressions"])}')
        table.delete(*table.get_children())
        for video in report["top_by_views"]:
            table.insert("", "end", values=(video["title"] or video["video_id"], *(fmt(video[f]) for f in columns[1:])))
    def optimize():
        panel = tk.Toplevel(window)
        panel.title("CreatorOps — Packaging review")
        panel.geometry("900x500")
        controls = ttk.Frame(panel)
        controls.pack(fill="x", padx=10, pady=10)
        target = tk.StringVar(value="5.0")
        minimum = tk.StringVar(value="1000")
        ttk.Label(controls, text="Target CTR (%)").pack(side="left")
        ttk.Entry(controls, textvariable=target, width=8).pack(side="left", padx=5)
        ttk.Label(controls, text="Minimum impressions").pack(side="left")
        ttk.Entry(controls, textvariable=minimum, width=10).pack(side="left", padx=5)
        fields = ("title", "impressions", "ctr_percent", "hypothetical_additional_clicks")
        ranking = ttk.Treeview(panel, columns=fields, show="headings")
        for field in fields:
            ranking.heading(field, text=field.replace("_", " ").title())
            ranking.column(field, width=300 if field == "title" else 170)
        findings = []
        def refresh():
            nonlocal findings
            try:
                new = recommend(rows, float(target.get()), int(minimum.get()))
            except ValueError as exc:
                messagebox.showerror("Invalid settings", str(exc), parent=panel)
                return
            findings = new
            ranking.delete(*ranking.get_children())
            for item in findings:
                ranking.insert("", "end", values=tuple(item[f] for f in fields))
        def save():
            path = filedialog.asksaveasfilename(parent=panel, defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
            if not path:
                return
            try:
                with open(path, "x", encoding="utf-8", newline="") as out:
                    keys = ("video_id", "title", "impressions", "ctr_percent", "benchmark_ctr_percent", "hypothetical_additional_clicks", "action")
                    writer = csv.DictWriter(out, fieldnames=keys)
                    writer.writeheader()
                    for item in findings:
                        safe = dict(item)
                        for field in ("video_id", "title"):
                            if safe[field].lstrip().startswith(("=", "+", "-", "@")):
                                safe[field] = "'" + safe[field]
                        writer.writerow(safe)
            except OSError as exc:
                messagebox.showerror("Export failed", str(exc), parent=panel)
        ttk.Button(controls, text="Rank videos", command=refresh).pack(side="left", padx=5)
        ttk.Button(controls, text="Export CSV", command=save).pack(side="left", padx=5)
        ttk.Label(panel, text="Hypothetical clicks at unchanged impressions; not a growth forecast.").pack()
        ranking.pack(fill="both", expand=True, padx=10, pady=10)
        refresh()
    ttk.Button(window, text="Import analytics CSV", command=load).pack(pady=8)
    optimize_button = ttk.Button(window, text="Packaging recommendations", command=optimize, state="disabled")
    optimize_button.pack(pady=4)
    ttk.Label(window, text="Top 10 videos by views — totals may be partial").pack()
    table.pack(fill="both", expand=True, padx=12, pady=12)
