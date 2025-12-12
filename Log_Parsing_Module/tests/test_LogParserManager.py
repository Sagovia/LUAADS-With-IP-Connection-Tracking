from unittest.mock import MagicMock
import pytest
from pathlib import Path
from Log_Collection_Module.RawLog import RawLog
from Log_Parsing_Module.ParsedLog import ParsedLog
from Log_Parsing_Module.LogParserManager import LogParserManager
from datetime import datetime

def test_parse():
    # set up
    testLogParserManager = LogParserManager()
    fakeRawLog = MagicMock()

    # test 1, test to make sure invalid syslog doesn't return None, instead should return empty list for ParsedLogs
    fakeRawLog.rawLines = ["blah message"]
    fakeRawLog.path.name = "syslog"
    resultParsedLog : list[ParsedLog] = testLogParserManager.parse(fakeRawLog)
    assert resultParsedLog == [], f"Failed, actual parsed log list was \"{resultParsedLog[0]}\"" # should be empty, to indicate no successfully parsed logs

    # test 2, test regular syslog to make sure it parses as expected
    fakeRawLog.rawLines = ["2025-10-18T21:13:08.098087+00:00 PDCVM pipewire[2285]: message repeated 8 times: [ spa.alsa: front:0p: (46 suppressed) snd_pcm_avail after recover: Broken pipe]"]
    resultParsedLog = testLogParserManager.parse(fakeRawLog)
    assert resultParsedLog[0].fields == {"timestamp" : datetime.fromisoformat("2025-10-18T21:13:08.098087+00:00"), 
                                      "hostname" : "PDCVM", 
                                      "process" : "pipewire", 
                                      "pid" : "2285",
                                      "msg" : "message repeated 8 times: [ spa.alsa: front:0p: (46 suppressed) snd_pcm_avail after recover: Broken pipe]"
                                      }, f"Failed, actual log values were \"{resultParsedLog[0].fields}\""
    
def test_parseRawLogs():
    # set up
    testLogParserManager = LogParserManager()
    fakeRawLog1 = MagicMock()
    fakeRawLog1.path.name = "syslog"
    fakeRawLog1.rawLines = ["2025-10-18T21:13:08.098087+00:00 PDCVM pipewire[2285]: message repeated 8 times: [ spa.alsa: front:0p: (46 suppressed) snd_pcm_avail after recover: Broken pipe]"]
    fakeRawLog2 = MagicMock()
    fakeRawLog2.path.name = "auth.log"
    fakeRawLog2.rawLines = ["2025-10-19T18:08:23.951352+00:00 PDCVM sudo: pam_unix(sudo:session): session opened for user root(uid=0) by vboxuser(uid=1000)"]

    # test 1, make sure it returns a list of ParsedLogs, which includes all logs in the RawLogs list, also tests authlog stuff
    resultParsedLog : list[ParsedLog] = testLogParserManager.parseRawLogs([fakeRawLog1, fakeRawLog2])
    assert resultParsedLog[0].fields == {"timestamp" : datetime.fromisoformat("2025-10-18T21:13:08.098087+00:00"), 
                                      "hostname" : "PDCVM", 
                                      "process" : "pipewire", 
                                      "pid" : "2285",
                                      "msg" : "message repeated 8 times: [ spa.alsa: front:0p: (46 suppressed) snd_pcm_avail after recover: Broken pipe]"
                                      }, f"Failed, actual log values were \"{resultParsedLog[0].fields}\""
    assert resultParsedLog[1].fields == {"timestamp" : datetime.fromisoformat("2025-10-19T18:08:23.951352+00:00"), 
                                      "hostname" : "PDCVM", 
                                      "process" : "sudo", 
                                      "pid" : None, # TODO, maybe change this to something else?
                                      "msg" : "pam_unix(sudo:session): session opened for user root(uid=0) by vboxuser(uid=1000)"
                                      }, f"Failed, actual log values were \"{resultParsedLog[1].fields}\""
    



    

    


    

