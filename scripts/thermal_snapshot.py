#!/usr/bin/env python3
"""Read a finite series of GPU thermal snapshots as JSON lines."""
from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
import io
import json
import math
import subprocess
import sys
import time

FIELDS = (
    "index", "temperature.gpu", "utilization.gpu",
    "clocks.current.graphics", "power.draw",
)
LABELS = ("index", "temperatureC", "utilizationPercent", "graphicsClockMHz", "powerW")


def parse_measurements(text: str) -> list[dict[str, int | float | None]]:
    """Accept numeric fields or explicit unsupported values; omit GPU identity."""
    result: list[dict[str, int | float | None]] = []
    for row in csv.reader(io.StringIO(text)):
        if not row or all(not value.strip() for value in row):
            continue
        if len(row) != len(FIELDS):
            raise RuntimeError("Unexpected GPU measurement format")
        entry: dict[str, int | float | None] = {}
        for label, raw in zip(LABELS, row):
            value = raw.strip()
            if value in {"N/A", "[N/A]", "[Not Supported]"}:
                entry[label] = None
                continue
            try:
                number = float(value)
            except ValueError:
                raise RuntimeError("Unexpected GPU measurement value") from None
            if not math.isfinite(number) or number < 0:
                raise RuntimeError("Invalid GPU measurement value")
            if label == "index":
                if not number.is_integer():
                    raise RuntimeError("Invalid GPU index")
                entry[label] = int(number)
            else:
                entry[label] = number
        if entry["index"] is None:
            raise RuntimeError("Missing GPU index")
        result.append(entry)
    if not result:
        raise RuntimeError("No GPU measurements returned")
    return result


def collect() -> list[dict[str, int | float | None]]:
    completed = subprocess.run(
        ["nvidia-smi", "--query-gpu=" + ",".join(FIELDS),
         "--format=csv,noheader,nounits"],
        capture_output=True, text=True, timeout=10, check=False,
    )
    if completed.returncode != 0:
        raise RuntimeError("nvidia-smi query failed")
    return parse_measurements(completed.stdout)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--samples", type=int, default=1,
                        help="Number of snapshots, from 1 to 86400 (default: 1).")
    parser.add_argument("--interval", type=float, default=5,
                        help="Seconds between snapshots, from 0.1 to 3600 (default: 5).")
    args = parser.parse_args(argv)
    if not 1 <= args.samples <= 86400:
        parser.error("--samples must be between 1 and 86400")
    if not math.isfinite(args.interval) or not 0.1 <= args.interval <= 3600:
        parser.error("--interval must be between 0.1 and 3600")
    try:
        for index in range(args.samples):
            gpus = collect()
            print(json.dumps({"observedAt": datetime.now(timezone.utc).isoformat(),
                              "gpus": gpus}, allow_nan=False), flush=True)
            if index + 1 < args.samples:
                time.sleep(args.interval)
    except FileNotFoundError:
        print("nvidia-smi is unavailable on this machine", file=sys.stderr)
        return 1
    except subprocess.TimeoutExpired:
        print("nvidia-smi query timed out", file=sys.stderr)
        return 1
    except RuntimeError as error:
        print(str(error), file=sys.stderr)
        return 1
    except OSError:
        print("GPU query could not complete", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
