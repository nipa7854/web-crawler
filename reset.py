import os
import subprocess

DB_FILE = "crawl_data.db"

def reset_database():
    # 1. Delete old database if exists
    if os.path.exists(DB_FILE):
        os.remove(DB_FILE)
        print(f"[RESET] Old database '{DB_FILE}' deleted.")
    else:
        print(f"[RESET] No existing database found. Starting fresh.")

    # 2. Run crawler to create new database
    print("[RESET] Starting new crawl...")
    try:
        subprocess.run(["python", "crawler.py"], check=True)
    except subprocess.CalledProcessError as e:
        print("[ERROR] Crawler failed:", e)
        return

    print("[RESET] Crawl completed. Database refreshed!")

if __name__ == "__main__":
    reset_database()
