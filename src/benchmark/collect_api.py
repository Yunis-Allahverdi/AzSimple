"""AzSimple Hissə 3 — API əsaslı benchmark toplayıcısı (DeepSeek / OpenAI / Gemini).

Əlavə paket tələb etmir (yalnız standart Python `urllib` + `python-dotenv`).
Bütün modellərə EYNİ `src/prompts/v4.txt` prompt-u göndərilir və XAM çıxışlar
dəyişdirilmədən `runs/benchmark_<tag>/outputs.jsonl` faylına yazılır.
Kəsilsə, yenidən işə salanda qaldığı yerdən (tamamlanmamış ID-lərdən) davam edir.

İstifadə nümunələri:
  # DeepSeek (DEEPSEEK_API_KEY .env faylında və ya mühit dəyişənində)
  python3 src/benchmark/collect_api.py --provider deepseek --model deepseek-chat

  # İlk 3 mətndə sınaq
  python3 src/benchmark/collect_api.py --provider deepseek --model deepseek-chat --limit 3

  # OpenAI (GPT)
  python3 src/benchmark/collect_api.py --provider openai --model gpt-4o

  # Gemini REST API (GEMINI_API_KEY)
  python3 src/benchmark/collect_api.py --provider gemini --model gemini-2.5-flash
"""

import argparse
import concurrent.futures
import json
import os
import sys
import threading
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:
    def load_dotenv(*_a, **_kw):
        pass

ROOT = Path(__file__).resolve().parent.parent.parent
LEVELS = ["usaq", "yeniyetme", "umumi"]
LEVEL_NAMES = {"usaq": "uşaq", "yeniyetme": "yeniyetmə", "umumi": "ümumi"}

ENDPOINTS = {
    "deepseek": ("https://api.deepseek.com/chat/completions", "DEEPSEEK_API_KEY"),
    "openai": ("https://api.openai.com/v1/chat/completions", "OPENAI_API_KEY"),
    "gemini": ("https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent", "GEMINI_API_KEY"),
}


def post_json(url: str, payload: dict, headers: dict, timeout: int = 90) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def call_provider(provider: str, model: str, api_key: str, prompt: str, temperature: float,
                  max_tokens: int, max_retries: int = 3) -> str:
    last_err = None
    for attempt in range(max_retries + 1):
        try:
            if provider in ("deepseek", "openai"):
                url = ENDPOINTS[provider][0]
                headers = {
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {api_key}",
                }
                payload = {
                    "model": model,
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": temperature,
                    "max_tokens": max_tokens,
                }
                res = post_json(url, payload, headers)
                text = res["choices"][0]["message"]["content"]
                if text and text.strip():
                    return text.strip()
                last_err = "empty response"
            elif provider == "gemini":
                url = ENDPOINTS["gemini"][0].format(model=model) + f"?key={api_key}"
                headers = {"Content-Type": "application/json"}
                payload = {
                    "contents": [{"parts": [{"text": prompt}]}],
                    "generationConfig": {
                        "temperature": temperature,
                        "maxOutputTokens": max_tokens,
                    },
                }
                res = post_json(url, payload, headers)
                parts = res["candidates"][0]["content"]["parts"]
                text = "".join(p.get("text", "") for p in parts)
                if text and text.strip():
                    return text.strip()
                last_err = "empty response"
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "ignore")[:300]
            last_err = f"HTTP {e.code}: {body}"
            if e.code in (400, 401, 403, 404):
                raise RuntimeError(last_err)
            wait = (20 if e.code in (429, 503) else 5) * (2 ** attempt)
            print(f"    [retry {attempt+1}] {last_err} -> {wait}s gözlənilir...")
            time.sleep(wait)
            continue
        except Exception as e:
            last_err = f"{type(e).__name__}: {e}"
            wait = 5 * (2 ** attempt)
            print(f"    [retry {attempt+1}] {last_err} -> {wait}s gözlənilir...")
            time.sleep(wait)
            continue
    raise RuntimeError(f"Uğursuz ({max_retries+1} cəhd): {last_err}")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    load_dotenv(ROOT / ".env")
    load_dotenv(ROOT.parent / ".env")

    p = argparse.ArgumentParser()
    p.add_argument("--provider", choices=sorted(ENDPOINTS), required=True)
    p.add_argument("--model", required=True)
    p.add_argument("--sources", default=str(ROOT / "data/benchmark/benchmark_50_sources.jsonl"))
    p.add_argument("--prompt", default=str(ROOT / "src/prompts/v4.txt"))
    p.add_argument("--tag", default=None, help="runs/benchmark_<tag> (standart: model adı)")
    p.add_argument("--temperature", type=float, default=0.3)
    p.add_argument("--max-tokens", type=int, default=700)
    p.add_argument("--pause", type=float, default=1.0, help="sorğular arası pauza (san)")
    p.add_argument("--workers", type=int, default=1, help="paralel işçi sayı (standart: 1)")
    p.add_argument("--limit", type=int, default=None, help="yalnız ilk N tamamlanmamış mətn")
    args = p.parse_args()

    env_key = ENDPOINTS[args.provider][1]
    api_key = os.environ.get(env_key, "").strip()
    if not api_key:
        print(f"Xəta: {env_key} tapılmadı. Onu mühit dəyişəni kimi verin və ya .env faylına yazın.", file=sys.stderr)
        sys.exit(1)

    template = Path(args.prompt).read_text(encoding="utf-8")
    assert "{MƏTN}" in template and "{SƏVİYYƏ}" in template

    sources = [json.loads(l) for l in open(args.sources, encoding="utf-8") if l.strip()]
    tag = args.tag or args.model.replace("/", "_")
    run_dir = ROOT / "runs" / f"benchmark_{tag}"
    run_dir.mkdir(parents=True, exist_ok=True)
    out_path = run_dir / "outputs.jsonl"

    done_ids = set()
    if out_path.exists():
        for l in open(out_path, encoding="utf-8"):
            if l.strip():
                done_ids.add(json.loads(l)["id"])

    todo = [s for s in sources if s["id"] not in done_ids]
    if args.limit is not None:
        todo = todo[: args.limit]

    print(f"Provider: {args.provider} | Model: {args.model} | Prompt: v4 | Temp: {args.temperature} | Workers: {args.workers}")
    print(f"Cəmi: {len(sources)} | Hazır: {len(done_ids)} | İndi işlənəcək: {len(todo)}")

    lock = threading.Lock()
    state = {"written": 0, "done_count": 0}

    def process_item(item):
        simple = {}
        for lv in LEVELS:
            prompt_text = template.replace("{MƏTN}", item["text"]).replace("{SƏVİYYƏ}", LEVEL_NAMES[lv])
            try:
                raw_out = call_provider(
                    args.provider, args.model, api_key, prompt_text, args.temperature, args.max_tokens
                )
                simple[lv] = raw_out  # XAM çıxış dəyişdirilmədən saxlanır!
            except Exception as e:
                with lock:
                    print(f"  [ERR] {item['id']} [{lv}]: {e}", flush=True)
                return
            if args.pause > 0:
                time.sleep(args.pause)

        rec = {
            "id": item["id"],
            "source": item["source"],
            "domain": item["domain"],
            "src_level": "boyuk",
            "text": item["text"],
            "simple": simple,
            "model": args.model,
            "provider": args.provider,
            "prompt_version": "v4",
            "temperature": args.temperature,
            "raw_unmodified": True,
            "verified": False,
            "notes": "",
            "created_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        }
        with lock:
            with open(out_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            state["written"] += 1
            state["done_count"] += 1
            print(
                f"  [{state['done_count']}/{len(todo)}] {item['id']} ({item['domain']}) OK — "
                + " ".join(f"{lv}={len(simple[lv].split())}w" for lv in LEVELS),
                flush=True,
            )

    if args.workers <= 1:
        for item in todo:
            process_item(item)
    else:
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
            list(ex.map(process_item, todo))

    written = state["written"]

    params = {
        "provider": args.provider,
        "model": args.model,
        "prompt_version": "v4",
        "temperature": args.temperature,
        "max_tokens": args.max_tokens,
        "raw_unmodified": True,
        "texts_done": len(done_ids) + written,
        "texts_target": len(sources),
        "updated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
    }
    (run_dir / "params.json").write_text(json.dumps(params, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Bitdi: +{written} yeni bənd (cəmi {len(done_ids) + written}/{len(sources)}) -> {out_path}")


if __name__ == "__main__":
    main()
