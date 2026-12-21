"""Tkinter analytics dashboard for per-video CSV exports."""
import csv
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from analytics import summarize
from studio_csv import normalize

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
    def load():
        path = filedialog.askopenfilename(parent=window, filetypes=[("CSV files", "*.csv")])
        if not path:
            return
        try:
            with open(path, encoding="utf-8-sig", newline="") as source:
                report = summarize(normalize(csv.DictReader(source)))
        except (OSError, ValueError, csv.Error) as exc:
            messagebox.showerror("Analytics import failed", str(exc), parent=window)
            return
        totals = report["totals"]
        coverage = report["metric_coverage"]
        summary.set(f'{report["videos"]} videos | Views: {fmt(totals["views"])} ({coverage["views"]} covered) | Impressions: {fmt(totals["impressions"])} ({coverage["impressions"]} covered)\nWatch hours: {fmt(totals["watch_hours"])} ({coverage["watch_hours"]} covered) | Estimated weighted CTR: {fmt(report["weighted_ctr_percent"])}% | CTR impressions covered: {fmt(report["ctr_covered_impressions"])}')
        table.delete(*table.get_children())
        for video in report["top_by_views"]:
            table.insert("", "end", values=(video["title"] or video["video_id"], *(fmt(video[f]) for f in columns[1:])))
    ttk.Button(window, text="Import analytics CSV", command=load).pack(pady=8)
    ttk.Label(window, text="Top 10 videos by views — totals may be partial").pack()
    table.pack(fill="both", expand=True, padx=12, pady=12)
