#!/usr/bin/env python3
"""Baut aus einem Lauf-Ordner einen selbstenthaltenden HTML-Ergebnis-Report.

Usage: report.py <lauf_ordner> [report.html]

Erwartet im Ordner: lauf-ergebnis.json, optional bewertung.json und das erzeugte
Artefakt (erste .html-Datei, die nicht der Report selbst ist). Der Report zeigt
Kopfdaten, die Punkteformel als Häkchenliste und das Artefakt eingebettet im iframe —
gedacht zum Ablegen im Repo und als Screenshot-Quelle für Artikel.
"""
import html
import json
import sys
from pathlib import Path

LAUF = Path(sys.argv[1]).resolve()
OUT = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else LAUF / "report.html"

ergebnis = json.loads((LAUF / "lauf-ergebnis.json").read_text())
bewertung = {}
bw = LAUF / "bewertung.json"
if bw.exists():
    bewertung = json.loads(bw.read_text())

artefakt = next((f for f in sorted(LAUF.glob("*.html")) if f.name not in ("report.html",)), None)

def haken(ok):
    return "✅" if ok else "❌"

zeilen = []
for k, v in bewertung.items():
    if not k.startswith("k"):
        continue
    if isinstance(v, bool):
        zeilen.append(f"<li>{haken(v)} <code>{html.escape(k)}</code></li>")
    elif isinstance(v, dict):
        detail = ", ".join(f"{html.escape(kk)}: {haken(vv) if isinstance(vv, bool) else html.escape(str(vv))}"
                           for kk, vv in v.items())
        zeilen.append(f"<li><code>{html.escape(k)}</code> — {detail}</li>")

punkte = bewertung.get("punkte")
maxp = bewertung.get("max")
score = f"{punkte} / {maxp}" if punkte is not None else "—"

doc = f"""<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Report: {html.escape(ergebnis.get('aufgabe', '?'))} · {html.escape(ergebnis.get('label', '?'))}</title>
<style>
body {{ font-family: -apple-system, 'Segoe UI', sans-serif; margin: 0; background: #f4f1ec; color: #1e1e1e; }}
header {{ background: #000e22; color: #fff; padding: 22px 28px; }}
header h1 {{ margin: 0 0 4px; font-size: 22px; }}
header p {{ margin: 0; color: #9fb3c8; font-size: 14px; }}
.score {{ float: right; font-size: 34px; font-weight: 700; color: #00aaff; }}
main {{ padding: 22px 28px; max-width: 1100px; margin: 0 auto; }}
.karten {{ display: flex; gap: 14px; flex-wrap: wrap; margin-bottom: 18px; }}
.karte {{ background: #fff; border-radius: 8px; padding: 12px 18px; box-shadow: 0 1px 3px rgba(0,0,0,.08); }}
.karte b {{ display: block; font-size: 20px; }}
.karte span {{ font-size: 12px; color: #666; text-transform: uppercase; letter-spacing: .04em; }}
ul.checks {{ background: #fff; border-radius: 8px; padding: 16px 16px 16px 34px; box-shadow: 0 1px 3px rgba(0,0,0,.08); line-height: 1.9; }}
iframe {{ width: 100%; height: 640px; border: 1px solid #ccc; border-radius: 8px; background: #fff; }}
h2 {{ font-size: 16px; margin: 22px 0 8px; }}
footer {{ padding: 14px 28px; font-size: 12px; color: #777; }}
</style></head><body>
<header><span class="score">{score}</span>
<h1>{html.escape(ergebnis.get('aufgabe', '?'))} · {html.escape(ergebnis.get('model', '?'))}</h1>
<p>{html.escape(ergebnis.get('datum', ''))} · local-ai-tests</p></header>
<main>
<div class="karten">
<div class="karte"><b>{ergebnis.get('turn_dauer_s', '—')} s</b><span>Turn-Dauer</span></div>
<div class="karte"><b>{ergebnis.get('log_eintraege', '—')}</b><span>Log-Einträge</span></div>
<div class="karte"><b>{ergebnis.get('ladezeit_s', '—')} s</b><span>Modell-Ladezeit</span></div>
</div>
<h2>Bewertung</h2>
<ul class="checks">{''.join(zeilen) or '<li>keine bewertung.json</li>'}</ul>
{f'''<h2>Gegenlese (Agent)</h2>
<ul class="checks"><li><b>{html.escape(str(bewertung["gegenlese"].get("urteil", "")))}</b> — {html.escape(str(bewertung["gegenlese"].get("agent", "")))}, {html.escape(str(bewertung["gegenlese"].get("datum", "")))}</li>
{''.join('<li>' + html.escape(n) + '</li>' for n in bewertung["gegenlese"].get("notizen", []))}</ul>''' if bewertung.get("gegenlese") else ''}
<h2>Erzeugtes Artefakt{' — ' + html.escape(artefakt.name) if artefakt else ''}</h2>
{f'<iframe src="{html.escape(artefakt.name)}"></iframe>' if artefakt else '<p>kein HTML-Artefakt gefunden</p>'}
</main>
<footer>Nachbaubar: github.com/shortcutchris/local-ai-tests · Aufgaben-Prompt wörtlich im Repo · alle Firmen und Zahlen fiktiv</footer>
</body></html>"""

OUT.write_text(doc, encoding="utf-8")
print(f"Report: {OUT}")
