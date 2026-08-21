#!/usr/bin/env python3
"""Mittelstands-Benchmark 2: Monats-Geschäftsinfo als HTML, ohne Bilder, aus festen Zahlen.

Usage: bench-bericht.py <model_id> <patch_cfg> <label>

Prüfbar, weil die Rechenwerte feststehen:
  Quartalsumsatz 84.300+91.700+88.200 = 264.200 Euro
  Rohertrag August 88.200-31.500-38.900 = 17.800 Euro
  Delta August vs. Juli (88.200-91.700)/91.700 = -3,8 Prozent
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

MODEL_ID, PATCH_CFG, LABEL = sys.argv[1], sys.argv[2], sys.argv[3]
HERE = Path(__file__).parent
WORKDIR = HERE / f"bericht-{LABEL}"
WORKDIR.mkdir(exist_ok=True)

AUFGABE = (
    "Erstelle eine Datei bericht.html: eine einseitige Monats-Geschäftsinfo für August 2026 der "
    "fiktiven Schreinerei 'Werkstatt Eiche & Sohn'. Nur HTML mit eingebettetem CSS, ohne externe "
    "Ressourcen und ohne Bilder, responsiv, deutsche Texte. Verwende exakt diese Zahlen: "
    "Umsatz Juni 84.300 Euro, Umsatz Juli 91.700 Euro, Umsatz August 88.200 Euro; "
    "Materialkosten August 31.500 Euro; Personalkosten August 38.900 Euro; "
    "Auftragseingang August 14 Aufträge, davon 6 Möbel nach Maß, 5 Innenausbau, 3 Restaurierung. "
    "Berechne und zeige zusätzlich: den Quartalsumsatz (Juni bis August), den Rohertrag August "
    "(Umsatz minus Material- und Personalkosten) und die Umsatzveränderung August gegenüber Juli "
    "in Prozent mit einer Nachkommastelle. Gliederung: Kopfzeile mit Titel und Monat, drei "
    "Kennzahlen-Kacheln, eine kleine Monatstabelle, zwei kurze Absätze Einordnung, Fußzeile."
)

result = {"model": MODEL_ID, "label": LABEL, "datum": time.strftime("%Y-%m-%d %H:%M")}

def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)

run(["lms", "unload", "--all"])
p = run(["lms", "load", MODEL_ID, "--yes", "--context-length", "32768"], timeout=600)
result["load_ok"] = p.returncode == 0

marker = time.time()
t0 = time.time()
p = run(["npx", "@deepseek-ai/dsh@latest", "--profile", "headless", "--patch", PATCH_CFG, AUFGABE],
        cwd=WORKDIR, timeout=1800,
        env={**os.environ, "LMSTUDIO_API_KEY": "lokal"})
result["wallclock_s"] = round(time.time() - t0, 2)
result["dsh_exit"] = p.returncode

html = WORKDIR / "bericht.html"
result["html_ok"] = html.exists()
result["html_bytes"] = html.stat().st_size if html.exists() else 0

roots = [Path.home() / ".dsh" / "sessions"]
newest = None
for root in roots:
    if root.exists():
        for f in root.rglob("session.jsonl.zstd"):
            if f.stat().st_mtime >= marker - 1:
                if newest is None or f.stat().st_mtime > newest.stat().st_mtime:
                    newest = f
if newest:
    raw = subprocess.run(["zstdcat", str(newest)], capture_output=True, text=True).stdout
    events = [json.loads(l) for l in raw.splitlines() if l.strip()]
    result["log_eintraege"] = len(events)
    ts = {}
    for e in events:
        if e.get("type") in ("turn/start", "turn/end"):
            ts[e["type"]] = e.get("time")
    if "turn/start" in ts and "turn/end" in ts:
        result["turn_dauer_s"] = round((ts["turn/end"] - ts["turn/start"]) / 1000, 2)

(HERE / f"bericht-ergebnis-{LABEL}.json").write_text(json.dumps(result, indent=1, ensure_ascii=False))
print(json.dumps(result, ensure_ascii=False))
