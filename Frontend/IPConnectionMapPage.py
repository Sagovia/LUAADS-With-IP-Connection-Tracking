'''
1) Core.py will start the Daemon for the IP connection tracking
2 In the parent thread, upon instantiation, call webview.start() (which internally calls Tkinter's mainloop to render everything)
3) Need to create the Tkinter GUI
4) use webview to embed an HTML page within the GUI (This will be for our Leaflet map)
5) While GUI is up, create a thread which polls every 1 sec for any new entries within the IPConnectionData table 
    - Whenever any new connections detected, call a JavaScript function on the webview to animate an arc on the map


'''
import tkinter as tk
from Storage_Module.DatabaseManager import DatabaseManager
import webview
from pathlib import Path
from Frontend.GUI_helper_functions import GUIHelperFunctions
from datetime import datetime, timedelta
from Log_Parsing_Module.ParsedLog import ParsedLog
import time
import threading
from Storage_Module.DatabaseManager import DatabaseManager

BG = "#F2A900" #header / background
CARD = "#E6A133" # first card color 
TEXT_LIGHT = "#FFFFFF"    

MAP_EMBED_HTML = Path(__file__).parent / "mapEmbed.html"

class IPConnectionMapPage(tk.Frame):
    def __init__(self, parent, controller=None, db : DatabaseManager = None):
        super().__init__(parent, bg=BG)
        self.controller = controller
        self.db = db
        GUIHelperFunctions.create_header(curPageSelf=self)
        GUIHelperFunctions.create_navigation_bar(curPageSelf=self, pageOfButtonToDisable="IPConnectionMap")
        self.create_open_map_button()
        # self.createHTMLMapEmbed()
        GUIHelperFunctions.create_footer(curPageSelf=self)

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

    def create_open_map_button(self):
        self.small_nav(self, "Open Live Map", self.on_open_map_button_press).pack(side=tk.TOP, padx=10)

    def on_open_map_button_press(self):
        self.createHTMLMapEmbed()
    

    def createHTMLMapEmbed(self):
        webviewWindow = webview.create_window(
            "IP Connection Map",
            str(MAP_EMBED_HTML),
            width=1200, #change height, width later
            height=800,
        )
        databaseConnectionString = self.db.connectionStr
        IPConnectionTrackingThread = threading.Thread(target=startIPConnectionTracking, args=(webviewWindow, databaseConnectionString), daemon=True)
        IPConnectionTrackingThread.start()

        webview.start(gui="tkinter", debug=True)



def startIPConnectionTracking(mapWindow, dbConnectionString):
    while(True):
        oneIPConnectionPollingCycle(mapWindow=mapWindow, dbConnectionString=dbConnectionString)
        time.sleep(5)

def oneIPConnectionPollingCycle(mapWindow, dbConnectionString):
    db = DatabaseManager(connectionStr=dbConnectionString)
    now = datetime.now()
    startTime = now- timedelta(seconds=5)
    endTime = now
    newIPConnections : list[ParsedLog]= db.retrieveParsedLogsByFilter(startTime=startTime, endTime=endTime, tableSelection="IPConnectionData")
    userLatitude = 33.753 # TODO Make this dynamic later
    userLongitude = -84.386


    for newConnection in newIPConnections:
        remoteConnLongitude = float(newConnection.fields["longitude"])
        remoteConnLatitude = float(newConnection.fields["latitude"])

        remoteIP = str(newConnection.fields["remoteIPAddress"])
        localPort = str(newConnection.fields["localPort"])
        remotePort = str(newConnection.fields["remotePort"])
        processID = str(newConnection.fields["pid"])
        isOutgoing = str(newConnection.fields["isOutgoing"])
        # function drawArc(latitude1, longitude1, latitude2, longitude2, remoteIP, localPort, remotePort, processName)
        JavaScriptDrawFunctionCall = f"drawArc({userLatitude}, {userLongitude}, {remoteConnLatitude}, {remoteConnLongitude}, \"{remoteIP}\", {localPort}, {remotePort}, {processID}, \"{isOutgoing}\")"
        print(JavaScriptDrawFunctionCall)
        mapWindow.evaluate_js(JavaScriptDrawFunctionCall)




