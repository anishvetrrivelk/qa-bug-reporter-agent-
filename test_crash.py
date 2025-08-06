# test_crash.py

import json
import sqlite3
import requests

def simulate_file_error():
    print("🔍 Simulating file error...")
    with open("non_existent_file.txt", "r") as f:
        f.read()

def simulate_api_error():
    print("🌐 Simulating API error...")
    response = requests.get("https://api.invalidurl.dev/data")
    response.raise_for_status()  # Will raise HTTPError

def simulate_database_error():
    print("🗃️ Simulating database error...")
    conn = sqlite3.connect(':memory:')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM non_existent_table")  # Raises error
    conn.close()

def main():
    try:
        simulate_file_error()
    except Exception as e:
        print(f"[FileError] {e}")

    try:
        simulate_api_error()
    except Exception as e:
        print(f"[APIError] {e}")

    try:
        simulate_database_error()
    except Exception as e:
        print(f"[DatabaseError] {e}")

if __name__ == "__main__":
    main()
