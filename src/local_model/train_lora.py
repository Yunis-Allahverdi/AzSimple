"""LoRA fine-tune (smoke test və tam öyrətmə üçün eyni skript).

Data (JSONL): hər sətir bir nümunədir, Hissə 2-nin formatı {id, domain, level, text, simple}.
level: "uşaq" / "yeniyetmə" / "ümumi" (və ya usaq / yeniyetme / umumi).
Öyrətmə prompt-u (Hissə 2 ilə razılaşdırılıb, 7 dek): "Mətni {səviyyə} səviyyəsi üçün sadələşdir:\n{mətn}".
Zero-shot və benchmark isə v4 prompt ilə (zeroshot.py).

Smoke test (CPU):
  python src/local_model/train_lora.py --model Qwen/Qwen2.5-0.5B-Instruct \
      --train src/local_model/smoke_3.jsonl --epochs 30 --lr 1e-3 --batch_size 1 --grad_accum 1 \
      --r 8 --alpha 16 --warmup 0 --run runs/lora_smoke_cpu
Tam öyrətmə (GPU, 20GB slice): sbatch src/local_model/train.sbatch
Kəsilsə, eyni əmrə --resume əlavə et: son checkpoint-dən davam edir.
"""
import argparse, glob, json, math, os, random, time

import torch
from peft import LoraConfig, get_peft_model, set_peft_model_state_dict
from safetensors.torch import load_file
from transformers import AutoModelForCausalLM, AutoTokenizer, get_linear_schedule_with_warmup

from common import SEVIYYELER, qisa_prompt

p = argparse.ArgumentParser()
p.add_argument("--model", default="Qwen/Qwen2.5-0.5B-Instruct")
p.add_argument("--train", required=True)
p.add_argument("--dev", default=None)
p.add_argument("--run", required=True)
p.add_argument("--epochs", type=int, default=3)
p.add_argument("--lr", type=float, default=2e-4)
p.add_argument("--batch_size", type=int, default=4)
p.add_argument("--grad_accum", type=int, default=4, help="effektiv batch = batch_size x grad_accum")
p.add_argument("--max_len", type=int, default=1024)
p.add_argument("--warmup", type=float, default=0.03, help="addımların neçə hissəsi warmup")
p.add_argument("--r", type=int, default=16)
p.add_argument("--alpha", type=int, default=32)
p.add_argument("--dropout", type=float, default=0.05)
p.add_argument("--save_every", type=int, default=200, help="neçə optimizer addımından bir checkpoint")
p.add_argument("--grad_ckpt", action="store_true", help="gradient checkpointing (yaddaşa qənaət)")
p.add_argument("--load_in_4bit", action="store_true", help="4-bit NF4 QLoRA (8-10GB GPU-lar üçün)")
p.add_argument("--resume", action="store_true")
p.add_argument("--seed", type=int, default=42)
a = p.parse_args()

random.seed(a.seed)
torch.manual_seed(a.seed)
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
# bf16 A100-də; T4 bf16 dəstəkləmir -> fp16 (LoRA qatları peft tərəfindən fp32 saxlanılır)
if DEVICE == "cuda":
    DTYPE = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
else:
    DTYPE = torch.float32
os.makedirs(a.run, exist_ok=True)

# ---------- model ----------
tok = AutoTokenizer.from_pretrained(a.model)
if a.load_in_4bit:
    from peft import prepare_model_for_kbit_training
    from transformers import BitsAndBytesConfig

    bnb_cfg = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_use_double_quant=True,
        bnb_4bit_compute_dtype=DTYPE,
    )
    model = AutoModelForCausalLM.from_pretrained(
        a.model, quantization_config=bnb_cfg, device_map={"": 0}, attn_implementation="sdpa"
    )
    model = prepare_model_for_kbit_training(model, use_gradient_checkpointing=a.grad_ckpt)
else:
    model = AutoModelForCausalLM.from_pretrained(a.model, dtype=DTYPE, attn_implementation="sdpa").to(DEVICE)
    if a.grad_ckpt:
        model.gradient_checkpointing_enable()
        model.enable_input_require_grads()
model = get_peft_model(model, LoraConfig(r=a.r, lora_alpha=a.alpha, lora_dropout=a.dropout,
                                         target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
                                         task_type="CAUSAL_LM"))
model.print_trainable_parameters()


# ---------- data ----------
def oxu(yol):
    """JSONL -> [(text, level, simple)] siyahısı. Səviyyə adı v4/qisa_prompt-dakı kimi olur (uşaq/yeniyetmə/ümumi)."""
    numuneler = []
    for setir in open(yol, encoding="utf-8"):
        q = json.loads(setir)
        level = SEVIYYELER.get(q["level"], q["level"])  # "usaq" -> "uşaq"
        assert level in SEVIYYELER.values(), f"naməlum səviyyə: {q['level']} ({q.get('id')})"
        assert isinstance(q["simple"], str), f"simple mətn olmalıdır ({q.get('id')})"
        numuneler.append((q["text"], level, q["simple"]))
    return numuneler


def tokenize(text, level, simple):
    prompt = tok.apply_chat_template([{"role": "user", "content": qisa_prompt(text, level)}],
                                     tokenize=False, add_generation_prompt=True)
    p_ids = tok(prompt, add_special_tokens=False)["input_ids"]
    c_ids = tok(simple + tok.eos_token, add_special_tokens=False)["input_ids"]
    ids = (p_ids + c_ids)[: a.max_len]
    labels = ([-100] * len(p_ids) + c_ids)[: a.max_len]  # sualı öyrətmirik, yalnız cavabı
    return ids, labels


def yigin(batch):
    """Batch-i eyni uzunluğa gətir (padding); pad yerləri loss-a düşmür."""
    n = max(len(x[0]) for x in batch)
    pad = tok.pad_token_id
    ids = torch.tensor([x[0] + [pad] * (n - len(x[0])) for x in batch])
    labels = torch.tensor([x[1] + [-100] * (n - len(x[1])) for x in batch])
    mask = torch.tensor([[1] * len(x[0]) + [0] * (n - len(x[0])) for x in batch])
    return ids.to(DEVICE), labels.to(DEVICE), mask.to(DEVICE)


train = [tokenize(*n) for n in oxu(a.train)]
dev = [tokenize(*n) for n in oxu(a.dev)] if a.dev else []
kesilen = sum(len(x[0]) >= a.max_len for x in train)
print(f"train: {len(train)} nümunə ({kesilen} kəsildi, max_len={a.max_len}), dev: {len(dev)}")

batches_per_epoch = math.ceil(len(train) / a.batch_size)
steps_per_epoch = math.ceil(batches_per_epoch / a.grad_accum)
total_steps = steps_per_epoch * a.epochs

opt = torch.optim.AdamW([x for x in model.parameters() if x.requires_grad], lr=a.lr)
sched = get_linear_schedule_with_warmup(opt, int(a.warmup * total_steps), total_steps)


# ---------- checkpoint ----------
def saxla(step):
    yol = f"{a.run}/checkpoint-{step}"
    if os.path.exists(f"{yol}/state.pt"):
        return
    model.save_pretrained(yol)
    torch.save({"opt": opt.state_dict(), "sched": sched.state_dict(), "step": step,
                "rng": torch.get_rng_state(),
                "cuda_rng": torch.cuda.get_rng_state_all() if DEVICE == "cuda" else None}, f"{yol}/state.pt")
    print(f"checkpoint: {yol}")


start_step = 0
if a.resume:
    ckpts = sorted(glob.glob(f"{a.run}/checkpoint-*"), key=lambda s: int(s.rsplit("-", 1)[1]))
    if ckpts:
        son = ckpts[-1]
        set_peft_model_state_dict(model, load_file(f"{son}/adapter_model.safetensors"))
        st = torch.load(f"{son}/state.pt", weights_only=False)
        opt.load_state_dict(st["opt"]); sched.load_state_dict(st["sched"]); start_step = st["step"]
        torch.set_rng_state(st["rng"])  # dropout eyni təsadüfi ədədləri versin
        if st["cuda_rng"] is not None:
            torch.cuda.set_rng_state_all(st["cuda_rng"])
        print(f"davam: {son} (addım {start_step}/{total_steps})")


@torch.no_grad()
def dev_loss():
    if not dev:
        return None
    model.eval()
    cem = 0.0
    for i in range(0, len(dev), a.batch_size):
        ids, labels, mask = yigin(dev[i:i + a.batch_size])
        cem += model(input_ids=ids, attention_mask=mask, labels=labels).loss.item()
    model.train()
    return round(cem / math.ceil(len(dev) / a.batch_size), 4)


# ---------- öyrətmə ----------
json.dump({**vars(a), "device": DEVICE, "dtype": str(DTYPE), "train_examples": len(train), "dev_examples": len(dev),
           "total_steps": total_steps, "date": time.strftime("%Y-%m-%d %H:%M")},
          open(f"{a.run}/params.json", "w"), indent=1)
log = open(f"{a.run}/log.jsonl", "a")
model.train()
step, t0 = start_step, time.time()
for epoch in range(a.epochs):
    sira = list(range(len(train)))
    random.Random(a.seed + epoch).shuffle(sira)  # hər epoch eyni seed-lə qarışdırılır (reproducible)
    cem, say = 0.0, 0
    for b in range(batches_per_epoch):
        step_bu = epoch * steps_per_epoch + b // a.grad_accum + 1
        if step_bu <= start_step:  # resume: artıq görülmüş addımları keç
            continue
        ids, labels, mask = yigin([train[i] for i in sira[b * a.batch_size:(b + 1) * a.batch_size]])
        loss = model(input_ids=ids, attention_mask=mask, labels=labels).loss
        (loss / a.grad_accum).backward()
        cem += loss.item(); say += 1
        if (b + 1) % a.grad_accum == 0 or b == batches_per_epoch - 1:
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step(); sched.step(); opt.zero_grad()
            step = step_bu
            if step % 10 == 0 or step == total_steps:
                qeyd = {"step": step, "epoch": epoch + 1, "train_loss": round(cem / say, 4),
                        "lr": sched.get_last_lr()[0], "min": round((time.time() - t0) / 60, 1)}
                print(qeyd); log.write(json.dumps(qeyd) + "\n"); log.flush()
                cem, say = 0.0, 0
            if step % a.save_every == 0:
                saxla(step)
    if (epoch + 1) * steps_per_epoch > start_step:
        qeyd = {"epoch_end": epoch + 1, "step": step, "dev_loss": dev_loss()}
        print(qeyd); log.write(json.dumps(qeyd) + "\n"); log.flush()
        saxla(step)

model.save_pretrained(a.run)  # son adapter run qovluğunun özündə
print("Hazırdır:", a.run)
