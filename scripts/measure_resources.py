"""Measure one running Clock process using the specification's resource metrics."""

import argparse
import ctypes
from ctypes import wintypes
import csv
import json
from pathlib import Path
import platform
import statistics
import time

import psutil


def has_visible_window(pid: int) -> bool:
    """Check that the target has a visible, non-minimized top-level window."""
    user = ctypes.WinDLL("user32", use_last_error=True)
    user.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
    user.IsWindowVisible.argtypes = [wintypes.HWND]
    user.IsIconic.argtypes = [wintypes.HWND]
    callback_type = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    found = False

    @callback_type
    def visit(handle, parameter):
        nonlocal found
        owner = wintypes.DWORD()
        user.GetWindowThreadProcessId(handle, ctypes.byref(owner))
        if owner.value == pid and user.IsWindowVisible(handle) and not user.IsIconic(handle):
            found = True
        return True

    user.EnumWindows.argtypes = [callback_type, wintypes.LPARAM]
    if not user.EnumWindows(visit, 0):
        raise ctypes.WinError(ctypes.get_last_error())
    return found


def measure(pid: int, output: Path, duration: int, warmup: int) -> None:
    """Sample CPU normalized to all logical processors and private bytes.

    @param pid PID of the running packaged clock (not the installer).
    @param output CSV report path; adjacent JSON stores summary and environment.
    @param duration Measurement duration in seconds.
    @param warmup Stabilization duration in seconds before collecting samples.
    """
    process = psutil.Process(pid)
    identity = process.create_time()
    executable = process.exe()
    processors = psutil.cpu_count() or 1
    print(f"Stabilizing PID {pid} for {warmup} seconds...", flush=True)
    time.sleep(warmup)
    process.cpu_percent()
    rows = []
    start = time.monotonic()
    for index in range(duration):
        time.sleep(max(0, start + index + 1 - time.monotonic()))
        if process.create_time() != identity:
            raise RuntimeError("The original process exited or was replaced.")
        if not has_visible_window(pid):
            raise RuntimeError("Clock must stay visible and not minimized during measurement.")
        rows.append({"elapsed_seconds": round(time.monotonic() - start, 3),
                     "cpu_total_percent": process.cpu_percent() / processors,
                     "private_bytes": process.memory_info().private})
        if (index + 1) % 30 == 0:
            print(f"Collected {index + 1}/{duration} samples", flush=True)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    report = {
        "pid": pid, "executable": executable, "windows": platform.platform(),
        "processor": platform.processor(), "logical_processors": processors,
        "ram_bytes": psutil.virtual_memory().total, "psutil": psutil.__version__,
        "warmup_seconds": warmup, "sample_count": len(rows),
        "average_cpu_total_percent": statistics.mean(r["cpu_total_percent"] for r in rows),
        "maximum_private_bytes": max(r["private_bytes"] for r in rows),
        "first_private_bytes": rows[0]["private_bytes"],
        "last_private_bytes": rows[-1]["private_bytes"],
        "notes": "Record package version, Windows edition, interaction sequence, and external load separately. Stability requires review of the CSV time series.",
    }
    report["cpu_within_idle_budget"] = report["average_cpu_total_percent"] <= 1
    report["memory_within_budget"] = report["maximum_private_bytes"] <= 200_000_000
    output.with_suffix(".json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pid", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--duration", type=int, default=300)
    parser.add_argument("--warmup", type=int, default=60)
    args = parser.parse_args()
    if args.duration < 1 or args.warmup < 0:
        parser.error("Duration must be positive and warmup must be nonnegative.")
    measure(args.pid, args.output, args.duration, args.warmup)
