"""Zero-shot: v4 prompt ilə açıq modeli işlət, nəticəni runs/-a yaz.

İşlətmək (sınaq): python src/local_model/zeroshot.py --model Qwen/Qwen2.5-0.5B-Instruct --limit 2 --levels usaq
GPU-da tam:      python src/local_model/zeroshot.py --model Qwen/Qwen2.5-1.5B-Instruct
"""
import argparse, json, os, time
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from common import SEVIYYELER

p = argparse.ArgumentParser()
p.add_argument("--model", default="Qwen/Qwen2.5-1.5B-Instruct")
p.add_argument("--data", default="data/pilot_19.jsonl")
p.add_argument("--prompt", default="src/prompts/v4.txt")
p.add_argument("--limit", type=int, default=None, help="yalnız ilk N mətn")
p.add_argument("--levels", default="usaq,yeniyetme,umumi")
p.add_argument("--max_new_tokens", type=int, default=512)
a = p.parse_args()

torch.manual_seed(42)
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
tok = AutoTokenizer.from_pretrained(a.model)
model = AutoModelForCausalLM.from_pretrained(
    a.model, torch_dtype=torch.bfloat16 if DEVICE == "cuda" else torch.float32).to(DEVICE).eval()
PROMPT = open(a.prompt, encoding="utf-8").read()
assert "{MƏTN}" in PROMPT and "{SƏVİYYƏ}" in PROMPT, "prompt-da boş yerlər tapılmadı"


def sadelesdir(metn, seviyye):
    prompt = PROMPT.replace("{MƏTN}", metn).replace("{SƏVİYYƏ}", seviyye)
    text = tok.apply_chat_template([{"role": "user", "content": prompt}], tokenize=False, add_generation_prompt=True)
    inputs = tok(text, return_tensors="pt").to(DEVICE)
    with torch.no_grad():
        out = model.generate(**inputs, max_new_tokens=a.max_new_tokens, do_sample=False)
    return tok.decode(out[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True).strip()


qeydler = [json.loads(s) for s in open(a.data, encoding="utf-8")][: a.limit]
levels = a.levels.split(",")
run = f"runs/zeroshot_{a.model.split('/')[-1]}"
os.makedirs(run, exist_ok=True)
with open(f"{run}/outputs.jsonl", "w", encoding="utf-8") as out:
    for q in qeydler:
        for s in levels:
            t = time.time()
            q["simple"][s] = sadelesdir(q["text"], SEVIYYELER[s])
            print(f"{q['id']} [{s}] {time.time() - t:.0f} san")
        q["model"] = a.model
        out.write(json.dumps(q, ensure_ascii=False) + "\n")

json.dump({"model": a.model, "prompt_version": "v4", "do_sample": False, "max_new_tokens": a.max_new_tokens,
           "device": DEVICE, "texts": len(qeydler), "levels": levels, "seed": 42,
           "date": time.strftime("%Y-%m-%d %H:%M")}, open(f"{run}/params.json", "w"), indent=1)
print("Saxlanıldı:", run)
