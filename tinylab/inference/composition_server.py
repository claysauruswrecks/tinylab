# ============================================================================
# ARCHIVED — mark for archival
# ============================================================================
# This file is marked for archival in the tinylab cleanup (2026-11-23).
# It is dead weight: superseded by the modern training pipeline
# (``python -m tinylab.train``) and the golden on-ramps
# (``make train-composition-ramp`` / ``make bench-composition-*``).
#
# Reason: Standalone bench/profiling script that predates the unified benchmark
# harness (tinylab/bench/runners/ and tinylab/bench/suites/). Not used by the
# golden on-ramp pipeline.
#
# Future integration plan: If any functionality is reusable, migrate it into
# a bench suite under tinylab/bench/suites/ or tinylab/bench/utils/.
# ============================================================================
##!/usr/bin/env python3
"""OpenAI-compatible inference server for the composition model.

Loads the trained final_composition checkpoint and serves it via
/v1/chat/completions endpoint.

Usage:
    python scripts/composition_infer.py
    curl -s http://localhost:8000/v1/chat/completions \
      -H "Content-Type: application/json" \
      -d '{"model":"tinylab/composition","messages":[{"role":"user","content":"What is 2 + 2?"}]}'
"""

import json
import os
import sys
import time
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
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


def build_and_load():
    """Build model with correct d_ff=512 (matching training config) and load checkpoint."""
    cfg = Config()
    object.__setattr__(cfg.model, "d_ff", 512)
    object.__setattr__(cfg.data, "sequence_length", 4096)
    object.__setattr__(cfg.data, "data_source", "local")

    model = build_model(cfg, "composition")

    print(f"Loading checkpoint: {CHECKPOINT}", flush=True)
    ckpt = torch.load(CHECKPOINT, map_location="cpu", weights_only=True)
    if "state_dict" in ckpt:
        ckpt = ckpt["state_dict"]
    if "model_state" in ckpt:
        ckpt = ckpt["model_state"]
    model.load_state_dict(ckpt, strict=False)
    model.eval()
    print("Checkpoint loaded successfully.", flush=True)
    print(f"  Model params: {sum(p.numel() for p in model.parameters()):,}", flush=True)
    return model


def encode_unicode(text):
    """Encode text using unicode tokenizer (raw UTF-8 bytes)."""
    return [ord(c) for c in text]


def decode_unicode(ids, show_special=False):
    """Decode token IDs using unicode tokenizer."""
    return ids_to_text_unicode(ids, show_special=show_special)


def do_chat(model, messages, max_tokens=256, temperature=0.0, top_p=0.95,
            # Repetition suppression
            lz_penalty_enabled=False, lz_alpha=0.15, lz_window=512, lz_buffer=32,
            dry_c_enabled=False, dry_c_lambda=2.0, dry_c_base=2.0,
            dry_c_breakers=None, dry_c_lookback=2048):
    """Generate response to chat messages.

    Builds a prompt from the message history and runs autoregressive
    generation.

    Args:
        model: The trained model.
        messages: List of message dicts with role/content.
        max_tokens: Maximum new tokens to generate.
        temperature: Sampling temperature (0 = greedy).
        top_p: Nucleus sampling threshold.
        lz_penalty_enabled: Apply LZ77 codelength penalty.
        lz_alpha: LZ penalty strength.
        lz_window: LZ sliding window size.
        lz_buffer: LZ buffer for match length encoding.
        dry_c_enabled: Apply DRY-C exponential count penalty.
        dry_c_lambda: DRY-C base penalty.
        dry_c_base: DRY-C exponential base.
        dry_c_breakers: DRY-C sequence breakers.
        dry_c_lookback: DRY-C look-back window.
    """
    prompt = ""
    for msg in messages:
        role = msg["role"]
        content = msg["content"]
        if role == "user":
            prompt += f"<|atom:tinylab:v0:turn:user:start|>{content}"
        elif role == "assistant":
            prompt += f"<|atom:tinylab:v0:turn:assistant:start|>{content}"
        elif role == "system":
            prompt += f"<|atom:tinylab:v0:turn:user:start|>{content}"

    # Add the assistant start token to signal we want a response
    prompt += "<|atom:tinylab:v0:turn:assistant:start|>"

    tokens = torch.tensor(encode_unicode(prompt), dtype=torch.long)
    tokens = tokens.unsqueeze(0)

    with torch.no_grad():
        generated, tok_s = generate(
            model,
            tokens,
            tokenizer=None,
            tokenizer_type="unicode",
            max_new_tokens=max_tokens,
            temperature=temperature,
            top_p=top_p,
            # Repetition suppression
            lz_penalty_enabled=lz_penalty_enabled,
            lz_alpha=lz_alpha,
            lz_window=lz_window,
            lz_buffer=lz_buffer,
            dry_c_enabled=dry_c_enabled,
            dry_c_lambda=dry_c_lambda,
            dry_c_base=dry_c_base,
            dry_c_breakers=dry_c_breakers,
            dry_c_lookback=dry_c_lookback,
        )

    # Extract just the generated portion
    prompt_len = len(tokens[0])
    gen_ids = generated[0][prompt_len:].tolist()
    response_text = decode_unicode(gen_ids)

    return response_text, tok_s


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
        temperature = request.get("temperature", 0.0)
        top_p = request.get("top_p", 0.95)

        # Extract repetition suppression params from request body
        lz_enabled = request.get("lz_penalty_enabled", False)
        dry_enabled = request.get("dry_c_enabled", False)

        try:
            response_text, tok_s = do_chat(
                handler_model, messages,
                max_tokens=max_tokens,
                temperature=temperature,
                top_p=top_p,
                # Repetition suppression
                lz_penalty_enabled=lz_enabled,
                lz_alpha=request.get("lz_alpha", 0.15),
                lz_window=request.get("lz_window", 512),
                lz_buffer=request.get("lz_buffer", 32),
                dry_c_enabled=dry_enabled,
                dry_c_lambda=request.get("dry_c_lambda", 2.0),
                dry_c_base=request.get("dry_c_base", 2.0),
                dry_c_breakers=request.get("dry_c_breakers", None),
                dry_c_lookback=request.get("dry_c_lookback", 2048),
            )
        except Exception as e:
            print(f"ERROR during generation: {e}", flush=True)
            import traceback
            traceback.print_exc()
            self.send_error(500, str(e))
            return

        elapsed = time.time() - handler_start_time
        resp_tokens = len(response_text.split())

        response = {
            "id": f"chatcmpl-{uuid.uuid4().hex[:12]}",
            "object": "chat.completion",
            "created": int(time.time()),
            "model": request.get("model", "tinylab/composition"),
            "choices": [
                {
                    "index": 0,
                    "message": {"role": "assistant", "content": response_text},
                    "finish_reason": "stop",
                }
            ],
            "usage": {
                "prompt_tokens": 0,
                "completion_tokens": resp_tokens,
                "total_tokens": resp_tokens,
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
# Globals
# ---------------------------------------------------------------------------

handler_model = None
handler_start_time = 0


def main():
    global handler_model, handler_start_time

    model = build_and_load()
    handler_model = model

    # Start server
    server = HTTPServer(("0.0.0.0", PORT), OpenAIHandler)
    server_thread = threading.Thread(target=server.serve_forever, daemon=True)
    server_thread.start()

    print(f"\nServer started on http://localhost:{PORT}", flush=True)
    print(f"  POST /v1/chat/completions  - chat completions", flush=True)
    print(f"  GET  /v1/models            - list models", flush=True)
    print(f"  GET  /health               - health check", flush=True)
    print()

    # --- Query the model with the first question ---
    question = "What is 2 + 2?"
    print(f">>> Question: {question}", flush=True)
    print("(Running inference on CPU...)", flush=True)

    handler_start_time = time.time()
    response_text, tok_s = do_chat(
        model,
        [{"role": "user", "content": question}],
        max_tokens=64,
        temperature=0.0,
        top_p=0.95,
    )

    print(f"\n>>> Answer: {response_text!r}", flush=True)
    print(f"    Speed: {tok_s:.1f} tok/s", flush=True)
    print()

    # Also try with temperature=0.7
    print(f">>> Question: {question} (temperature=0.7)", flush=True)
    handler_start_time = time.time()
    response_text2, tok_s2 = do_chat(
        model,
        [{"role": "user", "content": question}],
        max_tokens=64,
        temperature=0.7,
        top_p=0.95,
    )
    print(f">>> Answer: {response_text2!r}", flush=True)
    print(f"    Speed: {tok_s2:.1f} tok/s", flush=True)
    print()

    # Try a second question
    question3 = "List the first 5 prime numbers."
    print(f">>> Question: {question3} (temperature=0.7)", flush=True)
    handler_start_time = time.time()
    response_text3, tok_s3 = do_chat(
        model,
        [{"role": "user", "content": question3}],
        max_tokens=64,
        temperature=0.7,
        top_p=0.95,
    )
    print(f">>> Answer: {response_text3!r}", flush=True)
    print(f"    Speed: {tok_s3:.1f} tok/s", flush=True)
    print()

    # Print curl example
    print("To query again with curl:", flush=True)
    curl_cmd = (
        'curl -s http://localhost:8000/v1/chat/completions '
        '-H "Content-Type: application/json" '
        '-d \'{"model":"tinylab/composition","messages":[{"role":"user","content":"YOUR_QUESTION"}],"temperature":0.0}\''
    )
    print(curl_cmd, flush=True)
    print()
    print("Server is still running. Press Ctrl+C to stop.", flush=True)

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nShutting down...", flush=True)
        server.shutdown()


if __name__ == "__main__":
    main()
