#!/usr/bin/env python3
"""Playwright/Chrome-Bewertung fuer Visual Showdown v2 (Browser-OS + Neon-Breakout)."""
import json
import sys
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

REPO = Path("/Volumes/data/repos/ch/local-ai-tests")
OUT_ROOT = REPO / "ergebnisse" / "2026-12-06-v2-visual-showdown"


def eval_browser_os(run_dir: Path, browser) -> dict:
    f = run_dir / "browser-os" / "os.html"
    r = {"punkte": 0, "max": 5, "datei": str(f), "js_errors": []}
    if not f.exists() or f.stat().st_size < 1000:
        r["fehlt"] = True
        return r
    html = f.read_text(encoding="utf-8", errors="replace")
    low = html.lower()

    # K1: standalone HTML + dark glass UI + 5 apps mentioned
    k1 = low.strip().startswith("<!doctype") and "</html>" in low and all(
        w in low for w in ["terminal", "rechner", "notizen", "snake"]
    )
    r["k1_geruest_und_apps"] = k1
    if k1:
        r["punkte"] += 1

    ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    page = ctx.new_page()
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)

    page.goto(f.as_uri(), wait_until="domcontentloaded")
    page.wait_for_timeout(1200)
    shot1 = f.parent / "screenshot.png"
    page.screenshot(path=str(shot1))

    # K2: zero JS errors
    r["js_errors"] = errs[:]
    r["k2_fehlerfrei"] = len(errs) == 0
    if r["k2_fehlerfrei"]:
        r["punkte"] += 1

    # K3: visual richness (> 40 colors, dark theme)
    im = Image.open(shot1).convert("RGB").resize((360, 225))
    colors = len(im.getcolors(maxcolors=100000) or [])
    r["unique_colors"] = colors
    r["k3_visuell_reich"] = colors >= 40
    if r["k3_visuell_reich"]:
        r["punkte"] += 1

    # K4: Terminal interactive (find text input, run neofetch or help)
    term_ok = False
    try:
        inp = page.locator("input[type='text'], input:not([type])").first
        if inp.count() > 0 and inp.is_visible():
            before_txt = page.locator("body").inner_text()
            inp.click()
            inp.fill("neofetch")
            inp.press("Enter")
            page.wait_for_timeout(450)
            after_txt = page.locator("body").inner_text()
            term_ok = len(after_txt) > len(before_txt) + 10
    except Exception as e:
        r["term_err"] = str(e)
    r["k4_terminal_interaktiv"] = term_ok
    if term_ok:
        r["punkte"] += 1

    # K5: Clickable dock / app switch (open Snake or Notes or Settings) & capture action shot
    dock_ok = False
    try:
        for name in ["Snake", "Notizen", "Einstellungen"]:
            loc = page.locator("button, [role='button'], .dock-item, .app-icon, div", has_text=name).last
            if loc.count() > 0:
                try:
                    loc.click(timeout=1500)
                    page.wait_for_timeout(450)
                    dock_ok = True
                    break
                except Exception:
                    pass
    except Exception as e:
        r["dock_err"] = str(e)
    page.screenshot(path=str(f.parent / "screenshot-action.png"))
    r["k5_dock_und_apps"] = dock_ok and len(errs) == 0
    if r["k5_dock_und_apps"]:
        r["punkte"] += 1

    ctx.close()
    return r


def eval_mini_game(run_dir: Path, browser) -> dict:
    f = run_dir / "mini-game" / "game.html"
    r = {"punkte": 0, "max": 5, "datei": str(f), "js_errors": []}
    if not f.exists() or f.stat().st_size < 1000:
        r["fehlt"] = True
        return r
    html = f.read_text(encoding="utf-8", errors="replace")
    low = html.lower()

    k1 = low.strip().startswith("<!doctype") and "</html>" in low and "<canvas" in low
    r["k1_geruest_canvas"] = k1
    if k1:
        r["punkte"] += 1

    ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    page = ctx.new_page()
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)

    page.goto(f.as_uri(), wait_until="domcontentloaded")
    page.wait_for_timeout(900)
    shot0 = f.parent / "screenshot-start.png"
    page.screenshot(path=str(shot0))

    # Try clicking Demo-Bot or Start button
    bot_clicked = False
    for kw in ["Demo-Bot", "Demo", "Auto", "Start", "Spielen"]:
        btn = page.locator("button", has_text=kw).first
        if btn.count() > 0 and btn.is_visible():
            try:
                btn.click(timeout=1500)
                bot_clicked = True
                page.wait_for_timeout(300)
            except Exception:
                pass
    # Also try pressing Space in case start needs spacebar
    page.keyboard.press("Space")
    page.wait_for_timeout(1600)
    shot1 = f.parent / "screenshot.png"
    page.screenshot(path=str(shot1))
    page.wait_for_timeout(900)
    shot2 = f.parent / "screenshot-action.png"
    page.screenshot(path=str(shot2))

    # Check canvas visual richness + live animation difference
    im1 = Image.open(shot1).convert("RGB").resize((360, 225))
    im2 = Image.open(shot2).convert("RGB").resize((360, 225))
    colors = len(im1.getcolors(maxcolors=100000) or [])
    p1 = list(im1.getdata())
    p2 = list(im2.getdata())
    diff_px = sum(1 for a, b in zip(p1, p2) if abs(a[0]-b[0]) + abs(a[1]-b[1]) + abs(a[2]-b[2]) > 18)

    r["js_errors"] = errs[:]
    r["k2_fehlerfrei"] = len(errs) == 0
    if r["k2_fehlerfrei"]:
        r["punkte"] += 1

    r["unique_colors"] = colors
    r["k3_neon_optik"] = colors >= 25
    if r["k3_neon_optik"]:
        r["punkte"] += 1

    r["anim_diff_px"] = diff_px
    r["k4_animation_laeuft"] = diff_px >= 15
    if r["k4_animation_laeuft"]:
        r["punkte"] += 1

    body_txt = page.locator("body").inner_text().lower()
    hud_ok = ("punkte" in body_txt or "score" in body_txt) and ("level" in body_txt or "leben" in body_txt)
    r["k5_hud_und_controls"] = hud_ok and bot_clicked
    if r["k5_hud_und_controls"]:
        r["punkte"] += 1

    ctx.close()
    return r


def main():
    all_eval = {}
    with sync_playwright() as p:
        browser = p.chromium.launch(
            channel="chrome",
            args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"],
        )
        for lbl in ["mac-qwen4", "mac-qwen38"]:
            d = OUT_ROOT / lbl
            if not d.exists():
                continue
            print(f"=== Evaluating {lbl} ===", flush=True)
            res = {
                "browser-os": eval_browser_os(d, browser),
                "mini-game": eval_mini_game(d, browser),
            }
            tot = sum(x.get("punkte", 0) for x in res.values())
            mx = sum(x.get("max", 0) for x in res.values())
            res["gesamt"] = {"punkte": tot, "max": mx}
            all_eval[lbl] = res
            print(f"  -> {lbl}: {tot}/{mx} (OS {res['browser-os']['punkte']}/5, Game {res['mini-game']['punkte']}/5)", flush=True)
        browser.close()

    out = OUT_ROOT / "evaluation.json"
    out.write_text(json.dumps(all_eval, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("Wrote", out)


if __name__ == "__main__":
    main()
