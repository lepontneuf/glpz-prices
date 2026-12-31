"""Compare the public dataset files with this validated GitHub snapshot."""
import argparse
import os
from pathlib import Path
import subprocess
import time

HUB = "https://huggingface.co/datasets/bmadiuk/glpz-prices/resolve/main"
FILES = ("glpz-prices.csv", "glpz-prices.json")


def matches(name):
    result = subprocess.run([
        "curl", "-q", "-sS", "-L", "--proto", "=https", "--retry", "2",
        "--max-time", "45", "-w", "\n%{http_code}", f"{HUB}/{name}"
    ], capture_output=True, check=True)
    payload, status = result.stdout.rsplit(b"\n", 1)
    if status == b"404":
        return False
    if status != b"200":
        raise RuntimeError(f"Cannot compare {name}, HTTP {status.decode()}")
    return payload == Path(name).read_bytes()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    for delay in ([0, 10, 30, 60] if args.verify else [0]):
        time.sleep(delay)
        changed = [name for name in FILES if not matches(name)]
        print("Different or missing: " + ", ".join(changed) if changed else "Both public files match.")
        if not args.verify:
            if "GITHUB_OUTPUT" in os.environ:
                with open(os.environ["GITHUB_OUTPUT"], "a") as out:
                    print(f"changed={str(bool(changed)).lower()}", file=out)
            return
        if not changed:
            return
    raise SystemExit("Hugging Face did not return the expected price files")


if __name__ == "__main__":
    main()
