#!/usr/bin/env python3
"""Monitor training runs and early-stop slow runs.

Checks throughput every 60 seconds. If a run's throughput drops below
10k tok/s for more than 5 consecutive checks, kill the process.
"""

import subprocess
import time
import os
import signal
import sys
from pathlib import Path

WAND_DIR = Path("/Users/couchetard/openagent-workspace/private/littlemachines/wandb-data/wandb")
THROUGHPUT_THRESHOLD = 10000  # tok/s
SLOW_CHECKS_BEFORE_KILL = 5  # 5 minutes at 60s intervals


def get_training_processes():
    """Get all training processes and their run names."""
    result = subprocess.run(
        ["ps", "-eo", "pid,etime,cmd"],
        capture_output=True, text=True
    )
    procs = []
    for line in result.stdout.strip().split('\n'):
        if "m2r.train" in line or "train_fastsimcot" in line:
            parts = line.split()
            if len(parts) >= 3:
                pid = int(parts[0])
                etime = parts[1]
                cmd = ' '.join(parts[2:])
                procs.append((pid, etime, cmd))
    return procs


def get_run_throughput(run_name):
    """Get the latest throughput for a wandb run."""
    log_path = WAND_DIR / run_name / "files" / "output.log"
    if not log_path.exists():
        return None
    
    result = subprocess.run(
        ["grep", "tok/s", str(log_path)],
        capture_output=True, text=True
    )
    if not result.stdout:
        return None
    
    # Get the last line with tok/s
    lines = result.stdout.strip().split('\n')
    last_line = lines[-1]
    
    # Parse tok/s from the line
    import re
    match = re.search(r'(\d+(?:\.\d+)?)\s*tok/s', last_line)
    if match:
        return float(match.group(1))
    return None


def get_run_pid(run_name):
    """Get the PID for a wandb run."""
    # Find the process that created this wandb run
    result = subprocess.run(
        ["ps", "-eo", "pid,cmd"],
        capture_output=True, text=True
    )
    for line in result.stdout.strip().split('\n'):
        if run_name in line and ("python" in line or "train" in line):
            parts = line.split()
            if parts:
                return int(parts[0])
    return None


def main():
    print("Training monitor started")
    print(f"Throughput threshold: {THROUGHPUT_THRESHOLD} tok/s")
    print(f"Kill after {SLOW_CHECKS_BEFORE_KILL} consecutive slow checks")
    print()
    
    slow_counts = {}
    
    while True:
        try:
            procs = get_training_processes()
            if not procs:
                print("No training processes found")
                time.sleep(60)
                continue
            
            print(f"\n[{time.ctime()}] Checking {len(procs)} training process(es)...")
            
            for pid, etime, cmd in procs:
                # Extract run name from command or wandb dir
                run_name = None
                for wandb_run in os.listdir(WAND_DIR):
                    log_path = WAND_DIR / wandb_run / "files" / "output.log"
                    if log_path.exists():
                        # Check if this run has been modified recently
                        mtime = os.path.getmtime(log_path)
                        if time.time() - mtime < 300:  # Modified in last 5 minutes
                            run_name = wandb_run
                            break
                
                if not run_name:
                    run_name = f"unknown-{pid}"
                
                throughput = get_run_throughput(run_name)
                
                if throughput is None:
                    print(f"  PID {pid}: {run_name} - no throughput data yet")
                    slow_counts[pid] = slow_counts.get(pid, 0) + 1
                else:
                    print(f"  PID {pid}: {run_name} - {throughput:.0f} tok/s")
                    
                    if throughput < THROUGHPUT_THRESHOLD:
                        slow_counts[pid] = slow_counts.get(pid, 0) + 1
                        print(f"    BELOW THRESHOLD! ({slow_counts[pid]}/{SLOW_CHECKS_BEFORE_KILL})")
                        
                        if slow_counts[pid] >= SLOW_CHECKS_BEFORE_KILL:
                            print(f"    KILLING PID {pid} - too slow for {SLOW_CHECKS_BEFORE_KILL} checks")
                            try:
                                os.kill(pid, signal.SIGTERM)
                                time.sleep(2)
                                # Check if it's still running
                                result = subprocess.run(
                                    ["ps", "-p", str(pid)],
                                    capture_output=True, text=True
                                )
                                if str(pid) in result.stdout:
                                    os.kill(pid, signal.SIGKILL)
                                    print(f"    Force-killed PID {pid}")
                            except ProcessLookupError:
                                print(f"    PID {pid} already dead")
                            except PermissionError:
                                print(f"    Permission denied to kill PID {pid}")
                    else:
                        slow_counts[pid] = 0  # Reset counter
                
                time.sleep(1)  # Small delay between processes
            
        except Exception as e:
            print(f"Error: {e}")
        
        time.sleep(60)  # Check every 60 seconds


if __name__ == "__main__":
    main()
