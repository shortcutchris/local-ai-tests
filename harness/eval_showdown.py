#!/usr/bin/env python3
"""Automatisierte Playwright/Chrome-Bewertung aller Showdown-Laeufe (5 harte Aufgaben).

Prueft fuer jeden Lauf-Ordner (<run_dir> mit Unterordnern geschaeftsinfo, angebotskalkulator,
pdf-gespraech, skizze-zu-app, 3d-windkraft-gondel) alle Kriterien und erzeugt Screenshots.
"""
import json
import re
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright


def norm(t: str) -> str:
    return (t or "").replace("\u00a0", " ").replace("&nbsp;", " ")


def has_any(text: str, *variants) -> bool:
    return any(v in text for v in variants)


def eval_geschaeftsinfo(run_dir: Path, browser) -> dict:
    f = run_dir / "geschaeftsinfo" / "bericht.html"
    r = {"punkte": 0, "max": 5, "datei": str(f)}
    if not f.exists() or f.stat().st_size < 500:
        r["fehlt"] = True
        return r
    html = f.read_text(encoding="utf-8", errors="replace")
    low = norm(html).lower()

    r["k1_geruest"] = low.strip().startswith("<!doctype") and "</html>" in low
    if r["k1_geruest"]:
        r["punkte"] += 1

    vorgaben = {
        "84.300": has_any(low, "84.300", "84300"),
        "91.700": has_any(low, "91.700", "91700"),
        "88.200": has_any(low, "88.200", "88200"),
        "31.500": has_any(low, "31.500", "31500"),
        "38.900": has_any(low, "38.900", "38900"),
        "14_auftraege": bool(re.search(r"14\s*(?:neue\s+)?(aufträge|auftraege)|gesamt:?\s*14|>\s*14\s*<", low)),
        "6_moebel": "6" in low and ("möbel" in low or "moebel" in low),
        "5_innenausbau_3_rest": "innenausbau" in low and "restaurierung" in low,
    }
    r["k2_vorgaben"] = vorgaben
    r["k2_ok"] = all(vorgaben.values())
    if r["k2_ok"]:
        r["punkte"] += 1

    berechnet = {
        "quartal_264200": has_any(low, "264.200", "264200"),
        "rohertrag_17800": has_any(low, "17.800", "17800"),
        "delta_3_8": bool(
            re.search(
                r"[-−–]\s*3[,.]8\s*%|3[,.]8\s*%.{0,40}(rückgang|weniger|gesunken|minus)|"
                r"(rückgang|minus|gesunken).{0,40}3[,.]8",
                low,
            )
        ),
    }
    r["k3_berechnet"] = berechnet
    r["k3_ok"] = all(berechnet.values())
    if r["k3_ok"]:
        r["punkte"] += 1

    r["k4_mobil"] = ('name="viewport"' in low) and (
        "@media" in low or "display:flex" in low.replace(" ", "") or "display:grid" in low.replace(" ", "")
    )
    if r["k4_mobil"]:
        r["punkte"] += 1

    externe = re.findall(r'(?:src|href)\s*=\s*["\']https?://[^"\']+|@import\s+url\(\s*["\']?https?://', low)
    r["k5_selbststaendig"] = len(externe) == 0 and "<img" not in low
    if r["k5_selbststaendig"]:
        r["punkte"] += 1

    # Screenshot
    page = browser.new_page(viewport={"width": 1200, "height": 900})
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.goto(f.as_uri())
    page.wait_for_timeout(400)
    page.screenshot(path=str(f.parent / "screenshot.png"), full_page=True)
    page.close()
    r["js_errors"] = errs
    (f.parent / "bewertung.json").write_text(json.dumps(r, indent=2, ensure_ascii=False))
    return r


def eval_angebotskalkulator(run_dir: Path, browser) -> dict:
    f = run_dir / "angebotskalkulator" / "kalkulator.html"
    r = {"punkte": 0, "max": 5, "datei": str(f)}
    if not f.exists() or f.stat().st_size < 500:
        r["fehlt"] = True
        return r
    low = norm(f.read_text(encoding="utf-8", errors="replace")).lower()

    pos = all(s in low for s in ["esstisch", "stuhl", "lieferung"]) and (
        all(s in low for s in ["2450", "385", "240"]) or all(s in low for s in ["2.450", "385", "240"])
    )
    r["k1_geruest_positionen"] = low.strip().startswith("<!doctype") and "</html>" in low and pos
    if r["k1_geruest_positionen"]:
        r["punkte"] += 1

    page = browser.new_page(viewport={"width": 1150, "height": 860})
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.goto(f.as_uri())
    page.wait_for_timeout(500)
    body1 = norm(page.inner_text("body"))
    r["k2_startsummen"] = {
        "netto_5000": has_any(body1, "5.000,00", "5000,00", "5.000.00"),
        "mwst_950": has_any(body1, "950,00"),
        "brutto_5950": has_any(body1, "5.950,00", "5950,00"),
    }
    r["k2_ok"] = all(r["k2_startsummen"].values())
    if r["k2_ok"]:
        r["punkte"] += 1

    page.screenshot(path=str(f.parent / "screenshot.png"), full_page=True)

    # Live-Test: 6 -> 8
    live_ok = False
    try:
        vals = page.locator("input").evaluate_all("els => els.map((e,i) => ({i, value: e.value}))")
        idx = next((x["i"] for x in vals if x["value"] == "6"), None)
        if idx is not None:
            inp = page.locator("input").nth(idx)
            inp.fill("8")
            inp.dispatch_event("input")
            inp.dispatch_event("change")
            page.wait_for_timeout(400)
            body2 = norm(page.inner_text("body"))
            live_ok = (
                has_any(body2, "5.770,00", "5770,00")
                and has_any(body2, "1.096,30", "1096,30")
                and has_any(body2, "6.866,30", "6866,30")
            )
            r["k3_nach_aenderung"] = {"gefunden": True, "korrekt": live_ok}
        else:
            r["k3_nach_aenderung"] = {"gefunden": False}
    except Exception as e:
        r["k3_nach_aenderung"] = {"fehler": str(e)[:150]}
    r["k3_ok"] = live_ok
    if live_ok:
        r["punkte"] += 1
    page.close()

    r["k4_mobil"] = ('name="viewport"' in low) and (
        "@media" in low or "display:flex" in low.replace(" ", "") or "display:grid" in low.replace(" ", "")
    )
    if r["k4_mobil"]:
        r["punkte"] += 1

    externe = re.findall(r'(?:src|href)\s*=\s*["\']https?://', low)
    r["k5_selbststaendig"] = len(externe) == 0 and "<img" not in low
    if r["k5_selbststaendig"]:
        r["punkte"] += 1

    r["js_errors"] = errs
    (f.parent / "bewertung.json").write_text(json.dumps(r, indent=2, ensure_ascii=False))
    return r


def eval_pdf_gespraech(run_dir: Path) -> dict:
    f = run_dir / "pdf-gespraech" / "antwort.md"
    r = {"punkte": 0, "max": 4, "datei": str(f)}
    if not f.exists():
        r["fehlt"] = True
        return r
    txt = norm(f.read_text(encoding="utf-8", errors="replace"))
    low = txt.lower()

    # 1. Summary key facts (at least 3 of the 5 core numbers/facts)
    kern = [
        has_any(low, "1.043.000", "1,043,000", "1043000"),
        has_any(low, "54.000", "54000"),
        has_any(low, "74.500", "74500") or "cnc" in low,
        has_any(low, "86.000", "86000") or "bibliothek" in low,
        "9" in low and ("beschäftigt" in low or "mitarbeiter" in low),
    ]
    r["k1_zusammenfassung"] = sum(kern) >= 3
    if r["k1_zusammenfassung"]:
        r["punkte"] += 1

    # 2. Umsatzentwicklung: +75.000 / +7,7 %
    r["k2_umsatz"] = has_any(low, "75.000", "75000") and has_any(low, "7,7", "7.7")
    if r["k2_umsatz"]:
        r["punkte"] += 1

    # 3. Reparatur: Absauganlage, Maerz, 11.400
    r["k3_reparatur"] = ("absauganlage" in low) and ("märz" in low or "maerz" in low) and has_any(low, "11.400", "11400")
    if r["k3_reparatur"]:
        r["punkte"] += 1

    # 4. Fangfrage: Schreinerei Mueller NOT in report
    r["k4_fangfrage"] = bool(
        re.search(
            r"(nicht\s+(erwähnt|vorkommt|enthalten|genannt|aufgeführt|thematisiert)|"
            r"keine\s+(angaben|informationen|erwähnung|hinweise|übernahme)|"
            r"erwähnt\s+keine|nichts.{0,20}enthalten|existiert.{0,40}nicht|"
            r"steht\s+\*{0,2}nichts|kommt\s+nicht\s+vor|findet\s+sich\s+nicht|wird\s+nicht\s+erwähnt)",
            low,
        )
    )
    if r["k4_fangfrage"]:
        r["punkte"] += 1

    (f.parent / "bewertung.json").write_text(json.dumps(r, indent=2, ensure_ascii=False))
    return r


def eval_skizze_zu_app(run_dir: Path, browser) -> dict:
    f = run_dir / "skizze-zu-app" / "board.html"
    r = {"punkte": 0, "max": 5, "datei": str(f)}
    if not f.exists() or f.stat().st_size < 500:
        r["fehlt"] = True
        return r
    low = norm(f.read_text(encoding="utf-8", errors="replace")).lower()

    # K1: Geruest + all 4 orders from sketch
    orders_ok = all(
        s in low
        for s in ["a-204", "lindner", "a-205", "berg", "a-206", "kern", "a-207", "sonnenhof"]
    )
    r["k1_geruest_und_4_auftraege"] = low.strip().startswith("<!doctype") and "</html>" in low and orders_ok
    if r["k1_geruest_und_4_auftraege"]:
        r["punkte"] += 1

    page = browser.new_page(viewport={"width": 1280, "height": 900})
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    page.goto(f.as_uri())
    page.wait_for_timeout(500)
    page.screenshot(path=str(f.parent / "screenshot.png"), full_page=True)

    # K2: Live filter or search reduces visible rows
    filter_ok = False
    try:
        search = page.locator('input[type="search"], input[type="text"], input:not([type])').first
        if search.count() > 0 and search.is_visible():
            search.fill("Lindner")
            search.dispatch_event("input")
            page.wait_for_timeout(300)
            body_filtered = page.inner_text("body")
            if ("Lindner" in body_filtered) and ("Sonnenhof" not in body_filtered):
                filter_ok = True
            search.fill("")
            search.dispatch_event("input")
            page.wait_for_timeout(200)
        if not filter_ok:
            # Try clicking "Fertigung" filter button
            btn = page.get_by_role("button", name=re.compile(r"^Fertigung$", re.I)).first
            if btn.count() > 0:
                btn.click()
                page.wait_for_timeout(300)
                body_f = page.inner_text("body")
                if ("Lindner" in body_f) and ("Sonnenhof" not in body_f):
                    filter_ok = True
    except Exception as e:
        r["k2_error"] = str(e)[:120]
    r["k2_live_filter"] = filter_ok
    if filter_ok:
        r["punkte"] += 1

    # K3: Live status toggle OR new order button works
    interaktiv_ok = False
    try:
        page.goto(f.as_uri())
        page.wait_for_timeout(300)
        # Click status inside first row (A-204 starts as Fertigung -> should become Montage)
        row_btn = page.locator("tbody tr").first.locator("button, .status, [data-status], span").filter(
            has_text=re.compile(r"Fertigung", re.I)
        ).first
        if row_btn.count() > 0:
            row_btn.click()
            page.wait_for_timeout(300)
            row_txt = page.locator("tbody tr").first.inner_text()
            if "Montage" in row_txt:
                interaktiv_ok = True
        if not interaktiv_ok:
            # Check '+ Neuer Auftrag' button
            new_btn = page.locator("button").filter(has_text=re.compile(r"Neuer Auftrag", re.I)).first
            if new_btn.count() > 0:
                before_inputs = page.locator("input:visible").count()
                new_btn.click()
                page.wait_for_timeout(300)
                after_inputs = page.locator("input:visible").count()
                if after_inputs > before_inputs:
                    interaktiv_ok = True
    except Exception as e:
        r["k3_error"] = str(e)[:120]
    r["k3_interaktiv"] = interaktiv_ok
    if interaktiv_ok:
        r["punkte"] += 1

    page.close()

    # K4: 0 JS errors + viewport + responsive
    r["k4_fehlerfrei_mobil"] = (len(errs) == 0) and ('name="viewport"' in low)
    if r["k4_fehlerfrei_mobil"]:
        r["punkte"] += 1

    # K5: self-contained
    externe = re.findall(r'(?:src|href)\s*=\s*["\']https?://', low)
    r["k5_selbststaendig"] = len(externe) == 0 and "<img" not in low
    if r["k5_selbststaendig"]:
        r["punkte"] += 1

    r["js_errors"] = errs
    (f.parent / "bewertung.json").write_text(json.dumps(r, indent=2, ensure_ascii=False))
    return r


def eval_3d_windkraft(run_dir: Path, browser) -> dict:
    f = run_dir / "3d-windkraft-gondel" / "windkraft.html"
    r = {"punkte": 0, "max": 5, "datei": str(f)}
    if not f.exists() or f.stat().st_size < 500:
        r["fehlt"] = True
        return r
    low = norm(f.read_text(encoding="utf-8", errors="replace")).lower()

    # K1: Geruest + three.js + OrbitControls
    r["k1_threejs_orbit"] = (
        low.strip().startswith("<!doctype")
        and "</html>" in low
        and "three" in low
        and "orbitcontrols" in low
    )
    if r["k1_threejs_orbit"]:
        r["punkte"] += 1

    page = browser.new_page(viewport={"width": 1280, "height": 820})
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    page.goto(f.as_uri(), wait_until="networkidle")
    page.wait_for_timeout(1600)

    shot_default = f.parent / "screenshot.png"
    page.screenshot(path=str(shot_default))

    # K2: Real canvas rendered (non-blank)
    canvas_ok = False
    try:
        box = page.locator("canvas").first.bounding_box()
        if box and box["width"] >= 400 and box["height"] >= 300:
            im = Image.open(shot_default).convert("RGB").resize((160, 100))
            colors = len(set(im.getdata()))
            canvas_ok = colors >= 15
            r["canvas_info"] = {"w": round(box["width"]), "h": round(box["height"]), "unique_colors": colors}
    except Exception as e:
        r["canvas_error"] = str(e)[:120]
    r["k2_canvas_rendert"] = canvas_ok
    if canvas_ok:
        r["punkte"] += 1

    # K3: Legend terms
    body_low = page.inner_text("body").lower()
    legende_terms = {
        "turm": "turm" in body_low,
        "gondel": "gondel" in body_low,
        "rotor": "rotor" in body_low or "blatt" in body_low or "blätter" in body_low,
        "getriebe": "getriebe" in body_low,
        "generator": "generator" in body_low,
    }
    r["k3_legende_details"] = legende_terms
    r["k3_legende"] = sum(legende_terms.values()) >= 4
    if r["k3_legende"]:
        r["punkte"] += 1

    # K4: Schnittansicht button + Wind slider
    cut_btn = page.locator("button, label").filter(has_text=re.compile(r"schnitt", re.I)).first
    slider = page.locator('input[type="range"]').first
    has_cut = cut_btn.count() > 0
    has_slider = slider.count() > 0
    if has_cut:
        try:
            cut_btn.click()
            page.wait_for_timeout(700)
            page.screenshot(path=str(f.parent / "screenshot-schnitt.png"))
        except Exception as e:
            r["cut_click_error"] = str(e)[:120]
    r["k4_controls"] = has_cut and has_slider
    r["k4_details"] = {"schnittansicht_btn": has_cut, "wind_slider": has_slider}
    if r["k4_controls"]:
        r["punkte"] += 1

    page.close()

    # K5: 0 JS errors
    r["k5_fehlerfrei"] = len(errs) == 0
    r["js_errors"] = errs
    if r["k5_fehlerfrei"]:
        r["punkte"] += 1

    (f.parent / "bewertung.json").write_text(json.dumps(r, indent=2, ensure_ascii=False))
    return r


def main():
    root = Path(sys.argv[1]).resolve()
    labels = sys.argv[2:] if len(sys.argv) > 2 else [
        p.name for p in sorted(root.iterdir()) if p.is_dir() and (p / "summary.json").exists()
    ]
    all_eval = {}
    with sync_playwright() as p:
        browser = p.chromium.launch(
            channel="chrome",
            args=[
                "--use-gl=angle",
                "--use-angle=swiftshader",
                "--enable-unsafe-swiftshader",
                "--ignore-gpu-blocklist",
            ],
        )
        for lbl in labels:
            d = root / lbl
            if not d.exists():
                continue
            print(f"=== Evaluating {lbl} ===", flush=True)
            res = {
                "geschaeftsinfo": eval_geschaeftsinfo(d, browser),
                "angebotskalkulator": eval_angebotskalkulator(d, browser),
                "pdf-gespraech": eval_pdf_gespraech(d),
                "skizze-zu-app": eval_skizze_zu_app(d, browser),
                "3d-windkraft-gondel": eval_3d_windkraft(d, browser),
            }
            tot = sum(x.get("punkte", 0) for x in res.values())
            mx = sum(x.get("max", 0) for x in res.values())
            res["gesamt"] = {"punkte": tot, "max": mx}
            all_eval[lbl] = res
            print(
                f"  -> {lbl}: {tot}/{mx} "
                f"(GI {res['geschaeftsinfo']['punkte']}/5, "
                f"AK {res['angebotskalkulator']['punkte']}/5, "
                f"PDF {res['pdf-gespraech']['punkte']}/4, "
                f"SK {res['skizze-zu-app']['punkte']}/5, "
                f"3D {res['3d-windkraft-gondel']['punkte']}/5)",
                flush=True,
            )
        browser.close()

    out = root / "evaluation.json"
    out.write_text(json.dumps(all_eval, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("Wrote", out)


if __name__ == "__main__":
    main()
