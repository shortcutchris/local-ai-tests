#!/usr/bin/env python3
"""Token-Budget Sweep (32k -> 64k) fuer Qwen3.8-27B im Visual Showdown v2 (Browser-OS + Neon-Breakout).
Prueft objektiv, ob Erhoehen von num_predict (32k / 64k) Qwen3.8 ins Ziel bringt,
wie lange es dauert, wie viele Tokens ins interne Planen gehen und welche Playwright-Wertung herauskommt.
"""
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
MODEL = "qwen3.8:27b"

TASKS = [
    ("browser-os", "os.html"),
    ("mini-game", "game.html"),
]

sys.path.insert(0, str(REPO / "harness"))
from eval_v2_visual import eval_browser_os, eval_mini_game  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402


def api_get(path):
    with urllib.request.urlopen(BASE_URL + path, timeout=15) as r:
        return json.loads(r.read().decode("utf-8"))


def api_post_json(path, payload, timeout=60):
    req = urllib.request.Request(
        BASE_URL + path,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def unload_all():
    for m in api_get("/api/ps").get("models", []):
        name = m.get("name") or m.get("model")
        if name:
            try:
                api_post_json("/api/generate", {"model": name, "prompt": "", "keep_alive": 0}, timeout=30)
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
    # Even if truncated before </html>, strip markdown fences so we see how far it got
    cleaned = re.sub(r"^```(?:html)?\s*", "", text.strip(), flags=re.I)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    return cleaned.strip()


def stream_chat(payload, tag):
    req = urllib.request.Request(
        BASE_URL + "/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    t0 = time.monotonic()
    first_think_t = None
    first_content_t = None
    think_chunks = []
    content_chunks = []
    think_tok = 0
    content_tok = 0
    last_obj = {}

    with urllib.request.urlopen(req, timeout=300) as r:
        for raw_line in r:
            line = raw_line.decode("utf-8", errors="replace").strip()
            if not line:
                continue
            obj = json.loads(line)
            msg = obj.get("message") or {}
            th = msg.get("thinking") or ""
            co = msg.get("content") or ""
            now = time.monotonic()
            if th:
                if first_think_t is None:
                    first_think_t = now
                think_chunks.append(th)
                think_tok += 1
            if co:
                if first_content_t is None:
                    first_content_t = now
                    print(
                        f"  [{tag}] >>> CODE OUTPUT STARTED at {now - t0:.1f}s "
                        f"(after {think_tok} think chunks / {sum(len(x) for x in think_chunks)} think chars)",
                        flush=True,
                    )
                content_chunks.append(co)
                content_tok += 1

            total_tok = think_tok + content_tok
            if total_tok > 0 and total_tok % 3000 == 0:
                el = now - t0
                print(
                    f"  [{tag}] progress: {total_tok} chunks ({think_tok} think, {content_tok} code) "
                    f"| {el:.1f}s (~{total_tok / max(el, 0.1):.1f} tok/s)",
                    flush=True,
                )

            if obj.get("done"):
                last_obj = obj
                break

    wall_s = round(time.monotonic() - t0, 2)
    thinking_full = "".join(think_chunks)
    content_full = "".join(content_chunks)
    think_wall_s = round((first_content_t - first_think_t), 2) if (first_think_t and first_content_t) else (
        round((time.monotonic() - first_think_t), 2) if first_think_t else 0.0
    )
    code_wall_s = round((time.monotonic() - first_content_t), 2) if first_content_t else 0.0

    last_obj["message"] = {"role": "assistant", "thinking": thinking_full, "content": content_full}
    last_obj["_wall_s"] = wall_s
    last_obj["_think_chunks"] = think_tok
    last_obj["_content_chunks"] = content_tok
    last_obj["_think_wall_s"] = think_wall_s
    last_obj["_code_wall_s"] = code_wall_s
    return last_obj


def run_budget_stage(label, num_predict, num_ctx, task_list):
    print(f"\n============================================================", flush=True)
    print(f"STAGE: {label} | model={MODEL} | num_predict={num_predict} | num_ctx={num_ctx}", flush=True)
    print(f"============================================================", flush=True)
    unload_all()
    out_dir = OUT_ROOT / label
    out_dir.mkdir(parents=True, exist_ok=True)
    ver = api_get("/api/version").get("version", "?")
    summary = {
        "label": label,
        "machine": "mac-studio",
        "model": MODEL,
        "ollama_version": ver,
        "platform": platform.platform(),
        "think": "medium",
        "num_predict": num_predict,
        "num_ctx": num_ctx,
        "started_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "tasks": {},
    }

    for task_id, out_file in task_list:
        prompt = (REPO / "aufgaben" / task_id / "prompt.txt").read_text(encoding="utf-8").strip()
        t_dir = out_dir / task_id
        t_dir.mkdir(parents=True, exist_ok=True)
        print(f"  [{label}] Starting task {task_id} (budget={num_predict}) ...", flush=True)
        resp = stream_chat(
            {
                "model": MODEL,
                "messages": [{"role": "user", "content": prompt}],
                "stream": True,
                "think": "medium",
                "options": {
                    "temperature": 0,
                    "num_ctx": num_ctx,
                    "num_predict": num_predict,
                },
            },
            tag=f"{label}/{task_id}",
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
            "think_wall_s": resp["_think_wall_s"],
            "code_wall_s": resp["_code_wall_s"],
            "think_tokens_est": resp["_think_chunks"],
            "code_tokens_est": resp["_content_chunks"],
            "prompt_tokens": pe_c,
            "prompt_tok_s": ptps,
            "eval_tokens": eval_c,
            "eval_tok_s": tps,
            "done_reason": resp.get("done_reason"),
            "html_bytes": len(html_code.encode("utf-8")),
            "has_closing_html": "</html>" in html_code.lower(),
            "thinking_chars": len(thinking),
            "content_chars": len(content),
            "file": out_file,
        }
        summary["tasks"][task_id] = stats
        print(
            f"  -> DONE {label}/{task_id}: wall={stats['wall_s']}s | eval={tps} tok/s | "
            f"tokens={eval_c} (think~{stats['think_tokens_est']}, code~{stats['code_tokens_est']}) | "
            f"bytes={stats['html_bytes']} | closing={stats['has_closing_html']} | done={stats['done_reason']}",
            flush=True,
        )

    ps = api_get("/api/ps").get("models", [])
    summary["ps_loaded"] = [
        {
            "name": m.get("name"),
            "size_gb": round((m.get("size") or 0) / 1e9, 2),
            "vram_gb": round((m.get("size_vram") or 0) / 1e9, 2),
        }
        for m in ps
    ]
    (out_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    # Playwright Evaluation immediately!
    ev = {}
    with sync_playwright() as p:
        browser = p.chromium.launch(
            channel="chrome",
            args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"],
        )
        for task_id, _ in task_list:
            if task_id == "browser-os":
                ev[task_id] = eval_browser_os(out_dir, browser)
            elif task_id == "mini-game":
                ev[task_id] = eval_mini_game(out_dir, browser)
        browser.close()
    (out_dir / "eval.json").write_text(json.dumps(ev, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"  -> PLAYWRIGHT EVAL ({label}): {json.dumps({k: v.get('punkte') for k, v in ev.items()})}", flush=True)
    return summary, ev


def main():
    s32, e32 = run_budget_stage("mac-qwen38-32k", num_predict=32768, num_ctx=40960, task_list=TASKS)

    # Check which tasks STILL failed due to token budget at 32k -> escalate to 64k!
    need_64k = []
    for task_id, out_file in TASKS:
        st = s32["tasks"].get(task_id, {})
        if st.get("done_reason") == "length" or not st.get("has_closing_html"):
            need_64k.append((task_id, out_file))

    if need_64k:
        print(f"\n>>> Tasks needing 64k escalation: {[t[0] for t in need_64k]}", flush=True)
        run_budget_stage("mac-qwen38-64k", num_predict=65536, num_ctx=73728, task_list=need_64k)
    else:
        print("\n>>> ALL tasks completed cleanly within 32k budget! No 64k escalation needed.", flush=True)

    print("\n=== BUDGET SWEEP COMPLETE ===", flush=True)


if __name__ == "__main__":
    main()
