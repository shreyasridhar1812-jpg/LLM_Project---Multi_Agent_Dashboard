from ollama_client import call_judge_model
import json

def evaluate_outputs(query: str, normal_output: str, agent_output: str) -> dict:
    prompt = f"""You are an impartial judge evaluating two AI responses to a user query.

Query:
{query}

Normal Model Response:
{normal_output}

Agentic Model Response:
{agent_output}

Evaluate both responses on these 4 metrics (scores from 0-100):

1. task_success_rate:
Percentage of tasks correctly completed.

2. response_accuracy:
Measures correctness of the generated answer.

3. reasoning_quality:
Evaluates whether the model generates logical reasoning steps.

4. action_correctness:
Checks whether the model selects the correct actions for tasks.

IMPORTANT:
- Be fair and unbiased.
- Higher score means better performance.
- The winner must be the model with the better overall performance.

You MUST output STRICT JSON matching this schema exactly, with NO other text:

{{
  "winner": "normal" or "agent",
  "scores": {{
    "normal": {{
      "task_success_rate": <int>,
      "response_accuracy": <int>,
      "reasoning_quality": <int>,
      "action_correctness": <int>
    }},
    "agent": {{
      "task_success_rate": <int>,
      "response_accuracy": <int>,
      "reasoning_quality": <int>,
      "action_correctness": <int>
    }}
  }},
  "reason": "short explanation"
}}
"""

    try:
        raw_result = call_judge_model(prompt)
        result = json.loads(raw_result)

        scores = result.get("scores", {})
        norm = scores.get("normal", {})
        agt = scores.get("agent", {})

        default_metrics = {
            "task_success_rate": 0,
            "response_accuracy": 0,
            "reasoning_quality": 0,
            "action_correctness": 0
        }

        if not isinstance(norm, dict):
            norm = default_metrics.copy()

        if not isinstance(agt, dict):
            agt = default_metrics.copy()

        metrics = [
            "task_success_rate",
            "response_accuracy",
            "reasoning_quality",
            "action_correctness"
        ]

        # Ensure valid integer scores between 0 and 100
        for m in metrics:
            try:
                norm[m] = max(0, min(int(norm.get(m, 0)), 100))
            except:
                norm[m] = 0

            try:
                agt[m] = max(0, min(int(agt.get(m, 0)), 100))
            except:
                agt[m] = 0

        # Calculate average scores
        normal_avg = sum(norm[m] for m in metrics) / len(metrics)
        agent_avg = sum(agt[m] for m in metrics) / len(metrics)

        # Determine winner dynamically
        winner = "agent" if agent_avg > normal_avg else "normal"

        result["winner"] = winner
        result["scores"] = {
            "normal": norm,
            "agent": agt
        }

        # Add fallback reason if missing
        if "reason" not in result or not result["reason"]:
            result["reason"] = (
                f"The {winner} model achieved better overall evaluation scores."
            )

        return result

    except Exception as e:
        return {
            "winner": "Error",
            "scores": {
                "normal": {
                    "task_success_rate": 0,
                    "response_accuracy": 0,
                    "reasoning_quality": 0,
                    "action_correctness": 0
                },
                "agent": {
                    "task_success_rate": 0,
                    "response_accuracy": 0,
                    "reasoning_quality": 0,
                    "action_correctness": 0
                }
            },
            "reason": f"Evaluation failed: {str(e)}"
        }
