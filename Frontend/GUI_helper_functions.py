import tkinter as tk
from datetime import datetime, timedelta
from tkinter import ttk, messagebox
from typing import Optional, Dict, Any
from pathlib import Path
APP_TITLE = "Linux User Account Anomaly Detection"

#Color Scheme
BG = "#F2A900" #header / background 
CARD = "#E6A133" # first card color
CARD_LIGHT = "#F7C971" # second card color
TEXT_LIGHT = "#FFFFFF"    
TEXT_DARK = "#000000"
ANOMALY_BG = "#FBE3E4"
ANOMALY_FG = "#9B0000"
NORMAL_BG = "#FFFAF0"
class GUIHelperFunctions:
    # Code to be reused among the various pages goes here
    @staticmethod
    def create_navigation_bar(curPageSelf, pageOfButtonToDisable : str) -> tk.Frame:
        nav_frame = tk.Frame(curPageSelf, bg=BG) 
        

        homePageButton = tk.Button(
            nav_frame, 
            text="Home Page", 
            font=("Helvetica", 14), 
            bg="white", 
            fg=BG, 
            padx=20, 
            pady=10,
            relief=tk.FLAT,
            command=(lambda: curPageSelf.controller.show_frame("HomePageDashboard")) if curPageSelf.controller else None
        )
        homePageButton.pack(side=tk.LEFT, padx=10)

        logHistoryButton = tk.Button(
            nav_frame, 
            text="Log History", 
            font=("Helvetica", 14), 
            bg="white", 
            fg=BG, 
            padx=20, 
            pady=10,
            relief=tk.FLAT,
            command=(lambda: curPageSelf.controller.show_frame("LogHistoryPage")) if curPageSelf.controller else None
        )
        logHistoryButton.pack(side=tk.LEFT, padx=10)

        configurationSettingsButton = tk.Button(
            nav_frame, 
            text="Configuration Settings", 
            font=("Helvetica", 14), 
            bg="white", 
            fg=BG, 
            padx=20, 
            pady=10,
            relief=tk.FLAT,
            command=(lambda: curPageSelf.controller.show_frame("ConfigSettings")) if curPageSelf.controller else None
        )
        configurationSettingsButton.pack(side=tk.LEFT, padx=10)

        IPConnectionMapButton = tk.Button(
            nav_frame, 
            text="IP Connection Map", 
            font=("Helvetica", 14), 
            bg="white", 
            fg=BG, 
            padx=20, 
            pady=10,
            relief=tk.FLAT,
            command=(lambda: curPageSelf.controller.show_frame("IPConnectionMapPage")) if curPageSelf.controller else None
        )
        IPConnectionMapButton.pack(side=tk.LEFT, padx=10)

        if(pageOfButtonToDisable == "log_history"):
            logHistoryButton.config(state="disabled")
        elif(pageOfButtonToDisable == "homepage"):
            homePageButton.config(state="disabled")
        elif(pageOfButtonToDisable == "config"):
            configurationSettingsButton.config(state="disabled")
        elif(pageOfButtonToDisable == "IPConnectionMap"):
            IPConnectionMapButton.config(state="disabled")
        #elif(pageOfButtonToDisable == "PortTracker"):
        #    configurationSettingsButton.config(state="disabled")

        nav_frame.pack(pady=10)
        return nav_frame

    @staticmethod
    def create_footer(curPageSelf):
        footer = tk.Label(
            curPageSelf,
            text="© 2025 Linux User Account Anomaly Detection",
            font=("Helvetica", 10),
            bg=BG,
            fg=TEXT_LIGHT
        )
        footer.pack(pady=10)

    @staticmethod
    def create_header(curPageSelf):
        tk.Label(curPageSelf, text=APP_TITLE, font=("Helvetica", 26,"bold"), bg=BG, fg=TEXT_LIGHT).pack(pady=18)

    # Takes in a string like "last hour", returns a tuple (startTime, endTime) referring to that time range
    @staticmethod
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
    @staticmethod
    def resolve_source_path(selected: Optional[str]) -> Optional[Path]:
        if not selected or selected.strip().lower() in {'all', 'all logs', 'all sources'}:
            return None
        return Path(selected.strip())

    @staticmethod
    def small_nav(parent, text, cmd):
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

    @staticmethod
    def create_load_logs_button(parent, toolbar : tk.Frame):
        GUIHelperFunctions.small_nav(toolbar, "Load Logs", parent.on_load_logs).pack(side=tk.RIGHT, padx=10)
        status = tk.Frame(parent, bg=BG)
        status.pack(fill=tk.X, padx=20, pady=(4,0))
        parent.status_label = tk.Label(status, text="Ready", font=("Helvetica", 11, "italic"), bg=BG, fg=TEXT_LIGHT)
        parent.status_label.pack(side=tk.LEFT)

    # Basically just shows which log colors mean what (like red means it's anomalous, for example)
    @staticmethod
    def create_log_color_legend(toolbar : tk.Frame):
        legend = tk.Frame(toolbar, bg=CARD)
        legend.pack(side=tk.RIGHT, padx=12)
        tk.Label(legend, text="Key:", bg=CARD, fg=TEXT_LIGHT, font=("Helvetica", 12, "bold")).pack(anchor="e")
        tk.Label(legend, text="Red: Anomaly Log", bg=CARD, fg="#C00000", font=("Helvetica", 11)).pack(anchor="e")
        tk.Label(legend, text="Black: Normal (Non-Anomaly) Log", bg=CARD, fg="#000000", font=("Helvetica", 11)).pack(anchor="e")

    @staticmethod
    def create_log_table(curPageSelf, COLUMNS):
        table_wrap = tk.Frame(curPageSelf, bg=BG)
        table_wrap.pack(fill=tk.BOTH, expand=True, padx=20, pady=12)
        col_ids = [lbl for (lbl, _) in COLUMNS]
        curPageSelf.tree = ttk.Treeview(table_wrap, columns=col_ids, show="headings", selectmode="browse")
        for lbl, key in COLUMNS:
            curPageSelf.tree.heading(lbl, text=lbl)
            width=140
            if lbl in ("Message/Command", "Log Source / File Path"): width=320
            if lbl in ("SessionID", "Anomaly Score"): width=120
            curPageSelf.tree.column(lbl, width=width, anchor=tk.W)

        vsb = ttk.Scrollbar(table_wrap, orient="vertical", command=curPageSelf.tree.yview)
        hsb = ttk.Scrollbar(table_wrap, orient="horizontal", command=curPageSelf.tree.xview)
        curPageSelf.tree.configure(yscroll=vsb.set, xscroll=hsb.set)
        curPageSelf.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        table_wrap.rowconfigure(0, weight=1)
        table_wrap.columnconfigure(0, weight=1)

        #Alternating backgrounds
        curPageSelf.tree.tag_configure("odd",  background="#FDF1D2")  
        curPageSelf.tree.tag_configure("even", background="#F7D89C") 
        #Text color tags 
        curPageSelf.tree.tag_configure("anomaly_text", foreground="#C00000") 
        curPageSelf.tree.tag_configure("normal_text",  foreground="#000000")  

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

    @staticmethod
    def create_toolbar(curPageSelf) -> tk.Frame:
        toolbar = tk.Frame(curPageSelf, bg=CARD); toolbar.pack(fill=tk.X, padx=20, pady=12)

        tk.Label(
            toolbar, 
            text="Timeframe: ", 
            font=("Helvetica", 12, "bold"), 
            bg=CARD, fg=TEXT_LIGHT
        ).pack(side=tk.LEFT, padx=(10,6))

        curPageSelf.timeframe_current = tk.StringVar(value= "Last 24 hours")

        ttk.Combobox(
            toolbar, 
            textvariable=curPageSelf.timeframe_current, 
            state="readonly",
            values=["Last hour", "Last 6 hours", "Last 12 hours", "Last 24 hours", "Last 7 days", "All time"],
            width=18
        ).pack(side=tk.LEFT, padx=14)

        isLogHistoryPage : bool = str(type(curPageSelf)) == "<class \'Frontend.log_history.LogHistoryPage\'>"

        # branch here
        if(isLogHistoryPage):
            tk.Label(
                toolbar, 
                text="Source: ", 
                font=("Helvetica", 12, "bold"), 
                bg=CARD, fg=TEXT_LIGHT
            ).pack(side=tk.LEFT, padx=(10,6))

            source_list = ["All Logs"] + curPageSelf.LOG_SOURCE_PATHS
            curPageSelf.source_var = tk.StringVar(value="All Logs")

            ttk.Combobox(
                toolbar,
                textvariable=curPageSelf.source_var, 
                state="readonly", 
                values=source_list, width=32
            ).pack(side=tk.LEFT, padx=(0,14))

        tk.Label(
            toolbar, 
            text="View: ", 
            font=("Helvetica", 12, "bold"), 
            bg=CARD, fg=TEXT_LIGHT
        ).pack(side=tk.LEFT, padx=(10,6))

        curPageSelf.view_var= tk.StringVar(value="All Logs")
        ttk.Combobox(
            toolbar, 
            textvariable=curPageSelf.view_var, 
            state="readonly",
            values=["All Logs", "Anomaly Only", "Normal Only"], 
            width=16
        ).pack(side=tk.LEFT, padx=(0,14))

        return toolbar

    @staticmethod
    def clear_current_rows(curPageSelf):
        for iid in curPageSelf.tree.get_children():
            curPageSelf.tree.delete(iid)
