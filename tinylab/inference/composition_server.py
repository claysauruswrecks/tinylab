#!/usr/bin/env python3
"""OpenAI-compatible inference server for the composition model.

Loads the trained final_composition checkpoint and serves it via
/v1/chat/completions endpoint.

Usage:
    python -m tinylab.inference.composition_server
    curl -s http://localhost:8000/v1/chat/completions \
      -H "Content-Type: application/json" \
      -d '{"model":"tinylab/composition","messages":[{"role":"user","content":"What is 2 + 2?"}]}'
"""

import json
import os
import sys
import time
import threading
import uuid
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler

# Multi-core threading BEFORE any torch imports
os.environ.setdefault("OMP_NUM_THREADS", str(os.cpu_count() or 1))
os.environ.setdefault("MKL_NUM_THREADS", str(os.cpu_count() or 1))
os.environ.setdefault("OPENBLAS_NUM_THREADS", str(os.cpu_count() or 1))
os.environ.setdefault("NUMEXPR_NUM_THREADS", str(os.cpu_count() or 1))
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", str(os.cpu_count() or 1))

import torch

from tinylab.config import Config
from tinylab.train import build_model
from tinylab.train.model_kwargs import _ALLOWED_KWARGS
from tinylab.infer import generate
from tinylab.inference.common import ids_to_text_unicode

# ---------------------------------------------------------------------------
# Checkpoint and server config
# ---------------------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent.parent
CHECKPOINT_DIR = BASE_DIR / "checkpoints"

# Default: newest final_composition checkpoint in the checkpoints directory.
# Override via env var TINYLAB_CHECKPOINT or --checkpoint CLI arg.
def _find_latest_checkpoint():
    """Find the most recent final_composition checkpoint file."""
    pattern = CHECKPOINT_DIR / "final_composition__*.pt"
    files = sorted(CHECKPOINT_DIR.glob(pattern.name), key=lambda p: p.stat().st_mtime)
    if not files:
        return None
    return str(files[-1])


# Allow override via environment variable
DEFAULT_CHECKPOINT = os.environ.get(
    "TINYLAB_CHECKPOINT", _find_latest_checkpoint() or str(CHECKPOINT_DIR / "final_composition__d256__5l256__lr0p01__uni__16384__20261208_1601.pt")
)

PORT = int(os.environ.get("TINYLAB_PORT", "8000"))
MAX_NEW_TOKENS = int(os.environ.get("TINYLAB_MAX_TOKENS", "256"))


# ---------------------------------------------------------------------------
# Model loading
# ---------------------------------------------------------------------------

def build_and_load(ckpt_path=None):
    """Build model with config from checkpoint and load weights.

    Reads architecture params (n_rounds, logo, etc.) from the checkpoint
    so the model matches exactly what was trained.
    """
    if ckpt_path is None:
        ckpt_path = DEFAULT_CHECKPOINT

    print(f"Loading checkpoint: {ckpt_path}", flush=True)
    ckpt = torch.load(ckpt_path, map_location="cpu", weights_only=False)

    # Extract checkpoint config if present
    ckpt_config = ckpt.get("config", {})
    ckpt_model = ckpt_config.get("model", {}) if ckpt_config else {}

    # Build config with defaults
    cfg = Config()
    object.__setattr__(cfg.data, "sequence_length", 4096)
    object.__setattr__(cfg.data, "data_source", "local")

    # Override model config from checkpoint if available
    if ckpt_model:
        # Read all config fields that affect model architecture
        # into cfg.model so getattr picks them up for model_kwargs
        for key in ckpt_model:
            if key in _ALLOWED_KWARGS or key in (
                "d_model", "n_layers", "d_ff", "d_head", "q_heads",
                "kv_heads", "window", "d_state", "act", "vocab_size",
                "n_rounds", "re_inject", "nope_layers",
            ):
                val = ckpt_model[key]
                object.__setattr__(cfg.model, key, val)

    # Build model with architecture kwargs from checkpoint
    # Only pass keys that are in make_model_kwargs' allowed set
    model_kwargs = {}
    for key in _ALLOWED_KWARGS:
        val = getattr(cfg.model, key, None)
        if val is not None:
            model_kwargs[key] = val

    model = build_model(cfg, "composition", **model_kwargs)

    # Load state dict — handle both old and new checkpoint formats
    state = ckpt.get("model_state", ckpt.get("state_dict", None))
    if state is None:
        raise ValueError(f"Checkpoint {ckpt_path} has no model_state or state_dict key")

    missing, unexpected = model.load_state_dict(state, strict=False)
    if missing:
        print(f"  WARNING: {len(missing)} missing keys (expected for new architecture features): {missing[:5]}")
    if unexpected:
        print(f"  WARNING: {len(unexpected)} unexpected keys: {unexpected[:5]}")

    model.eval()
    print(f"Checkpoint loaded successfully.", flush=True)
    print(f"  Model params: {sum(p.numel() for p in model.parameters()):,}", flush=True)
    print(f"  Config: d_model={cfg.model.d_model}, n_layers={cfg.model.n_layers}, "
          f"n_rounds={model_kwargs.get('n_rounds', 2)}, "
          f"logo={model_kwargs.get('logo', False)}", flush=True)
    return model


# ---------------------------------------------------------------------------
# Inference
# ---------------------------------------------------------------------------

def do_chat(model, messages, max_tokens=256, temperature=0.0, top_p=0.95,
            # Repetition suppression
            lz_penalty_enabled=False, lz_alpha=0.15, lz_window=512, lz_buffer=32,
            dry_c_enabled=False, dry_c_lambda=2.0, dry_c_base=2.0,
            dry_c_breakers=None, dry_c_lookback=2048,
            # Recurrent decoding
            use_recurrent=True):
    """Generate response to chat messages.

    Builds a prompt from the message history and runs autoregressive
    generation using the updated generate() API with recurrent decoding.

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
        use_recurrent: If True, use Block.step for O(1) recurrent decoding.

    Returns:
        (response_text, tokens_per_second, prompt_token_count)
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

    # Encode using unicode tokenizer (raw UTF-8 code points)
    tokens = torch.tensor([ord(c) for c in prompt], dtype=torch.long).unsqueeze(0)
    prompt_len = len(tokens[0])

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
            # Recurrent mode for O(1) per-token decoding
            use_recurrent=use_recurrent,
        )

    # Extract just the generated portion
    gen_ids = generated[0][prompt_len:].tolist()
    response_text = ids_to_text_unicode(gen_ids)

    return response_text, tok_s, prompt_len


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
        max_tokens = request.get("max_tokens", request.get("max_new_tokens", MAX_NEW_TOKENS))
        temperature = request.get("temperature", 0.0)
        top_p = request.get("top_p", 0.95)
        use_recurrent = request.get("use_recurrent", True)

        # Extract repetition suppression params from request body
        lz_enabled = request.get("lz_penalty_enabled", False)
        dry_enabled = request.get("dry_c_enabled", False)

        request_start = time.time()
        try:
            response_text, tok_s, prompt_tokens = do_chat(
                handler_model, messages,
                max_tokens=max_tokens,
                temperature=temperature,
                top_p=top_p,
                use_recurrent=use_recurrent,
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

        elapsed = time.time() - request_start
        gen_tokens = len(response_text.split())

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
                "prompt_tokens": prompt_tokens,
                "completion_tokens": gen_tokens,
                "total_tokens": prompt_tokens + gen_tokens,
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


def main():
    global handler_model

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
    print("Server is running. Press Ctrl+C to stop.", flush=True)

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nShutting down...", flush=True)
        server.shutdown()


if __name__ == "__main__":
    main()
