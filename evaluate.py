"""Run the fixed evaluation set. Correctness labels are added after review."""
import argparse
import json
import os
import threading
import time
from pathlib import Path

import psutil
from assistant import Assistant, ROOT


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model", type=Path, default=ROOT / "models/qwen")
    p.add_argument("--mode", choices=["bm25","phrase"], required=True)
    args = p.parse_args()
    proc = psutil.Process(os.getpid())
    peak = [proc.memory_info().rss]
    stop = threading.Event()

    def sample():
        while not stop.wait(.05):
            peak[0] = max(peak[0], proc.memory_info().rss)

    worker = threading.Thread(target=sample, daemon=True)
    worker.start()
    start = time.perf_counter()
    bot = Assistant(args.model, ROOT / "curriculum.pdf", args.mode)
    load_seconds = time.perf_counter() - start
    questions = json.loads((ROOT / "questions.json").read_text(encoding="utf-8"))
    rows = []
    for i, item in enumerate(questions, 1):
        start = time.perf_counter()
        answer, hits = bot.answer(item["q"])
        elapsed = time.perf_counter() - start
        row = dict(id=i, **item, answer=answer, seconds=round(elapsed, 3),
                   retrieved_pages=[h[0] for h in hits],
                   correct=None, hallucinated=None, review_note="")
        rows.append(row)
        print(i, round(elapsed, 2), answer[:160], flush=True)
    stop.set()
    worker.join()
    result = dict(mode=args.mode, top_k=5,
                  load_seconds=round(load_seconds, 3), peak_process_rss_mib=round(peak[0]/2**20, 1),
                  mean_seconds=round(sum(r["seconds"] for r in rows)/len(rows), 3),
                  grading="Manual review required", rows=rows)
    path = ROOT / f"fresh_{args.mode}.json"
    path.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    print(path)


if __name__ == "__main__":
    main()


