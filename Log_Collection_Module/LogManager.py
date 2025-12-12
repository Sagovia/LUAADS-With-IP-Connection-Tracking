import csv
import time
from Log_Collection_Module.FileLog import FileLog
from Log_Collection_Module.Log import Log
from Log_Collection_Module.RawLog import RawLog
from Storage_Module.DatabaseManager import DatabaseManager
from pathlib import Path

# TODO, fix type hints for FileLog to reference abstract parent Log instead for future flexibility

class LogManager():
    logsToWatch : list[Log]
    aDatabaseManager : DatabaseManager

    def __init__(self, aDatabaseManager : DatabaseManager):
        self.aDatabaseManager = aDatabaseManager
        self.updateLogsToWatch()

    # function used to save all FileLog data to database, should be called in core module before program is shut down to ensure everything is saved persistently
    '''
    def close(self):
        for curFileLog in self.logsToWatch:
            self.aDatabaseManager.addLogPathsToWatch(curFileLog.path)
    '''
    def updateLogsToWatch(self) -> None:
        logPathsToWatch = self.aDatabaseManager.getAllLogPathsToWatch() # get logsToWatch from persistent storage initially
        self.logsToWatch = []
        for curPath in logPathsToWatch:
            self.logsToWatch.append(FileLog(curPath))


    def fetchLogs(self) -> list[RawLog]:
        self.updateLogsToWatch()
        returnList = []
        for curLogFile in self.logsToWatch:
            curRawLog = curLogFile.fetch()
            if(curRawLog is not None):
                returnList.append(curRawLog)
        return returnList
    
    def addToLogsToWatch(self, path : Path):
        self.updateLogsToWatch()
        for curLog in self.logsToWatch:
            if str(curLog.path) == str(path):
                return # no duplicate paths allowed
            
        # Not duplicate, allow new path to watch
        newLog : Log = FileLog(path=path)
        self.aDatabaseManager.addLogPathsToWatch(newLogPath=path)
        self.logsToWatch.append(newLog)

    def removefromLogsToWatch(self, path : Path):
        self.updateLogsToWatch()
        for curLog in self.logsToWatch:
            if str(curLog.path) == str(path):
                self.logsToWatch.remove(curLog) # found the desired path to remove
                self.aDatabaseManager.removePathFromLogsToWatch(pathToRemove=path)
                return 
