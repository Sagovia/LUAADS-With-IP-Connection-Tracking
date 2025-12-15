#!/bin/bash
set -e # Abort install if any errors

# Make app directory
APP_DIR="/opt/LUAADS"
sudo mkdir -p "$APP_DIR"
sudo cp -r . "$APP_DIR"
sudo chown -R $USER:$USER "$APP_DIR"

# Create python venv
python3 -m venv "$APP_DIR/venv"
source "$APP_DIR/venv/bin/activate"
pip install --upgrade pip
pip install -r "$APP_DIR/requirements.txt"
deactivate

# Give user proper permissions
sudo usermod -aG adm "$USER"
echo "You'll need to log out and log back in for the permissions to work"

# USER_HOME=$(getent passwd $SUDO_USER | cut -d: -f6)

# Create user-level daemon
sudo cat > ~/.config/systemd/user/cycleManager.service <<EOF
[Unit]
Description=LUAADS Background Fetch-Parse-Analyze Cycle Manager
After=network.target

[Service]
ExecStart=$APP_DIR/venv/bin/python3 -u $APP_DIR/cycleManager.py
Restart=always
RestartSec=5
WorkingDirectory=$APP_DIR
StandardOutput=append:/tmp/cycleManager.log
StandardError=append:/tmp/cycleManager.err

[Install]
WantedBy=default.target
EOF

# Load daemon
systemctl --user daemon-reload
systemctl --user enable cycleManager.service
systemctl --user start cycleManager.service

# Create user-level daemon for IP Connection tracking
sudo cat > ~/.config/systemd/user/connectionTracker.service <<EOF
[Unit]
Description=LUAADS Connection Tracker
After=network.target

[Service]
ExecStart=$APP_DIR/venv/bin/python3 -u $APP_DIR/connectionTracker.py
Restart=always
RestartSec=5
WorkingDirectory=$APP_DIR
StandardOutput=append:/tmp/connectionTracker.log
StandardError=append:/tmp/connectionTracker.err

[Install]
WantedBy=default.target
EOF

# Load daemon
systemctl --user daemon-reload
systemctl --user enable connectionTracker.service
systemctl --user start connectionTracker.service


# Create desktop file to load GUI
sudo cat > ~/.local/share/applications/LUAADS.desktop <<EOF
[Desktop Entry]
Type=Application
Name=LUAADS
Comment=An interactive log anomaly detection system
Exec=$APP_DIR/venv/bin/python3 $APP_DIR/Core.py
Icon=$APP_DIR/icon.png
Terminal=false
Categories=Utility;Python;
EOF

update-desktop-database ~/.local/share/applications

echo "LUAADS install complete"