

import os
from pathlib import Path
from ML_Analysis.MLModel import MLModel
from Storage_Module.DatabaseManager import DatabaseManager
from Log_Parsing_Module.LogParserManager import LogParserManager
from Log_Collection_Module.LogManager import LogManager


class TestClass:
    def __init__(self):
        pass

    def testMLSubsystem(self):
        
        # Initialize database manager
        databaseManagerObj = DatabaseManager("logDatabase.db")

        # Create logmanager obj
        logFilePath = Path("syslog")
        logManagerObj = LogManager(databaseManagerObj)
        logManagerObj.addToLogsToWatch(logFilePath)
        listRawLogs = logManagerObj.fetchLogs()
        print(listRawLogs)

        print()    
        # Obtain parsed logs
        parsedLogManagerObj = LogParserManager()
        parsedLogsList = parsedLogManagerObj.parseRawLogs(listRawLogs)
        
        # length = len(parsedLogsList)
        # for i in range(length):
        #     print(parsedLogsList[i].fields["timestamp"])

        # Create ML object

        MLModelObj = MLModel(parsedLogsList, 0.1)
        MLModelObj.vectorizeData("syslog")
        MLModelObj.trainData()
        predictions = MLModelObj.prediction()
        MLModelObj.printData(False, 20)

        scores = MLModel.getAnomalyScores()



def main():
    """
    I will assume that the main function will obtain log data file paths to be
    processed in other modules.
    """ 
    TestObj = TestClass()
    
    #TestObj.testReadingLogData()

    TestObj.testMLSubsystem()



if __name__ == "__main__":
    main()