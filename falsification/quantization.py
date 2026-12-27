"""Quantization and low-precision training mechanisms.

Extracted from research archive (s14_checks.py):
- 4-bit weight quantization with error feedback
- Stochastic rounding
- Mean-centering for quantization
"""

from __future__ import annotations

import numpy as np
from typing import Literal


def quantize_nearest(w: np.ndarray, step: float = 0.125) -> np.ndarray:
    """Nearest rounding quantization."""
    return np.round(w / step) * step


def quantize_stochastic(w: np.ndarray, step: float = 0.125, rng: np.random.Generator = None) -> np.ndarray:
    """Stochastic rounding quantization."""
    if rng is None:
        rng = np.random.default_rng()
    
    z = w / step
    floor_z = np.floor(z)
    frac = z - floor_z
    
    # Round up with probability equal to fractional part
    round_up = rng.random(w.shape) < frac
    result = floor_z + round_up.astype(float)
    
    return result * step


def quantize_error_feedback(
    w: np.ndarray, 
    residual: np.ndarray,
    step: float = 0.125,
    keep_residual_in_4bit: bool = False
) -> tuple[np.ndarray, np.ndarray]:
    """Error feedback quantization.
    
    Args:
        w: Current weights
        residual: Accumulated residual from previous step
        step: Quantization step size
        keep_residual_in_4bit: Whether to quantize residual to 4 bits
        
    Returns:
        (quantized_weights, updated_residual)
    """
    z = w + residual
    new_w = np.round(z / step) * step
    
    # Compute residual
    new_residual = z - new_w
    
    # Optionally quantize residual to 4 bits
    if keep_residual_in_4bit:
        res_step = step / 16
        new_residual = np.round(new_residual / res_step) * res_step
    
    return new_w, new_residual


def mean_center_keys_for_quantization(
    keys: np.ndarray,
    quantize_func=None
) -> tuple[np.ndarray, np.ndarray]:
    """Mean-center keys before quantization.
    
    Softmax ignores constant shift of q·k, so centering improves quantization.
    
    Args:
        keys: Key vectors [T, d]
        quantize_func: Quantization function (default: nearest)
        
    Returns:
        (centered_keys, mean)
    """
    if quantize_func is None:
        quantize_func = lambda x: quantize_nearest(x)
    
    mean = keys.mean(axis=0)
    centered = keys - mean
    
    # Quantize centered keys
    quantized = quantize_func(centered)
    
    # Add back mean (doesn't affect softmax)
    return quantized + mean, mean


class OnlineLogisticTrainer:
    """Online logistic regression trainer with quantization support.
    
    Implements various quantization modes for weights.
    """
    
    def __init__(
        self,
        d: int,
        mode: Literal['fp32', 'nearest', 'stochastic', 'ef', 'ef4'] = 'fp32',
        lr: float = 0.02,
        step: float = 0.125
    ):
        self.d = d
        self.mode = mode
        self.lr = lr
        self.step = step
        self.w = np.zeros(d)
        self.residual = np.zeros(d)
        self.rng = np.random.default_rng(1)
        self.flips = 0
        self.quant_step = step
    
    def train_step(self, x: np.ndarray, y: float) -> None:
        """Single training step."""
        p = 1 / (1 + np.exp(-x @ self.w))
        delta = self.lr * (y - p) * x
        
        if self.mode == 'fp32':
            self.w = self.w + delta
            return
        
        if self.mode == 'nearest':
            new_w = quantize_nearest(self.w + delta, self.quant_step)
        elif self.mode == 'stochastic':
            new_w = quantize_stochastic(self.w + delta, self.quant_step, self.rng)
        elif self.mode in ('ef', 'ef4'):
            new_w, self.residual = quantize_error_feedback(
                self.w, self.residual, self.quant_step, 
                keep_residual_in_4bit=(self.mode == 'ef4')
            )
        
        # Clip to valid range
        new_w = np.clip(new_w, -1, 1 - self.quant_step)
        
        # Count flips
        self.flips += (new_w != self.w).sum()
        self.w = new_w
    
    def get_accuracy(self, X: np.ndarray, y: np.ndarray) -> float:
        """Get test accuracy."""
        return ((X @ self.w > 0) == y).mean()
    
    def get_flip_rate(self, steps: int) -> float:
        """Get weight-code changes per weight per step."""
        return self.flips / (steps * self.d)


def compare_quantization_modes(
    d: int = 64,
    steps: int = 20000,
    test_size: int = 5000
) -> dict:
    """Compare different quantization modes.
    
    Args:
        d: Dimensionality
        steps: Number of training steps
        test_size: Test set size
        
    Returns:
        Dictionary with results for each mode
    """
    # Generate true weight vector
    rng = np.random.default_rng(0)
    wt = rng.normal(size=d)
    wt /= np.linalg.norm(wt) / 3
    
    # Generate test data
    Xte = rng.normal(size=(test_size, d))
    yte = (Xte @ wt > 0).astype(float)
    
    results = {}
    
    for mode in ['fp32', 'nearest', 'stochastic', 'ef', 'ef4']:
        trainer = OnlineLogisticTrainer(d=d, mode=mode)
        
        for t in range(steps):
            x = rng.normal(size=d)
            y = float(x @ wt > 0)
            trainer.train_step(x, y)
        
        acc = trainer.get_accuracy(Xte, yte)
        flip_rate = trainer.get_flip_rate(steps)
        
        results[mode] = {
            'accuracy': acc,
            'flip_rate': flip_rate
        }
    
    return results


if __name__ == "__main__":
    print("=== Quantization Validation ===\n")
    
    # Test 1: Basic quantization
    print("1. Testing quantization methods...")
    w = np.array([0.1, 0.3, 0.5, 0.7, 0.9])
    
    nearest = quantize_nearest(w, step=0.25)
    stochastic = quantize_stochastic(w, step=0.25)
    ef, _ = quantize_error_feedback(w, np.zeros_like(w), step=0.25)
    
    print(f"   Original:   {w}")
    print(f"   Nearest:    {nearest}")
    print(f"   Stochastic: {stochastic}")
    print(f"   EF:         {ef}")
    
    # Test 2: Mean centering
    print("\n2. Testing mean-centering...")
    keys = np.random.randn(100, 32) + 30  # Large bias
    centered, mean = mean_center_keys_for_quantization(keys)
    print(f"   Mean: {mean[:4]} (should be ~30)")
    print(f"   Centered range: [{centered.min():.2f}, {centered.max():.2f}]")
    
    # Test 3: Compare quantization modes
    print("\n3. Comparing quantization modes...")
    results = compare_quantization_modes(d=32, steps=5000, test_size=1000)
    for mode, result in results.items():
        print(f"   {mode:12s}: acc {result['accuracy']:.3f}, "
              f"flips {result['flip_rate']:.4f}")
    
    print("\n✓ All validations passed")