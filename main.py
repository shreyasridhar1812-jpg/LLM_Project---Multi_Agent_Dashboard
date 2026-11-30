import re
from fastapi import FastAPI
from pydantic import BaseModel
from ollama_client import call_ollama, call_planner_model, call_executor_model, call_critic_model
from evaluator import evaluate_outputs
from tools import python_tool, web_search_tool, sql_tool, file_reader
from memory_manager import get_memory_context, update_memory
from dataset_builder import build_training_dataset
import log_manager

app = FastAPI()

class QueryRequest(BaseModel):
    query: str

class EvaluateRequest(BaseModel):
    query: str
    normal_output: str
    agent_output: str

@app.post("/normal")
def normal_endpoint(request: QueryRequest):
    response = call_ollama(request.query)
    return {"output": response.strip()}

@app.post("/agent")
def agent_endpoint(request: QueryRequest):
    # Keep existing logic for basic multi-agent compatibility
    prompt = f"""You are an agentic AI system.

You must respond ONLY in this format:

Thought: [your reasoning]
Action: [your action steps]
Observation: [your evaluation]
Final Answer: [your final response]

User Query: {request.query}"""
    raw_response = call_ollama(prompt)
    
    planner = ""
    executor = ""
    critic = ""
    final_answer = raw_response
    
    pattern = r'(?i)(?:\*|_)*\s*(Thought|Action|Observation|Final\s+Answer)\s*(?:\*|_)*\s*:\s*(?:\*|_)*'
    matches = list(re.finditer(pattern, raw_response))
    
    if matches:
        final_answer = ""
        for i, match in enumerate(matches):
            key = match.group(1).lower().replace(" ", "")
            start = match.end()
            end = matches[i+1].start() if i+1 < len(matches) else len(raw_response)
            content = raw_response[start:end].strip()
            
            if "thought" in key:
                planner = content
            elif "action" in key:
                executor = content
            elif "observation" in key:
                critic = content
            elif "finalanswer" in key:
                final_answer = content
                
    if not final_answer:
        final_answer = raw_response

    return {
        "planner_output": planner.strip(),
        "executor_output": executor.strip(),
        "critic_output": critic.strip(),
        "final_answer": final_answer.strip(),
        "raw_agent_trace": raw_response.strip()
    }

@app.post("/agent-loop")
def agent_loop_endpoint(request: QueryRequest):
    memory_context = get_memory_context()
    
    planner_prompt = f"{memory_context}Extract up to 3 strict, actionable steps to solve this query. Output them as a numbered list. Reject vague steps.\nQuery: {request.query}"
    planner_out = call_planner_model(planner_prompt)
    
    steps = []
    for line in planner_out.split("\n"):
        line = line.strip()
        if re.match(r'^\d+\.', line) and len(line) > 10: # Reject vague/empty steps
            steps.append(line)
            if len(steps) == 3:
                break
                
    if not steps:
        steps = ["Analyze query", "Retrieve info", "Format answer"]
    
    execution_trace = []
    
    for step in steps:
        retries = 0
        step_result = ""
        critic_decision = ""
        
        while retries <= 1:
            exec_prompt = f"{memory_context}\nOriginal User Query: {request.query}\nExecute this step: {step}\nCRITICAL: DO NOT GUESS! You MUST use a tool to calculate math or retrieve facts.\nTo use a tool, output exactly:\nAction: <tool_name>\nInput: <input>\nValid tools: python_tool, web_search_tool, sql_tool, file_reader.\nNOTE: If using python_tool, you MUST use print() to output the result."
            step_result = call_executor_model(exec_prompt)
            
            action_match = re.search(r'Action:\s*(.*)', step_result, re.IGNORECASE)
            input_match = re.search(r'Input:\s*(.*)', step_result, re.IGNORECASE)
            
            if action_match and input_match:
                tool_name = action_match.group(1).strip()
                tool_input = input_match.group(1).strip()
                
                tool_output = ""
                try:
                    if "python_tool" in tool_name:
                        tool_output = python_tool(tool_input)
                    elif "web_search_tool" in tool_name:
                        tool_output = web_search_tool(tool_input)
                    elif "sql_tool" in tool_name:
                        tool_output = sql_tool(tool_input)
                    elif "file_reader" in tool_name:
                        tool_output = file_reader(tool_input)
                    else:
                        tool_output = "Error: Invalid tool"
                except Exception as e:
                    tool_output = f"Tool Execution Failed: {str(e)}. Try a different approach."
                    
                step_result = f"{step_result}\nTool Output: {tool_output}"
            
            critic_prompt = f"Critically evaluate this execution result for the step: '{step}'\nResult: {step_result}\nStrictly validate correctness. If incorrect, output 'incorrect' followed by the corrected result on the next line."
            critic_decision = call_critic_model(critic_prompt)
            
            if "incorrect" in critic_decision.lower().split("\n")[0]:
                lines = critic_decision.split("\n")
                if len(lines) > 1:
                    step_result = "\n".join(lines[1:]).strip()
                retries += 1
            else:
                break
                
        execution_trace.append({
            "step": step,
            "result": step_result,
            "critic": critic_decision,
            "retries": retries
        })
        
    final_prompt = f"{memory_context}Based on this execution trace, provide the final answer to the query.\nQuery: {request.query}\nTrace: {execution_trace}"
    final_answer = call_executor_model(final_prompt)
    
    # Update memory
    update_memory(request.query, final_answer)
    
    out = {
        "memory_used": bool(memory_context),
        "memory_context": memory_context,
        "models_used": {
            "planner": "qwen2.5:0.5b",
            "executor": "mistral",
            "critic": "qwen2.5:0.5b"
        },
        "steps": steps,
        "execution_trace": execution_trace,
        "final_answer": final_answer
    }
    
    log_manager.log_request(
        query=request.query,
        normal_output="",
        agent_output=final_answer,
        steps=steps,
        execution_trace=execution_trace,
        metrics={},
        feedback={}
    )
    
    return out

@app.post("/evaluate")
def evaluate_endpoint(request: EvaluateRequest):
    return evaluate_outputs(request.query, request.normal_output, request.agent_output)

@app.post("/build-dataset")
def build_dataset_endpoint():
    result = build_training_dataset()
    return {"message": result}
