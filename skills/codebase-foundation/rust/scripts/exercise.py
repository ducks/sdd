"""Deterministic, synthetic CLI exercise; never reads credentials or real data."""

import json
from pathlib import Path
import platform
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]


def main():
    mode = sys.argv[1]
    if mode == "demo":
        data = (ROOT / "data/demo.txt").read_bytes()
        expected = b"count=4 total=42\n"
    elif mode == "bench":
        # 100,000 signed values, no RNG or network. Input construction excluded.
        data = ("-1\n0\n1\n2\n" * 25_000).encode()
        expected = b"count=100000 total=50000\n"
    else:
        raise ValueError("expected demo or bench")
    start = time.perf_counter()
    result = subprocess.run(
        [str(ROOT / "target/release/rust-foundation")],
        input=data,
        capture_output=True,
        check=True,
        timeout=30,
    )
    elapsed = time.perf_counter() - start
    if result.stdout != expected or result.stderr:
        raise ValueError(f"incorrect result: {result!r}")
    print(
        json.dumps(
            {
                "mode": mode,
                "result": result.stdout.decode().strip(),
                "seconds": elapsed,
                "platform": platform.platform(),
                "rustc": subprocess.check_output(["rustc", "--version"], text=True).strip(),
            }
        )
    )


if __name__ == "__main__":
    main()
