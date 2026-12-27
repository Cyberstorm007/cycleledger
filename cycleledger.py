# Cyberstorm007 | github.com/Cyberstorm007
"""Reconstruct machine cycles from paired start and finish events."""
import argparse
import csv
import json
from datetime import datetime
from math import ceil, isfinite
from statistics import median


def analyze(stream, target, targets=None):
    if not isfinite(target) or target <= 0:
        raise ValueError("target seconds must be positive")
    data = csv.reader(stream, strict=True)
    if next(data, []) != ["machine", "time", "event"]:
        raise ValueError("expected machine,time,event")
    starts, last, cycles = {}, {}, {}
    for machine, stamp, event in data:
        when = datetime.fromisoformat(stamp)
        if not machine.strip() or when.tzinfo is None:
            raise ValueError("supply machine and timezone")
        if machine in last and when < last[machine]:
            raise ValueError("out-of-order event")
        last[machine] = when
        values = cycles.setdefault(machine, [])
        if event == "start" and machine not in starts:
            starts[machine] = when
        elif event == "finish" and machine in starts:
            seconds = (when - starts.pop(machine)).total_seconds()
            if seconds <= 0:
                raise ValueError("nonpositive duration")
            values.append(seconds)
        else:
            raise ValueError(f"invalid event sequence at line {data.line_num}")
    if not cycles:
        raise ValueError("empty event file")
    targets = {} if targets is None else targets
    if not isinstance(targets, dict) or targets.keys() - cycles.keys():
        raise ValueError("expected a JSON object with known machine names")
    if any(type(v) not in (int, float) or not isfinite(v) or v <= 0 for v in targets.values()):
        raise ValueError("invalid machine target")
    report = {}
    for machine, times in sorted(cycles.items()):
        goal = targets.get(machine, target)
        n = len(times)
        report[machine] = dict(completed=n, open_cycle=machine in starts,
                               median_s=median(times) if n else None,
                               p95_s=sorted(times)[ceil(0.95*n)-1] if n else None,
                               over_target=sum(t > goal for t in times),
                               excess_s=sum(max(0, t-goal) for t in times))
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    parser.add_argument("--target", type=float, required=True)
    parser.add_argument("--targets", help="JSON object mapping machines to target seconds")
    args = parser.parse_args()
    try:
        with open(args.file, encoding="utf-8-sig", newline="") as stream:
            print(json.dumps(analyze(stream, args.target, json.loads(args.targets) if args.targets else None), indent=2))
    except (ValueError, OverflowError, csv.Error, OSError) as error:
        parser.error(str(error))
