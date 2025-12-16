'''
1) Use psutil to grab all current connections (NOT individual packets)
2) Extract IP address, determine if incoming or outgoing
- Figure out the global coordinates of the IP address
- Determine process name
- Add timestamp 
3) Put all this in SQLite database (create if not present at intended location)

Format of each connection dict:
    {
        remoteIPAddress : str
        geoCoordinates: ?
        localPort : int
        remotePart : int
        pid : int
        timestamp : datetime
    }

'''



import psutil
from Storage_Module.DatabaseManager import DatabaseManager
from datetime import datetime
import maxminddb
import time
from datetime import datetime, timedelta
from Log_Parsing_Module.ParsedLog import ParsedLog

aDatabaseManager : DatabaseManager = DatabaseManager("/opt/LUAADS/LUAADS.db")

# DB IP Lite City databased Used: https://db-ip.com/db/download/ip-to-city-lite
IPDatabaseLookupReader = maxminddb.open_database("/opt/LUAADS/dbip-city-lite-2025-11.mmdb")


def getConnectionDicts() -> dict:
    connections : list[ParsedLog] = []

    for currentConnection in psutil.net_connections(kind="inet"):
        noRemoteAddressExists = not currentConnection.raddr
        connectionNotEstablished = currentConnection.status != psutil.CONN_ESTABLISHED
        if connectionNotEstablished or noRemoteAddressExists:
            continue

        remoteIPAddress : str = currentConnection.raddr.ip or "unknown"
        localPort : int = currentConnection.laddr.port or 0
        remotePort : int = currentConnection.raddr.port or 0
        pid : int = currentConnection.pid or 0
        timestamp : datetime = datetime.now()
        isOutgoingConnection : bool = currentConnection.raddr and localPort >= 1024

        processName : str = None

        if(pid is not None):
            try:
                process = psutil.Process(pid=pid)
                processName = process.name()
                if(not processName):
                    processName = "N/A"
            except:
                processName = "N/A"

        curConnectionFields = {
            "remoteIPAddress" : remoteIPAddress,
            "localPort" : localPort,
            "remotePort" : remotePort,
            "pid" : pid,
            "processName" : processName,
            "timestamp" : timestamp,
            "isOutgoing" : isOutgoingConnection
        }

        addIPLookupData(curConnectionFields)

        newConnectionParsedLog = ParsedLog(path="/etc/network", timeFetched=datetime.now(), fields=curConnectionFields)
        
        connections.append(newConnectionParsedLog)

    return connections


# will add the longitude, latitude, city and country of the given IP
def addIPLookupData(curConnectionDict : dict):
    givenIP = curConnectionDict["remoteIPAddress"]
    lookupData = IPDatabaseLookupReader.get(givenIP)
    if not lookupData:
        curConnectionDict["longitude"] = 0
        curConnectionDict["latitude"] = 0
        curConnectionDict["city"] = "Unknown"
        curConnectionDict["country"] = "Unknown"
        return

    # TODO make safe if any dicts return None
    curConnectionDict["longitude"] = lookupData.get("location").get("longitude") or 0
    curConnectionDict["latitude"] = lookupData.get("location").get("latitude") or 0
    curConnectionDict["city"] = lookupData.get("city").get("names").get("en") or 0
    curConnectionDict["country"] = lookupData.get("country").get("names").get("en") or 0


# check if ip in last 5 mins
def checkIfConnectionIsNew(curParsedConnectionLog : ParsedLog) -> bool:
    remoteIP : str = curParsedConnectionLog.fields["remoteIPAddress"]
    currentTime = datetime.now()
    timeFiveMinsAgo = currentTime - timedelta(minutes=5)

    logsToSearch = aDatabaseManager.retrieveParsedLogsByFilter(tableSelection="IPConnectionData", startTime=timeFiveMinsAgo)
    for curLog in logsToSearch:
        otherRemoteIP = curLog.fields["remoteIPAddress"]
        if(otherRemoteIP == remoteIP):
            return False

    return True
    
    

while(True):
    parsedConnectionLogList : list[ParsedLog] = getConnectionDicts()
    for curParsedConnectionLog in parsedConnectionLogList:
        connectionIsNew : bool = checkIfConnectionIsNew(curParsedConnectionLog=curParsedConnectionLog)
        if(connectionIsNew):
            curParsedConnectionLog.isFalsePositive = False
            aDatabaseManager.storeParsedLog(newParsedLog=curParsedConnectionLog, tableSelection="IPConnectionData")
            print(parsedConnectionLogList[0].fields, flush=True)

    IPCycleInterval = aDatabaseManager.getFromConfig("IPCycleInterval")
    print("This is one cycle:", flush=True)
    time.sleep((IPCycleInterval))
