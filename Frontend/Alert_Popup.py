import tkinter as tk
from datetime import datetime
from Storage_Module.DatabaseManager import DatabaseManager

class GUIManager:


    def onFalsePositiveButton(self, parsed_log, root):
        parsed_log.falsePositive = True
        root.destroy()


    @staticmethod
    def getTextNetworkLog(parsed_log):
        #Pulling data from ParsedLog
        fields = parsed_log.fields or {}
        localPort = fields.get("localPort") or "N/A"
        remotePort = fields.get("remotePort") or "N/A"
        process = fields.get("processName") or "N/A"
        processID = fields.get("pid") or "N/A"
        city = fields.get("city")
        country = fields.get("country")
        remoteIPAddress = fields.get("remoteIPAddress")
        creationTimestamp = fields.get("timestamp")


        try:
            fetched = datetime.fromtimestamp(parsed_log.timeFetched).strftime("%Y-%m-%d %H:%M:%S")
            creationTimestamp = datetime.fromtimestamp(creationTimestamp).strftime("%Y-%m-%d %H:%M:%S")
        except Exception:
            fetched = str(parsed_log.timeFetched)
            creationTimestamp = str(creationTimestamp)

        info_text =(
            f"Log creation timestamp: {creationTimestamp}\n"
            f"Process: {process}\n"
            f"Process ID: {processID}\n"
            f"Local Port: {localPort}\n"
            f"Remote Port: {remotePort}\n"
            f"City: {city}\n"
            f"Country: {country}\n"
            f"Remote IP Address: {remoteIPAddress}\n"
            f"Source: {parsed_log.path.name}"
        )
        return info_text

    @staticmethod   
    def getTextSyslog(parsed_log):
        #Pulling data from ParsedLog
        fields = parsed_log.fields or {}
        # anomaly_type = fields.get("anomaly_type") or fields.get("event_type") or "Unknown Anomaly"
        severity = fields.get("severity") or "Unknown"
        # user = fields.get("user") or fields.get("username") or "N/A"
        host = fields.get("host") or fields.get("hostname") or "N/A"
        process = fields.get("process") or "N/A"
        processID = fields.get("pid") or "N/A"
        creationTimestamp = fields.get("timestamp")
 
        # some additions for syslog fields
        msg = fields.get("msg") or "N/A"



        try:
            fetched = datetime.fromtimestamp(parsed_log.timeFetched).strftime("%Y-%m-%d %H:%M:%S")
            creationTimestamp = datetime.fromtimestamp(creationTimestamp).strftime("%Y-%m-%d %H:%M:%S")
        except Exception:
            fetched = str(parsed_log.timeFetched)
            creationTimestamp = str(creationTimestamp)

        info_text =(
            # f"Anomaly: {anomaly_type}\n"
            f"Severity: {severity}\n"
            # f"User: {user}\n"
            f"Log creation timestamp: {creationTimestamp}\n"
            f"Process: {process}\n"
            f"Process ID: {processID}\n"
            f"Message: {msg}\n"
            f"Host: {host}\n"
            f"Fetched: {fetched}\n"
            f"Source: {parsed_log.path.name}"
        )

        return info_text

    @staticmethod
    def alert(parsed_log):
        #Popup shows details from parsedlog object
        root =tk.Tk()
        root.title("LUAADS Security Alert")
        root.geometry("1200x700")
        root.configure(bg="white")

        # Title label
        tk.Label(
            root,
            text="⚠ Security Alert Detected ⚠", 
                font=("Arial", 14, "bold"), 
                fg="red", 
                bg="white"
            ).pack(pady=10)



        info_text = ""
        logSourceFile = parsed_log.path.name
        if(logSourceFile == "network"):
            info_text = GUIManager.getTextNetworkLog(parsed_log)
        else:
            info_text = GUIManager.getTextSyslog(parsed_log)

        tk.Label(
            root,
            text=info_text,
            font=("Helvetica, 11"),
            bg="white",
            justify="left",
            wraplength=1100
        ).pack(pady=5)


        tk.Button(
            root,
            text="Acknowledge",
            command=root.destroy,
            bg="lightgray"
        ).pack(pady=15)

        tk.Button(
            root,
            text="This was a false positive",
            command=root.destroy,
            bg="lightgray"
        ).pack(pady=15)

        root.mainloop()


