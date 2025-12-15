from Storage_Module.DatabaseManager import DatabaseManager
from ML_Analysis.MLModel import MLModel
from Log_Parsing_Module.ParsedLog import ParsedLog
from pathlib import Path

class MLAnalysisManager:
    def __init__(self, aDatabaseManager : DatabaseManager):
        self.aDatabaseManager = aDatabaseManager
        self.contamination = aDatabaseManager.getFromConfig("anomalyThreshold")
        self.MLModelSelector = {}
        logPathsToWatch = aDatabaseManager.getAllLogPathsToWatch()
        for curLogPath in logPathsToWatch:
            self.MLModelSelector[curLogPath.name] = MLModel(aDatabaseManager=aDatabaseManager, pathOfLogToAnalyze=curLogPath, contamination=self.contamination)

        self.MLModelSelector["network"] = MLModel(aDatabaseManager=aDatabaseManager, pathOfLogToAnalyze=Path("/etc/network"), contamination=self.contamination)

        
    def analyzeParsedLogList(self, ParsedLogList : list[ParsedLog]):
        if len(ParsedLogList) == 0:
            return

        for curParsedLog in ParsedLogList:
            selectedMLModel = self.MLModelSelector[curParsedLog.path.name]
            selectedMLModel.makePrediction(curParsedLog)

