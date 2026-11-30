import json
import os

LEARNING_FILE = "learning_data.json"
OUTPUT_FILE = "finetune_data.txt"

def build_training_dataset() -> str:
    if not os.path.exists(LEARNING_FILE):
        return "No learning data found."
        
    try:
        with open(LEARNING_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        return f"Error reading learning data: {str(e)}"
        
    if not data:
        return "Learning data is empty."
        
    with open(OUTPUT_FILE, "w", encoding="utf-8") as out:
        for entry in data:
            query = entry.get("query", "")
            ans = entry.get("preferred_output", "")
            if query and ans:
                out.write(f"Instruction: {query}\nResponse: {ans}\n\n")
                
    feedback_count = len(data)
    msg = f"Built dataset with {feedback_count} items."
    if feedback_count >= 20:
        msg += "\nReady for fine-tuning in Colab"
        
    return msg
