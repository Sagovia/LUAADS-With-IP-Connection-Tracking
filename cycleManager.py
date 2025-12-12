from Log_Parsing_Module.LogParserManager import LogParserManager
from Log_Collection_Module.LogManager import LogManager
from Storage_Module.DatabaseManager import DatabaseManager
from Log_Collection_Module.RawLog import RawLog
from Log_Parsing_Module.ParsedLog import ParsedLog
from pathlib import Path
import time
# from ML_Analysis.MLModel import MLModels




def runOneFetchParseAnalyzeCycle():
    newRawLogs : list[RawLog] = aLogManager.fetchLogs()
    newParsedLogs : list[ParsedLog] = aLogParserManager.parseRawLogs(newRawLogs)
    for curParsedLog in newParsedLogs:
        aDatabaseManager.storeParsedLog(curParsedLog) # store current parsed log in db
        if(curParsedLog.isAnomalous):
            a = 1
            # GUIManager.alert(curParsedLog)


aDatabaseManager : DatabaseManager = DatabaseManager("LUAADS.db")
aLogManager : LogManager= LogManager(aDatabaseManager)
aLogParserManager : LogParserManager = LogParserManager()
aDatabaseManager.addLogPathsToWatch(Path("/var/log/syslog"))

# run indefinitely, until background process is stopped
while(True):
    cycleInterval = aDatabaseManager.getFromConfig("cycleInterval")
    runOneFetchParseAnalyzeCycle()
    time.sleep(cycleInterval)
    print("This is one cycle", flush=True)
