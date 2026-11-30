import sys
import io
from pathlib import Path

def python_tool(input_code: str) -> str:
    original_stdout = sys.stdout
    redirected_output = sys.stdout = io.StringIO()
    try:
        exec(input_code)
        result = redirected_output.getvalue()
    except Exception as e:
        result = str(e)
    finally:
        sys.stdout = original_stdout
    return f"Action: python_tool\nInput: {input_code}\nOutput: {result.strip()}"

def web_search_tool(query: str) -> str:
    result = "Mock search results for: " + query
    return f"Action: web_search_tool\nInput: {query}\nOutput: {result}"

def sql_tool(query: str) -> str:
    result = "Mock database response for: " + query
    return f"Action: sql_tool\nInput: {query}\nOutput: {result}"

def file_reader(file_path: str) -> str:
    try:
        path = Path(file_path)
        result = path.read_text(encoding='utf-8')
    except Exception as e:
        result = str(e)
    return f"Action: file_reader\nInput: {file_path}\nOutput: {result}"
