"""AzSimple — paralel sadələşdirmə datasetinin generasiyası (Gemini API).

İstifadə:
    python src/generate.py --limit 2
    python src/generate.py --domain bank
    python src/generate.py --prompt v5 --domain qanun          # 1 sorğuda 3 səviyyə (JSON)
    python src/generate.py --prompt v5 --sources data/sources/sources.jsonl --limit 450

v4: hər səviyyə üçün ayrıca sorğu (3 sorğu/bənd) -> parallel_v0.jsonl
v5: bir sorğuda 3 səviyyə, JSON çıxış (1 sorğu/bənd) -> parallel_v1.jsonl
Pulsuz tier: gündə 500 sorğu (3.1 Flash Lite), ona görə toplu generasiya v5 ilə.
"""

import argparse
import hashlib
import json
import os
import re
import sys
import time
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

from checks import LEVELS, check_item, count_words, summarize

# ---- Parametrlər ----
MODEL = "gemini-3.1-flash-lite"
TEMPERATURE = 0.3
PROMPT_VERSION = "v4"      # --prompt ilə dəyişir
MAX_RETRIES = 3            # ilk cəhddən sonra ən çox 3 təkrar
RETRY_BASE_WAIT = 5        # saniyə: 5, 10, 20
RATE_LIMIT_BASE_WAIT = 20  # 429 üçün saniyə: 20, 40, 80
PAUSE_BETWEEN = 6          # sorğular arasında pauza (saniyə)
REQUEST_TIMEOUT_MS = 90_000  # bir sorğu üçün maksimum gözləmə (ms)

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
OUT_FILES = {"v4": "parallel_v0.jsonl", "v5": "parallel_v1.jsonl"}
JOINT_PROMPTS = {"v5"}     # bu prompt-lar 3 səviyyəni bir JSON-da qaytarır

DOMAINS = ["qanun", "bank", "xeber"]
PUBLIC_DOMAINS = ["qanun"]

# Promptda göstərilən səviyyə adları
LEVEL_NAMES = {"usaq": "uşaq", "yeniyetme": "yeniyetmə", "umumi": "ümumi"}


def clean_input(text):
    text = re.sub(r"\s*\[\d+\]", "", text)   # [57] kimi istinad nişanları
    text = re.sub(r"\s+", " ", text)          # sətir qırılmaları -> bir boşluq
    return text.strip()


def clean_output(text):
    text = text.strip().strip('"').strip()     # model """...""" qaytarsa
    text = text.replace("**", "")
    text = re.sub(r"^\s*#+\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"\s*\[\d+\]", "", text)
    lines = [line.rstrip() for line in text.splitlines()]
    text = "\n".join(lines)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def load_paragraphs(domain):
    path = RAW_DIR / (domain + ".txt")
    raw = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    blocks = re.split(r"\n\s*\n", raw)
    items = []
    for block in blocks:
        text = clean_input(block)
        if not text:
            continue
        # id məzmuna bağlıdır: raw faylda sıra dəyişsə də sabit qalır
        sha = hashlib.sha1(text.encode("utf-8")).hexdigest()
        items.append({"id": f"{domain}_{sha[:10]}", "source": path.name,
                      "domain": domain, "text": text})
    return items


def load_done_ids(path):
    done = set()
    if path.exists():
        with open(path, encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    done.add(json.loads(line)["id"])
    return done


def parse_joint(text):
    """v5 cavabı: {"usaq","yeniyetme","umumi"} JSON. Səhvdirsə None."""
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text)
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return None
    if not isinstance(data, dict):
        return None
    out = {}
    for level in LEVELS:
        value = data.get(level)
        if not isinstance(value, str) or not value.strip():
            return None
        out[level] = clean_output(value)
    return out


JOINT_SCHEMA = types.Schema(
    type=types.Type.OBJECT,
    properties={lv: types.Schema(type=types.Type.STRING) for lv in LEVELS},
    required=LEVELS,
    property_ordering=LEVELS,
)


def call_model(client, prompt, joint=False):
    """Bir sorğu, retry ilə. Uğursuz olarsa (None, xəta_kodu) qaytarır.
    joint=True: cavab dict {səviyyə: mətn} olur."""
    if joint:
        config = types.GenerateContentConfig(temperature=TEMPERATURE,
                                             response_mime_type="application/json",
                                             response_schema=JOINT_SCHEMA)
    else:
        config = types.GenerateContentConfig(temperature=TEMPERATURE)
    last_code = None
    for attempt in range(MAX_RETRIES + 1):
        try:
            response = client.models.generate_content(
                model=MODEL, contents=prompt, config=config)
            if response.text and response.text.strip():
                if not joint:
                    return clean_output(response.text), None
                parsed = parse_joint(response.text)
                if parsed is not None:
                    return parsed, None
                last_code = "badjson"
                print("    JSON oxunmadı", f"(cəhd {attempt + 1})")
            else:
                last_code = "empty"
                print("    boş cavab", f"(cəhd {attempt + 1})")
            wait = RETRY_BASE_WAIT * (2 ** attempt)
        except errors.APIError as e:
            last_code = e.code
            print("    API xətası", e.code, e.status, f"(cəhd {attempt + 1}):", str(e.message)[:200])
            if e.code in (400, 401, 403, 404):   # təkrarlamağın mənası yoxdur
                return None, last_code
            base = RATE_LIMIT_BASE_WAIT if e.code in (429, 503) else RETRY_BASE_WAIT
            wait = base * (2 ** attempt)
        except Exception as e:  # şəbəkə xətaları və s.
            last_code = type(e).__name__
            print("    xəta:", type(e).__name__, f"(cəhd {attempt + 1})")
            wait = RETRY_BASE_WAIT * (2 ** attempt)
        if attempt < MAX_RETRIES:
            print(f"    {wait} san. gözlənilir...")
            time.sleep(wait)
    return None, last_code


def main():
    sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=None, help="neçə yeni bənd emal olunsun")
    parser.add_argument("--domain", default=None, help="qanun | bank | xeber | ... (--sources ilə istənilən domen)")
    parser.add_argument("--prompt", choices=sorted(OUT_FILES), default=PROMPT_VERSION)
    parser.add_argument("--sources", default=None,
                        help="JSONL mənbə faylı ({id, domain, source, text}); verilməsə data/raw/*.txt")
    args = parser.parse_args()

    prompt_version = args.prompt
    joint = prompt_version in JOINT_PROMPTS
    out_path = ROOT / "data" / "generated" / OUT_FILES[prompt_version]
    prompt_path = ROOT / "src" / "prompts" / (prompt_version + ".txt")

    load_dotenv(ROOT / ".env")
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("GEMINI_API_KEY tapılmadı (.env faylını yoxla)")
        sys.exit(1)
    # 90 san. cavab gəlməsə sorğu kəsilir və call_model-in retry-ı işə düşür (əvvəl donub qalırdı)
    client = genai.Client(api_key=api_key, http_options=types.HttpOptions(timeout=REQUEST_TIMEOUT_MS))

    template = prompt_path.read_text(encoding="utf-8")

    paragraphs = []
    if args.sources:
        with open(args.sources, encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    rec = json.loads(line)
                    if args.domain is None or rec["domain"] == args.domain:
                        paragraphs.append(rec)
    else:
        domains = [args.domain] if args.domain else DOMAINS
        for d in domains:
            paragraphs += load_paragraphs(d)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    done = load_done_ids(out_path)
    todo = [p for p in paragraphs if p["id"] not in done]
    if args.limit is not None:
        todo = todo[:args.limit]

    ready = sum(1 for p in paragraphs if p["id"] in done)
    print(f"Model: {MODEL} | prompt: {prompt_version} ({'1 sorğu' if joint else '3 sorğu'}/bənd) | bənd: {len(paragraphs)}, "
          f"hazır: {ready}, bu dəfə: {len(todo)}")

    written = 0
    first_request = True
    for p in todo:
        simple = {}
        failed_code = None
        if joint:
            if not first_request:
                time.sleep(PAUSE_BETWEEN)
            first_request = False
            out, code = call_model(client, template.replace("{MƏTN}", p["text"]), joint=True)
            if out is None:
                failed_code = code
            else:
                simple = out
        else:
            for level in LEVELS:
                if not first_request:
                    time.sleep(PAUSE_BETWEEN)
                first_request = False
                prompt = template.replace("{MƏTN}", p["text"]).replace("{SƏVİYYƏ}", LEVEL_NAMES[level])
                out, code = call_model(client, prompt)
                if out is None:
                    failed_code = code
                    break
                simple[level] = out

        if failed_code is not None:
            print(f"{p['id']} | UĞURSUZ (kod {failed_code}) — yazılmadı, növbəti işə salmada təkrarlanacaq")
            if failed_code in (429, 401, 403):
                print("Kvota/icazə problemi — dayandırılır.")
                break
            continue

        checks = check_item(p["text"], simple)
        record = {
            "id": p["id"],
            "source": p["source"],
            "domain": p["domain"],
            "src_level": "boyuk",
            "text": p["text"],
            "simple": simple,
            "model": MODEL,
            "prompt_version": prompt_version,
            "temperature": TEMPERATURE,
            "verified": False,
            "public_ok": p["domain"] in PUBLIC_DOMAINS,
            "checks": checks,
            "notes": "",
            "created_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        }
        with open(out_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
        written += 1

        words = " ".join(f"{lv}={count_words(simple[lv])}" for lv in LEVELS)
        print(f"{p['id']} | orijinal={count_words(p['text'])} {words} | {summarize(checks)}")

    print(f"Bitdi: {written} bənd yazıldı -> {out_path}")


if __name__ == "__main__":
    main()
