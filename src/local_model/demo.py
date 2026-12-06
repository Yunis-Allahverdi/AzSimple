"""Gradio demo: mətn -> səviyyə -> sadə mətn + oxunaqlılıq (əvvəl -> sonra).

İşlətmək: python src/local_model/demo.py --adapter runs/lora_smoke_cpu
"""
import argparse
import gradio as gr
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel
from common import olc, qisa_prompt

p = argparse.ArgumentParser()
p.add_argument("--base", default="Qwen/Qwen2.5-0.5B-Instruct")
p.add_argument("--adapter", required=True)
a = p.parse_args()

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
tok = AutoTokenizer.from_pretrained(a.base)
baza = AutoModelForCausalLM.from_pretrained(a.base, torch_dtype=torch.float32).to(DEVICE)
model = PeftModel.from_pretrained(baza, a.adapter).eval()


def sadelesdir(metn, seviyye):
    prompt = tok.apply_chat_template([{"role": "user", "content": qisa_prompt(metn, seviyye)}],
                                     tokenize=False, add_generation_prompt=True)
    inputs = tok(prompt, return_tensors="pt").to(DEVICE)
    with torch.no_grad():
        out = model.generate(**inputs, max_new_tokens=200, do_sample=False, repetition_penalty=1.2)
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
).launch()
