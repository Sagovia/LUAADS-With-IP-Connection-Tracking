#config_settings.py
import json
import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from Storage_Module.DatabaseManager import DatabaseManager
from Frontend.GUI_helper_functions import GUIHelperFunctions

BG = "#F2A900" #header / background 
CARD = "#E6A133" # first card color
CARD_LIGHT = "#F7C971" # second card color
TEXT_LIGHT = "#FFFFFF"    
TEXT_DARK = "#000000"








class ConfigSettings(tk.Frame):


    def save_config_to_db(self):
        newAnomalyThreshold : float = float(self.anomaly_threshold.get()) / 100.0
        self.db.configSet("anomalyThreshold", newAnomalyThreshold)

        newCycleInterval : int = int(self.cycle_interval.get())
        self.db.configSet("cycleInterval", newCycleInterval)

        log_paths_strings = [v.get().strip() for v in self.path_vars if v.get().strip()]
        current_paths = set(str(p)for p in self.db.getAllLogPathsToWatch())
        new_paths = set(p.strip() for p in log_paths_strings if p.strip())

        for curPath in new_paths - current_paths:
            self.db.addLogPathsToWatch(Path(curPath))

        for curPath in current_paths - new_paths:
            self.db.removePathFromLogsToWatch(Path(curPath))

    def create_configuration_settings_header(self):
        title_row = tk.Frame(self, bg=BG)
        title_row.pack(fill=tk.X, padx=20, pady=10)
        config_title = tk.Label(
            title_row,
            text="Configuration Settings",
            font=("Helvetica", 20, "bold"),
            bg=BG,
            fg=TEXT_LIGHT
        )
        config_title.pack()

    def create_threshold_adjusting_frame(self, content : tk.Frame):
        # Threshold Setting
        threshold_frame = tk.Frame(content, bg=CARD, bd=0, highlightthickness=0)
        threshold_frame.pack(fill=tk.X, pady=10)

        #Rounded corners
        tk.Frame(threshold_frame, bg=CARD, height=12).pack(fill=tk.X)
        inner1 = tk.Frame(threshold_frame, bg=CARD)
        inner1.pack(fill=tk.X, padx=20 , pady= (0, 10))

        tk.Label(
            inner1, 
            text="Anomaly Detection Threshold (%)", 
            font=("Helvetica", 14), 
            bg=CARD, 
            fg=TEXT_LIGHT
        ).pack(anchor=tk.W, pady=10)

        row1 = tk.Frame(inner1, bg=CARD)
        row1.pack(fill=tk.X, pady=10)


        tk.Label(
            row1, 
            text="Threshold Percentage:", 
            font=("Helvetica", 12), 
            bg=CARD, fg=TEXT_LIGHT
        ).pack(side=tk.LEFT, padx=5)


        def on_threshold_change(_=None):
            pct_label.config(text=f"Current Threshold: {self.db.getFromConfig("anomalyThreshold") * 100}%")

        scale = tk.Scale(
            row1, 
            from_=0, 
            to=100, 
            orient=tk.HORIZONTAL, 
            resolution=1,
            variable=self.anomaly_threshold, 
            command=on_threshold_change, 
            bg=CARD, 
            troughcolor="#ddd", 
            highlightthickness=0, 
            bd=0, 
            length=300
        )
        scale.pack(side=tk.LEFT, expand=True, fill=tk.X)

        pct_label = tk.Label(
            row1, 
            text=f"Current Threshold: {self.db.getFromConfig("anomalyThreshold") * 100}%", 
            font=("Helvetica", 12), 
            bg=CARD, 
            fg=TEXT_LIGHT
        )
        pct_label.pack(side=tk.LEFT, padx=5)

        tk.Label(
            inner1, 
            text="Logs with anomaly scores above the threshold will be flagged.",
            font=("Helvetica", 10), 
            bg=CARD, 
            fg=TEXT_LIGHT
        ) .pack(anchor=tk.W, pady=5)

    def create_interval_adjusting_frame(self, content : tk.Frame):
        cycle_frame = tk.Frame(
            content, 
            bg=CARD,
            bd=0,
            highlightthickness=0
        )
        cycle_frame.pack(fill=tk.X, pady=10)

        inner_cycle = tk.Frame(cycle_frame, bg=CARD)
        inner_cycle.pack(fill=tk.X, padx=20, pady=(0, 10))

        tk.Label(
            inner_cycle,
            text="Log Fetch Interval (seconds)",
            font=("Helvetica", 14),
            bg=CARD,
            fg=TEXT_LIGHT,
        ).pack(anchor=tk.W, pady=10)

        cycle_row = tk.Frame(inner_cycle, bg=CARD)
        cycle_row.pack(fill=tk.X, pady=5)

        tk.Label(
            cycle_row,
            text="Cycle Interval: ",
            font=("Helvetica", 12),
            bg=CARD,
            fg=TEXT_LIGHT,
        ).pack(side=tk.LEFT, padx=5)


        cycle_entry = tk.Entry(
            cycle_row,
            textvariable=self.cycle_interval,
            font=("Helvetica", 12),
            width=10,
        )
        cycle_entry.pack(side=tk.LEFT, padx=5)

        tk.Label(
            inner_cycle,
            text="How often the system fetches/parses new logs.",
            font=("Helvetica", 10),
            bg=CARD,
            fg=TEXT_LIGHT,
        ).pack(anchor=tk.W, pady=3)

    def create_file_selection_frame(self, content : tk.Frame):
        # Log Paths Setting
        files_frame = tk.Frame(content, bg=CARD_LIGHT, bd=0, highlightthickness=0)
        files_frame.pack(fill=tk.BOTH, expand=True)
        tk.Frame(files_frame, bg=CARD_LIGHT, height=12).pack(fill=tk.X)
        inner2 = tk.Frame(files_frame, bg=CARD_LIGHT)
        inner2.pack(fill=tk.BOTH, expand=True, padx=20 , pady= (0, 14))

        tk.Label(
            inner2,
            text="Log File Locations",
            font=("Helvetica", 14),
            bg=CARD_LIGHT,
            fg=TEXT_DARK
        ).pack(anchor=tk.W, pady=10)

        #Adds a row (entry + button) for log file path
        add_row = tk.Frame(inner2, bg=CARD_LIGHT)
        add_row.pack(fill=tk.X, pady=5)

        add_entry = tk.Entry(add_row, textvariable=self.new_path_var, font=("Helvetica", 12), width=80)
        add_entry.pack(side=tk.LEFT, padx=5, pady=5, expand=True, fill=tk.X)

        tk.Button(
            add_row,
            text="Browse",
            font=("Helvetica", 12),
            bg=CARD,
            fg=TEXT_LIGHT,
            relief=tk.FLAT,
            command=lambda: self.add_log_path(from_picker=True)
        ).pack(side=tk.LEFT, padx=5)

        log_paths = self.db.getAllLogPathsToWatch()

        self.path_vars = [tk.StringVar(value=p) for p in log_paths]
        self.paths_frame = tk.Frame(inner2, bg=CARD_LIGHT)
        self.paths_frame.pack(fill=tk.BOTH, expand= True, pady=10)

        self.rebuild_grid()

    def create_save_button(self, content : tk.Frame):
        btn_frame = tk.Frame(content, bg=BG)
        btn_frame.pack(fill=tk.X, pady=10)

        save_btn = tk.Button(
            btn_frame,
            text="Save Configuration",
            font=("Helvetica", 12),
            bg=CARD,
            fg=TEXT_LIGHT,
            relief=tk.FLAT,
            command=self.on_save
        )

        save_btn.pack(pady=5)

    def __init__(self, parent, controller=None, db: DatabaseManager | None = None):
        super().__init__(parent, bg=BG)
        self.controller = controller
        self.db = db

        self.cycle_interval = tk.IntVar(value=self.db.getFromConfig("cycleInterval"))
        self.anomaly_threshold = tk.IntVar(value=self.db.getFromConfig("anomalyThreshold"))
        self.new_path_var = tk.StringVar()
        self.path_vars = None # [tk.StringVar]
        
        GUIHelperFunctions.create_header(curPageSelf=self)
        GUIHelperFunctions.create_navigation_bar(curPageSelf=self, pageOfButtonToDisable="config")
        self.create_configuration_settings_header()
            
        content = tk.Frame(self, bg=BG)
        content.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        self.create_threshold_adjusting_frame(content=content)
        self.create_interval_adjusting_frame(content=content)
        self.create_file_selection_frame(content=content)
        self.create_save_button(content=content)
        GUIHelperFunctions.create_footer(curPageSelf=self)


        

    def on_save(self):
        self.save_config_to_db()
        messagebox.showinfo("Configuration Saved", "Configuration settings have been saved successfully.")




    def add_log_path(self, from_picker=False):
        path = self.new_path_var.get().strip()
        if from_picker or not path:
            picked = filedialog.askopenfilename(
                title="Select Log File",
                filetypes=[("Log Files", "*.log"), ("All Files", "*.*")]
            )
            if picked:
                path = picked
            else:
                return
        if path:
            self.path_vars.append(tk.StringVar(value=path))
            self.new_path_var.set("")
            self.rebuild_grid()



    def rebuild_grid(self):
        for widget in self.paths_frame.winfo_children():
            widget.destroy()

        for i, v in enumerate(self.path_vars):
            r, c = divmod(i, 2)  

            # Entry cell
            entry = tk.Frame(self.paths_frame, bg=CARD_LIGHT)         
            entry.grid(row=r, column=c*2, padx=5, pady=5, sticky="ew")
            entry.columnconfigure(0, weight=1)
            tk.Entry(entry, textvariable=v, font=("Helvetica", 12))\
                .grid(row=0, column=0, sticky="ew", padx=5, pady=5)

            # Remove button cell
            btn = tk.Frame(self.paths_frame, bg=CARD_LIGHT)          
            btn.grid(row=r, column=c*2+1, padx=5, pady=5)
            tk.Button(
                btn,
                text="Remove",
                font=("Helvetica", 12),
                bg="#FF4C4C",
                fg=TEXT_LIGHT,
                relief=tk.FLAT,
                command=lambda var=v: self.remove_log_path(var)        
            ).pack(padx=5, pady=5)

            self.paths_frame.columnconfigure(c*2, weight=1)


    #Removes a log path row
    def remove_log_path(self, var):
        self.path_vars = [x for x in self.path_vars if x is not var]
        self.rebuild_grid()

