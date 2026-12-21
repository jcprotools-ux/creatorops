"""Local CreatorOps desktop interface (Tkinter)."""
import csv
import os
import threading
import queue
import json
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
from youtube_import import import_channel, FIELDS
from creatorops import audit
from analytics_ui import open_dashboard

def main():
    root = tk.Tk()
    root.title("CreatorOps — Metadata Audit")
    root.geometry("900x550")
    report = None
    status = tk.StringVar(value="Choose a metadata CSV to begin.")
    ttk.Label(root, text="CreatorOps", font=("TkDefaultFont", 22)).pack(pady=12)
    toolbar = ttk.Frame(root)
    toolbar.pack(fill="x", padx=16)
    columns = ("row", "video_id", "issues", "links")
    table = ttk.Treeview(root, columns=columns, show="headings")
    for col, width in zip(columns, (60, 130, 320, 300)):
        table.heading(col, text=col.replace("_", " ").title())
        table.column(col, width=width)
    def load():
        nonlocal report
        path = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
        if not path:
            return
        try:
            with open(path, encoding="utf-8-sig", newline="") as f:
                reader = csv.DictReader(f)
                if not {"title", "description"}.issubset(reader.fieldnames or []):
                    raise ValueError("CSV requires title and description columns.")
                new_report = audit(list(reader))
        except (OSError, UnicodeError, ValueError, csv.Error) as exc:
            messagebox.showerror("Import failed", str(exc))
            return
        show_report(new_report)
    def show_report(new_report):
        nonlocal report
        report = new_report
        table.delete(*table.get_children())
        for item in report["findings"]:
            table.insert("", "end", values=(item["row"], item["video_id"], ", ".join(item["issues"]), ", ".join(item["links"])))
        status.set(f'{report["videos"]} videos scanned; {sum(bool(i["issues"]) for i in report["findings"])} rows with issues.')
        export_button.config(state="normal")
    def youtube_load():
        channel = simpledialog.askstring("YouTube import", "Public channel ID (UC...):", parent=root)
        if not channel:
            return
        key = os.environ.get("YOUTUBE_API_KEY") or simpledialog.askstring("API key", "YouTube Data API key (not saved):", show="*", parent=root)
        if not key:
            return
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
        if not path:
            return
        results = queue.Queue()
        youtube_button.config(state="disabled")
        status.set("Importing public YouTube metadata...")
        def worker():
            try:
                rows = list(import_channel(channel.strip(), key))
                with open(path, "x", encoding="utf-8", newline="") as f:
                    writer = csv.DictWriter(f, fieldnames=FIELDS)
                    writer.writeheader()
                    writer.writerows(rows)
                results.put((True, audit(rows)))
            except Exception as exc:
                results.put((False, str(exc) if isinstance(exc, (RuntimeError, OSError, ValueError)) else "Unexpected import error"))
        def poll():
            try:
                ok, value = results.get_nowait()
            except queue.Empty:
                root.after(100, poll)
                return
            youtube_button.config(state="normal")
            if ok:
                show_report(value)
            else:
                status.set("YouTube import failed.")
                messagebox.showerror("Import failed", value)
        threading.Thread(target=worker, daemon=True).start()
        root.after(100, poll)
    def export():
        if report is None:
            return
        path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON report", "*.json")])
        if path:
            try:
                with open(path, "w", encoding="utf-8") as f:
                    json.dump(report, f, indent=2, ensure_ascii=False)
                status.set("Report saved.")
            except OSError as exc:
                messagebox.showerror("Export failed", str(exc))
    ttk.Button(toolbar, text="Import CSV", command=load).pack(side="left", padx=4)
    youtube_button = ttk.Button(toolbar, text="Import YouTube", command=youtube_load)
    youtube_button.pack(side="left", padx=4)
    export_button = ttk.Button(toolbar, text="Export report", command=export, state="disabled")
    export_button.pack(side="left", padx=4)
    ttk.Button(toolbar, text="Analytics", command=lambda: open_dashboard(root)).pack(side="left", padx=4)
    table.pack(fill="both", expand=True, padx=16, pady=12)
    ttk.Label(root, textvariable=status).pack(pady=8)
    root.mainloop()

if __name__ == "__main__":
    main()
