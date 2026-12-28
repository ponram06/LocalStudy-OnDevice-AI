# LocalStudy

How much does Project II count toward the degree? LocalStudy finds both project rows in a 73-page syllabus and shows their marks, credits and physical PDF pages together in the answer. Staff can verify the source before giving advice.

![Two project rows with citations for pages 6 and 5](compare.png)

## Run locally

Use 64-bit Python 3.12 on Windows, a CPU with four threads, about 8 GB of available RAM and 6 GB of disk space. Download the repository ZIP and extract it, or clone it. Open PowerShell in the folder containing this README. Setup needs internet for Python packages, about 1 GB of weights with the public PDF already included. Allow extra time on slower networks.

~~~powershell
py -3.12 -m venv .venv
$python = ".\.venv\Scripts\python.exe"
& $python -m pip install -r requirements.txt
& $python download_model.py
& $python -m streamlit run app.py --server.address 127.0.0.1 --browser.gatherUsageStats false --theme.base light --theme.primaryColor "#00796b"
~~~

Open the local URL printed by Streamlit. Ask "How do the credits and total marks of Project-II compare with Project-I?" Expect 200 marks and 6 credits on page 6 versus 100 and 3 on page 5. The first query loads the model. Stop with Ctrl+C. For a terminal-only smoke test after setup, run the following in the same shell.

~~~powershell
& $python assistant.py "How many credits does Project-II carry?"
~~~

If the download drops, rerun the downloader. It skips completed model files. If the university host is unavailable, place the same edition at curriculum.pdf. Use the PDF viewer page index, starting at 1. Keep the model folder at models/qwen. Local model loading uses local_files_only. No API key, paid service or cloud inference is required.

## How a question becomes evidence

1. **Index** — pypdf extracts four-line sliding windows within each physical page. A second parser reads the syllabus scheme's seven numeric columns. It attaches the semester and labels the last two values as marks and credits.
2. **Retrieve** — normalize spelling and Roman suffixes, rank with a BM25 variant plus distinct-term coverage, and remove near-duplicates. The experimental mode rewards adjacent query terms. Both modes pass at most five candidates.
3. **Abstain** — require 70% vocabulary coverage and at least 38% overlap in one candidate, with a two-term floor for longer questions. This cheap filter can reject legitimate paraphrases.
4. **Select** — Qwen2.5-0.5B-Instruct runs one forward pass in PyTorch CPU float32. Softmax over the next-token logits for the candidate numbers gives a relative preference. Add 0.32 times that preference to normalized retrieval score. This weight is a heuristic. A comparison can add a complementary row.
5. **Display** — return selected passages or parsed rows with their stored page numbers. The model never writes a new factual sentence. An accurate quote can still be irrelevant.

![Tuition question declined](refusal.png)

## Measured on one Windows laptop

| Search | Complete | Easy | Hard | Absent | Invented facts | Mean seconds | Peak RSS MiB | Load seconds |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Phrase bonus | 19/25 (76%) | 6/10 | 8/10 | 5/5 | 0/25 | 1.441 | 2352.2 | 15.090 |
| Default, bonus removed | 21/25 (84%) | 7/10 | 9/10 | 5/5 | 0/25 | 1.280 | 2354.8 | 14.041 |

Only the phrase bonus changed. Four threads, the PDF, question order, windows, filter, model and prompt stayed fixed. One sequential run per configuration on 28 December 2026. Timing covers search through response, including fast refusals and excluding loading. psutil sampled process resident memory every 50 ms including startup. Other laptop activity and caching can affect timing.

~~~powershell
& $python evaluate.py --mode phrase
& $python evaluate.py --mode bm25
~~~

Compare fresh_*.json against reviewed_*.json. The tests are development questions reused during tuning. AI-assisted review awarded one point for all requested facts in the selected evidence from the right context, or a correct refusal. Missing details, wrong modules and wrong courses receive zero. Hallucination means a fabricated or contradicted factual assertion. The default still returned misleading or incomplete evidence four times. Zero invented facts here gives no guarantee on unseen documents. The old generative prototype scored 44% and 40% on these prompts. Changing both retrieval and answer format makes those historical runs unsuitable for isolating the phrase effect.

## Three failures to fix first

- **Q13, regression errors**. The right page, 47, produced introductory material. Split at unit headings and require metric names before selecting a passage.
- **Q9, AI lab**. General course outcomes on page 43 displaced the construction task on 44. Carry the lab heading into each numbered task and test with paraphrased lab questions.
- **Q10, generators**. The Python introduction on page 44 beat Module 5 on page 45. Normalize written ordinals and restrict to a matching module when explicitly requested.

Q5 also identified R from the lab instead of the theory course. Keep lab and lecture identifiers separate. Next, validate on unseen faculty questions and another PDF before expanding. Scans need OCR. The table parser assumes this layout. Local processing still requires document permissions, access control and device protection.

## Sources and assistance

- [IKGPTU B.Tech Artificial Intelligence and Data Science, batch 2020 onwards](https://ptu.ac.in/wp-content/uploads/2023/08/B_Tech_Artificial-Intelligence-and-Data-Science_upto-8th-Sem-batch-2020-onwards.pdf). The unmodified PDF accompanies the prototype for offline evaluation. The installer checks the edition if it needs to download it again. The university retains its rights.
- [Qwen2.5-0.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/tree/7ae557604adf67be50417f59c2c2f167def9a775), Apache 2.0. The script downloads the model and its license separately.
- ChatGPT and Codex helped draft questions, implement the pipeline, run and grade tests, and prepare documentation. The model runs were executed locally. The screenshots show real app output from the phrase experiment. Both modes returned the same project values and refusal.

