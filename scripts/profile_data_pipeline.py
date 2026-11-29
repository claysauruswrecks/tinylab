"""Profile the data pipeline to find the tok/s bottleneck.

Measures time spent in:
1. Message formatting (_format_messages)
2. LC row formatting (_format_lc_row)
3. Tokenization
4. Full batch preparation
"""
import cProfile
import pstats
import io
import os
import time

os.environ.setdefault("OMP_NUM_THREADS", "4")
os.environ.setdefault("MKL_NUM_THREADS", "4")


def profile_format_messages():
    from tinylab.data.dataset import TokenizedDataset
    
    ds = TokenizedDataset(tokenizer_type="unicode", vocab_size=256)
    messages = [
        {"role": "user", "content": "What is 2+2?"},
        {"role": "assistant", "content": "2+2 equals 4."},
    ]
    
    n = 1000
    start = time.time()
    for _ in range(n):
        result = ds._format_messages(messages, {"reasoning_mode": "native"})
    elapsed = time.time() - start
    
    print(f"_format_messages: {elapsed:.2f}s for {n} iterations = {elapsed/n*1000:.1f}ms per call")
    print(f"Throughput: {n/elapsed:.0f} calls/s")
    return elapsed, n


def profile_lc_format():
    from tinylab.data.dataset import TokenizedDataset
    
    ds = TokenizedDataset(tokenizer_type="unicode", vocab_size=256)
    
    problem = "What is 12 * 13?"
    answer = "156"
    solution = "12 * 13 = 12 * (10 + 3) = 120 + 36 = 156"
    
    n = 1000
    start = time.time()
    for _ in range(n):
        result = ds._format_lc_row(problem, answer, solution)
    elapsed = time.time() - start
    
    print(f"_format_lc_row: {elapsed:.2f}s for {n} iterations = {elapsed/n*1000:.1f}ms per call")
    print(f"Throughput: {n/elapsed:.0f} calls/s")
    return elapsed, n


def profile_tokenizer():
    from tinylab.data.tokenizer import UnicodeTokenizer
    
    tk = UnicodeTokenizer(vocab_size=256)
    sample = "What is 2+2?\n2+2 equals 4.\n" * 100
    
    n = 100
    start = time.time()
    for _ in range(n):
        result = tk.encode(sample)
    elapsed = time.time() - start
    
    print(f"Tokenizer: {elapsed:.2f}s for {n} samples = {elapsed/n*1000:.1f}ms per sample")
    print(f"Throughput: {n/elapsed:.0f} samples/s")
    return elapsed, n


def profile_full_batch_prep():
    from tinylab.data.dataset import TokenizedDataset
    from tinylab.data.tokenizer import UnicodeTokenizer
    
    ds = TokenizedDataset(tokenizer_type="unicode", vocab_size=256)
    
    samples = [
        [
            {"role": "user", "content": f"Question about math #{i}."},
            {"role": "assistant", "content": f"The answer is {i}."},
        ]
        for i in range(4)
    ]
    
    n = 100
    start = time.time()
    for _ in range(n):
        texts = []
        for s in samples:
            formatted = ds._format_messages(s, {"reasoning_mode": "native"})
            texts.append(formatted)
        encoded = [ds.tokenizer.encode(t) for t in texts]
    elapsed = time.time() - start
    
    print(f"Batch prep (format + tokenize): {elapsed:.2f}s for {n} batches = {elapsed/n*1000:.1f}ms per batch")
    print(f"Throughput: {n/elapsed:.0f} batches/s")
    return elapsed, n


def profile_cprofile_format():
    from tinylab.data.dataset import TokenizedDataset
    
    ds = TokenizedDataset(tokenizer_type="unicode", vocab_size=256)
    messages = [
        {"role": "user", "content": "What is 2+2?"},
        {"role": "assistant", "content": "2+2 equals 4."},
    ]
    
    profiler = cProfile.Profile()
    profiler.enable()
    
    for _ in range(500):
        ds._format_messages(messages, {"reasoning_mode": "native"})
    
    profiler.disable()
    
    s = io.StringIO()
    ps = pstats.Stats(profiler, stream=s).sort_stats('cumulative')
    ps.print_stats(20)
    print("\n=== cProfile of _format_messages (500 calls, sorted by cumulative) ===")
    print(s.getvalue())


if __name__ == "__main__":
    print("=" * 60)
    print("Data Pipeline Profiling")
    print("=" * 60)
    
    print("\n--- 1. _format_messages ---")
    profile_format_messages()
    
    print("\n--- 2. _format_lc_row ---")
    profile_lc_format()
    
    print("\n--- 3. Tokenizer ---")
    profile_tokenizer()
    
    print("\n--- 4. Full batch prep ---")
    profile_full_batch_prep()
    
    print("\n--- 5. cProfile of _format_messages ---")
    profile_cprofile_format()
    
    print("\nDone.")
