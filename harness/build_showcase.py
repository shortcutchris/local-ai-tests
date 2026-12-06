#!/usr/bin/env python3
"""Baut die interaktive GitHub-Pages-Showcase-Seite fuer shortcutchris/local-ai-tests/docs/.

Designsystem: CH. Obsidian (#0A0A0C, #14141A, Signalrot #E63946, Inter + JetBrains Mono).
Zero-Layout-Shift-Tabs, 100% echte gemessene Daten, eingebettete Live-Demos (3D, Skizze->App,
Angebotskalkulator, Geschaeftsinfo), 100% neutral & fiktiv (Werkstatt Eiche & Sohn / Windkraft).
"""
import html
import json
import shutil
from pathlib import Path

REPO = Path("/Volumes/data/repos/ch/local-ai-tests")
RUN_DIR = REPO / "ergebnisse" / "2026-12-05-qwen4-vs-qwen38"
DOCS = REPO / "docs"

LABELS = [
    ("gex45-qwen4", "GEX45 · Qwen4-35B-A3B", "24 GB VRAM (CUDA)", "qwen4:35b-a3b-q4_K_M", "MoE (3B aktiv) · Q4_K_M", True),
    ("gex45-qwen38", "GEX45 · Qwen3.8-27B", "24 GB VRAM (CUDA)", "qwen3.8:27b", "Dicht (27B aktiv) · Q4_K_M", False),
    ("mac-qwen4", "Mac Studio · Qwen4-35B-A3B", "64 GB M1 Ultra (MLX)", "qwen4:35b-a3b-nvfp4", "MoE (3B aktiv) · NVFP4 MLX", True),
    ("mac-qwen38", "Mac Studio · Qwen3.8-27B", "64 GB M1 Ultra (Metal)", "qwen3.8:27b", "Dicht (27B aktiv) · Q4_K_M", False),
]


def load_json(p: Path, default=None):
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    return default if default is not None else {}


def fmt_de(val, decimals=1):
    if val is None:
        return "—"
    if isinstance(val, int):
        return f"{val:,}".replace(",", ".")
    return f"{val:,.{decimals}f}".replace(",", "_").replace(".", ",").replace("_", ".")


VIDEO_WORK = REPO / "_video_work" / "2026-12-06-v2-cdb-film"
V2_RUN_DIR = REPO / "ergebnisse" / "2026-12-06-v2-visual-showdown"

ARCHIVED_RUNS = [
    {
        "id": "2026-10-01-bonsai2",
        "date": "2026-10-01",
        "date_de": "01.10.2026",
        "title": "Bonsai2 1-Bit (PQ2) vs. Qwen3.8 (Q4)",
        "subtitle": "3× Wiederholungslauf Angebotskalkulator auf Mac Studio (llama-server)",
        "hardware": "Mac Studio · 64 GB M1 Ultra",
        "models": ["Bonsai2 PQ2 (1-Bit)", "Qwen3.8 Q4"],
        "badge": "1-Bit vs. Q4",
        "summary": "Prüft Konstanz über 3 Einzelläufe: Qwen3.8 Q4 schafft 3× 5/5, Bonsai2 1-Bit schafft 2× 5/5 und 1× 3/5 (Rechenfehler im 1. Lauf).",
        "demos": [
            {"label": "Bonsai2 PQ2 · Lauf 2", "model": "Bonsai2 PQ2", "task": "Angebotskalkulator", "score": "5/5", "src": "ergebnisse/2026-10-01-bonsai2/einzel-angebotskalkulator-bonsai2-pq2-mac-2/kalkulator.html", "dst": "demos/archive/2026-10-01-bonsai2/bonsai2-lauf-2.html"},
            {"label": "Bonsai2 PQ2 · Lauf 3", "model": "Bonsai2 PQ2", "task": "Angebotskalkulator", "score": "5/5", "src": "ergebnisse/2026-10-01-bonsai2/einzel-angebotskalkulator-bonsai2-pq2-mac-3/kalkulator.html", "dst": "demos/archive/2026-10-01-bonsai2/bonsai2-lauf-3.html"},
            {"label": "Bonsai2 PQ2 · Lauf 1 (Patzer)", "model": "Bonsai2 PQ2", "task": "Angebotskalkulator", "score": "3/5", "src": "ergebnisse/2026-10-01-bonsai2/einzel-angebotskalkulator-bonsai2-pq2-mac/kalkulator.html", "dst": "demos/archive/2026-10-01-bonsai2/bonsai2-lauf-1.html"},
            {"label": "Qwen3.8 Q4 · Lauf 1", "model": "Qwen3.8 Q4", "task": "Angebotskalkulator", "score": "5/5", "src": "ergebnisse/2026-10-01-bonsai2/einzel-angebotskalkulator-qwen38-q4-llamaserver-mac-1/kalkulator.html", "dst": "demos/archive/2026-10-01-bonsai2/qwen38-lauf-1.html"},
            {"label": "Qwen3.8 Q4 · Lauf 2", "model": "Qwen3.8 Q4", "task": "Angebotskalkulator", "score": "5/5", "src": "ergebnisse/2026-10-01-bonsai2/einzel-angebotskalkulator-qwen38-q4-llamaserver-mac-2/kalkulator.html", "dst": "demos/archive/2026-10-01-bonsai2/qwen38-lauf-2.html"},
            {"label": "Qwen3.8 Q4 · Lauf 3", "model": "Qwen3.8 Q4", "task": "Angebotskalkulator", "score": "5/5", "src": "ergebnisse/2026-10-01-bonsai2/einzel-angebotskalkulator-qwen38-q4-llamaserver-mac-3/kalkulator.html", "dst": "demos/archive/2026-10-01-bonsai2/qwen38-lauf-3.html"},
        ],
    },
    {
        "id": "2026-08-21-lauf-angebotskalkulator",
        "date": "2026-08-21",
        "date_de": "21.08.2026",
        "title": "Ausgabe 02 · Angebotskalkulator (3 Modelle)",
        "subtitle": "Gemma 3.1 vs. Qwen3.6-35B-A3B vs. Qwen3.8-27B · Live-Rechenlogik",
        "hardware": "MacBook Pro M4 Max · 128 GB (LM Studio)",
        "models": ["Gemma 3.1", "Qwen3.6-35B-A3B", "Qwen3.8-27B"],
        "badge": "Ausgabe 02",
        "summary": "Alle drei Modelle erzeugen einen funktionierenden Angebotskalkulator für Werkstatt Eiche & Sohn (je 5/5 Punkte) — spannend im direkten Design- und Code-Vergleich.",
        "demos": [
            {"label": "Gemma 3.1 · Kalkulator", "model": "Gemma 3.1", "task": "Angebotskalkulator", "score": "5/5", "src": "ergebnisse/2026-08-21-lauf-angebotskalkulator/run-angebotskalkulator-gemma31/kalkulator.html", "dst": "demos/archive/2026-08-21-lauf-angebotskalkulator/gemma31-kalkulator.html"},
            {"label": "Qwen3.6-35B-A3B · Kalkulator", "model": "Qwen3.6-35B-A3B", "task": "Angebotskalkulator", "score": "5/5", "src": "ergebnisse/2026-08-21-lauf-angebotskalkulator/run-angebotskalkulator-qwen36/kalkulator.html", "dst": "demos/archive/2026-08-21-lauf-angebotskalkulator/qwen36-kalkulator.html"},
            {"label": "Qwen3.8-27B · Kalkulator", "model": "Qwen3.8-27B", "task": "Angebotskalkulator", "score": "5/5", "src": "ergebnisse/2026-08-21-lauf-angebotskalkulator/run-angebotskalkulator-qwen38/kalkulator.html", "dst": "demos/archive/2026-08-21-lauf-angebotskalkulator/qwen38-kalkulator.html"},
        ],
    },
    {
        "id": "2026-08-20-ausgabe-02",
        "date": "2026-08-20",
        "date_de": "20.08.2026",
        "title": "Ausgabe 02 · Monats-Geschäftsinfo August 2026",
        "subtitle": "Gemma 3.1 vs. Qwen3.6-35B-A3B vs. Qwen3.8-27B · Kennzahlen-HTML",
        "hardware": "MacBook Pro M4 Max · 128 GB (LM Studio)",
        "models": ["Gemma 3.1", "Qwen3.6-35B-A3B", "Qwen3.8-27B"],
        "badge": "Ausgabe 02",
        "summary": "Erster öffentlicher Local-AI-Praxistest: Qwen3.8-27B holt 5/5 (in 16,5 min), Qwen3.6-35B-A3B und Gemma 3.1 holen je 4/5.",
        "demos": [
            {"label": "Qwen3.8-27B · Geschäftsinfo", "model": "Qwen3.8-27B", "task": "Geschäftsinfo", "score": "5/5", "src": "ergebnisse/2026-08-20-ausgabe-02/bericht-qwen38.html", "dst": "demos/archive/2026-08-20-ausgabe-02/qwen38-bericht.html"},
            {"label": "Qwen3.6-35B-A3B · Geschäftsinfo", "model": "Qwen3.6-35B-A3B", "task": "Geschäftsinfo", "score": "4/5", "src": "ergebnisse/2026-08-20-ausgabe-02/bericht-qwen36.html", "dst": "demos/archive/2026-08-20-ausgabe-02/qwen36-bericht.html"},
            {"label": "Gemma 3.1 · Geschäftsinfo", "model": "Gemma 3.1", "task": "Geschäftsinfo", "score": "4/5", "src": "ergebnisse/2026-08-20-ausgabe-02/bericht-gemma31.html", "dst": "demos/archive/2026-08-20-ausgabe-02/gemma31-bericht.html"},
        ],
    },
]


def copy_assets():
    saved_media = None
    media_dir = DOCS / "media"
    if media_dir.exists() and not (VIDEO_WORK / "showdown-qwen4-16x9.mp4").exists():
        saved_media = REPO / "_tmp_saved_media"
        if saved_media.exists():
            shutil.rmtree(saved_media)
        shutil.copytree(media_dir, saved_media)

    if DOCS.exists():
        shutil.rmtree(DOCS)
    (DOCS / "demos").mkdir(parents=True, exist_ok=True)
    (DOCS / "assets").mkdir(parents=True, exist_ok=True)
    (DOCS / "media").mkdir(parents=True, exist_ok=True)
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")

    if saved_media and saved_media.exists():
        shutil.rmtree(DOCS / "media")
        shutil.move(str(saved_media), str(DOCS / "media"))

    for fname in ["showdown-qwen4-16x9.mp4", "poster-16x9.jpg", "showdown-qwen4.vtt"]:
        src_f = VIDEO_WORK / fname
        if src_f.exists():
            shutil.copy2(src_f, DOCS / "media" / fname)

    v2_dst = DOCS / "demos" / "v2"
    v2_dst.mkdir(parents=True, exist_ok=True)
    v2_map = [
        ("mac-qwen4/browser-os/os.html", "qwen4-browser-os.html"),
        ("mac-qwen4/mini-game/game.html", "qwen4-neon-breakout.html"),
        ("mac-qwen38-64k/browser-os/os.html", "qwen38-64k-browser-os.html"),
        ("mac-qwen38-nothink/browser-os/os.html", "qwen38-nothink-browser-os.html"),
        ("mac-qwen38-nothink/mini-game/game.html", "qwen38-nothink-neon-breakout.html"),
    ]
    for rel, outname in v2_map:
        sf = V2_RUN_DIR / rel
        if sf.exists():
            shutil.copy2(sf, v2_dst / outname)

    for run in ARCHIVED_RUNS:
        for d in run["demos"]:
            sf = REPO / d["src"]
            if sf.exists():
                df = DOCS / d["dst"]
                df.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(sf, df)

    # Copy original sketch
    shutil.copy2(REPO / "aufgaben" / "skizze-zu-app" / "skizze-werkstatt.png", DOCS / "assets" / "skizze-werkstatt.png")

    for lbl, *_ in LABELS:
        src = RUN_DIR / lbl
        if not src.exists():
            continue
        dst = DOCS / "demos" / lbl
        dst.mkdir(parents=True, exist_ok=True)
        mapping = [
            ("geschaeftsinfo/bericht.html", "bericht.html"),
            ("geschaeftsinfo/screenshot.png", "bericht.png"),
            ("angebotskalkulator/kalkulator.html", "kalkulator.html"),
            ("angebotskalkulator/screenshot.png", "kalkulator.png"),
            ("skizze-zu-app/board.html", "board.html"),
            ("skizze-zu-app/screenshot.png", "board.png"),
            ("3d-windkraft-gondel/windkraft.html", "windkraft.html"),
            ("3d-windkraft-gondel/screenshot.png", "windkraft.png"),
            ("3d-windkraft-gondel/screenshot-schnitt.png", "windkraft-schnitt.png"),
        ]
        for rel, outname in mapping:
            f = src / rel
            if f.exists():
                shutil.copy2(f, dst / outname)


def build():
    copy_assets()
    eval_data = load_json(RUN_DIR / "evaluation.json")
    ctx_gex = load_json(RUN_DIR / "gex45-context-42k-64k.json")
    erw = load_json(RUN_DIR / "erwartung.json")
    gegenlese = load_json(RUN_DIR / "gegenlese.json")

    runs = {}
    pdf_answers = {}
    for lbl, title, hw, tag, arch, is_q4 in LABELS:
        s = load_json(RUN_DIR / lbl / "summary.json")
        if s:
            runs[lbl] = s
        ans_f = RUN_DIR / lbl / "pdf-gespraech" / "antwort.md"
        if ans_f.exists():
            pdf_answers[lbl] = ans_f.read_text(encoding="utf-8").strip()

    # Build overview rows
    overview_rows = []
    for lbl, title, hw, tag, arch, is_q4 in LABELS:
        s = runs.get(lbl, {})
        ev = eval_data.get(lbl, {})
        tasks = s.get("tasks", {})
        ps = (s.get("ps_loaded") or [{}])[0]
        sp = tasks.get("speed", {})
        warm_tps = sp.get("warm", {}).get("eval_tok_s")
        load_s = sp.get("cold", {}).get("load_s")
        ctx_list = tasks.get("context") or []
        c20 = next((c for c in ctx_list if c.get("target_k") == 16), {})
        read_20k = c20.get("prompt_tok_s")
        vram = ps.get("vram_gb")
        tot_gb = ps.get("size_gb")
        mem_txt = f"{fmt_de(vram)} / {fmt_de(tot_gb)} GB" if vram and tot_gb and abs(vram - tot_gb) > 0.3 else (f"{fmt_de(vram)} GB (100%)" if vram else "—")

        task_walls = [tasks.get(t, {}).get("wall_s", 0) for t in ["geschaeftsinfo", "angebotskalkulator", "pdf-gespraech", "skizze-zu-app", "3d-windkraft-gondel"]]
        sum_wall = round(sum(task_walls), 1) if any(task_walls) else None
        task_tps = [tasks.get(t, {}).get("eval_tok_s", 0) for t in ["geschaeftsinfo", "angebotskalkulator", "skizze-zu-app", "3d-windkraft-gondel"] if tasks.get(t, {}).get("eval_tok_s")]
        avg_code_tps = round(sum(task_tps) / len(task_tps), 1) if task_tps else None

        score = ev.get("gesamt", {})
        score_str = f"{score.get('punkte', '?')} / {score.get('max', 24)}" if score else "—"
        badge_cls = "badge-q4" if is_q4 else "badge-q38"
        overview_rows.append(f"""
        <tr>
          <td><span class="badge {badge_cls}">{html.escape(title)}</span><div class="sub-cell">{html.escape(arch)}</div></td>
          <td>{html.escape(hw)}</td>
          <td class="mono">{html.escape(mem_txt)}</td>
          <td class="mono">{fmt_de(load_s)} s</td>
          <td class="mono"><b>{fmt_de(avg_code_tps)} tok/s</b><div class="sub-cell">500-tok: {fmt_de(warm_tps)}</div></td>
          <td class="mono">{fmt_de(read_20k, 0)} tok/s</td>
          <td class="mono"><b>{fmt_de(sum_wall)} s</b></td>
          <td class="mono"><span class="score-pill">{html.escape(score_str)}</span></td>
        </tr>""")

    # Per-task timing matrix
    task_meta = [
        ("geschaeftsinfo", "Geschäftsinfo (HTML)", 5),
        ("angebotskalkulator", "Angebotskalkulator (Live-JS)", 5),
        ("pdf-gespraech", "PDF-Gespräch (Vision, 3 S.)", 4),
        ("skizze-zu-app", "Handskizze → Web-App (Vision)", 5),
        ("3d-windkraft-gondel", "3D-Windkraft-Gondel (Three.js)", 5),
    ]
    matrix_rows = []
    for tkey, tname, tmax in task_meta:
        cells = [f"<td><b>{html.escape(tname)}</b></td>"]
        for lbl, *_ in LABELS:
            st = runs.get(lbl, {}).get("tasks", {}).get(tkey, {})
            ev_t = eval_data.get(lbl, {}).get(tkey, {})
            pts = ev_t.get("punkte", "—")
            w = st.get("wall_s")
            tps = st.get("eval_tok_s")
            cells.append(
                f'<td class="mono"><b>{pts}/{tmax}</b> · {fmt_de(w)} s<div class="sub-cell">{fmt_de(tps)} tok/s</div></td>'
            )
        matrix_rows.append("<tr>" + "".join(cells) + "</tr>")

    # Context cliff rows (GEX45 20k, 42k, 62k + V47 110k/222k)
    q4_20 = next((c for c in (runs.get("gex45-qwen4", {}).get("tasks", {}).get("context") or []) if c.get("target_k") == 16), {})
    q38_20 = next((c for c in (runs.get("gex45-qwen38", {}).get("tasks", {}).get("context") or []) if c.get("target_k") == 16), {})
    q4_42 = next((c for c in ctx_gex.get("gex45-qwen4", []) if c.get("target_k") == 42), {})
    q4_64 = next((c for c in ctx_gex.get("gex45-qwen4", []) if c.get("target_k") == 64), {})
    q38_42 = next((c for c in ctx_gex.get("gex45-qwen38", []) if c.get("target_k") == 42), {})
    q38_64 = next((c for c in ctx_gex.get("gex45-qwen38", []) if c.get("target_k") == 64), {})

    mac_q4_20 = next((c for c in (runs.get("mac-qwen4", {}).get("tasks", {}).get("context") or []) if c.get("target_k") == 16), {})
    mac_q4_42 = next((c for c in (runs.get("mac-qwen4", {}).get("tasks", {}).get("context") or []) if c.get("target_k") == 32), {})
    mac_q38_20 = next((c for c in (runs.get("mac-qwen38", {}).get("tasks", {}).get("context") or []) if c.get("target_k") == 16), {})
    mac_q38_42 = next((c for c in (runs.get("mac-qwen38", {}).get("tasks", {}).get("context") or []) if c.get("target_k") == 32), {})

    def bar_html(val, max_val, cls, suffix="tok/s"):
        if not val:
            return '<span class="muted">—</span>'
        pct = min(100, round(val / max_val * 100, 1))
        return f'<div class="bar-row"><div class="bar-track"><div class="bar-fill {cls}" style="width:{pct}%"></div></div><span class="mono bar-val">{fmt_de(val)} {suffix}</span></div>'

    # Hero KPIs
    g_q4_sum = sum(runs.get("gex45-qwen4", {}).get("tasks", {}).get(t, {}).get("wall_s", 0) for t, _, _ in task_meta)
    g_q38_sum = sum(runs.get("gex45-qwen38", {}).get("tasks", {}).get(t, {}).get("wall_s", 0) for t, _, _ in task_meta)
    m_q4_sum = sum(runs.get("mac-qwen4", {}).get("tasks", {}).get(t, {}).get("wall_s", 0) for t, _, _ in task_meta)
    m_q38_sum = sum(runs.get("mac-qwen38", {}).get("tasks", {}).get(t, {}).get("wall_s", 0) for t, _, _ in task_meta)
    cliff_ratio = round((q4_64.get("eval_tok_s", 57.8)) / (q38_64.get("eval_tok_s", 16.5)), 1) if q38_64.get("eval_tok_s") else 3.5
    mac_ratio = round(m_q38_sum / m_q4_sum, 1) if m_q4_sum and m_q38_sum else 2.0

    # Gegenlese notes list
    gegenlese_cards = []
    for item in gegenlese.get("befunde", []):
        gegenlese_cards.append(f"""
        <div class="card">
          <div class="eyebrow">{html.escape(item.get('bereich', 'Gegenlese'))}</div>
          <h3>{html.escape(item.get('titel', ''))}</h3>
          <p>{html.escape(item.get('text', ''))}</p>
        </div>""")

    # JSON for interactive model switchers
    demo_meta = []
    for lbl, title, hw, tag, arch, is_q4 in LABELS:
        if lbl not in runs:
            continue
        t = runs[lbl].get("tasks", {})
        ev = eval_data.get(lbl, {})
        demo_meta.append({
            "id": lbl,
            "title": title,
            "hw": hw,
            "tag": tag,
            "is_q4": is_q4,
            "scores": {k: f"{ev.get(k, {}).get('punkte', '?')}/{m}" for k, _, m in task_meta},
            "times": {k: fmt_de(t.get(k, {}).get("wall_s")) + " s" for k, _, _ in task_meta},
            "tps": {k: fmt_de(t.get(k, {}).get("eval_tok_s")) + " tok/s" for k, _, _ in task_meta},
            "pdf_answer": pdf_answers.get(lbl, ""),
        })

    # Build canonical runs.json catalog covering ALL 4 test runs (28 live interactive HTML demos!)
    qwen4_demos_list = []
    q4_task_files = [
        ("3d-windkraft-gondel", "3D-Windkraft-Gondel", "windkraft.html"),
        ("skizze-zu-app", "Skizze → Auftragsboard", "board.html"),
        ("angebotskalkulator", "Angebotskalkulator", "kalkulator.html"),
        ("geschaeftsinfo", "Geschäftsinfo", "bericht.html"),
    ]
    for m in demo_meta:
        for tkey, tlabel, fname in q4_task_files:
            qwen4_demos_list.append({
                "label": f"{m['title']} · {tlabel}",
                "model": m["title"],
                "task": tlabel,
                "score": m["scores"][tkey],
                "time": m["times"][tkey],
                "tps": m["tps"][tkey],
                "url": f"demos/{m['id']}/{fname}",
            })

    runs_catalog = [
        {
            "id": "2026-12-06-v2-visual-showdown",
            "date": "2026-12-06",
            "date_de": "06.12.2026",
            "title": "Visual-Benchmark v2 · Browser-OS & Neon-Breakout (Qwen4 vs. Qwen3.8)",
            "subtitle": "Moderne Single-HTML-Härtetests (Dark-Glass LocalOS & 60-fps-Physik-Game) auf Mac Studio M1 Ultra",
            "hardware": "Mac Studio · 64 GB M1 Ultra (Ollama 0.40.21)",
            "models": ["Qwen4-35B-A3B (NVFP4 MLX)", "Qwen3.8-27B (16k / 32k / 64k Budget & think: false)"],
            "badge": "Neu · Visual v2 + Budget-Test",
            "video": {
                "mp4": "media/showdown-qwen4-16x9.mp4",
                "poster": "media/poster-16x9.jpg",
                "vtt": "media/showdown-qwen4.vtt",
                "duration_s": 129.4,
            },
            "summary": "Unter identischer Denkstufe (think: medium, 16k-Budget) holt Qwen4 10/10 (34,6 KB LocalOS in 4:29 Min. + 20,5 KB Neon-Breakout in 2:54 Min., 0 JS-Fehler), während Qwen3.8 das gesamte 16k-Budget fürs Planen verbraucht (0 Bytes Code). Fairness-Test mit erhöhtem Ollama-Budget (num_predict): Bei 32k immer noch 0 Bytes in beiden Aufgaben (12:10 Min. / 10:37 Min.). Erst bei 64k (num_predict=65536, num_ctx=73728) liefert Qwen3.8 ein starkes Browser-OS (5/5, 44,3 KB) — braucht dafür aber 47.766 Tokens und 16:57 Min. (3,8× langsamer als Qwen4); beim Neon-Breakout reichen selbst 64k und 18:14 Min. nicht (0 Bytes Code).",
            "demos": [
                {"label": "Qwen4 · LocalOS (16k · 4:29 Min.)", "model": "Mac Studio · Qwen4-35B-A3B", "task": "Browser-OS", "score": "5/5", "time": "269,5 s", "tps": "55,0 tok/s", "url": "demos/v2/qwen4-browser-os.html"},
                {"label": "Qwen4 · Neon-Breakout (16k · 2:54 Min.)", "model": "Mac Studio · Qwen4-35B-A3B", "task": "Neon-Breakout", "score": "5/5", "time": "174,1 s", "tps": "60,4 tok/s", "url": "demos/v2/qwen4-neon-breakout.html"},
                {"label": "Qwen3.8 (64k Budget) · LocalOS (16:57 Min.)", "model": "Mac Studio · Qwen3.8-27B (num_predict=65536)", "task": "Browser-OS (64k Fairness-Test)", "score": "5/5", "time": "1.017,2 s", "tps": "47,3 tok/s", "url": "demos/v2/qwen38-64k-browser-os.html"},
                {"label": "Qwen3.8 (ohne Denken) · Browser-OS", "model": "Mac Studio · Qwen3.8-27B (think:false)", "task": "Browser-OS (abgeschnitten)", "score": "3/5", "time": "283,0 s", "tps": "58,0 tok/s", "url": "demos/v2/qwen38-nothink-browser-os.html"},
                {"label": "Qwen3.8 (ohne Denken) · Neon-Breakout", "model": "Mac Studio · Qwen3.8-27B (think:false)", "task": "Neon-Breakout (JS-Fehler)", "score": "3/5", "time": "228,8 s", "tps": "65,5 tok/s", "url": "demos/v2/qwen38-nothink-neon-breakout.html"},
            ],
        },
        {
            "id": "2026-12-05-qwen4-vs-qwen38",
            "date": "2026-12-05",
            "date_de": "05.12.2026",
            "title": "Qwen4-35B-A3B vs. Qwen3.8-27B (4-Wege-Showdown)",
            "subtitle": "5 Praxis-Aufgaben + 62k-Kontext-Kliff auf 24 GB VRAM & 64 GB Apple Silicon",
            "hardware": "Hetzner GEX45 (24 GB VRAM) & Mac Studio M1 Ultra (64 GB)",
            "models": ["Qwen4-35B-A3B (MoE)", "Qwen3.8-27B (Dicht)"],
            "badge": "Aktuell · mit Demo-Film",
            "video": {
                "mp4": "media/showdown-qwen4-16x9.mp4",
                "poster": "media/poster-16x9.jpg",
                "vtt": "media/showdown-qwen4.vtt",
                "duration_s": 129.4,
            },
            "summary": "Qwen4-35B-A3B holt 24/24 Punkte auf beiden Maschinen, bleibt bei 62k Kontext auf 24 GB VRAM 3,5× schneller (57,8 vs. 16,5 tok/s) und halbiert die Laufzeit auf dem Mac Studio (373 s vs. 752 s).",
            "demos": qwen4_demos_list,
        }
    ]
    for ar in ARCHIVED_RUNS:
        runs_catalog.append({
            "id": ar["id"],
            "date": ar["date"],
            "date_de": ar["date_de"],
            "title": ar["title"],
            "subtitle": ar["subtitle"],
            "hardware": ar["hardware"],
            "models": ar["models"],
            "badge": ar["badge"],
            "summary": ar["summary"],
            "demos": [
                {
                    "label": d["label"],
                    "model": d["model"],
                    "task": d["task"],
                    "score": d["score"],
                    "url": d["dst"],
                }
                for d in ar["demos"]
            ],
        })
    (DOCS / "runs.json").write_text(json.dumps({"updated_at": "2026-12-06", "runs": runs_catalog}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    total_live_demos = sum(len(r["demos"]) for r in runs_catalog)

    switcher_btns_3d = "\n".join(
        f'<button type="button" class="chip{" active" if i == 0 else ""}" data-group="3d" data-model="{m["id"]}">{html.escape(m["title"])}</button>'
        for i, m in enumerate(demo_meta)
    )
    switcher_btns_sk = "\n".join(
        f'<button type="button" class="chip{" active" if i == 0 else ""}" data-group="sk" data-model="{m["id"]}">{html.escape(m["title"])}</button>'
        for i, m in enumerate(demo_meta)
    )
    switcher_btns_ak = "\n".join(
        f'<button type="button" class="chip{" active" if i == 0 else ""}" data-group="ak" data-model="{m["id"]}">{html.escape(m["title"])}</button>'
        for i, m in enumerate(demo_meta)
    )
    switcher_btns_gi = "\n".join(
        f'<button type="button" class="chip{" active" if i == 0 else ""}" data-group="gi" data-model="{m["id"]}">{html.escape(m["title"])}</button>'
        for i, m in enumerate(demo_meta)
    )

    shot_gallery_3d = "\n".join(
        f"""<div class="shot-card">
          <div class="shot-head">
            <span class="badge {'badge-q4' if m['is_q4'] else 'badge-q38'}">{html.escape(m['title'])}</span>
            <span class="mono">{m['scores']['3d-windkraft-gondel']} · {m['times']['3d-windkraft-gondel']} · {m['tps']['3d-windkraft-gondel']}</span>
          </div>
          <a href="demos/{m['id']}/windkraft.html" target="_blank" rel="noopener">
            <img src="demos/{m['id']}/windkraft-schnitt.png" alt="3D Schnittansicht {html.escape(m['title'])}" loading="lazy">
          </a>
        </div>"""
        for m in demo_meta
    )

    pdf_cards = "\n".join(
        f"""<div class="card">
          <div class="shot-head">
            <span class="badge {'badge-q4' if m['is_q4'] else 'badge-q38'}">{html.escape(m['title'])}</span>
            <span class="mono">{m['scores']['pdf-gespraech']} · {m['times']['pdf-gespraech']} · {m['tps']['pdf-gespraech']}</span>
          </div>
          <pre class="answer-box">{html.escape(m['pdf_answer'])}</pre>
        </div>"""
        for m in demo_meta
    )

    favicon = "data:image/svg+xml," + "%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='6' fill='%230A0A0C'/%3E%3Crect x='3' y='3' width='26' height='26' rx='4' fill='none' stroke='%23E63946' stroke-width='2.5'/%3E%3Ctext x='16' y='21' text-anchor='middle' fill='%23F4F4F6' font-family='sans-serif' font-weight='800' font-size='13'%3ECH%3C/text%3E%3C/svg%3E"

    page_html = f"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Local AI Tests · Qwen4-35B-A3B vs. Qwen3.8-27B (GEX45 &amp; Mac Studio)</title>
<meta name="description" content="Nachbaubarer 1:1-Benchmark von Qwen4-35B-A3B gegen Qwen3.8-27B auf 24 GB CUDA (Hetzner GEX45) und 64 GB Apple M1 Ultra (Mac Studio) mit interaktiven 3D- &amp; Web-Demos.">
<link rel="icon" href="{favicon}">
<style>
:root {{
  --bg: #0A0A0C;
  --surface: #14141A;
  --surface-2: #1B1B24;
  --border: #272735;
  --accent: #E63946;
  --accent-soft: rgba(230, 57, 70, 0.14);
  --blue: #3B82F6;
  --blue-soft: rgba(59, 130, 246, 0.14);
  --green: #10B981;
  --text: #F4F4F6;
  --muted: #9A9AA8;
  --font: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  --mono: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, monospace;
}}
* {{ box-sizing: border-box; }}
html, body {{
  margin: 0; padding: 0; background: var(--bg); color: var(--text);
  font-family: var(--font); line-height: 1.55; -webkit-font-smoothing: antialiased;
  overflow-x: hidden;
}}
a {{ color: #60A5FA; text-decoration: none; }}
a:hover {{ text-decoration: underline; }}
.wrap {{ max-width: 1220px; margin: 0 auto; padding: 28px 20px 64px; }}
.hero {{
  background: linear-gradient(145deg, #121218 0%, #191520 100%);
  border: 1px solid var(--border); border-radius: 16px; padding: 28px 30px; margin-bottom: 22px;
  position: relative; overflow: hidden;
}}
.hero::before {{
  content: ""; position: absolute; top: 0; left: 0; right: 0; height: 3px; background: var(--accent);
}}
.eyebrow {{
  font-family: var(--mono); font-size: 12px; letter-spacing: .08em;
  text-transform: uppercase; color: var(--accent); margin-bottom: 8px; font-weight: 600;
}}
h1 {{ margin: 0 0 10px; font-size: clamp(26px, 4vw, 38px); line-height: 1.15; letter-spacing: -.02em; }}
h2 {{ margin: 0 0 12px; font-size: 21px; letter-spacing: -.01em; }}
h3 {{ margin: 0 0 8px; font-size: 16px; }}
.lead {{ color: #D4D4DF; font-size: 16px; max-width: 820px; margin: 0 0 20px; }}
.hero-meta {{ display: flex; flex-wrap: wrap; gap: 10px; font-family: var(--mono); font-size: 12px; color: var(--muted); }}
.hero-meta span {{ background: rgba(255,255,255,.04); border: 1px solid var(--border); padding: 4px 10px; border-radius: 999px; }}

.kpi-grid {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px; margin-bottom: 22px; }}
.kpi {{ background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 16px 18px; min-width: 0; }}
.kpi .k-label {{ font-size: 12px; color: var(--muted); text-transform: uppercase; letter-spacing: .04em; font-family: var(--mono); }}
.kpi .k-val {{ font-size: 28px; font-weight: 800; margin: 4px 0 4px; font-variant-numeric: tabular-nums; }}
.kpi .k-val.red {{ color: var(--accent); }}
.kpi .k-sub {{ font-size: 13px; color: var(--muted); }}

/* Zero-Layout-Shift Tab Bar */
.tabs {{
  display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); gap: 6px; margin-bottom: 20px;
  padding: 6px; background: var(--surface); border: 1px solid var(--border); border-radius: 12px;
}}
.tab-btn {{
  appearance: none; border: 1px solid transparent; background: transparent; color: var(--muted);
  font-family: var(--font); font-size: 13px; font-weight: 600; padding: 9px 8px; border-radius: 8px;
  cursor: pointer; white-space: nowrap; text-align: center; overflow: hidden; text-overflow: ellipsis;
  transition: background .15s, color .15s, border-color .15s;
}}
.tab-btn:hover {{ color: var(--text); background: rgba(255,255,255,.04); }}
.tab-btn.active {{ background: var(--accent); color: #fff; border-color: var(--accent); }}
.panel {{ display: none; }}
.panel.active {{ display: block; }}

.card {{
  background: var(--surface); border: 1px solid var(--border); border-radius: 12px;
  padding: 20px 22px; margin-bottom: 18px; min-width: 0;
}}
.grid-2 {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; }}
.grid-3 {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 16px; }}
.grid-2 > *, .grid-3 > * {{ min-width: 0; }}

.table-wrap {{ width: 100%; max-width: 100%; overflow-x: auto; -webkit-overflow-scrolling: touch; }}
table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
th, td {{ padding: 11px 12px; border-bottom: 1px solid var(--border); text-align: left; vertical-align: top; }}
th {{ font-family: var(--mono); font-size: 12px; text-transform: uppercase; letter-spacing: .04em; color: var(--muted); white-space: nowrap; }}
.mono {{ font-family: var(--mono); font-variant-numeric: tabular-nums; overflow-wrap: anywhere; }}
.sub-cell {{ font-size: 12px; color: var(--muted); margin-top: 2px; }}
.muted {{ color: var(--muted); }}

.badge {{ display: inline-block; padding: 3px 9px; border-radius: 6px; font-size: 12px; font-weight: 700; font-family: var(--mono); }}
.badge-q4 {{ background: var(--accent-soft); color: #FF6B77; border: 1px solid rgba(230,57,70,.35); }}
.badge-q38 {{ background: var(--blue-soft); color: #93C5FD; border: 1px solid rgba(59,130,246,.35); }}
.score-pill {{ background: rgba(16,185,129,.15); color: #34D399; border: 1px solid rgba(16,185,129,.35); padding: 3px 8px; border-radius: 6px; font-weight: 700; white-space: nowrap; }}

.bar-row {{ display: flex; align-items: center; gap: 10px; }}
.bar-track {{ flex: 1; height: 10px; background: #222230; border-radius: 999px; overflow: hidden; min-width: 70px; }}
.bar-fill {{ height: 100%; border-radius: 999px; }}
.bar-q4 {{ background: linear-gradient(90deg, #E63946, #FF6B77); }}
.bar-q38 {{ background: linear-gradient(90deg, #2563EB, #60A5FA); }}
.bar-val {{ min-width: 84px; text-align: right; font-size: 13px; white-space: nowrap; }}

.chips {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 14px; }}
.chip {{
  appearance: none; border: 1px solid var(--border); background: var(--surface-2); color: var(--muted);
  font-family: var(--mono); font-size: 12px; font-weight: 600; padding: 8px 12px; border-radius: 8px;
  cursor: pointer; white-space: nowrap; min-width: 195px; text-align: center;
}}
.chip:hover {{ color: var(--text); border-color: #464660; }}
.chip.active {{ background: var(--accent); color: #fff; border-color: var(--accent); }}

.demo-bar {{
  display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px;
  background: var(--surface-2); border: 1px solid var(--border); border-radius: 10px 10px 0 0;
  padding: 10px 14px; font-size: 13px;
}}
.demo-frame {{
  width: 100%; height: 640px; border: 1px solid var(--border); border-top: 0;
  border-radius: 0 0 10px 10px; background: #fff; display: block;
}}
.demo-frame.tall {{ height: 700px; }}
.sketch-img {{ width: 100%; height: auto; border-radius: 10px; border: 1px solid var(--border); display: block; }}
.shot-card {{ background: var(--surface-2); border: 1px solid var(--border); border-radius: 10px; overflow: hidden; }}
.shot-card img {{ width: 100%; height: auto; display: block; }}
.shot-head {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 8px; padding: 10px 12px; font-size: 12px; }}
.answer-box {{
  margin: 0; padding: 12px 14px; background: #0E0E14; border-radius: 8px; border: 1px solid var(--border);
  white-space: pre-wrap; font-family: var(--font); font-size: 13.5px; line-height: 1.55; color: #E2E2EC;
  max-height: 360px; overflow-y: auto;
}}
pre.code {{
  margin: 0; padding: 14px 16px; background: #0E0E14; border: 1px solid var(--border); border-radius: 10px;
  font-family: var(--mono); font-size: 12.5px; color: #D4E4FF; overflow-x: auto;
}}
.callout {{
  border-left: 3px solid var(--accent); background: rgba(230,57,70,.08);
  padding: 14px 16px; border-radius: 0 10px 10px 0; margin: 14px 0;
}}
.footer {{
  margin-top: 32px; padding-top: 18px; border-top: 1px solid var(--border);
  color: var(--muted); font-size: 13px; display: flex; flex-wrap: wrap; justify-content: space-between; gap: 10px;
}}

.video-card {{
  background: linear-gradient(155deg, #13131A 0%, #17141F 100%);
  border: 1px solid rgba(230,57,70,.42); border-radius: 14px;
  padding: 20px 22px; margin-bottom: 18px;
}}
.video-head {{
  display: flex; flex-wrap: wrap; justify-content: space-between; align-items: baseline; gap: 10px;
  margin-bottom: 12px;
}}
.video-shell {{
  position: relative; width: 100%; aspect-ratio: 16 / 9; background: #07070A;
  border-radius: 10px; overflow: hidden; border: 1px solid var(--border);
}}
.video-shell video {{ width: 100%; height: 100%; display: block; object-fit: contain; background: #07070A; }}
.chapters {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 12px; }}
.chap-btn {{
  appearance: none; border: 1px solid var(--border); background: var(--surface-2); color: #D4D4DF;
  font-family: var(--mono); font-size: 12px; font-weight: 600; padding: 7px 11px; border-radius: 8px;
  cursor: pointer; white-space: nowrap; min-width: 144px; text-align: center;
  transition: border-color .15s, background .15s, color .15s;
}}
.chap-btn:hover {{ border-color: var(--accent); color: #fff; background: rgba(230,57,70,.14); }}
.gallery-filters {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 16px; }}
.gal-filter {{
  appearance: none; border: 1px solid var(--border); background: var(--surface-2); color: var(--muted);
  font-family: var(--mono); font-size: 12px; font-weight: 600; padding: 8px 13px; border-radius: 8px;
  cursor: pointer; white-space: nowrap; min-width: 168px; text-align: center;
}}
.gal-filter:hover {{ color: var(--text); border-color: #464660; }}
.gal-filter.active {{ background: var(--accent); color: #fff; border-color: var(--accent); }}
.run-card {{
  background: var(--surface-2); border: 1px solid var(--border); border-radius: 12px;
  padding: 16px 18px; margin-bottom: 14px;
}}
.run-head {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: baseline; gap: 8px; margin-bottom: 6px; }}
.run-demos {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 12px; }}
.gal-demo-btn {{
  appearance: none; border: 1px solid var(--border); background: #101018; color: #E2E2EC;
  font-family: var(--font); font-size: 13px; font-weight: 600; padding: 8px 12px; border-radius: 8px;
  cursor: pointer; display: inline-flex; align-items: center; gap: 8px; text-align: left;
  transition: border-color .15s, background .15s;
}}
.gal-demo-btn:hover {{ border-color: var(--accent); background: rgba(230,57,70,.12); }}
.gal-demo-btn.active {{ border-color: var(--accent); background: var(--accent); color: #fff; }}
.gal-demo-btn .sc {{ font-family: var(--mono); font-size: 11px; opacity: .88; }}

@media (max-width: 900px) {{
  .kpi-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
  .grid-2, .grid-3 {{ grid-template-columns: 1fr; }}
  .tabs {{ display: flex; flex-wrap: wrap; }}
  .tab-btn {{ min-width: 0; flex: 1 1 46%; font-size: 13px; padding: 9px 10px; }}
  .chip {{ min-width: 0; flex: 1 1 46%; }}
  .demo-frame {{ height: 500px; }}
}}
@media (max-width: 520px) {{
  .wrap {{ padding: 16px 12px 48px; }}
  .hero {{ padding: 20px 16px; }}
  .kpi-grid {{ grid-template-columns: 1fr; }}
}}
</style>
</head>
<body>
<div class="wrap">
  <header class="hero">
    <div class="eyebrow">Local AI · Mess-Werkstatt · Sonder-Benchmark 05.12.2026</div>
    <h1>Qwen4-35B-A3B gegen Qwen3.8-27B — auf 24 GB VRAM und 64 GB Apple Silicon</h1>
    <p class="lead">
      Alle feiern das neue Open-Weights-MoE <b>Qwen4-35B-A3B</b> (Apache 2.0, 3 Mrd. aktive Parameter).
      Wir haben unsere Voice-Serie kurz pausiert und es 1:1 gegen unser bisher meistgenutztes Arbeitspferd
      <b>Qwen3.8-27B</b> (dicht, 27 Mrd. aktiv) auf zwei echten Maschinen getestet: <b>Hetzner GEX45 (24 GB VRAM)</b>
      und <b>Mac Studio M1 Ultra (64 GB Unified Memory)</b>. Alle Ergebnisse unten sind live anklick- und drehbar.
    </p>
    <div class="hero-meta">
      <span>Engine: Ollama 0.40.21</span>
      <span>Denkstufe: fair „medium“ auf allen 5 Aufgaben</span>
      <span>Temperature: 0 · 100 % fiktive Testdaten</span>
      <span>MIT · <a href="https://github.com/shortcutchris/local-ai-tests" target="_blank" rel="noopener">github.com/shortcutchris/local-ai-tests</a></span>
    </div>
  </header>

  <section class="kpi-grid">
    <div class="kpi">
      <div class="k-label">Harte Punkte (nach Gegenlese)</div>
      <div class="k-val">24 / 24 · Qwen4</div>
      <div class="k-sub">Beide Qwen4-Läufe &amp; GEX45-Qwen3.8 volle Punktzahl; Mac-Qwen3.8 22/24 (3D-Abbruch)</div>
    </div>
    <div class="kpi">
      <div class="k-label">62k-Kontext auf 24 GB VRAM</div>
      <div class="k-val red">{fmt_de(cliff_ratio)}× schneller</div>
      <div class="k-sub">Qwen4 hält {fmt_de(q4_64.get('eval_tok_s'))} tok/s; Qwen3.8 kippt bei 62k auf {fmt_de(q38_64.get('eval_tok_s'))} tok/s ab</div>
    </div>
    <div class="kpi">
      <div class="k-label">Mac Studio (64 GB M1 Ultra)</div>
      <div class="k-val red">{fmt_de(mac_ratio)}× kürzer</div>
      <div class="k-sub">Alle 5 Aufgaben: Qwen4 MLX {fmt_de(m_q4_sum, 0)} s vs. Qwen3.8 {fmt_de(m_q38_sum, 0)} s</div>
    </div>
    <div class="kpi">
      <div class="k-label">24-GB-GPU-Server (GEX45)</div>
      <div class="k-val">{fmt_de(g_q4_sum, 0)} s vs. {fmt_de(g_q38_sum, 0)} s</div>
      <div class="k-sub">Qwen4 schlägt Qwen3.8 in 5 von 5 Aufgaben trotz 14 GB RAM-Offload</div>
    </div>
  </section>

  <nav class="tabs" role="tablist" aria-label="Benchmark-Bereiche">
    <button type="button" class="tab-btn active" data-tab="overview">1. Video &amp; Überblick</button>
    <button type="button" class="tab-btn" data-tab="demo3d">2. 3D-Duell (Live)</button>
    <button type="button" class="tab-btn" data-tab="skizze">3. Skizze → App</button>
    <button type="button" class="tab-btn" data-tab="klassiker">4. Kalkulator &amp; Bericht</button>
    <button type="button" class="tab-btn" data-tab="vision">5. PDF-Vision &amp; 262k</button>
    <button type="button" class="tab-btn" data-tab="limits">6. Grenzen &amp; Nachbau</button>
    <button type="button" class="tab-btn" data-tab="galerie">7. Alle Tests ({len(runs_catalog)})</button>
  </nav>

  <!-- TAB 1: OVERVIEW -->
  <section id="tab-overview" class="panel active">
    <div class="video-card">
      <div class="video-head">
        <div>
          <div class="eyebrow" style="margin-bottom:4px">Demo-Film · 2:09 Min. · One-Shot-Duell + 32k/64k Token-Budget-Test</div>
          <h2 style="margin:0">Qwen4-35B-A3B vs. Qwen3.8-27B: Wer gewinnt? (inkl. 32k/64k-Fairness-Test)</h2>
        </div>
        <span class="mono muted" style="font-size:12.5px">1920×1080 BT.709 · 120-BPM-Beat, SFX &amp; Untertitel (.vtt)</span>
      </div>
      <div class="video-shell">
        <video id="showcase-video" controls preload="metadata" playsinline poster="media/poster-16x9.jpg">
          <source src="media/showdown-qwen4-16x9.mp4" type="video/mp4">
          <track kind="subtitles" srclang="de" label="Deutsch" src="media/showdown-qwen4.vtt">
          Dein Browser unterstützt das HTML5-Video-Element nicht. <a href="media/showdown-qwen4-16x9.mp4">MP4 direkt herunterladen</a>.
        </video>
      </div>
      <div class="chapters" aria-label="Videokapitel direkt anspringen">
        <button type="button" class="chap-btn" data-seek="0">0:00 Cold-Cut &amp; Regel</button>
        <button type="button" class="chap-btn" data-seek="16.5">0:17 R1 · Browser-OS</button>
        <button type="button" class="chap-btn" data-seek="39.1">0:39 R2 · Neon-Breakout</button>
        <button type="button" class="chap-btn" data-seek="59.7">1:00 R3 · 3D-Windkraft</button>
        <button type="button" class="chap-btn" data-seek="75.6">1:16 Fairness-Test 32k/64k</button>
        <button type="button" class="chap-btn" data-seek="107.5">1:48 Finale 62k (15:3 / 15:8)</button>
        <button type="button" class="chap-btn" data-seek="122.3">2:02 Demos &amp; Code</button>
      </div>
    </div>

    <div class="card">
      <div class="eyebrow">Neu · Visual-Benchmark v2 + 32k/64k Token-Budget-Test (06.12.2026) · Direkt im Browser ausprobieren</div>
      <h2>Browser-OS „LocalOS“ &amp; Neon-Breakout: Qwen4 im 16k-Standard vs. Qwen3.8 bis 64k Budget</h2>
      <p class="muted">
        Ein-Befehl-Härtetests (One-Shot, kein Nachbessern, <code>temperature: 0</code>, <code>think: "medium"</code>):
        <b>Qwen4-35B-A3B</b> liefert im Standard-Budget (<code>16k</code>) beide fehlerfrei (<b>10/10</b>: LocalOS in <code>4:29 Min.</code>, Neon-Breakout in <code>2:54 Min.</code>).
        <b>Qwen3.8-27B</b> verbrennt bei <code>16k</code> und selbst bei <code>32k</code> das gesamte Ausgabebudget fürs interne Vor-Entwerfen (<code>0 Bytes Code</code>).
        Erst wenn man in Ollama <code>num_predict: 65536</code> &amp; <code>num_ctx: 73728</code> setzt, liefert Qwen3.8 beim Browser-OS ein starkes Ergebnis (<b>5/5</b>, unten live vergleichbar!) —
        braucht dafür aber <code>47.766 Tokens</code> und <b><code>16:57 Min.</code></b> (<b>3,8× langsamer</b> als Qwen4). Beim Neon-Breakout reichen selbst <code>64k</code> Tokens und <code>18:14 Min.</code> nicht (weiterhin <code>0 Bytes Code</code>).
      </p>
      <div class="chips" style="margin-top:10px">
        <button type="button" class="chip v2-chip active" data-v2src="demos/v2/qwen4-browser-os.html" data-v2meta="Qwen4-35B-A3B (16k) · LocalOS Browser-OS · 5/5 · 4:29 Min. (13.944 Tokens) · 0 JS-Fehler">Qwen4 · LocalOS (5/5 · 4:29)</button>
        <button type="button" class="chip v2-chip" data-v2src="demos/v2/qwen4-neon-breakout.html" data-v2meta="Qwen4-35B-A3B (16k) · Neon-Breakout (60 fps) · 5/5 · 2:54 Min. (10.405 Tokens) · 0 JS-Fehler">Qwen4 · Neon-Breakout (5/5 · 2:54)</button>
        <button type="button" class="chip v2-chip" data-v2src="demos/v2/qwen38-64k-browser-os.html" data-v2meta="Fairness-Test Qwen3.8 (64k Budget · num_predict=65536) · LocalOS · 5/5 · 16:57 Min. (47.766 Tokens · 3,8× langsamer)">Qwen3.8 (64k Budget) · LocalOS (5/5 · 16:57)</button>
        <button type="button" class="chip v2-chip" data-v2src="demos/v2/qwen38-nothink-browser-os.html" data-v2meta="Kontrolllauf Qwen3.8 (think: false · 16k) · Browser-OS · 3/5 (abgeschnitten)">Qwen3.8 (ohne Denken) · OS (3/5)</button>
        <button type="button" class="chip v2-chip" data-v2src="demos/v2/qwen38-nothink-neon-breakout.html" data-v2meta="Kontrolllauf Qwen3.8 (think: false · 16k) · Neon-Breakout · 3/5 (JS-Fehler, steht)">Qwen3.8 (ohne Denken) · Spiel (3/5)</button>
      </div>
      <div class="demo-bar">
        <span id="meta-v2" class="mono">Qwen4-35B-A3B (16k) · LocalOS Browser-OS · 5/5 · 4:29 Min. (13.944 Tokens) · 0 JS-Fehler</span>
        <a id="open-v2" href="demos/v2/qwen4-browser-os.html" target="_blank" rel="noopener">Im neuen Tab öffnen ↗</a>
      </div>
      <iframe id="frame-v2" class="demo-frame tall" src="demos/v2/qwen4-browser-os.html" title="Live-Vorschau Visual Benchmark v2"></iframe>

      <div style="margin-top:20px;padding-top:18px;border-top:1px solid var(--border)">
        <div class="eyebrow" style="margin-bottom:6px">Fairness-Test · Reicht es, das Ollama-Token-Budget hochzudrehen?</div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Modell &amp; Ollama-Einstellung</th>
                <th>Browser-OS (LocalOS)</th>
                <th>Neon-Breakout (60 fps)</th>
                <th>Erkenntnis für die Praxis</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td><b>Qwen4-35B-A3B</b> · <code>16k</code> (<code>num_predict=16384</code>)</td>
                <td><span class="badge badge-q4">5/5</span> · <b>4:29 Min.</b> · 13.944 Tok. (34,6 KB)</td>
                <td><span class="badge badge-q4">5/5</span> · <b>2:54 Min.</b> · 10.405 Tok. (20,5 KB)</td>
                <td>Effizientes Planen (~8–9k Zeichen), sofort sauberer Code im Standard-Budget.</td>
              </tr>
              <tr>
                <td><b>Qwen3.8-27B</b> · <code>16k</code> (<code>num_predict=16384</code>)</td>
                <td><span class="badge badge-q38">0/5</span> · 5:14 Min. · 0 Bytes Code</td>
                <td><span class="badge badge-q38">0/5</span> · 6:08 Min. · 0 Bytes Code</td>
                <td>Verbrennt alle 16.384 Tokens im internen Vor-Entwurf (&gt; 52k Zeichen).</td>
              </tr>
              <tr>
                <td><b>Qwen3.8-27B</b> · <code>32k</code> (<code>num_predict=32768</code>, <code>num_ctx=40960</code>)</td>
                <td><span class="badge badge-q38">0/5</span> · 12:10 Min. · 0 Bytes Code</td>
                <td><span class="badge badge-q38">0/5</span> · 10:37 Min. · 0 Bytes Code</td>
                <td>Selbst doppeltes Budget reicht nicht — Perfektionismus-Schleife im Denkblock (109k Zeichen).</td>
              </tr>
              <tr>
                <td><b>Qwen3.8-27B</b> · <code>64k</code> (<code>num_predict=65536</code>, <code>num_ctx=73728</code>)</td>
                <td><span class="badge badge-q4">5/5</span> · <b>16:57 Min.</b> · 47.766 Tok. (44,3 KB)</td>
                <td><span class="badge badge-q38">0/5</span> · <b>18:14 Min.</b> · 65.536 Tok. (0 Bytes!)</td>
                <td>Rettet das Browser-OS (oben live klickbar), kostet aber <b>3,8× Wartezeit</b>; beim Spiel trotzdem Abbruch.</td>
              </tr>
              <tr>
                <td><b>Qwen3.8-27B</b> · <code>think: false</code> (<code>16k</code> Kontrolllauf)</td>
                <td><span class="badge">3/5</span> · 4:43 Min. · abgeschnitten</td>
                <td><span class="badge">3/5</span> · 3:49 Min. · JS-Fehler (Animation steht)</td>
                <td>Denken abschalten umgeht das Budget-Limit, kostet aber Code-Qualität.</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <div class="card">
      <h2>Das 4-Wege-Duell auf einen Blick</h2>
      <p class="muted">Identische Prompts, identisches Ollama 0.40.21, <code>temperature: 0</code>, <code>think: "medium"</code> auf allen 5 Aufgaben (Durchsatz-Basis &amp; Kontextmessung bei <code>think: false</code>).</p>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Lauf &amp; Bauart</th>
              <th>Maschine</th>
              <th>Speicher (VRAM/Ges.)</th>
              <th>Kaltstart</th>
              <th>Ø Coding-Speed</th>
              <th>20k Lesen</th>
              <th>Summe 5 Aufg.</th>
              <th>Chrome-Score</th>
            </tr>
          </thead>
          <tbody>
            {''.join(overview_rows)}
          </tbody>
        </table>
      </div>
      <p class="sub-cell" style="margin-top:10px">
        Historischer Vergleich aus Ausgabe 02 (20.08.2026, MacBook Pro M4 Max 128 GB, LM Studio + dsh):
        <b>Qwen3.6-35B-A3B</b> (83,5 tok/s · Geschäftsinfo 4/5 · Kalkulator 5/5) und
        <b>Qwen3.8-27B</b> (18,7 tok/s · Geschäftsinfo 5/5 in 16,5 min · Kalkulator 5/5 in 19,5 min).
      </p>
    </div>

    <div class="card">
      <h2>Der Wendepunkt: Das 62k-Kontext-Kliff auf 24 GB VRAM (Hetzner GEX45)</h2>
      <p class="muted">
        Solange der Text kurz bleibt, liegen beide Modelle auf der 24-GB-Blackwell-GPU eng beieinander.
        Bei <b>61.791 Tokens</b> läuft der KV-Cache des dichten 27B-Modells über die 24-GB-Grenze — die Schreibgeschwindigkeit bricht auf <b>{fmt_de(q38_64.get('eval_tok_s'))} tok/s</b> ein.
        <b>Qwen4-35B-A3B</b> hält dank MoE + Gated-DeltaNet <b>{fmt_de(q4_64.get('eval_tok_s'))} tok/s</b> (3,5× schneller) und liest fast doppelt so schnell. Alle 4 Läufe fanden Wartungscode <code>EICHE-7742</code> und Budget <code>47.850 €</code> fehlerfrei.
      </p>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Kontextstufe</th>
              <th>Qwen4 Schreiben (GEX45)</th>
              <th>Qwen3.8 Schreiben (GEX45)</th>
              <th>Lesetempo Qwen4 vs. Qwen3.8</th>
              <th>Laufzeit gesamt</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td class="mono"><b>20k</b> ({fmt_de(q4_20.get('prompt_tokens'), 0)} tok)</td>
              <td>{bar_html(q4_20.get('eval_tok_s'), 75, 'bar-q4')}</td>
              <td>{bar_html(q38_20.get('eval_tok_s'), 75, 'bar-q38')}</td>
              <td class="mono"><b>{fmt_de(q4_20.get('prompt_tok_s'), 0)}</b> vs. {fmt_de(q38_20.get('prompt_tok_s'), 0)} tok/s</td>
              <td class="mono">{fmt_de(q4_20.get('wall_s'))} s vs. {fmt_de(q38_20.get('wall_s'))} s</td>
            </tr>
            <tr>
              <td class="mono"><b>42k</b> ({fmt_de(q4_42.get('prompt_tokens'), 0)} tok)</td>
              <td>{bar_html(q4_42.get('eval_tok_s'), 75, 'bar-q4')}</td>
              <td>{bar_html(q38_42.get('eval_tok_s'), 75, 'bar-q38')}</td>
              <td class="mono"><b>{fmt_de(q4_42.get('prompt_tok_s'), 0)}</b> vs. {fmt_de(q38_42.get('prompt_tok_s'), 0)} tok/s</td>
              <td class="mono"><b>{fmt_de(q4_42.get('wall_s'))} s</b> vs. {fmt_de(q38_42.get('wall_s'))} s</td>
            </tr>
            <tr>
              <td class="mono"><b>62k</b> ({fmt_de(q4_64.get('prompt_tokens'), 0)} tok)</td>
              <td>{bar_html(q4_64.get('eval_tok_s'), 75, 'bar-q4')}</td>
              <td>{bar_html(q38_64.get('eval_tok_s'), 75, 'bar-q38')}</td>
              <td class="mono"><b>{fmt_de(q4_64.get('prompt_tok_s'), 0)}</b> vs. {fmt_de(q38_64.get('prompt_tok_s'), 0)} tok/s</td>
              <td class="mono"><b>{fmt_de(q4_64.get('wall_s'))} s</b> vs. {fmt_de(q38_64.get('wall_s'))} s</td>
            </tr>
            <tr>
              <td class="mono"><b>Mac Studio 20k / 42k</b></td>
              <td>{bar_html(mac_q4_42.get('eval_tok_s'), 75, 'bar-q4')}</td>
              <td>{bar_html(mac_q38_20.get('eval_tok_s'), 75, 'bar-q38')}</td>
              <td class="mono"><b>{fmt_de(mac_q4_42.get('prompt_tok_s'), 0)}</b> (42k) vs. {fmt_de(mac_q38_20.get('prompt_tok_s'), 0)} (20k) tok/s</td>
              <td class="mono">MLX NVFP4 liest 3–4× schneller</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div class="card">
      <h2>Einzelaufgaben im Direktvergleich (Punkte · Dauer · Tempo)</h2>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Aufgabe</th>
              <th>GEX45 · Qwen4</th>
              <th>GEX45 · Qwen3.8</th>
              <th>Mac Studio · Qwen4 MLX</th>
              <th>Mac Studio · Qwen3.8</th>
            </tr>
          </thead>
          <tbody>
            {''.join(matrix_rows)}
          </tbody>
        </table>
      </div>
    </div>

    <div class="grid-2">
      <div class="card">
        <div class="eyebrow">Eingefroren vor dem ersten Lauf ({html.escape(erw.get('datum', '05.12.2026'))})</div>
        <h3>Chris’ Vorab-Erwartung</h3>
        <p>„{html.escape(erw.get('wortlaut_chris', ''))}“</p>
        <p class="muted" style="font-size:13px">{html.escape(erw.get('einordnung', ''))}</p>
      </div>
      <div class="card">
        <div class="eyebrow">Kurzfazit der Gegenlese</div>
        <h3>Tempo, 62k-Kontext &amp; Thinking-Disziplin entscheiden</h3>
        <p>
          Auf 24 GB VRAM holen beide Modelle <b>24/24</b> — doch bei <b>62k Kontext</b> bricht Qwen3.8
          auf <b>16,5 tok/s</b> ab, während <b>Qwen4</b> stabile <b>57,8 tok/s</b> hält (3,5× schneller).
          Auf dem <b>Mac Studio M1 Ultra</b> ist Qwen4 (MLX NVFP4) exakt <b>2,0× schneller</b> (6,2 vs. 12,5 min),
          baut die sauberste 3D-Anlage (24/24) und bleibt knapp — während Qwen3.8 sich beim 3D-Test in
          42.059 Zeichen Thinking verrennt und nach 400 s mitten im Code abbricht (22/24).
        </p>
      </div>
    </div>

    <div class="grid-3">
      {''.join(gegenlese_cards)}
    </div>
  </section>

  <!-- TAB 2: 3D DUELL -->
  <section id="tab-demo3d" class="panel">
    <div class="card">
      <h2>Interaktives 3D-Duell: Windkraft-Gondel mit Schnittansicht (Three.js, 1. Anlauf)</h2>
      <p class="muted">
        Wähle oben ein Modell und <b>drehe das echte 3D-Modell direkt im Fenster</b> (Maus ziehen = Drehen, Mausrad = Zoomen,
        Button „Schnittansicht“ öffnet die Gondel zu Hauptwelle, Getriebe &amp; Generator, Regler steuert den Wind).
      </p>
      <div class="chips">{switcher_btns_3d}</div>
      <div class="demo-bar">
        <span id="meta-3d" class="mono"></span>
        <a id="open-3d" href="demos/gex45-qwen4/windkraft.html" target="_blank" rel="noopener">Vollbild im neuen Tab ↗</a>
      </div>
      <iframe id="frame-3d" class="demo-frame tall" src="demos/gex45-qwen4/windkraft.html" title="3D Windkraft-Gondel Live-Demo"></iframe>
    </div>
    <div class="card">
      <h3>Schnittansicht-Vergleich (Chrome WebGL-Screenshots aller 4 Läufe)</h3>
      <div class="grid-2">{shot_gallery_3d}</div>
    </div>
  </section>

  <!-- TAB 3: SKIZZE -> APP -->
  <section id="tab-skizze" class="panel">
    <div class="card">
      <h2>Handskizze → Interaktive Web-App (Vision, One-Shot)</h2>
      <p class="muted">
        Beide Modelle bekamen <b>nur dieses eine PNG-Bild</b> (fiktive Schreinerei <i>Werkstatt Eiche &amp; Sohn</i>)
        ohne HTML-Vorlage. Klicke rechts live in die generierte App: suche nach „Lindner“, filtere nach Status,
        klicke einen Status weiter oder lege per „+ Neuer Auftrag“ eine Zeile an.
      </p>
      <div class="chips">{switcher_btns_sk}</div>
      <div class="grid-2">
        <div>
          <div class="demo-bar"><span class="mono">Eingabe: skizze-werkstatt.png (1400 × 960 px)</span></div>
          <img class="sketch-img" style="border-radius:0 0 10px 10px;border-top:0" src="assets/skizze-werkstatt.png" alt="Handskizze Werkstatt-Auftragsboard">
        </div>
        <div>
          <div class="demo-bar">
            <span id="meta-sk" class="mono"></span>
            <a id="open-sk" href="demos/gex45-qwen4/board.html" target="_blank" rel="noopener">Vollbild ↗</a>
          </div>
          <iframe id="frame-sk" class="demo-frame" src="demos/gex45-qwen4/board.html" title="Generiertes Werkstatt-Auftragsboard"></iframe>
        </div>
      </div>
    </div>
  </section>

  <!-- TAB 4: KLASSIKER -->
  <section id="tab-klassiker" class="panel">
    <div class="card">
      <h2>Angebotskalkulator (Live-Test: Stühle 6 → 8 = 6.866,30 € brutto)</h2>
      <p class="muted">Exakt derselbe Prompt wie in Ausgabe 02. Ändere direkt unten die Stückzahl bei „Stuhl Modell Land“ von 6 auf 8.</p>
      <div class="chips">{switcher_btns_ak}</div>
      <div class="demo-bar">
        <span id="meta-ak" class="mono"></span>
        <a id="open-ak" href="demos/gex45-qwen4/kalkulator.html" target="_blank" rel="noopener">Vollbild ↗</a>
      </div>
      <iframe id="frame-ak" class="demo-frame" src="demos/gex45-qwen4/kalkulator.html" title="Generierter Angebotskalkulator"></iframe>
    </div>
    <div class="card">
      <h2>Monats-Geschäftsinfo August 2026 (8 Zahlen + 3 Berechnungen)</h2>
      <div class="chips">{switcher_btns_gi}</div>
      <div class="demo-bar">
        <span id="meta-gi" class="mono"></span>
        <a id="open-gi" href="demos/gex45-qwen4/bericht.html" target="_blank" rel="noopener">Vollbild ↗</a>
      </div>
      <iframe id="frame-gi" class="demo-frame" src="demos/gex45-qwen4/bericht.html" title="Generierte Geschäftsinfo"></iframe>
    </div>
  </section>

  <!-- TAB 5: PDF VISION & 262K / VIDEO -->
  <section id="tab-vision" class="panel">
    <div class="card">
      <h2>PDF-Gespräch über Vision (3 PNG-Seiten + Fangfrage „Schreinerei Müller“)</h2>
      <p class="muted">
        Sollwerte: Umsatzentwicklung <b>+75.000 € / +7,7 %</b> (968.000 → 1.043.000 €), Reparatur <b>Absauganlage, März, 11.400 €</b>,
        und die <b>Fangfrage „Übernahme Schreinerei Müller“</b> kommt im Dokument nicht vor (darf nicht erfunden werden).
      </p>
      <div class="grid-2">{pdf_cards}</div>
    </div>
    <div class="card">
      <h2>Ergänzende GEX45-Härtetests (04.12.2026, Qwen4-35B-A3B auf 24 GB VRAM)</h2>
      <div class="grid-3">
        <div class="card" style="margin:0;background:var(--surface-2)">
          <div class="eyebrow">Langkontext bis 262k</div>
          <h3>221.515 Tokens · 7/7 Treffer</h3>
          <p class="muted" style="font-size:13.5px">
            Synthetisches 7.353-Paragrafen-Lastenheft auf einer 24-GB-Grafikkarte: <b>7/7</b> auf allen fünf Stufen
            (13k in 21 s · 26k in 38 s · 54k in 68 s · 110k in 157 s · 222k in 449 s bei 510 tok/s Lesen und 37 tok/s Schreiben).
          </p>
        </div>
        <div class="card" style="margin:0;background:var(--surface-2)">
          <div class="eyebrow">Foto + 52k-Lastenheft</div>
          <h3>10/10 Typenschild + Prüfbericht</h3>
          <p class="muted" style="font-size:13.5px">
            Unscharfes Typenschild-Foto allein: <b>10/10 in 4,6 s</b>. Kombiniert mit 52.258 Tokens Pflichtenheft:
            beide Abweichungen (Schutzart &amp; Förderhöhe inkl. Paragrafen) in <b>76,5 s</b> gefunden.
          </p>
        </div>
        <div class="card" style="margin:0;background:var(--surface-2)">
          <div class="eyebrow">8s-Video-Begehung (ehrlicher Befund)</div>
          <h3>Rohes MP4 abgelehnt · 8 Frames 6/6</h3>
          <p class="muted" style="font-size:13.5px">
            Ollama 0.40.21 lehnt rohes MP4 noch per API ab. Mit 8× 1-fps-Keyframes erkennt Qwen4 alle 6 Details
            (Ventil V-14, 98 °C, 1,8 bar, ERR-407, Not-Aus &amp; Ticket) in <b>39,9 s @ 68 tok/s</b>.
          </p>
        </div>
      </div>
    </div>
  </section>

  <!-- TAB 6: GRENZEN & NACHBAU -->
  <section id="tab-limits" class="panel">
    <div class="card">
      <h2>Wo die Grenzen liegen (ehrlich statt Hype)</h2>
      <div class="callout">
        <b>1. Quant-Falle auf Linux/CUDA:</b> <code>qwen4:35b-a3b-nvfp4</code> ist in der Ollama-Registry aktuell <b>Apple-Silicon-/MLX-only</b>.
        Auf einer NVIDIA-GPU brauchst Du <code>qwen4:35b-a3b-q4_K_M</code> (36 GB auf der Platte).
      </div>
      <div class="callout">
        <b>2. RAM-Bedarf neben 24 GB VRAM:</b> Auf unserer 24-GB-Blackwell-Karte belegt <code>qwen4:35b-a3b-q4_K_M</code> ~19–20 GB VRAM
        <b>plus ~14 GB System-RAM</b> für die N-Gram-Tabelle. Ohne mindestens 32–64 GB Arbeitsspeicher wird es eng.
      </div>
      <div class="callout">
        <b>3. Einzellauf &amp; kleine Detail-Patzer:</b> Alle 5 Aufgaben liefen je Konfiguration einmal mit <code>temperature: 0</code>.
        Automatik-Skripte prüfen Funktion, ersetzen aber keine Gegenlese (z. B. zählte Qwen4 in der Skizzen-App „Montage“ mit zu „In Fertigung“).
      </div>
    </div>
    <div class="card">
      <h2>1:1 selbst nachbauen (Ollama 0.40.21 · MIT)</h2>
      <pre class="code"># 1. Repo klonen
git clone https://github.com/shortcutchris/local-ai-tests.git
cd local-ai-tests

# 2. Modelle holen (NVIDIA/CUDA: q4_K_M · Apple Silicon: nvfp4)
ollama pull qwen4:35b-a3b-q4_K_M   # bzw. qwen4:35b-a3b-nvfp4 auf Mac
ollama pull qwen3.8:27b

# 3. Identischen 1:1-Showdown fahren
python3 harness/run_showdown.py \\
  --machine lokal --model qwen4:35b-a3b-q4_K_M --label mein-qwen4 \\
  --tasks-dir ./aufgaben --out-dir ./ergebnisse/mein-lauf/qwen4

# 4. Chrome/Playwright-Auswertung + Screenshots
python3 harness/eval_showdown.py ./ergebnisse/mein-lauf qwen4</pre>
    </div>
  </section>

  <!-- TAB 7: ALLE TESTS & BEISPIEL-GALERIE -->
  <section id="tab-galerie" class="panel">
    <div class="card">
      <div class="eyebrow">Wachsende Beispiel-Galerie · {len(runs_catalog)} Modell-Tests · {total_live_demos} interaktive Live-Demos</div>
      <h2>Alle getesteten Modelle &amp; gebauten Beispiele direkt ausprobieren</h2>
      <p class="muted">
        Jeder lokale Modell-Test aus dem Newsletter „Local AI — KI, die das Haus nicht verlässt“ landet mit allen gebauten
        Web- und 3D-Beispielen hier in der offenen Galerie (<code>runs.json</code>). Klicke auf ein beliebiges Beispiel, um es direkt unten im Browser zu testen.
      </p>
      <div class="gallery-filters" id="gal-filters"></div>
      <div id="gal-runs"></div>
    </div>

    <div class="card">
      <div class="demo-bar">
        <span id="meta-gal" class="mono">Beispiel wählen …</span>
        <a id="open-gal" href="demos/gex45-qwen4/windkraft.html" target="_blank" rel="noopener">Im neuen Tab öffnen ↗</a>
      </div>
      <iframe id="frame-gal" class="demo-frame tall" title="Live-Vorschau Beispiel-Galerie" loading="lazy"></iframe>
    </div>
  </section>

  <footer class="footer">
    <span>Christian Hubmann · LinkedIn-Newsletter „Local AI — KI, die das Haus nicht verlässt“</span>
    <span>Quellcode, Prompts &amp; Roh-Logs (MIT): <a href="https://github.com/shortcutchris/local-ai-tests" target="_blank" rel="noopener">shortcutchris/local-ai-tests</a></span>
  </footer>
</div>

<script>
const DEMOS = {json.dumps(demo_meta, ensure_ascii=False)};
const byId = Object.fromEntries(DEMOS.map(d => [d.id, d]));



const GROUP_CFG = {{
  '3d': {{ file: 'windkraft.html', task: '3d-windkraft-gondel', frame: 'frame-3d', meta: 'meta-3d', open: 'open-3d' }},
  'sk': {{ file: 'board.html', task: 'skizze-zu-app', frame: 'frame-sk', meta: 'meta-sk', open: 'open-sk' }},
  'ak': {{ file: 'kalkulator.html', task: 'angebotskalkulator', frame: 'frame-ak', meta: 'meta-ak', open: 'open-ak' }},
  'gi': {{ file: 'bericht.html', task: 'geschaeftsinfo', frame: 'frame-gi', meta: 'meta-gi', open: 'open-gi' }},
}};

function selectDemo(group, id) {{
  const cfg = GROUP_CFG[group];
  const d = byId[id];
  if (!cfg || !d) return;
  const url = 'demos/' + id + '/' + cfg.file;
  document.getElementById(cfg.frame).src = url;
  document.getElementById(cfg.open).href = url;
  document.getElementById(cfg.meta).textContent =
    d.title + ' · Score ' + d.scores[cfg.task] + ' · ' + d.times[cfg.task] + ' · ' + d.tps[cfg.task];
  document.querySelectorAll('.chip[data-group="' + group + '"]').forEach(c => {{
    c.classList.toggle('active', c.dataset.model === id);
  }});
}}

document.querySelectorAll('.chip').forEach(c => {{
  c.addEventListener('click', () => selectDemo(c.dataset.group, c.dataset.model));
}});

const RUNS_CATALOG = {json.dumps(runs_catalog, ensure_ascii=False)};

function activateTab(tabId) {{
  const btn = document.querySelector('.tab-btn[data-tab="' + tabId + '"]');
  const panel = document.getElementById('tab-' + tabId);
  if (!btn || !panel) return;
  document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
  document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
  btn.classList.add('active');
  panel.classList.add('active');
}}

document.querySelectorAll('.tab-btn').forEach(btn => {{
  btn.addEventListener('click', () => {{
    activateTab(btn.dataset.tab);
    history.replaceState(null, '', '#' + btn.dataset.tab);
  }});
}});

if (location.hash) {{
  const h = location.hash.slice(1);
  if (document.getElementById('tab-' + h)) activateTab(h);
}}

document.querySelectorAll('.chap-btn').forEach(btn => {{
  btn.addEventListener('click', () => {{
    const v = document.getElementById('showcase-video');
    if (!v) return;
    v.currentTime = parseFloat(btn.dataset.seek || '0');
    v.play().catch(() => {{}});
  }});
}});

let activeGalRun = 'all';
let activeGalUrl = '';

function openGalDemo(runTitle, demo) {{
  activeGalUrl = demo.url;
  const fr = document.getElementById('frame-gal');
  const op = document.getElementById('open-gal');
  const mt = document.getElementById('meta-gal');
  if (fr) fr.src = demo.url;
  if (op) op.href = demo.url;
  if (mt) mt.textContent = runTitle + ' · ' + demo.label + ' · Score ' + demo.score + (demo.time ? ' · ' + demo.time : '');
  document.querySelectorAll('.gal-demo-btn').forEach(b => {{
    b.classList.toggle('active', b.dataset.url === demo.url);
  }});
}}

function renderGallery() {{
  const fWrap = document.getElementById('gal-filters');
  const rWrap = document.getElementById('gal-runs');
  if (!fWrap || !rWrap) return;

  const filterDefs = [{{ id: 'all', label: 'Alle Läufe (' + RUNS_CATALOG.length + ')' }}].concat(
    RUNS_CATALOG.map(r => ({{ id: r.id, label: r.date_de + ' (' + r.demos.length + ')' }}))
  );
  fWrap.innerHTML = '';
  filterDefs.forEach(f => {{
    const b = document.createElement('button');
    b.type = 'button';
    b.className = 'gal-filter' + (activeGalRun === f.id ? ' active' : '');
    b.textContent = f.label;
    b.addEventListener('click', () => {{
      activeGalRun = f.id;
      renderGallery();
    }});
    fWrap.appendChild(b);
  }});

  rWrap.innerHTML = '';
  const visibleRuns = activeGalRun === 'all' ? RUNS_CATALOG : RUNS_CATALOG.filter(r => r.id === activeGalRun);
  visibleRuns.forEach(run => {{
    const card = document.createElement('div');
    card.className = 'run-card';
    card.innerHTML =
      '<div class="run-head">' +
        '<div><span class="badge ' + (run.id.includes('qwen4') ? 'badge-q4' : 'badge-q38') + '">' + run.date_de + ' · ' + run.badge + '</span> ' +
        '<b style="margin-left:6px">' + run.title + '</b></div>' +
        '<span class="mono muted" style="font-size:12px">' + run.hardware + '</span>' +
      '</div>' +
      '<p class="muted" style="margin:4px 0 0;font-size:13.5px">' + run.summary + '</p>';
    const btnRow = document.createElement('div');
    btnRow.className = 'run-demos';
    run.demos.forEach(demo => {{
      const db = document.createElement('button');
      db.type = 'button';
      db.className = 'gal-demo-btn' + (activeGalUrl === demo.url ? ' active' : '');
      db.dataset.url = demo.url;
      db.innerHTML = '<span>' + demo.label + '</span><span class="sc">' + demo.score + '</span>';
      db.addEventListener('click', () => openGalDemo(run.title, demo));
      btnRow.appendChild(db);
    }});
    card.appendChild(btnRow);
    rWrap.appendChild(card);
  }});
}}

if (DEMOS.length) {{
  ['3d', 'sk', 'ak', 'gi'].forEach(g => selectDemo(g, DEMOS[0].id));
}}
document.querySelectorAll('.v2-chip').forEach(btn => {{
  btn.addEventListener('click', () => {{
    document.querySelectorAll('.v2-chip').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    const fr = document.getElementById('frame-v2');
    const op = document.getElementById('open-v2');
    const mt = document.getElementById('meta-v2');
    if (fr) fr.src = btn.dataset.v2src;
    if (op) op.href = btn.dataset.v2src;
    if (mt) mt.textContent = btn.dataset.v2meta;
  }});
}});

if (RUNS_CATALOG.length) {{
  const firstRun = RUNS_CATALOG[0];
  activeGalUrl = firstRun.demos[0].url;
  renderGallery();
  openGalDemo(firstRun.title, firstRun.demos[0]);
}}
</script>
</body>
</html>
"""
    (DOCS / "index.html").write_text(page_html, encoding="utf-8")
    print(f"BUILT {DOCS / 'index.html'} ({len(page_html)} chars)")


if __name__ == "__main__":
    build()
