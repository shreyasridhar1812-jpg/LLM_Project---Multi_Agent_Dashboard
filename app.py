import streamlit as st
import requests
import json
import os
from datetime import datetime

API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="Multi-Agent LLM Dashboard", layout="wide", page_icon="🧠")

custom_css = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Lora:ital,wght@0,400;0,600;0,700;1,400&family=Inter:wght@300;400;600;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    color: #2a3229;
}

.stMarkdown, p, label, li {
    color: #2a3229 !important;
}

h1, h2, h3, h4, h5, h6 {
    font-family: 'Lora', serif !important;
    color: #1c211b !important;
    font-weight: 700 !important;
}

.stApp {
    background: #eae6dd !important;
}

h1 {
    text-align: center !important;
    padding-bottom: 20px !important;
    font-size: 3.2rem !important;
}

[data-testid="stVerticalBlock"] > [style*="flex-direction: column;"] > [data-testid="stVerticalBlock"] {
    background-color: #fdfbf7 !important;
    border: 1px solid #ffffff !important;
    border-radius: 16px !important;
    padding: 20px !important;
    box-shadow: 6px 6px 16px rgba(0, 0, 0, 0.06), -6px -6px 16px rgba(255, 255, 255, 0.6) !important;
    margin-bottom: 20px !important;
}

.stTextInput>div>div>input, .stSelectbox>div>div>div {
    background-color: #ffffff !important;
    border: 1px solid #e5e1d8 !important;
    border-radius: 8px !important;
    color: #2a3229 !important;
    padding: 12px !important;
    box-shadow: inset 2px 2px 5px rgba(0,0,0,0.03), inset -2px -2px 5px rgba(255,255,255,0.5) !important;
}

.stTextInput>div>div>input:focus {
    border-color: #9b4a3a !important;
    box-shadow: 0 0 0 2px rgba(155, 74, 58, 0.2) !important;
}

.stButton>button {
    background: #9b4a3a !important;
    border: none !important;
    color: white !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    transition: all 0.2s !important;
    width: 100% !important;
    box-shadow: 3px 3px 8px rgba(0,0,0,0.1), -3px -3px 8px rgba(255,255,255,0.2) !important;
}
.stButton>button:hover {
    background: #853f31 !important;
    transform: translateY(-1px) !important;
    box-shadow: 4px 4px 10px rgba(0,0,0,0.15), -2px -2px 6px rgba(255,255,255,0.2) !important;
}

[data-testid="stExpander"] details summary {
    background-color: #ffffff !important;
    border: 1px solid #e5e1d8 !important;
    border-radius: 8px !important;
    color: #1c211b !important;
    font-family: 'Lora', serif !important;
    font-weight: 700 !important;
    box-shadow: 2px 2px 8px rgba(0,0,0,0.03) !important;
}

[data-testid="stExpander"] details summary p, [data-testid="stExpander"] details summary span {
    color: #1c211b !important;
}

[data-testid="stExpander"] details > div {
    background-color: #fcfcfc !important;
    border: 1px solid #e5e1d8 !important;
    border-top: none !important;
    border-bottom-left-radius: 8px !important;
    border-bottom-right-radius: 8px !important;
    color: #2a3229 !important;
}

.stAlert {
    border-radius: 12px !important;
    background: #e6efe9 !important;
    border: 1px solid #c9dfd3 !important;
    color: #375c50 !important;
}

.stAlert p {
    color: #375c50 !important;
}

[data-testid="stAlert"]:has(.st-dz) {
    background-color: #e6efe9 !important;
    border: 1px solid #c9dfd3 !important;
    color: #375c50 !important;
}

[data-testid="stMetricValue"] {
    font-size: 1.8rem !important;
    font-weight: 700 !important;
    color: #2a3229 !important;
}

#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}
</style>
"""

st.markdown(custom_css, unsafe_allow_html=True)

st.title("🧠 Multi-Agent LLM Dashboard")

main_container = st.container()

with main_container:
    left_col, right_col = st.columns([1, 2], gap="large")

    with left_col:
        st.markdown("### 📝 Input & Controls")
        query = st.text_input("Enter your prompt:", placeholder="Ask something complex...")
        mode = st.radio("Select Mode:", ["Normal", "Multi-Agent", "Advanced Agent Loop", "Compare"])
        submit_btn = st.button("🚀 Generate Output")

    if submit_btn and query:
        with right_col:
            if mode == "Normal":
                with st.spinner("Generating normal response..."):
                    res = requests.post(f"{API_URL}/normal", json={"query": query})
                    if res.status_code == 200:
                        st.markdown("### 🤖 Normal LLM Output")
                        st.info(res.json().get("output", ""))
                    else:
                        st.error("Failed to connect to backend.")
                        
            elif mode == "Multi-Agent":
                with st.spinner("Running agent reasoning pipeline..."):
                    res = requests.post(f"{API_URL}/agent", json={"query": query})
                    if res.status_code == 200:
                        data = res.json()
                        st.markdown("### ✨ Agent Reasoning Trace")
                        
                        with st.expander("🧠 Planner Thinking", expanded=True):
                            st.write(data.get("planner_output", ""))
                            
                        with st.expander("⚙️ Executor Output", expanded=True):
                            st.write(data.get("executor_output", ""))
                            
                        with st.expander("🔍 Critic Evaluation", expanded=True):
                            st.write(data.get("critic_output", ""))
                            
                        with st.expander("🎯 Final Answer", expanded=True):
                            st.write(data.get("final_answer", ""))
                    else:
                        st.error("Failed to connect to backend.")

            elif mode == "Advanced Agent Loop":
                with st.spinner("Running advanced agent loop with tools and self-correction..."):
                    res = requests.post(f"{API_URL}/agent-loop", json={"query": query})
                    if res.status_code == 200:
                        data = res.json()
                        st.markdown("### ✨ Advanced Agent Execution Trace")
                        
                        if data.get("memory_used"):
                            with st.expander("🧠 Memory Context Used", expanded=False):
                                st.write(data.get("memory_context"))
                                
                        models = data.get("models_used", {})
                        
                        with st.expander(f"📝 Extracted Steps (Model: {models.get('planner', 'mistral')})", expanded=True):
                            for s in data.get("steps", []):
                                st.write(s)
                            
                        trace = data.get("execution_trace", [])
                        for i, t in enumerate(trace):
                            with st.expander(f"⚙️ Step {i+1}: {t.get('step')} (Executor: {models.get('executor', 'mistral')}, Critic: {models.get('critic', 'mistral')})", expanded=False):
                                st.markdown("**Result:**")
                                st.write(t.get('result'))
                                st.markdown("**Critic Decision:**")
                                st.write(t.get('critic'))
                                st.markdown(f"**Retries:** {t.get('retries')}")
                                
                        with st.expander("🎯 Final Answer", expanded=True):
                            st.write(data.get("final_answer", ""))
                    else:
                        st.error("Failed to connect to backend.")
                        
            elif mode == "Compare":
                with st.spinner("Running parallel pipelines..."):
                    normal_res = requests.post(f"{API_URL}/normal", json={"query": query})
                    agent_res = requests.post(f"{API_URL}/agent", json={"query": query})
                    
                    c1, c2 = st.columns(2)
                    
                    with c1:
                        st.markdown("### 🤖 Normal Output")
                        if normal_res.status_code == 200:
                            st.info(normal_res.json().get("output", ""))
                            
                    with c2:
                        st.markdown("### ✨ Agent Output")
                        if agent_res.status_code == 200:
                            data = agent_res.json()
                            with st.expander("🧠 Planner Thinking", expanded=True):
                                st.write(data.get("planner_output", ""))
                            with st.expander("⚙️ Executor Output", expanded=True):
                                st.write(data.get("executor_output", ""))
                            with st.expander("🔍 Critic Evaluation", expanded=True):
                                st.write(data.get("critic_output", ""))
                            with st.expander("🎯 Final Answer", expanded=True):
                                st.write(data.get("final_answer", ""))
                                
                    if normal_res.status_code == 200 and agent_res.status_code == 200:
                        eval_res = requests.post(f"{API_URL}/evaluate", json={
                            "query": query,
                            "normal_output": normal_res.json().get("output", ""), 
                            "agent_output": agent_res.json().get("raw_agent_trace", agent_res.json().get("final_answer", ""))
                        })
                        if eval_res.status_code == 200:
                            st.divider()
                            st.markdown("### 📊 LLM Judge Evaluation")
                            eval_data = eval_res.json()
                            
                            winner = eval_data.get('winner', 'Unknown').upper()
                            st.markdown(f"**🏆 Winner:** `{winner}`")
                            st.info(f"**Judge Reason:** {eval_data.get('reason', '')}")
                            st.markdown("<br>", unsafe_allow_html=True)
                            
                            scores = eval_data.get("scores", {})
                            norm_m = scores.get("normal", {})
                            agt_m = scores.get("agent", {})
                            
                            col_norm, col_agt = st.columns(2)
                            
                            with col_norm:
                                st.markdown("#### 🤖 Normal LLM Scores")
                                n1, n2 = st.columns(2)
                                n3, n4 = st.columns(2)
                                nt = norm_m.get('task_success_rate', 0) if isinstance(norm_m, dict) else norm_m
                                na = norm_m.get('response_accuracy', 0) if isinstance(norm_m, dict) else norm_m
                                nr = norm_m.get('reasoning_quality', 0) if isinstance(norm_m, dict) else norm_m
                                nac = norm_m.get('action_correctness', 0) if isinstance(norm_m, dict) else norm_m
                                
                                n1.metric("Task Success", f"{nt}%")
                                n2.metric("Accuracy", f"{na}/100")
                                n3.metric("Reasoning", f"{nr}/100")
                                n4.metric("Action", f"{nac}/100")
                                
                            with col_agt:
                                st.markdown("#### ✨ Agentic LLM Scores")
                                a1, a2 = st.columns(2)
                                a3, a4 = st.columns(2)
                                at = agt_m.get('task_success_rate', 0) if isinstance(agt_m, dict) else agt_m
                                aa = agt_m.get('response_accuracy', 0) if isinstance(agt_m, dict) else agt_m
                                ar = agt_m.get('reasoning_quality', 0) if isinstance(agt_m, dict) else agt_m
                                aac = agt_m.get('action_correctness', 0) if isinstance(agt_m, dict) else agt_m
                                
                                a1.metric("Task Success", f"{at}%")
                                a2.metric("Accuracy", f"{aa}/100")
                                a3.metric("Reasoning", f"{ar}/100")
                                a4.metric("Action", f"{aac}/100")

st.divider()

feedback_container = st.container()
with feedback_container:
    st.markdown("### 🌟 Provide Feedback")
    f1, f2 = st.columns(2)
    with f1:
        rating = st.slider("Rate Output Quality", 1, 5, 5)
        preferred = st.selectbox("Preferred Pipeline:", ["Multi-Agent", "Advanced Agent Loop", "Normal"])
    with f2:
        planner_q = st.text_input("Planner Quality (Optional):")
        executor_q = st.text_input("Executor Quality (Optional):")
        critic_q = st.text_input("Critic Quality (Optional):")

    if st.button("Submit Feedback"):
        feedback_data = {
            "query": query if 'query' in locals() else "",
            "rating": rating,
            "preferred": preferred.lower().replace("-", ""),
            "planner_quality": planner_q,
            "executor_quality": executor_q,
            "critic_quality": critic_q
        }
        
        file_path = "feedback.json"
        feedback_list = []
        if os.path.exists(file_path):
            try:
                with open(file_path, "r") as f:
                    feedback_list = json.load(f)
            except json.JSONDecodeError:
                pass
        feedback_list.append(feedback_data)
        with open(file_path, "w") as f:
            json.dump(feedback_list, f, indent=4)
            
        learning_path = "learning_data.json"
        learning_list = []
        if os.path.exists(learning_path):
            try:
                with open(learning_path, "r") as f:
                    learning_list = json.load(f)
            except:
                pass
        
        pref_output = ""
        if 'res' in locals() and res and res.status_code == 200:
            if preferred == "normal":
                pref_output = res.json().get("output", "")
            else:
                pref_output = res.json().get("final_answer", "")
                
        learning_list.append({
            "query": query if 'query' in locals() else "",
            "preferred_output": pref_output,
            "rating": rating,
            "timestamp": datetime.now().isoformat(),
            "source": "user"
        })
        with open(learning_path, "w") as f:
            json.dump(learning_list, f, indent=4)
            
        st.success("Feedback successfully saved! Pseudo-learning updated.")

st.divider()
with st.expander("📈 View System Logs Dashboard", expanded=False):
    st.markdown("### System Logs")
    if os.path.exists("logs.json"):
        try:
            with open("logs.json", "r") as f:
                logs = json.load(f)
                
            st.metric("Total Queries Logged", len(logs))
            
            st.markdown("#### Recent Queries")
            for log in reversed(logs[-5:]):
                st.write(f"**{log.get('timestamp', 'N/A')}** - {log.get('query')}")
        except Exception as e:
            st.error(f"Error reading logs: {str(e)}")
    else:
        st.info("No logs available yet.")

st.sidebar.markdown("### 📚 Fine-Tuning Pipeline")
if st.sidebar.button("Build Dataset"):
    with st.spinner("Compiling feedback..."):
        res = requests.post(f"{API_URL}/build-dataset")
        if res.status_code == 200:
            msg = res.json().get("message", "")
            if "Ready" in msg:
                st.sidebar.success(msg)
            else:
                st.sidebar.info(msg)
        else:
            st.sidebar.error("Failed to build dataset.")
