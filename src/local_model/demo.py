"""Gradio demo: mətn -> səviyyə -> sadə mətn + oxunaqlılıq (əvvəl -> sonra).

Yekun adapterlə işlətmək (repo kökündən):
    python src/local_model/demo.py --adapter runs/lora_qwen3b/checkpoint-<N>
Kaggle/Colab-da link lazımdırsa: --share əlavə et.
Generasiya benchmark-dakı ilə eynidir (generate_lora.py): eyni qısa prompt, greedy, max_new_tokens=512.
"""
import argparse
import gradio as gr
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel
from common import olc, qisa_prompt

p = argparse.ArgumentParser()
p.add_argument("--base", default="Qwen/Qwen2.5-3B-Instruct", help="adapterin öyrədildiyi baza model")
p.add_argument("--adapter", required=True, help="adapter qovluğu, məs. runs/lora_qwen3b/checkpoint-136")
p.add_argument("--max_new_tokens", type=int, default=512)
p.add_argument("--repetition_penalty", type=float, default=1.0, help="1.0 = benchmark-dakı kimi")
p.add_argument("--share", action="store_true", help="Gradio ictimai link (Kaggle/Colab üçün)")
p.add_argument("--port", type=int, default=7860)
a = p.parse_args()

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
# train_lora.py ilə eyni: A100 -> bf16, T4 -> fp16, CPU -> fp32
if DEVICE == "cuda":
    DTYPE = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
else:
    DTYPE = torch.float32

tok = AutoTokenizer.from_pretrained(a.base)
baza = AutoModelForCausalLM.from_pretrained(a.base, dtype=DTYPE).to(DEVICE)
model = PeftModel.from_pretrained(baza, a.adapter).eval()
print(f"Model: {a.base} + {a.adapter} ({DEVICE}, {DTYPE})")


@torch.no_grad()
def sadelesdir(metn, seviyye):
    metn = (metn or "").strip()
    if not metn:
        return "", "Mətn daxil edin."
    prompt = tok.apply_chat_template([{"role": "user", "content": qisa_prompt(metn, seviyye)}],
                                     tokenize=False, add_generation_prompt=True)
    inputs = tok(prompt, return_tensors="pt", add_special_tokens=False).to(DEVICE)
    out = model.generate(**inputs, max_new_tokens=a.max_new_tokens, do_sample=False,
                         repetition_penalty=a.repetition_penalty,
                         pad_token_id=tok.pad_token_id or tok.eos_token_id)
    cavab = tok.decode(out[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True).strip()
    o1, o2 = olc(metn), olc(cavab)
    info = (f"Orta cümlə uzunluğu: {o1['cumle_uzunlugu']} → {o2['cumle_uzunlugu']} söz\n"
            f"Uzun söz faizi: {o1['uzun_soz_faiz']}% → {o2['uzun_soz_faiz']}%")
    return cavab, info


gr.Interface(
    fn=sadelesdir,
    inputs=[gr.Textbox(lines=6, label="Mürəkkəb mətn"),
            gr.Radio(["uşaq", "yeniyetmə", "ümumi"], value="uşaq", label="Səviyyə")],
    outputs=[gr.Textbox(label="Sadə mətn"), gr.Textbox(label="Oxunaqlılıq (əvvəl → sonra)")],
    title="AzSimple — Azərbaycanca mətn sadələşdirmə",
    description=f"Model: {a.base} + LoRA ({a.adapter})",
).launch(share=a.share, server_port=a.port)
