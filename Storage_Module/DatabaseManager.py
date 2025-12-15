import sqlite3
import json
from Log_Collection_Module.FileLog import FileLog
from pathlib import Path
from typing import Optional, Dict, Any
from datetime import datetime
from Log_Parsing_Module.ParsedLog import ParsedLog
import json


class DatabaseManager:
    connection = None
    cursor = None

    def __init__(self, connectionStr : str):
        self.connectionStr = connectionStr
        self.connection = sqlite3.connect(connectionStr)
        self.cursor = self.connection.cursor()
        self.createTables()

    def createTables(self):
        # Table for the logsToWatch, to put the FileLogs in logsToWatch in persistent storage
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS logPathsToWatch (
            path TEXT PRIMARY KEY
        )
        """)

        # Table for parsed log data, data is present in JSON format, will use later in parsing module
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS parsedLogData (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            path TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            isAnomalous BOOLEAN NOT NULL,
            isFalsePositive BOOLEAN NOT NULL,
            fields JSON NOT NULL
        )
        """)

        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS config (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL                                              
        )          
        """)
        # add default 
        self.cursor.execute("INSERT OR IGNORE INTO config (key, value) VALUES (?, ?)", ("anomalyThreshold", "0.02")) # default
        self.cursor.execute("INSERT OR IGNORE INTO config (key, value) VALUES (?, ?)", ("cycleInterval", "15")) # default
        self.cursor.execute("INSERT OR IGNORE INTO config (key, value) VALUES (?, ?)", ("IPCycleInterval", "1")) # default

        # Table for parsed log data, data is present in JSON format, will use later in parsing module
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS IPConnectionData (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            path TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            isAnomalous BOOLEAN NOT NULL,
            isFalsePositive BOOLEAN NOT NULL,
            fields JSON NOT NULL
        )
        """)

        self.connection.commit()

    def storeParsedLog(self, 
        newParsedLog : ParsedLog,
        tableSelection : Optional[str] = "parsedLogData" # can pass in IPConnectionData to get IP connections instead
        ):
        # convert datetime to string for proper storage
        # TODO look closely later
        if(newParsedLog.fields.get("timestamp") is not None):
            newParsedLog.fields["timestamp"] = str(newParsedLog.fields["timestamp"])

        self.cursor.execute(f"INSERT INTO {tableSelection} (path, timestamp, isAnomalous, isFalsePositive, fields) VALUES (?, ?, ?, ?, ?)", (
                                                                                                    str(newParsedLog.path),
                                                                                                    newParsedLog.timeFetched.isoformat(),
                                                                                                    int(newParsedLog.isAnomalous),
                                                                                                    int(newParsedLog.isFalsePositive),
                                                                                                    json.dumps(newParsedLog.fields)
                                                                                                    ))
        self.connection.commit()

    # All Parsed Log Storage APIs for LogManager below:
    def retrieveParsedLogsByFilter(self, 
                                 source : Optional[Path] = None,
                                 startTime : Optional[datetime] = None,
                                 endTime : Optional[datetime] = None, 
                                 isAnomalous : Optional[bool] = None,
                                 tableSelection : Optional[str] = "parsedLogData" # can pass in IPConnectionData to get IP connections instead
                                 ) -> list[ParsedLog]:
        query = f"SELECT timestamp, path, isAnomalous, isFalsePositive, fields FROM {tableSelection}"
        conditions : list[str] = []
        parameters : list[str] = []

        if(source != None):
            conditions.append("path = ?")
            parameters.append(str(source))

        if(startTime != None):
            conditions.append("timestamp >= ?")
            parameters.append(startTime.isoformat())

        if(endTime != None):
            conditions.append("timestamp <= ?")
            parameters.append(endTime.isoformat())

        if(isAnomalous != None):
            conditions.append("isAnomalous = ?")
            parameters.append(int(isAnomalous))

        if len(conditions) != 0:
            query += " WHERE " + " AND ".join(conditions)

        self.cursor.execute(query, parameters)
        entries = self.cursor.fetchall()

        # now convert to ParsedLogs
        returnParsedLogs = []
        for curEntry in entries:
            timestamp = datetime.fromisoformat(curEntry[0])
            path = Path(curEntry[1])
            isAnomalous = bool(curEntry[2])
            isFalsePositive = bool(curEntry[3])
            fields : Dict[str, Any] = json.loads(curEntry[4])
            # convert datetime to string for proper storage
            if(fields.get("timestamp") is not None):
                fields["timestamp"] = datetime.fromisoformat(fields["timestamp"])
            newParsedLog : ParsedLog = ParsedLog(path=path, timeFetched=timestamp, fields=fields)
            newParsedLog.isAnomalous = isAnomalous
            newParsedLog.isFalsePositive = isFalsePositive
            returnParsedLogs.append(newParsedLog)

        return returnParsedLogs




        

        





    # All database APIs for LogManager below:

    # Will add new log path to LogPathsToWatch
    def addLogPathsToWatch(self, newLogPath : Path):
        self.cursor.execute("INSERT OR IGNORE INTO logPathsToWatch (path) VALUES (?)", (str(newLogPath),))
        self.connection.commit()

    def removePathFromLogsToWatch(self, pathToRemove : Path):
        self.cursor.execute("DELETE FROM logPathsToWatch WHERE path = (?)", (str(pathToRemove),))
        self.connection.commit()   


    # Returns all FileLogs in getAllLogPathsToWatch as Path objects
    def getAllLogPathsToWatch(self):
         self.cursor.execute("SELECT path FROM logPathsToWatch")
         logPaths : list[tuple[str]] = self.cursor.fetchall()
         returnLogPaths : list[Path] = []
         for curLogFile in logPaths:
            curPathStr : str = curLogFile[0]
            curPath : Path = Path(curPathStr)
            returnLogPaths.append(curPath)
         return returnLogPaths


    # All database APIs for the config table below:
    def configSet(self, key : str, value : Any):
        
        self.cursor.execute("""
            INSERT INTO config (key, value)
            VALUES (?, ?)
            ON CONFLICT(key) DO UPDATE SET value = excluded.value
        """, (key, str(value))) # override old value if already present
        self.connection.commit()

    def getFromConfig(self, key : str):
        self.cursor.execute("SELECT key, value FROM config WHERE key = ?", (key, ))
        row = self.cursor.fetchone()
        keyVal, val = row

        if(keyVal == "anomalyThreshold"):
            return float(val)
        
        if(keyVal == "cycleInterval"):
            return int(val)

        if(keyVal == "IPCycleInterval"):
            return int(val)
        
        # Default, return None if nothing found
        return None
 


