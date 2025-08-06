from github_helper import create_github_issue
from langgraph.graph import StateGraph, END
from langchain_core.runnables import RunnableLambda
from typing import TypedDict
from dotenv import load_dotenv
from datetime import datetime, timezone
import requests
import os
import json
import warnings

# 🔇 Suppress DeprecationWarnings
warnings.filterwarnings("ignore", category=DeprecationWarning)

# Load environment variables from .env
load_dotenv()

# 📦 Define state schema
class QAState(TypedDict):
    log_text: str
    summary: str
    suggestion: str
    issue_url: str
    category: str

# 🧱 Initial state
def create_state() -> QAState:
    return {
        "log_text": "",
        "summary": "",
        "suggestion": "",
        "issue_url": "",
        "category": ""
    }

# 📂 Step 1: Parse logs
# 📂 Step 1: Parse logs
def parse_logs(state: QAState) -> QAState:
    print("🔍 Parsing logs...")
    try:
        with open("test_logs/sample_log.txt", "r", encoding="utf-16") as f:
            state["log_text"] = f.read()
    except FileNotFoundError:
        print("❌ Log file not found.")
        state["log_text"] = "No logs found."
    except UnicodeDecodeError:
        print("❌ Could not decode log file properly.")
        state["log_text"] = "Error decoding log file."
    return state

# 🧠 Step 2: Summarize Error with OpenRouter
def summarize_error(state: QAState) -> QAState:
    print("🧠 Summarizing error with OpenRouter...")
    try:
        model = os.getenv("OPENROUTER_MODEL")
        api_key = os.getenv("OPENROUTER_API_KEY")

        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }

        prompt = f"Summarize this log:\n{state['log_text']}"

        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": "You are a helpful assistant that summarizes technical error logs."},
                {"role": "user", "content": prompt}
            ]
        }

        response = requests.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=payload)
        response.raise_for_status()
        result = response.json()
        state["summary"] = result["choices"][0]["message"]["content"].strip()
    except Exception as e:
        print(f"❌ OpenRouter summarization failed: {e}")
        state["summary"] = "Error summarizing logs."
    return state

# 💡 Step 3: Suggest Fix with OpenRouter
def suggest_fix(state: QAState) -> QAState:
    print("💡 Suggesting a possible fix with OpenRouter...")
    try:
        model = os.getenv("OPENROUTER_MODEL")
        api_key = os.getenv("OPENROUTER_API_KEY")

        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }

        prompt = f"Suggest a fix for this error:\n{state['summary']}"

        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": "You are a helpful assistant for suggesting bug fixes in code."},
                {"role": "user", "content": prompt}
            ]
        }

        response = requests.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=payload)
        response.raise_for_status()
        result = response.json()
        state["suggestion"] = result["choices"][0]["message"]["content"].strip()
    except Exception as e:
        print(f"❌ OpenRouter suggestion failed: {e}")
        state["suggestion"] = "Could not generate fix suggestion."
    return state

# 🧠 Step 4: Classify Log
def classify_log_llm(state: QAState) -> QAState:
    print("📊 Classifying log with OpenRouter...")
    try:
        model = os.getenv("OPENROUTER_MODEL")
        api_key = os.getenv("OPENROUTER_API_KEY")

        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }

        prompt = f"""Classify this error summary into one of the following categories: 
        TokenError, DatabaseError, TimeoutError, ConnectionError, APIError, AuthenticationError, Other.
        Summary: {state['summary']}
        Reply with just the category name."""

        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": "You are a classifier that returns only one category name."},
                {"role": "user", "content": prompt}
            ]
        }

        response = requests.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=payload)
        response.raise_for_status()
        result = response.json()
        classification = result["choices"][0]["message"]["content"].strip()
        state["category"] = classification
    except Exception as e:
        print(f"❌ Classification failed: {e}")
        state["category"] = "Unclassified"
    return state

# 🐛 Step 5: Create GitHub Issue
def raise_issue(state: QAState) -> QAState:
    print("📤 Creating real GitHub issue...")
    title = f"AutoBugAgent: [{state['category']}] Test Failure"
    body = (
        f"### Summary\n{state['summary']}\n\n"
        f"### Suggested Fix\n{state['suggestion']}\n\n"
        f"### Logs\n```\n{state['log_text']}\n```"
    )
    issue_url = create_github_issue(title, body)
    state["issue_url"] = issue_url
    return state

# 📣 Step 6: Send Slack Notification
def send_slack_notification(state: QAState) -> QAState:
    print("📣 Sending Slack notification...")
    webhook_url = os.getenv("SLACK_WEBHOOK_URL")
    if not webhook_url:
        print("❌ Slack webhook URL not found.")
        return state

    slack_id = "U094FBJV5V3"  # Replace with your Slack ID

    message = {
        "text": f"""
🚨 *New Bug Reported!* <@{slack_id}>
*Category:* {state['category']}
*Summary:* {state['summary']}
🔧 *Fix:* {state['suggestion']}
🔗 *GitHub:* {state['issue_url']}
"""
    }

    try:
        response = requests.post(webhook_url, json=message)
        if response.status_code == 200:
            print("✅ Slack notification sent!")
        else:
            print(f"❌ Slack message failed: {response.text}")
    except Exception as e:
        print(f"❌ Slack error: {e}")
    return state

# 💾 Step 7: Store Log in History
def store_to_history(state: QAState):
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "log_text": state["log_text"],
        "summary": state["summary"],
        "suggestion": state["suggestion"],
        "category": state["category"],
        "issue_url": state["issue_url"]
    }
    with open("log_history.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")
    print("💾 Log stored in log_history.jsonl")

# ⚙️ LangGraph Workflow
def build_graph():
    graph = StateGraph(QAState)
    graph.add_node("parse_logs", RunnableLambda(parse_logs))
    graph.add_node("summarize_error", RunnableLambda(summarize_error))
    graph.add_node("suggest_fix", RunnableLambda(suggest_fix))
    graph.add_node("classify_log", RunnableLambda(classify_log_llm))
    graph.add_node("raise_issue", RunnableLambda(raise_issue))
    graph.add_node("send_slack", RunnableLambda(send_slack_notification))

    graph.set_entry_point("parse_logs")
    graph.add_edge("parse_logs", "summarize_error")
    graph.add_edge("summarize_error", "suggest_fix")
    graph.add_edge("suggest_fix", "classify_log")
    graph.add_edge("classify_log", "raise_issue")
    graph.add_edge("raise_issue", "send_slack")
    graph.add_edge("send_slack", END)

    return graph.compile()

# 🚀 Entry Point
if __name__ == "__main__":
    if not os.getenv("GITHUB_TOKEN") or not os.getenv("GITHUB_REPO") or not os.getenv("OPENROUTER_API_KEY"):
        print("❌ Please set GITHUB_TOKEN, GITHUB_REPO, and OPENROUTER_API_KEY in your .env file.")
    else:
        workflow = build_graph()
        final_state = workflow.invoke(create_state())
        print("\n✅ Final Output:")
        print(json.dumps(final_state, indent=2))
        store_to_history(final_state)
