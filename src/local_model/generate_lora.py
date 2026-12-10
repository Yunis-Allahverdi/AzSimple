"""Fine-tune olunmuş LoRA adapteri ilə (və ya adaptersiz baza modeli ilə) toplu generasiya.

Benchmark-50 üçün (Hissə 3 cədvəli):
  python src/local_model/generate_lora.py --model Qwen/Qwen2.5-3B-Instruct --adapter runs/lora_qwen3b \
      --data data/benchmark/benchmark_50_sources.jsonl --run runs/benchmark_lora_qwen3b
Bonus (Llama):
  python src/local_model/generate_lora.py --model meta-llama/Llama-3.2-3B-Instruct --adapter runs/lora_llama3b \
      --data data/benchmark/benchmark_50_sources.jsonl --run runs/benchmark_lora_llama3b
Val üzərində yoxlama (test-ə toxunmadan): --data data/train/val.jsonl

Giriş: JSONL, hər sətirdə ən azı {id, text} (domain varsa saxlanılır). Eyni id bir neçə dəfə gəlsə (məs. val.jsonl-da
hər səviyyə ayrıca sətirdir), mətn bir dəfə işlənir.
Çıxış: <run>/outputs.jsonl, format {id, domain, text, simple: {usaq, yeniyetme, umumi}, model, adapter, prompt}
+ <run>/params.json. Kəsilsə, yenidən işlət: hazır id-lər keçilir.
Prompt: adapter varsa öyrətmədəki qısa təlimat (qisa_prompt); --prompt_file verilsə (məs. v4) o işlənir.
"""
import argparse, json, os, time

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from common import SEVIYYELER, qisa_prompt

p = argparse.ArgumentParser()
p.add_argument("--model", default="Qwen/Qwen2.5-3B-Instruct")
p.add_argument("--adapter", default=None, help="LoRA adapter qovluğu (yoxdursa baza model)")
p.add_argument("--data", required=True)
p.add_argument("--run", required=True)
p.add_argument("--prompt_file", default=None, help="v4 kimi {MƏTN}/{SƏVİYYƏ} şablonu; verilməsə qısa təlimat")
p.add_argument("--max_new_tokens", type=int, default=512)
p.add_argument("--seed", type=int, default=42)
a = p.parse_args()

torch.manual_seed(a.seed)
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
if DEVICE == "cuda":
    DTYPE = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
else:
    DTYPE = torch.float32

tok = AutoTokenizer.from_pretrained(a.model)
model = AutoModelForCausalLM.from_pretrained(a.model, dtype=DTYPE).to(DEVICE)
if a.adapter:
    from peft import PeftModel
    model = PeftModel.from_pretrained(model, a.adapter)
model.eval()

SABLON = open(a.prompt_file, encoding="utf-8").read() if a.prompt_file else None
if SABLON:
    assert "{MƏTN}" in SABLON and "{SƏVİYYƏ}" in SABLON, "şablonda {MƏTN}/{SƏVİYYƏ} yoxdur"


def sual(metn, seviyye):
    if SABLON:
        return SABLON.replace("{MƏTN}", metn).replace("{SƏVİYYƏ}", seviyye)
    return qisa_prompt(metn, seviyye)


@torch.no_grad()
def sadelesdir(metn, seviyye):
    text = tok.apply_chat_template([{"role": "user", "content": sual(metn, seviyye)}],
                                   tokenize=False, add_generation_prompt=True)
    inputs = tok(text, return_tensors="pt", add_special_tokens=False).to(DEVICE)
    out = model.generate(**inputs, max_new_tokens=a.max_new_tokens, do_sample=False,
                         pad_token_id=tok.pad_token_id or tok.eos_token_id)
    return tok.decode(out[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True).strip()


# giriş: hər id bir dəfə
qeydler, gorulen = [], set()
for setir in open(a.data, encoding="utf-8"):
    q = json.loads(setir)
    if q["id"] not in gorulen:
        gorulen.add(q["id"])
        qeydler.append({"id": q["id"], "domain": q.get("domain"), "text": q["text"]})

os.makedirs(a.run, exist_ok=True)
cixis = f"{a.run}/outputs.jsonl"
hazir = {json.loads(s)["id"] for s in open(cixis, encoding="utf-8")} if os.path.exists(cixis) else set()

t0 = time.time()
for q in qeydler:
    if q["id"] in hazir:
        continue
    q["simple"] = {acar: sadelesdir(q["text"], ad) for acar, ad in SEVIYYELER.items()}
    q.update({"model": a.model, "adapter": a.adapter,
              "prompt": os.path.basename(a.prompt_file) if a.prompt_file else "qisa_telimat"})
    with open(cixis, "a", encoding="utf-8") as f:
        f.write(json.dumps(q, ensure_ascii=False) + "\n")
    print(f"{q['id']} hazır ({(time.time() - t0) / 60:.1f} dəq)", flush=True)

json.dump({**vars(a), "device": DEVICE, "dtype": str(DTYPE), "do_sample": False, "texts": len(qeydler),
           "date": time.strftime("%Y-%m-%d %H:%M")}, open(f"{a.run}/params.json", "w"), indent=1)
print("Bitdi:", cixis)
