"""
Minimal demo: run an LLM call through the Claude CLI (claude --print).
No API key needed — uses your Claude Pro/Max subscription.
"""

import json
import subprocess
import sys


def ask_claude(prompt: str) -> str:
    """Send a prompt to Claude via CLI and return the final text response."""
    cmd = [
        "claude",
        "--print",
        "--output-format", "json",
    ]

    result = subprocess.run(
        cmd,
        input=prompt.encode(),
        capture_output=True,
    )

    if result.returncode != 0:
        stderr = result.stderr.decode("utf-8", errors="replace")
        raise RuntimeError(f"Claude CLI failed (rc={result.returncode}): {stderr[:200]}")

    stdout = result.stdout.decode("utf-8", errors="replace")

    # Output is JSONL — one JSON object per line
    texts = []
    for line in stdout.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue

        if obj.get("type") == "assistant":
            for block in obj.get("message", {}).get("content", []):
                if block.get("type") == "text":
                    texts.append(block["text"])
        elif obj.get("type") == "result":
            cost = obj.get("total_cost_usd", 0)
            turns = obj.get("num_turns", "?")
            print(f"[turns={turns}  cost=${cost:.4f}]", file=sys.stderr)

    return "\n".join(texts)


if __name__ == "__main__":
    prompt = "What is 2 + 2? Answer in one sentence."
    print(f"Prompt: {prompt}\n")
    response = ask_claude(prompt)
    print(f"Response: {response}")
