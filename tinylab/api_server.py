#!/usr/bin/env python3
"""OpenAI-compatible API server for tinylab models.

Minimal HTTP server exposing /v1/chat/completions in OpenAI API format.

Usage:
    python -m tinylab.api_server --checkpoint checkpoints/final_v0__1l128__bpe__4096__20261017_0803.pt
    python -m tinylab.api_server --checkpoint checkpoints/final_simcot__1l128__bpe__4096__20261017_0803.pt --model-type simcot

Then call from any OpenAI-compatible client:
    curl http://localhost:8000/v1/chat/completions \
      -H "Content-Type: application/json" \
      -d '{"model":"tinylab","messages":[{"role":"user","content":"What is 2+2?"}]}'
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
from .inference.common import (
    build_prompt as _build_prompt,
    load_tokenizer as _load_tokenizer,
)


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
        "d_ff",
        "n_rounds",
        "n_experts",
        "supported_model_types",
        # Repetition suppression (server defaults, per-request override)
        "lz_penalty_enabled",
        "lz_alpha",
        "lz_window",
        "lz_buffer",
        "dry_c_enabled",
        "dry_c_lambda",
        "dry_c_base",
        "dry_c_breakers",
        "dry_c_lookback",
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
        d_ff: int | None = None,
        n_rounds: int | None = None,
        n_experts: int | None = None,
        # Repetition suppression defaults
        lz_penalty_enabled: bool = False,
        lz_alpha: float = 0.15,
        lz_window: int = 512,
        lz_buffer: int = 32,
        dry_c_enabled: bool = False,
        dry_c_lambda: float = 2.0,
        dry_c_base: float = 2.0,
        dry_c_breakers: list[str] | None = None,
        dry_c_lookback: int = 2048,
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
        self.d_ff = d_ff
        self.n_rounds = n_rounds
        self.n_experts = n_experts
        self.lz_penalty_enabled = lz_penalty_enabled
        self.lz_alpha = lz_alpha
        self.lz_window = lz_window
        self.lz_buffer = lz_buffer
        self.dry_c_enabled = dry_c_enabled
        self.dry_c_lambda = dry_c_lambda
        self.dry_c_base = dry_c_base
        self.dry_c_breakers = dry_c_breakers
        self.dry_c_lookback = dry_c_lookback
        # Supported model types: v0, v1, v2, hybrid, simcot, lotus, codi, etc.
        self.supported_model_types = (
            "v0", "v1", "v2", "hybrid", "simcot",
            "lotus", "codi", "composition", "v0-coconut",
            "v0-fprm", "v0-rlt", "v0-looped-sandwich",
        )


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
        self.model_type = chat_config.model_type
        # Repetition suppression defaults (per-request override)
        self.lz_penalty_enabled = chat_config.lz_penalty_enabled
        self.lz_alpha = chat_config.lz_alpha
        self.lz_window = chat_config.lz_window
        self.lz_buffer = chat_config.lz_buffer
        self.dry_c_enabled = chat_config.dry_c_enabled
        self.dry_c_lambda = chat_config.dry_c_lambda
        self.dry_c_base = chat_config.dry_c_base
        self.dry_c_breakers = chat_config.dry_c_breakers
        self.dry_c_lookback = chat_config.dry_c_lookback

        # Validate model type
        if self.model_type not in chat_config.supported_model_types:
            raise ValueError(
                f"Unsupported model type: {self.model_type}. "
                f"Supported types: {', '.join(chat_config.supported_model_types)}"
            )

        # Load checkpoint and extract config
        ckpt = torch.load(chat_config.checkpoint, map_location=chat_config.device, weights_only=False)
        ckpt_config = ckpt.get("config", {}) if isinstance(ckpt, dict) else {}

        # Build Config and apply checkpoint values (CLI args override)
        cfg = Config()

        # Apply model fields from checkpoint config
        if "model" in ckpt_config:
            ckpt_model = ckpt_config["model"]
            # Only apply fields that are not overridden by CLI args
            if chat_config.d_model is None and "d_model" in ckpt_model:
                object.__setattr__(cfg.model, "d_model", ckpt_model["d_model"])
            if chat_config.n_layers is None and "n_layers" in ckpt_model:
                object.__setattr__(cfg.model, "n_layers", ckpt_model["n_layers"])
            if chat_config.d_ff is None and "d_ff" in ckpt_model:
                object.__setattr__(cfg.model, "d_ff", ckpt_model["d_ff"])
                object.__setattr__(cfg.model, "d_ff_override", ckpt_model["d_ff"])
            # Apply ALL other model fields from checkpoint (not overridden by CLI)
            for field in ("window", "d_state", "d_ff", "act", "readout", "vocab_size",
                          "q_heads", "d_head", "kv_heads", "rms_eps", "rope_base",
                          "n_rounds", "n_experts", "logo_window", "logo_local_mode",
                          "chunk_size", "layer_types", "mol_enabled", "mol_d_thin",
                          "mol_n_blocks", "mol_k_active", "mol_d_ff", "mol_n_shared",
                          "mol_load_balancing_coef", "mol_layers", "logo",
                          "logo_pool_ratio", "adaptive_softmax", "sample_softmax",
                          "n_negatives", "gate", "route_stat"):
                if field in ckpt_model:
                    object.__setattr__(cfg.model, field, ckpt_model[field])

        # Apply data fields from checkpoint config
        if "data" in ckpt_config:
            ckpt_data = ckpt_config["data"]
            if "sequence_length" in ckpt_data:
                object.__setattr__(cfg.data, "sequence_length", ckpt_data["sequence_length"])
            # Use tokenizer from checkpoint config if not explicitly overridden
            if chat_config.tokenizer_type == "amx_bpe":
                # Check if checkpoint says unicode — if so, use unicode tokenizer
                ckpt_tok = ckpt_data.get("tokenizer", "")
                if ckpt_tok == "unicode":
                    chat_config.tokenizer_type = "unicode"

        # Set defaults that aren't in checkpoint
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
        d_ff = chat_config.d_ff
        if d_model is not None:
            object.__setattr__(cfg.model, "d_model", d_model)
        if n_layers is not None:
            object.__setattr__(cfg.model, "n_layers", n_layers)
        if d_ff is not None:
            object.__setattr__(cfg.model, "d_ff", d_ff)
            object.__setattr__(cfg.model, "d_ff_override", d_ff)

        # Try to infer d_model / n_layers from checkpoint filename
        # e.g. final_v0__1l128__bpe__4096__20261017_0803.pt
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

        # Fix layer_types / n_layers mismatch: if checkpoint saved a
        # layer_types list longer than n_layers, model_post_init will
        # collapse it. Preserve the saved layer_types by bumping n_layers.
        saved_layer_types = ckpt_model.get("layer_types")
        if saved_layer_types is not None and n_layers is None:
            saved_len = len(saved_layer_types)
            if saved_len != cfg.model.n_layers:
                print(f"  Fixing layer_types mismatch: n_layers {cfg.model.n_layers} -> {saved_len}", file=sys.stderr)
                object.__setattr__(cfg.model, "n_layers", saved_len)
                object.__setattr__(cfg.model, "layer_types", tuple(saved_layer_types))

        # Build model with composition-specific kwargs
        model_kwargs = {}
        if chat_config.model_type == "composition":
            if chat_config.n_rounds is not None:
                model_kwargs["n_rounds"] = chat_config.n_rounds
            if chat_config.n_experts is not None:
                model_kwargs["n_experts"] = chat_config.n_experts
            # Always read MoL/Logo config from checkpoint for composition model
            ckpt_model_cfg = ckpt_config.get("model", {})
            if "mol_enabled" in ckpt_model_cfg:
                model_kwargs["mol_enabled"] = bool(ckpt_model_cfg["mol_enabled"])
            if "mol_d_thin" in ckpt_model_cfg:
                model_kwargs["mol_d_thin"] = int(ckpt_model_cfg["mol_d_thin"])
            if "mol_n_blocks" in ckpt_model_cfg:
                model_kwargs["mol_n_blocks"] = int(ckpt_model_cfg["mol_n_blocks"])
            if "mol_k_active" in ckpt_model_cfg:
                model_kwargs["mol_k_active"] = int(ckpt_model_cfg["mol_k_active"])
            if "mol_d_ff" in ckpt_model_cfg:
                model_kwargs["mol_d_ff"] = int(ckpt_model_cfg["mol_d_ff"])
            if "mol_n_shared" in ckpt_model_cfg:
                model_kwargs["mol_n_shared"] = int(ckpt_model_cfg["mol_n_shared"])
            if "mol_load_balancing_coef" in ckpt_model_cfg:
                model_kwargs["mol_load_balancing_coef"] = float(ckpt_model_cfg["mol_load_balancing_coef"])
            if "mol_layers" in ckpt_model_cfg:
                model_kwargs["mol_layers"] = tuple(ckpt_model_cfg["mol_layers"])
            if "logo" in ckpt_model_cfg:
                model_kwargs["logo"] = bool(ckpt_model_cfg["logo"])
            if "logo_pool_ratio" in ckpt_model_cfg:
                model_kwargs["logo_pool_ratio"] = int(ckpt_model_cfg["logo_pool_ratio"])
            if "adaptive_softmax" in ckpt_model_cfg:
                model_kwargs["adaptive_softmax"] = bool(ckpt_model_cfg["adaptive_softmax"])
            if "sample_softmax" in ckpt_model_cfg:
                model_kwargs["sample_softmax"] = bool(ckpt_model_cfg["sample_softmax"])
            if "n_negatives" in ckpt_model_cfg:
                model_kwargs["n_negatives"] = int(ckpt_model_cfg["n_negatives"])
            if "gate" in ckpt_model_cfg:
                model_kwargs["gating_type"] = str(ckpt_model_cfg["gate"])
            if "route_stat" in ckpt_model_cfg:
                model_kwargs["route_stat"] = str(ckpt_model_cfg["route_stat"])
        self.model = build_model(cfg, chat_config.model_type, **model_kwargs)

        # Extract model weights if checkpoint contains training state
        if isinstance(ckpt, dict) and "model_state" in ckpt:
            ckpt = ckpt["model_state"]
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
            if self.tokenizer is None:
                # Fallback: use unicode encoding (raw bytes)
                return [ord(c) for c in text]
            enc = self.tokenizer.encode(text)
            return enc.ids
        else:
            # Unicode: encode characters as raw byte values
            return [ord(c) for c in text]

    def _decode(self, ids: list[int]) -> str:
        """Decode token IDs to text."""
        ids_tensor = torch.tensor(ids, dtype=torch.long)
        if self.tokenizer_type == "amx_bpe" and self.tokenizer is not None:
            return ids_to_text_amx(ids_tensor, self.tokenizer)
        else:
            return ids_to_text_unicode(ids, show_special=True)

    def chat(self, messages: list[dict[str, str]], **kwargs) -> str:
        """Generate a response to a list of chat messages."""
        # Build prompt from messages with model-type-specific templates
        prompt = ""
        for msg in messages:
            role = msg["role"]
            content = msg["content"]
            if self.model_type == "simcot":
                # SimCoT uses simcot-specific turn markers
                if role == "user":
                    prompt += f"<|atom:tinylab:simcot:turn:user|>\n{content}"
                elif role == "assistant":
                    prompt += f"<|atom:tinylab:simcot:turn:assistant|>\n{content}"
                elif role == "system":
                    prompt += f"<|atom:tinylab:simcot:turn:user|>\n{content}"
            else:
                # Default (v0, v1, etc.): use v0 turn markers
                if role == "user":
                    prompt += f"<|atom:tinylab:v0:turn:user:start|>\n{content}"
                elif role == "assistant":
                    prompt += f"<|atom:tinylab:v0:turn:assistant:start|>\n{content}"
                elif role == "system":
                    prompt += f"<|atom:tinylab:v0:turn:user:start|>\n{content}"

        # Tokenize
        tokens = torch.tensor(self._encode(prompt), dtype=torch.long, device=self.device)
        tokens = tokens.unsqueeze(0)  # [1, seq_len]

        # Per-request overrides (request params override server defaults)
        max_new = kwargs.get("max_tokens", self.max_new_tokens)
        temperature = kwargs.get("temperature", self.temperature)
        top_p = kwargs.get("top_p", self.top_p)

        # Repetition suppression: per-request overrides server defaults
        lz_enabled = kwargs.get("lz_penalty_enabled", self.lz_penalty_enabled)
        dry_enabled = kwargs.get("dry_c_enabled", self.dry_c_enabled)

        # Generate using infer.py's generate function
        with torch.no_grad():
            generated, _ = generate(
                self.model,
                tokens,
                tokenizer=self.tokenizer,
                tokenizer_type=self.tokenizer_type,
                max_new_tokens=max_new,
                temperature=temperature,
                top_p=top_p,
                # Repetition suppression (passed through)
                lz_penalty_enabled=lz_enabled,
                lz_alpha=kwargs.get("lz_alpha", self.lz_alpha),
                lz_window=kwargs.get("lz_window", self.lz_window),
                lz_buffer=kwargs.get("lz_buffer", self.lz_buffer),
                dry_c_enabled=dry_enabled,
                dry_c_lambda=kwargs.get("dry_c_lambda", self.dry_c_lambda),
                dry_c_base=kwargs.get("dry_c_base", self.dry_c_base),
                dry_c_breakers=kwargs.get("dry_c_breakers", self.dry_c_breakers),
                dry_c_lookback=kwargs.get("dry_c_lookback", self.dry_c_lookback),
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

        # Extract repetition suppression params from request body
        # (request params override server defaults)
        extra_kwargs = {}
        if "lz_penalty_enabled" in request:
            extra_kwargs["lz_penalty_enabled"] = request["lz_penalty_enabled"]
        if "lz_alpha" in request:
            extra_kwargs["lz_alpha"] = request["lz_alpha"]
        if "lz_window" in request:
            extra_kwargs["lz_window"] = request["lz_window"]
        if "lz_buffer" in request:
            extra_kwargs["lz_buffer"] = request["lz_buffer"]
        if "dry_c_enabled" in request:
            extra_kwargs["dry_c_enabled"] = request["dry_c_enabled"]
        if "dry_c_lambda" in request:
            extra_kwargs["dry_c_lambda"] = request["dry_c_lambda"]
        if "dry_c_base" in request:
            extra_kwargs["dry_c_base"] = request["dry_c_base"]
        if "dry_c_breakers" in request:
            extra_kwargs["dry_c_breakers"] = request["dry_c_breakers"]
        if "dry_c_lookback" in request:
            extra_kwargs["dry_c_lookback"] = request["dry_c_lookback"]

        start_time = time.time()
        response_text = self.model.chat(
            messages,
            max_tokens=max_tokens,
            temperature=temperature,
            top_p=top_p,
            **extra_kwargs,
        )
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
                        "id": "m2r-v0",
                        "object": "model",
                        "created": int(time.time()),
                        "owned_by": "tinylab",
                    },
                    {
                        "id": "m2r-simcot",
                        "object": "model",
                        "created": int(time.time()),
                        "owned_by": "tinylab",
                    },
                    {
                        "id": "m2r-composition",
                        "object": "model",
                        "created": int(time.time()),
                        "owned_by": "tinylab",
                    },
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
# Main
# ---------------------------------------------------------------------------


def main():
    parser = argparse.ArgumentParser(description="M2R OpenAI-compatible API server")
    parser.add_argument("--checkpoint", required=True, help="Path to model checkpoint")
    parser.add_argument("--tokenizer-type", default="amx_bpe", choices=["amx_bpe", "unicode"])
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
        "--dff",
        type=int,
        default=None,
        help="Override d_ff (required for composition model: usually 512)",
    )
    parser.add_argument(
        "--n-rounds",
        type=int,
        default=None,
        help="Override n_rounds for composition model",
    )
    parser.add_argument(
        "--n-experts",
        type=int,
        default=None,
        help="Override n_experts for composition model",
    )
    parser.add_argument("--model-type", default="v0", choices=[
        "v0", "v1", "v2", "hybrid", "simcot",
        "lotus", "codi", "composition",
        "v0-coconut", "v0-fprm", "v0-rlt", "v0-looped-sandwich",
    ], help="Model architecture type")
    # Repetition suppression (server defaults, per-request override)
    parser.add_argument("--lz-penalty", action="store_true", help="Apply LZ77 codelength penalty (server default)")
    parser.add_argument("--lz-alpha", type=float, default=0.15, help="LZ penalty strength (default: 0.15)")
    parser.add_argument("--lz-window", type=int, default=512, help="LZ sliding window (default: 512)")
    parser.add_argument("--lz-buffer", type=int, default=32, help="LZ buffer size (default: 32)")
    parser.add_argument("--dry-c", action="store_true", help="Apply DRY-C exponential count penalty (server default)")
    parser.add_argument("--dry-c-lambda", type=float, default=2.0, help="DRY-C base penalty (default: 2.0)")
    parser.add_argument("--dry-c-base", type=float, default=2.0, help="DRY-C exponential base (default: 2.0)")
    parser.add_argument("--dry-c-lookback", type=int, default=2048, help="DRY-C look-back window (default: 2048)")
    parser.add_argument("--dry-c-breakers", type=str, default=None, help="DRY-C sequence breakers, comma-separated")
    args = parser.parse_args()

    chat_config = ChatModelConfig(
        checkpoint=args.checkpoint,
        tokenizer_type=args.tokenizer_type,
        max_new_tokens=args.max_new_tokens,
        temperature=args.temperature,
        device=args.device,
        d_model=args.d_model,
        n_layers=args.n_layers,
        model_type=args.model_type,
        d_ff=args.dff,
        n_rounds=args.n_rounds,
        n_experts=args.n_experts,
        # Repetition suppression defaults
        lz_penalty_enabled=args.lz_penalty,
        lz_alpha=args.lz_alpha,
        lz_window=args.lz_window,
        lz_buffer=args.lz_buffer,
        dry_c_enabled=args.dry_c,
        dry_c_lambda=args.dry_c_lambda,
        dry_c_base=args.dry_c_base,
        dry_c_breakers=args.dry_c_breakers,
        dry_c_lookback=args.dry_c_lookback,
    )
    model = M2RChatModel(chat_config)
    OpenAIHandler.model = model

    server = HTTPServer((args.host, args.port), OpenAIHandler)
    print(f"M2R API server running on http://{args.host}:{args.port}", file=sys.stderr)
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
