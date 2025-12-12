import time
from Log_Collection_Module.Log import Log
from Log_Collection_Module.RawLog import RawLog
from pygtail import Pygtail
from pathlib import Path
import os

# concrete Subclass of abstract Log class
class FileLog(Log):
    path : Path

    def __init__(self, path : Path):
        self.path = path

    def fetch(self) -> RawLog:
        offsetFolderPath = os.path.expanduser("~/.local/LUAADS/pygtailOffsets")
        os.makedirs(offsetFolderPath, exist_ok=True)
        offsetFilePath = offsetFolderPath + "/" + self.path.name + ".offset"
        newLines = list(Pygtail(str(self.path), offset_file=offsetFilePath)) # possibly change offset location in case only readable and not writeable directory
        if not newLines: 
            return None # If no new lines in the log, return None to indicate that
        
        newLines = [curLine.strip() for curLine in newLines] # remove leading/trailing whitespace
        currentTime = time.time()
        newRawLog : RawLog = RawLog(rawLines=newLines, path=self.path, timeFetched=currentTime)
        return newRawLog

