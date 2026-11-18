#!/usr/bin/env python3
"""Load the final composition model and query it via the OpenAI-compatible API server."""

import json
import subprocess
import sys
import time
import urllib.request

CHECKPOINT = "checkpoints/final_composition__d256__3l256__lr0p0001__uni__65536__20261117_1913.pt"
PORT = 8000
MODEL_TYPE = "composition"
TOKENIZER_TYPE = "unicode"


def start_server():
    """Start the API server as a subprocess."""
    print(f"Starting API server on port {PORT}...")
    proc = subprocess.Popen(
        [
            sys.executable, "-m", "tinylab.api_server",
            "--checkpoint", CHECKPOINT,
            "--model-type", MODEL_TYPE,
            "--tokenizer-type", TOKENIZER_TYPE,
            "--port", str(PORT),
            "--device", "cpu",
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    # Wait for server to be ready
    for i in range(30):
        try:
            req = urllib.request.Request(f"http://localhost:{PORT}/health")
            with urllib.request.urlopen(req, timeout=2) as resp:
                if resp.status == 200:
                    print("Server is ready.")
                    return proc
        except Exception:
            time.sleep(1)
    proc.terminate()
    print("ERROR: Server failed to start.", file=sys.stderr)
    sys.exit(1)


def query_server(messages, temperature=0.0, max_tokens=256):
    """Send a chat request to the API server."""
    payload = json.dumps({
        "model": "tinylab/composition",
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "top_p": 0.95,
    }).encode()

    req = urllib.request.Request(
        f"http://localhost:{PORT}/v1/chat/completions",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        result = json.loads(resp.read())

    return result


def main():
    proc = start_server()
    try:
        # Ask the first question
        question = "What is 2 + 2?"
        print(f"\n>>> Question: {question}")
        result = query_server([{"role": "user", "content": question}])
        answer = result["choices"][0]["message"]["content"]
        print(f"\n>>> Answer: {answer}")
    finally:
        proc.terminate()
        proc.wait()
        print("\nServer stopped.")


if __name__ == "__main__":
    main()
