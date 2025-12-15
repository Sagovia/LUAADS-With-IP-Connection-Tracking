import pytest
import sqlite3
from Storage_Module.DatabaseManager import DatabaseManager
from unittest.mock import MagicMock
from pathlib import Path
from datetime import datetime
from Log_Parsing_Module.ParsedLog import ParsedLog
from typing import Dict

@pytest.fixture
def tempDatabase():
    tempDatabase = DatabaseManager(":memory:") # only in temp memory, will be removed after test
    yield tempDatabase
    tempDatabase.connection.close()


# add a ParsedLog to the tempDatabase for testing
def createParsedLogEntry(aTempDatabase, path : str, timeFetched : datetime, fields : Dict[str, any]):
    fakeParsedLog1 = MagicMock(spec=ParsedLog)
    fakeParsedLog1.path = Path("/var/syslog")
    fakeParsedLog1.timeFetched = datetime.now()
    fakeParsedLog1.fields = {"a" : "1", "b" : 2}
    aTempDatabase.storeParsedLog(fakeParsedLog1)

def test_LogManagerAPIs(tempDatabase):
    # test case 1, add a single path to the logPathsToWatch database
    testPath1 : Path = Path("/var/log/syslog")
    tempDatabase.addLogPathsToWatch(testPath1)

    returnResults : list[Path] = tempDatabase.getAllLogPathsToWatch()

    assert len(returnResults) == 1
    assert str(returnResults[0]) == str(testPath1)

    # test case 2, attempt to add the same path to the logPathsToWatch database (should change nothing)
    tempDatabase.addLogPathsToWatch(testPath1)

    returnResults : list[Path] = tempDatabase.getAllLogPathsToWatch()

    assert len(returnResults) == 1
    assert str(returnResults[0]) == str(testPath1)

    # test case 3, add another path to the logPathsToWatch database
    testPath2 : Path = Path("/var/log/authlog")
    tempDatabase.addLogPathsToWatch(testPath2)

    returnResults : list[Path] = tempDatabase.getAllLogPathsToWatch()

    assert len(returnResults) == 2
    assert str(returnResults[0]) == str(testPath1)
    assert str(returnResults[1]) == str(testPath2)

    # test case 4, remove path path from logPathsToWatch database
    tempDatabase.removePathFromLogsToWatch(testPath1)
    returnResults : list[Path] = tempDatabase.getAllLogPathsToWatch()

    assert len(returnResults) == 1
    assert str(returnResults[0]) == str(testPath2)

def test_storeParsedLog(tempDatabase):
    parsedLog1 = ParsedLog(path="/var/syslog", timeFetched=datetime.now(), fields={"a" : "1", "b" : 2})

    tempDatabase.storeParsedLog(parsedLog1)


def test_retrieveParsedLogsByFilter(tempDatabase):
    parsedLog1 = ParsedLog(path="/var/syslog", timeFetched=datetime(2025, 10, 25), fields={"a" : "1", "b" : 2})
    parsedLog2 = ParsedLog(path="/var/authlog", timeFetched=datetime(2025, 10, 28), fields={"a" : "1", "b" : 2})
    parsedLog3 = ParsedLog(path="/var/testlog", timeFetched=datetime(2025, 10, 30),  fields={"a" : "1", "b" : 2})
    parsedLog3.isAnomalous = True

    tempDatabase.storeParsedLog(parsedLog1)
    tempDatabase.storeParsedLog(parsedLog2)
    tempDatabase.storeParsedLog(parsedLog3)

    # test 1, get all logs
    curParsedLogs : list[ParsedLog] = tempDatabase.retrieveParsedLogsByFilter(source=None, startTime=None, endTime=None)
    assert len(curParsedLogs) == 3
    assert str(curParsedLogs[0].path) == "/var/syslog"

    # test 2, get only auth logs
    curParsedLogs = tempDatabase.retrieveParsedLogsByFilter(source="/var/authlog", startTime=None, endTime=None)
    assert len(curParsedLogs) == 1
    assert str(curParsedLogs[0].path) == "/var/authlog"

    # test 3, test get only logs at or before a certain date
    curParsedLogs = tempDatabase.retrieveParsedLogsByFilter(source=None, startTime=None, endTime=datetime(2025, 10, 26))
    assert len(curParsedLogs) == 1
    assert str(curParsedLogs[0].path) == "/var/syslog"

    # test 4, test get only logs after a certain date
    curParsedLogs = tempDatabase.retrieveParsedLogsByFilter(source=None, startTime=datetime(2025, 10, 29), endTime=None)
    assert len(curParsedLogs) == 1
    assert str(curParsedLogs[0].path) == "/var/testlog"

    # test 5, test get only logs between a certain time range
    curParsedLogs = tempDatabase.retrieveParsedLogsByFilter(source=None, startTime=datetime(2025, 10, 26), endTime=datetime(2025, 10, 31))
    assert len(curParsedLogs) == 2
    assert [str(curLog.path) for curLog in curParsedLogs] == ["/var/authlog", "/var/testlog"]

    # Test 6, only get anomalous logs
    curParsedLogs = tempDatabase.retrieveParsedLogsByFilter(source=None, startTime=None, endTime=None, isAnomalous=True)
    assert len(curParsedLogs) == 1
    assert curParsedLogs[0].path.name == "testlog"


def test_config(tempDatabase):
    # test 1, see if default anonmalyThreshold in config db works
    anomalyThreshold = tempDatabase.getFromConfig("anomalyThreshold")
    assert anomalyThreshold == 0.02

    # test 2, change anomalyThreshold
    tempDatabase.configSet("anomalyThreshold", 2.0)
    anomalyThreshold = tempDatabase.getFromConfig("anomalyThreshold")
    assert anomalyThreshold == 2.0

