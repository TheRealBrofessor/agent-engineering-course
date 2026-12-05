"""Capture model-cold and warm response latency with sampled process-tree RSS."""
import argparse
import json
from pathlib import Path
from threading import Event, Thread
from time import perf_counter

from benchmarks.run import send


def tree_rss(pid):
    rss = 0
    pending = [pid]
    visited = set()
    while pending:
        process = pending.pop()
        if process in visited:
            continue
        visited.add(process)
        try:
            base = Path("/proc") / str(process)
            for line in (base / "status").read_text().splitlines():
                if line.startswith("VmRSS:"):
                    rss += int(line.split()[1])
                    break
            for task in (base / "task").iterdir():
                try:
                    pending.extend(map(int, (task / "children").read_text().split()))
                except OSError:
                    continue
        except OSError:
            continue
    return rss


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pid", type=int, required=True)
    parser.add_argument("--base-url", required=True)
    parser.add_argument("--model", required=True)
    args = parser.parse_args()
    stop = Event()
    sampled_rss = []

    def sample():
        while not stop.is_set():
            sampled_rss.append(tree_rss(args.pid))
            stop.wait(0.1)

    monitor = Thread(target=sample)
    monitor.start()
    requests = []
    try:
        for label in ("model_cold", "warm_1", "warm_2"):
            start = perf_counter()
            response = send(args.base_url + "/chat/completions", {
                "model": args.model, "temperature": 0, "max_tokens": 64, "stream": False,
                "messages": [{"role": "user", "content": "In one sentence, explain what a local AI model is. /no_think"}],
            })
            requests.append({"phase": label, "seconds": perf_counter() - start, "response": response})
    finally:
        stop.set()
        monitor.join()
    print(json.dumps({"sampled_peak_tree_rss_kib": max(sampled_rss, default=0), "requests": requests}, indent=2))


if __name__ == "__main__":
    main()
