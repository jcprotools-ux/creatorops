"""Headless desktop smoke check; run under xvfb on Linux."""
import tkinter as tk
from tkinter import ttk
from unittest.mock import patch
from pathlib import Path
import desktop
from analytics_ui import open_dashboard

def descendants(widget):
    for child in widget.winfo_children():
        yield child
        yield from descendants(child)

def button(root, label):
    return next(w for w in descendants(root)
                if isinstance(w, ttk.Button) and w.cget("text") == label)

def main():
    original = tk.Tk.mainloop
    def exercise(root):
        root.update()
        with patch("desktop.filedialog.askopenfilename", return_value=str(Path("examples/videos.csv").resolve())):
            button(root, "Import CSV").invoke()
        assert any(isinstance(w, ttk.Treeview) and w.get_children() for w in descendants(root))
        button(root, "Analytics").invoke()
        panel = next(w for w in root.winfo_children() if isinstance(w, tk.Toplevel))
        with patch("analytics_ui.filedialog.askopenfilename", return_value=str(Path("examples/analytics.csv").resolve())):
            button(panel, "Import analytics CSV").invoke()
        assert any(isinstance(w, ttk.Treeview) and len(w.get_children()) == 2 for w in descendants(panel))
        button(panel, "Packaging recommendations").invoke()
        root.update()
        assert any(isinstance(w, tk.Toplevel) for w in panel.winfo_children())
        root.destroy()
    with patch.object(tk.Tk, "mainloop", exercise), patch("tkinter.messagebox.showerror", side_effect=AssertionError("Unexpected error dialog")):
        desktop.main()
    print("Desktop smoke checks passed.")

if __name__ == "__main__":
    main()
