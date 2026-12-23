"""Paste-usernames window for download.py. Standard library only."""
import ctypes
import json
import os
import queue
import shutil
import subprocess
import threading
import tkinter as tk
from pathlib import Path
from tkinter import ttk

HERE = Path(__file__).resolve().parent
OUT = Path.home() / "Downloads" / "instagram"
AMOUNTS = {"Every video": 0, "Newest 10 videos": 10, "Newest 25 videos": 25, "Newest 100 videos": 100}


class App:
    def __init__(self, root):
        self.root, self.proc, self.events = root, None, queue.Queue()
        root.title("Instagram Downloader")
        ttk.Style().configure("Treeview", rowheight=int(root.winfo_fpixels("16p")))
        f = ttk.Frame(root, padding=20)
        f.pack(fill="both", expand=True)
        f.columnconfigure((0, 1), weight=1)
        f.rowconfigure(5, weight=1)
        ttk.Label(f, text="Paste usernames, one per line. Profile and Reel links work too.").grid(
            row=0, column=0, columnspan=2, sticky="w")
        self.names = tk.Text(f, height=8, width=60, font=("Segoe UI", 11), undo=True)
        self.names.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(4, 12))
        self.amount = ttk.Combobox(f, values=list(AMOUNTS), state="readonly")
        self.amount.current(0)
        self.amount.grid(row=2, column=0, sticky="ew", padx=(0, 6))
        self.photos = tk.BooleanVar()
        ttk.Checkbutton(f, text="Save photos too", variable=self.photos).grid(row=2, column=1, sticky="w", padx=6)
        self.button = ttk.Button(f, text="Download", command=self.click)
        self.button.grid(row=3, column=0, sticky="ew", pady=12, padx=(0, 6), ipady=4)
        ttk.Button(f, text="Open folder", command=self.open_folder).grid(
            row=3, column=1, sticky="ew", pady=12, padx=(6, 0), ipady=4)
        self.status = ttk.Label(f, text="Public accounts only. No login needed.", wraplength=root.winfo_fpixels("390p"))
        self.status.grid(row=4, column=0, columnspan=2, sticky="w", pady=(0, 10))
        self.table = ttk.Treeview(f, columns=("account", "progress"), show="headings", height=10)
        self.table.heading("account", text="Account", anchor="w")
        self.table.heading("progress", text="Progress", anchor="w")
        self.table.column("account", width=int(root.winfo_fpixels("130p")), stretch=False)
        self.table.column("progress", width=int(root.winfo_fpixels("260p")))
        self.table.grid(row=5, column=0, columnspan=2, sticky="nsew")
        self.names.focus()
        root.protocol("WM_DELETE_WINDOW", self.close)
        root.after(100, self.poll)

    def click(self):
        if self.proc:
            self.stop()
            return
        text = " ".join(self.names.get("1.0", "end").split())
        uv = shutil.which("uv")
        if not text or not uv:
            self.status["text"] = "uv isn't installed. Run: pip install uv" if text else "Paste a username first."
            return
        self.table.delete(*self.table.get_children())
        # --upgrade: Instagram changes often and old yt-dlp or Instaloader versions stop working.
        cmd = [uv, "run", "--upgrade", "--script", str(HERE / "download.py"), "--json", "--out", str(OUT),
               "--limit", str(AMOUNTS[self.amount.get()]), *(["--photos"] if self.photos.get() else []), "--", text]
        self.ended, self.last = False, ""
        self.proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace",
                                     creationflags=subprocess.CREATE_NO_WINDOW)
        threading.Thread(target=self.read, args=(self.proc,), daemon=True).start()
        self.button["text"] = "Stop"
        self.status["text"] = "Starting…"

    def read(self, proc):
        for line in proc.stdout:
            self.events.put(line)
        proc.wait()
        self.events.put(None)

    def stop(self):
        self.button["state"] = "disabled"
        self.status["text"] = "Stopping, then zipping what's finished…"
        try:
            self.proc.stdin.write("stop\n")
            self.proc.stdin.flush()
        except OSError:
            pass

    def poll(self):
        while not self.events.empty():
            line = self.events.get()
            if line is None:
                self.finish()
                continue
            try:
                e = json.loads(line)
                kind = e["event"]
            except (ValueError, KeyError, TypeError):
                self.last = line.strip() or self.last  # error text from uv or Python
                continue
            if kind == "account":
                row = (e["name"] if e.get("bad") else "@" + e["name"], e["text"])
                if self.table.exists(e["name"]):
                    self.table.item(e["name"], values=row)
                else:
                    self.table.insert("", "end", iid=e["name"], values=row)
                self.table.see(e["name"])
            elif kind != "log":
                if str(self.button["state"]) != "disabled" or kind != "status":
                    self.status["text"] = e["text"]
                if kind in ("done", "fail"):
                    self.ended = True
                    if kind == "done":
                        self.open_folder()
        self.root.after(100, self.poll)

    def finish(self):
        self.proc = None
        self.button["text"], self.button["state"] = "Download", "normal"
        if not self.ended:
            self.status["text"] = f"It stopped unexpectedly: {self.last[:300]}"

    def open_folder(self):
        OUT.mkdir(parents=True, exist_ok=True)
        os.startfile(OUT)

    def close(self):
        if self.proc:
            # Finished videos are kept, so the next run picks up from here.
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(self.proc.pid)],
                           capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)
        self.root.destroy()


if __name__ == "__main__":
    ctypes.windll.shcore.SetProcessDpiAwareness(1)  # sharp text on scaled displays
    root = tk.Tk()
    App(root)
    root.mainloop()
