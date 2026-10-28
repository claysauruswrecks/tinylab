#!/usr/bin/env python3
"""OpenAI-compatible API server for M2R models.

Minimal HTTP server exposing /v1/chat/completions in OpenAI API format.

Usage:
    python -m m2r.api_server --checkpoint checkpoints/final_v0__1l128__bpe__4096__20261017_0803.pt
    python -m m2r.api_server --checkpoint checkpoints/final_fastsimcot__d256__6l256__lr1e-05__uni__4096__20261024_1718.pt --model-type fastsimcot --banned-tokens 256-16383

Then call from any OpenAI-compatible client:
    curl http://localhost:8000/v1/chat/completions \
      -H "Content-Type: application/json" \
      -d '{"model":"m2r","messages":[{"role":"user","content":"What is 2+2?"}]}'
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import uuid
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path

# Multi-core threading BEFORE any torch imports
os.environ.setdefault("OMP_NUM_THREADS", str(os.cpu_count()))
os.environ.setdefault("MKL_NUM_THREADS", str(os.cpu_count()))
os.environ.setdefault("OPENBLAS_NUM_THREADS", str(os.cpu_count()))
os.environ.setdefault("NUMEXPR_NUM_THREADS", str(os.cpu_count()))
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", str(os.cpu_count()))

import torch
from .config import Config
from .train import build_model, ids_to_text_amx, ids_to_text_unicode
from .infer import generate


# ---------------------------------------------------------------------------
# Banned-tokens parser
# ---------------------------------------------------------------------------


def parse_banned_tokens(raw: str) -> tuple[int, ...]:
    """Parse a comma-separated list of ints or ranges (e.g. '256-16383').

    Also supports 'pua-safe' which bans all tokens outside valid UTF-8 byte
    range (0-127) plus tokens 256-16383, while preserving PUA special token
    bytes (128-142, 176, 243).

    Returns a sorted tuple of unique banned token IDs.
    """
    if raw.strip() == "pua-safe":
        # Allow: 0-142 (PUA tokens 128-142), 143-255, 243
        # Ban: 143-242 (except 243), 244-16383
        tokens = set()
        for i in range(143, 243):
            tokens.add(i)
        for i in range(244, 16384):
            tokens.add(i)
        return tuple(sorted(tokens))

    tokens = set()
    for part in raw.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            lo, hi = part.split("-", 1)
            for i in range(int(lo.strip()), int(hi.strip()) + 1):
                tokens.add(i)
        else:
            tokens.add(int(part))
    return tuple(sorted(tokens))


# ---------------------------------------------------------------------------
# Chat model config
# ---------------------------------------------------------------------------


class ChatModelConfig:
    """Configuration for M2RChatModel inference parameters.

    Loaded once at server startup — zero cost during inference.
    """

    __slots__ = (
        "checkpoint",
        "tokenizer_type",
        "max_new_tokens",
        "temperature",
        "top_p",
        "device",
        "d_model",
        "n_layers",
        "model_type",
        "banned_tokens",
        "d_state",
        "dff",
    )

    def __init__(
        self,
        checkpoint: str,
        tokenizer_type: str = "amx_bpe",
        max_new_tokens: int = 256,
        temperature: float = 0.0,
        top_p: float = 1.0,
        device: str = "cpu",
        d_model: int | None = None,
        n_layers: int | None = None,
        model_type: str = "v0",
        banned_tokens: tuple[int, ...] = (),
        d_state: int | None = None,
        dff: int | None = None,
    ) -> None:
        self.checkpoint = checkpoint
        self.tokenizer_type = tokenizer_type
        self.max_new_tokens = max_new_tokens
        self.temperature = temperature
        self.top_p = top_p
        self.device = device
        self.d_model = d_model
        self.n_layers = n_layers
        self.model_type = model_type
        self.banned_tokens = banned_tokens
        self.d_state = d_state
        self.dff = dff


# ---------------------------------------------------------------------------
# Model loader
# ---------------------------------------------------------------------------


class M2RChatModel:
    """Wraps a trained M2R model for chat-style inference."""

    def __init__(self, chat_config: ChatModelConfig) -> None:
        self.max_new_tokens = chat_config.max_new_tokens
        self.temperature = chat_config.temperature
        self.top_p = chat_config.top_p
        self.device = chat_config.device
        self.tokenizer_type = chat_config.tokenizer_type
        self.banned_tokens = chat_config.banned_tokens
        self.model_type = chat_config.model_type

        # Load config
        cfg = Config()
        object.__setattr__(cfg.data, "sequence_length", 4096)
        object.__setattr__(cfg.data, "data_source", "local")
        object.__setattr__(
            cfg.data,
            "data_file",
            os.path.expanduser(
                "~/.cache/huggingface/hub/datasets--littlelearner--LittleCurriculum-Chat/snapshots/16eaf620a5aa6da48ec766a37f3538df4e884293/math.parquet"
            ),
        )

        # Override model params if specified (or infer from checkpoint filename)
        d_model = chat_config.d_model
        n_layers = chat_config.n_layers
        if d_model is not None:
            object.__setattr__(cfg.model, "d_model", d_model)
        if n_layers is not None:
            object.__setattr__(cfg.model, "n_layers", n_layers)

        # Apply d_state and dff overrides
        if chat_config.d_state is not None:
            object.__setattr__(cfg.model, "d_state", chat_config.d_state)
        if chat_config.dff is not None:
            object.__setattr__(cfg.model, "d_ff", chat_config.dff)
            object.__setattr__(cfg.model, "d_ff_override", chat_config.dff)

        # Try to infer d_model / n_layers from checkpoint filename
        # e.g. final_v0__1l128__bpe__4096__20261017_0803.pt
        #      final_fastsimcot__d256__6l256__lr1e-05__uni__4096__20261024_1718.pt
        ckpt_name = Path(chat_config.checkpoint).name
        if d_model is None or n_layers is None:
            m = re.search(r"(\d+)l(\d+)", ckpt_name)
            if m:
                if n_layers is None:
                    n_layers = int(m.group(1))
                    object.__setattr__(cfg.model, "n_layers", n_layers)
                if d_model is None:
                    d_model = int(m.group(2))
                    object.__setattr__(cfg.model, "d_model", d_model)

        # Build model
        self.model = build_model(cfg, chat_config.model_type)
        ckpt = torch.load(chat_config.checkpoint, map_location=chat_config.device, weights_only=True)

        # Extract model weights if checkpoint contains training state
        if isinstance(ckpt, dict) and "model_state" in ckpt:
            ckpt = ckpt["model_state"]

        # Strip _mem_buf and _aux buffers (FastSimCoT runtime buffers)
        if isinstance(ckpt, dict):
            keys_to_drop = [k for k in ckpt if k == "_mem_buf" or k.endswith("_aux")]
            for k in keys_to_drop:
                ckpt.pop(k, None)

        self.model.load_state_dict(ckpt, strict=False)
        self.model.eval()
        print(f"Loaded checkpoint: {chat_config.checkpoint}", file=sys.stderr)

        # Load tokenizer
        if chat_config.tokenizer_type == "amx_bpe":
            from tokenizers import Tokenizer

            amx_path = Path(__file__).parent / "data" / "tokenizer" / "amx-v1-16k-bpe.json"
            self.tokenizer = Tokenizer.from_file(str(amx_path))
            self.ids_to_text = ids_to_text_amx
        else:
            self.tokenizer = None
            self.ids_to_text = ids_to_text_unicode

    def _encode(self, text: str) -> list[int]:
        """Encode text to token IDs."""
        if self.tokenizer_type == "amx_bpe":
            enc = self.tokenizer.encode(text)
            return enc.ids
        else:
            # Unicode: encode characters as byte values + 11
            ids = [ord(c) + 11 for c in text]
            return ids

    def _decode(self, ids: list[int]) -> str:
        """Decode token IDs to text."""
        ids_tensor = torch.tensor(ids, dtype=torch.long)
        if self.tokenizer_type == "amx_bpe" and self.tokenizer is not None:
            return ids_to_text_amx(ids_tensor, self.tokenizer)
        else:
            return ids_to_text_unicode(ids, show_special=True)

    def chat(self, messages: list[dict[str, str]], **kwargs) -> str:
        """Generate a response to a list of chat messages."""
        # Build prompt from messages
        prompt = ""
        for msg in messages:
            role = msg["role"]
            content = msg["content"]
            if role == "user":
                prompt += f"<|atom:m2rlab:v0:turn:user|>\n{content}"
            elif role == "assistant":
                prompt += f"<|atom:m2rlab:v0:turn:assistant|>\n{content}"
            elif role == "system":
                prompt += f"<|atom:m2rlab:v0:turn:user|>\n{content}"

        # Tokenize
        tokens = torch.tensor(self._encode(prompt), dtype=torch.long, device=self.device)
        tokens = tokens.unsqueeze(0)  # [1, seq_len]

        # Generate using infer.py's generate function
        with torch.no_grad():
            max_new = kwargs.get("max_tokens", self.max_new_tokens)
            temperature = kwargs.get("temperature", self.temperature)
            top_p = kwargs.get("top_p", self.top_p)

            generated, _ = generate(
                self.model,
                tokens,
                tokenizer=self.tokenizer,
                tokenizer_type=self.tokenizer_type,
                max_new_tokens=max_new,
                temperature=temperature,
                top_p=top_p,
                banned_tokens=self.banned_tokens if self.banned_tokens else None,
            )

        return self._decode(generated[0].tolist())


# ---------------------------------------------------------------------------
# HTTP Handler (OpenAI-compatible format)
# ---------------------------------------------------------------------------


class OpenAIHandler(BaseHTTPRequestHandler):
    """Handles /v1/chat/completions requests in OpenAI API format."""

    model: M2RChatModel = None  # type: ignore[assignment]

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
        response_text = self.model.chat(
            messages,
            max_tokens=max_tokens,
            temperature=temperature,
            top_p=top_p,
        )
        elapsed = time.time() - start_time

        response = {
            "id": f"chatcmpl-{uuid.uuid4().hex[:12]}",
            "object": "chat.completion",
            "created": int(time.time()),
            "model": request.get("model", "m2r"),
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
            # Build model info from the loaded model
            model_id = f"m2r-{self.model.model_type}"
            model_info = {
                "id": model_id,
                "object": "model",
                "created": int(time.time()),
                "owned_by": "m2rlab",
            }
            # Add extra metadata for fastsimcot
            if self.model.model_type == "fastsimcot":
                model_info["description"] = "FastSimCoT — single-path SWA + GRU memory"
                model_info["tokenizer_type"] = self.model.tokenizer_type
                if self.model.banned_tokens:
                    model_info["banned_tokens_count"] = len(self.model.banned_tokens)
            response = {
                "object": "list",
                "data": [model_info],
            }
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(response, indent=2).encode())
        elif self.path == "/health":
            health = {"status": "ok"}
            if self.model is not None:
                health["model"] = {
                    "type": self.model.model_type,
                    "tokenizer_type": self.model.tokenizer_type,
                    "device": self.model.device,
                    "max_new_tokens": self.model.max_new_tokens,
                }
                if self.model.banned_tokens:
                    health["model"]["banned_tokens_count"] = len(self.model.banned_tokens)
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(health).encode())
        else:
            self.send_error(404, "Not found")

    def log_message(self, format, *args):
        pass


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main():
    parser = argparse.ArgumentParser(description="M2R OpenAI-compatible API server")
    parser.add_argument("--checkpoint", required=True, help="Path to model checkpoint")
    parser.add_argument(
        "--model-type",
        default="v0",
        choices=["v0", "fastsimcot"],
        help="Model architecture type",
    )
    parser.add_argument(
        "--tokenizer-type",
        default=None,
        choices=["amx_bpe", "unicode"],
        help="Tokenizer type (auto-detected from model-type if omitted)",
    )
    parser.add_argument("--host", default="0.0.0.0", help="Bind address")
    parser.add_argument("--port", type=int, default=8000, help="Port number")
    parser.add_argument("--max-new-tokens", type=int, default=256, help="Max tokens to generate")
    parser.add_argument("--temperature", type=float, default=0.0, help="Sampling temperature")
    parser.add_argument("--device", default="cpu", help="Device to run on (cpu, mps)")
    parser.add_argument(
        "--d-model",
        type=int,
        default=None,
        help="Override d_model (auto-detected from checkpoint name if omitted)",
    )
    parser.add_argument("--n-layers", type=int, default=None, help="Override n_layers")
    parser.add_argument(
        "--banned-tokens",
        default="",
        help="Comma-separated list of banned token IDs or ranges (e.g. '256-16383,17,42')",
    )
    parser.add_argument(
        "--d-state",
        type=int,
        default=None,
        help="Override d_state for state-space models (default: auto from checkpoint name)",
    )
    parser.add_argument(
        "--dff",
        type=int,
        default=None,
        help="Override d_ff (default: auto from checkpoint name)",
    )
    args = parser.parse_args()

    # Auto-detect tokenizer_type from model_type if not specified
    tokenizer_type = args.tokenizer_type
    if tokenizer_type is None:
        if args.model_type == "fastsimcot":
            tokenizer_type = "unicode"
        else:
            tokenizer_type = "amx_bpe"

    # Parse banned tokens
    banned_tokens = ()
    if args.banned_tokens:
        banned_tokens = parse_banned_tokens(args.banned_tokens)
        print(f"  Banned tokens: {len(banned_tokens)} IDs (first 10: {banned_tokens[:10]})", file=sys.stderr)

    chat_config = ChatModelConfig(
        checkpoint=args.checkpoint,
        tokenizer_type=tokenizer_type,
        max_new_tokens=args.max_new_tokens,
        temperature=args.temperature,
        device=args.device,
        d_model=args.d_model,
        n_layers=args.n_layers,
        model_type=args.model_type,
        banned_tokens=banned_tokens,
        d_state=args.d_state,
        dff=args.dff,
    )
    model = M2RChatModel(chat_config)
    OpenAIHandler.model = model

    server = HTTPServer((args.host, args.port), OpenAIHandler)
    print(f"M2R API server running on http://{args.host}:{args.port}", file=sys.stderr)
    print(f"  Model type: {args.model_type}", file=sys.stderr)
    print(f"  Tokenizer: {tokenizer_type}", file=sys.stderr)
    print(f"  Chat: http://{args.host}:{args.port}/v1/chat/completions", file=sys.stderr)
    print(f"  Models: http://{args.host}:{args.port}/v1/models", file=sys.stderr)
    print(f"  Health: http://{args.host}:{args.port}/health", file=sys.stderr)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down...", file=sys.stderr)
        server.server_close()


if __name__ == "__main__":
    main()
