from unittest.mock import MagicMock
import pytest
from pathlib import Path
import sys
import os
from inspect import getsourcefile
currentPath = os.path.abspath(getsourcefile(lambda:0))
currentDir = os.path.dirname(currentPath)
parentDir = currentDir[:currentDir.rfind(os.path.sep)]
grandparentDir = os.path.dirname(parentDir)
sys.path.insert(0, parentDir)
sys.path.insert(0, grandparentDir)
print(sys.path)


from Alert_Popup import GUIManager
from Log_Parsing_Module.ParsedLog import ParsedLog
from Log_Parsing_Module.LogParserManager import LogParserManager
from datetime import datetime
from typing import Any



def test_alert():
    fields : Dict[str, Any] = {"timestamp" : datetime.fromisoformat("2025-10-18T21:13:08.098087+00:00"), 
                                      "hostname" : "PDCVM", 
                                      "process" : "pipewire", 
                                      "pid" : "2285",
                                      "msg" : "message repeated 8 times: [ spa.alsa: front:0p: (46 suppressed) snd_pcm_avail after recover: Broken pipe]"
                                      }
    
    testParsedLog = ParsedLog(path=Path("/var/log/syslog"), timeFetched=datetime.now(), fields=fields)

    GUIManager.alert(testParsedLog)

test_alert()




    
