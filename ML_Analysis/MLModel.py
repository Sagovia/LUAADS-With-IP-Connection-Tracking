import sys
import pandas
from Log_Parsing_Module.ParsedLog import ParsedLog
from Log_Parsing_Module.LogParserManager import LogParserManager
from Storage_Module.DatabaseManager import DatabaseManager
from sklearn.pipeline import Pipeline
from sklearn.ensemble import IsolationForest
from pathlib import Path
from pandas import DataFrame
from datetime import datetime
from ML_Analysis.VectorizationStrategies import syslogVectorizerStrategy, authlogVectorizerStrategy, networkLogVectorizerStrategy


class MLModel:
    def __init__(self, aDatabaseManager : DatabaseManager, pathOfLogToAnalyze : Path, contamination):
        self.aDatabaseManager = aDatabaseManager
        self.vectorizerStrategySelector = dict = {
            "syslog" : syslogVectorizerStrategy,
            "auth.log" : authlogVectorizerStrategy,
            "network" : networkLogVectorizerStrategy
        } 
        self.vectorizerStrategy = self.vectorizerStrategySelector[pathOfLogToAnalyze.name] # selects vectorizer based on log type
        self.vectorizerStrategy = self.vectorizerStrategy()
        self.pipeline = None 
        if(pathOfLogToAnalyze.name == "network"):
            self.retrain(contamination=contamination, tableSelection="IPConnectionData") # retrain with given contamination, fills in self.pipeline
        else:
            self.retrain(contamination=contamination, tableSelection="parsedLogData") # retrain with given contamination, fills in self.pipeline

    # NOTE, if you read logs from json like json.loads(), then datetimes will automatically go to strings
    def parsedLogToDict(self, ParsedLog : ParsedLog):
        returnDict = ParsedLog.fields.copy()
        # convert datetimes to nums for easier processing later for vectorization
        if "timestamp" in returnDict:
            timestamp : datetime = returnDict["timestamp"]
            timestamp = datetime.fromisoformat(str(timestamp)) # convert if needed
            returnDict["timestampDay"] = timestamp.weekday()
            returnDict["timestampHour"] = timestamp.hour
            del returnDict["timestamp"]


        # TODO, make this more dynamic and do something for this inside vectorizationStrategies.py
        if "pid" in returnDict:
            if returnDict["pid"] is None:
                returnDict["pid"] = -1

        if "msg" in returnDict:
            returnDict["msg"] = returnDict["msg"][:100] # TEST, makes long messages not too likely to be seen as anomalous

        if "localPort" in returnDict:
            if returnDict["localPort"] is None:
                returnDict["localPort"] = -1

        if "remotePort" in returnDict:
            if returnDict["remotePort"] is None:
                returnDict["remotePort"] = -1

        if "processName" in returnDict:
            if returnDict["processName"] is None:
                returnDict["processName"] = "Unknown"

        if "remoteIPAddress" in returnDict:
            if returnDict["remoteIPAddress"] is None:
                returnDict["remoteIPAddress"] = "Unknown"


        returnDict["timeFetchedDay"] = ParsedLog.timeFetched.weekday() # int
        returnDict["timeFetchedHour"] = ParsedLog.timeFetched.hour
        return returnDict



    def retrain(self, contamination, tableSelection="parsedLogData"):
        oldParsedLogs : list[ParsedLog] = self.aDatabaseManager.retrieveParsedLogsByFilter(isAnomalous = False, tableSelection=tableSelection) # Don't train on anomalies
        print("THIS IS THE LENGTH: " + str(len(oldParsedLogs)))
        parsedLogDictsList = []
        for curParsedLog in oldParsedLogs:
            curParsedLogAsDict = self.parsedLogToDict(curParsedLog)
            parsedLogDictsList.append(curParsedLogAsDict)

            if(curParsedLog.isFalsePositive): # train extra times to allow model to adapt to feedback
                parsedLogDictsList.append(curParsedLogAsDict)
                parsedLogDictsList.append(curParsedLogAsDict)


        parsedLogDataFrame = DataFrame(parsedLogDictsList)
        print("THESE ARE THE COLUMNS:")
        print(parsedLogDataFrame.columns)

        # Create pipeline

        isolationForestTransformer = IsolationForest(
            contamination = contamination,
            random_state=42,
            n_estimators=100,
            max_samples='auto',
            bootstrap=False
        )

        self.pipeline = Pipeline([
            ("Vectorizing", self.vectorizerStrategy), 
            ("Prediction", isolationForestTransformer)
        ])

        # Train, now ready to call .predict()
        print("THIS IS THE DATAFRAME: " + str(parsedLogDataFrame.isna().sum()))
        self.pipeline.fit(parsedLogDataFrame)

    def makePrediction(self, inputParsedLog : ParsedLog) -> None:
        inputParsedLogDict = self.parsedLogToDict(inputParsedLog)
        inputParsedLogDataFrame = DataFrame([inputParsedLogDict])
        prediction : int  = self.pipeline.predict(inputParsedLogDataFrame) 

        logIsAnomalous = prediction == -1
        if(logIsAnomalous):
            inputParsedLog.isAnomalous = True


