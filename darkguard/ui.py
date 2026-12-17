from __future__ import annotations

import threading
import os
import subprocess
import psutil
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path

import customtkinter as ctk

from .branding import apply_window_icon
from .engine import scan_path
from .defender import scan_with_defender
from .history import add_event, read_events
from .monitor import FileMonitor
from .quarantine import list_items, quarantine_file, restore_file, delete_item
from .system_info import metrics, processes
from .startup import entries as startup_entries, disabled_entries, disable_registry_entry, restore_registry_entry
from .network import connections as network_connections
from .security import signature_status, defender_status
from .advanced_tools import scheduled_tasks, services, firewall_profiles, usb_devices, browser_extensions, open_windows_settings
from .file_tools import analyze_folder
from .threat_intel import file_sha256, lookup_hash
from .process_tools import process_tree, loaded_modules
from .dns_monitor import dns_cache
from .scheduler import load_schedule, save_schedule
from .reports import export_html_report
from .updater import latest_release
from .scheduler import ScanScheduler

BG = "#101115"; PANEL = "#191B22"; PANEL2 = "#22252E"; RED = "#E23B45"; MUTED = "#9A9EAA"; GREEN = "#42C985"


class DarkGuardApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("DARKGUARD — Advanced PC Security")
        apply_window_icon(self)
        self.geometry("1180x760")
        self.minsize(980, 640)
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")
        self.configure(fg_color=BG)
        self.monitor = FileMonitor(self._monitor_alert)
        self.scheduler = ScanScheduler(lambda folder: self.after(0, lambda: self._start_scan(Path(folder))))
        self.scan_running = False
        self._build()
        self.show_page("Dashboard")
        self.scheduler.start()
        self.after(1000, self._refresh_metrics)

    def _build(self):
        self.grid_columnconfigure(1, weight=1); self.grid_rowconfigure(0, weight=1)
        side = ctk.CTkScrollableFrame(self, width=220, corner_radius=0, fg_color="#15171D")
        side.grid(row=0, column=0, sticky="nsew")
        ctk.CTkLabel(side, text="⬡  DARKGUARD", font=ctk.CTkFont(size=23, weight="bold"), text_color="white").pack(padx=20, pady=(28, 4), anchor="w")
        ctk.CTkLabel(side, text="ADVANCED PC SECURITY", font=ctk.CTkFont(size=10, weight="bold"), text_color=RED).pack(padx=22, pady=(0, 28), anchor="w")
        self.nav = {}
        for name, glyph in [("Dashboard", "⌂"), ("Scanner", "⌕"), ("Quarantine", "▣"), ("Processes", "◉"), ("Startup", "↗"), ("Network", "⇄"), ("System", "▥"), ("Security", "◆"), ("Autoruns", "⌁"), ("Browser", "◈"), ("USB", "▤"), ("Firewall", "⛨"), ("Files", "▧"), ("Game Mode", "🎮"), ("Recovery", "↺"), ("Threat Intel", "◎"), ("Process Tree", "⌘"), ("DNS Monitor", "⌁"), ("Scheduler", "◷"), ("Reports", "▤"), ("Updates", "⇧"), ("Real-time", "◌"), ("History", "≡")]:
            btn = ctk.CTkButton(side, text=f"  {glyph}   {name}", anchor="w", height=43, corner_radius=9,
                                fg_color="transparent", hover_color=PANEL2, text_color="#D7D9E0",
                                command=lambda n=name: self.show_page(n))
            btn.pack(fill="x", padx=12, pady=3); self.nav[name] = btn
        ctk.CTkLabel(side, text="DARKGUARD  •  ALPHA BUILD", text_color=MUTED, font=ctk.CTkFont(size=10)).pack(side="bottom", padx=14, pady=18)
        self.main = ctk.CTkFrame(self, fg_color=BG, corner_radius=0); self.main.grid(row=0, column=1, sticky="nsew", padx=28, pady=24)
        self.main.grid_columnconfigure(0, weight=1); self.main.grid_rowconfigure(1, weight=1)

    def _clear(self):
        for child in self.main.winfo_children(): child.destroy()

    def _header(self, title, subtitle):
        ctk.CTkLabel(self.main, text=title, font=ctk.CTkFont(size=29, weight="bold"), text_color="white").grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(self.main, text=subtitle, font=ctk.CTkFont(size=12), text_color=MUTED).grid(row=0, column=0, sticky="w", pady=(48, 0))

    def _card(self, parent, title, value, note, color="white"):
        card = ctk.CTkFrame(parent, fg_color=PANEL, corner_radius=14)
        ctk.CTkLabel(card, text=title.upper(), text_color=MUTED, font=ctk.CTkFont(size=10, weight="bold")).pack(anchor="w", padx=17, pady=(15, 5))
        ctk.CTkLabel(card, text=value, text_color=color, font=ctk.CTkFont(size=27, weight="bold")).pack(anchor="w", padx=17)
        ctk.CTkLabel(card, text=note, text_color=MUTED, font=ctk.CTkFont(size=10)).pack(anchor="w", padx=17, pady=(2, 15))
        return card

    def show_page(self, name):
        for key, btn in self.nav.items(): btn.configure(fg_color="#382025" if key == name else "transparent", text_color="white" if key == name else "#D7D9E0")
        self._clear()
        if name == "Dashboard": self._dashboard()
        elif name == "Scanner": self._scanner()
        elif name == "Quarantine": self._quarantine()
        elif name == "Processes": self._processes()
        elif name == "Startup": self._startup()
        elif name == "Network": self._network()
        elif name == "System": self._system_monitor()
        elif name == "Security": self._security_center()
        elif name == "Autoruns": self._autoruns()
        elif name == "Browser": self._browser_security()
        elif name == "USB": self._usb_guard()
        elif name == "Firewall": self._firewall_assistant()
        elif name == "Files": self._file_analyzer()
        elif name == "Game Mode": self._game_mode()
        elif name == "Recovery": self._recovery_center()
        elif name == "Threat Intel": self._threat_intel()
        elif name == "Process Tree": self._process_tree_page()
        elif name == "DNS Monitor": self._dns_page()
        elif name == "Scheduler": self._scheduler_page()
        elif name == "Reports": self._reports_page()
        elif name == "Updates": self._updates_page()
        elif name == "Real-time": self._realtime()
        elif name == "History": self._history()

    def _dashboard(self):
        self._header("Security overview", "Your local security workspace")
        hero = ctk.CTkFrame(self.main, fg_color=PANEL, corner_radius=16); hero.grid(row=1, column=0, sticky="new", pady=(82, 18)); hero.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(hero, text="◈", text_color=GREEN, font=ctk.CTkFont(size=48)).grid(row=0, column=0, padx=22, pady=(20, 0), sticky="w")
        ctk.CTkLabel(hero, text="DARKGUARD is running", text_color="white", font=ctk.CTkFont(size=22, weight="bold")).grid(row=1, column=0, padx=22, sticky="w")
        ctk.CTkLabel(hero, text="Local scanning is available. Keep Microsoft Defender enabled for continuous system protection.", text_color=MUTED, wraplength=700).grid(row=2, column=0, padx=22, pady=(5, 20), sticky="w")
        cards = ctk.CTkFrame(self.main, fg_color="transparent"); cards.grid(row=2, column=0, sticky="ew"); cards.grid_columnconfigure((0,1,2), weight=1)
        self.cpu_card = self._card(cards, "CPU usage", "—", "Live system metric"); self.cpu_card.grid(row=0,column=0,sticky="ew",padx=(0,8))
        self.ram_card = self._card(cards, "Memory usage", "—", "Live system metric"); self.ram_card.grid(row=0,column=1,sticky="ew",padx=8)
        self.proc_card = self._card(cards, "Processes", "—", "Visible process count"); self.proc_card.grid(row=0,column=2,sticky="ew",padx=(8,0))
        ctk.CTkButton(self.main, text="Start quick scan", fg_color=RED, hover_color="#B92D37", height=43, command=lambda: self._start_scan(Path.home())).grid(row=3,column=0,sticky="w",pady=20)
        self._refresh_metric_cards()

    def _refresh_metrics(self):
        if not self.winfo_exists(): return
        self._refresh_metric_cards(); self.after(2500, self._refresh_metrics)

    def _refresh_metric_cards(self):
        try:
            data = metrics()
            for card, value in [(getattr(self,"cpu_card",None),f"{data['cpu']:.0f}%"),(getattr(self,"ram_card",None),f"{data['memory']:.0f}%"),(getattr(self,"proc_card",None),str(data['processes']))]:
                if card and card.winfo_exists(): card.winfo_children()[1].configure(text=value)
        except Exception: pass

    def _scanner(self):
        self._header("Threat scanner", "Choose a scan scope. Findings are advisory until reviewed.")
        area = ctk.CTkFrame(self.main, fg_color=PANEL, corner_radius=14); area.grid(row=1,column=0,sticky="new",pady=(82,15)); area.grid_columnconfigure(0,weight=1)
        ctk.CTkLabel(area,text="Scan your files",font=ctk.CTkFont(size=20,weight="bold")).grid(row=0,column=0,sticky="w",padx=20,pady=(20,8))
        ctk.CTkLabel(area,text="Quick scan checks your user profile. Full scan checks common user-accessible locations. Custom scan lets you choose a folder.",text_color=MUTED,wraplength=700).grid(row=1,column=0,sticky="w",padx=20,pady=(0,16))
        buttons=ctk.CTkFrame(area,fg_color="transparent"); buttons.grid(row=2,column=0,sticky="w",padx=16,pady=(0,18))
        ctk.CTkButton(buttons,text="Quick scan",fg_color=RED,command=lambda:self._start_scan(Path.home())).pack(side="left",padx=5)
        ctk.CTkButton(buttons,text="Full user scan",command=self._full_scan).pack(side="left",padx=5)
        ctk.CTkButton(buttons,text="Choose folder",command=self._choose_scan).pack(side="left",padx=5)
        self.scan_status=ctk.CTkLabel(self.main,text="Ready",text_color=MUTED); self.scan_status.grid(row=2,column=0,sticky="w",pady=5)
        self.scan_progress=ctk.CTkProgressBar(self.main,progress_color=RED,mode="indeterminate"); self.scan_progress.grid(row=3,column=0,sticky="ew",pady=8); self.scan_progress.set(0)
        self.scan_results=ctk.CTkTextbox(self.main,fg_color=PANEL,corner_radius=12); self.scan_results.grid(row=4,column=0,sticky="nsew",pady=12); self.scan_results.insert("end","No scan results yet.\n")

    def _full_scan(self):
        roots=[Path.home()/"Desktop",Path.home()/"Downloads",Path.home()/"Documents"]
        roots=[p for p in roots if p.exists()]
        self._start_scan(roots)

    def _choose_scan(self):
        folder=filedialog.askdirectory(title="Choose folder to scan")
        if folder:self._start_scan(Path(folder))

    def _start_scan(self, target):
        if self.scan_running:
            messagebox.showinfo("Scan in progress", "Wait for the current scan to finish before starting another one.")
            return
        if isinstance(target,list): targets=target
        else: targets=[target]
        if not targets:return
        self.scan_running = True
        if hasattr(self,"scan_status") and self.scan_status.winfo_exists(): self.scan_status.configure(text="Scanning…")
        if hasattr(self,"scan_results") and self.scan_results.winfo_exists(): self.scan_results.delete("1.0","end")
        if hasattr(self,"scan_progress") and self.scan_progress.winfo_exists():
            self.scan_progress.set(0)
            self.scan_progress.start()
        def worker():
            try:
                findings=[]
                defender_results=[]
                files_checked=0
                for path in targets:
                    offset=files_checked
                    target_count=[0]
                    def progress(count,current,base=offset):
                        target_count[0]=count
                        total=base+count
                        self.after(0,lambda c=total,p=current:self._scan_progress(c,p))
                    findings.extend(scan_path(path,progress))
                    files_checked += target_count[0]
                    self.after(0,lambda p=path:self._set_scan_status(f"Microsoft Defender scanning: {p}"))
                    defender_results.append(scan_with_defender(path))
                add_event({"type":"scan","targets":[str(p) for p in targets],"findings":findings,"finding_count":len(findings),"files_checked":files_checked,"defender":defender_results})
                self.after(0,lambda:self._scan_done(findings,files_checked,defender_results))
            except Exception as exc:
                self.after(0,lambda error=str(exc):self._scan_failed(error))
        threading.Thread(target=worker,daemon=True).start()

    def _scan_failed(self,error):
        self.scan_running = False
        if hasattr(self,"scan_progress") and self.scan_progress.winfo_exists(): self.scan_progress.stop()
        if hasattr(self,"scan_status") and self.scan_status.winfo_exists(): self.scan_status.configure(text="Scan failed")
        if hasattr(self,"scan_results") and self.scan_results.winfo_exists(): self.scan_results.insert("end",f"Scan error: {error}\\n")
        messagebox.showerror("Scan failed",error)

    def _set_scan_status(self,text):
        if hasattr(self,"scan_status") and self.scan_status.winfo_exists():
            self.scan_status.configure(text=text)

    def _scan_progress(self,count,path):
        if hasattr(self,"scan_status") and self.scan_status.winfo_exists(): self.scan_status.configure(text=f"Scanned {count} file(s) • {Path(path).name}")

    def _scan_done(self,findings,files_checked=0,defender_results=None):
        self.scan_running = False
        if hasattr(self,"scan_progress") and self.scan_progress.winfo_exists():
            self.scan_progress.stop()
            self.scan_progress.set(1)
        if not hasattr(self,"scan_results") or not self.scan_results.winfo_exists(): return
        self.scan_status.configure(text=f"Scan complete • {files_checked} file(s) checked • {len(findings)} finding(s)")
        self.scan_results.insert("end",f"Files checked by local rules: {files_checked} | Local findings: {len(findings)}\n\n")
        self.scan_results.insert("end","MICROSOFT DEFENDER RESULTS\n")
        for result in defender_results or []:
            self.scan_results.insert("end",f"[{result['status'].upper()}] {result['target']}\n{result['output']}\n\n")
        if not defender_results or all(x["status"] == "unavailable" for x in defender_results):
            self.scan_results.insert("end","Microsoft Defender was unavailable. Only DARKGUARD's limited local rules ran.\n\n")
        elif any(x["status"] in {"review", "error"} for x in defender_results):
            self.scan_results.insert("end","IMPORTANT: Defender reported a possible detection or scan error. Open Windows Security > Protection history and review the Defender result.\n\n")
        if not findings:self.scan_results.insert("end","No DARKGUARD local rules matched. This does not prove the system is malware-free.\n")
        for item in findings:self.scan_results.insert("end",f"[{item['status'].upper()}] {item['path']}\nReason: {item['reason']}\nSHA-256: {item['sha256']}\n\n")

        confirmed = [item for item in findings if item.get("status") == "threat"]
        if confirmed:
            preview = "\n".join(item["path"] for item in confirmed[:8])
            if len(confirmed) > 8:
                preview += f"\n…and {len(confirmed) - 8} more"
            approve = messagebox.askyesno(
                "Confirmed threat detected",
                f"DARKGUARD detected {len(confirmed)} file(s) matching a threat signature.\n\n"
                f"Move these files into protected quarantine?\n\n{preview}\n\n"
                "Only confirmed 'threat' results are included. Suspicious files are not moved automatically."
            )
            if approve:
                moved = []
                errors = []
                for item in confirmed:
                    try:
                        quarantine_file(item["path"], expected_sha256=item.get("sha256"))
                        moved.append(item["path"])
                    except Exception as exc:
                        errors.append(f"{item['path']}: {exc}")
                add_event({"type": "threat_remediation", "quarantined": moved, "errors": errors})
                self.scan_results.insert("end", f"\nMoved to quarantine: {len(moved)}\n")
                if errors:
                    self.scan_results.insert("end", "Could not quarantine:\n" + "\n".join(errors) + "\n")
                messagebox.showinfo(
                    "DARKGUARD remediation",
                    f"Moved to quarantine: {len(moved)}\nFailed: {len(errors)}\n\n"
                    "The files are isolated, not permanently erased. You can permanently delete them from the Quarantine page."
                )

    def _quarantine(self):
        self._header("Quarantine", "Isolated files are stored locally until you restore or delete them.")
        frame=ctk.CTkFrame(self.main,fg_color=PANEL,corner_radius=12); frame.grid(row=1,column=0,sticky="nsew",pady=(82,0)); frame.grid_columnconfigure(0,weight=1); frame.grid_rowconfigure(0,weight=1)
        self.qbox=ctk.CTkTextbox(frame,fg_color=PANEL2); self.qbox.grid(row=0,column=0,columnspan=3,sticky="nsew",padx=12,pady=12)
        ctk.CTkButton(frame,text="Refresh",command=self._refresh_quarantine).grid(row=1,column=0,padx=12,pady=12,sticky="w")
        ctk.CTkButton(frame,text="Quarantine file…",fg_color=RED,command=self._manual_quarantine).grid(row=1,column=1,padx=5,pady=12)
        ctk.CTkButton(frame,text="Restore by ID…",command=self._restore_prompt).grid(row=1,column=2,padx=12,pady=12,sticky="e")
        self._refresh_quarantine()

    def _refresh_quarantine(self):
        if not hasattr(self,"qbox") or not self.qbox.winfo_exists():return
        self.qbox.delete("1.0","end")
        for item in list_items():self.qbox.insert("end",f"ID: {item['id']}\nFile: {item['original_path']}\nDate: {item['quarantined_at']}\n\n")
        if not list_items():self.qbox.insert("end","Quarantine is empty.\n")

    def _manual_quarantine(self):
        path=filedialog.askopenfilename(title="Select a file to quarantine")
        if not path:return
        if not messagebox.askyesno("Confirm quarantine",f"Move this file into DARKGUARD quarantine?\n\n{path}"):return
        try:quarantine_file(path); self._refresh_quarantine(); messagebox.showinfo("Quarantined","File moved to quarantine.")
        except Exception as exc:messagebox.showerror("Quarantine failed",str(exc))

    def _restore_prompt(self):
        items=list_items()
        if not items:messagebox.showinfo("Quarantine","Nothing to restore.");return
        prompt=tk.Toplevel(self); prompt.title("Restore item"); prompt.geometry("500x150"); prompt.configure(bg=BG)
        ctk.CTkLabel(prompt,text="Enter the quarantine ID shown in the list:").pack(padx=16,pady=12)
        entry=ctk.CTkEntry(prompt,width=450);entry.pack(padx=16,pady=5)
        def restore():
            try:restore_file(entry.get().strip());prompt.destroy();self._refresh_quarantine();messagebox.showinfo("Restored","File restored to its original location.")
            except Exception as exc:messagebox.showerror("Restore failed",str(exc))
        ctk.CTkButton(prompt,text="Restore",fg_color=RED,command=restore).pack(pady=10)

    def _processes(self):
        self.main.grid_rowconfigure(2, weight=1)
        self._header("Process Explorer", "Live process table • inspect details • safely stop or suspend user processes")
        toolbar = ctk.CTkFrame(self.main, fg_color="transparent")
        toolbar.grid(row=1, column=0, sticky="ew", pady=(82, 8))
        toolbar.grid_columnconfigure(0, weight=1)
        self.process_search = ctk.CTkEntry(toolbar, placeholder_text="Search name, PID, path or user…", height=36)
        self.process_search.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self.process_filter = ctk.CTkOptionMenu(toolbar, values=["All processes", "Review only", "High CPU (10%+)", "High memory (500 MB+)", "GPU memory"], command=lambda _: self._render_processes())
        self.process_filter.grid(row=0, column=1, padx=4)
        ctk.CTkButton(toolbar, text="↻ Refresh", fg_color=RED, command=self._load_processes).grid(row=0, column=2, padx=(8, 0))
        table_frame = ctk.CTkFrame(self.main, fg_color=PANEL, corner_radius=12)
        table_frame.grid(row=2, column=0, sticky="nsew", pady=(0, 8))
        table_frame.grid_rowconfigure(0, weight=1); table_frame.grid_columnconfigure(0, weight=1)
        columns = ("name", "pid", "cpu", "memory", "gpu", "user", "status", "risk")
        self.process_tree = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="browse")
        headings = {"name":"PROCESS", "pid":"PID", "cpu":"CPU %", "memory":"RAM MB",
                    "gpu":"GPU VRAM MB", "user":"USER", "status":"STATUS", "risk":"CHECK"}
        widths = {"name":190, "pid":65, "cpu":65, "memory":85, "gpu":95, "user":130, "status":85, "risk":85}
        for col in columns:
            self.process_tree.heading(col, text=headings[col], command=lambda c=col: self._sort_processes(c))
            self.process_tree.column(col, width=widths[col], minwidth=50, anchor="w" if col in {"name","user","status","risk"} else "e")
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="#191B22", fieldbackground="#191B22", foreground="#E6E7EB", rowheight=27, borderwidth=0)
        style.configure("Treeview.Heading", background="#252832", foreground="#D7D9E0", relief="flat")
        style.map("Treeview", background=[("selected", "#493039")], foreground=[("selected", "white")])
        self.process_tree.tag_configure("review", foreground="#FF555D", background="#301B20")
        self.process_tree.tag_configure("high", foreground="#FFC36B")
        self.process_tree.grid(row=0, column=0, sticky="nsew")
        yscroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.process_tree.yview)
        yscroll.grid(row=0, column=1, sticky="ns"); self.process_tree.configure(yscrollcommand=yscroll.set)
        self.process_tree.bind("<<TreeviewSelect>>", self._show_process_details)
        self.process_tree.bind("<Double-1>", lambda e: self._open_process_location())
        self.process_tree.bind("<Button-3>", self._process_context_menu)
        self.process_search.bind("<KeyRelease>", lambda e: self._render_processes())
        self.process_count = ctk.CTkLabel(self.main, text="Loading process list…", text_color=MUTED)
        self.process_count.grid(row=3, column=0, sticky="w", pady=(0, 6))
        details = ctk.CTkFrame(self.main, fg_color=PANEL, corner_radius=12)
        details.grid(row=4, column=0, sticky="ew", pady=(0, 8))
        details.grid_columnconfigure(0, weight=1)
        self.process_details = ctk.CTkLabel(details, text="Select a process to inspect its path, command line and review notes.", text_color=MUTED, justify="left", anchor="w", wraplength=850)
        self.process_details.grid(row=0, column=0, sticky="ew", padx=14, pady=10)
        actions = ctk.CTkFrame(self.main, fg_color="transparent")
        actions.grid(row=5, column=0, sticky="ew")
        ctk.CTkButton(actions, text="Open file location", command=self._open_process_location).pack(side="left", padx=(0, 6))
        ctk.CTkButton(actions, text="Suspend", command=self._suspend_process).pack(side="left", padx=6)
        ctk.CTkButton(actions, text="Resume", command=self._resume_process).pack(side="left", padx=6)
        ctk.CTkButton(actions, text="End process", fg_color=RED, hover_color="#B92D37", command=self._end_process).pack(side="right")
        self._load_processes()

    def _selected_process(self):
        if not hasattr(self, "process_tree") or not self.process_tree.winfo_exists(): return None
        selected = self.process_tree.selection()
        if not selected: return None
        try: return self.process_cache_by_pid.get(int(selected[0]))
        except (ValueError, AttributeError): return None

    def _load_processes(self):
        if not hasattr(self, "process_tree") or not self.process_tree.winfo_exists():
            return
        if getattr(self, "_process_load_busy", False):
            self._process_reload_requested = True
            return
        self._process_load_busy = True
        self._process_reload_requested = False
        self._process_load_token = getattr(self, "_process_load_token", 0) + 1
        token = self._process_load_token
        self.process_count.configure(text="Refreshing process list…")

        def worker():
            try:
                rows = processes()
                error = None
            except Exception as exc:
                rows = []
                error = str(exc)

            def finish():
                if token != getattr(self, "_process_load_token", None):
                    return
                self._process_load_busy = False
                if not hasattr(self, "process_tree") or not self.process_tree.winfo_exists():
                    return
                if error:
                    self.process_count.configure(text=f"Could not load processes: {error}")
                else:
                    self.process_cache = rows
                    self.process_cache_by_pid = {p["pid"]: p for p in rows}
                    self._render_processes()
                if getattr(self, "_process_reload_requested", False):
                    self._load_processes()

            try:
                self.after(0, finish)
            except RuntimeError:
                pass

        threading.Thread(target=worker, name="DARKGUARD-ProcessRefresh", daemon=True).start()

    def _render_processes(self):
        if not hasattr(self, "process_tree") or not self.process_tree.winfo_exists(): return
        query = self.process_search.get().strip().casefold()
        mode = self.process_filter.get()
        rows = []
        for p in getattr(self, "process_cache", []):
            if query and not any(query in str(p.get(k, "")).casefold() for k in ("pid","name","exe","user")): continue
            if mode == "Review only" and p["risk"] != "REVIEW": continue
            if mode == "High CPU (10%+)" and p["cpu"] < 10: continue
            if mode == "High memory (500 MB+)" and p["memory"] < 500 * 1024 * 1024: continue
            if mode == "GPU memory" and not p["gpu_memory"]: continue
            rows.append(p)
        for item in self.process_tree.get_children(): self.process_tree.delete(item)
        for p in rows:
            values = (p["name"], p["pid"], f'{p["cpu"]:.1f}', f'{p["memory"]/1048576:.1f}',
                      f'{p["gpu_memory"]/1048576:.0f}' if p["gpu_memory"] else "—",
                      p["user"], p["status"], p["risk"])
            tag = "review" if p["risk"] == "REVIEW" else ("high" if p["cpu"] >= 50 else "")
            self.process_tree.insert("", "end", iid=str(p["pid"]), values=values, tags=(tag,) if tag else ())
        gpu_note = "NVIDIA telemetry available" if any(p["gpu_total"] is not None for p in rows) else "GPU per-process data unavailable (NVIDIA nvidia-smi only)"
        self.process_count.configure(text=f"{len(rows)} shown / {len(getattr(self, 'process_cache', []))} processes • {gpu_note} • refresh to update")

    def _sort_processes(self, column):
        keys = {"name":"name","pid":"pid","cpu":"cpu","memory":"memory","gpu":"gpu_memory","user":"user","status":"status","risk":"risk"}
        key = keys[column]
        self.process_cache.sort(key=lambda p: p.get(key) or 0, reverse=not getattr(self, "_process_sort_reverse", False))
        self._process_sort_reverse = not getattr(self, "_process_sort_reverse", False)
        self._render_processes()

    def _show_process_details(self, _event=None):
        p = self._selected_process()
        if not p: return
        try:
            proc = psutil.Process(p["pid"])
            cmd = " ".join(proc.cmdline())
        except (psutil.Error, OSError):
            cmd = "Command line unavailable (process exited or access denied)"
        path = p["exe"] or "Executable path unavailable"
        warning = f'\nReview note: {p["risk_reason"]}' if p["risk"] == "REVIEW" else ""
        self.process_details.configure(text=f'{p["name"]}  •  PID {p["pid"]}  •  {p["user"]}\nPath: {path}\nCommand: {cmd[:500]}\nThreads: {p["threads"]}  •  RAM: {p["memory"]/1048576:.1f} MB  •  GPU VRAM: {p["gpu_memory"]/1048576:.0f} MB{warning}')

    def _process_context_menu(self, event):
        row = self.process_tree.identify_row(event.y)
        if row:
            self.process_tree.selection_set(row)
            menu = tk.Menu(self, tearoff=0)
            menu.add_command(label="Open file location", command=self._open_process_location)
            menu.add_command(label="Suspend process", command=self._suspend_process)
            menu.add_command(label="Resume process", command=self._resume_process)
            menu.add_separator()
            menu.add_command(label="End process…", command=self._end_process)
            menu.tk_popup(event.x_root, event.y_root)

    def _open_process_location(self):
        p = self._selected_process()
        if not p or not p["exe"]: messagebox.showinfo("Process Explorer", "Executable path is unavailable."); return
        try:
            if os.name == "nt": subprocess.Popen(["explorer.exe", f'/select,{p["exe"]}'])
            else: messagebox.showinfo("Executable path", p["exe"])
        except OSError as exc: messagebox.showerror("Open location", str(exc))

    def _protected_process(self, p):
        protected_names = {"system", "registry", "smss.exe", "csrss.exe", "wininit.exe", "services.exe",
                           "lsass.exe", "winlogon.exe", "svchost.exe", "fontdrvhost.exe", "dwm.exe"}
        return p["pid"] in {0, 4, os.getpid()} or p["name"].casefold() in protected_names

    def _end_process(self):
        p = self._selected_process()
        if not p: messagebox.showinfo("End process", "Select a process first."); return
        if self._protected_process(p):
            messagebox.showwarning("Protected process", "DARKGUARD blocks stopping core Windows and its own processes.")
            return
        if not messagebox.askyesno("End process", f'Force close "{p["name"]}" (PID {p["pid"]})?\n\nUnsaved work may be lost and Windows or other apps may become unstable.'):
            return
        try:
            proc = psutil.Process(p["pid"]); proc.terminate()
            try: proc.wait(timeout=4)
            except psutil.TimeoutExpired: proc.kill()
            add_event({"type":"process_terminated","pid":p["pid"],"name":p["name"]})
            self._load_processes()
        except psutil.AccessDenied: messagebox.showerror("Access denied", "Windows denied this action. Some protected processes cannot be stopped.")
        except psutil.NoSuchProcess: self._load_processes()
        except psutil.Error as exc: messagebox.showerror("Could not stop process", str(exc))

    def _suspend_process(self):
        self._change_process_state("suspend")

    def _resume_process(self):
        self._change_process_state("resume")

    def _change_process_state(self, action):
        p = self._selected_process()
        if not p: messagebox.showinfo("Process", "Select a process first."); return
        if self._protected_process(p):
            messagebox.showwarning("Protected process", "DARKGUARD blocks changing the state of core Windows and its own processes.")
            return
        verb = "Suspend" if action == "suspend" else "Resume"
        if not messagebox.askyesno(verb, f'{verb} "{p["name"]}" (PID {p["pid"]})? This can interrupt applications or system tasks.'):
            return
        try:
            proc = psutil.Process(p["pid"])
            getattr(proc, action)()
            add_event({"type":f"process_{action}d","pid":p["pid"],"name":p["name"]})
            self._load_processes()
        except psutil.AccessDenied: messagebox.showerror(verb, "Windows denied this action.")
        except psutil.NoSuchProcess: self._load_processes()
        except psutil.Error as exc: messagebox.showerror(verb, str(exc))

    def _table(self, parent, columns, labels, widths):
        frame=ctk.CTkFrame(parent,fg_color=PANEL,corner_radius=12);frame.grid_columnconfigure(0,weight=1);frame.grid_rowconfigure(0,weight=1)
        tree=ttk.Treeview(frame,columns=columns,show="headings",selectmode="browse")
        for col in columns: tree.heading(col,text=labels[col]);tree.column(col,width=widths.get(col,130),minwidth=55,anchor="w")
        tree.grid(row=0,column=0,sticky="nsew");scroll=ttk.Scrollbar(frame,orient="vertical",command=tree.yview);scroll.grid(row=0,column=1,sticky="ns");tree.configure(yscrollcommand=scroll.set)
        return frame,tree

    def _startup(self):
        self._header("Startup Manager","Review programs launched with Windows • registry changes can be restored")
        bar=ctk.CTkFrame(self.main,fg_color="transparent");bar.grid(row=1,column=0,sticky="ew",pady=(82,8))
        ctk.CTkButton(bar,text="Refresh",command=self._load_startup).pack(side="left",padx=5)
        ctk.CTkButton(bar,text="Disable selected registry entry",fg_color=RED,command=self._disable_startup).pack(side="left",padx=5)
        ctk.CTkButton(bar,text="Restore backup",command=self._restore_startup).pack(side="left",padx=5)
        frame,self.startup_tree=self._table(self.main,("name","kind","location","command"),{"name":"ENTRY","kind":"TYPE","location":"SOURCE","command":"COMMAND"},{"name":150,"kind":110,"location":220,"command":400})
        frame.grid(row=2,column=0,sticky="nsew");self.main.grid_rowconfigure(2,weight=1);self._load_startup()

    def _load_startup(self):
        if not hasattr(self,"startup_tree") or not self.startup_tree.winfo_exists():return
        self.startup_cache=startup_entries()
        for item in self.startup_tree.get_children():self.startup_tree.delete(item)
        for i,e in enumerate(self.startup_cache):self.startup_tree.insert("","end",iid=str(i),values=(e["name"],e["kind"],e["location"],e["command"]))

    def _disable_startup(self):
        sel=self.startup_tree.selection()
        if not sel:return
        entry=self.startup_cache[int(sel[0])]
        if entry["kind"]!="Registry Run":messagebox.showinfo("Startup Manager","Only registry Run entries can currently be disabled.");return
        if not messagebox.askyesno("Disable startup entry",f"Remove {entry['name']} from startup? DARKGUARD saves a local restore backup."):return
        try:disable_registry_entry(entry);add_event({"type":"startup_disabled","name":entry["name"]});self._load_startup()
        except Exception as exc:messagebox.showerror("Startup Manager",str(exc))

    def _restore_startup(self):
        backups=disabled_entries()
        if not backups:messagebox.showinfo("Startup Manager","No saved startup backups.");return
        prompt=tk.Toplevel(self);prompt.title("Restore startup item");prompt.geometry("500x160");prompt.configure(bg=BG)
        choice=ctk.CTkOptionMenu(prompt,values=[str(i)+" — "+e["name"] for i,e in enumerate(backups)]);choice.pack(fill="x",padx=16,pady=16)
        def restore():
            try:i=int(choice.get().split(" ",1)[0]);restore_registry_entry(backups[i]);prompt.destroy();self._load_startup()
            except Exception as exc:messagebox.showerror("Restore startup item",str(exc))
        ctk.CTkButton(prompt,text="Restore",fg_color=RED,command=restore).pack(pady=8)

    def _network(self):
        self._header("Network Monitor","Inspect process-owned TCP/UDP endpoints • terminating a process closes all its connections")
        bar=ctk.CTkFrame(self.main,fg_color="transparent");bar.grid(row=1,column=0,sticky="ew",pady=(82,8))
        ctk.CTkButton(bar,text="Refresh",fg_color=RED,command=self._load_network).pack(side="left",padx=5)
        ctk.CTkButton(bar,text="End selected process…",command=self._end_network_process).pack(side="left",padx=5)
        frame,self.network_tree=self._table(self.main,("process","pid","local","remote","status"),{"process":"PROCESS","pid":"PID","local":"LOCAL","remote":"REMOTE","status":"STATE"},{"process":180,"pid":65,"local":180,"remote":220,"status":100})
        frame.grid(row=2,column=0,sticky="nsew");self.main.grid_rowconfigure(2,weight=1);self._load_network()

    def _load_network(self):
        if not hasattr(self,"network_tree") or not self.network_tree.winfo_exists():return
        self.network_cache=network_connections()
        for item in self.network_tree.get_children():self.network_tree.delete(item)
        for i,e in enumerate(self.network_cache):self.network_tree.insert("","end",iid=str(i),values=(e["process"],e["pid"],e["local"],e["remote"],e["status"]))
        if not self.network_cache:self.network_tree.insert("","end",values=("No visible connections","","","",""))

    def _end_network_process(self):
        sel=self.network_tree.selection()
        if not sel:return
        e=self.network_cache[int(sel[0])];pid=e["pid"]
        if not pid or pid in {0,4,os.getpid()}:messagebox.showwarning("Network Monitor","This PID is unavailable or protected.");return
        if not messagebox.askyesno("End process",f"End {e['process']} (PID {pid})? This terminates the entire process."):return
        try:psutil.Process(pid).terminate();add_event({"type":"network_process_terminated","pid":pid});self._load_network()
        except psutil.Error as exc:messagebox.showerror("Network Monitor",str(exc))

    def _system_monitor(self):
        self._header("System Monitor","Live CPU, RAM, disk and network counters • temperatures depend on hardware sensor support")
        cards=ctk.CTkFrame(self.main,fg_color="transparent");cards.grid(row=1,column=0,sticky="ew",pady=(82,12));cards.grid_columnconfigure((0,1,2,3),weight=1)
        self.sys_cards=[]
        for i,(name,note) in enumerate((("CPU","Processor load"),("RAM","Memory used"),("DISK","System drive"),("NETWORK","Sent / received MB"))):
            card=self._card(cards,name,"—",note);card.grid(row=0,column=i,sticky="ew",padx=4);self.sys_cards.append(card)
        panel=ctk.CTkFrame(self.main,fg_color=PANEL,corner_radius=12);panel.grid(row=2,column=0,sticky="nsew");panel.grid_columnconfigure(0,weight=1);panel.grid_rowconfigure(0,weight=1)
        self.sys_canvas=tk.Canvas(panel,bg=PANEL,highlightthickness=0,height=300);self.sys_canvas.grid(row=0,column=0,sticky="nsew",padx=8,pady=8)
        self.sys_samples=[];self.main.grid_rowconfigure(2,weight=1);self._refresh_system_page()

    def _refresh_system_page(self):
        if not hasattr(self,"sys_canvas") or not self.sys_canvas.winfo_exists():return
        try:
            cpu=psutil.cpu_percent(interval=None);mem=psutil.virtual_memory().percent;disk=psutil.disk_usage(Path.home().anchor or "/").percent;net=psutil.net_io_counters()
            vals=(f"{cpu:.0f}%",f"{mem:.0f}%",f"{disk:.0f}%",f"{net.bytes_sent/1048576:.0f} / {net.bytes_recv/1048576:.0f}")
            for card,value in zip(self.sys_cards,vals):card.winfo_children()[1].configure(text=value)
            self.sys_samples=(self.sys_samples+[(cpu,mem)])[-60:];self.sys_canvas.delete("all");w=max(self.sys_canvas.winfo_width(),400);h=max(self.sys_canvas.winfo_height(),180)
            for v in (0,25,50,75,100):
                y=h-20-v*(h-40)/100;self.sys_canvas.create_line(30,y,w-10,y,fill="#30343F");self.sys_canvas.create_text(22,y,text=str(v),fill=MUTED,anchor="e")
            for k,color in ((0,RED),(1,GREEN)):
                pts=[]
                for i,sample in enumerate(self.sys_samples):pts.extend((30+i*(w-45)/59,h-20-sample[k]*(h-40)/100))
                if len(pts)>3:self.sys_canvas.create_line(*pts,fill=color,width=2,smooth=True)
            self.sys_canvas.create_text(45,12,text="CPU",fill=RED,anchor="w");self.sys_canvas.create_text(100,12,text="RAM",fill=GREEN,anchor="w")
        except Exception:pass
        self.after(1500,self._refresh_system_page)

    def _security_center(self):
        self._header("Security Center","Microsoft Defender health and Windows Authenticode signature inspection")
        panel=ctk.CTkFrame(self.main,fg_color=PANEL,corner_radius=12);panel.grid(row=1,column=0,sticky="ew",pady=(82,12));panel.grid_columnconfigure(0,weight=1)
        self.defender_label=ctk.CTkLabel(panel,text="Checking Defender…",text_color=MUTED,justify="left",anchor="w");self.defender_label.grid(row=0,column=0,sticky="ew",padx=16,pady=12)
        ctk.CTkButton(panel,text="Refresh Defender status",command=self._load_defender_status).grid(row=1,column=0,sticky="w",padx=16,pady=(0,12))
        row=ctk.CTkFrame(self.main,fg_color="transparent");row.grid(row=2,column=0,sticky="ew");row.grid_columnconfigure(0,weight=1)
        self.signature_path=ctk.CTkEntry(row,placeholder_text="Executable or DLL path");self.signature_path.grid(row=0,column=0,sticky="ew",padx=5)
        ctk.CTkButton(row,text="Browse",command=self._choose_signature_file).grid(row=0,column=1,padx=5);ctk.CTkButton(row,text="Inspect",fg_color=RED,command=self._inspect_signature).grid(row=0,column=2,padx=5)
        self.signature_result=ctk.CTkTextbox(self.main,fg_color=PANEL,height=160);self.signature_result.grid(row=3,column=0,sticky="ew",pady=10);self._load_defender_status()

    def _load_defender_status(self):
        if not hasattr(self,"defender_label") or not self.defender_label.winfo_exists():return
        d=defender_status()
        if d.get("available"):
            text = (
                "Microsoft Defender\\n"
                f"Antivirus enabled: {d.get('AntivirusEnabled')}\\n"
                f"Real-time protection: {d.get('RealTimeProtectionEnabled')}\\n"
                f"Service enabled: {d.get('AMServiceEnabled')}\\n"
                f"Signatures last updated: {d.get('AntivirusSignatureLastUpdated')}"
            )
        else:
            text = "Microsoft Defender status unavailable: " + d.get("message", "Unknown")
        self.defender_label.configure(text=text,text_color=GREEN if d.get("available") and d.get("RealTimeProtectionEnabled") else RED)

    def _choose_signature_file(self):
        p=filedialog.askopenfilename(title="Choose executable or DLL")
        if p:self.signature_path.delete(0,"end");self.signature_path.insert(0,p)

    def _inspect_signature(self):
        p=self.signature_path.get().strip()
        if not p or not Path(p).is_file():messagebox.showinfo("Signature inspection","Choose an existing file.");return
        result=signature_status(p);self.signature_result.delete("1.0","end")
        self.signature_result.insert(
            "end",
            f"File: {p}\\nStatus: {result['status']}\\nSigner: {result['signer'] or 'Not available'}"
            f"\\nDetails: {result['message']}\\n\\n"
            "Unsigned does not automatically mean malware; a valid signature does not guarantee safety."
        )
        add_event({"type":"signature_inspection","path":p,"status":result["status"],"signer":result["signer"]})


    def _autoruns(self):
        self._header("Autoruns Manager", "Read-only inventory of scheduled tasks and automatic services • avoid disabling Windows components blindly")
        bar=ctk.CTkFrame(self.main,fg_color="transparent");bar.grid(row=1,column=0,sticky="ew",pady=(82,8))
        ctk.CTkButton(bar,text="Scheduled tasks",fg_color=RED,command=self._load_tasks).pack(side="left",padx=4)
        ctk.CTkButton(bar,text="Automatic services",command=self._load_services).pack(side="left",padx=4)
        self.autoruns_note=ctk.CTkLabel(self.main,text="Choose an inventory.",text_color=MUTED,anchor="w");self.autoruns_note.grid(row=2,column=0,sticky="ew",pady=4)
        frame,self.autoruns_tree=self._table(self.main,("name","state","path","details"),{"name":"NAME","state":"STATE","path":"EXECUTABLE / TASK PATH","details":"DETAILS"},{"name":190,"state":100,"path":380,"details":250})
        frame.grid(row=3,column=0,sticky="nsew");self.main.grid_rowconfigure(3,weight=1);self._load_tasks()

    def _load_tasks(self):
        rows,error=scheduled_tasks();self._render_inventory(self.autoruns_tree,rows,("Name","State","Path","Actions"),("name","state","path","details"))
        self.autoruns_note.configure(text=("Scheduled tasks • inspection only. "+error) if error else f"{len(rows)} scheduled tasks • read-only")

    def _load_services(self):
        rows,error=services();self._render_inventory(self.autoruns_tree,rows,("DisplayName","State","PathName","StartName"),("name","state","path","details"))
        self.autoruns_note.configure(text=("Automatic services • inspection only. "+error) if error else f"{len(rows)} automatic services • read-only")

    def _render_inventory(self,tree,rows,keys,columns):
        for item in tree.get_children():tree.delete(item)
        for i,row in enumerate(rows):
            values=[]
            for key in keys:
                value=row.get(key,"")
                if isinstance(value,(dict,list)):value=str(value)
                values.append(str(value or "")[:500])
            tree.insert("","end",iid=str(i),values=values)
        if not rows:tree.insert("","end",values=("No data","","",""))

    def _browser_security(self):
        self._header("Browser Security", "Installed browser extensions • inventory only; no extension is disabled or removed")
        bar=ctk.CTkFrame(self.main,fg_color="transparent");bar.grid(row=1,column=0,sticky="ew",pady=(82,8))
        ctk.CTkButton(bar,text="Refresh extensions",fg_color=RED,command=self._load_browser_extensions).pack(side="left")
        frame,self.browser_tree=self._table(self.main,("browser","profile","name","version","path"),{"browser":"BROWSER","profile":"PROFILE","name":"EXTENSION","version":"VERSION","path":"MANIFEST PATH"},{"browser":100,"profile":110,"name":200,"version":90,"path":400})
        frame.grid(row=2,column=0,sticky="nsew");self.main.grid_rowconfigure(2,weight=1);self._load_browser_extensions()

    def _load_browser_extensions(self):
        rows=browser_extensions()
        for item in self.browser_tree.get_children():self.browser_tree.delete(item)
        for i,row in enumerate(rows):self.browser_tree.insert("","end",iid=str(i),values=(row["browser"],row["profile"],row["name"],row["version"],row["path"]))
        if not rows:self.browser_tree.insert("","end",values=("No supported browser extensions found","","","",""))

    def _usb_guard(self):
        self._header("USB Guard", "Connected USB device inventory • informational only, no automatic blocking")
        bar=ctk.CTkFrame(self.main,fg_color="transparent");bar.grid(row=1,column=0,sticky="ew",pady=(82,8))
        ctk.CTkButton(bar,text="Refresh devices",fg_color=RED,command=self._load_usb).pack(side="left")
        frame,self.usb_tree=self._table(self.main,("status","class","name","instance"),{"status":"STATUS","class":"CLASS","name":"DEVICE","instance":"DEVICE ID"},{"status":90,"class":110,"name":260,"instance":420})
        frame.grid(row=2,column=0,sticky="nsew");self.main.grid_rowconfigure(2,weight=1);self._load_usb()

    def _load_usb(self):
        rows,error=usb_devices()
        self._render_inventory(self.usb_tree,rows,("Status","Class","FriendlyName","InstanceId"),("status","class","name","instance"))
        if error:self.usb_tree.insert("","end",values=("INFO","",error,""))

    def _firewall_assistant(self):
        self._header("Firewall Assistant", "Review Windows Firewall profiles and open native Windows controls")
        bar=ctk.CTkFrame(self.main,fg_color="transparent");bar.grid(row=1,column=0,sticky="ew",pady=(82,8))
        ctk.CTkButton(bar,text="Refresh status",fg_color=RED,command=self._load_firewall).pack(side="left",padx=4)
        ctk.CTkButton(bar,text="Open Firewall settings",command=lambda:open_windows_settings("ms-settings:windowsdefender")).pack(side="left",padx=4)
        frame,self.firewall_tree=self._table(self.main,("name","enabled","inbound","outbound"),{"name":"PROFILE","enabled":"ENABLED","inbound":"DEFAULT INBOUND","outbound":"DEFAULT OUTBOUND"},{"name":150,"enabled":100,"inbound":200,"outbound":200})
        frame.grid(row=2,column=0,sticky="nsew");self.main.grid_rowconfigure(2,weight=1);self._load_firewall()

    def _load_firewall(self):
        rows,error=firewall_profiles()
        self._render_inventory(self.firewall_tree,rows,("Name","Enabled","DefaultInboundAction","DefaultOutboundAction"),("name","enabled","inbound","outbound"))
        if error:self.firewall_tree.insert("","end",values=("Unavailable",error,"",""))

    def _file_analyzer(self):
        self._header("File Analyzer", "Find large files and exact SHA-256 duplicates • nothing is deleted or modified")
        bar=ctk.CTkFrame(self.main,fg_color="transparent");bar.grid(row=1,column=0,sticky="ew",pady=(82,8))
        self.file_folder=ctk.CTkEntry(bar,placeholder_text="Folder to analyze",width=500);self.file_folder.pack(side="left",fill="x",expand=True,padx=4)
        ctk.CTkButton(bar,text="Browse",command=self._browse_file_folder).pack(side="left",padx=4)
        ctk.CTkButton(bar,text="Analyze",fg_color=RED,command=self._run_file_analysis).pack(side="left",padx=4)
        self.file_status=ctk.CTkLabel(self.main,text="Choose a folder. Large files threshold: 100 MB. Scan limit: 20,000 files.",text_color=MUTED,anchor="w");self.file_status.grid(row=2,column=0,sticky="ew",pady=6)
        self.file_results=ctk.CTkTextbox(self.main,fg_color=PANEL);self.file_results.grid(row=3,column=0,sticky="nsew");self.main.grid_rowconfigure(3,weight=1)

    def _browse_file_folder(self):
        p=filedialog.askdirectory(title="Choose folder to analyze")
        if p:self.file_folder.delete(0,"end");self.file_folder.insert(0,p)

    def _run_file_analysis(self):
        folder=self.file_folder.get().strip()
        if not folder or not Path(folder).is_dir():messagebox.showinfo("File Analyzer","Choose an existing folder.");return
        self.file_status.configure(text="Analyzing files and hashing duplicate candidates…")
        self.file_results.delete("1.0","end")
        def worker():
            try:
                result=analyze_folder(folder)
                self.after(0,lambda:self._show_file_analysis(result))
            except Exception as exc:self.after(0,lambda error=str(exc):self.file_status.configure(text="Analysis failed: "+error))
        threading.Thread(target=worker,daemon=True).start()

    def _show_file_analysis(self,result):
        if not self.file_results.winfo_exists():return
        self.file_status.configure(text=f"{result['files_scanned']} files • {len(result['large_files'])} large files • {len(result['duplicates'])} duplicate groups • {result['errors']} read errors"+(" • limit reached" if result["truncated"] else ""))
        for item in result["large_files"][:100]:self.file_results.insert("end",f"LARGE  {item['size']/1048576:.1f} MB  {item['path']}\\n")
        self.file_results.insert("end","\\nEXACT DUPLICATES (SHA-256)\\n")
        for group in result["duplicates"]:
            self.file_results.insert("end",f"{group['size']/1048576:.2f} MB • {group['sha256']}\\n")
            for path in group["paths"]:self.file_results.insert("end",f"  {path}\\n")
        if not result["large_files"] and not result["duplicates"]:self.file_results.insert("end","No large files or exact duplicates found within the scan limit.\\n")

    def _game_mode(self):
        self._header("Game Mode", "Use native Windows gaming controls; DARKGUARD will not silently change process priorities")
        panel=ctk.CTkFrame(self.main,fg_color=PANEL,corner_radius=14);panel.grid(row=1,column=0,sticky="new",pady=(82,12))
        ctk.CTkLabel(panel,text="Windows Game Mode",font=ctk.CTkFont(size=20,weight="bold")).pack(anchor="w",padx=18,pady=(18,6))
        ctk.CTkLabel(panel,text="Open Windows Game Mode settings. This page does not terminate services, disable security tools, or change process priorities.",text_color=MUTED,wraplength=700,justify="left").pack(anchor="w",padx=18,pady=(0,16))
        ctk.CTkButton(panel,text="Open Windows Game Mode settings",fg_color=RED,command=lambda:open_windows_settings("ms-settings:gaming-gamemode")).pack(anchor="w",padx=18,pady=(0,18))

    def _recovery_center(self):
        self._header("Recovery Center", "Shortcuts to native Windows recovery and security tools • actions remain under Windows control")
        panel=ctk.CTkFrame(self.main,fg_color=PANEL,corner_radius=14);panel.grid(row=1,column=0,sticky="new",pady=(82,12))
        for title,uri in (("Windows Security","ms-settings:windowsdefender"),("Recovery options","ms-settings:recovery"),("Windows Update","ms-settings:windowsupdate"),("Backup settings","ms-settings:backup")):
            ctk.CTkButton(panel,text=title,command=lambda value=uri:open_windows_settings(value)).pack(anchor="w",padx=18,pady=8)
        ctk.CTkLabel(panel,text="Offline Defender scans and recovery resets can restart or modify Windows. Launch them from Windows Security / Recovery so Windows can show its own warnings and confirmation.",text_color=MUTED,wraplength=720,justify="left").pack(anchor="w",padx=18,pady=18)


    def _threat_intel(self):
        self._header("Threat Intelligence", "Optional VirusTotal hash reputation lookup • DARKGUARD sends SHA-256 only, never file contents")
        panel=ctk.CTkFrame(self.main,fg_color=PANEL,corner_radius=14);panel.grid(row=1,column=0,sticky="ew",pady=(82,12));panel.grid_columnconfigure(0,weight=1)
        self.vt_path=ctk.CTkEntry(panel,placeholder_text="File path to hash and look up");self.vt_path.grid(row=0,column=0,sticky="ew",padx=14,pady=12)
        ctk.CTkButton(panel,text="Browse",command=self._browse_vt).grid(row=0,column=1,padx=5)
        self.vt_key=ctk.CTkEntry(panel,placeholder_text="VirusTotal API key (optional; not saved)",show="•");self.vt_key.grid(row=1,column=0,sticky="ew",padx=14,pady=(0,12))
        ctk.CTkButton(panel,text="Check hash",fg_color=RED,command=self._run_vt).grid(row=1,column=1,padx=5,pady=(0,12))
        self.vt_result=ctk.CTkTextbox(self.main,fg_color=PANEL);self.vt_result.grid(row=2,column=0,sticky="nsew");self.main.grid_rowconfigure(2,weight=1)

    def _browse_vt(self):
        path=filedialog.askopenfilename(title="Select a file")
        if path:self.vt_path.delete(0,"end");self.vt_path.insert(0,path)

    def _run_vt(self):
        path=self.vt_path.get().strip()
        if not path or not Path(path).is_file():messagebox.showinfo("Threat Intelligence","Choose an existing file.");return
        key=self.vt_key.get().strip()
        self.vt_result.delete("1.0","end");self.vt_result.insert("end","Calculating SHA-256 and checking reputation…")
        def worker():
            try:
                digest=file_sha256(path);result=lookup_hash(digest,key)
                self.after(0,lambda:self._show_vt_result(path,digest,result))
            except Exception as exc:self.after(0,lambda error=str(exc):self.vt_result.insert("end","\\n"+error))
        threading.Thread(target=worker,daemon=True).start()

    def _show_vt_result(self,path,digest,result):
        if not self.vt_result.winfo_exists():return
        self.vt_result.delete("1.0","end")
        self.vt_result.insert("end",f"File: {path}\\nSHA-256: {digest}\\nStatus: {result.get('status')}\\n")
        for key in ("malicious","suspicious","undetected","harmless","reputation","message","permalink"):
            if key in result:self.vt_result.insert("end",f"{key}: {result[key]}\\n")
        self.vt_result.insert("end","\\nA community detection count is not a definitive verdict. Review vendor names and context before acting.")
        add_event({"type":"virustotal_hash_lookup","sha256":digest,"status":result.get("status"),"malicious":result.get("malicious")})

    def _process_tree_page(self):
        self._header("Process Tree & DLL Inspector", "Parent/child relationships and best-effort loaded module inventory")
        bar=ctk.CTkFrame(self.main,fg_color="transparent");bar.grid(row=1,column=0,sticky="ew",pady=(82,8))
        ctk.CTkButton(bar,text="Refresh tree",fg_color=RED,command=self._load_process_tree).pack(side="left",padx=4)
        ctk.CTkButton(bar,text="Inspect loaded DLLs",command=self._inspect_process_modules).pack(side="left",padx=4)
        frame=ctk.CTkFrame(self.main,fg_color=PANEL,corner_radius=12);frame.grid_columnconfigure(0,weight=1);frame.grid_rowconfigure(0,weight=1)
        self.tree_processes=ttk.Treeview(frame,columns=("name","pid","ppid","user","status","path"),show="tree headings",selectmode="browse")
        self.tree_processes.heading("#0",text="PROCESS TREE");self.tree_processes.column("#0",width=210,minwidth=130)
        for col,label,width in (("name","PROCESS",150),("pid","PID",65),("ppid","PARENT PID",75),("user","USER",120),("status","STATUS",90),("path","EXECUTABLE",300)):
            self.tree_processes.heading(col,text=label);self.tree_processes.column(col,width=width,minwidth=55,anchor="w")
        self.tree_processes.grid(row=0,column=0,sticky="nsew")
        scroll=ttk.Scrollbar(frame,orient="vertical",command=self.tree_processes.yview);scroll.grid(row=0,column=1,sticky="ns");self.tree_processes.configure(yscrollcommand=scroll.set)
        frame.grid(row=2,column=0,sticky="nsew");self.main.grid_rowconfigure(2,weight=1)
        self.tree_details=ctk.CTkTextbox(self.main,fg_color=PANEL,height=110);self.tree_details.grid(row=3,column=0,sticky="ew",pady=8)
        self._load_process_tree()

    def _load_process_tree(self):
        if not hasattr(self,"tree_processes") or not self.tree_processes.winfo_exists():return
        rows=process_tree();self.process_tree_rows={str(r["pid"]):r for r in rows}
        children={}
        for row in rows:children.setdefault(row["ppid"],[]).append(row)
        pid_set={r["pid"] for r in rows}
        roots=[r for r in rows if r["ppid"] not in pid_set]
        for item in self.tree_processes.get_children():self.tree_processes.delete(item)
        def add(row,parent=""):
            pid=str(row["pid"])
            if self.tree_processes.exists(pid):return
            self.tree_processes.insert(parent,"end",iid=pid,text=row["name"],values=(row["name"],pid,row["ppid"],row["user"],row["status"],row["path"]))
            for child in sorted(children.get(row["pid"],[]),key=lambda x:x["name"].lower()):add(child,pid)
        for row in sorted(roots,key=lambda x:x["name"].lower()):add(row)
        self.tree_processes.bind("<<TreeviewSelect>>",lambda _e:self._show_process_tree_details())

    def _show_process_tree_details(self):
        sel=self.tree_processes.selection()
        if not sel:return
        row=self.process_tree_rows.get(sel[0],{})
        self.tree_details.delete("1.0","end")
        self.tree_details.insert("end",f"PID: {row.get('pid')} | Parent PID: {row.get('ppid')}\\nPath: {row.get('path')}\\nCommand: {row.get('command')}")

    def _inspect_process_modules(self):
        sel=self.tree_processes.selection()
        if not sel:messagebox.showinfo("DLL Inspector","Select a process first.");return
        rows,error=loaded_modules(int(sel[0]));self.tree_details.delete("1.0","end")
        if error:self.tree_details.insert("end","Module inspection unavailable: "+error+"\\n")
        for row in rows[:500]:self.tree_details.insert("end",f"{row['rss']/1048576:.1f} MB  {row['path']}\\n")
        if not rows and not error:self.tree_details.insert("end","No module paths exposed by this process.")

    def _dns_page(self):
        self._header("DNS Monitor", "Windows DNS client cache snapshot • not per-process packet capture or live network interception")
        bar=ctk.CTkFrame(self.main,fg_color="transparent");bar.grid(row=1,column=0,sticky="ew",pady=(82,8))
        ctk.CTkButton(bar,text="Refresh DNS cache",fg_color=RED,command=self._load_dns).pack(side="left")
        frame,self.dns_tree=self._table(self.main,("name","type","data","status","ttl"),{"name":"DOMAIN","type":"TYPE","data":"RECORD","status":"STATUS","ttl":"TTL"},{"name":240,"type":90,"data":220,"status":100,"ttl":80})
        frame.grid(row=2,column=0,sticky="nsew");self.main.grid_rowconfigure(2,weight=1);self._load_dns()

    def _load_dns(self):
        rows,error=dns_cache()
        for item in self.dns_tree.get_children():self.dns_tree.delete(item)
        for i,row in enumerate(rows):self.dns_tree.insert("","end",iid=str(i),values=(row.get("Entry") or row.get("Name",""),row.get("Type",""),row.get("Data",""),row.get("Status",""),row.get("TimeToLive","")))
        if error:self.dns_tree.insert("","end",values=("Unavailable","","",error,""))
        elif not rows:self.dns_tree.insert("","end",values=("DNS cache is empty","","","",""))

    def _scheduler_page(self):
        self._header("Scheduled Scans", "In-app scheduler runs only while DARKGUARD is open")
        panel=ctk.CTkFrame(self.main,fg_color=PANEL,corner_radius=14);panel.grid(row=1,column=0,sticky="new",pady=(82,12));panel.grid_columnconfigure(0,weight=1)
        config=load_schedule()
        self.schedule_folder=ctk.CTkEntry(panel,placeholder_text="Folder to scan");self.schedule_folder.insert(0,config.get("folder",str(Path.home())));self.schedule_folder.grid(row=0,column=0,sticky="ew",padx=14,pady=12)
        ctk.CTkButton(panel,text="Browse",command=self._browse_schedule).grid(row=0,column=1,padx=6)
        self.schedule_interval=ctk.CTkOptionMenu(panel,values=["6","12","24","48","168"]);self.schedule_interval.set(str(config.get("interval_hours",24)));self.schedule_interval.grid(row=1,column=0,sticky="w",padx=14,pady=8)
        self.schedule_enabled=ctk.CTkSwitch(panel,text="Enable scheduled scans");self.schedule_enabled.grid(row=2,column=0,sticky="w",padx=14,pady=8)
        if config.get("enabled"):self.schedule_enabled.select()
        ctk.CTkButton(panel,text="Save schedule",fg_color=RED,command=self._save_schedule).grid(row=3,column=0,sticky="w",padx=14,pady=14)
        ctk.CTkLabel(panel,text="The first scan occurs after the selected interval. The app must remain running; no hidden Windows task is created.",text_color=MUTED,wraplength=700).grid(row=4,column=0,sticky="w",padx=14,pady=(0,14))

    def _browse_schedule(self):
        p=filedialog.askdirectory(title="Choose scheduled scan folder")
        if p:self.schedule_folder.delete(0,"end");self.schedule_folder.insert(0,p)

    def _save_schedule(self):
        try:
            result=save_schedule(self.schedule_enabled.get()==1,int(self.schedule_interval.get()),self.schedule_folder.get().strip())
            messagebox.showinfo("Scheduled Scans",f"Schedule saved. Enabled: {result['enabled']}. DARKGUARD must remain open.")
        except Exception as exc:messagebox.showerror("Scheduled Scans",str(exc))

    def _reports_page(self):
        self._header("Security Reports", "Export local activity history as a standalone HTML report")
        panel=ctk.CTkFrame(self.main,fg_color=PANEL,corner_radius=14);panel.grid(row=1,column=0,sticky="new",pady=(82,12))
        ctk.CTkLabel(panel,text=f"{len(read_events(5000))} recent events available for export",text_color=MUTED).pack(anchor="w",padx=18,pady=16)
        ctk.CTkButton(panel,text="Export HTML report…",fg_color=RED,command=self._export_report).pack(anchor="w",padx=18,pady=(0,16))

    def _export_report(self):
        path=filedialog.asksaveasfilename(title="Save DARKGUARD report",defaultextension=".html",filetypes=[("HTML report","*.html")],initialfile="DARKGUARD-Report.html")
        if not path:return
        try:
            export_html_report(read_events(5000),path);messagebox.showinfo("Security Reports",f"Report saved:\\n{path}")
        except Exception as exc:messagebox.showerror("Security Reports",str(exc))

    def _updates_page(self):
        self._header("Updates", "Check GitHub releases • updates are downloaded only when you choose")
        panel=ctk.CTkFrame(self.main,fg_color=PANEL,corner_radius=14);panel.grid(row=1,column=0,sticky="new",pady=(82,12))
        self.update_result=ctk.CTkLabel(panel,text="Ready to check for a release.",text_color=MUTED,wraplength=700,justify="left");self.update_result.pack(anchor="w",padx=18,pady=16)
        ctk.CTkButton(panel,text="Check for updates",fg_color=RED,command=self._check_updates).pack(anchor="w",padx=18,pady=(0,12))
        ctk.CTkButton(panel,text="Open releases page",command=lambda:__import__("webbrowser").open("https://github.com/DMacYT/DARKGUARD/releases")).pack(anchor="w",padx=18,pady=(0,16))

    def _check_updates(self):
        self.update_result.configure(text="Checking GitHub…")
        def worker():
            result=latest_release()
            def done():
                if not self.update_result.winfo_exists():return
                if result.get("status")=="found":
                    text=f"Latest release: {result.get('name')} ({result.get('tag')})\\n"+ "Available installer assets: "+", ".join(a["name"] for a in result.get("assets",[]))
                    self.update_result.configure(text=text)
                    if result.get("url"):add_event({"type":"update_check","tag":result.get("tag"),"url":result.get("url")})
                else:self.update_result.configure(text=result.get("message","Update check failed"))
            self.after(0,done)
        threading.Thread(target=worker,daemon=True).start()

    def _realtime(self):
        self._header("Real-time watcher", "Experimental folder watcher — notifications only, not on-access protection.")
        panel=ctk.CTkFrame(self.main,fg_color=PANEL,corner_radius=14);panel.grid(row=1,column=0,sticky="new",pady=(82,15));panel.grid_columnconfigure(0,weight=1)
        self.watch_path=ctk.CTkEntry(panel,placeholder_text="Folder to monitor",width=500);self.watch_path.grid(row=0,column=0,padx=18,pady=18,sticky="ew")
        ctk.CTkButton(panel,text="Browse",command=self._browse_watch).grid(row=0,column=1,padx=8)
        ctk.CTkButton(panel,text="Start watcher",fg_color=RED,command=self._start_watch).grid(row=1,column=0,padx=18,pady=(0,18),sticky="w")
        ctk.CTkButton(panel,text="Stop watcher",command=self._stop_watch).grid(row=1,column=1,padx=8,pady=(0,18))
        self.watch_log=ctk.CTkTextbox(self.main,fg_color=PANEL);self.watch_log.grid(row=2,column=0,sticky="nsew",pady=10)
        self.watch_log.insert("end","Watcher is stopped. Choose a folder and start monitoring.\n")

    def _browse_watch(self):
        path=filedialog.askdirectory(title="Choose folder to monitor")
        if path:self.watch_path.delete(0,"end");self.watch_path.insert(0,path)

    def _start_watch(self):
        try:self.monitor.start(self.watch_path.get());self.watch_log.insert("end","Watcher started.\n")
        except Exception as exc:messagebox.showerror("Watcher error",str(exc))

    def _stop_watch(self):
        self.monitor.stop()
        if hasattr(self,"watch_log") and self.watch_log.winfo_exists():self.watch_log.insert("end","Watcher stopped.\n")

    def _monitor_alert(self,result):
        add_event({"type":"watcher_finding","finding":result})
        self.after(0,lambda:self._show_alert(result))

    def _show_alert(self,result):
        if hasattr(self,"watch_log") and self.watch_log.winfo_exists():self.watch_log.insert("end",f"[{result['status'].upper()}] {result['path']} — {result['reason']}\n")
        messagebox.showwarning("DARKGUARD finding",f"{result['status'].upper()}\n{result['path']}\n{result['reason']}\n\nReview this file; heuristic results can be false positives.")

    def _history(self):
        self._header("Activity history", "Local scan and monitoring events. Stored on this PC.")
        self.history_filter = ctk.CTkEntry(self.main, placeholder_text="Filter by event type or text…", height=38)
        self.history_filter.grid(row=1, column=0, sticky="ew", pady=(82, 8))
        box = ctk.CTkTextbox(self.main, fg_color=PANEL, corner_radius=12)
        box.grid(row=2, column=0, sticky="nsew", pady=(0, 10))
        controls = ctk.CTkFrame(self.main, fg_color="transparent")
        controls.grid(row=3, column=0, sticky="ew")
        ctk.CTkButton(controls, text="Refresh history", fg_color=RED,
                      command=lambda: self._load_history(box)).pack(side="left")
        self.history_count = ctk.CTkLabel(controls, text="Loading…", text_color=MUTED)
        self.history_count.pack(side="left", padx=14)
        self.history_events = []
        self._history_box = box
        self._history_page_token = getattr(self, "_history_page_token", 0) + 1
        self._history_filter_after = None
        self.history_filter.bind("<KeyRelease>", self._schedule_history_filter)
        self._load_history(box)

    def _schedule_history_filter(self, _event=None):
        pending = getattr(self, "_history_filter_after", None)
        if pending:
            try:
                self.after_cancel(pending)
            except Exception:
                pass
        self._history_filter_after = self.after(180, self._render_history)

    def _load_history(self, box):
        if not box.winfo_exists():
            return
        self._history_page_token = getattr(self, "_history_page_token", 0) + 1
        token = self._history_page_token
        self.history_count.configure(text="Loading history…")

        def worker():
            try:
                events = read_events(limit=300, max_bytes=2_000_000)
                error = None
            except Exception as exc:
                events = []
                error = str(exc)

            def finish():
                if token != getattr(self, "_history_page_token", None):
                    return
                if not box.winfo_exists():
                    return
                self.history_events = events
                self.history_count.configure(text="History unavailable" if error else f"{len(events)} recent events")
                self._render_history()

            try:
                self.after(0, finish)
            except RuntimeError:
                pass

        threading.Thread(target=worker, name="DARKGUARD-HistoryLoad", daemon=True).start()

    def _render_history(self):
        box = getattr(self, "_history_box", None)
        if box is None or not box.winfo_exists():
            return
        query = self.history_filter.get().strip().casefold() if hasattr(self, "history_filter") else ""
        events = getattr(self, "history_events", [])
        filtered = [event for event in events if query in str(event).casefold()]
        lines = []
        for event in filtered:
            lines.append(f"{event.get('timestamp', '')}  |  {event.get('type', 'event')}\n{event}\n")
        content = "\n".join(lines) if lines else "No matching activity events.\n"
        box.delete("1.0", "end")
        box.insert("1.0", content)
        if hasattr(self, "history_count") and self.history_count.winfo_exists():
            self.history_count.configure(text=f"{len(filtered)} / {len(events)} events")

    def on_close(self):
        self.monitor.stop();self.scheduler.stop();self.destroy()
