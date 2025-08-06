import streamlit as st
import pandas as pd
import json
from datetime import datetime
import matplotlib.pyplot as plt

st.set_page_config(page_title="Bug Log Analytics", layout="wide")

st.title("📊 Bug Log Analytics Dashboard")

# Load data
def load_data():
    try:
        with open("log_history.jsonl", "r", encoding="utf-8") as f:
            lines = [json.loads(line) for line in f.readlines()]
            return pd.DataFrame(lines)
    except FileNotFoundError:
        st.warning("No log history found.")
        return pd.DataFrame()

df = load_data()

if df.empty:
    st.stop()

# Format timestamp
df["timestamp"] = pd.to_datetime(df["timestamp"])

# 📅 Time range filter
st.sidebar.header("🔍 Filter Logs")
start_date = st.sidebar.date_input("Start date", df["timestamp"].min().date())
end_date = st.sidebar.date_input("End date", df["timestamp"].max().date())

filtered_df = df[(df["timestamp"].dt.date >= start_date) & (df["timestamp"].dt.date <= end_date)]

# 📊 Error Category Count
st.subheader("📌 Error Type Distribution")
if "category" in filtered_df.columns:
    category_count = filtered_df["category"].value_counts()
    st.bar_chart(category_count)
else:
    st.write("No category data found.")

# 📈 Log trend over time
st.subheader("📈 Error Frequency Over Time")
time_series = filtered_df.set_index("timestamp").resample("D").count()["log_text"]
st.line_chart(time_series)

# 📝 Recent Issues
st.subheader("📝 Recent Logged Bugs")
for _, row in filtered_df.tail(5).iterrows():
    st.markdown(f"""
**🕒 {row['timestamp']}**
- 🔹 **Category:** `{row.get('category', 'Unclassified')}`
- 🧠 **Summary:** {row['summary']}
- 🔧 **Suggestion:** {row['suggestion']}
- 🔗 [GitHub Issue]({row['issue_url']})

---
""")

# 💾 Option to Download Logs
st.sidebar.download_button("📥 Download Logs (JSONL)", data=open("log_history.jsonl", "rb"), file_name="log_history.jsonl")

