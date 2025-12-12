from unittest.mock import MagicMock
from Log_Collection_Module.LogManager import LogManager
from Log_Collection_Module.FileLog import FileLog
from Log_Collection_Module.RawLog import RawLog
import tempfile
from pathlib import Path
import pytest


@pytest.fixture
def fakeLogPath():
    with tempfile.NamedTemporaryFile(mode="w+", delete=False) as tempFile:
        tempFile.write("line 1 \nline 2 \nline 3")
        tempFile.flush()
        tempPath = Path(tempFile.name)
        yield tempPath
        # remove temp file after test
        tempPath.unlink(missing_ok=True)


def test_fetch(fakeLogPath):
    fakeLogFile = FileLog(path=fakeLogPath)
    newRawLog : RawLog = fakeLogFile.fetch()
    # test 1, get initial lines
    assert newRawLog.rawLines == ["line 1", "line 2", "line 3"], f"Failed, actual newLines value was \"{newRawLog.rawLines}\""

    # test 2, get only newly added line
    with open(fakeLogPath, "a") as file:
        file.write("line 4\n")

    newRawLog : RawLog = fakeLogFile.fetch()
    assert newRawLog.rawLines == ["line 4"], f"Failed, actual newLines value was \"{newRawLog.rawLines}\""

    # test 3, check that no new lines returns None
    newRawLog : RawLog = fakeLogFile.fetch()
    assert newRawLog == None, f"Failed, actual newLines value was \"{newRawLog.rawLines}\""

