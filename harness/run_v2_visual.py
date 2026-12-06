#!/usr/bin/env python3
"""1:1 Visual Showdown v2 Runner (Browser-OS + Neon-Breakout) fuer local-ai-tests (Ollama)."""
import json
import platform
import re
import sys
import time
import urllib.request
from pathlib import Path

BASE_URL = "http://127.0.0.1:11434"
REPO = Path("/Volumes/data/repos/ch/local-ai-tests")
OUT_ROOT = REPO / "ergebnisse" / "2026-12-06-v2-visual-showdown"

MODELS = [
    ("mac-qwen4", "qwen4:35b-a3b-nvfp4"),
    ("mac-qwen38", "qwen3.8:27b"),
]

TASKS = [
    ("browser-os", "os.html"),
    ("mini-game", "game.html"),
]


def api_post(path, payload, timeout=1200):
    req = urllib.request.Request(
        BASE_URL + path,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    t0 = time.monotonic()
    with urllib.request.urlopen(req, timeout=timeout) as r:
        obj = json.loads(r.read().decode("utf-8"))
    obj["_wall_s"] = round(time.monotonic() - t0, 2)
    return obj


def api_get(path):
    with urllib.request.urlopen(BASE_URL + path, timeout=15) as r:
        return json.loads(r.read().decode("utf-8"))


def unload_all():
    for m in api_get("/api/ps").get("models", []):
        name = m.get("name") or m.get("model")
        if name:
            try:
                api_post("/api/generate", {"model": name, "prompt": "", "keep_alive": 0}, timeout=30)
            except Exception:
                pass
    time.sleep(2)


def extract_html(text):
    if not text:
        return ""
    for pat in [
        r"```(?:html)?\s*(<!doctype html.*?</html>)\s*```",
        r"(<!doctype html.*?</html>)",
        r"```(?:html)?\s*(<html.*?</html>)\s*```",
        r"(<html.*?</html>)",
    ]:
        m = re.search(pat, text, re.I | re.S)
        if m:
            return m.group(1).strip()
    return text.strip()


def run_model(label, model):
    print(f"\n=== Running v2 Visual Showdown: {label} ({model}) ===", flush=True)
    unload_all()
    out_dir = OUT_ROOT / label
    out_dir.mkdir(parents=True, exist_ok=True)
    ver = api_get("/api/version").get("version", "?")
    summary = {
        "label": label,
        "machine": "mac-studio",
        "model": model,
        "ollama_version": ver,
        "platform": platform.platform(),
        "started_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "tasks": {},
    }

    for task_id, out_file in TASKS:
        prompt = (REPO / "aufgaben" / task_id / "prompt.txt").read_text(encoding="utf-8").strip()
        t_dir = out_dir / task_id
        t_dir.mkdir(parents=True, exist_ok=True)
        print(f"  [{label}] Task {task_id} ...", flush=True)
        resp = api_post(
            "/api/chat",
            {
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "stream": False,
                "think": "medium",
                "options": {
                    "temperature": 0,
                    "num_ctx": 24576,
                    "num_predict": 16384,
                },
            },
            timeout=1200,
        )
        msg = resp.get("message") or {}
        content = msg.get("content", "")
        thinking = msg.get("thinking", "")
        html_code = extract_html(content)
        (t_dir / "raw.json").write_text(json.dumps(resp, ensure_ascii=False, indent=2), encoding="utf-8")
        (t_dir / out_file).write_text(html_code, encoding="utf-8")

        eval_c = resp.get("eval_count", 0) or 0
        eval_ns = resp.get("eval_duration", 0) or 0
        pe_c = resp.get("prompt_eval_count", 0) or 0
        pe_ns = resp.get("prompt_eval_duration", 0) or 0
        tps = round(eval_c / (eval_ns / 1e9), 1) if eval_ns else 0.0
        ptps = round(pe_c / (pe_ns / 1e9), 1) if pe_ns else 0.0
        load_s = round((resp.get("load_duration", 0) or 0) / 1e9, 2)

        stats = {
            "wall_s": resp["_wall_s"],
            "load_s": load_s,
            "prompt_tokens": pe_c,
            "prompt_tok_s": ptps,
            "eval_tokens": eval_c,
            "eval_tok_s": tps,
            "done_reason": resp.get("done_reason"),
            "html_bytes": len(html_code.encode("utf-8")),
            "thinking_chars": len(thinking),
            "file": out_file,
        }
        summary["tasks"][task_id] = stats
        print(
            f"  -> {label}/{task_id}: wall={stats['wall_s']}s | eval={tps} tok/s | "
            f"tokens={eval_c} | bytes={stats['html_bytes']} | done={stats['done_reason']}",
            flush=True,
        )

    ps = api_get("/api/ps").get("models", [])
    summary["ps_loaded"] = [
        {
            "name": m.get("name"),
            "size_gb": round((m.get("size", 0) or 0) / (1024**3), 2),
            "vram_gb": round((m.get("size_vram", 0) or 0) / (1024**3), 2),
        }
        for m in ps
    ]
    (out_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return summary


def main():
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    for label, model in MODELS:
        run_model(label, model)
    print("\n=== V2 VISUAL SHOWDOWN RUN COMPLETE ===", flush=True)


if __name__ == "__main__":
    main()
