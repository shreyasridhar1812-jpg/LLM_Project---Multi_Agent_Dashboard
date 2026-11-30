import json
import os

MEMORY_FILE = "memory.json"

def get_memory_context() -> str:
    if not os.path.exists(MEMORY_FILE):
        return ""
    try:
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:
            memories = json.load(f)
    except Exception:
        return ""
        
    if not memories:
        return ""
        
    context = "<conversation_history>\n"
    for i, mem in enumerate(memories):
        context += f"User: {mem['query']}\nAssistant: {mem['final_answer']}\n\n"
    return context + "</conversation_history>\n"

def update_memory(query: str, final_answer: str):
    memories = []
    if os.path.exists(MEMORY_FILE):
        try:
            with open(MEMORY_FILE, "r", encoding="utf-8") as f:
                memories = json.load(f)
        except Exception:
            pass
            
    memories.append({
        "query": query,
        "final_answer": final_answer
    })
    
    # Keep only last 5 interactions
    memories = memories[-5:]
    
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(memories, f, indent=4)
