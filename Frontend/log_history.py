#log_history.py
import json
import os

import sys
from inspect import getsourcefile
currentPath = os.path.abspath(getsourcefile(lambda:0))
currentDir = os.path.dirname(currentPath)
parentDir = currentDir[:currentDir.rfind(os.path.sep)]
grandparentDir = os.path.dirname(parentDir)
sys.path.insert(0, parentDir)
sys.path.insert(0, grandparentDir)


import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, Dict, Any
from Storage_Module.DatabaseManager import DatabaseManager
from Log_Parsing_Module.ParsedLog import ParsedLog
from Frontend.GUI_helper_functions import GUIHelperFunctions


#Color Scheme
BG = "#F2A900" #header / background 
CARD = "#E6A133" # first card color
CARD_LIGHT = "#F7C971" # second card color
TEXT_LIGHT = "#FFFFFF"    
TEXT_DARK = "#000000"
ANOMALY_BG = "#FBE3E4"
ANOMALY_FG = "#9B0000"
NORMAL_BG = "#FFFAF0"


# These are the columns for the table (lable, key)
# along with where the value comes from from the ParsedLog as a comment
COLUMNS = [
    ("Date / Time", "datetime"), # str(fields.get("timestamp"))
    ("Hostname", "host"), # fields.get("hostname")
    ("Log Type", "log_type"), # fields.get(log.path.name)
    ("Process Name", "process"), # fields.get("process")
    ("Process ID", "process_ID"), # fields.get("pid")
    ("Log Source / File Path", "source_path"), # str(log.path)
    ("Is Anomalous", "is_anomaly"), # curParsedLog.isAnomalous
    ("Time Fetched", "time_fetched"), # str(curParsedLog.timeFetched)
    ("message", "msg") # fields.get("msg")

    
]

# Takes in a string like "last hour", returns a tuple (startTime, endTime) referring to that time range
def timeframe_to_range(label: str) -> tuple[datetime, datetime]:
    now = datetime.now()
    mapping = {
        "Last hour": timedelta(hours=1),
        "Last 6 hours": timedelta(hours=6),
        "Last 12 hours": timedelta(hours=12),
        "Last 24 hours": timedelta(days=1),
        "Last 7 days": timedelta(days=7),

    }
    delta = mapping.get(label)
    if not delta:
        return None, None
    return now - delta, now

# Converts given string to a path
# for keywords like "all", "all logs", "all sources", returns None
# probably for use with DatabaseManager's retrieveParsedLogsByFilter() function
def resolve_source_path(selected: Optional[str]) -> Optional[Path]:
    if not selected or selected.strip().lower() in {'all', 'all logs', 'all sources'}:
        return None
    return Path(selected.strip())


def parsed_logs_to_rows(parsed_logs : list[ParsedLog]):
    rows = []
    for curParsedLog in parsed_logs:
        # get Fields dict from the parsedLogs
        fields : Dict[str : Any] = curParsedLog.fields 

        rows.append({
            "datetime": fields.get("timestamp"),
            "host": fields.get("hostname"),
            "log_type": curParsedLog.path.name,
            "message": fields.get("msg"),
            "process" : fields.get("process"),
            "process_ID" : fields.get("pid"),
            "source_path": str(curParsedLog.path),
            "is_anomaly": curParsedLog.isAnomalous,
            "time_fetched" : curParsedLog.timeFetched
        })
            
    return rows

#--------------UI---------------
class LogHistoryPage(tk.Frame):

    def create_toolbar(self) -> tk.Frame:
        toolbar = tk.Frame(self, bg=CARD); toolbar.pack(fill=tk.X, padx=20, pady=12)

        tk.Label(
            toolbar, 
            text="Timeframe: ", 
            font=("Helvetica", 12, "bold"), 
            bg=CARD, fg=TEXT_LIGHT
        ).pack(side=tk.LEFT, padx=(10,6))

        self.timeframe_current = tk.StringVar(value= "Last 24 hours")

        ttk.Combobox(
            toolbar, 
            textvariable=self.timeframe_current, 
            state="readonly",
            values=["Last hour", "Last 6 hours", "Last 12 hours", "Last 24 hours", "Last 7 days", "All time"],
            width=18
        ).pack(side=tk.LEFT, padx=14)
    
        tk.Label(
            toolbar, 
            text="Source: ", 
            font=("Helvetica", 12, "bold"), 
            bg=CARD, fg=TEXT_LIGHT
        ).pack(side=tk.LEFT, padx=(10,6))

        source_list = ["All Logs"] + self.LOG_SOURCE_PATHS
        self.source_var = tk.StringVar(value="All Logs")

        ttk.Combobox(
            toolbar,
            textvariable=self.source_var, 
            state="readonly", 
            values=source_list, width=32
        ).pack(side=tk.LEFT, padx=(0,14))

        tk.Label(
            toolbar, 
            text="View: ", 
            font=("Helvetica", 12, "bold"), 
            bg=CARD, fg=TEXT_LIGHT
        ).pack(side=tk.LEFT, padx=(10,6))

        self.view_var= tk.StringVar(value="All Logs")
        ttk.Combobox(
            toolbar, 
            textvariable=self.view_var, 
            state="readonly",
            values=["All Logs", "Anomaly Only", "Normal Only"], 
            width=16
        ).pack(side=tk.LEFT, padx=(0,14))

        return toolbar
    
    # Basically just shows which log colors mean what (like red means it's anomalous, for example)
    def create_log_color_legend(self, toolbar : tk.Frame):
        legend = tk.Frame(toolbar, bg=CARD)
        legend.pack(side=tk.RIGHT, padx=12)
        tk.Label(legend, text="Key:", bg=CARD, fg=TEXT_LIGHT, font=("Helvetica", 12, "bold")).pack(anchor="e")
        tk.Label(legend, text="Red: Anomaly Log", bg=CARD, fg="#C00000", font=("Helvetica", 11)).pack(anchor="e")
        tk.Label(legend, text="Black: Normal (Non-Anomaly) Log", bg=CARD, fg="#000000", font=("Helvetica", 11)).pack(anchor="e")

    def create_load_logs_button(self, toolbar : tk.Frame):
        self.small_nav(toolbar, "Load Logs", self.on_load_logs).pack(side=tk.RIGHT, padx=10)
        status = tk.Frame(self, bg=BG)
        status.pack(fill=tk.X, padx=20, pady=(4,0))
        self.status_label = tk.Label(status, text="Ready", font=("Helvetica", 11, "italic"), bg=BG, fg=TEXT_LIGHT)
        self.status_label.pack(side=tk.LEFT)
    
    def create_log_table(self):
        table_wrap = tk.Frame(self, bg=BG)
        table_wrap.pack(fill=tk.BOTH, expand=True, padx=20, pady=12)
        col_ids = [lbl for (lbl, _) in COLUMNS]
        self.tree = ttk.Treeview(table_wrap, columns=col_ids, show="headings", selectmode="browse")
        for lbl, key in COLUMNS:
            self.tree.heading(lbl, text=lbl)
            width=140
            if lbl in ("Message/Command", "Log Source / File Path"): width=320
            if lbl in ("SessionID", "Anomaly Score"): width=120
            self.tree.column(lbl, width=width, anchor=tk.W)

        vsb = ttk.Scrollbar(table_wrap, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(table_wrap, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscroll=vsb.set, xscroll=hsb.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        table_wrap.rowconfigure(0, weight=1)
        table_wrap.columnconfigure(0, weight=1)

        #Alternating backgrounds
        self.tree.tag_configure("odd",  background="#FDF1D2")  
        self.tree.tag_configure("even", background="#F7D89C") 
        #Text color tags 
        self.tree.tag_configure("anomaly_text", foreground="#C00000") 
        self.tree.tag_configure("normal_text",  foreground="#000000")  

        #Table style
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Treeview",
            background="#F8E1B0",
            fieldbackground="#F8E1B0",
            rowheight=28,
            font=("Helvetica", 11)
        )
        style.map("Treeview", background=[("selected", "#FFE08A")])
        style.configure(
            "Treeview.Heading",
            background=CARD,
            foreground=TEXT_LIGHT,
            font=("Helvetica", 12, "bold")
        )

    def on_load_logs(self):
        try:
            label = self.timeframe_current.get()
            startTime, endTime = timeframe_to_range(label)

            source_text = self.source_var.get()
            sourcePath = resolve_source_path(source_text)

            
            view = self.view_var.get()

            want_anoms = None
            if view == "Anomaly Only":
                want_anoms = True
            elif view == "Normal Only":
                want_anoms = False

            parsed = self.db.retrieveParsedLogsByFilter(source=sourcePath, startTime=startTime, endTime=endTime, isAnomalous=want_anoms)
            rows = parsed_logs_to_rows(parsed)
            self.fill_treeview(rows)

            self.status_label.config(
            text=f"Loaded {len(rows)} logs * Threshold={int(self.ANOMALY_THRESHOLD_PCT*100)}%"
            )
        except Exception as e:
            messagebox.showerror("Load Failed", str(e))

    def small_nav(self, parent, text, cmd):
        wrap = tk.Frame(parent, bg=CARD)
        b = tk.Button(
            wrap, 
            text=text, 
            command=cmd, 
            font=("Helvetica", 13),
            bg="white",
            fg=BG, relief=tk.FLAT, 
            bd=0, 
            padx=24, 
            pady=8, 
            cursor="hand2",
            activebackground="#f7f7f7", 
            activeforeground=BG
        )
        b.pack()
        tk.Frame(wrap, bg="black", height=2).pack(fill=tk.X, pady=(2,0))
        return wrap


        #Columns for the log history table
        '''
        ("Date / Time", "datetime"),
        ("Hostname", "host"),
        ("Log Type", "log_type"),
        ("Process Name", "process"),
        ("Process ID", "process_ID"),
        ("Log Source / File Path", "source_path"),
        ("Is Anomalous", "is_anomaly"),
        ("Time Fetched", "time_fetched"),
        ("message", "msg")
        '''

    def clear_current_rows(self):
        for iid in self.tree.get_children():
            self.tree.delete(iid)
    
    def fill_treeview(self, rows):
        self.clear_current_rows()

        for rowIndex, row in enumerate(rows):
            dt = row["datetime"]
            display = [
            dt.strftime("%m/%d/%y %H:%M:%S") if isinstance(dt, datetime) else "",
            row["host"],
            row["log_type"],
            row["process"],
            row["process_ID"],
            row["source_path"],
            row["is_anomaly"],
            row["time_fetched"],
            row["message"],
        ]
            stripe_tag = "odd" if (rowIndex % 2 == 0) else "even"
            text_tag   = "anomaly_text" if row.get("is_anomaly") else "normal_text"
            self.tree.insert("", "end", values=display, tags=(stripe_tag, text_tag))


    def __init__(self, parent, controller=None, db : DatabaseManager =None):
        super().__init__(parent, bg=BG)
        self.controller = controller
        self.db = db

        self.LOG_SOURCE_PATHS = [str(path) for path in db.getAllLogPathsToWatch()]
        self.ANOMALY_THRESHOLD_PCT = db.getFromConfig("anomalyThreshold")

        GUIHelperFunctions.create_header(curPageSelf=self)
        GUIHelperFunctions.create_navigation_bar(curPageSelf=self, pageOfButtonToDisable="log_history")
        toolbar : tk.Frame = self.create_toolbar()
        self.create_log_color_legend(toolbar=toolbar)
        self.create_load_logs_button(toolbar=toolbar)
        self.create_log_table()
        GUIHelperFunctions.create_footer(curPageSelf=self)

                
