import os
import json
import time
import fnmatch
import logging

from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from colorama import Fore, init
from plyer import notification

init(autoreset=True)

# CONFIG faylini oxuyuruq
with open("config.json", "r", encoding="utf-8") as file:
    config = json.load(file)

WATCH_FOLDER = config["watch_folder"]
INTERVAL = config["interval"]
IGNORE = config["ignore"]

# LOG sistemi
logging.basicConfig(
    filename="filewatch.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8"
)


# Ignore siyahisi
def ignored(path):
    parts = os.path.normpath(path).split(os.sep)

    for part in parts:
        for pattern in IGNORE:
            if fnmatch.fnmatch(part, pattern):
                return True

    return False


# Bildiris ve log funksiyasi
def report(message):
    logging.info(message)

    print(Fore.GREEN + "[DEYISIKLIK] " + message)

    try:
        notification.notify(
            title="File Watcher",
            message=message,
            timeout=5
        )
    except Exception as error:
        print(Fore.RED + f"[BILDIRIS XETASI] {error}")


# Watchdog hadiselerini idare edir
class WatchHandler(FileSystemEventHandler):

    def __init__(self):
        self.last_events = {}

    def on_any_event(self, event):

        if event.event_type not in (
            "created", "modified", "deleted", "moved"
        ):
            return

        if event.is_directory:
            return

        paths = [event.src_path]

        if event.event_type == "moved":
            paths.append(event.dest_path)

        if any(ignored(path) for path in paths):
            return

        message = f"{event.event_type}: {event.src_path}"

        if event.event_type == "moved":
            message += f" -> {event.dest_path}"

        # Eyni hadiseni qisa muddet erzinde tekrarlamiriq
        now = time.time()
        key = (event.event_type, event.src_path)

        if key in self.last_events:
            if now - self.last_events[key] < 1:
                return

        self.last_events[key] = now

        report(message)


# Her N saniyeden bir qovlugu skan edir
def scan_folder():

    current_files = set()

    def handle_error(error):
        print(Fore.RED + f"[XETA] {error}")

    try:
        for root, dirs, files in os.walk(
            WATCH_FOLDER,
            onerror=handle_error
        ):

            dirs[:] = [
                d for d in dirs
                if not ignored(os.path.join(root, d))
            ]

            for filename in files:

                path = os.path.join(root, filename)

                if ignored(path):
                    continue

                try:
                    if os.path.isfile(path):
                        current_files.add(path)

                except (OSError, PermissionError) as error:
                    print(
                        Fore.RED +
                        f"[FAYL XETASI] {path}: {error}"
                    )

    except (OSError, PermissionError) as error:
        print(Fore.RED + f"[ICAZE XETASI] {error}")

    return current_files


# Esas proqram
def main():

    os.makedirs(WATCH_FOLDER, exist_ok=True)

    print(Fore.CYAN + "FILE WATCHER BASLADI!")
    print(Fore.YELLOW + f"Qovluq: {WATCH_FOLDER}")
    print(Fore.YELLOW + f"Skan intervali: {INTERVAL} saniye")
    print(Fore.YELLOW + "Dayandirmaq ucun Ctrl+C basin.")

    previous_files = scan_folder()

    observer = Observer()
    handler = WatchHandler()

    observer.schedule(
        handler,
        WATCH_FOLDER,
        recursive=True
    )

    observer.start()

    try:
        while True:

            time.sleep(INTERVAL)

            current_files = scan_folder()

            added = current_files - previous_files
            removed = previous_files - current_files

            for path in added:
                report(f"Yeni fayl: {path}")

            for path in removed:
                report(f"Silinmis fayl: {path}")

            previous_files = current_files

            print(Fore.CYAN + "[SKAN] Qovluq yoxlanildi.")

    except KeyboardInterrupt:
        print(Fore.RED + "\nMonitor dayandirilir...")

    finally:
        observer.stop()
        observer.join()
        print(Fore.CYAN + "Monitor ugurla dayandirildi.")


if __name__ == "__main__":
    main()
    
