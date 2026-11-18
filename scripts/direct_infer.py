#!/usr/bin/env python3
"""Direct inference script for the final composition model.

Loads the checkpoint, starts a local HTTP server on port 8000,
and queries it with curl.

Usage:
    python scripts/direct_infer.py
"""

import json
import os
import sys
import time
import threading
import urllib.request
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
import uuid

# Multi-core threading BEFORE any torch imports
os.environ.setdefault("OMP_NUM_THREADS", str(os.cpu_count()))
os.environ.setdefault("MKL_NUM_THREADS", str(os.cpu_count()))
os.environ.setdefault("OPENBLAS_NUM_THREADS", str(os.cpu_count()))
os.environ.setdefault("NUMEXPR_NUM_THREADS", str(os.cpu_count()))
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", str(os.cpu_count()))

import torch

from tinylab.config import Config
from tinylab.train import build_model, ids_to_text_unicode
from tinylab.infer import generate

CHECKPOINT = "checkpoints/final_composition__d256__3l256__lr0p0001__uni__65536__20261117_1913.pt"
PORT = 8000
MODEL_TYPE = "composition"
TOKENIZER_TYPE = "unicode"


def build_and_load():
    """Build model with correct d_ff=512 (matching training config) and load checkpoint."""
    cfg = Config()
    object.__setattr__(cfg.model, "d_ff", 512)  # Training config used d_ff=512
    object.__setattr__(cfg.data, "sequence_length", 4096)
    object.__setattr__(cfg.data, "data_source", "local")

    model = build_model(cfg, MODEL_TYPE)

    print(f"Loading checkpoint: {CHECKPOINT}")
    ckpt = torch.load(CHECKPOINT, map_location="cpu", weights_only=True)
    if "state_dict" in ckpt:
        ckpt = ckpt["state_dict"]
    if "model_state" in ckpt:
        ckpt = ckpt["model_state"]
    model.load_state_dict(ckpt, strict=False)
    model.eval()
    print("Checkpoint loaded successfully.")
    print(f"  Model params: {sum(p.numel() for p in model.parameters()):,}")
    return model


def encode_unicode(text):
    """Encode text using unicode tokenizer (char ord + 11)."""
    return [ord(c) + 11 for c in text]


def decode_unicode(ids, show_special=False):
    """Decode token IDs using unicode tokenizer."""
    return ids_to_text_unicode(ids, show_special=show_special)


def do_chat(model, messages, max_tokens=256, temperature=0.0, top_p=0.95):
    """Generate response to chat messages."""
    prompt = ""
    for msg in messages:
        role = msg["role"]
        content = msg["content"]
        if role == "user":
            prompt += f"<|atom:tinylab:v0:turn:user:start|>\n{content}"
        elif role == "assistant":
            prompt += f"<|atom:tinylab:v0:turn:assistant:start|>\n{content}"
        elif role == "system":
            prompt += f"<|atom:tinylab:v0:turn:user:start|>\n{content}"

    tokens = torch.tensor(encode_unicode(prompt), dtype=torch.long)
    tokens = tokens.unsqueeze(0)  # [1, seq_len]

    with torch.no_grad():
        generated, tok_s = generate(
            model,
            tokens,
            tokenizer=None,
            tokenizer_type=TOKENIZER_TYPE,
            max_new_tokens=max_tokens,
            temperature=temperature,
            top_p=top_p,
        )

    return decode_unicode(generated[0].tolist()), tok_s


# ---------------------------------------------------------------------------
# HTTP Handler (OpenAI-compatible format)
# ---------------------------------------------------------------------------

class OpenAIHandler(BaseHTTPRequestHandler):
    """Handles /v1/chat/completions requests in OpenAI API format."""

    def do_POST(self):
        if self.path != "/v1/chat/completions":
            self.send_error(404, "Not found")
            return

        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length)
        request = json.loads(body)

        messages = request.get("messages", [])
        max_tokens = request.get("max_tokens", request.get("max_new_tokens", 256))
        temperature = request.get("temperature", 0.7)
        top_p = request.get("top_p", 0.95)

        start_time = time.time()
        response_text, tok_s = handler_chat(messages, max_tokens, temperature, top_p)
        elapsed = time.time() - start_time

        response = {
            "id": f"chatcmpl-{uuid.uuid4().hex[:12]}",
            "object": "chat.completion",
            "created": int(time.time()),
            "model": request.get("model", "tinylab"),
            "choices": [
                {
                    "index": 0,
                    "message": {"role": "assistant", "content": response_text},
                    "finish_reason": "stop",
                }
            ],
            "usage": {
                "prompt_tokens": 0,
                "completion_tokens": len(response_text.split()),
                "total_tokens": len(response_text.split()),
                "elapsed_s": round(elapsed, 3),
            },
        }

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(response, indent=2).encode())

    def do_GET(self):
        if self.path == "/v1/models":
            response = {
                "object": "list",
                "data": [
                    {
                        "id": "tinylab/composition",
                        "object": "model",
                        "created": int(time.time()),
                        "owned_by": "tinylab",
                    }
                ],
            }
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(response, indent=2).encode())
        elif self.path == "/health":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "ok"}).encode())
        else:
            self.send_error(404, "Not found")

    def log_message(self, format, *args):
        pass


# ---------------------------------------------------------------------------
# Global handler reference
# ---------------------------------------------------------------------------

handler_chat = None  # type: ignore


def main():
    model = build_and_load()

    # Set up the handler function
    global handler_chat
    handler_chat = lambda msgs, max_t, temp, top_p: do_chat(
        model, msgs, max_tokens=max_t, temperature=temp, top_p=top_p
    )

    # Start server in background thread
    server = HTTPServer(("0.0.0.0", PORT), OpenAIHandler)
    server_thread = threading.Thread(target=server.serve_forever, daemon=True)
    server_thread.start()

    # Wait for server to be ready
    time.sleep(0.5)

    # --- Query the model ---
    question = "What is 2 + 2?"
    print(f"\n>>> Question: {question}")
    print("(Running inference on CPU...)")

    result = query_server([{"role": "user", "content": question}])
    answer = result["choices"][0]["message"]["content"]
    print(f"\n>>> Answer: {answer}")
    print()

    # Print raw curl example for reproducibility
    print("To query again with curl:")
    print(f'curl -s http://localhost:{PORT}/v1/chat/completions \\')
    print(f'  -H "Content-Type: application/json" \\')
    print(f'  -d \'{{"model":"tinylab/composition","messages":[{"role":"user","content":"YOUR_QUESTION"}]}}\'')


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


if __name__ == "__main__":
    main()
