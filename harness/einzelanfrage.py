#!/usr/bin/env python3
"""Einzelanfrage ohne Agent: Aufgaben-Prompt an einen OpenAI-kompatiblen Server schicken,
Antwort und Zeiten festhalten und das erste HTML-Dokument der Antwort als Datei ablegen.

Für Modelle, die nicht in LM Studio laufen (z. B. Ternary Bonsai 2 über den llama-server
des PrismML-Forks). Zum Vergleich läuft dieselbe Anfrage gegen LM Studio.

Usage: einzelanfrage.py <base_url> <model> <label> <aufgaben_ordner> <ergebnis_ordner> [dateiname]

Beispiel:
  einzelanfrage.py http://127.0.0.1:8080 bonsai2 bonsai2-mac aufgaben/angebotskalkulator ergebnisse/x kalkulator.html
"""
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

BASE, MODEL, LABEL = sys.argv[1].rstrip("/"), sys.argv[2], sys.argv[3]
AUFGABE = Path(sys.argv[4])
OUT = Path(sys.argv[5]) / f"einzel-{AUFGABE.name}-{LABEL}"
DATEI = sys.argv[6] if len(sys.argv) > 6 else None
OUT.mkdir(parents=True, exist_ok=True)

prompt = (AUFGABE / "prompt.txt").read_text().strip()
if DATEI:
    prompt += f"\n\nGib die komplette Datei {DATEI} als einen einzigen ```html-Codeblock aus."

body = {
    "model": MODEL,
    "messages": [{"role": "user", "content": prompt}],
    # Modellkarte Bonsai 2: großes Ausgabelimit, sonst bricht das Nachdenken ab
    "max_tokens": 16384,
    "temperature": 1.0,
    "top_p": 0.95,
    "top_k": 20,
    "min_p": 0.05,
    "reasoning_effort": "medium",
}
req = urllib.request.Request(f"{BASE}/v1/chat/completions", data=json.dumps(body).encode(),
                             headers={"Content-Type": "application/json"})
t0 = time.time()
with urllib.request.urlopen(req, timeout=7200) as r:
    resp = json.load(r)
dauer = time.time() - t0

msg = resp["choices"][0]["message"]
antwort = msg.get("content") or ""
denken = msg.get("reasoning_content") or ""
usage = resp.get("usage", {})
timings = resp.get("timings", {})

(OUT / "antwort.md").write_text(antwort)
if denken:
    (OUT / "denken.txt").write_text(denken)
if DATEI:
    m = re.search(r"```html\s*(.*?)```", antwort, re.S) or re.search(r"(<!DOCTYPE html.*?</html>)", antwort, re.S | re.I)
    if m:
        (OUT / DATEI).write_text(m.group(1).strip())

ergebnis = {
    "model": MODEL, "label": LABEL, "aufgabe": AUFGABE.name,
    "datum": time.strftime("%Y-%m-%d %H:%M"),
    "dauer_s": round(dauer, 1),
    "completion_tokens": usage.get("completion_tokens"),
    "prompt_tokens": usage.get("prompt_tokens"),
    "token_pro_s_gesamt": round(usage["completion_tokens"] / dauer, 1) if usage.get("completion_tokens") else None,
    "server_timings": timings,
    "finish_reason": resp["choices"][0].get("finish_reason"),
    "datei_extrahiert": bool(DATEI and (OUT / DATEI).exists()),
    "parameter": {k: v for k, v in body.items() if k != "messages"},
}
(OUT / "ergebnis.json").write_text(json.dumps(ergebnis, ensure_ascii=False, indent=2))
print(json.dumps(ergebnis, ensure_ascii=False, indent=2))
