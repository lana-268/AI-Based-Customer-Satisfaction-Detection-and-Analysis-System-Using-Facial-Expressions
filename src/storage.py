import csv
import os
from datetime import datetime

# Path to our CSV file inside the data/ folder
DATA_FILE = os.path.join("data", "emotions.csv")

def init_storage():
    """
    Create the CSV file with header if it doesn't exist yet.
    """
    # Make sure data/ folder exists
    if not os.path.exists("data"):
        os.makedirs("data")

    file_exists = os.path.isfile(DATA_FILE)

    if not file_exists:
        # Create file and write header row
        with open(DATA_FILE, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["datetime", "date", "time", "emotion", "satisfaction"])

def save_record(emotion, satisfaction):
    """
    Add one new row to emotions.csv with current time, emotion, and satisfaction level.
    """
    now = datetime.now()
    dt_str = now.isoformat(timespec="seconds")       # e.g. 2025-12-09T17:25:10
    date_str = now.date().isoformat()               # e.g. 2025-12-09
    time_str = now.time().strftime("%H:%M:%S")      # e.g. 17:25:10

    # Open file in "append" mode and write one row
    with open(DATA_FILE, mode="a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([dt_str, date_str, time_str, emotion, satisfaction])