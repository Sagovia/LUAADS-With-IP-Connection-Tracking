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
from tkinter import ttk, messagebox
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

BG = "#F2A900" #header / background
CARD = "#E6A133" # first card color 
TEXT_LIGHT = "#FFFFFF"    

MAP_EMBED_HTML = Path(__file__).parent / "mapEmbed.html"

# These are the columns for the table (lable, key)
# along with where the value comes from from the ParsedLog as a comment
COLUMNS = [
    ("Date / Time", "datetime"), # str(fields.get("timestamp"))
    ("Remote IP Address", "remoteIP"), # str(fields.get("remoteIPAddress"))
    ("Local Port", "localPort"), # fields.get("localPort")
    ("remotePort", "remotePort"), # fields.get("remotePort")
    ("Process ID", "process_ID"), # fields.get("pid")
    ("Process Name", "processName"),
    ("Is Outgoing", "isOutgoing"), # # str(fields.get("isOutgoing"))
    ("Is Anomalous", "is_anomaly"), # curParsedLog.isAnomalous
    ("City", "city"), # fields.get("city")
    ("Country", "country") # fields.get("country") 
]

# overriden
def parsed_logs_to_rows(parsed_logs : list[ParsedLog]):
    rows = []
    for curParsedLog in parsed_logs:
        # get Fields dict from the parsedLogs
        fields : Dict[str : Any] = curParsedLog.fields 

        rows.append({
            "datetime": fields.get("timestamp"),
            "remoteIP": fields.get("remoteIPAddress"),
            "localPort": fields.get("localPort"),
            "remotePort": fields.get("remotePort"),
            "process_ID" : fields.get("pid"),
            "processName" : fields.get("processName"),
            "isOutgoing": str(fields.get("isOutgoing")),
            "is_anomaly": curParsedLog.isAnomalous,
            "city" : fields.get("city"),
            "country" : fields.get("country")
        })
            
    return rows

class IPConnectionMapPage(tk.Frame):
    def __init__(self, parent, controller=None, db : DatabaseManager = None):
        super().__init__(parent, bg=BG)
        self.controller = controller
        self.db = db
        GUIHelperFunctions.create_header(curPageSelf=self)
        GUIHelperFunctions.create_navigation_bar(curPageSelf=self, pageOfButtonToDisable="IPConnectionMap")
        self.create_open_map_button()
        self.create_port_frequency_chart_button()

        self.createTable()


        GUIHelperFunctions.create_footer(curPageSelf=self)

    def create_open_map_button(self):
        GUIHelperFunctions.small_nav(self, "Open Live Map", self.on_open_map_button_press).pack(side=tk.TOP, padx=10)

    def create_port_frequency_chart_button(self):
        GUIHelperFunctions.small_nav(self, "Port Frequency Chart", self.on_port_frequency_chart_button_press).pack(side=tk.TOP, padx=10)

    def on_port_frequency_chart_button_press(self):
        #Popup
        popup =tk.Tk()
        popup.title("Port Frequency Chart")
        popup.geometry("2400x1400")
        popup.configure(bg="white")

        charts = tk.Frame(popup, bg=BG)
        charts.pack(pady=10, fill=tk.BOTH, expand=True, padx=20)
        fig = Figure(figsize=(40, 20), dpi=100)

        self.create_graph(popup, remoteOrLocalPorts="localPort", fig=fig, charts=charts)
        self.create_graph(popup, remoteOrLocalPorts="remotePort", fig=fig, charts=charts)

        canvas = FigureCanvasTkAgg(fig, master=charts)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        popup.mainloop()

    def create_graph(self, popup, remoteOrLocalPorts, fig, charts):
        

        portNumbers, portFrequency = self.get_top_port_frequencies(remoteOrLocalPorts=remoteOrLocalPorts)
        if(remoteOrLocalPorts == "remotePort"):
            ax2 = fig.add_subplot(122)
        else:
            ax2 = fig.add_subplot(121)
        xAxisSpacing = range(len(portNumbers))

        ax2.bar(xAxisSpacing, portFrequency, color="dodgerblue")
        ax2.set_xticks(xAxisSpacing)
        ax2.set_xticklabels(portNumbers)
        if(remoteOrLocalPorts == "remotePort"):
            ax2.set_title("Remote Port Frequencies")
        else:
            ax2.set_title("Local Port Frequencies")
        ax2.tick_params(axis="x", rotation=15)
        ax2.set_xlabel("Port Number")
        ax2.set_ylabel("Count")

        

    

    def get_top_port_frequencies(self, remoteOrLocalPorts : str):
        IPConnectionLogs : list[Path] = self.db.retrieveParsedLogsByFilter(tableSelection="IPConnectionData")
        portNumbers = []
        portFrequencies = []

        for curLog in IPConnectionLogs:
            curPort = curLog.fields[remoteOrLocalPorts]
            if curPort in portNumbers:
                index = portNumbers.index(curPort)
                portFrequencies[index] += 1
            else:
                portNumbers.append(curPort)
                portFrequencies.append(1)

        sortedPortNumbers = [curPortNum for curPortFreq, curPortNum in sorted(zip(portFrequencies, portNumbers))]
        sortedPortNumbers.reverse()
        portFrequencies.sort(reverse=True)

        # Trim off to top 10 values
        sortedPortNumbers = sortedPortNumbers[:10]
        portFrequencies = portFrequencies[:10]

        # both in descending order
        return sortedPortNumbers, portFrequencies



    # overriden
    def on_load_logs(self):
        try:
            ANOMALY_THRESHOLD_PCT = self.db.getFromConfig("anomalyThreshold")
            label = self.timeframe_current.get()
            startTime, endTime = GUIHelperFunctions.timeframe_to_range(label)
            
            view = self.view_var.get()

            want_anoms = None
            if view == "Anomaly Only":
                want_anoms = True
            elif view == "Normal Only":
                want_anoms = False

            parsed = self.db.retrieveParsedLogsByFilter(startTime=startTime, endTime=endTime, isAnomalous=want_anoms, tableSelection="IPConnectionData")
            rows = parsed_logs_to_rows(parsed)
            self.fill_treeview(rows)

            self.status_label.config(
            text=f"Loaded {len(rows)} logs * Threshold={int(ANOMALY_THRESHOLD_PCT*100)}%"
            )
        except Exception as e:
            messagebox.showerror("Load Failed", str(e))

    def fill_treeview(self, rows):
        GUIHelperFunctions.clear_current_rows(curPageSelf=self)

        for rowIndex, row in enumerate(rows):
            dt = row["datetime"]
            display = [
            dt.strftime("%m/%d/%y %H:%M:%S") if isinstance(dt, datetime) else "",
            row["remoteIP"],
            row["localPort"],
            row["remotePort"],
            row["process_ID"],
            row["processName"],
            row["isOutgoing"],
            row["is_anomaly"],
            row["city"],
            row["country"],
        ]
            stripe_tag = "odd" if (rowIndex % 2 == 0) else "even"
            text_tag   = "anomaly_text" if row.get("is_anomaly") else "normal_text"
            self.tree.insert("", "end", values=display, tags=(stripe_tag, text_tag))



    def createTable(self):
        toolbar : tk.Frame = GUIHelperFunctions.create_toolbar(curPageSelf=self)
        GUIHelperFunctions.create_log_color_legend(toolbar=toolbar)
        GUIHelperFunctions.create_load_logs_button(parent=self, toolbar=toolbar)
        GUIHelperFunctions.create_log_table(curPageSelf=self, COLUMNS=COLUMNS)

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
    

'''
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

'''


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
        processID = str(newConnection.fields["processName"]) or "N/A"
        isOutgoing = str(newConnection.fields["isOutgoing"])
        city = str(newConnection.fields["city"])
        country = str(newConnection.fields["country"])
        # function drawArc(latitude1, longitude1, latitude2, longitude2, remoteIP, localPort, remotePort, processName)
        JavaScriptDrawFunctionCall = f"drawArc({userLatitude}, {userLongitude}, {remoteConnLatitude}, {remoteConnLongitude}, \"{remoteIP}\", {localPort}, {remotePort}, \"{processID}\", \"{isOutgoing}\", \"{city}\", \"{country}\")"
        print(JavaScriptDrawFunctionCall)
        mapWindow.evaluate_js(JavaScriptDrawFunctionCall)




