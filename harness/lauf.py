#!/usr/bin/env python3
"""Generischer Aufgaben-Lauf: liest den Prompt aus einem Aufgaben-Ordner und jagt ihn
durch die Standard-Kette (LM Studio + dsh headless).

Usage: lauf.py <model_id> <patch_cfg> <label> <aufgaben_ordner> [ergebnis_ordner] [--vision]

Ablauf: Modell frisch laden (Zeit messen) -> dsh-Lauf im Arbeitsordner -> Session-Log
auswerten -> Ergebnis-JSON schreiben. Die inhaltliche Bewertung macht danach der
fahrende AGENT: check.py als Werkzeug, Freitext gegen sollwerte.md gegenlesen, Urteil
als "gegenlese"-Feld in bewertung.json eintragen, report.py bauen.

--vision: fuer Vision-Modelle werden beiliegende PDFs vorab in PNG-Seiten gewandelt
(PyMuPDF) und statt prompt.txt wird prompt-vision.txt verwendet — Textmodelle bekommen
das PDF, Vision-Modelle die Bilder (Anlieferung je Modellfaehigkeit).
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

args = [a for a in sys.argv[1:] if a != "--vision"]
VISION = "--vision" in sys.argv
MODEL_ID, PATCH_CFG, LABEL = args[0], args[1], args[2]
AUFGABE_DIR = Path(args[3]).resolve()
OUT_DIR = Path(args[4]).resolve() if len(args) > 4 else AUFGABE_DIR.parent.parent / "ergebnisse" / "_arbeitslauf"
WORKDIR = OUT_DIR / f"run-{AUFGABE_DIR.name}-{LABEL}"
WORKDIR.mkdir(parents=True, exist_ok=True)

if VISION and (AUFGABE_DIR / "prompt-vision.txt").exists():
    prompt_file = AUFGABE_DIR / "prompt-vision.txt"
else:
    prompt_file = AUFGABE_DIR / "prompt.txt"
    if not prompt_file.exists():
        prompt_file = AUFGABE_DIR / "fragen.txt"
AUFGABE = prompt_file.read_text(encoding="utf-8").strip()

# Beiliegende Dokumente in den Arbeitsordner bringen — je nach Modellfaehigkeit.
# Kontaminationsschutz: Der Pruefling sieht NUR die Aufgabe und ihre Dokumente — Sollwerte,
# Checks und Bewertungen duerfen nie im Arbeitsverzeichnis landen.
GESPERRT = ("prompt.txt", "prompt-vision.txt", "fragen.txt")
def gesperrt(name):
    n = name.lower()
    return name in GESPERRT or n.startswith(("sollwert", "check", "bewertung", "status"))

for f in AUFGABE_DIR.iterdir():
    if f.suffix.lower() in (".pdf", ".png", ".csv", ".txt") and not gesperrt(f.name):
        if VISION and f.suffix.lower() == ".pdf":
            import fitz  # PyMuPDF: PDF -> eine PNG je Seite
            doc = fitz.open(str(f))
            for i, page in enumerate(doc, 1):
                pix = page.get_pixmap(dpi=150)
                pix.save(str(WORKDIR / f"{f.stem}-seite-{i}.png"))
            doc.close()
        else:
            (WORKDIR / f.name).write_bytes(f.read_bytes())

result = {"model": MODEL_ID, "label": LABEL, "aufgabe": AUFGABE_DIR.name,
          "datum": time.strftime("%Y-%m-%d %H:%M"), "workdir": str(WORKDIR)}

def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)

run(["lms", "unload", "--all"])
t0 = time.time()
p = run(["lms", "load", MODEL_ID, "--yes", "--context-length", "32768"], timeout=600)
result["ladezeit_s"] = round(time.time() - t0, 2)
result["load_ok"] = p.returncode == 0

marker = time.time()
t0 = time.time()
p = run(["npx", "@deepseek-ai/dsh@latest", "--profile", "headless", "--patch", PATCH_CFG, AUFGABE],
        cwd=WORKDIR, timeout=1800,
        env={**os.environ, "LMSTUDIO_API_KEY": "lokal"})
result["wallclock_s"] = round(time.time() - t0, 2)
result["dsh_exit"] = p.returncode
result["antwort"] = (p.stdout or "")[-2000:]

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
    (WORKDIR / "session.jsonl").write_text(raw)
    events = [json.loads(l) for l in raw.splitlines() if l.strip()]
    result["log_eintraege"] = len(events)
    ts = {}
    for e in events:
        if e.get("type") in ("turn/start", "turn/end"):
            ts[e["type"]] = e.get("time")
    if len(ts) == 2:
        result["turn_dauer_s"] = round((ts["turn/end"] - ts["turn/start"]) / 1000, 2)

out = WORKDIR / "lauf-ergebnis.json"
out.write_text(json.dumps(result, indent=1, ensure_ascii=False))
print(json.dumps(result, indent=1, ensure_ascii=False))
