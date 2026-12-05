#!/usr/bin/env python3
"""Reproduzierbarer 1:1-Showdown-Runner fuer local-ai-tests (Ollama 0.40.21).

Laeuft identisch auf:
- Hetzner GEX45 (RTX PRO 4000 Blackwell 24 GB VRAM + 62 GB RAM, CUDA)
- Mac Studio (Apple M1 Ultra 64 GB Unified Memory, MLX / Metal)

Aufruf:
  python3 run_showdown.py --machine gex45 --model qwen4:35b-a3b-q4_K_M --label gex45-qwen4 \
      --tasks-dir /path/to/aufgaben --out-dir /path/to/out
"""
import argparse
import base64
import json
import os
import platform
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path


def api_post(url: str, payload: dict, timeout: int = 900) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url, data=data, headers={"Content-Type": "application/json"}, method="POST"
    )
    t0 = time.monotonic()
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode("utf-8")
    dt = time.monotonic() - t0
    obj = json.loads(raw)
    obj["_wall_s"] = round(dt, 2)
    return obj


def api_get(url: str, timeout: int = 15) -> dict:
    with urllib.request.urlopen(url, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def get_ps(base_url: str) -> list:
    try:
        return api_get(f"{base_url}/api/ps").get("models", [])
    except Exception:
        return []


def unload_all(base_url: str):
    for m in get_ps(base_url):
        name = m.get("name") or m.get("model")
        if name:
            try:
                api_post(
                    f"{base_url}/api/generate",
                    {"model": name, "prompt": "", "keep_alive": 0},
                    timeout=30,
                )
            except Exception:
                pass
    time.sleep(2)


def extract_html(text: str) -> str:
    if not text:
        return ""
    m = re.search(r"```(?:html)?\s*(<!doctype html.*?</html>)\s*```", text, re.I | re.S)
    if m:
        return m.group(1).strip()
    m = re.search(r"(<!doctype html.*?</html>)", text, re.I | re.S)
    if m:
        return m.group(1).strip()
    m = re.search(r"```(?:html)?\s*(<html.*?</html>)\s*```", text, re.I | re.S)
    if m:
        return m.group(1).strip()
    m = re.search(r"(<html.*?</html>)", text, re.I | re.S)
    if m:
        return m.group(1).strip()
    return text.strip()


def b64_image(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode("ascii")


def stats_from_resp(r: dict) -> dict:
    pe_c = r.get("prompt_eval_count", 0) or 0
    pe_ns = r.get("prompt_eval_duration", 0) or 0
    ev_c = r.get("eval_count", 0) or 0
    ev_ns = r.get("eval_duration", 0) or 0
    load_ns = r.get("load_duration", 0) or 0
    tot_ns = r.get("total_duration", 0) or 0
    return {
        "wall_s": r.get("_wall_s", 0),
        "total_s": round(tot_ns / 1e9, 2),
        "load_s": round(load_ns / 1e9, 2),
        "prompt_tokens": pe_c,
        "prompt_tok_s": round(pe_c / (pe_ns / 1e9), 1) if pe_ns > 0 else 0,
        "eval_tokens": ev_c,
        "eval_tok_s": round(ev_c / (ev_ns / 1e9), 1) if ev_ns > 0 else 0,
        "done_reason": r.get("done_reason"),
    }


def make_filler_context(approx_words: int) -> str:
    para = (
        "Abschnitt {i}: Die fiktive Werkstatt Eiche & Sohn protokolliert Maschinenstunden, "
        "Holzfeuchte, Liefertermine, Zuschnittlisten und Qualitaetspruefungen fuer den "
        "laufenden Quartalsbetrieb im Bereich Moebelbau, Innenausbau und Restaurierung. "
        "Alle Werte dienen ausschliesslich der reproduzierbaren Kontextmessung.\n"
    )
    chunks = []
    words = 0
    i = 1
    while words < approx_words:
        s = para.format(i=i)
        chunks.append(s)
        words += len(s.split())
        i += 1
    return "".join(chunks)


def run_chat(
    base_url: str,
    model: str,
    prompt: str,
    images: list = None,
    num_ctx: int = 24576,
    num_predict: int = 16384,
    think=None,
    timeout: int = 900,
) -> dict:
    msg = {"role": "user", "content": prompt}
    if images:
        msg["images"] = images
    payload = {
        "model": model,
        "messages": [msg],
        "stream": False,
        "keep_alive": "15m",
        "options": {
            "temperature": 0,
            "num_ctx": num_ctx,
            "num_predict": num_predict,
        },
    }
    if think is not None:
        payload["think"] = think
    return api_post(f"{base_url}/api/chat", payload, timeout=timeout)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--machine", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--label", required=True)
    ap.add_argument("--tasks-dir", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--base-url", default="http://127.0.0.1:11434")
    ap.add_argument("--only", default="", help="Comma-separated subset of tasks")
    args = ap.parse_args()

    tasks_dir = Path(args.tasks_dir).resolve()
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    only = set(x.strip() for x in args.only.split(",") if x.strip())

    def want(name: str) -> bool:
        return (not only) or (name in only)

    ollama_ver = api_get(f"{args.base_url}/api/version").get("version", "?")
    summary_path = out_dir / "summary.json"
    if summary_path.exists():
        summary = json.loads(summary_path.read_text(encoding="utf-8"))
    else:
        summary = {
            "label": args.label,
            "machine": args.machine,
            "model": args.model,
            "ollama_version": ollama_ver,
            "platform": platform.platform(),
            "started_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "ps_loaded": None,
            "tasks": {},
        }

    def save_summary():
        summary["updated_at"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
        summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # 1. Cold start + 500-token throughput (think=false for pure decode speed, + warm check)
    if want("speed"):
        print(f"[{args.label}] Unloading models for clean cold-start measurement...", flush=True)
        unload_all(args.base_url)
        print(f"[{args.label}] Running cold-start + 500-token speed test (think=false)...", flush=True)
        speed_prompt = (
            "Schreibe einen sachlichen deutschen Fachueberblick ueber lokale Sprachmodelle "
            "im deutschen Mittelstand: Datenschutz, Latenz, Hardware, typische Einsatzfaelle "
            "und Grenzen. Genau fuenf kurze Absaetze, klare Sprache."
        )
        r_cold = run_chat(
            args.base_url, args.model, speed_prompt, num_ctx=8192, num_predict=550, think=False, timeout=300
        )
        ps_now = get_ps(args.base_url)
        summary["ps_loaded"] = [
            {
                "name": m.get("name"),
                "size_gb": round((m.get("size", 0) or 0) / 1e9, 2),
                "vram_gb": round((m.get("size_vram", 0) or 0) / 1e9, 2),
                "context_length": m.get("context_length"),
            }
            for m in ps_now
        ]
        # Warm run right after
        r_warm = run_chat(
            args.base_url, args.model, speed_prompt, num_ctx=8192, num_predict=550, think=False, timeout=300
        )
        summary["tasks"]["speed"] = {
            "cold": stats_from_resp(r_cold),
            "warm": stats_from_resp(r_warm),
        }
        print(
            f"[{args.label}] speed cold load={summary['tasks']['speed']['cold']['load_s']}s "
            f"warm={summary['tasks']['speed']['warm']['eval_tok_s']} tok/s ps={summary['ps_loaded']}",
            flush=True,
        )
        save_summary()

    # 2. Context-degradation sweep: 16k, 32k (measured with needle + tok/s)
    if want("context"):
        ctx_results = []
        for target_k, words, num_ctx in [(16, 8500, 20480), (32, 17500, 36864)]:
            print(f"[{args.label}] Running context sweep ~{target_k}k (num_ctx={num_ctx})...", flush=True)
            filler = make_filler_context(words)
            mid = len(filler) // 2
            needle = (
                "\nSONDERVERMERK PRUEFUNG: Der Wartungscode der Haupt-CNC lautet EICHE-7742 "
                "und das maximale Budget fuer das Quartal betraegt exakt 47.850 Euro.\n"
            )
            prompt = (
                filler[:mid]
                + needle
                + filler[mid:]
                + "\nBeantworte knapp auf Deutsch (maximal 2 Saetze): "
                "Wie lautet der Wartungscode der Haupt-CNC und wie hoch ist das Quartalsbudget im Sondervermerk?"
            )
            t0 = time.monotonic()
            try:
                r = run_chat(
                    args.base_url, args.model, prompt, num_ctx=num_ctx, num_predict=256, think=False, timeout=480
                )
                ans = (r.get("message", {}).get("content") or "").strip()
                st = stats_from_resp(r)
                ok = ("EICHE-7742" in ans) and ("47.850" in ans or "47850" in ans)
                ctx_results.append({"target_k": target_k, "num_ctx": num_ctx, "ok": ok, "answer": ans, **st})
                print(
                    f"[{args.label}] ctx {target_k}k: prompt={st['prompt_tokens']} tok "
                    f"read={st['prompt_tok_s']} tok/s write={st['eval_tok_s']} tok/s ok={ok}",
                    flush=True,
                )
            except Exception as e:
                ctx_results.append({"target_k": target_k, "num_ctx": num_ctx, "error": str(e), "wall_s": round(time.monotonic() - t0, 2)})
                print(f"[{args.label}] ctx {target_k}k ERROR: {e}", flush=True)
        summary["tasks"]["context"] = ctx_results
        save_summary()

    # 3. Task: geschaeftsinfo (fair think="medium" on both models)
    if want("geschaeftsinfo"):
        print(f"[{args.label}] Running geschaeftsinfo (think=medium)...", flush=True)
        try:
            prompt = (tasks_dir / "geschaeftsinfo" / "prompt.txt").read_text(encoding="utf-8").strip()
            prompt += "\n\nAntworte ausschliesslich mit dem vollstaendigen HTML-Code (beginnend mit <!DOCTYPE html>)."
            r = run_chat(args.base_url, args.model, prompt, num_ctx=16384, num_predict=12000, think="medium", timeout=600)
            msg = r.get("message", {})
            html_out = extract_html(msg.get("content", ""))
            d = out_dir / "geschaeftsinfo"
            d.mkdir(exist_ok=True)
            (d / "bericht.html").write_text(html_out, encoding="utf-8")
            (d / "raw-thinking.txt").write_text(msg.get("thinking", "") or "", encoding="utf-8")
            st = stats_from_resp(r)
            st["think"] = "medium"
            st["html_bytes"] = len(html_out.encode("utf-8"))
            st["thinking_chars"] = len(msg.get("thinking", "") or "")
            (d / "lauf-ergebnis.json").write_text(json.dumps({"aufgabe": "geschaeftsinfo", "label": args.label, **st}, indent=2, ensure_ascii=False))
            summary["tasks"]["geschaeftsinfo"] = st
            print(f"[{args.label}] geschaeftsinfo done: {st['wall_s']}s, {st['eval_tok_s']} tok/s, {st['html_bytes']} B", flush=True)
        except Exception as e:
            summary["tasks"]["geschaeftsinfo"] = {"error": str(e)}
            print(f"[{args.label}] geschaeftsinfo ERROR: {e}", flush=True)
        save_summary()

    # 4. Task: angebotskalkulator (fair think="medium" on both models)
    if want("angebotskalkulator"):
        print(f"[{args.label}] Running angebotskalkulator (think=medium)...", flush=True)
        try:
            prompt = (tasks_dir / "angebotskalkulator" / "prompt.txt").read_text(encoding="utf-8").strip()
            prompt += "\n\nAntworte ausschliesslich mit dem vollstaendigen HTML-Code (beginnend mit <!DOCTYPE html>)."
            r = run_chat(args.base_url, args.model, prompt, num_ctx=16384, num_predict=14000, think="medium", timeout=600)
            msg = r.get("message", {})
            html_out = extract_html(msg.get("content", ""))
            d = out_dir / "angebotskalkulator"
            d.mkdir(exist_ok=True)
            (d / "kalkulator.html").write_text(html_out, encoding="utf-8")
            (d / "raw-thinking.txt").write_text(msg.get("thinking", "") or "", encoding="utf-8")
            st = stats_from_resp(r)
            st["think"] = "medium"
            st["html_bytes"] = len(html_out.encode("utf-8"))
            st["thinking_chars"] = len(msg.get("thinking", "") or "")
            (d / "lauf-ergebnis.json").write_text(json.dumps({"aufgabe": "angebotskalkulator", "label": args.label, **st}, indent=2, ensure_ascii=False))
            summary["tasks"]["angebotskalkulator"] = st
            print(f"[{args.label}] angebotskalkulator done: {st['wall_s']}s, {st['eval_tok_s']} tok/s, {st['html_bytes']} B", flush=True)
        except Exception as e:
            summary["tasks"]["angebotskalkulator"] = {"error": str(e)}
            print(f"[{args.label}] angebotskalkulator ERROR: {e}", flush=True)
        save_summary()

    # 5. Task: pdf-gespraech (Vision! 3 PNG pages of geschaeftsbericht-2025.pdf)
    if want("pdf-gespraech"):
        print(f"[{args.label}] Running pdf-gespraech (Vision, 3 PNG pages, think=medium)...", flush=True)
        try:
            pdf_dir = tasks_dir / "pdf-gespraech"
            pages = sorted(pdf_dir.glob("geschaeftsbericht-2025-seite-*.png"))
            imgs = [b64_image(p) for p in pages]
            prompt = (pdf_dir / "prompt-vision.txt").read_text(encoding="utf-8").strip()
            r = run_chat(args.base_url, args.model, prompt, images=imgs, num_ctx=16384, num_predict=6000, think="medium", timeout=600)
            msg = r.get("message", {})
            ans = (msg.get("content") or "").strip()
            d = out_dir / "pdf-gespraech"
            d.mkdir(exist_ok=True)
            (d / "antwort.md").write_text(ans + "\n", encoding="utf-8")
            (d / "raw-thinking.txt").write_text(msg.get("thinking", "") or "", encoding="utf-8")
            st = stats_from_resp(r)
            st["think"] = "medium"
            st["answer_chars"] = len(ans)
            st["pages"] = len(imgs)
            (d / "lauf-ergebnis.json").write_text(json.dumps({"aufgabe": "pdf-gespraech", "label": args.label, **st}, indent=2, ensure_ascii=False))
            summary["tasks"]["pdf-gespraech"] = st
            print(f"[{args.label}] pdf-gespraech done: {st['wall_s']}s, {st['eval_tok_s']} tok/s, {st['answer_chars']} chars", flush=True)
        except Exception as e:
            summary["tasks"]["pdf-gespraech"] = {"error": str(e)}
            print(f"[{args.label}] pdf-gespraech ERROR: {e}", flush=True)
        save_summary()

    # 6. Task: skizze-zu-app (Vision! skizze-werkstatt.png -> interactive HTML app)
    if want("skizze-zu-app"):
        print(f"[{args.label}] Running skizze-zu-app (Vision wireframe -> web app, think=medium)...", flush=True)
        try:
            sk_dir = tasks_dir / "skizze-zu-app"
            img_b64 = b64_image(sk_dir / "skizze-werkstatt.png")
            prompt = (sk_dir / "prompt.txt").read_text(encoding="utf-8").strip()
            r = run_chat(args.base_url, args.model, prompt, images=[img_b64], num_ctx=24576, num_predict=16384, think="medium", timeout=700)
            msg = r.get("message", {})
            html_out = extract_html(msg.get("content", ""))
            d = out_dir / "skizze-zu-app"
            d.mkdir(exist_ok=True)
            (d / "board.html").write_text(html_out, encoding="utf-8")
            (d / "raw-thinking.txt").write_text(msg.get("thinking", "") or "", encoding="utf-8")
            st = stats_from_resp(r)
            st["think"] = "medium"
            st["html_bytes"] = len(html_out.encode("utf-8"))
            st["thinking_chars"] = len(msg.get("thinking", "") or "")
            (d / "lauf-ergebnis.json").write_text(json.dumps({"aufgabe": "skizze-zu-app", "label": args.label, **st}, indent=2, ensure_ascii=False))
            summary["tasks"]["skizze-zu-app"] = st
            print(f"[{args.label}] skizze-zu-app done: {st['wall_s']}s, {st['eval_tok_s']} tok/s, {st['html_bytes']} B", flush=True)
        except Exception as e:
            summary["tasks"]["skizze-zu-app"] = {"error": str(e)}
            print(f"[{args.label}] skizze-zu-app ERROR: {e}", flush=True)
        save_summary()

    # 7. Task: 3d-windkraft-gondel (Three.js interactive 3D wind turbine)
    if want("3d-windkraft-gondel"):
        print(f"[{args.label}] Running 3d-windkraft-gondel (Three.js 3D showcase, think=medium)...", flush=True)
        try:
            d3_dir = tasks_dir / "3d-windkraft-gondel"
            prompt = (d3_dir / "prompt.txt").read_text(encoding="utf-8").strip()
            r = run_chat(args.base_url, args.model, prompt, num_ctx=24576, num_predict=16384, think="medium", timeout=700)
            msg = r.get("message", {})
            html_out = extract_html(msg.get("content", ""))
            d = out_dir / "3d-windkraft-gondel"
            d.mkdir(exist_ok=True)
            (d / "windkraft.html").write_text(html_out, encoding="utf-8")
            (d / "raw-thinking.txt").write_text(msg.get("thinking", "") or "", encoding="utf-8")
            st = stats_from_resp(r)
            st["think"] = "medium"
            st["html_bytes"] = len(html_out.encode("utf-8"))
            st["thinking_chars"] = len(msg.get("thinking", "") or "")
            (d / "lauf-ergebnis.json").write_text(json.dumps({"aufgabe": "3d-windkraft-gondel", "label": args.label, **st}, indent=2, ensure_ascii=False))
            summary["tasks"]["3d-windkraft-gondel"] = st
            print(f"[{args.label}] 3d-windkraft-gondel done: {st['wall_s']}s, {st['eval_tok_s']} tok/s, {st['html_bytes']} B", flush=True)
        except Exception as e:
            summary["tasks"]["3d-windkraft-gondel"] = {"error": str(e)}
            print(f"[{args.label}] 3d-windkraft-gondel ERROR: {e}", flush=True)
        save_summary()

    print(f"[{args.label}] ALL DONE -> {summary_path}", flush=True)


if __name__ == "__main__":
    main()
