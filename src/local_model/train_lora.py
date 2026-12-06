"""LoRA fine-tune. Data: JSONL, hər sətirdə {"text", "level", "simple"}.

Smoke test (CPU): python src/local_model/train_lora.py --model Qwen/Qwen2.5-0.5B-Instruct --data src/local_model/smoke_3.jsonl --epochs 30 --lr 1e-3 --run runs/lora_smoke_cpu
Qeyd: tam öyrətmə üçün batch, gradient accumulation, checkpoint/resume GPU mərhələsində əlavə olunacaq.
"""
import argparse, json, os, time
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import LoraConfig, get_peft_model
from common import qisa_prompt

p = argparse.ArgumentParser()
p.add_argument("--model", default="Qwen/Qwen2.5-0.5B-Instruct")
p.add_argument("--data", required=True)
p.add_argument("--run", required=True)
p.add_argument("--epochs", type=int, default=3)
p.add_argument("--lr", type=float, default=2e-4)
p.add_argument("--r", type=int, default=8)
p.add_argument("--alpha", type=int, default=16)
p.add_argument("--seed", type=int, default=42)
a = p.parse_args()

torch.manual_seed(a.seed)
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
tok = AutoTokenizer.from_pretrained(a.model)
model = AutoModelForCausalLM.from_pretrained(
    a.model, torch_dtype=torch.bfloat16 if DEVICE == "cuda" else torch.float32).to(DEVICE)
model = get_peft_model(model, LoraConfig(r=a.r, lora_alpha=a.alpha, lora_dropout=0.05,
                                         target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
                                         task_type="CAUSAL_LM"))
model.print_trainable_parameters()


def hazirla(n):
    prompt = tok.apply_chat_template([{"role": "user", "content": qisa_prompt(n["text"], n["level"])}],
                                     tokenize=False, add_generation_prompt=True)
    ids = tok(prompt + n["simple"] + tok.eos_token, return_tensors="pt")["input_ids"][0]
    labels = ids.clone()
    labels[: len(tok(prompt)["input_ids"])] = -100  # sualı öyrətmirik, yalnız cavabı
    return ids.unsqueeze(0).to(DEVICE), labels.unsqueeze(0).to(DEVICE)


data = [hazirla(json.loads(s)) for s in open(a.data, encoding="utf-8")]
opt = torch.optim.AdamW([x for x in model.parameters() if x.requires_grad], lr=a.lr)
os.makedirs(a.run, exist_ok=True)
log = open(f"{a.run}/log.txt", "w")

model.train()
for epoch in range(1, a.epochs + 1):
    cem = 0.0
    for ids, labels in data:
        loss = model(input_ids=ids, labels=labels).loss
        loss.backward(); opt.step(); opt.zero_grad()
        cem += loss.item()
    setir = f"epoch {epoch}: loss = {cem / len(data):.4f}"
    print(setir); log.write(setir + "\n")

model.save_pretrained(a.run)
json.dump({**vars(a), "device": DEVICE, "examples": len(data), "final_loss": round(cem / len(data), 4),
           "date": time.strftime("%Y-%m-%d %H:%M")}, open(f"{a.run}/params.json", "w"), indent=1)
print("Saxlanıldı:", a.run)
