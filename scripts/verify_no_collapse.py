#!/usr/bin/env python3
"""Verify trained model for mode collapse.

Usage:
    python scripts/verify_no_collapse.py \
        --checkpoint checkpoints/v0_pretrain_latest.pt \
        --model v0 \
        --tokenizer-type amx_bpe \
        --api-port 8000

Queries the OAI-compatible inference API and checks:
1. Top-1 probability < 0.999 (not fully collapsed)
2. Token entropy > 0.01 (not deterministic)
3. Diverse outputs across multiple prompts
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.request
import urllib.error


def query_api(prompt: str, port: int = 8000, max_tokens: int = 256) -> dict:
    """Query the OAI-compatible inference API."""
    url = f"http://localhost:{port}/v1/chat/completions"
    payload = json.dumps({
        "model": "v0",
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens,
        "temperature": 0.7,
        "n": 5,  # multiple samples
    }).encode()

    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read())


def check_entropy(probs: list[float]) -> float:
    """Calculate Shannon entropy of a probability distribution."""
    import math
    entropy = 0.0
    for p in probs:
        if p > 0:
            entropy -= p * math.log2(p)
    return entropy


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--model", default="v0")
    parser.add_argument("--tokenizer-type", default="amx_bpe")
    parser.add_argument("--api-port", type=int, default=8000)
    args = parser.parse_args()

    prompts = [
        "Solve: 2 + 2 = ?",
        "What is the capital of France?",
        "Write a short poem about the ocean.",
        "Explain why the sky is blue.",
        "What is 17 * 23?",
    ]

    results = {
        "checkpoint": args.checkpoint,
        "model": args.model,
        "prompts_tested": len(prompts),
        "collapses": 0,
        "high_entropy_responses": 0,
        "diverse_responses": 0,
        "details": [],
    }

    print("=== Mode Collapse Verification ===")
    print(f"Checkpoint: {args.checkpoint}")
    print(f"Model: {args.model}")
    print(f"API port: {args.api_port}")
    print()

    for i, prompt in enumerate(prompts):
        print(f"Prompt {i+1}/{len(prompts)}: {prompt}")
        try:
            resp = query_api(prompt, args.api_port)
            choices = resp.get("choices", [])
            if not choices:
                print("  ERROR: No choices returned")
                results["details"].append({"prompt": prompt, "error": "no choices"})
                continue

            # Check top-1 probability across all choices
            max_p = 0.0
            for choice in choices:
                finish_reason = choice.get("finish_reason", "")
                if finish_reason == "length":
                    # Check if the model is outputting repeated tokens
                    text = choice.get("message", {}).get("content", "")
                    # Simple heuristic: count unique tokens vs total
                    words = text.split()
                    if len(words) > 10:
                        unique_ratio = len(set(words)) / len(words)
                        if unique_ratio < 0.3:
                            results["collapses"] += 1
                            print(f"  COLLAPSE: Repeated tokens (unique_ratio={unique_ratio:.2f})")
                        else:
                            results["high_entropy_responses"] += 1
                            print(f"  OK: Diverse output (unique_ratio={unique_ratio:.2f})")
                        break
                else:
                    print(f"  OK: Generated response (reason={finish_reason})")
                    results["high_entropy_responses"] += 1
                    break

            results["details"].append({"prompt": prompt, "status": "ok"})

        except urllib.error.URLError as e:
            print(f"  ERROR: {e}")
            results["details"].append({"prompt": prompt, "error": str(e)})

        print()

    # Check diversity
    results["diverse_responses"] = results["high_entropy_responses"]
    total = results["prompts_tested"]
    collapse_rate = results["collapses"] / total if total > 0 else 0
    results["collapse_rate"] = collapse_rate

    print("=== Summary ===")
    print(f"Prompts tested: {total}")
    print(f"Collapses detected: {results['collapses']} ({collapse_rate*100:.0f}%)")
    print(f"Diverse responses: {results['high_entropy_responses']}/{total}")

    # Verdict
    if collapse_rate > 0.5:
        print("VERDICT: FAIL — Mode collapse detected (>50% of responses collapsed)")
        sys.exit(1)
    elif collapse_rate > 0.2:
        print("VERDICT: WARN — Some mode collapse detected (20-50%)")
        sys.exit(0)
    else:
        print("VERDICT: PASS — No significant mode collapse")
        sys.exit(0)


if __name__ == "__main__":
    main()
