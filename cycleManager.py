from Log_Parsing_Module.LogParserManager import LogParserManager
from Log_Collection_Module.LogManager import LogManager
from Storage_Module.DatabaseManager import DatabaseManager
from Log_Collection_Module.RawLog import RawLog
from Log_Parsing_Module.ParsedLog import ParsedLog
from pathlib import Path
from ML_Analysis.MLAnalysisManager import MLAnalysisManager
from Frontend.Alert_Popup import GUIManager
from datetime import datetime, timedelta
import time
import threading




def runOneFetchParseAnalyzeCycle():
    newRawLogs : list[RawLog] = aLogManager.fetchLogs()
    newParsedLogs : list[ParsedLog] = aLogParserManager.parseRawLogs(newRawLogs) # from regular logs
    cycleInterval = aDatabaseManager.getFromConfig("cycleInterval")
    timeSinceLastCycle = datetime.now() - timedelta(seconds=cycleInterval)
    networkLogs = aDatabaseManager.retrieveParsedLogsByFilter(startTime=timeSinceLastCycle, isAnomalous=False, tableSelection="IPConnectionData")
    newParsedLogs = newParsedLogs + networkLogs

    # TODO, don't analyze if just started program, just to avoid bombarding with alerts from old logs
    anMLAnalysisManager.analyzeParsedLogList(newParsedLogs)
    for curParsedLog in newParsedLogs:
        if curParsedLog.isAnomalous:
            threading.Thread(target=GUIManager.alert(curParsedLog), args=("LUAADS Alert!",), daemon=True).start()

    for curParsedLog in newParsedLogs:
        if(curParsedLog.path.name != "network"):
            aDatabaseManager.storeParsedLog(curParsedLog) # store current parsed log in db
        else:
            aDatabaseManager.storeParsedLog(curParsedLog, tableSelection="IPConnectionData") # store current parsed log in db



aDatabaseManager : DatabaseManager = DatabaseManager("/opt/LUAADS/LUAADS.db")
# aDatabaseManager : DatabaseManager = DatabaseManager("LUAADS.db")
aLogManager : LogManager= LogManager(aDatabaseManager)
aLogParserManager : LogParserManager = LogParserManager()
anMLAnalysisManager : MLAnalysisManager = MLAnalysisManager(aDatabaseManager=aDatabaseManager)

# run indefinitely, until background process is stopped
while(True):
    cycleInterval = aDatabaseManager.getFromConfig("cycleInterval")
    runOneFetchParseAnalyzeCycle()
    time.sleep(cycleInterval)
    print("This is one cycle", flush=True)