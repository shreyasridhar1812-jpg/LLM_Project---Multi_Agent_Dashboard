import requests
import json
import os

def load_similar_learning_data(prompt: str) -> str:
    if not os.path.exists("learning_data.json"):
        return ""
    try:
        with open("learning_data.json", "r", encoding="utf-8") as f:
            data = json.load(f)
    except:
        return ""
        
    examples = []
    prompt_words = set(prompt.lower().split())
    
    for entry in data:
        if entry.get("rating", 0) >= 4:
            q_words = set(entry.get("query", "").lower().split())
            if len(prompt_words & q_words) > 0:
                examples.append(f"Query: {entry.get('query')}\nAnswer: {entry.get('preferred_output')}")
                
    if examples:
        return "Improve response using previous high-rated answers:\n" + "\n\n".join(examples[:3]) + "\n\n"
    return ""

def call_ollama(prompt: str, model: str = "mistral", format: str = None, num_predict: int = 500) -> str:
    url = "http://localhost:11434/api/generate"
    
    final_prompt = prompt

    payload = {
        "model": model,
        "prompt": final_prompt,
        "stream": False,
        "options": {
            "num_predict": num_predict,
            "temperature": 0.2,
            "top_p": 0.9
        }
    }
    if format:
        payload["format"] = format
        
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        return response.json().get("response", "")
    except Exception as e:
        return f"Error: {str(e)}"

def call_planner_model(prompt: str) -> str:
    return call_ollama(prompt, model="qwen2.5:0.5b", num_predict=150)

def call_executor_model(prompt: str) -> str:
    return call_ollama(prompt, model="mistral", num_predict=500)

def call_critic_model(prompt: str) -> str:
    return call_ollama(prompt, model="qwen2.5:0.5b", num_predict=150)

def call_judge_model(prompt: str) -> str:
    return call_ollama(prompt, model="qwen2.5:0.5b", format="json", num_predict=300)
