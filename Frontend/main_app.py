#main_app.py

import sys
import os
from inspect import getsourcefile
currentPath = os.path.abspath(getsourcefile(lambda:0))
currentDir = os.path.dirname(currentPath)
parentDir = currentDir[:currentDir.rfind(os.path.sep)]
grandparentDir = os.path.dirname(parentDir)
sys.path.insert(0, parentDir)
sys.path.insert(0, grandparentDir)

import tkinter as tk
from Frontend.home_page import HomePageDashboard
from Frontend.log_history import LogHistoryPage
from Frontend.config_settings import ConfigSettings
from Frontend.IPConnectionMapPage import IPConnectionMapPage
from Storage_Module.DatabaseManager import DatabaseManager

BG = "#F2A900" #header / background 

# subclass of Tk
class App(tk.Tk):
    def __init__(self, aDatabaseManager):
        super().__init__()
        self.title("Linux User Account Anomaly Detection")
        self.geometry("1200x800")
        self.configure(bg=BG)

        self.db = aDatabaseManager

        container = tk.Frame(self, bg=BG)
        container.pack(fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.startGUI(container)


    def startGUI(self, container : tk.Frame):
        self.frames = {}

        for PageClass in (HomePageDashboard, LogHistoryPage, ConfigSettings, IPConnectionMapPage):
            name = PageClass.__name__
            frame = PageClass(
                parent=container,
                controller=self,
                db=self.db
            )
            self.frames[name] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame("HomePageDashboard")



    def show_frame(self, page_name: str):
        frame = self.frames[page_name]
        frame.tkraise()

    


