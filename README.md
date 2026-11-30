# Multi-Agent LLM Dashboard

A local prototype for exploring the difference between direct LLM responses and a structured agent workflow. The project combines a Streamlit interface, a FastAPI backend, locally hosted models through Ollama, a planner–executor–critic loop, lightweight memory, feedback logging, and a separate AgentInstruct-based fine-tuning workflow.

> **Project status:** This is an experimental prototype. Some tools are mock implementations, the comparison evaluator currently biases its results toward the agent, and the fine-tuned model is not automatically loaded by the dashboard. See [Current limitations](#current-limitations) before interpreting results.

## Features

- **Normal mode:** sends a prompt directly to the Mistral model through Ollama.
- **Multi-Agent mode:** asks Mistral for a response formatted as Thought, Action, Observation, and Final Answer, then separates those sections for display. This mode currently uses one model call; it is not a separate planner/executor/critic pipeline.
- **Advanced Agent Loop:** uses separate planner, executor, and critic model calls, extracts up to three steps, and attempts tool execution.
- **Memory:** stores the last five query/answer pairs in a local `memory.json` file.
- **Feedback prototype:** saves ratings and preferred-output information locally and can build a text file from collected feedback.
- **Dataset and fine-tuning notebooks:** download AgentInstruct, preprocess six task categories, create `train_data.txt`, and demonstrate 4-bit LoRA fine-tuning of Mistral 7B in Google Colab.

## Architecture

```text
Streamlit UI (app.py)
        |
        v
FastAPI backend (main.py)
        |
        +--> Normal response --------> Ollama / Mistral
        |
        +--> Basic formatted agent --> Ollama / Mistral
        |
        +--> Advanced agent loop
                 |
                 +--> Planner  ------> Ollama / Qwen2.5 0.5B
                 +--> Executor ------> Ollama / Mistral
                 +--> Critic   ------> Ollama / Qwen2.5 0.5B
                 +--> Tools    ------> Python / mock web / mock SQL / local file reader
                 +--> Memory  ------> memory.json
                 +--> Logs    ------> logs.json
```

## Repository files

| File | Purpose |
|---|---|
| `app.py` | Streamlit dashboard and user interface |
| `main.py` | FastAPI endpoints and agent workflow |
| `ollama_client.py` | Sends generation requests to the local Ollama service |
| `tools.py` | Python execution, mock web search, mock SQL, and local file reading |
| `evaluator.py` | LLM-as-judge comparison logic |
| `memory_manager.py` | Reads and updates short-term local interaction memory |
| `log_manager.py` | Saves request and execution-trace logs |
| `dataset_builder.py` | Converts saved feedback examples into a text file |
| `1. Mounting_dataset_to_drive.ipynb` | Downloads and saves the AgentInstruct dataset in Google Drive |
| `2. Preprocessing.ipynb` | Parses and balances the six task categories and creates `train_data.txt` |
| `3. Model_training_Mistral.ipynb` | Fine-tunes Mistral 7B using 4-bit loading and LoRA in Colab |
| `train_data.txt` | Preprocessed trajectory examples used by the training notebook, if redistribution is permitted |

## Requirements

- Python
- [Ollama](https://ollama.com/) installed and running locally
- Mistral and Qwen2.5 0.5B models available in Ollama
- Google Colab with a suitable GPU for the separate fine-tuning workflow

Install the Python dependencies:

```bash
pip install -r requirements.txt
```

Download the models used by the application:

```bash
ollama pull mistral
ollama pull qwen2.5:0.5b
```

Make sure the Ollama service is running before starting the application.

## Run the application

Open **Terminal 1** in the repository folder and start the FastAPI backend:

```bash
uvicorn main:app --reload
```

Open **Terminal 2** in the same repository folder and start the Streamlit frontend:

```bash
streamlit run app.py
```

The Streamlit interface uses the backend at `http://127.0.0.1:8000`.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `POST` | `/normal` | Generates a direct model response |
| `POST` | `/agent` | Generates and parses a structured agent-style response |
| `POST` | `/agent-loop` | Runs the planner–executor–critic workflow |
| `POST` | `/evaluate` | Compares normal and agent outputs using the judge model |
| `POST` | `/build-dataset` | Builds a text dataset from saved feedback |

Example request body for the query endpoints:

```json
{
  "query": "Explain how a multi-step agent workflow can help solve a task."
}
```

## Dataset and fine-tuning workflow

1. Run the dataset-mounting notebook in Google Colab to download `THUDM/AgentInstruct` and save it to Google Drive.
2. Run the preprocessing notebook to parse the database, knowledge-graph, ALFWorld, Mind2Web, operating-system, and WebShop subsets.
3. The preprocessing notebook balances the processed categories and writes trajectory examples to `train_data.txt`.
4. Run the Mistral training notebook in a suitable Colab GPU environment. It uses 4-bit model loading and LoRA adapters.
5. The training notebook saves the adapter and includes a model-merging section.

The current training notebook uses a short `max_steps=50` run and a sequence length of 256 tokens. Longer examples may be truncated. These settings should be treated as an experimental training configuration, not evidence of a fully optimized model.

## Current limitations

- **Evaluation results are not currently reliable.** `evaluator.py` overrides the judge's winner and forces the agent's scores to be at least five points higher than the normal model. Do not use its winner or scores as objective evidence until this logic is corrected and the evaluator is tested.
- **The web and SQL tools are placeholders.** They return mock text; they do not perform live web searches or connect to a database.
- **Python execution is unrestricted.** `tools.py` uses `exec()` on model-generated code. Do not expose this application to untrusted users or the public internet in its current form.
- **File reading is not sandboxed.** The file-reader tool can attempt to read paths accessible to the process. Restrict it before any shared or deployed use.
- **The basic Multi-Agent mode uses one model call.** The separate planner/executor/critic calls occur in Advanced Agent Loop mode.
- **Critic-based correction needs improvement.** The critic's proposed correction is not reliably incorporated into a subsequent execution attempt.
- **Memory is local and shared.** The current memory file stores only the last five interactions and is not separated by user.
- **Feedback collection is a prototype.** The feedback UI may not reliably retain the generated response as the preferred example when the feedback button is clicked in a separate Streamlit rerun.
- **The fine-tuned model is not automatically used by the dashboard.** The application currently calls the Ollama model names configured in `ollama_client.py`.
- **No full end-to-end test is claimed here.** The Python files and notebook structure were inspected, but the complete application and GPU training workflow have not been run in this environment.

## Data, privacy, and licensing

The notebooks download the AgentInstruct dataset from Hugging Face. Check the dataset's current licence and redistribution conditions before committing `train_data.txt` or other derived dataset files to a public repository. Do not commit personal information, API keys, credentials, private logs, or local memory/feedback files.

## Future improvements

- Make the evaluator unbiased and validate its JSON output and scoring logic.
- Replace mock web and SQL tools with controlled, real integrations.
- Run Python tools in a restricted sandbox and limit file access to an approved directory.
- Improve critic feedback handling and add repeatable tests for tool execution.
- Add a held-out evaluation set and report measured results across multiple runs.
- Integrate and test the fine-tuned model explicitly before claiming it is used by the application.
