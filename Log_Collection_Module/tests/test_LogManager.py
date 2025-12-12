from unittest.mock import MagicMock
from Log_Collection_Module.LogManager import LogManager
from Log_Collection_Module.FileLog import FileLog
from Log_Collection_Module.RawLog import RawLog
import tempfile
from pathlib import Path
import pytest
from Log_Collection_Module.Log import Log

@pytest.fixture
def makeFakeLog():
    tempFiles : list[Path] = []

    def makeFakeLogs(content=""):
        with tempfile.NamedTemporaryFile(mode="w+", delete=False) as tempFile:
            tempFile.write(content)
            tempFile.flush()
            tempPath = Path(tempFile.name)
            fakeLog : Log = FileLog(path=tempPath)
            tempFiles.append(tempPath)
            return fakeLog

    yield makeFakeLogs

    # remove all temp file after tests are done
    for curPath in tempFiles:
        curPath.unlink(missing_ok=True)


def test_fetchLogs(makeFakeLog):

    # Fake DatabaseManager for testing's sake
    fakeDatabaseManager = MagicMock()
    fakeLogFile : Log = makeFakeLog("line 1 \nline 2 \nline 3")
    fakeDatabaseManager.getAllLogPathsToWatch.return_value = [fakeLogFile.path]
    fakeDatabaseManager.getAllLogPathsToWatch.addLogPathsToWatch.return_value = -1 
    fakeDatabaseManager.getAllLogPathsToWatch.removePathFromLogsToWatch.return_value = -1 
    fakeLogManager = LogManager(fakeDatabaseManager)

    newRawLog : list[RawLog] = fakeLogManager.fetchLogs()

    # test 1
    assert newRawLog[0].rawLines == ["line 1", "line 2", "line 3"], f"Failed, actual newLines value was \"{newRawLog[0].rawLines}\""

    # test 2, now try adding new lines
    with open(fakeLogFile.path, "a") as file:
        file.write("line 4\n")

    newRawLog = fakeLogManager.fetchLogs()
    assert newRawLog[0].rawLines == ["line 4"], f"Failed, actual newLines value was \"{newRawLog[0].rawLines}\""


def test_addToLogsToWatch(makeFakeLog):
    # Fake stuff setup
    fakeDatabaseManager = MagicMock()
    fakeLogFile1 : Log = makeFakeLog("line 1")
    fakeLogFile2 : Log = makeFakeLog("line 2")
    fakeDatabaseManager.getAllLogPathsToWatch.return_value = [fakeLogFile1.path, fakeLogFile2.path]
    fakeDatabaseManager.getAllLogPathsToWatch.addLogPathsToWatch.return_value = -1 
    fakeLogManager = LogManager(fakeDatabaseManager)

    # test 1, make sure initialization of logsToWatch from DatabaseManager works fine
    fakeLogManagerPaths = []
    logPaths : list[Path] = [log.path for log in fakeLogManager.logsToWatch]
    assert logPaths == [fakeLogFile1.path, fakeLogFile2.path], f"Failed, actual logsToWatch paths were \"{fakeLogManagerPaths}\""

    # test 2, add a log to logsToWatch
    fakeLogFile3 : Log = makeFakeLog("line 3")
    fakeLogManager.addToLogsToWatch(path=fakeLogFile3.path)
    logPaths : list[Path] = [log.path for log in fakeLogManager.logsToWatch]
    assert logPaths == [fakeLogFile1.path, fakeLogFile2.path, fakeLogFile3.path], f"Failed, actual logsToWatch value was \"{fakeLogManager.logsToWatch}\""

    # test 3, adding duplicate log to logsToWatch shouldn't change logsToWatch
    fakeLogManager.addToLogsToWatch(path=fakeLogFile3.path)
    logPaths : list[Path] = [log.path for log in fakeLogManager.logsToWatch]
    assert logPaths == [fakeLogFile1.path, fakeLogFile2.path, fakeLogFile3.path], f"Failed, actual logsToWatch value was \"{fakeLogManager.logsToWatch}\""

def test_removefromLogsToWatch(makeFakeLog):
    # Fake stuff setup
    fakeDatabaseManager = MagicMock()
    fakeLogFile1 : Log = makeFakeLog("line 1")
    fakeLogFile2 : Log = makeFakeLog("line 2")
    fakeDatabaseManager.getAllLogPathsToWatch.return_value = [fakeLogFile1.path, fakeLogFile2.path]
    fakeDatabaseManager.getAllLogPathsToWatch.removePathFromLogsToWatch.return_value = -1 
    fakeLogManager = LogManager(fakeDatabaseManager)

    # test 1, remove Path that doesn't exist (shouldn't affect the logsToWatch at all)
    fakeLogFile3 : Log = makeFakeLog("line 3")
    fakeLogManager.removefromLogsToWatch(fakeLogFile3.path)
    logPaths : list[Path] = [log.path for log in fakeLogManager.logsToWatch]
    assert logPaths == [fakeLogFile1.path, fakeLogFile2.path], f"Failed, actual logsToWatch value was \"{fakeLogManager.logsToWatch}\""

    # test 2, remove a Path that does exist (should change logsToWatch accordingly)
    fakeLogManager.removefromLogsToWatch(fakeLogFile2.path)
    logPaths : list[Path] = [log.path for log in fakeLogManager.logsToWatch]
    assert logPaths == [fakeLogFile1.path], f"Failed, actual logsToWatch value was \"{fakeLogManager.logsToWatch}\""

