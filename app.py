import gradio as gr
from agent import create_state, build_graph

def analyze_log(file):
    # Save uploaded file to test_logs/sample_log.txt
    log_content = file.read().decode("utf-8")
    with open("test_logs/sample_log.txt", "w") as f:
        f.write(log_content)

    # Run the LangGraph-based agent pipeline
    workflow = build_graph()
    final_state = workflow.invoke(create_state())

    return (
        final_state.get("summary", "⚠️ No summary generated."),
        final_state.get("suggestion", "💡 No suggestion generated."),
        final_state.get("issue_url", "❌ No issue created.")
    )

with gr.Blocks(theme=gr.themes.Soft()) as app:
    gr.Markdown(
        """
        <h1 style="text-align: center; color: #4CAF50;">🧪 QA Bug Reporter Agent</h1>
        <p style="text-align: center;">
            Upload your <b>log file</b> and get an <span style="color:orange;">error summary</span>, a <span style="color:blue;">suggested fix</span>, 
            and a <span style="color:green;">GitHub issue link</span> in one click!
        </p>
        """
    )

    with gr.Row():
        file_input = gr.File(label="📁 Upload Log File", file_types=[".txt"], type="binary")
        run_btn = gr.Button("🚀 Analyze Logs")

    with gr.Row():
        summary = gr.Textbox(label="📋 Error Summary", lines=4, interactive=False)
        suggestion = gr.Textbox(label="💡 Suggested Fix", lines=4, interactive=False)
        issue_url = gr.Textbox(label="🔗 GitHub Issue URL", interactive=False)

    run_btn.click(fn=analyze_log, inputs=file_input, outputs=[summary, suggestion, issue_url])

app.launch()
