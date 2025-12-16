from Log_Parsing_Module.LogParserManager import LogParserManager
from Log_Collection_Module.LogManager import LogManager
from Storage_Module.DatabaseManager import DatabaseManager
from Frontend.Alert_Popup import GUIManager
import time
from pathlib import Path
from Frontend.main_app import App
import subprocess
import textwrap

aDatabaseManager : DatabaseManager
aLogManager : LogManager
aLogParserManager : LogParserManager

def createCycleManagerDaemon():
    # check if ~/.config/systemd/user has cycleManager.service already, if not create it
    homePath : Path = Path.home()
    pathToService : Path = homePath / ".config/systemd/user/cycleManager.service"
    
    if not pathToService.exists(): 
        # create the .service file
        pathToProjectDirectory = Path(__file__).parent.resolve()
        pathToCycleManagerProgram = pathToProjectDirectory / "cycleManager.py"
        pathToPython = pathToProjectDirectory / "venv/bin/python3"
        # Please don't update the spacing, it's intentional
        serviceContent = textwrap.dedent(f"""\
[Unit]
Description=LUAADS Background Fetch-Parse-Analyze Cycle Manager
After=network.target

[Service]
ExecStart={pathToPython} -u {pathToCycleManagerProgram}
Restart=always
RestartSec=5
WorkingDirectory={pathToProjectDirectory}
StandardOutput=append:/tmp/cycleManager.log
StandardError=append:/tmp/cycleManager.err

[Install]
WantedBy=default.target""")
        pathToService.write_text(serviceContent)

def createConnectionTrackerDaemon():
     # check if ~/.config/systemd/user has cycleManager.service already, if not create it
    homePath : Path = Path.home()
    pathToService : Path = homePath / ".config/systemd/user/connectionTracker.service"
    
    if not pathToService.exists(): 
        # create the .service file
        pathToProjectDirectory = Path(__file__).parent.resolve()
        pathToConnectionTrackerProgram = pathToProjectDirectory / "connectionTracker.py"
        pathToPython = pathToProjectDirectory / "venv/bin/python3"
        # Please don't update the spacing, it's intentional
        serviceContent = textwrap.dedent(f"""\
[Unit]
Description=LUAADS Connection Tracker
After=network.target

[Service]
ExecStart={pathToPython} -u {pathToConnectionTrackerProgram}
Restart=always
RestartSec=5
WorkingDirectory= {pathToProjectDirectory}
StandardOutput=append:/tmp/connectionTracker.log
StandardError=append:/tmp/connectionTracker.err

[Install]
WantedBy=default.target""")
        pathToService.write_text(serviceContent)


def createServiceForDaemon():
    createCycleManagerDaemon()
    createConnectionTrackerDaemon()

def launchCycleManagerDaemon():
    # Launches the cycleManager daemon
    subprocess.run(["systemctl", "--user", "daemon-reload"])
    subprocess.run(["systemctl", "--user", "enable", "cycleManager.service"])
    subprocess.run(["systemctl", "--user", "start", "cycleManager.service"])

def launchConnectionTrackerDaemon():
    # Launches the connectionTracker daemon
    subprocess.run(["systemctl", "--user", "daemon-reload"])
    subprocess.run(["systemctl", "--user", "enable", "connectionTracker.service"])
    subprocess.run(["systemctl", "--user", "start", "connectionTracker.service"])




def launchDaemons():
    launchCycleManagerDaemon()
    launchConnectionTrackerDaemon()


# TODO maybe update collection module to save to SQL immediately

# Inside Core subsystem
def start():
    # set up daemon
    createServiceForDaemon()
    launchDaemons()



    # set up all needed subsystems
    global aDatabaseManager
    global aLogManager
    global aLogParserManager
    aDatabaseManager = DatabaseManager("/opt/LUAADS/LUAADS.db")
    aLogManager = LogManager(aDatabaseManager)
    aGUIManager : GUIManager = GUIManager()
    anApp : App = App(aDatabaseManager=aDatabaseManager)
    anApp.mainloop()


def close():
    # Run any module closes required to save all data before app shutdown
    aLogManager.close()


    
    

start()



    

