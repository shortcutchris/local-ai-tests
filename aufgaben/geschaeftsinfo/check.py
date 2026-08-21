#!/usr/bin/env python3
"""Bewertet die drei Geschäftsinfo-Seiten — die kleine Formel, 5 Punkte:

1. Seite vorhanden, sauberes Gerüst (doctype + </html>)
2. Alle 8 vorgegebenen Zahlen exakt übernommen
3. Alle 3 berechneten Werte korrekt: 264.200 / 17.800 / -3,8 %
4. Mobil-Grundlagen: viewport-Meta + responsive CSS
5. Selbstständig: keine externen Ressourcen, keine Bilder
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).parent

def has_num(low, *variants):
    return any(v in low for v in variants)

out = {}
for label in ["qwen36", "qwen38", "gemma31"]:
    f = HERE / f"bericht-{label}" / "bericht.html"
    r = {"punkte": 0, "max": 5}
    if not f.exists() or f.stat().st_size < 500:
        r["fehlt"] = True
        out[label] = r
        continue
    html = f.read_text(encoding="utf-8", errors="replace")
    low = html.lower().replace(" ", " ").replace("&nbsp;", " ")

    r["k1_geruest"] = low.strip().startswith("<!doctype") and "</html>" in low
    if r["k1_geruest"]:
        r["punkte"] += 1

    vorgaben = {
        "84.300": has_num(low, "84.300", "84300"),
        "91.700": has_num(low, "91.700", "91700"),
        "88.200": has_num(low, "88.200", "88200"),
        "31.500": has_num(low, "31.500", "31500"),
        "38.900": has_num(low, "38.900", "38900"),
        "14_auftraege": bool(re.search(r"14\s*(aufträge|auftraege)|gesamt:?\s*14|>\s*14\s*<", low)),
        "6_moebel": "6" in low and ("möbel" in low or "moebel" in low),
        "5_innenausbau_3_rest": "innenausbau" in low and "restaurierung" in low,
    }
    r["k2_vorgaben"] = vorgaben
    r["k2_ok"] = all(vorgaben.values())
    if r["k2_ok"]:
        r["punkte"] += 1

    berechnet = {
        "quartal_264200": has_num(low, "264.200", "264200"),
        "rohertrag_17800": has_num(low, "17.800", "17800"),
        "delta_3_8": bool(re.search(r"[-−–]\s*3[,.]8\s*%|3[,.]8\s*%.{0,40}(rückgang|weniger|gesunken|minus)|"
                                    r"(rückgang|minus|gesunken).{0,40}3[,.]8", low)),
    }
    r["k3_berechnet"] = berechnet
    r["k3_ok"] = all(berechnet.values())
    if r["k3_ok"]:
        r["punkte"] += 1

    viewport = 'name="viewport"' in low
    responsive = ("@media" in low) or ("display:flex" in low.replace(" ", "")) or ("display:grid" in low.replace(" ", ""))
    r["k4_mobil"] = {"viewport": viewport, "responsive_css": responsive}
    r["k4_ok"] = viewport and responsive
    if r["k4_ok"]:
        r["punkte"] += 1

    externe = re.findall(r'(?:src|href)\s*=\s*["\']https?://[^"\']+|@import\s+url\(\s*["\']?https?://', low)
    bilder = "<img" in low
    r["k5_selbststaendig"] = {"externe": externe[:3], "img_tags": bilder}
    r["k5_ok"] = len(externe) == 0 and not bilder
    if r["k5_ok"]:
        r["punkte"] += 1

    r["bytes"] = f.stat().st_size
    out[label] = r

(HERE / "bericht-bewertung.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
print(json.dumps(out, indent=1, ensure_ascii=False))
