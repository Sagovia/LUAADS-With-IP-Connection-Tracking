# home_page.py
import os
import json

import sys
from inspect import getsourcefile
currentPath = os.path.abspath(getsourcefile(lambda:0))
currentDir = os.path.dirname(currentPath)
parentDir = currentDir[:currentDir.rfind(os.path.sep)]
grandparentDir = os.path.dirname(parentDir)
sys.path.insert(0, parentDir)
sys.path.insert(0, grandparentDir)


import sqlite3
import tkinter as tk
from pathlib import Path
from tkinter import ttk
from datetime import datetime, timedelta
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from Storage_Module.DatabaseManager import DatabaseManager
from Log_Parsing_Module.ParsedLog import ParsedLog
from Log_Collection_Module.LogManager import LogManager
from Frontend.GUI_helper_functions import GUIHelperFunctions

BG = "#F2A900"

class HomePageDashboard(tk.Frame):

    def create_running_status_indicator(self) -> tk.Frame:
        status = tk.Frame(self, bg=BG)
        status.pack(pady=10, fill=tk.X, padx=20)

        tk.Label(
            status, text="Running Status: Active", #TODO Make the active status actually check for status
            font=("Helvetica", 14), bg=BG, fg="white"
        ).pack(side=tk.LEFT, padx=10)

        tog = tk.Canvas(status, width=70, height=30, bg=BG, highlightthickness=0)
        tog.pack(side=tk.LEFT, padx=20)
        tog.create_oval(5, 5, 25, 25, fill="limegreen", outline="")
        tog.create_text(45, 15, text="ON", fill="white", font=("Helvetica", 10, "bold"))
        return status

    def create_timeframe_selection_dropdown(self, status : tk.Frame):
        current_timeframe : str = self.selected_timeframe.get()
        self.timeframe_label = tk.Label(
            status, text=f"Timeframe: {current_timeframe}",
            font=("Helvetica", 14), bg=BG, fg="white"
        )
        self.timeframe_label.pack(side=tk.RIGHT, padx=10)
 
        ttk.Combobox(
            status,
            values=["Last hour", "Last 6 hours", "Last 12 hours", "Last 24 hours", "Last 7 days"],
            state="readonly",
            textvariable=self.selected_timeframe
        ).pack(side=tk.RIGHT, padx=10)

    def on_timeframe_selection_dropdown_change(self, *args):
        current_timeframe : str = self.selected_timeframe.get()
        self.timeframe_label.config(text=f"Timeframe: {current_timeframe}")
        self.update_summary_stats()
        
    def update_summary_stats(self):
        current_timeframe : str = self.selected_timeframe.get()
        startTime, endTime = self.timeframe_to_range(current_timeframe)
        logs_24h, anoms_24h = self._get_summary_from_sqlite(startTime=startTime, endTime=endTime)
        self.log_count_label.config(text=f"Logs Analyzed in the Past {current_timeframe}: {logs_24h}")
        self.anoms_count_label.config(text=f"Anomalies Detected in the Past {current_timeframe}: {anoms_24h}")

        

    # TODO, make it work with timeframe selector properly
    def create_summary_stats(self):
        summary = tk.Frame(self, bg=BG)
        summary.pack(pady=10, fill=tk.X, padx=20)
        current_timeframe : str = self.selected_timeframe.get()
        startTime, endTime = self.timeframe_to_range(current_timeframe)
        logs_24h, anoms_24h = self._get_summary_from_sqlite(startTime=startTime, endTime=endTime)

        self.log_count_label = tk.Label(
            summary,
            text=f"Logs Analyzed in the Past 24 Hours: {logs_24h}",
            font=("Helvetica", 18, "bold"), bg=BG, fg="white"
        )
        self.log_count_label.pack(pady=10)

        self.anoms_count_label = tk.Label(
            summary,
            text=f"Anomalies Detected in the Past 24 Hours: {anoms_24h}",
            font=("Helvetica", 18, "bold"), bg=BG, fg="red"
        )
        self.anoms_count_label.pack(pady=10)

    def create_charts(self):
        charts = tk.Frame(self, bg=BG)
        charts.pack(pady=10, fill=tk.BOTH, expand=True, padx=20)

        fig = Figure(figsize=(10, 4), dpi=100)

        # Line chart (last 7 days anomalies)
        dates, anoms_per_day = self._get_last_7_days_anomalies_from_sqlite()
        ax1 = fig.add_subplot(121)
        if not dates:
            dates = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
            anoms_per_day = [0] * 7
        ax1.plot(dates, anoms_per_day, marker="o", color="dodgerblue")
        ax1.set_title("Anomalies Over the last 7 Days")
        ax1.set_xlabel("Date")
        ax1.set_ylabel("Number of Anomalies")
        ax1.grid(True, linestyle="--", alpha=0.6)

        # Bar chart (top event types last 24h)
        labels, counts = self._get_top_event_types_from_sqlite()
        if not labels:
            labels, counts = ["Login Failures", "Unauthorized", "System", "Suspicious"], [0, 0, 0, 0]
        ax2 = fig.add_subplot(122)
        ax2.bar(labels, counts, color="dodgerblue")
        ax2.set_title("Log Types Analyzed (Last 24h)")
        ax2.tick_params(axis="x", rotation=15)
        ax2.set_ylabel("Count")

        canvas = FigureCanvasTkAgg(fig, master=charts)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    # returns (totalLogslast24hrs, totalAnomalieslast24hrs)
    def _get_summary_from_sqlite(self, startTime : datetime, endTime : datetime) -> tuple[int, int]:
        totalLogs = len(self.db.retrieveParsedLogsByFilter(source=None, startTime=startTime, endTime=endTime, isAnomalous=None))
        numAnomLogs = len(self.db.retrieveParsedLogsByFilter(source=None, startTime=startTime, endTime=endTime, isAnomalous=True))
        return totalLogs, numAnomLogs

    # returns (dayAsString, numAnomaliesThatDay)
    def _get_last_7_days_anomalies_from_sqlite(self) -> tuple[str, int]:
        todayTime = datetime.now().date() + timedelta(days=1)
        days = []
        anomalies = []
        for i in range(0, 7):
            endTime = todayTime - timedelta(days=i)
            startTime = todayTime - timedelta(days=(i+1))
            numAnomaliesForDay = len(self.db.retrieveParsedLogsByFilter(source=None, startTime=startTime, endTime=endTime, isAnomalous=True))
            days.append((startTime - timedelta(days=1)).strftime("%m-%d"))
            anomalies.append(numAnomaliesForDay)
    

        return days[::-1], anomalies[::-1]

    # TODO, maybe consider changing to count by process instead of log type later 
    def _get_top_event_types_from_sqlite(self):
        logPathsToWatch : list[Path] = self.db.getAllLogPathsToWatch()
        names = []
        counts = []

        for curIndex in range(0, len(logPathsToWatch)):
            curLogPath : Path = logPathsToWatch[curIndex]
            numLogsOfType : int = len(self.db.retrieveParsedLogsByFilter(source=curLogPath))
            names.append(curLogPath.name)
            counts.append(numLogsOfType)
        
        return names, counts

    # Takes in a string like "last hour", returns a tuple (startTime, endTime) referring to that time range
    def timeframe_to_range(self, label: str) -> tuple[datetime, datetime]:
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

    def __init__(self, parent, controller=None, db : DatabaseManager =None):
        super().__init__(parent, bg=BG)
        self.controller = controller
        self.db = db

        # Variables to watch
        self.selected_timeframe = tk.StringVar(value="Last 24 hours") 

        # Create GUI pieces
        GUIHelperFunctions.create_header(curPageSelf=self)
        GUIHelperFunctions.create_navigation_bar(curPageSelf=self, pageOfButtonToDisable="homepage")
        statusFrame : tk.Frame = self.create_running_status_indicator()
        self.create_timeframe_selection_dropdown(status=statusFrame)
        self.create_summary_stats()
        self.create_charts()
        GUIHelperFunctions.create_footer(curPageSelf=self)

        # Watch for events on variables
        self.selected_timeframe.trace_add("write", self.on_timeframe_selection_dropdown_change)