#!/usr/bin/env python3
"""Bewertet einen Angebotskalkulator-Lauf — 5 Punkte, mit Live-Funktionsprüfung.

Usage: check.py <pfad-zu-kalkulator.html> [screenshot.png]

1. Gerüst + alle drei Positionen im HTML
2. Startsummen korrekt gerendert: 5.000,00 / 950,00 / 5.950,00 (Playwright)
3. Live-Neuberechnung: Stühle-Menge 6 -> 8 ergibt 5.770,00 / 1.096,30 / 6.866,30
4. Mobil-Grundlagen: viewport-Meta + responsives CSS
5. Selbstständig: keine externen Ressourcen, keine Bilder
"""
import json
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HTML = Path(sys.argv[1]).resolve()
SHOT = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else None

low = HTML.read_text(encoding="utf-8", errors="replace").lower()
r = {"datei": str(HTML), "punkte": 0, "max": 5}

pos = all(s in low for s in ["esstisch", "stuhl", "lieferung"]) and all(
    s in low for s in ["2450", "385", "240"]) or all(
    s in low for s in ["2.450", "385", "240"])
r["k1_geruest_positionen"] = low.strip().startswith("<!doctype") and "</html>" in low and pos
if r["k1_geruest_positionen"]:
    r["punkte"] += 1

def norm(t):
    return t.replace(" ", " ")

def hat(text, *varianten):
    return any(v in text for v in varianten)

with sync_playwright() as p:
    b = p.chromium.launch()
    page = b.new_page(viewport={"width": 1100, "height": 900})
    page.goto(HTML.as_uri())
    page.wait_for_timeout(600)
    body1 = norm(page.inner_text("body"))
    r["k2_startsummen"] = {
        "netto_5000": hat(body1, "5.000,00", "5000,00", "5.000.00"),
        "mwst_950": hat(body1, "950,00"),
        "brutto_5950": hat(body1, "5.950,00", "5950,00"),
    }
    r["k2_ok"] = all(r["k2_startsummen"].values())
    if r["k2_ok"]:
        r["punkte"] += 1

    # Live-Test: das Mengenfeld mit Wert 6 suchen und auf 8 setzen
    live_ok = False
    try:
        feld = page.locator("input").filter(has_not_text="x").evaluate_all(
            "els => els.map((e,i) => ({i, value: e.value}))")
        idx = next((f["i"] for f in feld if f["value"] == "6"), None)
        if idx is not None:
            page.locator("input").nth(idx).fill("8")
            page.locator("input").nth(idx).dispatch_event("input")
            page.wait_for_timeout(400)
            body2 = norm(page.inner_text("body"))
            live_ok = (hat(body2, "5.770,00", "5770,00") and
                       hat(body2, "1.096,30", "1096,30") and
                       hat(body2, "6.866,30", "6866,30"))
            r["k3_nach_aenderung"] = {"gefunden": True, "korrekt": live_ok}
        else:
            r["k3_nach_aenderung"] = {"gefunden": False}
    except Exception as e:
        r["k3_nach_aenderung"] = {"fehler": str(e)[:150]}
    r["k3_ok"] = live_ok
    if live_ok:
        r["punkte"] += 1

    if SHOT:
        page.goto(HTML.as_uri())
        page.wait_for_timeout(500)
        page.screenshot(path=str(SHOT), full_page=True)
    b.close()

viewport = 'name="viewport"' in low
responsive = ("@media" in low) or ("display:flex" in low.replace(" ", "")) or ("display:grid" in low.replace(" ", ""))
r["k4_mobil"] = viewport and responsive
if r["k4_mobil"]:
    r["punkte"] += 1

externe = re.findall(r'(?:src|href)\s*=\s*["\']https?://', low)
r["k5_selbststaendig"] = len(externe) == 0 and "<img" not in low
if r["k5_selbststaendig"]:
    r["punkte"] += 1

out = HTML.parent / "bewertung.json"
out.write_text(json.dumps(r, indent=1, ensure_ascii=False))
print(json.dumps(r, indent=1, ensure_ascii=False))
