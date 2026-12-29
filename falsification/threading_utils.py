"""Shared utilities for falsification tests.

Sets up threading configuration to use all performance cores, matching
the behavior of `make train-composition-optimized-smoke-light`.
"""

from __future__ import annotations

import os
import platform


def setup_threading(num_threads: int = 12) -> None:
    """Configure threading to use all performance cores.
    
    Must be called BEFORE importing torch. Sets environment variables
    that control BLAS/OpenMP threading.
    
    On macOS, also applies QoS hint to prefer performance cores (P-cores).
    
    Args:
        num_threads: Number of threads to use (default: 12 for performance cores)

    Env override: if ``FALSIFICATION_THREADS`` is set, it wins over the
    argument. This lets a batch of concurrent jobs right-size threads per
    process (e.g. ``FALSIFICATION_THREADS=2``) so N jobs fill the 12 P-cores
    without the ~12xN thread pile-up that burns sys% on sync. Unset => the
    passed value is used, so single-job behaviour is unchanged.
    """
    _env = os.environ.get("FALSIFICATION_THREADS")
    if _env is not None:
        try:
            num_threads = int(_env)
        except ValueError:
            pass  # invalid override — keep the passed value
    os.environ["OMP_NUM_THREADS"] = str(num_threads)
    os.environ["MKL_NUM_THREADS"] = str(num_threads)
    os.environ["OPENBLAS_NUM_THREADS"] = str(num_threads)
    os.environ["NUMEXPR_NUM_THREADS"] = str(num_threads)
    
    # macOS: apply QoS hint to prefer P-cores
    if platform.system() == "Darwin":
        try:
            import ctypes
            import ctypes.util
            _libc = ctypes.CDLL(ctypes.util.find_library("c"), use_errno=True)
            _libc.pthread_set_qos_class_self_np.argtypes = [ctypes.c_uint, ctypes.c_int]
            QOS_USER_INITIATED = 0x19  # 25
            _libc.pthread_set_qos_class_self_np(QOS_USER_INITIATED, 0)
        except Exception:
            pass  # ctypes unavailable — no-op


def set_torch_threads(num_threads: int = 12) -> None:
    """Set PyTorch thread count AFTER importing torch.
    
    Call this after `import torch` to configure intra-op parallelism.
    
    Args:
        num_threads: Number of threads to use (default: 12)

    Env override: ``FALSIFICATION_THREADS`` wins over the argument when set
    (see ``setup_threading``), so concurrent jobs can right-size the torch
    intra-op pool per process. Unset => passed value, unchanged behaviour.
    """
    _env = os.environ.get("FALSIFICATION_THREADS")
    if _env is not None:
        try:
            num_threads = int(_env)
        except ValueError:
            pass  # invalid override — keep the passed value
    import torch
    torch.set_num_threads(num_threads)