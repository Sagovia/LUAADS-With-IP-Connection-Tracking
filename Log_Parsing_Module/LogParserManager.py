from Log_Collection_Module.RawLog import RawLog
from Log_Parsing_Module.ParsedLog import ParsedLog
from Log_Parsing_Module.ParsingStrategies import SyslogParseStrategy, AuthLogParseStrategy
from datetime import datetime
from typing import Dict, Any
from types import FunctionType
from pathlib import Path


class LogParserManager:

    parseStrategySelector : Dict[str, FunctionType]

    def __init__(self):
        self.parseStrategySelector = {"syslog" : SyslogParseStrategy,
                                      "auth.log" : AuthLogParseStrategy
                                    }

    def parse(self, inputRawLog : RawLog) -> list[ParsedLog]:
        rawLogSource : str = inputRawLog.path.name
        parsingStrategy : FunctionType = self.parseStrategySelector[rawLogSource] # select parsing strategy based on log type (from log source)
        returnParsedLogs : list[ParsedLog] = []
        for curLine in inputRawLog.rawLines :
            path : Path = inputRawLog.path
            timeFetched : datetime = datetime.now() # get current time
            fields : Dict[str, Any] = parsingStrategy(curLine)
            if(fields is None): # indicates error when parsing log, invalid log entry, so skip
                continue

            # otherwise log is fine, so add it
            curParsedLog = ParsedLog(path=path, timeFetched=timeFetched, fields=fields)
            returnParsedLogs.append(curParsedLog)
        
        
        return returnParsedLogs

    def parseRawLogs(self, rawLogs : list[RawLog]):
        returnParsedLogs : list[ParsedLog] = []
        for rawLog in rawLogs:
            returnParsedLogs += self.parse(rawLog)

        return returnParsedLogs



