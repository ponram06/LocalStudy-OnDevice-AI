"""Download the pinned public model once. Inference then works offline."""
import argparse
import shutil
from pathlib import Path
from urllib.request import Request, urlopen

revision = "7ae557604adf67be50417f59c2c2f167def9a775"
base = f"https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/resolve/{revision}"
p = argparse.ArgumentParser()
p.add_argument("--out", type=Path, default=Path(__file__).resolve().parent / "models/qwen")
out = p.parse_args().out
out.mkdir(parents=True, exist_ok=True)
for name in ["config.json", "generation_config.json", "tokenizer.json", "tokenizer_config.json",
             "merges.txt", "vocab.json", "model.safetensors", "LICENSE"]:
    dest = out / name
    if dest.exists() and dest.stat().st_size:
        continue
    tmp = out / (name + ".part")
    print("Downloading", name, flush=True)
    with urlopen(Request(f"{base}/{name}", headers={"User-Agent": "LocalStudy/1.0"}), timeout=180) as src, tmp.open("wb") as target:
        shutil.copyfileobj(src, target, 1024 * 1024)
    tmp.replace(dest)

# Fetch the syllabus from its publisher.
import hashlib
doc = Path(__file__).resolve().parent / "curriculum.pdf"
doc.parent.mkdir(exist_ok=True)
url = "https://ptu.ac.in/wp-content/uploads/2023/08/B_Tech_Artificial-Intelligence-and-Data-Science_upto-8th-Sem-batch-2020-onwards.pdf"
if not doc.exists():
    with urlopen(Request(url, headers={"User-Agent":"Mozilla/5.0"}),timeout=90) as src:
        data = src.read()
    if hashlib.sha256(data).hexdigest() != "98f72c6779226c4b03253529da2b8470b828ce13f39db73907381cb44ad7531b":
        raise ValueError("The publisher file changed. Check the edition before evaluating.")
    doc.write_bytes(data)
print("Ready", doc)

