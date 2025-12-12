import re
from datetime import datetime

def SyslogParseStrategy(logLine : str):
    regexPattern = re.compile(r'''
                    ^
                    (?:<\d+>\d\s+)?                                  
                    (?P<timestamp>
                        \d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}          
                        (?:\.\d+)?                                   
                        (?:Z|[+-]\d{2}:\d{2})                        
                    )
                    \s+
                    (?P<hostname>\S+)
                    \s+
                    (?P<process>[^\s\[]+)                      
                    (?:\[(?P<pid>\d+)\])?                      
                    :?\s*                                        
                    (?P<msg>.*)$
                    ''', re.VERBOSE) # allow multiline regex
    match = regexPattern.match(logLine)
    if(match is None):
        return None
    returnDict = match.groupdict()
    returnDict["timestamp"] = datetime.fromisoformat(returnDict["timestamp"]) # convert time string to datetime object for easy use later
    return returnDict
    
def AuthLogParseStrategy(logLine : str):
    regexPattern = re.compile(r'''
                    ^(?P<timestamp>\d{4}-\d{2}-\d{2}T       
                    \d{2}:\d{2}:\d{2}(?:\.\d+)?         
                    (?:Z|[+-]\d{2}:\d{2})               
                    )\s+
                    (?P<hostname>\S+)\s+                    
                    (?P<process>[^\s\[:]+)                 
                    (?::|\[(?P<pid>\d+)\]:)\s*             
                    (?P<msg>.+)$ 
                    ''', re.VERBOSE) # allow multiline regex
    match = regexPattern.match(logLine)
    if(match is None):
        return None
    returnDict = match.groupdict()
    returnDict["timestamp"] = datetime.fromisoformat(returnDict["timestamp"]) # convert time string to datetime object for easy use later
    return returnDict
