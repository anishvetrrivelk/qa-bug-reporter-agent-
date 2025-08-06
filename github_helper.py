import os
import requests
from dotenv import load_dotenv

# ✅ Load environment variables from a .env file
load_dotenv()

# ✅ Get GitHub token and repository name from environment
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
GITHUB_REPO = os.getenv("GITHUB_REPO")

# ✅ Function to create an issue on GitHub
def create_github_issue(title: str, body: str) -> str:
    # GitHub API endpoint for creating issues
    url = f"https://api.github.com/repos/{GITHUB_REPO}/issues"

    # Headers with auth token and expected content type
    headers = {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json"
    }

    # Payload for the issue
    data = {
        "title": title,
        "body": body
    }

    # 🔁 Make POST request to GitHub API
    response = requests.post(url, headers=headers, json=data)

    # ✅ Success: Return issue URL
    if response.status_code == 201:
        issue_url = response.json()["html_url"]
        print(f"✅ Issue created: {issue_url}")
        return issue_url
    else:
        # ❌ Failure: Print error and return fallback string
        print("❌ Failed to create issue:", response.text)
        return "Failed to create issue"
