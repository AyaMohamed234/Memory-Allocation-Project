# -*- coding: utf-8 -*-
# ============================================================
#   Memory Allocation Project -- Segmentation  (GUI)
#   Algorithms: First-Fit & Best-Fit
#   Language: Python 3  |  Interface: Tkinter GUI
# ============================================================

import tkinter as tk
from tkinter import ttk, messagebox

# ─────────────────────────────────────────
#  COLORS
# ─────────────────────────────────────────
BG        = "#1e1e2e"
PANEL     = "#2a2a3d"
ACCENT    = "#7c6af7"
ACCENT2   = "#f7836a"
FREE_COL  = "#3a4a3a"
FREE_TXT  = "#7ecf7e"
TEXT      = "#e0e0f0"
SUBTEXT   = "#9090b0"
BORDER    = "#44446a"
WHITE     = "#ffffff"

PROCESS_COLORS = [
    "#4e78c4","#c45e5e","#c4a84e","#4ec4a8",
    "#a84ec4","#c4784e","#4e9ec4","#c44e9e",
    "#78c44e","#c4c44e",
]

# ─────────────────────────────────────────
#  GLOBAL STATE
# ─────────────────────────────────────────
MEMORY_SIZE = 0
holes       = []
allocated   = []
seg_tables  = {}
proc_colors = {}
color_idx   = 0


# ══════════════════════════════════════════
#  FIT ALGORITHMS
# ══════════════════════════════════════════
def first_fit(size):
    for h in holes:
        if h["size"] >= size:
            return h
    return None

def best_fit(size):
    cands = [h for h in holes if h["size"] >= size]
    return min(cands, key=lambda h: h["size"]) if cands else None

def merge_holes():
    holes.sort(key=lambda h: h["start"])
    merged = []
    for h in holes:
        if merged and merged[-1]["start"] + merged[-1]["size"] == h["start"]:
            merged[-1]["size"] += h["size"]
        else:
            merged.append(dict(h))
    holes.clear()
    holes.extend(merged)


# ══════════════════════════════════════════
#  ALLOCATION / DEALLOCATION
# ══════════════════════════════════════════
def allocate_process(pname, segments, method):
    global color_idx

    # simulate first to check feasibility
    temp = [dict(h) for h in holes]
    def fit_temp(hs, sz):
        if method == "first":
            for h in hs:
                if h["size"] >= sz: return h
        else:
            c = [h for h in hs if h["size"] >= sz]
            return min(c, key=lambda h: h["size"]) if c else None
        return None

    for seg in segments:
        ch = fit_temp(temp, seg["size"])
        if ch is None:
            return False, seg["name"]
        ch["start"] += seg["size"]
        ch["size"]  -= seg["size"]
        if ch["size"] == 0:
            temp.remove(ch)

    # apply for real
    fit_fn = first_fit if method == "first" else best_fit
    entries = []
    for seg in segments:
        ch   = fit_fn(seg["size"])
        base = ch["start"]
        allocated.append({"process": pname, "name": seg["name"],
                          "start": base, "size": seg["size"]})
        entries.append({"name": seg["name"], "base": base, "size": seg["size"]})
        ch["start"] += seg["size"]
        ch["size"]  -= seg["size"]
        if ch["size"] == 0:
            holes.remove(ch)

    seg_tables[pname] = entries
    if pname not in proc_colors:
        proc_colors[pname] = PROCESS_COLORS[color_idx % len(PROCESS_COLORS)]
        color_idx += 1
    return True, None


def deallocate_process(pname):
    segs = [s for s in allocated if s["process"] == pname]
    if not segs:
        return False
    for seg in segs:
        allocated.remove(seg)
        holes.append({"start": seg["start"], "size": seg["size"]})
    merge_holes()
    seg_tables.pop(pname, None)
    proc_colors.pop(pname, None)
    return True


# ══════════════════════════════════════════
#  MAIN APPLICATION
# ══════════════════════════════════════════
class MemoryApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Memory Segmentation Simulator")
        self.configure(bg=BG)
        self.geometry("1080x700")
        self.resizable(True, True)
        self._build_ui()
        self.after(100, self._show_setup)

    def _build_ui(self):
        # Top bar
        top = tk.Frame(self, bg=ACCENT, height=46)
        top.pack(fill="x")
        top.pack_propagate(False)
        tk.Label(top, text="  Memory Segmentation Simulator",
                 font=("Consolas", 14, "bold"),
                 bg=ACCENT, fg=WHITE).pack(side="left", pady=10)

        # Body
        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=12, pady=10)

        # LEFT: canvas + log
        left = tk.Frame(body, bg=BG)
        left.pack(side="left", fill="both", expand=True)

        tk.Label(left, text="Memory Layout",
                 font=("Consolas", 11, "bold"),
                 bg=BG, fg=ACCENT).pack(anchor="w")

        self.canvas = tk.Canvas(left, bg=PANEL,
                                highlightthickness=1,
                                highlightbackground=BORDER)
        self.canvas.pack(fill="both", expand=True, pady=(4, 8))
        self.canvas.bind("<Configure>", lambda e: self._draw())

        tk.Label(left, text="Log",
                 font=("Consolas", 10, "bold"),
                 bg=BG, fg=SUBTEXT).pack(anchor="w")
        self.log_box = tk.Text(left, height=6, bg="#111122", fg=FREE_TXT,
                               font=("Consolas", 9), state="disabled",
                               relief="flat", bd=0)
        self.log_box.pack(fill="x")

        # RIGHT: buttons + table
        right = tk.Frame(body, bg=BG, width=300)
        right.pack(side="right", fill="y", padx=(14, 0))
        right.pack_propagate(False)

        self.info_var = tk.StringVar(value="Setup memory to begin.")
        tk.Label(right, textvariable=self.info_var,
                 font=("Consolas", 9), bg=PANEL, fg=SUBTEXT,
                 wraplength=280, justify="left",
                 padx=8, pady=6).pack(fill="x", pady=(0, 8))

        buttons = [
            ("Setup Memory",        self._show_setup,      BORDER),
            ("Allocate Process",    self._show_allocate,   ACCENT),
            ("Deallocate Process",  self._show_deallocate, ACCENT2),
            ("View Segment Tables", self._show_tables,     "#555577"),
        ]
        for txt, cmd, col in buttons:
            tk.Button(right, text=txt, command=cmd,
                      bg=col, fg=WHITE,
                      font=("Consolas", 10, "bold"),
                      relief="flat", cursor="hand2",
                      activebackground=ACCENT,
                      activeforeground=WHITE,
                      pady=8).pack(fill="x", pady=3)

        tk.Label(right, text="Segment Tables",
                 font=("Consolas", 10, "bold"),
                 bg=BG, fg=ACCENT).pack(anchor="w", pady=(14, 2))

        frame_t = tk.Frame(right, bg=PANEL)
        frame_t.pack(fill="both", expand=True)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview",
                         background=PANEL, foreground=TEXT,
                         fieldbackground=PANEL,
                         font=("Consolas", 9), rowheight=22)
        style.configure("Treeview.Heading",
                         background=ACCENT, foreground=WHITE,
                         font=("Consolas", 9, "bold"))
        style.map("Treeview", background=[("selected", ACCENT)])

        cols = ("Process", "Segment", "Base", "Size")
        self.tree = ttk.Treeview(frame_t, columns=cols,
                                  show="headings", height=16)
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=60, anchor="center")

        sb = ttk.Scrollbar(frame_t, orient="vertical",
                            command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

    # ─── HELPERS ─────────────────────────
    def _log(self, msg):
        self.log_box.configure(state="normal")
        self.log_box.insert("end", msg + "\n")
        self.log_box.configure(state="disabled")
        self.log_box.see("end")

    def _draw(self):
        c = self.canvas
        c.update_idletasks()
        c.delete("all")
        W = c.winfo_width()
        H = c.winfo_height()
        if MEMORY_SIZE == 0 or W < 20 or H < 20:
            return

        PAD_X, PAD_Y = 60, 10
        BAR_W = W - PAD_X - 70
        BAR_H = H - PAD_Y * 2

        blocks = []
        for seg in allocated:
            blocks.append({"start": seg["start"], "size": seg["size"],
                            "label": f'{seg["process"]}:{seg["name"]}',
                            "proc": seg["process"], "free": False})
        for h in holes:
            blocks.append({"start": h["start"], "size": h["size"],
                            "label": "FREE", "free": True})
        blocks.sort(key=lambda b: b["start"])

        for b in blocks:
            y1 = PAD_Y + int(b["start"] / MEMORY_SIZE * BAR_H)
            y2 = PAD_Y + int((b["start"] + b["size"]) / MEMORY_SIZE * BAR_H)
            if y2 - y1 < 3:
                y2 = y1 + 3

            col = FREE_COL if b["free"] else proc_colors.get(b["proc"], ACCENT)
            c.create_rectangle(PAD_X, y1, PAD_X + BAR_W, y2,
                                fill=col, outline=BORDER, width=1)

            c.create_text(PAD_X - 4, y1, text=str(b["start"]),
                          anchor="e", fill=SUBTEXT, font=("Consolas", 7))
            c.create_text(PAD_X - 4, y2,
                          text=str(b["start"] + b["size"]),
                          anchor="e", fill=SUBTEXT, font=("Consolas", 7))

            if y2 - y1 > 14:
                lbl_col = FREE_TXT if b["free"] else WHITE
                c.create_text(PAD_X + BAR_W // 2, (y1 + y2) // 2,
                              text=b["label"], fill=lbl_col,
                              font=("Consolas", 8, "bold"))
                c.create_text(PAD_X + BAR_W + 4, (y1 + y2) // 2,
                              text=str(b["size"]), anchor="w",
                              fill=SUBTEXT, font=("Consolas", 7))

    def _refresh_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for pname, segs in seg_tables.items():
            for s in segs:
                self.tree.insert("", "end",
                                 values=(pname, s["name"],
                                         s["base"], s["size"]))

    def _refresh_info(self):
        used = sum(s["size"] for s in allocated)
        free = sum(h["size"] for h in holes)
        self.info_var.set(
            f"Memory: {MEMORY_SIZE}  |  Used: {used}"
            f"  |  Free: {free}  |  Processes: {len(seg_tables)}")

    def _refresh_all(self):
        self._draw()
        self._refresh_table()
        self._refresh_info()

    def _styled_entry(self, parent, width=None):
        kw = dict(bg=PANEL, fg=WHITE, insertbackground=WHITE,
                  font=("Consolas", 10), relief="flat", bd=4)
        if width:
            kw["width"] = width
        return tk.Entry(parent, **kw)

    # ══════════════════════════════════════
    #  SETUP DIALOG
    # ══════════════════════════════════════
    def _show_setup(self):
        win = tk.Toplevel(self)
        win.title("Setup Memory")
        win.configure(bg=BG)
        win.grab_set()
        win.resizable(False, False)

        pad = tk.Frame(win, bg=BG, padx=24, pady=18)
        pad.pack()

        def row_lbl(t):
            tk.Label(pad, text=t, bg=BG, fg=TEXT,
                     font=("Consolas", 10)).pack(anchor="w", pady=(8,1))

        row_lbl("Total Memory Size:")
        e_mem = self._styled_entry(pad)
        e_mem.pack(fill="x")

        row_lbl("Number of Initial Holes:")
        e_nh = self._styled_entry(pad)
        e_nh.pack(fill="x")

        holes_frame = tk.Frame(pad, bg=BG)
        holes_frame.pack(fill="x", pady=6)
        hole_entries = []

        def make_hole_fields():
            for w in holes_frame.winfo_children():
                w.destroy()
            hole_entries.clear()
            try:
                n = int(e_nh.get())
                if n <= 0: raise ValueError
            except ValueError:
                messagebox.showerror("Error",
                    "Enter a valid number of holes.", parent=win)
                return
            for i in range(n):
                r = tk.Frame(holes_frame, bg=BG)
                r.pack(fill="x", pady=2)
                tk.Label(r, text=f"Hole {i+1}  Start:",
                         bg=BG, fg=SUBTEXT,
                         font=("Consolas", 9)).pack(side="left")
                es = self._styled_entry(r, width=7)
                es.pack(side="left", padx=4)
                tk.Label(r, text="Size:",
                         bg=BG, fg=SUBTEXT,
                         font=("Consolas", 9)).pack(side="left")
                ez = self._styled_entry(r, width=7)
                ez.pack(side="left", padx=4)
                hole_entries.append((es, ez))

        tk.Button(pad, text="Generate Hole Fields",
                  command=make_hole_fields,
                  bg=BORDER, fg=WHITE, font=("Consolas", 9),
                  relief="flat", cursor="hand2").pack(pady=6)

        def apply():
            global MEMORY_SIZE, color_idx
            try:
                mem = int(e_mem.get())
                if mem <= 0: raise ValueError
            except ValueError:
                messagebox.showerror("Error",
                    "Enter a valid memory size.", parent=win)
                return

            new_holes = []
            for es, ez in hole_entries:
                try:
                    s, z = int(es.get()), int(ez.get())
                    if s < 0 or z <= 0 or s + z > mem:
                        raise ValueError
                    new_holes.append({"start": s, "size": z})
                except ValueError:
                    messagebox.showerror("Error",
                        "Invalid hole values.", parent=win)
                    return

            MEMORY_SIZE = mem
            holes.clear(); allocated.clear()
            seg_tables.clear(); proc_colors.clear()
            color_idx = 0
            holes.extend(new_holes)
            merge_holes()

            self._log(f"[SETUP] Memory={MEMORY_SIZE}, Holes={len(holes)}")
            self._refresh_all()
            win.destroy()

        tk.Button(pad, text="   Apply   ", command=apply,
                  bg=ACCENT, fg=WHITE,
                  font=("Consolas", 11, "bold"),
                  relief="flat", cursor="hand2",
                  pady=7).pack(pady=12)

    # ══════════════════════════════════════
    #  ALLOCATE DIALOG
    # ══════════════════════════════════════
    def _show_allocate(self):
        if MEMORY_SIZE == 0:
            messagebox.showwarning("Setup first",
                "Please setup memory first.")
            return

        win = tk.Toplevel(self)
        win.title("Allocate Process")
        win.configure(bg=BG)
        win.grab_set()
        win.resizable(False, False)

        pad = tk.Frame(win, bg=BG, padx=24, pady=18)
        pad.pack()

        def row_lbl(t):
            tk.Label(pad, text=t, bg=BG, fg=TEXT,
                     font=("Consolas", 10)).pack(anchor="w", pady=(8,1))

        row_lbl("Process Name (e.g. P1):")
        e_pname = self._styled_entry(pad)
        e_pname.pack(fill="x")

        row_lbl("Number of Segments:")
        e_ns = self._styled_entry(pad)
        e_ns.pack(fill="x")

        seg_frame = tk.Frame(pad, bg=BG)
        seg_frame.pack(fill="x", pady=4)
        seg_entries = []

        def make_seg_fields():
            for w in seg_frame.winfo_children():
                w.destroy()
            seg_entries.clear()
            try:
                n = int(e_ns.get())
                if n <= 0: raise ValueError
            except ValueError:
                messagebox.showerror("Error",
                    "Enter a valid number of segments.", parent=win)
                return
            for i in range(n):
                r = tk.Frame(seg_frame, bg=BG)
                r.pack(fill="x", pady=2)
                tk.Label(r, text=f"Seg {i+1} Name:",
                         bg=BG, fg=SUBTEXT,
                         font=("Consolas", 9)).pack(side="left")
                en = self._styled_entry(r, width=10)
                en.pack(side="left", padx=4)
                tk.Label(r, text="Size:",
                         bg=BG, fg=SUBTEXT,
                         font=("Consolas", 9)).pack(side="left")
                ez = self._styled_entry(r, width=7)
                ez.pack(side="left", padx=4)
                seg_entries.append((en, ez))

        tk.Button(pad, text="Generate Segment Fields",
                  command=make_seg_fields,
                  bg=BORDER, fg=WHITE, font=("Consolas", 9),
                  relief="flat", cursor="hand2").pack(pady=6)

        row_lbl("Allocation Method:")
        method_var = tk.StringVar(value="first")
        rf = tk.Frame(pad, bg=BG)
        rf.pack(anchor="w")
        for txt, val in [("First-Fit", "first"), ("Best-Fit", "best")]:
            tk.Radiobutton(rf, text=txt, variable=method_var, value=val,
                           bg=BG, fg=TEXT, selectcolor=PANEL,
                           font=("Consolas", 10),
                           activebackground=BG).pack(side="left", padx=6)

        def apply():
            pname = e_pname.get().strip().upper()
            if not pname:
                messagebox.showerror("Error",
                    "Enter a process name.", parent=win)
                return
            if pname in seg_tables:
                messagebox.showerror("Error",
                    f"{pname} is already in memory.", parent=win)
                return
            segs = []
            for en, ez in seg_entries:
                nm = en.get().strip()
                try:
                    sz = int(ez.get())
                except ValueError:
                    messagebox.showerror("Error",
                        "Segment size must be a number.", parent=win)
                    return
                if not nm or sz <= 0:
                    messagebox.showerror("Error",
                        "Fill all segment fields correctly.", parent=win)
                    return
                segs.append({"name": nm, "size": sz})
            if not segs:
                messagebox.showerror("Error",
                    "Add at least one segment.", parent=win)
                return

            ok, failed = allocate_process(pname, segs, method_var.get())
            if ok:
                self._log(
                    f"[ALLOC] {pname} ({method_var.get()}-fit)"
                    f" | {len(segs)} segment(s)")
                self._refresh_all()
                win.destroy()
            else:
                self._log(
                    f"[FAIL]  {pname} -- '{failed}' does not fit")
                messagebox.showerror(
                    "Allocation Failed",
                    f"Process {pname} cannot be allocated.\n"
                    f"Segment '{failed}' does not fit in any hole.",
                    parent=win)

        tk.Button(pad, text="   Allocate   ", command=apply,
                  bg=ACCENT, fg=WHITE,
                  font=("Consolas", 11, "bold"),
                  relief="flat", cursor="hand2",
                  pady=7).pack(pady=12)

    # ══════════════════════════════════════
    #  DEALLOCATE DIALOG
    # ══════════════════════════════════════
    def _show_deallocate(self):
        if not seg_tables:
            messagebox.showinfo("Empty", "No processes in memory.")
            return

        win = tk.Toplevel(self)
        win.title("Deallocate Process")
        win.configure(bg=BG)
        win.grab_set()
        win.resizable(False, False)

        pad = tk.Frame(win, bg=BG, padx=24, pady=18)
        pad.pack()

        tk.Label(pad, text="Select process to deallocate:",
                 bg=BG, fg=TEXT,
                 font=("Consolas", 10)).pack(anchor="w", pady=(0,8))

        selected = tk.StringVar(value=list(seg_tables.keys())[0])
        for p in seg_tables:
            col = proc_colors.get(p, ACCENT)
            tk.Radiobutton(pad, text=f"  {p}  ",
                           variable=selected, value=p,
                           bg=BG, fg=col, selectcolor=PANEL,
                           font=("Consolas", 12, "bold"),
                           activebackground=BG).pack(anchor="w", pady=2)

        def apply():
            pname = selected.get()
            ok = deallocate_process(pname)
            if ok:
                self._log(f"[DEALLOC] {pname} freed | holes merged")
                self._refresh_all()
            win.destroy()

        tk.Button(pad, text="   Deallocate   ", command=apply,
                  bg=ACCENT2, fg=WHITE,
                  font=("Consolas", 11, "bold"),
                  relief="flat", cursor="hand2",
                  pady=7).pack(pady=12)

    # ══════════════════════════════════════
    #  TABLES POPUP
    # ══════════════════════════════════════
    def _show_tables(self):
        if not seg_tables:
            messagebox.showinfo("Empty",
                "No processes allocated yet.")
            return

        win = tk.Toplevel(self)
        win.title("Segment Tables")
        win.configure(bg=BG)
        win.grab_set()

        pad = tk.Frame(win, bg=BG, padx=20, pady=14)
        pad.pack(fill="both", expand=True)

        for pname, segs in seg_tables.items():
            col = proc_colors.get(pname, ACCENT)
            tk.Label(pad, text=f"  {pname}  ",
                     bg=col, fg=WHITE,
                     font=("Consolas", 11, "bold")).pack(
                         anchor="w", pady=(10, 2))

            hdr = tk.Frame(pad, bg=PANEL)
            hdr.pack(fill="x")
            for h, w in [("Seg#",6),("Name",14),("Base",10),("Size",10)]:
                tk.Label(hdr, text=h, bg=PANEL, fg=SUBTEXT,
                         font=("Consolas", 9, "bold"),
                         width=w).pack(side="left")

            for i, s in enumerate(segs):
                r = tk.Frame(pad, bg=BG)
                r.pack(fill="x")
                for val, w in [(i,6),(s["name"],14),(s["base"],10),(s["size"],10)]:
                    tk.Label(r, text=str(val), bg=BG, fg=TEXT,
                             font=("Consolas", 9),
                             width=w).pack(side="left")

        tk.Button(pad, text="Close", command=win.destroy,
                  bg=BORDER, fg=WHITE, font=("Consolas", 10),
                  relief="flat", cursor="hand2").pack(pady=12)


# ══════════════════════════════════════════
#  ENTRY POINT
# ══════════════════════════════════════════
if __name__ == "__main__":
    app = MemoryApp()
    app.mainloop()
