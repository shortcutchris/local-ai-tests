#!/usr/bin/env python3
"""Vergleichsmessung: ein Modell durch die identische Kette jagen.

Usage: messen.py <model_id> <patch_cfg> <label>

Schritte (identisch zum Praxis-Durchlauf vom 19.08.):
1. lms unload --all
2. lms load <id> --yes --context-length 32768   -> Ladezeit (Wallclock)
3. POST /v1/chat/completions, fester Prompt, max_tokens 500, temperature 0
   -> Durchsatz = completion_tokens / Dauer
4. npx @deepseek-ai/dsh --profile headless --patch <cfg> "<Aufgabe>"
   -> Wallclock end-to-end; danach Session-Log suchen und turn/start->turn/end messen
Ergebnis als JSON nach ergebnis-<label>.json
"""
import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

MODEL_ID, PATCH_CFG, LABEL = sys.argv[1], sys.argv[2], sys.argv[3]
HERE = Path(__file__).parent
WORKDIR = HERE / f"run-{LABEL}"
WORKDIR.mkdir(exist_ok=True)

AUFGABE = "Lege eine Datei beweis.txt mit der Zeile 'lokal erzeugt' an und lies sie wieder ein."
PROMPT = ("Erklaere einem mittelstaendischen Geschaeftsfuehrer ausfuehrlich, "
          "wie ein Agent-Harness mit einem lokalen Sprachmodell zusammenarbeitet "
          "und welche Rolle Tools, Log und Sandbox dabei spielen.")

result = {"model": MODEL_ID, "label": LABEL, "datum": time.strftime("%Y-%m-%d %H:%M")}

def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)

# --- 1+2: unload, load mit Zeitmessung -------------------------------------
run(["lms", "unload", "--all"])
t0 = time.time()
p = run(["lms", "load", MODEL_ID, "--yes", "--context-length", "32768"], timeout=600)
result["ladezeit_s"] = round(time.time() - t0, 2)
result["load_ok"] = p.returncode == 0
if p.returncode != 0:
    result["load_err"] = (p.stderr or p.stdout)[-500:]
    print(json.dumps(result, indent=1)); sys.exit(1)

# --- 3: Durchsatz ------------------------------------------------------------
req = urllib.request.Request(
    "http://127.0.0.1:1234/v1/chat/completions",
    data=json.dumps({
        "model": MODEL_ID,
        "messages": [{"role": "user", "content": PROMPT}],
        "max_tokens": 500,
        "temperature": 0,
    }).encode(),
    headers={"Content-Type": "application/json"},
)
t0 = time.time()
with urllib.request.urlopen(req, timeout=600) as r:
    resp = json.load(r)
dauer = time.time() - t0
ct = resp.get("usage", {}).get("completion_tokens", 0)
result["gen_tokens"] = ct
result["gen_dauer_s"] = round(dauer, 2)
result["tokens_pro_s"] = round(ct / dauer, 1) if dauer else None

# --- 4: dsh-Lauf -------------------------------------------------------------
marker = time.time()
env_cmd = ["npx", "@deepseek-ai/dsh@latest", "--profile", "headless",
           "--patch", PATCH_CFG, AUFGABE]
t0 = time.time()
p = run(env_cmd, cwd=WORKDIR, timeout=600,
        env={**__import__("os").environ, "LMSTUDIO_API_KEY": "lokal"})
result["dsh_wallclock_s"] = round(time.time() - t0, 2)
result["dsh_exit"] = p.returncode
result["dsh_tail"] = (p.stdout or "")[-400:]
beweis = WORKDIR / "beweis.txt"
result["beweis_ok"] = beweis.exists() and "lokal erzeugt" in beweis.read_text()

# --- Session-Log suchen und auswerten ---------------------------------------
roots = [Path.home() / ".dsh" / "sessions"]
newest = None
for root in roots:
    if root.exists():
        for f in root.rglob("session.jsonl.zstd"):
            if f.stat().st_mtime >= marker - 1:
                if newest is None or f.stat().st_mtime > newest.stat().st_mtime:
                    newest = f
if newest:
    result["session_log"] = str(newest)
    raw = subprocess.run(["zstdcat", str(newest)], capture_output=True, text=True).stdout
    events = [json.loads(l) for l in raw.splitlines() if l.strip()]
    result["log_eintraege"] = len(events)
    ts = {}
    tool_calls = 0
    for e in events:
        t = e.get("type")
        if t in ("turn/start", "turn/end"):
            ts[t] = e.get("time")
        if t == "tool/call":
            tool_calls += 1
    result["tool_calls"] = tool_calls
    if "turn/start" in ts and "turn/end" in ts:
        result["turn_dauer_s"] = round((ts["turn/end"] - ts["turn/start"]) / 1000, 2)
    (HERE / f"session-{LABEL}.jsonl").write_text(raw)
else:
    result["session_log"] = None

out = HERE / f"ergebnis-{LABEL}.json"
out.write_text(json.dumps(result, indent=1, ensure_ascii=False))
print(json.dumps(result, indent=1, ensure_ascii=False))
