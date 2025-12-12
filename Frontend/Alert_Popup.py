import tkinter as tk
from datetime import datetime

class GUIManager:

    @staticmethod
    def alert(parsed_log):
        #Popup shows details from parsedlog object
        root =tk.Toplevel()
        root.title("LUAADS Security Alert")
        root.geometry("400x250")
        root.configure(bg="white")

        # Title label
        tk.Label(
            root,
            text="⚠ Security Alert Detected ⚠", 
                font=("Arial", 14, "bold"), 
                fg="red", 
                bg="white"
            ).pack(pady=10)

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

        tk.Label(
            root,
            text=info_text,
            font=("Helvetica, 11"),
            bg="white",
            justify="left"
        ).pack(pady=5)

        #Mitigation
        mitigation = fields.get("mitigation")
        if mitigation:
            tk.Label(
                root,
                text="Recommended Mitigation: ",
                font=("Helvetica", 11, "bold"),
                bg="white",
                anchor="w"
            ).pack(pady=(8, 2))
            tk.Label(
                root,
                text=mitigation,
                font=("Helvetica", 10),
                bg="white",
                wraplength=380,
                justify="left"
            ).pack(pady=2)

            tk.Button(
                root,
                text="Acknowledge",
                command=root.destroy,
                bg="lightgray"
            ).pack(pady=15)

        root.mainloop()



