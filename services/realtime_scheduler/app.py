import time
import os
import requests

INTERVAL = int(os.environ.get("SCHEDULE_INTERVAL_SECONDS", 900))  # default 15 minutes
TARGET = os.environ.get("REALTIME_URL", "http://realtime:8004/run")

def main():
    print(f"Realtime scheduler starting, POST {TARGET} every {INTERVAL}s")
    while True:
        try:
            r = requests.post(TARGET, timeout=120)
            print("Scheduler request status:", r.status_code, r.text[:200])
        except Exception as e:
            print("Scheduler request failed:", e)
        time.sleep(INTERVAL)

if __name__ == '__main__':
    main()
