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

# needs to be overriden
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
    
    # needs to be overriden
    def on_load_logs(self):
        try:
            label = self.timeframe_current.get()
            startTime, endTime = GUIHelperFunctions.timeframe_to_range(label)

            source_text = self.source_var.get()
            sourcePath = GUIHelperFunctions.resolve_source_path(source_text)

            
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

    #needs to be overriden
    def fill_treeview(self, rows):
        GUIHelperFunctions.clear_current_rows(curPageSelf=self)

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

        toolbar : tk.Frame = GUIHelperFunctions.create_toolbar(curPageSelf=self)
        GUIHelperFunctions.create_log_color_legend(toolbar=toolbar)
        GUIHelperFunctions.create_load_logs_button(parent=self, toolbar=toolbar)
        GUIHelperFunctions.create_log_table(curPageSelf=self, COLUMNS=COLUMNS)

        
        GUIHelperFunctions.create_footer(curPageSelf=self)

                
