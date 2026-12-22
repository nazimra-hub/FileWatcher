File Watcher

A Python-based file monitoring application.

Features
Monitors a folder every 5 seconds.
Detects file creation, modification and deletion.
Records events with timestamps in a log file.
Ignores temporary files such as .tmp and .git.
Displays colored terminal notifications.
Supports desktop notifications.
Handles permission errors.
Stops safely with Ctrl+C.
Technologies
Python
Watchdog
Colorama
Plyer
Logging
JSON
Installation

Install the required libraries:

bash
pip install -r requirements.txt

Usage

Run the application:

bash
python main.py


Press Ctrl+C to stop monitoring.

Configuration

You can change the monitored folder, scan interval and ignored patterns in config.json.
