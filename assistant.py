from pathlib import Path
import collections, math, re
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent
STOP = set("a an the is are was were of in on at to for and or by with what which how does do did it its this that from be as according explain list name long many two three both each current alongside listed named carry given ask taught includes used".split())

def words(s):
    s = re.sub(r"(?<=-)(?:ii|i)\b",lambda m:str(len(m[0])),s.lower())
    s = re.sub(r"pre-processing", "preprocessing", s.lower())
    return [w.removesuffix("s") if len(w)>4 else w for w in re.findall(r"[a-z0-9]+", s) if w not in STOP]

def passages(page):
    lines = [l.strip() for l in page.extract_text().splitlines() if l.strip() and 'P a g e' not in l and 'IK Gujral' not in l]
    text = " ".join(lines)
    term = re.search(r"\b\w+(?:/ ?\w+)? Semester\b", text)
    # Decode the scheme's seven numeric columns, keeping original course text.
    if term and "Internal External" in text:
        for match in re.finditer(r"(BT[A-Z]+ \d{3}-\d{2} .{1,140}?) ((?:\d+ ){6}\d+)\b", text):
            title, fields = match.groups()
            nums = fields.split()
            yield f"{term[0]} | {title} | Total marks {nums[-2]} | Credits {nums[-1]}"
    for i in range(len(lines)):
        yield " ".join(lines[i:i+4])[:520]

class Assistant:
    def __init__(self, model, pdf, mode="bm25"):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
        torch.set_num_threads(4)
        self.mode = mode
        self.rows = [(p,s,words(s)) for p,page in enumerate(PdfReader(pdf).pages,1)
                     for s in passages(page) if s]
        self.df = collections.Counter(t for _,_,ws in self.rows for t in set(ws))
        self.tok = AutoTokenizer.from_pretrained(str(model), local_files_only=True)
        self.llm = AutoModelForCausalLM.from_pretrained(str(model), local_files_only=True,
                                                       dtype=torch.float32).eval()

    def search(self, question):
        q = words(question)
        pairs = set(zip(q,q[1:]))
        def score(ws):
            c = collections.Counter(ws)
            bm = sum(math.log((len(self.rows)+1)/(self.df[t]+.5))*c[t]*2.2/
                     (c[t]+.85+.35*len(ws)/25) for t in set(q) if c[t])
            if self.mode=="phrase":
                bm += sum(3*math.log((len(self.rows)+1)/(min(self.df[a],self.df[b])+.5)) for a,b in pairs.intersection(zip(ws,ws[1:])))
            return bm + 3*len(set(q).intersection(c))
        ranked = sorted(((score(ws),p,s) for p,s,ws in self.rows),reverse=True)
        hits = []
        for v,p,s in ranked:
            if v<=0 or len(hits)==5:
                break
            if all(len(set(words(s)) & set(words(a)))/max(1,len(set(words(s))))<.75 for _,a,_ in hits):
                hits.append((p,s,v))
        return hits

    def answer(self, question):
        import torch
        hits = self.search(question)
        q = set(words(question))
        if not q or not hits or len(q & self.df.keys()) < .70*len(q) or max(
                len(q.intersection(words(s))) for _,s,_ in hits)<max(min(2,len(q)),.38*len(q)):
            return "Insufficient evidence.", []
        options = "\n".join(f"{i}. {s}" for i,(_,s,_) in enumerate(hits,1))
        msg = [{"role":"user","content":f"Which passage best answers this question? {question}\n{options}\nReply with its number only."}]
        prompt = self.tok.apply_chat_template(msg, tokenize=False, add_generation_prompt=True)
        with torch.inference_mode():
            logits = self.llm(**self.tok(prompt,return_tensors="pt"),logits_to_keep=1).logits[0,-1]
            ids = [self.tok.encode(str(i+1),add_special_tokens=False)[0] for i in range(len(hits))]
            probs = logits[ids].softmax(0).tolist()
        # The language model can promote close candidates but never invent text or page numbers.
        hits = sorted(hits,key=lambda h:h[2]/hits[0][2]+.32*probs[hits.index(h)],reverse=True)
        selected = hits[:1]
        if re.search(r"\b(compare|both|versus|each)\b",question,re.I):
            for h in sorted(hits[1:], key=lambda x: len(q.intersection(words(x[1]))-set(words(selected[0][1]))),reverse=True):
                if q.intersection(words(h[1]))-set(words(selected[0][1])) and (" | " not in selected[0][1] or (" | " in h[1] and (h[0]==selected[0][0] or "compare" in question.lower()))):
                    selected.append(h)
                    break
        return "\n".join(f"[p. {p}] {s}" for p,s,_ in selected),hits

if __name__=="__main__":
    import sys
    bot = Assistant(ROOT/"models/qwen",ROOT/"curriculum.pdf")
    print(bot.answer(" ".join(sys.argv[1:]) or input("Question: "))[0])



