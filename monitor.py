import subprocess
import argparse
import os
from datetime import datetime

def run_script_and_capture_logs(script_path, output_log_path):
    print(f"🚀 Running script: {script_path}")

    # Run the script and capture stdout + stderr
    with open(output_log_path, "w", encoding="utf-8") as log_file:
        process = subprocess.Popen(
            ["python", script_path],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True
        )

        for line in process.stdout:
            print(line, end="")        # Show live output on terminal
            log_file.write(line)       # Write to file

        process.wait()

    print("✅ Script completed. Logs saved.")
    return process.returncode

def run_agent():
    print("\n🤖 Triggering QA Bug Reporter Agent...")
    os.system("python agent.py")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run a Python script and send logs to QA Bug Reporter Agent.")
    parser.add_argument("--run", required=True, help="Path to the Python script to run (e.g., tests/test_login.py)")
    args = parser.parse_args()

    os.makedirs("test_logs", exist_ok=True)
    output_log = "test_logs/sample_log.txt"

    exit_code = run_script_and_capture_logs(args.run, output_log)

    if exit_code != 0:
        print(f"❌ Script exited with code {exit_code}. Proceeding to analysis...")
    else:
        print("✅ Script finished without error, but still sending logs.")

    run_agent()
