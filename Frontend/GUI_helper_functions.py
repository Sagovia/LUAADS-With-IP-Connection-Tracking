import tkinter as tk
BG = "#F2A900" #header / background 
TEXT_LIGHT = "#FFFFFF"   
APP_TITLE = "Linux User Account Anomaly Detection"
class GUIHelperFunctions:
    # Code to be reused among the various pages goes here
    @staticmethod
    def create_navigation_bar(curPageSelf, pageOfButtonToDisable : str) -> tk.Frame:
        nav_frame = tk.Frame(curPageSelf, bg=BG) 
        

        homePageButton = tk.Button(
            nav_frame, 
            text="Home Page", 
            font=("Helvetica", 14), 
            bg="white", 
            fg=BG, 
            padx=20, 
            pady=10,
            relief=tk.FLAT,
            command=(lambda: curPageSelf.controller.show_frame("HomePageDashboard")) if curPageSelf.controller else None
        )
        homePageButton.pack(side=tk.LEFT, padx=10)

        logHistoryButton = tk.Button(
            nav_frame, 
            text="Log History", 
            font=("Helvetica", 14), 
            bg="white", 
            fg=BG, 
            padx=20, 
            pady=10,
            relief=tk.FLAT,
            command=(lambda: curPageSelf.controller.show_frame("LogHistoryPage")) if curPageSelf.controller else None
        )
        logHistoryButton.pack(side=tk.LEFT, padx=10)

        configurationSettingsButton = tk.Button(
            nav_frame, 
            text="Configuration Settings", 
            font=("Helvetica", 14), 
            bg="white", 
            fg=BG, 
            padx=20, 
            pady=10,
            relief=tk.FLAT,
            command=(lambda: curPageSelf.controller.show_frame("ConfigSettings")) if curPageSelf.controller else None
        )
        configurationSettingsButton.pack(side=tk.LEFT, padx=10)

        IPConnectionMapButton = tk.Button(
            nav_frame, 
            text="IP Connection Map", 
            font=("Helvetica", 14), 
            bg="white", 
            fg=BG, 
            padx=20, 
            pady=10,
            relief=tk.FLAT,
            command=(lambda: curPageSelf.controller.show_frame("IPConnectionMapPage")) if curPageSelf.controller else None
        )
        IPConnectionMapButton.pack(side=tk.LEFT, padx=10)

        if(pageOfButtonToDisable == "log_history"):
            logHistoryButton.config(state="disabled")
        elif(pageOfButtonToDisable == "homepage"):
            homePageButton.config(state="disabled")
        elif(pageOfButtonToDisable == "config"):
            configurationSettingsButton.config(state="disabled")
        elif(pageOfButtonToDisable == "IPConnectionMap"):
            IPConnectionMapButton.config(state="disabled")
        #elif(pageOfButtonToDisable == "PortTracker"):
        #    configurationSettingsButton.config(state="disabled")

        nav_frame.pack(pady=10)
        return nav_frame

    @staticmethod
    def create_footer(curPageSelf):
        footer = tk.Label(
            curPageSelf,
            text="© 2025 Linux User Account Anomaly Detection",
            font=("Helvetica", 10),
            bg=BG,
            fg=TEXT_LIGHT
        )
        footer.pack(pady=10)

    @staticmethod
    def create_header(curPageSelf):
        tk.Label(curPageSelf, text=APP_TITLE, font=("Helvetica", 26,"bold"), bg=BG, fg=TEXT_LIGHT).pack(pady=18)