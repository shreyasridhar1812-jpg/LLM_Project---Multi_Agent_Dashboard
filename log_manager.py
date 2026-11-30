import json
import os
from datetime import datetime

LOG_FILE = "logs.json"

def log_request(query, normal_output, agent_output, steps, execution_trace, metrics, feedback):
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "query": query,
        "normal_output": normal_output,
        "agent_output": agent_output,
        "steps": steps,
        "execution_trace": execution_trace,
        "metrics": metrics,
        "feedback": feedback
    }
    
    logs = []
    if os.path.exists(LOG_FILE):
        try:
            with open(LOG_FILE, "r") as f:
                logs = json.load(f)
        except json.JSONDecodeError:
            pass
            
    logs.append(log_entry)
    
    with open(LOG_FILE, "w") as f:
        json.dump(logs, f, indent=4)
        
def get_logs():
    if os.path.exists(LOG_FILE):
        try:
            with open(LOG_FILE, "r") as f:
                return json.load(f)
        except json.JSONDecodeError:
            return []
    return []
