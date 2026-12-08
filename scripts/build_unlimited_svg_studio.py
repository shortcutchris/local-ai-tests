#!/usr/bin/env python3
"""Unified Pro SVG Vector Studio builder for BOTH:
  1. Public GitHub Pages 3-case demo: docs/demos/v2/unlimited-svg-gex45.html
  2. Live GEX45 cdbLAB single-upload module: generated studio_html.py (--emit-gex45 <path>)

Features:
  - Direct SVG DOM editing: click any shape, <use>, <text>, or semantic <g> group
  - Multi-select (Shift+Click + Marquee drag on canvas) & group-move
  - 8-handle bounding box scale + top rotation knob + arrow-key nudge
  - Interactive Rulers (top + left) with live cursor tracking & drag-out cyan Guide lines
  - Magnetic Smart Alignment Guides (edges, centers, user guides; Alt bypasses snap)
  - 6 Align + 2 Distribute actions (Links/Mitte H/Rechts/Oben/Mitte V/Unten + Horiz./Vert. verteilen)
  - Laptop Trackpad Pinch-to-Zoom (wheel+ctrlKey & Safari gesture events) anchored under cursor + Space-Pan
  - Inspector (X/Y, Scale, Rotation, Fill, Stroke, Width, Opacity, Text/Font) + Elemente + Texte tabs
  - Duplicate (Cmd/Ctrl+D), Z-order, Hide, Delete, Undo/Redo (Cmd/Ctrl+Z), Clean W3C SVG export
"""
import argparse
import json
import re
from pathlib import Path

REPO = Path("/Users/zeigewasgmbh/Developer/local-ai-tests")
TARGET_DEMO = REPO / "docs/demos/v2/unlimited-svg-gex45.html"

# Clean offline Phosphor-inspired "CH Duotone" icon registry (24x24 geometric grid, 0 CDN deps)
# Secondary .ph-duo fills remain opacity:0 in neutral/inactive ("regular") state and illuminate to
# opacity:.22 in .active, :hover, or .ph-duotone ("duotone") state per DESIGN.md.
PH_ICONS = {
    "crosshair": '<circle class="ph-duo" cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="8"/><path d="M12 2.5V5.5M12 18.5V21.5M2.5 12H5.5M18.5 12H21.5"/><circle cx="12" cy="12" r="1.4" fill="currentColor" stroke="none"/>',
    "upload": '<path class="ph-duo" d="M5 15h14v4a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1z"/><path d="M12 15V4M8 8l4-4 4 4M4.5 15v3.5A1.5 1.5 0 0 0 6 20h12a1.5 1.5 0 0 0 1.5-1.5V15"/>',
    "download": '<path class="ph-duo" d="M5 15h14v4a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1z"/><path d="M12 4v11M8 11l4 4 4-4M4.5 15v3.5A1.5 1.5 0 0 0 6 20h12a1.5 1.5 0 0 0 1.5-1.5V15"/>',
    "sidebar": '<rect class="ph-duo" x="15" y="4.5" width="5.5" height="15" rx="1.5"/><rect x="3.5" y="4.5" width="17" height="15" rx="2.2"/><path d="M15 4.5v15"/>',
    "undo": '<path d="M8.5 7.5H4V12"/><path d="M4.5 11.2A7.5 7.5 0 0 1 19.5 14"/>',
    "redo": '<path d="M15.5 7.5H20V12"/><path d="M19.5 11.2A7.5 7.5 0 0 0 4.5 14"/>',
    "reset": '<path d="M4.5 9.5V4.5M4.5 9.5H9.5"/><path d="M5.2 9.5A7.5 7.5 0 1 1 5 14.5"/>',
    "ruler": '<rect class="ph-duo" x="3.5" y="7" width="17" height="10" rx="2"/><rect x="3.5" y="7" width="17" height="10" rx="2"/><path d="M8 7v3.8M12 7v2.6M16 7v3.8"/>',
    "magnet": '<path class="ph-duo" d="M6 4.5h3.5V11a2.5 2.5 0 0 0 5 0V4.5H18V11a6 6 0 0 1-12 0z"/><path d="M6 4.5V11a6 6 0 0 0 12 0V4.5h-3.5V11a2.5 2.5 0 0 1-5 0V4.5zM6 8.5h3.5M14.5 8.5H18"/>',
    "vector": '<path class="ph-duo" d="M4.5 17.5C4.5 11.5 8 7.5 12 7.5s7.5 4 7.5 10z"/><path d="M4.5 17.5C4.5 11.5 8 7.5 12 7.5s7.5 4 7.5 10M5.5 7.5h13"/><circle cx="12" cy="7.5" r="1.8" fill="currentColor" stroke="none"/><circle cx="4.5" cy="17.5" r="1.6"/><circle cx="19.5" cy="17.5" r="1.6"/>',
    "play": '<path class="ph-duo" d="M7.5 5.8a1 1 0 0 1 1.5-.86l9.8 6.2a1 1 0 0 1 0 1.72l-9.8 6.2a1 1 0 0 1-1.5-.86z"/><path d="M7.5 5.8a1 1 0 0 1 1.5-.86l9.8 6.2a1 1 0 0 1 0 1.72l-9.8 6.2a1 1 0 0 1-1.5-.86z"/>',
    "stop": '<rect class="ph-duo" x="6" y="6" width="12" height="12" rx="2"/><rect x="6" y="6" width="12" height="12" rx="2"/>',
    "copy": '<rect class="ph-duo" x="8.5" y="8.5" width="11" height="11" rx="2"/><rect x="8.5" y="8.5" width="11" height="11" rx="2"/><path d="M15.5 8.5V6.5a2 2 0 0 0-2-2h-7a2 2 0 0 0-2 2v7a2 2 0 0 0 2 2h2"/>',
    "check": '<path d="M5 12.5l4.6 4.6L19.2 7.5"/>',
    "x": '<path d="M6 6l12 12M18 6L6 18"/>',
    "lock": '<rect class="ph-duo" x="5" y="10.5" width="14" height="9.5" rx="2"/><rect x="5" y="10.5" width="14" height="9.5" rx="2"/><path d="M8.5 10.5V7.5a3.5 3.5 0 0 1 7 0v3"/>',
    "hand": '<path class="ph-duo" d="M8 12h9v2.5a5.5 5.5 0 0 1-10.3 2.7L4.8 13.5 8 12z"/><path d="M8 13V6.8a1.4 1.4 0 0 1 2.8 0V11M10.8 10.5V5.2a1.4 1.4 0 0 1 2.8 0v5.5M13.6 11V7a1.4 1.4 0 0 1 2.8 0v7a5.6 5.6 0 0 1-10.6 2.5l-1.5-3.1a1.3 1.3 0 0 1 2.2-1.4L8 13"/>',
    "minus": '<path d="M5 12h14"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "expand": '<path d="M15 4.5h4.5V9M9 4.5H4.5V9M15 19.5h4.5V15M9 19.5H4.5V15"/>',
    "compress": '<path d="M19.5 9H15V4.5M4.5 9H9V4.5M19.5 15H15v4.5M4.5 15H9v4.5"/>',
    "rect": '<rect class="ph-duo" x="3.5" y="5.5" width="17" height="13" rx="2"/><rect x="3.5" y="5.5" width="17" height="13" rx="2"/>',
    "circle": '<circle class="ph-duo" cx="12" cy="12" r="7.5"/><circle cx="12" cy="12" r="7.5"/>',
    "line": '<path d="M6.3 17.7L17.7 6.3"/><circle cx="5" cy="19" r="1.8"/><circle cx="19" cy="5" r="1.8"/>',
    "arrow": '<path d="M6 18L18 6M10 6h8v8"/>',
    "textT": '<path d="M5.5 7.5V5.5h13v2M12 5.5v13M9 18.5h6"/>',
    "sliders": '<circle class="ph-duo" cx="9.5" cy="7.5" r="2.3"/><circle class="ph-duo" cx="15" cy="16.5" r="2.3"/><path d="M4 7.5h3.2M11.8 7.5H20M4 16.5h8.7M17.3 16.5H20"/><circle cx="9.5" cy="7.5" r="2.3"/><circle cx="15" cy="16.5" r="2.3"/>',
    "stack": '<path class="ph-duo" d="M12 4l8 4.3L12 12.6 4 8.3z"/><path d="M12 4l8 4.3L12 12.6 4 8.3zM4 12.2l8 4.3 8-4.3M4 16l8 4.3 8-4.3"/>',
    "sparkle": '<path class="ph-duo" d="M12 3.2l2.1 6.7 6.7 2.1-6.7 2.1L12 20.8l-2.1-6.7L3.2 12l6.7-2.1z"/><path d="M12 3.2l2.1 6.7 6.7 2.1-6.7 2.1L12 20.8l-2.1-6.7L3.2 12l6.7-2.1z"/>',
    "eye": '<path class="ph-duo" d="M2.5 12S6 6 12 6s9.5 6 9.5 6-3.5 6-9.5 6-9.5-6-9.5-6z"/><path d="M2.5 12S6 6 12 6s9.5 6 9.5 6-3.5 6-9.5 6-9.5-6-9.5-6z"/><circle cx="12" cy="12" r="2.8"/>',
    "eyeOff": '<path d="M3.5 3.5l17 17M10.4 6.2A9.6 9.6 0 0 1 12 6c6 0 9.5 6 9.5 6a16 16 0 0 1-3.3 3.9M6.7 7.6A15.4 15.4 0 0 0 2.5 12s3.5 6 9.5 6a9.6 9.6 0 0 0 3.7-.7"/>',
    "trash": '<path class="ph-duo" d="M6.5 7h11l-.9 12a1.4 1.4 0 0 1-1.4 1.3H8.8A1.4 1.4 0 0 1 7.4 19z"/><path d="M4.5 7h15M9.5 7V5a1 1 0 0 1 1-1h3a1 1 0 0 1 1 1v2M6.5 7l.9 12a1.4 1.4 0 0 0 1.4 1.3h6.4a1.4 1.4 0 0 0 1.4-1.3l.9-12M10 11v5M14 11v5"/>',
    "crop": '<rect class="ph-duo" x="7" y="7" width="10" height="10" rx="1"/><path d="M7 3v12a2 2 0 0 0 2 2h12M3 7h12a2 2 0 0 1 2 2v12"/>',
    "filePdf": '<path class="ph-duo" d="M6 3.5h8l4 4v13H6z"/><path d="M6 3.5h8l4 4v13H6zM14 3.5v4h4M9 12.5h6M9 16h4"/>',
    "image": '<rect class="ph-duo" x="3.5" y="4.5" width="17" height="15" rx="2.5"/><rect x="3.5" y="4.5" width="17" height="15" rx="2.5"/><path d="M3.5 16l4.8-4.8a1.2 1.2 0 0 1 1.7 0L14 15.2l2.3-2.3a1.2 1.2 0 0 1 1.7 0l2.5 2.6"/><circle cx="15.5" cy="9" r="1.4" fill="currentColor" stroke="none"/>',
    "rotateCw": '<path d="M19.5 9.5V4.5M19.5 9.5h-5"/><path d="M18.8 9.5A7.5 7.5 0 1 0 19 14.5"/>',
    "cpu": '<rect class="ph-duo" x="6.5" y="6.5" width="11" height="11" rx="2"/><rect x="6.5" y="6.5" width="11" height="11" rx="2"/><rect x="10" y="10" width="4" height="4" rx=".6"/><path d="M9.5 3.5v3M14.5 3.5v3M9.5 17.5v3M14.5 17.5v3M3.5 9.5h3M3.5 14.5h3M17.5 9.5h3M17.5 14.5h3"/>',
    "activity": '<path d="M3 12h4l2.5-6 5 12 2.5-6h4"/>',
    "gear": '<circle class="ph-duo" cx="12" cy="12" r="4"/><circle cx="12" cy="12" r="3.2"/><path d="M12 3.5v2M12 18.5v2M4.6 7.8l1.7 1M17.7 15.2l1.7 1M4.6 16.2l1.7-1M17.7 8.8l1.7-1"/>',
    "lightning": '<path class="ph-duo" d="M13.5 3L5.5 13.5H12L10.5 21L18.5 10.5H12z"/><path d="M13.5 3L5.5 13.5H12L10.5 21L18.5 10.5H12z"/>',
    "info": '<circle class="ph-duo" cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="8.5"/><path d="M12 11.2v4.8"/><circle cx="12" cy="8.2" r="1" fill="currentColor" stroke="none"/>',
    "barcode": '<rect class="ph-duo" x="4" y="4" width="6" height="6" rx="1"/><rect class="ph-duo" x="14" y="4" width="6" height="6" rx="1"/><rect class="ph-duo" x="4" y="14" width="6" height="6" rx="1"/><rect x="4" y="4" width="6" height="6" rx="1"/><rect x="14" y="4" width="6" height="6" rx="1"/><rect x="4" y="14" width="6" height="6" rx="1"/><path d="M14 14h2.5v2.5M19.5 14v5.5H14"/>',
    "chevronLeft": '<path d="M15 6l-6 6 6 6"/>',
    "chevronRight": '<path d="M9 6l6 6-6 6"/>',
    "arrowUp": '<path d="M12 19V5M7 10l5-5 5 5"/>',
    "arrowDown": '<path d="M12 5v14M7 14l5 5 5-5"/>',
    "arrowsLeftRight": '<path d="M5 12h14M8.5 8.5L5 12l3.5 3.5M15.5 8.5L19 12l-3.5 3.5"/>',
    "arrowSquareOut": '<path d="M14 5h5v5M19 5l-7.5 7.5M17.5 13.5V18a1.5 1.5 0 0 1-1.5 1.5H6A1.5 1.5 0 0 1 4.5 18V8A1.5 1.5 0 0 1 6 6.5h4.5"/>',
    "lightbulb": '<path class="ph-duo" d="M12 3.5a6 6 0 0 0-3.5 10.9c.7.5 1 1.2 1 2.1h5c0-.9.3-1.6 1-2.1A6 6 0 0 0 12 3.5z"/><path d="M9.5 19.5h5M12 3.5a6 6 0 0 0-3.5 10.9c.7.5 1 1.2 1 2.1h5c0-.9.3-1.6 1-2.1A6 6 0 0 0 12 3.5z"/>',
    "braces": '<path d="M9 5c-1.5 0-2 1-2 2.4v2.2c0 1.2-.8 2.4-2 2.4 1.2 0 2 1.2 2 2.4v2.2C7 18 7.5 19 9 19M15 5c1.5 0 2 1 2 2.4v2.2c0 1.2.8 2.4 2 2.4-1.2 0-2 1.2-2 2.4v2.2c0 1.4-.5 2.4-2 2.4"/>',
    "distH": '<path d="M4.5 4v16M19.5 4v16"/><rect class="ph-duo" x="9.5" y="7" width="5" height="10" rx="1.2"/><rect x="9.5" y="7" width="5" height="10" rx="1.2"/>',
    "distV": '<path d="M4 4.5h16M4 19.5h16"/><rect class="ph-duo" x="7" y="9.5" width="10" height="5" rx="1.2"/><rect x="7" y="9.5" width="10" height="5" rx="1.2"/>',
    "spinner": '<circle cx="12" cy="12" r="8.5" opacity=".24"/><path d="M12 3.5A8.5 8.5 0 0 1 20.5 12"/>',
    "link": '<path d="M9.5 14.5l5-5M11.2 6.8l1.6-1.6a3.5 3.5 0 1 1 5 5l-1.6 1.6M12.8 17.2l-1.6 1.6a3.5 3.5 0 1 1-5-5l1.6-1.6"/>',
}


def ph_svg(name: str, size: int = 14, cls: str = "") -> str:
    body = PH_ICONS.get(name, "")
    c = f"ph-ic {cls}".strip()
    return f'<svg class="{c}" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{body}</svg>'

SHARED_CSS = r'''
:root {
  --bg:#080E1A; --surface:#101829; --surface2:#172238; --border:#253452;
  --accent:#FFAA3A; --red:#E63946; --green:#10B981; --blue:#38BDF8; --pink:#F43F5E;
  --text:#F1F5F9; --muted:#94A3B8;
  --font:Inter,system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;
  --mono:"JetBrains Mono",ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;
  color-scheme: dark;
}
*{box-sizing:border-box}
html,body{margin:0;padding:0;height:100%;background:var(--bg);color:var(--text);font-family:var(--font);overflow:hidden}
.app{display:flex;flex-direction:column;height:100vh}

/* Clean 2-Row Studio Header */
.topbar{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:6px 14px;background:var(--surface);border-bottom:1px solid var(--border);min-height:44px;flex-wrap:wrap}
.top-left{display:flex;align-items:center;gap:10px;min-width:0;flex-wrap:wrap}
.top-right{display:flex;align-items:center;gap:6px;flex:none}
.brand{display:flex;align-items:center;gap:8px;min-width:0}
.dot{width:9px;height:9px;border-radius:50%;background:var(--green);box-shadow:0 0 9px var(--green);flex:none}
.btitle{font-weight:800;font-size:13.5px;white-space:nowrap;letter-spacing:-.01em}
.bsub-pill{font-family:var(--mono);font-size:10px;color:var(--accent);background:rgba(255,170,58,.12);border:1px solid rgba(255,170,58,.35);padding:2px 7px;border-radius:999px;font-weight:700;letter-spacing:.04em;white-space:nowrap}

/* Segmented controls & Compact Case Selector */
.seg-group{display:inline-flex;align-items:center;gap:2px;padding:2px;background:#080E1A;border:1px solid var(--border);border-radius:8px}
.seg-group .btn{border-color:transparent;background:transparent;height:26px;padding:0 9px;border-radius:6px;font-size:11.5px;color:#94A3B8}
.seg-group .btn:hover:not(:disabled){color:#fff;background:rgba(255,255,255,.06);border-color:transparent}
.seg-group .btn.active{background:rgba(255,170,58,.15);border-color:rgba(255,170,58,.48);color:#FFCA7A;font-weight:700}
.seg-group .btn.case-btn.active{background:var(--red);color:#fff}
.case-nav{display:inline-flex;align-items:center;gap:4px}
.case-select{appearance:none;-webkit-appearance:none;color-scheme:dark;height:30px;width:274px;max-width:34vw;padding:0 28px 0 10px;border-radius:7px;border:1px solid var(--border);background-color:#080E1A;color:#F8FAFC;font-family:var(--font);font-size:12px;font-weight:700;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 12 12'%3E%3Cpath fill='%23FFAA3A' d='M2.5 4.2 6 7.8l3.5-3.6'/%3E%3C/svg%3E");background-repeat:no-repeat;background-position:right 9px center;cursor:pointer;text-overflow:ellipsis}
.case-select:hover,.case-select:focus{outline:none;border-color:var(--accent)}
.case-count-pill{font-family:var(--mono);font-size:10.5px;color:var(--muted);padding:0 6px;font-variant-numeric:tabular-nums;white-space:nowrap}

/* Phosphor "CH Duotone" Icon Engine (regular inactive -> duotone on .active / :hover / .ph-duotone) */
.ph-ic{display:inline-block;flex:none;vertical-align:middle;pointer-events:none}
.ph-ic .ph-duo{fill:currentColor;stroke:none;opacity:0;transition:opacity .14s ease}
.ph-ic.ph-duotone .ph-duo,
.btn.active .ph-ic .ph-duo,
.btn.primary .ph-ic .ph-duo,
.btn.upload .ph-ic .ph-duo,
.btn:hover:not(:disabled) .ph-ic .ph-duo,
.zbtn.active .ph-ic .ph-duo,
.zbtn:hover:not(:disabled) .ph-ic .ph-duo,
.cbtn:hover .ph-ic .ph-duo,
.stab.active .ph-ic .ph-duo{opacity:.22}
.ph-spin{animation:gspin .85s linear infinite}

/* Compact Workspace Toolbar (Row 2) */
.workbar{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;padding:4px 14px;background:#0C1322;border-bottom:1px solid var(--border);min-height:36px}
.workbar .btn{height:26px;font-size:11.5px;padding:0 7px;border-radius:6px;gap:5px}
.workbar .btn.icon{min-width:26px;padding:0}
.workbar .seg-group .btn{height:24px;padding:0 8px}
.workbar .btn.wire{min-width:86px}
.workbar .btn.rulers{min-width:76px}
.workbar .btn.snap{min-width:64px}
.workbar .btn.play{min-width:78px}
.workbar .btn.copy{min-width:86px}
.workbar .btn.rulers,.workbar .btn.snap,.workbar .btn.wire{color:var(--muted);background:transparent;border-color:transparent}
.workbar .btn.rulers:hover:not(:disabled),.workbar .btn.snap:hover:not(:disabled),.workbar .btn.wire:hover:not(:disabled){color:#F8FAFC;background:rgba(255,255,255,.05);border-color:var(--border)}
.workbar .btn.rulers.active,.workbar .btn.snap.active,.workbar .btn.wire.active{background:rgba(255,170,58,.13);border-color:rgba(255,170,58,.46);color:#FFCA7A;font-weight:600}
.workbar .range{width:48px}
.tgroup{display:flex;align-items:center;gap:4px;flex-wrap:wrap}
.meta-strip{display:flex;align-items:center;gap:6px;font-family:var(--mono);font-size:11px;font-variant-numeric:tabular-nums;flex-wrap:wrap}
.pill{padding:3px 9px;border-radius:999px;background:rgba(255,255,255,.04);border:1px solid var(--border);color:#CBD5E1;white-space:nowrap;display:inline-flex;align-items:center;gap:5px}
.pill.ok{background:rgba(16,185,129,.12);border-color:rgba(16,185,129,.36);color:#34D399}
.pill.acc{background:rgba(255,170,58,.12);border-color:rgba(255,170,58,.38);color:#FFCA7A}

.sep{width:1px;height:18px;background:var(--border);margin:0 2px}
.btn{appearance:none;border:1px solid var(--border);background:var(--surface2);color:#E2E8F0;font-family:var(--font);font-size:12px;font-weight:600;height:30px;padding:0 10px;border-radius:7px;cursor:pointer;white-space:nowrap;display:inline-flex;align-items:center;justify-content:center;gap:6px;font-variant-numeric:tabular-nums;transition:border-color .12s,background .12s,color .12s}
.btn:hover:not(:disabled){border-color:var(--accent);color:#fff}
.btn:disabled{opacity:.38;cursor:not-allowed}
.btn.active{background:rgba(255,170,58,.15);border-color:rgba(255,170,58,.52);color:#FFCA7A;font-weight:700}
.btn.case-btn.active{background:var(--red);border-color:var(--red);color:#fff}
.btn.primary{background:var(--green);border-color:var(--green);color:#04281B;font-weight:700;min-width:86px}
.btn.primary:hover:not(:disabled){background:#34D399;border-color:#34D399;color:#04281B}
.btn.danger{border-color:rgba(230,57,70,.45);color:#FCA5A5}
.btn.danger:hover:not(:disabled){background:rgba(230,57,70,.16);border-color:var(--red);color:#fff}
.btn.dl-svg{min-width:74px}
.btn.toggle-insp{min-width:104px}
.btn.toggle-insp.active{background:rgba(255,170,58,.12);border-color:rgba(255,170,58,.46);color:#FFCA7A}
.btn.vcheck{min-width:118px;background:var(--surface2);border-color:var(--border);color:#E2E8F0;font-weight:600}
.btn.vcheck:hover:not(:disabled){background:rgba(99,102,241,.2);border-color:rgba(129,140,248,.62);color:#E0E7FF}
.btn.vcheck.active{background:rgba(99,102,241,.22);border-color:rgba(129,140,248,.65);color:#E0E7FF;font-weight:700}
.btn.vcheck.vcheck-cta{background:rgba(99,102,241,.2);border-color:rgba(129,140,248,.55);color:#E0E7FF;font-weight:700}
.btn.vcheck.vcheck-cta:hover:not(:disabled){background:#6366F1;border-color:#818CF8;color:#fff}
.btn.wire{min-width:86px}
.btn.rulers{min-width:76px}
.btn.snap{min-width:64px}
.btn.play{min-width:80px}
.btn.copy{min-width:88px}
.btn.icon{min-width:28px;padding:0}
.btn.sm{height:27px;font-size:11.5px;padding:0 8px;border-radius:6px;gap:5px}
.range{accent-color:var(--accent);width:64px;cursor:pointer}

/* Workspace with Collapsible Right Inspector Sidebar */
.main{flex:1;min-height:0;display:grid;grid-template-columns:1fr 388px;transition:grid-template-columns .18s ease}
.main.sidebar-collapsed{grid-template-columns:1fr 0px}
.main.sidebar-collapsed .sidebar{border-left-width:0;opacity:0;pointer-events:none}
@media(max-width:1040px){
  html,body{overflow:auto}
  .app{height:auto;min-height:100vh}
  .main,.main.sidebar-collapsed{grid-template-columns:1fr;min-height:70vh}
  .main.sidebar-collapsed .sidebar{display:none}
  .sidebar{border-left:0;border-top:1px solid var(--border);max-height:560px}
}
.canvas-area{position:relative;overflow:hidden;background:#0A101D;padding:8px;display:flex;align-items:center;justify-content:center;min-height:0}
.split{display:grid;grid-template-columns:1fr 1fr;gap:9px;width:100%;height:100%;min-height:360px}
.single{display:flex;width:100%;height:100%;min-height:360px}
.pane{background:var(--surface);border:1px solid var(--border);border-radius:11px;display:flex;flex-direction:column;overflow:hidden;min-height:0;flex:1}
.pane.svg-pane{border-color:rgba(16,185,129,.45);transition:border-color .2s,box-shadow .2s}
.pane.svg-pane.live-drawing{border-color:#10B981;box-shadow:0 0 0 1px rgba(16,185,129,.45),0 0 22px rgba(16,185,129,.18)}
.pane.svg-pane.live-drawing .crud-strip{display:none}
.live-pulse-dot{display:inline-block;width:8px;height:8px;border-radius:50%;background:#10B981;margin-right:5px;animation:lpulse 1.1s ease-in-out infinite}
@keyframes lpulse{0%,100%{opacity:1;transform:scale(1)}50%{opacity:.4;transform:scale(.82)}}
.phead{padding:5px 9px;background:var(--surface2);border-bottom:1px solid var(--border);display:flex;justify-content:space-between;align-items:center;gap:6px;font-family:var(--mono);font-size:11px;color:var(--muted);flex-wrap:nowrap;height:37px;min-height:37px}
.phead-title{color:#34D399;display:inline-flex;align-items:center;gap:5px;min-width:0;flex:1 1 60px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.phead-title.orig-title{color:#CBD5E1}
.phead-dot{width:6px;height:6px;border-radius:50%;background:#34D399;flex:none}
.phead-dot.orig-dot{background:#38BDF8}
.phead-controls{display:flex;align-items:center;gap:3px;flex-wrap:nowrap;flex:none}
.zbtn{appearance:none;border:1px solid var(--border);background:#0C1322;color:#E2E8F0;font-family:var(--mono);font-size:11px;height:24px;min-width:24px;padding:0 5px;border-radius:5px;cursor:pointer;display:inline-flex;align-items:center;justify-content:center;gap:4px;white-space:nowrap;font-variant-numeric:tabular-nums;transition:border-color .12s,background .12s,color .12s}
.zbtn:hover:not(:disabled){border-color:var(--accent);color:#fff}
.zbtn:disabled{opacity:.35;cursor:not-allowed}
.zbtn.active{background:rgba(255,170,58,.15);border-color:rgba(255,170,58,.55);color:#FFCA7A;font-weight:700}
.zbtn.zsync{min-width:56px;padding:0 6px;color:var(--muted)}
.zbtn.zsync.active{background:rgba(56,189,248,.14);border-color:rgba(56,189,248,.52);color:#7DD3FC;font-weight:700}
.zbtn.zpct{min-width:44px;padding:0 4px}
.zbtn.zfit{min-width:30px;padding:0 5px}
.zbtn.zhand{width:24px;min-width:24px;padding:0}
.zbtn.zfs{min-width:96px;padding:0 7px;background:#0C1322;border-color:var(--border);color:#E2E8F0;font-weight:600}
.zbtn.zfs:hover{border-color:rgba(16,185,129,.65);background:rgba(16,185,129,.14);color:#6EE7B7}
.zbtn.zfs.active{background:rgba(230,57,70,.16);border-color:rgba(230,57,70,.55);color:#FCA5A5;font-weight:700}
.zbtn.zfs.active:hover{background:var(--red);border-color:var(--red);color:#fff}
.fs-only{display:none}
.zbtn.zfs-panel{min-width:74px;padding:0 7px}
@media(max-width:1360px){
  .phead{padding:5px 6px;gap:4px}
  .cbtn{width:21px}
  .zbtn.zpct{min-width:40px}
  .zbtn.zfit{min-width:26px;padding:0 3px}
  .zbtn.zsync{min-width:52px;padding:0 5px}
}

/* Fullscreen SVG / Original Canvas Focus Modes (Desktop/Tablet PWA & cdbLAB iframe!) */
body.canvas-fs .topbar,
body.canvas-fs .workbar,
body.canvas-fs .repair-bar,
body.canvas-fs .live-draw-bar,
body.orig-fs .topbar,
body.orig-fs .workbar,
body.orig-fs .repair-bar,
body.orig-fs .live-draw-bar{display:none !important}
body.canvas-fs .canvas-area,
body.orig-fs .canvas-area{padding:0}
body.canvas-fs .split,
body.orig-fs .split{grid-template-columns:1fr;gap:0}
body.canvas-fs .split > .pane:not(.svg-pane){display:none}
body.orig-fs .split > .pane:not(.orig-pane){display:none}
body.canvas-fs .pane.svg-pane,
body.orig-fs .pane.orig-pane{border-radius:0;border:0}
body.canvas-fs .stage-inner svg,
body.orig-fs .stage-inner img{max-height:calc(100vh - 82px)}
body.canvas-fs .fs-only{display:inline-flex}
.orig-canvas-wrap{position:relative;display:inline-block;line-height:0}
.orig-overlay-svg{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;overflow:visible}
.orig-ruler{cursor:default}
.ruler-corner.orig-rc{cursor:default;opacity:.85}

/* Ruler Shell */
.stage-shell{position:relative;flex:1;min-height:0;display:grid;grid-template-columns:22px 1fr;grid-template-rows:22px 1fr;background:#0E1627;overflow:hidden}
.stage-shell.no-rulers{grid-template-columns:1fr;grid-template-rows:1fr}
.stage-shell.no-rulers .ruler-corner,.stage-shell.no-rulers .ruler-x,.stage-shell.no-rulers .ruler-y{display:none}
/* Subtle AR-Scanner Overlay while Optik-Check Vision Scan is running */
.ar-scan-ov{position:absolute;inset:22px 0 0 22px;pointer-events:none;z-index:18;opacity:0;transition:opacity .24s ease;overflow:hidden}
.stage-shell.no-rulers .ar-scan-ov{inset:0}
body.vc-scanning .ar-scan-ov{opacity:1}
body.vc-scanning .pane.svg-pane,
body.vc-scanning .pane.orig-pane{border-color:rgba(129,140,248,.72);box-shadow:0 0 0 1px rgba(129,140,248,.32),0 0 20px rgba(99,102,241,.16)}
body.vc-scanning .stab.vcheck-tab{color:#E0E7FF;background:rgba(99,102,241,.22);border-color:rgba(129,140,248,.58)}
.ar-scan-tint{position:absolute;inset:0;background-color:rgba(99,102,241,.045);background-image:linear-gradient(rgba(99,102,241,.07) 1px,transparent 1px),linear-gradient(90deg,rgba(99,102,241,.07) 1px,transparent 1px);background-size:28px 28px}
.ar-scan-beam{position:absolute;left:0;right:0;top:-72px;height:72px;background:linear-gradient(180deg,rgba(99,102,241,0) 0%,rgba(99,102,241,.12) 58%,rgba(56,189,248,.28) 92%,rgba(129,140,248,.92) 100%);will-change:top,opacity}
.ar-scan-beam::after{content:"";position:absolute;left:0;right:0;bottom:0;height:2px;background:linear-gradient(90deg,transparent 0%,#38BDF8 15%,#818CF8 50%,#38BDF8 85%,transparent 100%);box-shadow:0 0 14px 2px rgba(99,102,241,.72),0 0 26px rgba(56,189,248,.55)}
body.vc-scanning .ar-scan-beam{animation:arSweep 2.3s cubic-bezier(.42,.04,.58,.96) infinite}
@keyframes arSweep{0%{top:-72px;opacity:0}8%{opacity:1}88%{opacity:1}100%{top:calc(100% + 4px);opacity:0}}
.ar-c{position:absolute;width:18px;height:18px;border-color:#818CF8;border-style:solid;border-width:0;opacity:.85;filter:drop-shadow(0 0 6px rgba(99,102,241,.55))}
.orig-pane .ar-c{border-color:#38BDF8;filter:drop-shadow(0 0 6px rgba(56,189,248,.5))}
.ar-c.nw{top:10px;left:10px;border-top-width:2px;border-left-width:2px;border-top-left-radius:4px}
.ar-c.ne{top:10px;right:10px;border-top-width:2px;border-right-width:2px;border-top-right-radius:4px}
.ar-c.sw{bottom:10px;left:10px;border-bottom-width:2px;border-left-width:2px;border-bottom-left-radius:4px}
.ar-c.se{bottom:10px;right:10px;border-bottom-width:2px;border-right-width:2px;border-bottom-right-radius:4px}
body.vc-scanning .ar-c{animation:arCornerPulse 1.8s ease-in-out infinite}
@keyframes arCornerPulse{0%,100%{opacity:.95}50%{opacity:.45}}
.ar-scan-hud{position:absolute;top:12px;left:50%;transform:translateX(-50%);display:inline-flex;align-items:center;gap:6px;padding:4px 11px;border-radius:999px;background:rgba(8,14,26,.88);border:1px solid rgba(129,140,248,.58);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);color:#E0E7FF;font-family:var(--mono);font-size:11px;font-weight:700;letter-spacing:.02em;white-space:nowrap;box-shadow:0 8px 24px rgba(0,0,0,.4)}
.orig-pane .ar-scan-hud{border-color:rgba(56,189,248,.52);color:#BAE6FD}
@media(prefers-reduced-motion:reduce){
  body.vc-scanning .ar-scan-beam{animation:none;top:45%;opacity:.5}
  body.vc-scanning .ar-c{animation:none}
}
.ruler-corner{background:#0C1322;border-right:1px solid var(--border);border-bottom:1px solid var(--border);display:flex;align-items:center;justify-content:center;font-family:var(--mono);font-size:10px;color:var(--blue);cursor:pointer;user-select:none}
.ruler-corner:hover{background:#172238;color:#fff}
.ruler-x{display:block;width:100%;height:22px;background:#0C1322;border-bottom:1px solid var(--border);cursor:ns-resize;touch-action:none}
.ruler-y{display:block;width:22px;height:100%;background:#0C1322;border-right:1px solid var(--border);cursor:ew-resize;touch-action:none}

.stage{flex:1;min-height:0;min-width:0;overflow:auto;background:#fff;background-image:radial-gradient(rgba(15,23,42,.09) 1px,transparent 1px);background-size:16px 16px;display:flex;padding:16px;position:relative;user-select:none;-webkit-user-select:none}
.stage.panning{cursor:grabbing !important}
.stage.pan-ready{cursor:grab !important}
.stage-inner{margin:auto;display:flex;align-items:center;justify-content:center}
.stage-inner.fit{max-width:100%;max-height:100%}
.stage-inner img{max-width:100%;max-height:calc(100vh - 165px);width:auto;height:auto;display:block;pointer-events:none}
.stage-inner svg{max-width:100%;max-height:calc(100vh - 165px);width:auto;height:auto;display:block;overflow:visible;touch-action:none}
.single .stage-inner svg{max-height:calc(100vh - 155px)}

/* Curtain */
.curtain-wrap{position:relative;width:100%;height:100%;background:#fff;border-radius:11px;overflow:hidden;border:1.5px solid var(--border);display:flex;align-items:center;justify-content:center}
.curtain-layer{position:absolute;inset:14px;display:flex;align-items:center;justify-content:center}
.curtain-layer img,.curtain-layer svg{max-width:100%;max-height:100%;width:auto;height:auto}
.curtain-top{clip-path:inset(0 50% 0 0);background:#fff}
.curtain-line{position:absolute;top:0;bottom:0;left:50%;width:3px;background:var(--accent);box-shadow:0 0 12px rgba(255,170,58,.8);pointer-events:none;z-index:5}
.curtain-slider{position:absolute;inset:0;width:100%;height:100%;opacity:0;cursor:ew-resize;z-index:6;margin:0}
.curtain-tag{position:absolute;top:12px;z-index:4;padding:4px 10px;border-radius:999px;font-family:var(--mono);font-size:11px;font-weight:700;pointer-events:none}

/* Interactive SVG visuals */
.wireframe svg path:not([data-studio-ui] *),.wireframe svg line:not([data-studio-ui] *),.wireframe svg rect:not([data-studio-ui] *),.wireframe svg circle:not([data-studio-ui] *),.wireframe svg ellipse:not([data-studio-ui] *),.wireframe svg polygon:not([data-studio-ui] *),.wireframe svg polyline:not([data-studio-ui] *){fill:rgba(230,57,70,.05)!important;stroke:#E63946!important;stroke-width:1.6px!important;vector-effect:non-scaling-stroke}
svg [data-editable="1"]{cursor:pointer}
svg [data-editable="1"]:hover{filter:drop-shadow(0 0 2.5px rgba(56,189,248,.95))}

/* Code view */
.code-pane{width:100%;height:100%;background:#0B1220;border:1px solid var(--border);border-radius:11px;padding:14px 16px;overflow:auto;font-family:var(--mono);font-size:12px;line-height:1.55;color:#BAE6FD;white-space:pre-wrap;word-break:break-word}

/* Toast */
.canvas-toast{position:absolute;bottom:18px;left:50%;transform:translateX(-50%) translateY(10px);background:rgba(8,14,26,.94);color:#F8FAFC;border:1px solid rgba(255,170,58,.55);padding:6px 13px;border-radius:999px;font-family:var(--mono);font-size:11.5px;pointer-events:none;opacity:0;transition:opacity .16s,transform .16s;z-index:30;box-shadow:0 8px 24px rgba(0,0,0,.45)}
.canvas-toast.show{opacity:1;transform:translateX(-50%) translateY(0)}

/* Sidebar */
.sidebar{background:var(--surface);border-left:1px solid var(--border);display:flex;flex-direction:column;min-height:0;min-width:0;overflow:hidden;transition:opacity .15s ease}
.stabs{display:flex;align-items:center;gap:2px;padding:5px 6px;background:#0C1322;border-bottom:1px solid var(--border)}
.stab{appearance:none;border:1px solid transparent;background:transparent;color:var(--muted);font-family:var(--font);font-size:10.8px;font-weight:600;height:29px;padding:0 5px;border-radius:7px;cursor:pointer;white-space:nowrap;display:inline-flex;align-items:center;justify-content:center;gap:4px;font-variant-numeric:tabular-nums;flex:1 1 auto;min-width:0;transition:background .12s,color .12s,border-color .12s}
.stab:hover{color:#F1F5F9;background:rgba(255,255,255,.04)}
.stab.active{background:rgba(255,170,58,.12);border-color:rgba(255,170,58,.44);color:#FFCA7A;font-weight:700}
.stab.vcheck-tab.active{background:rgba(99,102,241,.2);border-color:rgba(129,140,248,.52);color:#E0E7FF}
.stab.ai-tab.active{background:rgba(16,185,129,.15);border-color:rgba(16,185,129,.45);color:#6EE7B7}
.stab .cnt{font-family:var(--mono);font-size:10px;opacity:.78}
.stab-close{appearance:none;border:1px solid transparent;background:transparent;color:var(--muted);width:24px;height:26px;flex:none;border-radius:6px;cursor:pointer;display:inline-flex;align-items:center;justify-content:center}
.stab-close:hover{background:rgba(255,255,255,.08);color:#fff}

/* Visual QA / Optik-Check Panel */
.vc-head{padding:9px 10px;border-bottom:1px solid var(--border);background:#0C1322;display:flex;flex-direction:column;gap:7px;flex:none}
.vc-acts{display:flex;gap:6px;align-items:center}
.vc-acts .btn{height:29px;font-size:11.5px}
.vc-scroll{flex:1;min-height:0;overflow-y:auto;padding:9px 10px;display:flex;flex-direction:column;gap:8px}
.vc-summary{background:#0C1322;border:1px solid var(--border);border-radius:10px;padding:10px;display:flex;flex-direction:column;gap:7px}
.vc-summary.ok{border-color:rgba(16,185,129,.45);background:linear-gradient(180deg,rgba(16,185,129,.08),#0C1322)}
.vc-summary.warn{border-color:rgba(129,140,248,.48);background:linear-gradient(180deg,rgba(99,102,241,.1),#0C1322)}
.vc-score-row{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap}
.vc-score-pill{padding:2px 8px;border-radius:999px;font-family:var(--mono);font-size:11px;font-weight:700;font-variant-numeric:tabular-nums;background:rgba(16,185,129,.16);border:1px solid rgba(16,185,129,.45);color:#6EE7B7;display:inline-flex;align-items:center;gap:5px}
.vc-score-pill.mid{background:rgba(255,170,58,.16);border-color:rgba(255,170,58,.45);color:#FDE68A}
.vc-meta{font-family:var(--mono);font-size:10px;color:var(--muted)}
.vc-summary-txt{font-size:12px;line-height:1.42;color:#E2E8F0}
.vc-legend{display:flex;align-items:center;gap:10px;font-family:var(--mono);font-size:10px;color:var(--muted);flex-wrap:wrap}
.vc-dot{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:4px;vertical-align:middle}
.vc-card{background:#0C1322;border:1px solid var(--border);border-radius:10px;padding:9px 10px;display:flex;flex-direction:column;gap:6px;transition:border-color .14s,opacity .16s,background .14s;cursor:pointer}
.vc-card:hover,.vc-card.hovering{border-color:#818CF8;background:#111B30}
.vc-card.selected{border-color:#10B981;background:rgba(16,185,129,.1);box-shadow:0 0 0 1px rgba(16,185,129,.35)}
.vc-card.applied{border-color:rgba(16,185,129,.45);background:rgba(16,185,129,.06)}
.vc-card.dismissed{opacity:.58;border-style:dashed}
.vc-card-top{display:flex;align-items:center;justify-content:space-between;gap:6px}
.vc-type{padding:2px 7px;border-radius:999px;font-family:var(--mono);font-size:10px;font-weight:700;white-space:nowrap;display:inline-flex;align-items:center;gap:4px}
.vc-type.move{background:rgba(255,170,58,.15);border:1px solid rgba(255,170,58,.42);color:#FDE68A}
.vc-type.text{background:rgba(99,102,241,.2);border:1px solid rgba(129,140,248,.5);color:#C7D2FE}
.vc-delta{font-family:var(--mono);font-size:10.5px;color:#6EE7B7;font-variant-numeric:tabular-nums;white-space:nowrap}
.vc-el-title{font-size:12px;font-weight:700;color:#F8FAFC;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.vc-reason{font-size:11.5px;color:#CBD5E1;line-height:1.38}
.vc-text-diff{font-family:var(--mono);font-size:11px;padding:5px 7px;border-radius:6px;background:#070D19;border:1px solid #1E293B;display:flex;flex-direction:column;gap:2px}
.vc-text-diff .old{color:#FCA5A5;text-decoration:line-through}
.vc-text-diff .new{color:#6EE7B7;font-weight:700}
.vc-card-foot{display:flex;align-items:center;justify-content:space-between;gap:6px;min-height:30px;padding-top:2px}
.vc-card-foot .btn{height:28px;font-size:11px;padding:0 9px}
.vc-btn-apply{min-width:108px;background:var(--green);border-color:var(--green);color:#04281B;font-weight:700}
.vc-btn-apply:hover:not(:disabled){background:#34D399;border-color:#34D399;color:#04281B}
.vc-btn-skip{min-width:86px}
.vc-status-lbl{font-family:var(--mono);font-size:11px;font-weight:700;color:#6EE7B7;display:inline-flex;align-items:center;gap:4px}
.vc-status-lbl.muted{color:var(--muted);font-weight:600}
.vc-skel{border-radius:10px;background:linear-gradient(90deg,#0C1322 25%,#16233B 50%,#0C1322 75%);background-size:200% 100%;animation:vcShimmer 1.3s ease infinite;border:1px solid var(--border);height:92px}
@keyframes vcShimmer{0%{background-position:200% 0}100%{background-position:-200% 0}}

/* Local AI Data Extraction & Chat Panel */
.ai-head{padding:9px 10px;border-bottom:1px solid var(--border);background:#0C1322;display:flex;flex-direction:column;gap:7px;flex:none}
.ai-model-row{display:flex;align-items:center;justify-content:space-between;gap:6px;font-family:var(--mono);font-size:10px;color:var(--muted)}
.ai-head-acts{display:flex;gap:6px}
.ai-head-acts .btn{height:29px;font-size:11.5px}
.ai-chat-log{flex:1;min-height:0;overflow-y:auto;padding:9px 10px;display:flex;flex-direction:column;gap:8px}
.ai-msg{border-radius:10px;padding:9px 10px;font-size:12px;line-height:1.45;display:flex;flex-direction:column;gap:7px;word-break:break-word}
.ai-msg.bot{background:#0C1322;border:1px solid var(--border);color:#E2E8F0}
.ai-msg.user{background:rgba(230,57,70,.14);border:1px solid rgba(230,57,70,.38);color:#F8FAFC;align-self:flex-end;max-width:92%}
.ai-msg-meta{display:flex;align-items:center;justify-content:space-between;gap:6px;font-family:var(--mono);font-size:10px;color:var(--muted)}
.ai-kv{display:grid;grid-template-columns:minmax(84px,auto) 1fr;gap:4px 8px;background:#070D19;border:1px solid #1E293B;border-radius:8px;padding:7px 9px;font-size:11.5px}
.ai-kv-k{color:var(--muted);font-family:var(--mono);font-size:10.5px}
.ai-kv-v{color:#F8FAFC;font-weight:600;word-break:break-word}
.ai-pos-list{display:flex;flex-direction:column;gap:4px}
.ai-pos-row{display:flex;justify-content:space-between;align-items:flex-start;gap:8px;padding:5px 8px;border-radius:6px;background:#070D19;border:1px solid #1E293B;font-size:11px}
.ai-pos-row strong{color:#E2E8F0;font-weight:600}
.ai-pos-row span{color:#7DD3FC;font-family:var(--mono);font-size:10.5px;text-align:right;flex:none}
.ai-bc-item{padding:6px 8px;border-radius:7px;background:rgba(16,185,129,.1);border:1px solid rgba(16,185,129,.38);font-size:11px;color:#A7F3D0;display:flex;flex-direction:column;gap:2px}
.ai-hint-item{padding:5px 8px;border-radius:7px;background:rgba(255,170,58,.1);border:1px solid rgba(255,170,58,.35);font-size:11px;color:#FDE68A;display:flex;align-items:flex-start;gap:6px}
.ai-json-det summary{cursor:pointer;font-family:var(--mono);font-size:10.5px;color:var(--accent);user-select:none}
.ai-json-pre{margin:6px 0 0;padding:7px 8px;background:#040812;border:1px solid #1E293B;border-radius:7px;font-family:var(--mono);font-size:10.5px;color:#BAE6FD;max-height:170px;overflow:auto;white-space:pre-wrap}
.ai-composer{padding:8px 9px;border-top:1px solid var(--border);background:#0C1322;display:flex;flex-direction:column;gap:6px;flex:none}
.ai-chips{display:flex;flex-wrap:wrap;gap:4px}
.ai-chip{appearance:none;border:1px solid var(--border);background:var(--surface2);color:#CBD5E1;font-size:10.5px;padding:3px 7px;border-radius:999px;cursor:pointer;white-space:nowrap}
.ai-chip:hover:not(:disabled){border-color:var(--green);color:#fff;background:rgba(16,185,129,.14)}
.ai-input-row{display:flex;gap:5px;align-items:center}
.ai-input{flex:1;min-width:0;height:34px;padding:0 10px;border-radius:7px;border:1px solid var(--border);background:#070D19;color:#fff;font-family:var(--font);font-size:12px}
.ai-input:focus{outline:none;border-color:var(--green)}
.ai-send-btn{height:34px;min-width:74px;padding:0 10px}

.spanel{flex:1;min-height:0;display:none;flex-direction:column}
.spanel.active{display:flex}

/* Inspector */
.insp-scroll{flex:1;overflow-y:auto;padding:10px;display:flex;flex-direction:column;gap:9px}
.empty-card{background:#0C1322;border:1px dashed var(--border);border-radius:10px;padding:12px;display:flex;flex-direction:column;gap:7px}
.empty-card h4{margin:0;font-size:13px;color:#fff;display:flex;align-items:center;gap:6px}
.empty-card p{margin:0;font-size:11.5px;color:var(--muted);line-height:1.42}
.tip-list{margin:2px 0 0;padding:0;list-style:none;display:flex;flex-direction:column;gap:5px;font-size:11.5px;color:#CBD5E1}
.tip-list li{display:flex;align-items:flex-start;gap:6px}
.tip-badge{font-family:var(--mono);font-size:10px;padding:1px 5px;border-radius:4px;background:rgba(255,170,58,.14);border:1px solid rgba(255,170,58,.35);color:#FFCA7A;flex:none;margin-top:1px}

.sec{background:#0C1322;border:1px solid var(--border);border-radius:10px;padding:9px 10px;display:flex;flex-direction:column;gap:7px}
.sec-head{display:flex;align-items:center;justify-content:space-between;gap:6px}
.sec-title{font-family:var(--mono);font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:.07em;color:var(--accent)}
.sel-badge{display:inline-flex;align-items:center;gap:6px;font-family:var(--mono);font-size:11.5px;font-weight:700;color:#fff;max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.sel-tag{padding:2px 6px;border-radius:5px;background:rgba(230,57,70,.2);border:1px solid rgba(230,57,70,.5);color:#FDA4AF;font-size:10.5px}
.sel-tag.multi{background:rgba(56,189,248,.18);border-color:rgba(56,189,248,.5);color:#7DD3FC}

/* Align & Distribute Grid */
.align-grid{display:grid;grid-template-columns:repeat(6,1fr);gap:4px}
.abtn{appearance:none;border:1px solid var(--border);background:var(--surface2);color:#E2E8F0;height:30px;border-radius:6px;cursor:pointer;display:inline-flex;align-items:center;justify-content:center;font-size:13px;transition:border-color .12s,background .12s}
.abtn:hover:not(:disabled){border-color:var(--accent);background:#1E2E4A;color:#fff}
.abtn:disabled{opacity:.35;cursor:not-allowed}
.dist-grid{display:grid;grid-template-columns:1fr 1fr;gap:5px}

.grid2{display:grid;grid-template-columns:1fr 1fr;gap:7px}
.field{display:flex;flex-direction:column;gap:3px;min-width:0}
.field label{font-family:var(--mono);font-size:10.5px;color:var(--muted);display:flex;justify-content:space-between;align-items:center}
.finp{width:100%;height:30px;padding:0 8px;border-radius:6px;border:1px solid var(--border);background:var(--surface);color:#fff;font-family:var(--mono);font-size:12px;font-variant-numeric:tabular-nums}
.finp.text-inp{font-family:var(--font);font-size:12.5px}
.finp:focus{outline:none;border-color:var(--accent)}
.color-row{display:flex;align-items:center;gap:6px}
.color-pick{width:32px;height:30px;padding:2px;border-radius:6px;border:1px solid var(--border);background:var(--surface);cursor:pointer;flex:none}
.range-full{width:100%;accent-color:var(--accent);cursor:pointer;margin:0}
.act-grid{display:grid;grid-template-columns:1fr 1fr;gap:5px}
.lock-btn{min-width:100%;justify-content:center}

.guide-chips{display:flex;flex-wrap:wrap;gap:4px}
.gchip{display:inline-flex;align-items:center;gap:4px;padding:2px 7px;border-radius:999px;background:rgba(56,189,248,.13);border:1px solid rgba(56,189,248,.38);color:#7DD3FC;font-family:var(--mono);font-size:10.5px}
.gchip button{appearance:none;border:0;background:transparent;color:#BAE6FD;cursor:pointer;font-size:12px;padding:0;line-height:1}
.gchip button:hover{color:#fff}

/* Lists */
.shead{padding:9px 11px;border-bottom:1px solid var(--border);display:flex;flex-direction:column;gap:6px}
.shead p{margin:0;font-size:11.5px;color:var(--muted);line-height:1.35}
.search-wrap{position:relative}
.search-in{width:100%;height:32px;padding:0 28px 0 10px;border-radius:8px;border:1px solid var(--border);background:#0B1220;color:var(--text);font-size:12px}
.search-in:focus{outline:none;border-color:var(--accent)}
.search-clear{position:absolute;right:5px;top:50%;transform:translateY(-50%);width:22px;height:22px;border:0;border-radius:50%;background:transparent;color:var(--muted);cursor:pointer;font-size:14px;display:none;align-items:center;justify-content:center}
.search-clear.vis{display:inline-flex}
.tlist{flex:1;overflow-y:auto;padding:8px 9px;display:flex;flex-direction:column;gap:6px}
.titem{background:#0C1322;border:1px solid var(--border);border-radius:8px;padding:7px 9px;display:flex;flex-direction:column;gap:4px;cursor:pointer}
.titem:hover{border-color:#3B4F75}
.titem.active{border-color:var(--accent);background:rgba(255,170,58,.08)}
.tmeta{display:flex;justify-content:space-between;align-items:center;font-family:var(--mono);font-size:10.5px;color:var(--muted);gap:6px}
.tinput{width:100%;height:30px;padding:0 8px;border-radius:6px;border:1px solid var(--border);background:var(--surface);color:#fff;font-size:12px}
.tinput:focus{outline:none;border-color:var(--accent)}

.litem{background:#0C1322;border:1px solid var(--border);border-radius:8px;padding:6px 8px;display:flex;align-items:center;gap:7px;cursor:pointer;font-size:12px}
.litem:hover{border-color:#3B4F75}
.litem.active{border-color:var(--accent);background:rgba(255,170,58,.1)}
.litem.is-group{background:rgba(56,189,248,.06);border-color:rgba(56,189,248,.22)}
.litem.is-group.active{border-color:var(--accent);background:rgba(255,170,58,.12)}
.swatch{width:14px;height:14px;border-radius:4px;border:1px solid rgba(255,255,255,.28);flex:none;background:#fff}
.linfo{flex:1;min-width:0;display:flex;flex-direction:column;gap:1px}
.lname{font-family:var(--mono);font-size:11px;font-weight:700;color:#E2E8F0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.lsub{font-family:var(--mono);font-size:10px;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.eye-btn{appearance:none;border:0;background:transparent;color:var(--muted);cursor:pointer;font-size:13px;width:24px;height:24px;border-radius:5px;display:inline-flex;align-items:center;justify-content:center;flex:none}
.eye-btn:hover{background:rgba(255,255,255,.08);color:#fff}
.eye-btn.hidden-el{opacity:.4}
.empty-filter{text-align:center;padding:18px 10px;color:var(--muted);font-size:12px;display:flex;flex-direction:column;align-items:center;gap:8px}

/* Compact 1-Line Shape Icon Group inside SVG pane header */
.crud-strip{display:inline-flex;align-items:center;gap:1px;padding:2px;background:#080E1A;border:1px solid var(--border);border-radius:6px;flex:none}
.cbtn{appearance:none;border:1px solid transparent;background:transparent;color:#CBD5E1;width:24px;height:20px;padding:0;border-radius:4px;cursor:pointer;display:inline-flex;align-items:center;justify-content:center;transition:border-color .12s,background .12s,color .12s}
.cbtn:hover{border-color:rgba(16,185,129,.55);color:#6EE7B7;background:rgba(16,185,129,.14)}
/* Single Primary Topbar CTA (+ Bild / PDF) */
.btn.upload{background:var(--red);border-color:var(--red);color:#fff;font-weight:700;min-width:110px}
.btn.upload:hover{background:#FF4D5A;border-color:#FF4D5A;color:#fff}
.crop-drop-icon{width:54px;height:54px;border-radius:14px;background:rgba(255,170,58,.1);border:1px solid rgba(255,170,58,.32);color:#FFCA7A;display:flex;align-items:center;justify-content:center}
.sc-title{display:inline-flex;align-items:center;gap:6px}
.live-dot-sm{width:7px;height:7px;border-radius:50%;background:var(--green);box-shadow:0 0 8px var(--green);flex:none}
.inline-ic-row{display:inline-flex;align-items:center;gap:5px}

/* Upload & Crop Modal (Zero-Scroll 2-Column Studio + Live GPU Queue Side Panel) */
.crop-overlay{position:fixed;inset:0;background:rgba(4,8,16,.84);backdrop-filter:blur(6px);z-index:100;display:none;align-items:center;justify-content:center;padding:12px}
.crop-overlay.open{display:flex}
.crop-modal{width:min(1200px,96vw);height:min(680px,90vh);max-height:90vh;background:var(--surface);border:1px solid var(--border);border-radius:14px;display:flex;flex-direction:column;overflow:hidden;box-shadow:0 24px 70px rgba(0,0,0,.68)}
.crop-head{padding:9px 15px;background:var(--surface2);border-bottom:1px solid var(--border);display:flex;align-items:center;justify-content:space-between;gap:12px;flex:none}
.crop-head h3{margin:0;font-size:13.5px;font-weight:800;display:flex;align-items:center;gap:8px}
.crop-sub{font-size:11px;color:var(--muted);margin-top:1px}
.crop-body{flex:1;min-height:0;overflow:hidden;padding:10px 13px;display:grid;grid-template-columns:minmax(0,1fr) 368px;gap:11px}
.crop-left{position:relative;min-width:0;min-height:0;display:flex;flex-direction:column;gap:7px}
.crop-side{min-width:0;min-height:0;display:flex;flex-direction:column;gap:7px;overflow-y:auto;padding-right:2px}
@media(max-width:920px){
  .crop-modal{height:auto;max-height:94vh}
  .crop-body{grid-template-columns:1fr;overflow-y:auto}
  .crop-side{overflow:visible}
}
.crop-drop{flex:1;min-height:220px;border:2px dashed var(--border);border-radius:12px;background:#0B1220;padding:24px 18px;text-align:center;cursor:pointer;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px;transition:border-color .15s,background .15s}
.crop-drop:hover,.crop-drop.dragover{border-color:var(--accent);background:rgba(255,170,58,.06)}
.crop-drop strong{font-size:14px;color:#fff}
.crop-drop span{font-size:12px;color:var(--muted)}
.crop-workspace{display:none;flex:1;min-height:0;flex-direction:column;gap:7px}
.crop-workspace.has-img{display:flex}
.crop-tools{display:flex;align-items:center;justify-content:space-between;gap:6px;flex-wrap:wrap;flex:none}
.pdf-bar{display:none;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;padding:5px 9px;border-radius:8px;background:rgba(59,130,246,.09);border:1px solid rgba(59,130,246,.32);flex:none}
.pdf-bar.active{display:flex}
.pdf-nav{display:flex;align-items:center;gap:6px}
.pdf-tag{font-family:var(--mono);font-size:10.5px;font-weight:700;letter-spacing:.04em;color:#93C5FD;white-space:nowrap;display:inline-flex;align-items:center;gap:4px}
.btn.sm.pdf-step{width:28px;min-width:28px;height:26px;padding:0;justify-content:center;font-size:14px;font-weight:700;line-height:1}
.pdf-page-txt{min-width:86px;text-align:center;font-family:var(--mono);font-size:11px;font-weight:700;font-variant-numeric:tabular-nums;color:#fff;white-space:nowrap}
.pdf-meta{display:flex;align-items:center;gap:7px;flex-wrap:wrap}
.pdf-kind-pill{padding:2px 8px;border-radius:999px;font-family:var(--mono);font-size:10px;font-weight:700;white-space:nowrap;border:1px solid rgba(16,185,129,.42);background:rgba(16,185,129,.15);color:#6EE7B7}
.pdf-kind-pill.hybrid{border-color:rgba(59,130,246,.45);background:rgba(59,130,246,.16);color:#93C5FD}
.pdf-kind-pill.vector{border-color:rgba(255,170,58,.45);background:rgba(255,170,58,.15);color:#FDE68A}
.pdf-meta-txt{font-family:var(--mono);font-size:10.5px;color:var(--muted);font-variant-numeric:tabular-nums;white-space:nowrap}
.crop-loading-ov{position:absolute;inset:0;z-index:20;display:none;align-items:center;justify-content:center;background:rgba(7,11,20,.82);backdrop-filter:blur(4px);border-radius:10px;padding:16px}
.crop-loading-ov.active{display:flex}
.crop-loading-card{display:flex;align-items:center;gap:10px;padding:11px 16px;border-radius:10px;background:#0F172A;border:1px solid rgba(59,130,246,.45);color:#F8FAFC;font-size:12.5px;font-weight:600;box-shadow:0 12px 32px rgba(0,0,0,.5)}
.crop-stage-wrap{position:relative;flex:1;min-height:190px;background:#070B14;border:1px solid var(--border);border-radius:10px;padding:7px;display:flex;align-items:center;justify-content:center;overflow:hidden;user-select:none;-webkit-user-select:none}
.crop-canvas-box{position:relative;display:inline-block;line-height:0;max-width:100%;max-height:100%}
.crop-canvas-box canvas{display:block;max-width:100%;max-height:calc(min(680px,90vh) - 165px);width:auto;height:auto;border-radius:4px}
.crop-workspace.is-pdf .crop-canvas-box canvas{max-height:calc(min(680px,90vh) - 210px)}
.crop-shade{position:absolute;inset:0;pointer-events:none;background:rgba(4,8,16,.55)}
.crop-rect{position:absolute;border:2px solid var(--accent);box-shadow:0 0 0 9999px rgba(4,8,16,.58);cursor:move;touch-action:none}
.crop-rect::before,.crop-rect::after{content:"";position:absolute;inset:0;pointer-events:none;border:1px dashed rgba(255,255,255,.35)}
.crop-h{position:absolute;width:11px;height:11px;background:#fff;border:2px solid var(--red);border-radius:2px}
.crop-h[data-ch="nw"]{left:-6px;top:-6px;cursor:nwse-resize}
.crop-h[data-ch="n"]{left:calc(50% - 5px);top:-6px;cursor:ns-resize}
.crop-h[data-ch="ne"]{right:-6px;top:-6px;cursor:nesw-resize}
.crop-h[data-ch="e"]{right:-6px;top:calc(50% - 5px);cursor:ew-resize}
.crop-h[data-ch="se"]{right:-6px;bottom:-6px;cursor:nwse-resize}
.crop-h[data-ch="s"]{left:calc(50% - 5px);bottom:-6px;cursor:ns-resize}
.crop-h[data-ch="sw"]{left:-6px;bottom:-6px;cursor:nesw-resize}
.crop-h[data-ch="w"]{left:-6px;top:calc(50% - 5px);cursor:ew-resize}
.crop-left-tip{font-size:11px;color:var(--muted);line-height:1.35;background:#0C1322;border:1px solid var(--border);border-radius:8px;padding:7px 10px;flex:none}
.side-card{background:#0C1322;border:1px solid var(--border);border-radius:10px;padding:9px 11px;display:flex;flex-direction:column;gap:7px;flex:none}
.side-card.live{border-color:rgba(16,185,129,.45);background:linear-gradient(180deg,rgba(16,185,129,.08),#0C1322)}
.side-card.warn{border-color:rgba(255,170,58,.48);background:linear-gradient(180deg,rgba(255,170,58,.09),#0C1322)}
.side-card.full{border-color:rgba(230,57,70,.55);background:linear-gradient(180deg,rgba(230,57,70,.1),#0C1322)}
.sc-head{display:flex;align-items:center;justify-content:space-between;gap:8px;font-family:var(--mono);font-size:10.5px;letter-spacing:.04em;text-transform:uppercase;color:var(--muted);font-weight:700}
.sc-badge{padding:2px 7px;border-radius:999px;font-size:10px;font-family:var(--mono);font-variant-numeric:tabular-nums;background:rgba(255,255,255,.06);border:1px solid var(--border);color:#CBD5E1;white-space:nowrap}
.sc-badge.ok{background:rgba(16,185,129,.15);border-color:rgba(16,185,129,.45);color:#6EE7B7}
.sc-badge.warn{background:rgba(255,170,58,.15);border-color:rgba(255,170,58,.45);color:#FDE68A}
.sc-badge.err{background:rgba(230,57,70,.16);border-color:rgba(230,57,70,.5);color:#FCA5A5}
.quota-big{display:flex;align-items:baseline;justify-content:space-between;gap:8px;font-variant-numeric:tabular-nums}
.quota-num{font-size:17px;font-weight:800;color:#fff}
.quota-sub{font-size:11px;color:var(--muted);line-height:1.35}
.quota-bar{height:7px;background:#172238;border-radius:999px;overflow:hidden}
.quota-fill{height:100%;width:100%;background:linear-gradient(90deg,#10B981,#34D399);border-radius:999px;transition:width .35s ease}
.quota-fill.low{background:linear-gradient(90deg,#F59E0B,#FFAA3A)}
.quota-fill.empty{background:#E63946}
.q-list{display:flex;flex-direction:column;gap:5px;min-height:42px}
.q-row{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:5px 8px;border-radius:7px;background:#070D19;border:1px solid #1E293B;font-family:var(--mono);font-size:11px;font-variant-numeric:tabular-nums;color:#CBD5E1}
.q-row.active{border-color:rgba(16,185,129,.45);color:#A7F3D0}
.q-row.wait{border-color:rgba(255,170,58,.38);color:#FDE68A}
.q-row.idle{border-style:dashed;color:#94A3B8;font-family:var(--font);font-size:11.5px;justify-content:flex-start;gap:6px}
.q-dot{width:7px;height:7px;border-radius:50%;background:#10B981;flex:none;box-shadow:0 0 8px #10B981}
.q-dot.wait{background:#FFAA3A;box-shadow:none}
.q-dot.int{background:#38BDF8;box-shadow:0 0 8px #38BDF8}
.crop-params{display:flex;flex-direction:column;gap:6px;font-size:11.5px}
.crop-param{display:flex;flex-direction:column;gap:3px;font-family:var(--mono);font-size:10.5px;color:var(--muted)}
.crop-param-row{display:grid;grid-template-columns:1fr 1fr;gap:6px}
.crop-select{appearance:none;-webkit-appearance:none;width:100%;height:30px;padding:0 26px 0 9px;border-radius:7px;border:1px solid var(--border);background-color:var(--surface);color:#fff;font-family:var(--font);font-size:11.5px;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 12 12'%3E%3Cpath fill='%2394A3B8' d='M2.5 4.2 6 7.8l3.5-3.6'/%3E%3C/svg%3E");background-repeat:no-repeat;background-position:right 8px center;cursor:pointer}
.crop-banner{padding:8px 10px;border-radius:9px;font-size:11.5px;line-height:1.4;display:flex;align-items:flex-start;gap:8px}
.crop-banner.warn{background:rgba(255,170,58,.11);border:1px solid rgba(255,170,58,.4);color:#FDE68A}
.crop-banner.live{background:rgba(16,185,129,.12);border:1px solid rgba(16,185,129,.42);color:#A7F3D0}
.gpu-prog{display:flex;flex-direction:column;gap:6px;background:#070D19;border:1px solid var(--border);border-radius:10px;padding:9px 11px;min-height:92px}
.gpu-prog.active{border-color:rgba(16,185,129,.55);background:#06121C}
.gpu-prog.error{border-color:rgba(230,57,70,.65);background:#160B12}
.gpu-prog.error .gpu-prog-phase{color:#FCA5A5}
.gpu-prog.error .gpu-spin{animation:none;border-color:#E63946;background:#E63946}
.gpu-prog:not(.active):not(.error) .gpu-spin{display:none}
.gpu-prog-top{display:flex;justify-content:space-between;align-items:center;gap:6px;font-family:var(--mono);font-size:11px}
.gpu-prog-phase{color:#34D399;font-weight:700;display:flex;align-items:center;gap:6px;min-width:0}
.gpu-prog:not(.active):not(.error) .gpu-prog-phase{color:var(--muted);font-weight:600}
.gpu-spin{width:11px;height:11px;border:2px solid rgba(52,211,153,.3);border-top-color:#34D399;border-radius:50%;animation:gspin .75s linear infinite;flex:none}
@keyframes gspin{to{transform:rotate(360deg)}}
.gpu-bar-bg{height:6px;background:#172238;border-radius:999px;overflow:hidden;position:relative}
.gpu-bar-fill{height:100%;width:0%;background:linear-gradient(90deg,#10B981,#FFAA3A);border-radius:999px;transition:width .35s ease}
.gpu-kpis{display:grid;grid-template-columns:repeat(3,1fr);gap:5px;font-family:var(--mono);font-size:10.5px;font-variant-numeric:tabular-nums;color:#CBD5E1}
.gpu-kpis span{padding:3px 6px;border-radius:5px;background:rgba(255,255,255,.04);border:1px solid var(--border);text-align:center;white-space:nowrap}
.gpu-stream{font-family:var(--mono);font-size:10.5px;color:#7DD3FC;background:#040812;border:1px solid #1E293B;border-radius:6px;padding:5px 7px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.side-actions{display:flex;flex-direction:column;gap:6px;margin-top:auto;padding-top:2px;flex:none}
.side-actions-sub{display:grid;grid-template-columns:1fr 1fr;gap:6px}
.side-actions .btn{height:34px;width:100%;min-width:0}
.side-actions-sub .btn{height:30px;font-size:11.5px}
.pill-link{text-decoration:none;transition:border-color .12s,color .12s}
.pill-link:hover{border-color:var(--accent);color:#fff}
.btn.upload.live-gex{background:var(--green);border-color:var(--green);color:#04281B;font-weight:700}
.btn.upload.live-gex:hover:not(:disabled){background:#34D399;border-color:#34D399;color:#04281B}
.btn.session-reset{border-color:rgba(255,170,58,.45);color:#FFCA7A;background:rgba(255,170,58,.08)}
.btn.session-reset:hover:not(:disabled){border-color:var(--accent);background:rgba(255,170,58,.2);color:#fff}
.crop-ack{display:none;align-items:flex-start;gap:7px;padding:7px 9px;border-radius:8px;background:rgba(16,185,129,.08);border:1px solid rgba(16,185,129,.35);font-size:11px;line-height:1.35;color:#D1FAE5;cursor:pointer;user-select:none}
.crop-ack input{width:14px;height:14px;margin-top:1px;accent-color:var(--green);cursor:pointer;flex:none}
.repair-bar{display:none;align-items:center;justify-content:space-between;gap:12px;padding:7px 16px;background:rgba(255,170,58,.12);border-bottom:1px solid rgba(255,170,58,.42);color:#FDE68A;font-size:12px;line-height:1.4}
.repair-bar.active{display:flex}
.repair-bar.success{background:rgba(16,185,129,.13);border-bottom-color:rgba(16,185,129,.45);color:#A7F3D0}
.bc-card{background:linear-gradient(180deg,rgba(16,185,129,.1),#0C1322);border:1px solid rgba(16,185,129,.42)}
.bc-payload{font-family:var(--mono);font-size:11px;color:#A7F3D0;background:#070D19;border:1px solid #1E293B;border-radius:6px;padding:6px 8px;word-break:break-all;user-select:text;-webkit-user-select:text}
.live-draw-bar{display:none;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;padding:8px 16px;background:linear-gradient(90deg,rgba(16,185,129,.16),rgba(8,14,26,.96));border-bottom:1px solid rgba(16,185,129,.5);color:#A7F3D0;font-family:var(--mono);font-size:11.5px;font-variant-numeric:tabular-nums}
.live-draw-bar.active{display:flex}
.live-draw-bar.error{background:rgba(230,57,70,.16);border-bottom-color:rgba(230,57,70,.55);color:#FCA5A5}
.live-draw-bar.error .gpu-spin{animation:none;border-color:#E63946;background:#E63946}
.ld-left{display:flex;align-items:center;gap:9px;min-width:0;flex:1}
.ld-phase{font-weight:700;color:#6EE7B7;white-space:nowrap}
.live-draw-bar.error .ld-phase{color:#FCA5A5}
.ld-stream{color:#7DD3FC;font-size:11px;background:#040812;border:1px solid #1E293B;border-radius:6px;padding:3px 8px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:420px}
.ld-right{display:flex;align-items:center;gap:6px;flex-wrap:wrap}
.ld-kpi{padding:3px 8px;border-radius:6px;background:rgba(255,255,255,.06);border:1px solid var(--border);color:#E2E8F0;white-space:nowrap}
.ld-kpi.acc{border-color:rgba(16,185,129,.45);color:#6EE7B7}
.ld-bar-wrap{width:110px;height:7px;background:#172238;border-radius:999px;overflow:hidden}
.ld-bar-fill{height:100%;width:10%;background:linear-gradient(90deg,#10B981,#FFAA3A);border-radius:999px;transition:width .35s ease}
.ai-extract-hdr{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:7px;flex-wrap:wrap}
.ai-doc-badge{display:inline-flex;align-items:center;padding:2px 8px;border-radius:999px;background:rgba(16,185,129,.16);border:1px solid rgba(16,185,129,.45);color:#6EE7B7;font-family:var(--mono);font-size:10.5px;font-weight:700;letter-spacing:.02em}
.ai-md-h{font-weight:800;color:#FFCA7A;font-size:12px;margin:8px 0 3px;letter-spacing:.01em}
.ai-md-h:first-child{margin-top:0}
.ai-code{margin:6px 0;padding:8px 9px;border-radius:7px;background:#050A14;border:1px solid #1E293B;font-family:var(--mono);font-size:10.5px;line-height:1.45;color:#A7F3D0;overflow-x:auto;white-space:pre;max-height:260px}
.ai-inline-code{font-family:var(--mono);font-size:11px;padding:1px 4px;border-radius:4px;background:rgba(255,255,255,.08);color:#7DD3FC}
'''

SHARED_JS_CORE = r'''
const SVG_NS = 'http://www.w3.org/2000/svg';
const SHAPE_SEL = 'path,rect,circle,ellipse,polygon,polyline,line,use,text';
const PH_ICONS = __PH_ICONS_JSON__;
function phIcon(name, size = 14, extraCls = '') {
  const body = PH_ICONS[name] || '';
  const cls = extraCls ? ('ph-ic ' + extraCls) : 'ph-ic';
  return `<svg class="${cls}" width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${body}</svg>`;
}

function parseSvgSafe(svgStr) {
  const doc = new DOMParser().parseFromString(svgStr || '', 'image/svg+xml');
  const root = doc.documentElement;
  if (root && root.nodeName.toLowerCase() === 'svg' && !doc.querySelector('parsererror')) {
    if (!root.getAttribute('xmlns')) root.setAttribute('xmlns', SVG_NS);
    return root;
  }
  const hdoc = new DOMParser().parseFromString(svgStr || '', 'text/html');
  const found = hdoc.querySelector('svg');
  if (found) {
    const imp = document.importNode(found, true);
    if (!imp.getAttribute('xmlns')) imp.setAttribute('xmlns', SVG_NS);
    return imp;
  }
  const empty = document.createElementNS(SVG_NS, 'svg');
  empty.setAttribute('xmlns', SVG_NS);
  empty.setAttribute('viewBox', '0 0 1000 700');
  return empty;
}

let mode = 'split';
let activeTab = 'inspector';
let sidebarOpen = true;
let liveDrawingActive = false;
let activeLiveJobId = null;
let activeLiveApiBase = '';
let wire = false;
let showRulers = true;
let snapEnabled = true;
let buildPct = 100;
let playTimer = null;
let zoom = 1;
let baseFitW = 0;
let origZoom = 1;
let origBaseFitW = 0;
let syncPanes = true;
let origFullscreen = false;
let _syncingScroll = false;
let lockAspect = true;
let spaceDown = false;

function setSidebarOpen(open, announce = false) {
  sidebarOpen = Boolean(open);
  const m = document.querySelector('.main');
  if (m) m.classList.toggle('sidebar-collapsed', !sidebarOpen);
  const b = document.getElementById('btnToggleSidebar');
  if (b) {
    b.classList.toggle('active', sidebarOpen);
    b.setAttribute('aria-expanded', sidebarOpen ? 'true' : 'false');
    b.innerHTML = phIcon('sidebar', 14) + '<span>Inspektor</span>';
  }
  if (typeof updateFullscreenButtons === 'function') updateFullscreenButtons();
  const refit = () => {
    if (Math.abs(zoom - 1) < 0.02) { baseFitW = 0; applyZoom(); }
    if (Math.abs(origZoom - 1) < 0.02) { origBaseFitW = 0; if (typeof applyOrigZoom === 'function') applyOrigZoom(); }
    renderGizmo(); drawRulers();
  };
  requestAnimationFrame(refit);
  setTimeout(refit, 210);
  if (announce) showToast(sidebarOpen ? 'Inspektor eingeblendet' : 'Inspektor ausgeblendet (maximale Zeichenfläche)');
}

let masterSvg = null;
let uiLayer = null;
let selectedEls = [];
let textNodes = [];
let allEditable = [];

let userGuides = []; // { id, axis: 'h'|'v', pos } in root SVG viewBox units
let nextGuideId = 1;
let activeSmartLines = []; // { axis: 'h'|'v', pos, from, to }
let marqueeRect = null; // { x1, y1, x2, y2 } in root SVG coords
let cursorSvgPt = null; // { x, y } in root SVG coords for ruler tracking

let undoStack = [];
let redoStack = [];
let dragOp = null;
let panOp = null;
let toastTimer = null;

const r2 = n => Math.round(n * 100) / 100;
const r3 = n => Math.round(n * 1000) / 1000;
const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
const primarySel = () => selectedEls.length ? selectedEls[selectedEls.length - 1] : null;

function showToast(msg) {
  let el = document.getElementById('canvasToast');
  if (!el) {
    el = document.createElement('div');
    el.id = 'canvasToast';
    el.className = 'canvas-toast';
    document.getElementById('canvasArea').appendChild(el);
  }
  el.textContent = msg;
  el.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove('show'), 1800);
}

function rgbToHex(val) {
  if (!val || val === 'none' || val === 'transparent') return null;
  val = val.trim();
  if (val.startsWith('#')) {
    if (val.length === 4) return '#' + val[1]+val[1]+val[2]+val[2]+val[3]+val[3];
    return val.slice(0, 7).toLowerCase();
  }
  const m = val.match(/rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)/i);
  if (!m) return null;
  return '#' + [1,2,3].map(i => Number(m[i]).toString(16).padStart(2,'0')).join('');
}

function getViewBoxObj(svg) {
  const vb = (svg.getAttribute('viewBox') || '0 0 1024 768').trim().split(/[\s,]+/).map(Number);
  return { x: vb[0]||0, y: vb[1]||0, w: vb[2]||1024, h: vb[3]||768 };
}

function isInNonDrawable(el) {
  let cur = el;
  while (cur && cur !== masterSvg) {
    const tag = (cur.tagName || '').toLowerCase();
    if (tag === 'defs' || tag === 'symbol' || tag === 'clippath' || tag === 'mask' || tag === 'pattern' || tag === 'marker') return true;
    if (cur.getAttribute && cur.getAttribute('data-studio-ui') === '1') return true;
    cur = cur.parentNode;
  }
  return false;
}

function isBackgroundEl(el) {
  let cur = el;
  while (cur && cur !== masterSvg) {
    if (cur.getAttribute && cur.getAttribute('id') === 'background') return true;
    cur = cur.parentNode;
  }
  try {
    const vb = getViewBoxObj(masterSvg);
    const bb = el.getBBox();
    if (bb.width >= vb.w * 0.92 && bb.height >= vb.h * 0.92) return true;
  } catch {}
  return false;
}

function svgPt(matrix, x, y) {
  const pt = masterSvg.createSVGPoint();
  pt.x = x; pt.y = y;
  return pt.matrixTransform(matrix);
}

function clientToElSpace(parentEl, clientX, clientY) {
  const ctm = parentEl.getScreenCTM();
  if (!ctm) return { x: 0, y: 0 };
  const p = svgPt(ctm.inverse(), clientX, clientY);
  return { x: p.x, y: p.y };
}

function clientToRootSvg(clientX, clientY) {
  if (!masterSvg) return { x: 0, y: 0 };
  return clientToElSpace(masterSvg, clientX, clientY);
}

function getElRootBox(el) {
  const sCtm = masterSvg && masterSvg.getScreenCTM();
  if (!sCtm || !el.getBoundingClientRect) return null;
  const r = el.getBoundingClientRect();
  if (r.width === 0 && r.height === 0) return null;
  const inv = sCtm.inverse();
  const p1 = svgPt(inv, r.left, r.top);
  const p2 = svgPt(inv, r.right, r.bottom);
  const x1 = Math.min(p1.x, p2.x), x2 = Math.max(p1.x, p2.x);
  const y1 = Math.min(p1.y, p2.y), y2 = Math.max(p1.y, p2.y);
  return { x1, y1, x2, y2, cx: (x1+x2)/2, cy: (y1+y2)/2, w: x2-x1, h: y2-y1 };
}

function getSelectionRootBox(els) {
  let x1 = Infinity, y1 = Infinity, x2 = -Infinity, y2 = -Infinity;
  els.forEach(el => {
    const b = getElRootBox(el);
    if (!b) return;
    if (b.x1 < x1) x1 = b.x1;
    if (b.y1 < y1) y1 = b.y1;
    if (b.x2 > x2) x2 = b.x2;
    if (b.y2 > y2) y2 = b.y2;
  });
  if (!isFinite(x1)) return null;
  return { x1, y1, x2, y2, cx: (x1+x2)/2, cy: (y1+y2)/2, w: x2-x1, h: y2-y1 };
}

function rootDeltaToParent(el, rdx, rdy) {
  const pCtm = el.parentNode && el.parentNode.getScreenCTM();
  const sCtm = masterSvg && masterSvg.getScreenCTM();
  if (!pCtm || !sCtm) return { dx: rdx, dy: rdy };
  const m = pCtm.inverse().multiply(sCtm);
  return { dx: m.a * rdx + m.c * rdy, dy: m.b * rdx + m.d * rdy };
}

function nudgeElRoot(el, rdx, rdy) {
  const st = { ...ensureElState(el) };
  const d = rootDeltaToParent(el, rdx, rdy);
  st.tx = r2(st.tx + d.dx);
  st.ty = r2(st.ty + d.dy);
  applyElState(el, st);
}

// --- Element Transform State ---
function ensureElState(el) {
  const raw = el.getAttribute('data-st');
  if (raw) { try { return JSON.parse(raw); } catch {} }
  const baseTf = el.getAttribute('transform') || '';
  let bx0 = 0, by0 = 0, bx1 = 20, by1 = 20;
  try {
    const bb = el.getBBox();
    const pCtm = el.parentNode && el.parentNode.getScreenCTM ? el.parentNode.getScreenCTM() : null;
    const eCtm = el.getScreenCTM ? el.getScreenCTM() : null;
    if (pCtm && eCtm) {
      const rel = pCtm.inverse().multiply(eCtm);
      const pts = [
        svgPt(rel, bb.x, bb.y),
        svgPt(rel, bb.x + bb.width, bb.y),
        svgPt(rel, bb.x + bb.width, bb.y + bb.height),
        svgPt(rel, bb.x, bb.y + bb.height),
      ];
      bx0 = Math.min(...pts.map(p => p.x)); bx1 = Math.max(...pts.map(p => p.x));
      by0 = Math.min(...pts.map(p => p.y)); by1 = Math.max(...pts.map(p => p.y));
    } else {
      bx0 = bb.x; by0 = bb.y; bx1 = bb.x + bb.width; by1 = bb.y + bb.height;
    }
  } catch {}
  const hw = Math.max(4, (bx1 - bx0) / 2);
  const hh = Math.max(4, (by1 - by0) / 2);
  const cx = (bx0 + bx1) / 2, cy = (by0 + by1) / 2;
  const st = { tx: 0, ty: 0, sx: 1, sy: 1, rot: 0, cx: r2(cx), cy: r2(cy), hw: r2(hw), hh: r2(hh), baseTf };
  if (masterSvg && masterSvg.isConnected) el.setAttribute('data-st', JSON.stringify(st));
  return st;
}

function applyElState(el, st) {
  el.setAttribute('data-st', JSON.stringify(st));
  const parts = [];
  if (Math.abs(st.tx) > 0.01 || Math.abs(st.ty) > 0.01) parts.push(`translate(${r2(st.tx)} ${r2(st.ty)})`);
  const hasRot = Math.abs(st.rot) > 0.01;
  const hasScale = Math.abs(st.sx - 1) > 0.0005 || Math.abs(st.sy - 1) > 0.0005;
  if (hasRot || hasScale) {
    parts.push(`translate(${r2(st.cx)} ${r2(st.cy)})`);
    if (hasRot) parts.push(`rotate(${r2(st.rot)})`);
    if (hasScale) parts.push(`scale(${r3(st.sx)} ${r3(st.sy)})`);
    parts.push(`translate(${r2(-st.cx)} ${r2(-st.cy)})`);
  }
  if (st.baseTf) parts.push(st.baseTf);
  if (parts.length) el.setAttribute('transform', parts.join(' '));
  else el.removeAttribute('transform');
}

// --- Undo / Redo ---
function captureSnapshot() {
  if (!masterSvg) return '';
  if (uiLayer && uiLayer.parentNode === masterSvg) masterSvg.removeChild(uiLayer);
  const snap = masterSvg.innerHTML;
  if (uiLayer) masterSvg.appendChild(uiLayer);
  return snap;
}

function pushHistory() {
  const snap = captureSnapshot();
  if (undoStack.length && undoStack[undoStack.length - 1] === snap) return;
  undoStack.push(snap);
  if (undoStack.length > 40) undoStack.shift();
  redoStack = [];
  updateHistoryBtns();
}

function restoreSnapshot(snap) {
  if (!masterSvg) return;
  selectedEls = [];
  masterSvg.innerHTML = snap;
  ensureUiLayer();
  indexSvgNodes();
  renderGizmo();
  renderInspector();
  renderLayerList();
  renderTextList();
  applyBuild();
  if (mode === 'code') renderView();
  updateHistoryBtns();
}

function doUndo() {
  if (undoStack.length <= 1) return;
  redoStack.push(undoStack.pop());
  restoreSnapshot(undoStack[undoStack.length - 1]);
  showToast('Rückgängig');
}

function doRedo() {
  if (!redoStack.length) return;
  const next = redoStack.pop();
  undoStack.push(next);
  restoreSnapshot(next);
  showToast('Wiederhergestellt');
}

function updateHistoryBtns() {
  const u = document.getElementById('btnUndo');
  const r = document.getElementById('btnRedo');
  const fu = document.getElementById('btnFsUndo');
  const fr = document.getElementById('btnFsRedo');
  const canU = undoStack.length > 1;
  const canR = redoStack.length > 0;
  if (u) u.disabled = !canU;
  if (r) r.disabled = !canR;
  if (fu) fu.disabled = !canU;
  if (fr) fr.disabled = !canR;
}

// --- Clean SVG Export ---
function getSvgStr() {
  const clone = masterSvg.cloneNode(true);
  clone.style.width = ''; clone.style.height = ''; clone.style.maxWidth = ''; clone.style.maxHeight = '';
  if (clone.getAttribute('style') === '') clone.removeAttribute('style');
  clone.querySelectorAll('[data-studio-ui="1"]').forEach(n => n.remove());
  clone.querySelectorAll('*').forEach(n => {
    n.removeAttribute('data-st');
    n.removeAttribute('data-editable');
    n.removeAttribute('data-eid');
    n.removeAttribute('data-atomic');
    n.removeAttribute('data-barcode-format');
    n.removeAttribute('data-barcode-text');
    n.classList.remove('sel-text');
    if (n.getAttribute('class') === '') n.removeAttribute('class');
    if (n.style && n.style.opacity === '0' && buildPct < 100) n.style.opacity = '';
  });
  return new XMLSerializer().serializeToString(clone);
}

// --- Indexing ---
function ensureUiLayer() {
  masterSvg.querySelectorAll('[data-studio-ui="1"]').forEach(n => n.remove());
  uiLayer = document.createElementNS(SVG_NS, 'g');
  uiLayer.setAttribute('data-studio-ui', '1');
  masterSvg.appendChild(uiLayer);
}

function findSemanticGroup(el) {
  let cur = el.parentNode;
  while (cur && cur !== masterSvg) {
    if (cur.tagName && cur.tagName.toLowerCase() === 'g' && cur.getAttribute('id') && cur.getAttribute('id') !== 'background') {
      return cur;
    }
    cur = cur.parentNode;
  }
  return null;
}

function describeEl(el) {
  const tag = el.tagName.toLowerCase();
  const id = el.getAttribute('id');
  if (tag === 'g') return id ? `<g#${id}>` : '<g>';
  if (tag === 'text') {
    const txt = (el.textContent || '').trim().slice(0, 26);
    return txt ? `„${txt}“` : '<text>';
  }
  const pid = findSemanticGroup(el);
  return pid ? `<${tag}> · #${pid.getAttribute('id')}` : `<${tag}>`;
}

function indexSvgNodes() {
  textNodes = [];
  allEditable = [];
  let seq = 1;
  masterSvg.querySelectorAll(SHAPE_SEL).forEach(el => {
    if (isInNonDrawable(el)) return;
    el.setAttribute('data-eid', 'e' + (seq++));
    const isBg = isBackgroundEl(el);
    if (!isBg) el.setAttribute('data-editable', '1');
    else el.removeAttribute('data-editable');
    if (el.tagName.toLowerCase() === 'text') textNodes.push(el);
    allEditable.push(el);
  });
  masterSvg.querySelectorAll('g[id]').forEach(g => {
    if (isInNonDrawable(g)) return;
    if (!g.getAttribute('data-eid')) g.setAttribute('data-eid', 'g' + (seq++));
  });
}

// --- Selection (Single & Multi) ---
function setSelection(els, opts = {}) {
  const uniq = [];
  (els || []).forEach(el => {
    if (el && masterSvg && masterSvg.contains(el) && !uniq.includes(el)) uniq.push(el);
  });
  selectedEls = uniq;
  if (selectedEls.length && (mode === 'code' || mode === 'curtain') && opts.fromList) {
    mode = 'split';
    document.querySelectorAll('[data-mode]').forEach(x => x.classList.toggle('active', x.dataset.mode === mode));
    renderView();
  }
  textNodes.forEach(n => n.classList.toggle('sel-text', selectedEls.includes(n)));
  if (selectedEls.length && opts.switchToInspector !== false) {
    if (!sidebarOpen && !liveDrawingActive) setSidebarOpen(true, false);
    if (activeTab !== 'inspector') setSidebarTab('inspector');
  }
  renderGizmo();
  renderInspector();
  highlightSidebarLists(opts.scrollList);
}

function selectElement(el, opts = {}) {
  setSelection(el ? [el] : [], opts);
}

function toggleSelectElement(el, opts = {}) {
  if (!el) return;
  if (selectedEls.includes(el)) {
    setSelection(selectedEls.filter(x => x !== el), opts);
  } else {
    setSelection([...selectedEls, el], opts);
  }
}

// --- Rulers (Canvas 2D synced to SVG CTM & Scroll) ---
function chooseTickStep(pxPerUnit) {
  const candidates = [5, 10, 20, 25, 50, 100, 200, 250, 500];
  for (const s of candidates) {
    if (s * pxPerUnit >= 48) return s;
  }
  return 500;
}

function drawRulers() {
  if (!showRulers || !masterSvg || !masterSvg.isConnected || mode === 'curtain' || mode === 'code') return;
  const rx = document.getElementById('rulerX');
  const ry = document.getElementById('rulerY');
  if (!rx || !ry) return;
  const sCtm = masterSvg.getScreenCTM();
  if (!sCtm) return;
  const dpr = window.devicePixelRatio || 1;
  const pxPerUnitX = Math.max(0.01, Math.hypot(sCtm.a, sCtm.b));
  const pxPerUnitY = Math.max(0.01, Math.hypot(sCtm.c, sCtm.d));

  // Horizontal ruler
  const rxb = rx.getBoundingClientRect();
  if (rxb.width > 10) {
    rx.width = Math.round(rxb.width * dpr);
    rx.height = Math.round(rxb.height * dpr);
    const ctx = rx.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = '#0C1322';
    ctx.fillRect(0, 0, rxb.width, rxb.height);

    const inv = sCtm.inverse();
    const uStart = svgPt(inv, rxb.left, rxb.bottom).x;
    const uEnd = svgPt(inv, rxb.right, rxb.bottom).x;
    const major = chooseTickStep(pxPerUnitX);
    const minor = major / 5;
    const firstMinor = Math.floor(uStart / minor) * minor;

    ctx.strokeStyle = '#334155';
    ctx.fillStyle = '#94A3B8';
    ctx.font = '10px ui-monospace, SFMono-Regular, Menlo, monospace';
    ctx.textBaseline = 'top';

    for (let u = firstMinor; u <= uEnd + minor; u += minor) {
      const sx = svgPt(sCtm, u, 0).x - rxb.left;
      if (sx < -2 || sx > rxb.width + 2) continue;
      const isMajor = Math.abs(Math.round(u / major) * major - u) < minor * 0.1;
      ctx.beginPath();
      ctx.moveTo(Math.round(sx) + 0.5, isMajor ? 2 : 14);
      ctx.lineTo(Math.round(sx) + 0.5, rxb.height);
      ctx.stroke();
      if (isMajor) ctx.fillText(String(Math.round(u)), Math.round(sx) + 3, 2);
    }

    // Guide ticks on top ruler
    userGuides.filter(g => g.axis === 'v').forEach(g => {
      const sx = svgPt(sCtm, g.pos, 0).x - rxb.left;
      ctx.fillStyle = '#38BDF8';
      ctx.fillRect(sx - 2, 0, 4, rxb.height);
    });

    // Live cursor marker
    if (cursorSvgPt) {
      const cx = svgPt(sCtm, cursorSvgPt.x, 0).x - rxb.left;
      ctx.strokeStyle = '#FFAA3A';
      ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.moveTo(cx, 0); ctx.lineTo(cx, rxb.height); ctx.stroke();
    }
  }

  // Vertical ruler
  const ryb = ry.getBoundingClientRect();
  if (ryb.height > 10) {
    ry.width = Math.round(ryb.width * dpr);
    ry.height = Math.round(ryb.height * dpr);
    const ctx = ry.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = '#0C1322';
    ctx.fillRect(0, 0, ryb.width, ryb.height);

    const inv = sCtm.inverse();
    const uStart = svgPt(inv, ryb.right, ryb.top).y;
    const uEnd = svgPt(inv, ryb.right, ryb.bottom).y;
    const major = chooseTickStep(pxPerUnitY);
    const minor = major / 5;
    const firstMinor = Math.floor(uStart / minor) * minor;

    ctx.strokeStyle = '#334155';
    ctx.fillStyle = '#94A3B8';
    ctx.font = '10px ui-monospace, SFMono-Regular, Menlo, monospace';
    ctx.textBaseline = 'top';

    for (let u = firstMinor; u <= uEnd + minor; u += minor) {
      const sy = svgPt(sCtm, 0, u).y - ryb.top;
      if (sy < -2 || sy > ryb.height + 2) continue;
      const isMajor = Math.abs(Math.round(u / major) * major - u) < minor * 0.1;
      ctx.beginPath();
      ctx.moveTo(isMajor ? 2 : 14, Math.round(sy) + 0.5);
      ctx.lineTo(ryb.width, Math.round(sy) + 0.5);
      ctx.stroke();
      if (isMajor) {
        ctx.save();
        ctx.translate(2, Math.round(sy) + 3);
        ctx.rotate(-Math.PI / 2);
        ctx.fillText(String(Math.round(u)), -28, 0);
        ctx.restore();
      }
    }

    userGuides.filter(g => g.axis === 'h').forEach(g => {
      const sy = svgPt(sCtm, 0, g.pos).y - ryb.top;
      ctx.fillStyle = '#38BDF8';
      ctx.fillRect(0, sy - 2, ryb.width, 4);
    });

    if (cursorSvgPt) {
      const cy = svgPt(sCtm, 0, cursorSvgPt.y).y - ryb.top;
      ctx.strokeStyle = '#FFAA3A';
      ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.moveTo(0, cy); ctx.lineTo(ryb.width, cy); ctx.stroke();
    }
  }
  drawOrigRulers();
}

function drawOrigRulers() {
  if (!showRulers || !masterSvg || mode !== 'split') return;
  const rx = document.getElementById('origRulerX');
  const ry = document.getElementById('origRulerY');
  const img = document.getElementById('origImgEl');
  if (!rx || !ry || !img) return;
  const ir = img.getBoundingClientRect();
  if (ir.width < 10 || ir.height < 10) return;
  const vb = getViewBoxObj(masterSvg);
  const dpr = window.devicePixelRatio || 1;
  const pxPerUnitX = Math.max(0.01, ir.width / Math.max(1, vb.w));
  const pxPerUnitY = Math.max(0.01, ir.height / Math.max(1, vb.h));
  const uToSX = u => ir.left + (u - vb.x) * pxPerUnitX;
  const sxToU = sx => vb.x + (sx - ir.left) / pxPerUnitX;
  const uToSY = u => ir.top + (u - vb.y) * pxPerUnitY;
  const syToU = sy => vb.y + (sy - ir.top) / pxPerUnitY;

  const rxb = rx.getBoundingClientRect();
  if (rxb.width > 10) {
    rx.width = Math.round(rxb.width * dpr);
    rx.height = Math.round(rxb.height * dpr);
    const ctx = rx.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = '#0C1322';
    ctx.fillRect(0, 0, rxb.width, rxb.height);

    const uStart = sxToU(rxb.left);
    const uEnd = sxToU(rxb.right);
    const major = chooseTickStep(pxPerUnitX);
    const minor = major / 5;
    const firstMinor = Math.floor(uStart / minor) * minor;

    ctx.strokeStyle = '#334155';
    ctx.fillStyle = '#94A3B8';
    ctx.font = '10px ui-monospace, SFMono-Regular, Menlo, monospace';
    ctx.textBaseline = 'top';
    for (let u = firstMinor; u <= uEnd + minor; u += minor) {
      const sx = uToSX(u) - rxb.left;
      if (sx < -2 || sx > rxb.width + 2) continue;
      const isMajor = Math.abs(Math.round(u / major) * major - u) < minor * 0.1;
      ctx.beginPath();
      ctx.moveTo(Math.round(sx) + 0.5, isMajor ? 2 : 14);
      ctx.lineTo(Math.round(sx) + 0.5, rxb.height);
      ctx.stroke();
      if (isMajor) ctx.fillText(String(Math.round(u)), Math.round(sx) + 3, 2);
    }
    userGuides.filter(g => g.axis === 'v').forEach(g => {
      const sx = uToSX(g.pos) - rxb.left;
      ctx.fillStyle = '#38BDF8';
      ctx.fillRect(sx - 2, 0, 4, rxb.height);
    });
    if (cursorSvgPt) {
      const cx = uToSX(cursorSvgPt.x) - rxb.left;
      ctx.strokeStyle = '#FFAA3A';
      ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.moveTo(cx, 0); ctx.lineTo(cx, rxb.height); ctx.stroke();
    }
  }

  const ryb = ry.getBoundingClientRect();
  if (ryb.height > 10) {
    ry.width = Math.round(ryb.width * dpr);
    ry.height = Math.round(ryb.height * dpr);
    const ctx = ry.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = '#0C1322';
    ctx.fillRect(0, 0, ryb.width, ryb.height);

    const uStart = syToU(ryb.top);
    const uEnd = syToU(ryb.bottom);
    const major = chooseTickStep(pxPerUnitY);
    const minor = major / 5;
    const firstMinor = Math.floor(uStart / minor) * minor;

    ctx.strokeStyle = '#334155';
    ctx.fillStyle = '#94A3B8';
    ctx.font = '10px ui-monospace, SFMono-Regular, Menlo, monospace';
    ctx.textBaseline = 'top';
    for (let u = firstMinor; u <= uEnd + minor; u += minor) {
      const sy = uToSY(u) - ryb.top;
      if (sy < -2 || sy > ryb.height + 2) continue;
      const isMajor = Math.abs(Math.round(u / major) * major - u) < minor * 0.1;
      ctx.beginPath();
      ctx.moveTo(isMajor ? 2 : 14, Math.round(sy) + 0.5);
      ctx.lineTo(ryb.width, Math.round(sy) + 0.5);
      ctx.stroke();
      if (isMajor) {
        ctx.save();
        ctx.translate(2, Math.round(sy) + 3);
        ctx.rotate(-Math.PI / 2);
        ctx.fillText(String(Math.round(u)), -28, 0);
        ctx.restore();
      }
    }
    userGuides.filter(g => g.axis === 'h').forEach(g => {
      const sy = uToSY(g.pos) - ryb.top;
      ctx.fillStyle = '#38BDF8';
      ctx.fillRect(0, sy - 2, ryb.width, 4);
    });
    if (cursorSvgPt) {
      const cy = uToSY(cursorSvgPt.y) - ryb.top;
      ctx.strokeStyle = '#FFAA3A';
      ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.moveTo(0, cy); ctx.lineTo(ryb.width, cy); ctx.stroke();
    }
  }
}

function renderOrigOverlay() {
  const ov = document.getElementById('origOverlaySvg');
  const img = document.getElementById('origImgEl');
  if (!ov || !masterSvg) return;
  ov.innerHTML = '';
  const vb = getViewBoxObj(masterSvg);
  ov.setAttribute('viewBox', `${vb.x} ${vb.y} ${vb.w} ${vb.h}`);
  ov.setAttribute('preserveAspectRatio', 'none');
  const ir = img ? img.getBoundingClientRect() : null;
  const s = (ir && ir.width > 10) ? (vb.w / ir.width) : 1;

  // Mirror user guides onto Original for pixel-exact visual cross-check
  userGuides.forEach(gd => {
    const ln = document.createElementNS(SVG_NS, 'line');
    if (gd.axis === 'h') {
      ln.setAttribute('x1', vb.x); ln.setAttribute('x2', vb.x + vb.w);
      ln.setAttribute('y1', r2(gd.pos)); ln.setAttribute('y2', r2(gd.pos));
    } else {
      ln.setAttribute('y1', vb.y); ln.setAttribute('y2', vb.y + vb.h);
      ln.setAttribute('x1', r2(gd.pos)); ln.setAttribute('x2', r2(gd.pos));
    }
    ln.setAttribute('stroke', '#0EA5E9');
    ln.setAttribute('stroke-width', r2(1.3 * s));
    ln.setAttribute('stroke-dasharray', `${r2(6 * s)} ${r2(3 * s)}`);
    ov.appendChild(ln);
  });

  // Highlight hovered/selected Optik-Check proposal target region directly on Original!
  const activePid = (typeof visualHoverProposalId !== 'undefined' && visualHoverProposalId)
    || (typeof visualSelectedProposalId !== 'undefined' && visualSelectedProposalId);
  if (activePid && typeof visualCheckState !== 'undefined' && visualCheckState && Array.isArray(visualCheckState.proposals)) {
    const p = visualCheckState.proposals.find(x => x.id === activePid);
    if (p && p.status === 'pending') {
      const liveEl = masterSvg.querySelector('[data-eid="' + CSS.escape(p.eid) + '"]');
      const b = liveEl ? getElRootBox(liveEl) : (Array.isArray(p.vb_box) && p.vb_box.length === 4 ? {
        x1: p.vb_box[0], y1: p.vb_box[1], x2: p.vb_box[2], y2: p.vb_box[3],
        w: p.vb_box[2] - p.vb_box[0], h: p.vb_box[3] - p.vb_box[1],
      } : null);
      if (b && b.w > 0 && b.h > 0) {
        const pad = s * 4;
        const tx1 = p.type === 'move' ? (b.x1 + Number(p.dx || 0)) : b.x1;
        const ty1 = p.type === 'move' ? (b.y1 + Number(p.dy || 0)) : b.y1;
        const rect = document.createElementNS(SVG_NS, 'rect');
        rect.setAttribute('x', r2(tx1 - pad));
        rect.setAttribute('y', r2(ty1 - pad));
        rect.setAttribute('width', r2(b.w + pad * 2));
        rect.setAttribute('height', r2(b.h + pad * 2));
        rect.setAttribute('rx', r2(s * 3));
        rect.setAttribute('fill', p.type === 'text' ? 'rgba(99,102,241,0.16)' : 'rgba(16,185,129,0.16)');
        rect.setAttribute('stroke', p.type === 'text' ? '#818CF8' : '#10B981');
        rect.setAttribute('stroke-width', r2(s * 2.4));
        rect.setAttribute('stroke-dasharray', `${r2(s * 6)} ${r2(s * 4)}`);
        ov.appendChild(rect);
      }
    }
  }
}

// --- User Guides Management ---
function addUserGuide(axis, pos) {
  const vb = getViewBoxObj(masterSvg);
  const p = pos != null ? r2(pos) : r2(axis === 'h' ? vb.y + vb.h / 2 : vb.x + vb.w / 2);
  const g = { id: nextGuideId++, axis, pos: p };
  userGuides.push(g);
  renderGizmo();
  drawRulers();
  renderInspector();
  return g;
}

function removeUserGuide(id) {
  userGuides = userGuides.filter(g => g.id !== id);
  renderGizmo();
  drawRulers();
  renderInspector();
}

function clearAllGuides() {
  if (!userGuides.length) return;
  userGuides = [];
  renderGizmo();
  drawRulers();
  renderInspector();
  showToast('Alle Hilfslinien entfernt');
}

// --- Align & Distribute Engine ---
function alignSelection(kind) {
  if (!selectedEls.length) return;
  const boxes = selectedEls.map(el => ({ el, b: getElRootBox(el) })).filter(x => x.b);
  if (!boxes.length) return;
  let ref;
  if (boxes.length === 1) {
    const vb = getViewBoxObj(masterSvg);
    ref = { x1: vb.x, y1: vb.y, x2: vb.x + vb.w, y2: vb.y + vb.h, cx: vb.x + vb.w/2, cy: vb.y + vb.h/2 };
  } else {
    const x1 = Math.min(...boxes.map(o => o.b.x1));
    const y1 = Math.min(...boxes.map(o => o.b.y1));
    const x2 = Math.max(...boxes.map(o => o.b.x2));
    const y2 = Math.max(...boxes.map(o => o.b.y2));
    ref = { x1, y1, x2, y2, cx: (x1+x2)/2, cy: (y1+y2)/2 };
  }

  boxes.forEach(({ el, b }) => {
    let dx = 0, dy = 0;
    if (kind === 'left') dx = ref.x1 - b.x1;
    else if (kind === 'centerH') dx = ref.cx - b.cx;
    else if (kind === 'right') dx = ref.x2 - b.x2;
    else if (kind === 'top') dy = ref.y1 - b.y1;
    else if (kind === 'centerV') dy = ref.cy - b.cy;
    else if (kind === 'bottom') dy = ref.y2 - b.y2;
    if (Math.abs(dx) > 0.05 || Math.abs(dy) > 0.05) nudgeElRoot(el, dx, dy);
  });

  renderGizmo();
  renderInspector();
  pushHistory();
  const labels = { left:'Links', centerH:'Horizontal mittig', right:'Rechts', top:'Oben', centerV:'Vertikal mittig', bottom:'Unten' };
  showToast('Ausgerichtet: ' + (labels[kind] || kind));
}

function distributeSelection(axis) {
  if (selectedEls.length < 3) return;
  const boxes = selectedEls.map(el => ({ el, b: getElRootBox(el) })).filter(x => x.b);
  if (boxes.length < 3) return;
  if (axis === 'h') {
    boxes.sort((a, b) => a.b.cx - b.b.cx);
    const first = boxes[0].b, last = boxes[boxes.length - 1].b;
    const totalW = boxes.reduce((acc, o) => acc + o.b.w, 0);
    const span = last.x2 - first.x1;
    const gap = (span - totalW) / (boxes.length - 1);
    if (gap >= -2) {
      let curX = first.x2 + gap;
      for (let i = 1; i < boxes.length - 1; i++) {
        nudgeElRoot(boxes[i].el, curX - boxes[i].b.x1, 0);
        curX += boxes[i].b.w + gap;
      }
    } else {
      const step = (last.cx - first.cx) / (boxes.length - 1);
      for (let i = 1; i < boxes.length - 1; i++) {
        nudgeElRoot(boxes[i].el, (first.cx + step * i) - boxes[i].b.cx, 0);
      }
    }
    showToast('Horizontal gleichmäßig verteilt');
  } else {
    boxes.sort((a, b) => a.b.cy - b.b.cy);
    const first = boxes[0].b, last = boxes[boxes.length - 1].b;
    const totalH = boxes.reduce((acc, o) => acc + o.b.h, 0);
    const span = last.y2 - first.y1;
    const gap = (span - totalH) / (boxes.length - 1);
    if (gap >= -2) {
      let curY = first.y2 + gap;
      for (let i = 1; i < boxes.length - 1; i++) {
        nudgeElRoot(boxes[i].el, 0, curY - boxes[i].b.y1);
        curY += boxes[i].b.h + gap;
      }
    } else {
      const step = (last.cy - first.cy) / (boxes.length - 1);
      for (let i = 1; i < boxes.length - 1; i++) {
        nudgeElRoot(boxes[i].el, 0, (first.cy + step * i) - boxes[i].b.cy);
      }
    }
    showToast('Vertikal gleichmäßig verteilt');
  }
  renderGizmo();
  renderInspector();
  pushHistory();
}

// --- Smart Snap Candidates ---
function buildSnapCandidates(excludeEls) {
  const excl = new Set(excludeEls);
  const xs = [], ys = [];
  const vb = getViewBoxObj(masterSvg);
  xs.push({ val: vb.x + vb.w / 2, y1: vb.y, y2: vb.y + vb.h, src: 'canvas' });
  ys.push({ val: vb.y + vb.h / 2, x1: vb.x, x2: vb.x + vb.w, src: 'canvas' });

  userGuides.forEach(g => {
    if (g.axis === 'v') xs.push({ val: g.pos, y1: vb.y, y2: vb.y + vb.h, src: 'guide' });
    else ys.push({ val: g.pos, x1: vb.x, x2: vb.x + vb.w, src: 'guide' });
  });

  allEditable.forEach(el => {
    if (isBackgroundEl(el) || el.style.display === 'none' || excl.has(el)) return;
    // Skip descendants of any excluded group
    for (const ex of excl) { if (ex.contains && ex.contains(el)) return; }
    const b = getElRootBox(el);
    if (!b || (b.w < 1 && b.h < 1)) return;
    xs.push({ val: b.x1, y1: b.y1, y2: b.y2, src: 'el' });
    xs.push({ val: b.cx, y1: b.y1, y2: b.y2, src: 'el' });
    xs.push({ val: b.x2, y1: b.y1, y2: b.y2, src: 'el' });
    ys.push({ val: b.y1, x1: b.x1, x2: b.x2, src: 'el' });
    ys.push({ val: b.cy, x1: b.x1, x2: b.x2, src: 'el' });
    ys.push({ val: b.y2, x1: b.x1, x2: b.x2, src: 'el' });
  });
  return { xs, ys };
}

function computeSmartSnap(baseBox, rawDx, rawDy, candidates, thresh) {
  const bx1 = baseBox.x1 + rawDx, bcx = baseBox.cx + rawDx, bx2 = baseBox.x2 + rawDx;
  const by1 = baseBox.y1 + rawDy, bcy = baseBox.cy + rawDy, by2 = baseBox.y2 + rawDy;
  const lines = [];

  let bestDx = 0, bestDistX = thresh + 1, hitX = null;
  for (const c of candidates.xs) {
    for (const edge of [bx1, bcx, bx2]) {
      const d = Math.abs(c.val - edge);
      if (d < bestDistX) { bestDistX = d; bestDx = c.val - edge; hitX = c; }
    }
  }
  let bestDy = 0, bestDistY = thresh + 1, hitY = null;
  for (const c of candidates.ys) {
    for (const edge of [by1, bcy, by2]) {
      const d = Math.abs(c.val - edge);
      if (d < bestDistY) { bestDistY = d; bestDy = c.val - edge; hitY = c; }
    }
  }

  const finalDx = bestDistX <= thresh ? rawDx + bestDx : rawDx;
  const finalDy = bestDistY <= thresh ? rawDy + bestDy : rawDy;
  if (bestDistX <= thresh && hitX) {
    lines.push({
      axis: 'v', pos: hitX.val,
      from: Math.min(hitX.y1, baseBox.y1 + finalDy) - 10,
      to: Math.max(hitX.y2, baseBox.y2 + finalDy) + 10,
      isGuide: hitX.src === 'guide'
    });
  }
  if (bestDistY <= thresh && hitY) {
    lines.push({
      axis: 'h', pos: hitY.val,
      from: Math.min(hitY.x1, baseBox.x1 + finalDx) - 10,
      to: Math.max(hitY.x2, baseBox.x2 + finalDx) + 10,
      isGuide: hitY.src === 'guide'
    });
  }
  return { dx: finalDx, dy: finalDy, lines };
}

// --- Gizmo, Guides, Smart Lines & Marquee Rendering ---
function getGizmoGeometry(el) {
  const st = ensureElState(el);
  const rad = st.rot * Math.PI / 180;
  const ux = Math.cos(rad), uy = Math.sin(rad);
  const vx = -Math.sin(rad), vy = Math.cos(rad);
  const cx = st.cx + st.tx, cy = st.cy + st.ty;
  const hw = st.hw * st.sx, hh = st.hh * st.sy;
  const pCtm = el.parentNode.getScreenCTM();
  const sCtm = masterSvg.getScreenCTM();
  if (!pCtm || !sCtm) return null;
  const toSvg = sCtm.inverse().multiply(pCtm);
  const pxScale = 1 / Math.max(0.001, Math.hypot(sCtm.a, sCtm.b));
  const parentPxScale = 1 / Math.max(0.001, Math.hypot(pCtm.a, pCtm.b));
  const pt = (ax, ay, extraY = 0) => svgPt(toSvg, cx + ax*hw*ux + (ay*hh + extraY)*vx, cy + ax*hw*uy + (ay*hh + extraY)*vy);
  const rotStem = -26 * parentPxScale;
  return {
    st, cx, cy, hw, hh, ux, uy, vx, vy, pxScale, toSvg,
    corners: [pt(-1,-1), pt(1,-1), pt(1,1), pt(-1,1)],
    topMid: pt(0, -1),
    rotKnob: pt(0, -1, rotStem),
    handles: [
      { id:'nw', hx:-1, hy:-1, p:pt(-1,-1), cur:'nwse-resize' },
      { id:'n',  hx: 0, hy:-1, p:pt( 0,-1), cur:'ns-resize'   },
      { id:'ne', hx: 1, hy:-1, p:pt( 1,-1), cur:'nesw-resize' },
      { id:'e',  hx: 1, hy: 0, p:pt( 1, 0), cur:'ew-resize'   },
      { id:'se', hx: 1, hy: 1, p:pt( 1, 1), cur:'nwse-resize' },
      { id:'s',  hx: 0, hy: 1, p:pt( 0, 1), cur:'ns-resize'   },
      { id:'sw', hx:-1, hy: 1, p:pt(-1, 1), cur:'nesw-resize' },
      { id:'w',  hx:-1, hy: 0, p:pt(-1, 0), cur:'ew-resize'   },
    ]
  };
}

function renderGizmo() {
  if (!uiLayer || !masterSvg) return;
  uiLayer.innerHTML = '';
  if (mode === 'curtain' || mode === 'code') return;
  const sCtm = masterSvg.getScreenCTM();
  if (!sCtm) return;
  const s = 1 / Math.max(0.001, Math.hypot(sCtm.a, sCtm.b));
  const vb = getViewBoxObj(masterSvg);

  // 0. Visual QA Diff-Overlay & Proposal Target Ghost (drawn cleanly inside uiLayer)
  if (typeof renderVisualOverlaysInUiLayer === 'function') {
    renderVisualOverlaysInUiLayer(vb, s);
  }
  if (typeof renderOrigOverlay === 'function') renderOrigOverlay();

  // 1. User Guide Lines (cyan, draggable, dblclick to remove)
  userGuides.forEach(gd => {
    const grp = document.createElementNS(SVG_NS, 'g');
    const line = document.createElementNS(SVG_NS, 'line');
    const hit = document.createElementNS(SVG_NS, 'line');
    if (gd.axis === 'h') {
      line.setAttribute('x1', vb.x - 40); line.setAttribute('x2', vb.x + vb.w + 40);
      line.setAttribute('y1', r2(gd.pos)); line.setAttribute('y2', r2(gd.pos));
      hit.setAttribute('x1', vb.x - 40); hit.setAttribute('x2', vb.x + vb.w + 40);
      hit.setAttribute('y1', r2(gd.pos)); hit.setAttribute('y2', r2(gd.pos));
      hit.style.cursor = 'ns-resize';
    } else {
      line.setAttribute('y1', vb.y - 40); line.setAttribute('y2', vb.y + vb.h + 40);
      line.setAttribute('x1', r2(gd.pos)); line.setAttribute('x2', r2(gd.pos));
      hit.setAttribute('y1', vb.y - 40); hit.setAttribute('y2', vb.y + vb.h + 40);
      hit.setAttribute('x1', r2(gd.pos)); hit.setAttribute('x2', r2(gd.pos));
      hit.style.cursor = 'ew-resize';
    }
    line.setAttribute('stroke', '#0EA5E9');
    line.setAttribute('stroke-width', r2(1.3 * s));
    line.setAttribute('stroke-dasharray', `${r2(6*s)} ${r2(3*s)}`);
    line.style.pointerEvents = 'none';
    hit.setAttribute('stroke', 'transparent');
    hit.setAttribute('stroke-width', r2(9 * s));
    hit.setAttribute('data-gizmo', 'guide');
    hit.setAttribute('data-gid', String(gd.id));
    grp.appendChild(line);
    grp.appendChild(hit);

    // Crisp edge grab-tab so guides are always easy to grab even when crossing shapes
    const tab = document.createElementNS(SVG_NS, 'rect');
    const tw = (gd.axis === 'h' ? 16 : 12) * s;
    const th = (gd.axis === 'h' ? 12 : 16) * s;
    const tx = gd.axis === 'h' ? vb.x + 2 * s : gd.pos - tw / 2;
    const ty = gd.axis === 'h' ? gd.pos - th / 2 : vb.y + 2 * s;
    tab.setAttribute('x', r2(tx)); tab.setAttribute('y', r2(ty));
    tab.setAttribute('width', r2(tw)); tab.setAttribute('height', r2(th));
    tab.setAttribute('rx', r2(3 * s));
    tab.setAttribute('fill', '#0EA5E9');
    tab.setAttribute('stroke', '#080E1A');
    tab.setAttribute('stroke-width', r2(1.2 * s));
    tab.setAttribute('data-gizmo', 'guide-handle');
    tab.setAttribute('data-gid', String(gd.id));
    tab.style.cursor = gd.axis === 'h' ? 'ns-resize' : 'ew-resize';
    grp.appendChild(tab);
    uiLayer.appendChild(grp);
  });

  // 2. Smart Alignment Lines (magenta flash during drag snap)
  activeSmartLines.forEach(sl => {
    const line = document.createElementNS(SVG_NS, 'line');
    if (sl.axis === 'v') {
      line.setAttribute('x1', r2(sl.pos)); line.setAttribute('x2', r2(sl.pos));
      line.setAttribute('y1', r2(sl.from)); line.setAttribute('y2', r2(sl.to));
    } else {
      line.setAttribute('y1', r2(sl.pos)); line.setAttribute('y2', r2(sl.pos));
      line.setAttribute('x1', r2(sl.from)); line.setAttribute('x2', r2(sl.to));
    }
    line.setAttribute('stroke', sl.isGuide ? '#38BDF8' : '#F43F5E');
    line.setAttribute('stroke-width', r2(1.4 * s));
    line.style.pointerEvents = 'none';
    uiLayer.appendChild(line);
  });

  // 3. Selection visuals
  const validSel = selectedEls.filter(el => masterSvg.contains(el));
  if (validSel.length === 1) {
    const g = getGizmoGeometry(validSel[0]);
    if (g) {
      const polyPts = g.corners.map(p => `${r2(p.x)},${r2(p.y)}`).join(' ');
      const hitPoly = document.createElementNS(SVG_NS, 'polygon');
      hitPoly.setAttribute('points', polyPts);
      hitPoly.setAttribute('fill', 'rgba(230,57,70,0.06)');
      hitPoly.setAttribute('stroke', '#E63946');
      hitPoly.setAttribute('stroke-width', r2(1.7 * s));
      hitPoly.setAttribute('stroke-dasharray', `${r2(5*s)} ${r2(3*s)}`);
      hitPoly.setAttribute('data-gizmo', 'move');
      hitPoly.style.cursor = 'move';
      uiLayer.appendChild(hitPoly);

      const stem = document.createElementNS(SVG_NS, 'line');
      stem.setAttribute('x1', r2(g.topMid.x)); stem.setAttribute('y1', r2(g.topMid.y));
      stem.setAttribute('x2', r2(g.rotKnob.x)); stem.setAttribute('y2', r2(g.rotKnob.y));
      stem.setAttribute('stroke', '#E63946'); stem.setAttribute('stroke-width', r2(1.5 * s));
      stem.style.pointerEvents = 'none';
      uiLayer.appendChild(stem);

      const rKnob = document.createElementNS(SVG_NS, 'circle');
      rKnob.setAttribute('cx', r2(g.rotKnob.x)); rKnob.setAttribute('cy', r2(g.rotKnob.y));
      rKnob.setAttribute('r', r2(5.5 * s));
      rKnob.setAttribute('fill', '#FFAA3A'); rKnob.setAttribute('stroke', '#080E1A');
      rKnob.setAttribute('stroke-width', r2(1.6 * s));
      rKnob.setAttribute('data-gizmo', 'rotate'); rKnob.style.cursor = 'grab';
      uiLayer.appendChild(rKnob);

      const hs = 8.5 * s;
      g.handles.forEach(h => {
        const rect = document.createElementNS(SVG_NS, 'rect');
        rect.setAttribute('x', r2(h.p.x - hs/2)); rect.setAttribute('y', r2(h.p.y - hs/2));
        rect.setAttribute('width', r2(hs)); rect.setAttribute('height', r2(hs));
        rect.setAttribute('rx', r2(2 * s));
        rect.setAttribute('fill', '#FFFFFF'); rect.setAttribute('stroke', '#E63946');
        rect.setAttribute('stroke-width', r2(1.6 * s));
        rect.setAttribute('data-gizmo', 'scale');
        rect.setAttribute('data-hx', String(h.hx)); rect.setAttribute('data-hy', String(h.hy));
        rect.style.cursor = h.cur;
        uiLayer.appendChild(rect);
      });
    }
  } else if (validSel.length > 1) {
    // Individual subtle outlines + combined blue multi-selection drag box
    validSel.forEach(el => {
      const b = getElRootBox(el);
      if (!b) return;
      const r = document.createElementNS(SVG_NS, 'rect');
      r.setAttribute('x', r2(b.x1)); r.setAttribute('y', r2(b.y1));
      r.setAttribute('width', r2(b.w)); r.setAttribute('height', r2(b.h));
      r.setAttribute('fill', 'rgba(56,189,248,0.06)');
      r.setAttribute('stroke', '#38BDF8'); r.setAttribute('stroke-width', r2(1.2 * s));
      r.style.pointerEvents = 'none';
      uiLayer.appendChild(r);
    });
    const mb = getSelectionRootBox(validSel);
    if (mb) {
      const mr = document.createElementNS(SVG_NS, 'rect');
      mr.setAttribute('x', r2(mb.x1)); mr.setAttribute('y', r2(mb.y1));
      mr.setAttribute('width', r2(mb.w)); mr.setAttribute('height', r2(mb.h));
      mr.setAttribute('fill', 'rgba(230,57,70,0.04)');
      mr.setAttribute('stroke', '#E63946'); mr.setAttribute('stroke-width', r2(1.7 * s));
      mr.setAttribute('stroke-dasharray', `${r2(6*s)} ${r2(3*s)}`);
      mr.setAttribute('data-gizmo', 'multi-move');
      mr.style.cursor = 'move';
      uiLayer.appendChild(mr);
    }
  }

  // 4. Marquee selection box
  if (marqueeRect) {
    const x = Math.min(marqueeRect.x1, marqueeRect.x2);
    const y = Math.min(marqueeRect.y1, marqueeRect.y2);
    const w = Math.abs(marqueeRect.x2 - marqueeRect.x1);
    const h = Math.abs(marqueeRect.y2 - marqueeRect.y1);
    const mq = document.createElementNS(SVG_NS, 'rect');
    mq.setAttribute('x', r2(x)); mq.setAttribute('y', r2(y));
    mq.setAttribute('width', r2(w)); mq.setAttribute('height', r2(h));
    mq.setAttribute('fill', 'rgba(56,189,248,0.14)');
    mq.setAttribute('stroke', '#0284C7');
    mq.setAttribute('stroke-width', r2(1.4 * s));
    mq.setAttribute('stroke-dasharray', `${r2(4*s)} ${r2(3*s)}`);
    mq.style.pointerEvents = 'none';
    uiLayer.appendChild(mq);
  }

  if (masterSvg.lastChild !== uiLayer) masterSvg.appendChild(uiLayer);
}

// --- Pointer Interaction ---
function findTargetElement(node) {
  let cur = node;
  let leaf = null;
  while (cur && cur !== masterSvg) {
    if (cur.getAttribute && cur.getAttribute('data-studio-ui') === '1') return null;
    if (cur.getAttribute && cur.getAttribute('data-atomic') === '1') return cur;
    const tag = (cur.tagName || '').toLowerCase();
    if (tag === 'tspan') { cur = cur.parentNode; continue; }
    if (!leaf && cur.getAttribute && cur.getAttribute('data-editable') === '1') leaf = cur;
    cur = cur.parentNode;
  }
  return leaf;
}

function startMoveDrag(els, clientX, clientY) {
  const startRoot = clientToRootSvg(clientX, clientY);
  const baseBox = getSelectionRootBox(els);
  const items = els.map(el => ({ el, st0: { ...ensureElState(el) } }));
  const candidates = buildSnapCandidates(els);
  const sCtm = masterSvg.getScreenCTM();
  const pxScale = sCtm ? 1 / Math.max(0.001, Math.hypot(sCtm.a, sCtm.b)) : 1;
  dragOp = { type: 'move-root', els, items, startRoot, baseBox, candidates, pxScale, moved: false };
  window.addEventListener('pointermove', onWindowPointerMove);
  window.addEventListener('pointerup', onWindowPointerUp);
}

function findEditableAtPoint(clientX, clientY) {
  const stack = document.elementsFromPoint(clientX, clientY);
  for (const node of stack) {
    if (!masterSvg.contains(node)) continue;
    const t = findTargetElement(node);
    if (t) return t;
  }
  return null;
}

function onSvgDblClick(e) {
  if (mode === 'curtain' || mode === 'code') return;
  const gz = e.target.getAttribute && e.target.getAttribute('data-gizmo');
  if (gz === 'guide' || gz === 'guide-handle') {
    const gid = Number(e.target.getAttribute('data-gid'));
    removeUserGuide(gid);
    showToast('Hilfslinie entfernt');
    return;
  }
  const hit = findTargetElement(e.target);
  if (hit && hit.tagName.toLowerCase() === 'text') {
    selectElement(hit);
    const ti = document.getElementById('inpTextContent');
    if (ti) { ti.focus(); ti.select(); }
  } else if (hit) {
    const grp = findSemanticGroup(hit);
    if (grp && primarySel() !== grp) { selectElement(grp); showToast('Gruppe gewählt: #' + grp.getAttribute('id')); }
  }
}

function onSvgPointerDown(e) {
  if (mode === 'curtain' || mode === 'code') return;
  // Middle button, Spacebar, or Hand tool -> Pan canvas smoothly
  if (e.button === 1 || (e.button === 0 && (spaceDown || handMode))) {
    const stg = document.getElementById('svgStage');
    if (stg) {
      e.preventDefault(); e.stopPropagation();
      panOp = { stg, sx: e.clientX, sy: e.clientY, sl: stg.scrollLeft, st: stg.scrollTop };
      stg.classList.add('panning');
      window.addEventListener('pointermove', onWindowPanMove);
      window.addEventListener('pointerup', onWindowPanUp);
    }
    return;
  }
  if (e.button !== 0) return;

  const gz = e.target.getAttribute && e.target.getAttribute('data-gizmo');

  // Shift+Click always passes through overlays/guides/multi-box to toggle underlying shapes!
  if (e.shiftKey && (gz === 'guide' || gz === 'multi-move' || gz === 'move')) {
    const under = findEditableAtPoint(e.clientX, e.clientY);
    if (under) {
      e.preventDefault(); e.stopPropagation();
      toggleSelectElement(under, { scrollList: true });
      return;
    }
  }

  if (gz === 'guide-handle' || gz === 'guide') {
    // On the guide line itself (not the edge tab), let small shapes sitting directly on the guide win!
    if (gz === 'guide') {
      const under = findEditableAtPoint(e.clientX, e.clientY);
      if (under) {
        const vb = getViewBoxObj(masterSvg);
        const ub = getElRootBox(under);
        const tag = under.tagName.toLowerCase();
        const isSmallObj = tag === 'use' || tag === 'text' || tag === 'circle' || (ub && ub.w < vb.w * 0.3 && ub.h < vb.h * 0.3);
        if (isSmallObj) {
          e.preventDefault(); e.stopPropagation();
          if (!selectedEls.includes(under)) selectElement(under, { scrollList: true });
          startMoveDrag(selectedEls, e.clientX, e.clientY);
          return;
        }
      }
    }
    e.preventDefault(); e.stopPropagation();
    const gid = Number(e.target.getAttribute('data-gid'));
    const gd = userGuides.find(x => x.id === gid);
    if (gd) {
      dragOp = { type: 'guide', gd, moved: false };
      window.addEventListener('pointermove', onWindowPointerMove);
      window.addEventListener('pointerup', onWindowPointerUp);
    }
    return;
  }

  if (gz === 'multi-move' && selectedEls.length > 1) {
    e.preventDefault(); e.stopPropagation();
    startMoveDrag(selectedEls, e.clientX, e.clientY);
    return;
  }

  const sel0 = primarySel();
  if (gz && sel0 && selectedEls.length === 1 && masterSvg.contains(sel0)) {
    e.preventDefault(); e.stopPropagation();
    if (gz === 'move') { startMoveDrag([sel0], e.clientX, e.clientY); return; }
    const st = { ...ensureElState(sel0) };
    const startP = clientToElSpace(sel0.parentNode, e.clientX, e.clientY);
    const rad = st.rot * Math.PI / 180;
    const ux = Math.cos(rad), uy = Math.sin(rad);
    const vx = -Math.sin(rad), vy = Math.cos(rad);
    const hx = Number(e.target.getAttribute('data-hx') || 0);
    const hy = Number(e.target.getAttribute('data-hy') || 0);
    const c0x = st.cx + st.tx, c0y = st.cy + st.ty;
    const ax = c0x - hx * st.hw * st.sx * ux - hy * st.hh * st.sy * vx;
    const ay = c0y - hx * st.hw * st.sx * uy - hy * st.hh * st.sy * vy;
    dragOp = { type: gz, el: sel0, st0: st, startP, ux, uy, vx, vy, hx, hy, ax, ay, c0x, c0y, moved: false };
    window.addEventListener('pointermove', onWindowPointerMove);
    window.addEventListener('pointerup', onWindowPointerUp);
    return;
  }

  let hit = findTargetElement(e.target);
  if (hit && e.altKey && !e.shiftKey) { const grp = findSemanticGroup(hit); if (grp) hit = grp; }
  if (hit) {
    e.preventDefault(); e.stopPropagation();
    if (e.shiftKey) {
      toggleSelectElement(hit, { scrollList: true });
      return;
    }
    if (!selectedEls.includes(hit)) selectElement(hit, { scrollList: true });
    startMoveDrag(selectedEls, e.clientX, e.clientY);
    return;
  }

  // Empty canvas -> start Marquee selection (or deselect on plain click)
  e.preventDefault();
  const startRoot = clientToRootSvg(e.clientX, e.clientY);
  marqueeRect = { x1: startRoot.x, y1: startRoot.y, x2: startRoot.x, y2: startRoot.y };
  dragOp = { type: 'marquee', startRoot, shift: e.shiftKey, prevSel: [...selectedEls], moved: false };
  window.addEventListener('pointermove', onWindowPointerMove);
  window.addEventListener('pointerup', onWindowPointerUp);
}

function onWindowPointerMove(e) {
  if (!dragOp) return;
  cursorSvgPt = clientToRootSvg(e.clientX, e.clientY);
  drawRulers();

  if (dragOp.type === 'guide') {
    dragOp.moved = true;
    const p = cursorSvgPt;
    dragOp.gd.pos = r2(dragOp.gd.axis === 'h' ? p.y : p.x);
    renderGizmo();
    drawRulers();
    return;
  }

  if (dragOp.type === 'marquee') {
    const p = cursorSvgPt;
    if (Math.hypot(p.x - dragOp.startRoot.x, p.y - dragOp.startRoot.y) > 2) dragOp.moved = true;
    marqueeRect = { x1: dragOp.startRoot.x, y1: dragOp.startRoot.y, x2: p.x, y2: p.y };
    renderGizmo();
    return;
  }

  if (dragOp.type === 'move-root') {
    const p = cursorSvgPt;
    const rawDx = p.x - dragOp.startRoot.x;
    const rawDy = p.y - dragOp.startRoot.y;
    if (Math.hypot(rawDx, rawDy) < 0.4 && !dragOp.moved) return;
    dragOp.moved = true;

    let dx = rawDx, dy = rawDy;
    activeSmartLines = [];
    if (snapEnabled && !e.altKey && dragOp.baseBox) {
      const snapped = computeSmartSnap(dragOp.baseBox, rawDx, rawDy, dragOp.candidates, 6 * dragOp.pxScale);
      dx = snapped.dx; dy = snapped.dy;
      activeSmartLines = snapped.lines;
    }

    dragOp.items.forEach(({ el, st0 }) => {
      const d = rootDeltaToParent(el, dx, dy);
      const st = { ...st0, tx: r2(st0.tx + d.dx), ty: r2(st0.ty + d.dy) };
      applyElState(el, st);
    });
    renderGizmo();
    if (dragOp.items.length === 1) syncInspectorNumerics(ensureElState(dragOp.items[0].el));
    return;
  }

  const { type, el, st0 } = dragOp;
  const p = clientToElSpace(el.parentNode, e.clientX, e.clientY);
  const st = { ...st0 };

  if (type === 'scale') {
    dragOp.moved = true;
    const { ux, uy, vx, vy, hx, hy, ax, ay } = dragOp;
    const relX = p.x - ax, relY = p.y - ay;
    const projU = relX * ux + relY * uy, projV = relX * vx + relY * vy;
    let newSx = st0.sx, newSy = st0.sy;
    if (hx !== 0) newSx = clamp((hx * projU) / (2 * st0.hw), 0.08, 12);
    if (hy !== 0) newSy = clamp((hy * projV) / (2 * st0.hh), 0.08, 12);
    const proportional = (hx !== 0 && hy !== 0) && (lockAspect !== e.shiftKey);
    if (proportional) {
      const fx = newSx / Math.max(0.001, st0.sx), fy = newSy / Math.max(0.001, st0.sy);
      const f = Math.abs(fx - 1) >= Math.abs(fy - 1) ? fx : fy;
      newSx = clamp(st0.sx * f, 0.08, 12); newSy = clamp(st0.sy * f, 0.08, 12);
    }
    const dU = hx !== 0 ? hx * st0.hw * (newSx - st0.sx) : 0;
    const dV = hy !== 0 ? hy * st0.hh * (newSy - st0.sy) : 0;
    st.sx = r3(newSx); st.sy = r3(newSy);
    st.tx = r2(st0.tx + dU * ux + dV * vx); st.ty = r2(st0.ty + dU * uy + dV * vy);
  } else if (type === 'rotate') {
    dragOp.moved = true;
    const ang = Math.atan2(p.y - dragOp.c0y, p.x - dragOp.c0x) * 180 / Math.PI + 90;
    let norm = ((ang + 180) % 360 + 360) % 360 - 180;
    if (e.shiftKey) norm = Math.round(norm / 15) * 15;
    st.rot = r2(norm);
  }

  applyElState(el, st);
  renderGizmo();
  syncInspectorNumerics(st);
}

function onWindowPointerUp() {
  if (!dragOp) return;
  const op = dragOp;
  dragOp = null;
  activeSmartLines = [];
  window.removeEventListener('pointermove', onWindowPointerMove);
  window.removeEventListener('pointerup', onWindowPointerUp);

  if (op.type === 'guide') {
    const vb = getViewBoxObj(masterSvg);
    const out = op.gd.axis === 'h'
      ? (op.gd.pos < vb.y - 25 || op.gd.pos > vb.y + vb.h + 25)
      : (op.gd.pos < vb.x - 25 || op.gd.pos > vb.x + vb.w + 25);
    if (out) { removeUserGuide(op.gd.id); showToast('Hilfslinie entfernt'); }
    else { renderGizmo(); renderInspector(); drawRulers(); }
    return;
  }

  if (op.type === 'marquee') {
    const mq = marqueeRect;
    marqueeRect = null;
    if (!op.moved || !mq) {
      if (!op.shift) selectElement(null);
      else renderGizmo();
      return;
    }
    const mx1 = Math.min(mq.x1, mq.x2), mx2 = Math.max(mq.x1, mq.x2);
    const my1 = Math.min(mq.y1, mq.y2), my2 = Math.max(mq.y1, mq.y2);
    const hits = allEditable.filter(el => {
      if (isBackgroundEl(el) || el.style.display === 'none') return false;
      const b = getElRootBox(el);
      if (!b) return false;
      return b.x2 >= mx1 && b.x1 <= mx2 && b.y2 >= my1 && b.y1 <= my2;
    });
    setSelection(op.shift ? [...op.prevSel, ...hits] : hits);
    if (hits.length) showToast(`${hits.length} Elemente ausgewählt`);
    return;
  }

  renderGizmo();
  if (op.moved) { pushHistory(); renderInspector(); }
}

function onWindowPanMove(e) {
  if (!panOp) return;
  panOp.stg.scrollLeft = panOp.sl - (e.clientX - panOp.sx);
  panOp.stg.scrollTop = panOp.st - (e.clientY - panOp.sy);
  if (syncPanes) {
    if (panOp.stg.id === 'svgStage') syncScrollSvgToOrig();
    else if (panOp.stg.id === 'origStage') syncScrollOrigToSvg();
  }
  drawRulers();
}

function onWindowPanUp() {
  if (!panOp) return;
  panOp.stg.classList.remove('panning');
  panOp = null;
  window.removeEventListener('pointermove', onWindowPanMove);
  window.removeEventListener('pointerup', onWindowPanUp);
}

// --- Trackpad Pinch-to-Zoom, Touch Pinch, Hand Tool, Sync & Canvas Fullscreen ---
let handMode = false;
let canvasFullscreen = false;
let _sidebarBeforeFs = true;

function setHandMode(on) {
  handMode = Boolean(on);
  const stg = document.getElementById('svgStage');
  const ostg = document.getElementById('origStage');
  const hb = document.getElementById('btnHandTool');
  const ohb = document.getElementById('btnOrigHand');
  if (stg) stg.classList.toggle('pan-ready', handMode || spaceDown);
  if (ostg) ostg.classList.toggle('pan-ready', handMode || spaceDown || origZoom > 1.01);
  [hb, ohb].forEach(b => {
    if (!b) return;
    b.classList.toggle('active', handMode);
    b.setAttribute('aria-pressed', handMode ? 'true' : 'false');
  });
}

function setSyncPanes(on, announce = false) {
  syncPanes = Boolean(on);
  const sb = document.getElementById('btnSyncPanes');
  if (sb) {
    sb.classList.toggle('active', syncPanes);
    sb.setAttribute('aria-pressed', syncPanes ? 'true' : 'false');
  }
  if (syncPanes && mode === 'split') {
    mirrorSvgViewportToOrig();
  }
  if (announce) showToast(syncPanes ? 'Original & SVG synchron gekoppelt' : 'Original & SVG unabhängig bewegbar');
}

function updateFullscreenButtons() {
  const fsBtn = document.getElementById('btnCanvasFs');
  if (fsBtn) {
    fsBtn.innerHTML = canvasFullscreen
      ? (phIcon('compress', 13) + '<span>Verlassen</span>')
      : (phIcon('expand', 13) + '<span>Vollbild</span>');
    fsBtn.classList.toggle('active', canvasFullscreen);
    fsBtn.setAttribute('aria-pressed', canvasFullscreen ? 'true' : 'false');
    fsBtn.title = canvasFullscreen ? 'Vollbild verlassen (Esc / F)' : 'SVG-Canvas im Vollbild bearbeiten (F)';
  }
  const ofsBtn = document.getElementById('btnOrigFs');
  if (ofsBtn) {
    ofsBtn.innerHTML = origFullscreen
      ? (phIcon('compress', 13) + '<span>Verlassen</span>')
      : (phIcon('expand', 13) + '<span>Vollbild</span>');
    ofsBtn.classList.toggle('active', origFullscreen);
    ofsBtn.setAttribute('aria-pressed', origFullscreen ? 'true' : 'false');
    ofsBtn.title = origFullscreen ? 'Original-Vollbild verlassen (Esc)' : 'Originalbild im Vollbild prüfen';
  }
  const fpBtn = document.getElementById('btnFsPanel');
  if (fpBtn) {
    fpBtn.classList.toggle('active', sidebarOpen);
    fpBtn.setAttribute('aria-pressed', sidebarOpen ? 'true' : 'false');
  }
}

function toggleOrigFullscreen(forceState) {
  const next = typeof forceState === 'boolean' ? forceState : !origFullscreen;
  if (next === origFullscreen) return;
  if (next && canvasFullscreen) toggleCanvasFullscreen(false);
  origFullscreen = next;
  if (origFullscreen) {
    _sidebarBeforeFs = sidebarOpen;
    document.body.classList.add('orig-fs');
    if (sidebarOpen) setSidebarOpen(false, false);
  } else {
    document.body.classList.remove('orig-fs');
    if (_sidebarBeforeFs && !sidebarOpen) setSidebarOpen(true, false);
  }
  updateFullscreenButtons();
  origZoom = 1;
  origBaseFitW = 0;
  requestAnimationFrame(() => {
    applyOrigZoom();
    requestAnimationFrame(() => { drawRulers(); renderOrigOverlay(); });
  });
}

function toggleCanvasFullscreen(forceState) {
  const next = typeof forceState === 'boolean' ? forceState : !canvasFullscreen;
  if (next === canvasFullscreen) return;
  if (next && origFullscreen) toggleOrigFullscreen(false);
  if (next && (mode === 'code' || mode === 'curtain')) {
    mode = 'editor';
    document.querySelectorAll('[data-mode]').forEach(x => x.classList.toggle('active', x.dataset.mode === mode));
    renderView();
  }
  canvasFullscreen = next;
  if (canvasFullscreen) {
    _sidebarBeforeFs = sidebarOpen;
    document.body.classList.add('canvas-fs');
    if (sidebarOpen) setSidebarOpen(false, false);
  } else {
    document.body.classList.remove('canvas-fs');
    if (_sidebarBeforeFs && !sidebarOpen) setSidebarOpen(true, false);
  }
  updateFullscreenButtons();
  // Recalculate crisp fit scale for the new viewport size!
  zoom = 1;
  baseFitW = 0;
  if (syncPanes && !canvasFullscreen) { origZoom = 1; origBaseFitW = 0; }
  requestAnimationFrame(() => {
    applyZoom();
    if (!canvasFullscreen) applyOrigZoom();
    requestAnimationFrame(() => { renderGizmo(); drawRulers(); });
  });
}

function zoomAroundViewportCenter(factor) {
  const stg = document.getElementById('svgStage');
  if (!stg || !masterSvg) { zoom = clamp(r2(zoom * factor), 0.25, 12.0); applyZoom(); return; }
  let ax = null, ay = null;
  if (selectedEls.length === 1 && masterSvg.contains(selectedEls[0])) {
    const er = selectedEls[0].getBoundingClientRect();
    const sr = stg.getBoundingClientRect();
    if (er.width > 0 && er.right > sr.left && er.left < sr.right && er.bottom > sr.top && er.top < sr.bottom) {
      ax = er.left + er.width / 2;
      ay = er.top + er.height / 2;
    }
  }
  if (ax == null) {
    const sr = stg.getBoundingClientRect();
    ax = sr.left + sr.width / 2;
    ay = sr.top + sr.height / 2;
  }
  setZoomAt(zoom * factor, ax, ay);
}

function zoomOrigAroundCenter(factor) {
  const ostg = document.getElementById('origStage');
  if (!ostg) return;
  const sr = ostg.getBoundingClientRect();
  setOrigZoomAt(origZoom * factor, sr.left + sr.width / 2, sr.top + sr.height / 2);
}

function fitOrigZoom(fromSync = false) {
  const isSync = fromSync === true;
  origZoom = 1;
  origBaseFitW = 0;
  applyOrigZoom();
  const ostg = document.getElementById('origStage');
  if (ostg) { ostg.scrollLeft = 0; ostg.scrollTop = 0; }
  if (syncPanes && !isSync && !origFullscreen) fitCanvasZoom(true);
}

function fitCanvasZoom(fromSync = false) {
  const isSync = fromSync === true;
  zoom = 1;
  baseFitW = 0;
  applyZoom();
  const stg = document.getElementById('svgStage');
  if (stg) { stg.scrollLeft = 0; stg.scrollTop = 0; }
  if (syncPanes && !isSync && !canvasFullscreen) fitOrigZoom(true);
}

function syncScrollSvgToOrig() {
  if (_syncingScroll || !syncPanes || !masterSvg || canvasFullscreen || origFullscreen) return;
  const stg = document.getElementById('svgStage');
  const ostg = document.getElementById('origStage');
  const img = document.getElementById('origImgEl');
  if (!stg || !ostg || !img) return;
  const sr = stg.getBoundingClientRect();
  const svgr = masterSvg.getBoundingClientRect();
  const osr = ostg.getBoundingClientRect();
  const ir = img.getBoundingClientRect();
  if (svgr.width < 10 || ir.width < 10) return;
  const fx = ((sr.left + sr.width / 2) - svgr.left) / svgr.width;
  const fy = ((sr.top + sr.height / 2) - svgr.top) / svgr.height;
  _syncingScroll = true;
  ostg.scrollLeft += (ir.left + fx * ir.width) - (osr.left + osr.width / 2);
  ostg.scrollTop += (ir.top + fy * ir.height) - (osr.top + osr.height / 2);
  drawOrigRulers();
  requestAnimationFrame(() => { _syncingScroll = false; });
}

function syncScrollOrigToSvg() {
  if (_syncingScroll || !syncPanes || !masterSvg || canvasFullscreen || origFullscreen) return;
  const stg = document.getElementById('svgStage');
  const ostg = document.getElementById('origStage');
  const img = document.getElementById('origImgEl');
  if (!stg || !ostg || !img) return;
  const sr = stg.getBoundingClientRect();
  const svgr = masterSvg.getBoundingClientRect();
  const osr = ostg.getBoundingClientRect();
  const ir = img.getBoundingClientRect();
  if (svgr.width < 10 || ir.width < 10) return;
  const fx = ((osr.left + osr.width / 2) - ir.left) / ir.width;
  const fy = ((osr.top + osr.height / 2) - ir.top) / ir.height;
  _syncingScroll = true;
  stg.scrollLeft += (svgr.left + fx * svgr.width) - (sr.left + sr.width / 2);
  stg.scrollTop += (svgr.top + fy * svgr.height) - (sr.top + sr.height / 2);
  drawRulers();
  requestAnimationFrame(() => { _syncingScroll = false; });
}

function mirrorSvgViewportToOrig() {
  if (!syncPanes || canvasFullscreen || origFullscreen) return;
  const img = document.getElementById('origImgEl');
  const ostg = document.getElementById('origStage');
  if (!img || !ostg) return;
  if (!origBaseFitW) {
    const ir0 = img.getBoundingClientRect();
    origBaseFitW = ir0.width > 40 ? ir0.width / origZoom : (baseFitW || 460);
  }
  origZoom = zoom;
  applyOrigZoom();
  syncScrollSvgToOrig();
}

function mirrorOrigViewportToSvg() {
  if (!syncPanes || !masterSvg || canvasFullscreen || origFullscreen) return;
  const stg = document.getElementById('svgStage');
  if (!stg) return;
  if (!baseFitW) {
    const sr0 = masterSvg.getBoundingClientRect();
    baseFitW = sr0.width > 40 ? sr0.width / zoom : (origBaseFitW || 460);
  }
  zoom = origZoom;
  applyZoom();
  syncScrollOrigToSvg();
}

function setOrigZoomAt(newZoom, clientX, clientY, fromSync = false) {
  const img = document.getElementById('origImgEl');
  const ostg = document.getElementById('origStage');
  if (!img || !ostg) return;
  const clamped = clamp(r2(newZoom), 0.25, 12.0);
  if (Math.abs(clamped - origZoom) < 0.005) return;

  let fx = 0.5, fy = 0.5, hasAnchor = false;
  if (clientX != null && clientY != null) {
    const r0 = img.getBoundingClientRect();
    if (r0.width > 10 && r0.height > 10) {
      fx = (clientX - r0.left) / r0.width;
      fy = (clientY - r0.top) / r0.height;
      hasAnchor = true;
    }
  }
  if (!origBaseFitW) {
    const r0 = img.getBoundingClientRect();
    origBaseFitW = r0.width > 40 ? r0.width / origZoom : 460;
  }

  origZoom = clamped;
  const ozp = document.getElementById('btnOrigZoomReset');
  if (ozp) ozp.textContent = Math.round(origZoom * 100) + '%';

  const omount = document.getElementById('origMount');
  if (Math.abs(origZoom - 1) < 0.005 && !hasAnchor) {
    if (omount) omount.classList.add('fit');
    img.style.width = ''; img.style.height = '';
    img.style.maxWidth = ''; img.style.maxHeight = '';
  } else {
    if (omount) omount.classList.remove('fit');
    const ratio = (img.naturalWidth > 0 && img.naturalHeight > 0) ? (img.naturalHeight / img.naturalWidth) : 0.75;
    const w = Math.round(origBaseFitW * origZoom);
    const h = Math.round(w * ratio);
    img.style.maxWidth = 'none'; img.style.maxHeight = 'none';
    img.style.width = w + 'px'; img.style.height = h + 'px';
  }
  ostg.classList.toggle('pan-ready', handMode || spaceDown || origZoom > 1.01);

  if (hasAnchor) {
    const r1 = img.getBoundingClientRect();
    const targetX = r1.left + fx * r1.width;
    const targetY = r1.top + fy * r1.height;
    _syncingScroll = true;
    ostg.scrollLeft += (targetX - clientX);
    ostg.scrollTop += (targetY - clientY);
    requestAnimationFrame(() => { _syncingScroll = false; });
  }
  drawOrigRulers();
  renderOrigOverlay();
  if (syncPanes && !fromSync && !origFullscreen) mirrorOrigViewportToSvg();
}

function applyOrigZoom() {
  const img = document.getElementById('origImgEl');
  const omount = document.getElementById('origMount');
  const ostg = document.getElementById('origStage');
  const ozp = document.getElementById('btnOrigZoomReset');
  if (ozp) ozp.textContent = Math.round(origZoom * 100) + '%';
  if (!img) return;
  if (Math.abs(origZoom - 1) < 0.005) {
    if (omount) omount.classList.add('fit');
    img.style.width = ''; img.style.height = '';
    img.style.maxWidth = ''; img.style.maxHeight = '';
    if (ostg) ostg.classList.toggle('pan-ready', handMode || spaceDown);
    requestAnimationFrame(() => {
      const rect = img.getBoundingClientRect();
      if (rect.width > 40) origBaseFitW = rect.width;
      drawOrigRulers(); renderOrigOverlay();
    });
  } else {
    if (omount) omount.classList.remove('fit');
    if (!origBaseFitW) { const rect = img.getBoundingClientRect(); origBaseFitW = rect.width > 40 ? rect.width : 460; }
    const ratio = (img.naturalWidth > 0 && img.naturalHeight > 0) ? (img.naturalHeight / img.naturalWidth) : 0.75;
    const w = Math.round(origBaseFitW * origZoom), h = Math.round(w * ratio);
    img.style.maxWidth = 'none'; img.style.maxHeight = 'none';
    img.style.width = w + 'px'; img.style.height = h + 'px';
    if (ostg) ostg.classList.toggle('pan-ready', handMode || spaceDown || origZoom > 1.01);
    requestAnimationFrame(() => { drawOrigRulers(); renderOrigOverlay(); });
  }
}

function setZoomAt(newZoom, clientX, clientY, fromSync = false) {
  if (!masterSvg) return;
  const stg = document.getElementById('svgStage');
  const clamped = clamp(r2(newZoom), 0.25, 12.0);
  if (Math.abs(clamped - zoom) < 0.005) return;

  let fx = 0.5, fy = 0.5, hasAnchor = false;
  if (stg && clientX != null && clientY != null) {
    const r0 = masterSvg.getBoundingClientRect();
    if (r0.width > 10 && r0.height > 10) {
      fx = (clientX - r0.left) / r0.width;
      fy = (clientY - r0.top) / r0.height;
      hasAnchor = true;
    }
  }
  if (!baseFitW) {
    const r0 = masterSvg.getBoundingClientRect();
    baseFitW = r0.width > 40 ? r0.width / zoom : 640;
  }

  zoom = clamped;
  const zp = document.getElementById('btnZoomReset');
  if (zp) zp.textContent = Math.round(zoom * 100) + '%';

  const mount = document.getElementById('svgMount');
  if (Math.abs(zoom - 1) < 0.005 && !hasAnchor) {
    if (mount) mount.classList.add('fit');
    masterSvg.style.width = ''; masterSvg.style.height = '';
    masterSvg.style.maxWidth = ''; masterSvg.style.maxHeight = '';
  } else {
    if (mount) mount.classList.remove('fit');
    const vb = getViewBoxObj(masterSvg);
    const w = Math.round(baseFitW * zoom);
    const h = Math.round(w * (vb.h / vb.w));
    masterSvg.style.maxWidth = 'none'; masterSvg.style.maxHeight = 'none';
    masterSvg.style.width = w + 'px'; masterSvg.style.height = h + 'px';
  }

  if (hasAnchor && stg) {
    const r1 = masterSvg.getBoundingClientRect();
    const targetX = r1.left + fx * r1.width;
    const targetY = r1.top + fy * r1.height;
    _syncingScroll = true;
    stg.scrollLeft += (targetX - clientX);
    stg.scrollTop += (targetY - clientY);
    requestAnimationFrame(() => { _syncingScroll = false; });
  }
  renderGizmo();
  drawRulers();
  if (syncPanes && !fromSync && !canvasFullscreen) mirrorSvgViewportToOrig();
}

function applyZoom() {
  if (!masterSvg) return;
  const mount = document.getElementById('svgMount');
  const zp = document.getElementById('btnZoomReset');
  if (zp) zp.textContent = Math.round(zoom * 100) + '%';
  if (Math.abs(zoom - 1) < 0.005) {
    if (mount) mount.classList.add('fit');
    masterSvg.style.width = ''; masterSvg.style.height = '';
    masterSvg.style.maxWidth = ''; masterSvg.style.maxHeight = '';
    requestAnimationFrame(() => {
      const rect = masterSvg.getBoundingClientRect();
      if (rect.width > 40) baseFitW = rect.width;
      renderGizmo(); drawRulers();
    });
  } else {
    if (mount) mount.classList.remove('fit');
    if (!baseFitW) { const rect = masterSvg.getBoundingClientRect(); baseFitW = rect.width > 40 ? rect.width : 640; }
    const vb = getViewBoxObj(masterSvg);
    const w = Math.round(baseFitW * zoom), h = Math.round(w * (vb.h / vb.w));
    masterSvg.style.maxWidth = 'none'; masterSvg.style.maxHeight = 'none';
    masterSvg.style.width = w + 'px'; masterSvg.style.height = h + 'px';
    requestAnimationFrame(() => { renderGizmo(); drawRulers(); });
  }
}

function wireStageInteractions() {
  const stg = document.getElementById('svgStage');
  const rx = document.getElementById('rulerX');
  const ry = document.getElementById('rulerY');
  const rc = document.getElementById('rulerCorner');

  if (stg) {
    stg.addEventListener('scroll', () => {
      drawRulers();
      if (syncPanes && !_syncingScroll) syncScrollSvgToOrig();
    }, { passive: true });
    stg.addEventListener('pointermove', e => {
      cursorSvgPt = clientToRootSvg(e.clientX, e.clientY);
      drawRulers();
    }, { passive: true });
    stg.addEventListener('pointerleave', () => { cursorSvgPt = null; drawRulers(); });

    // Laptop Trackpad Pinch-to-Zoom (ctrlKey+wheel) & Ctrl/Cmd/Alt + Mouse Wheel Zoom
    stg.addEventListener('wheel', e => {
      if (e.ctrlKey || e.metaKey || e.altKey) {
        e.preventDefault();
        const delta = clamp(e.deltaY, -90, 90);
        const factor = Math.exp(-delta * 0.011);
        setZoomAt(zoom * factor, e.clientX, e.clientY);
      }
    }, { passive: false });

    // Pan from anywhere on stage background when Spacebar, Hand mode, or Middle Mouse is active
    stg.addEventListener('pointerdown', e => {
      if (e.button === 1 || (e.button === 0 && (spaceDown || handMode))) {
        if (panOp) return;
        e.preventDefault();
        panOp = { stg, sx: e.clientX, sy: e.clientY, sl: stg.scrollLeft, st: stg.scrollTop };
        stg.classList.add('panning');
        window.addEventListener('pointermove', onWindowPanMove);
        window.addEventListener('pointerup', onWindowPanUp);
      }
    });

    // 2-Finger Touch Pinch-to-Zoom + Pan (Android Tablet / iPad PWA!)
    let touchPinch = null;
    stg.addEventListener('touchstart', e => {
      if (e.touches.length === 2) {
        e.preventDefault();
        const [a, b] = [e.touches[0], e.touches[1]];
        touchPinch = {
          dist: Math.hypot(b.clientX - a.clientX, b.clientY - a.clientY),
          zoom0: zoom,
          cx: (a.clientX + b.clientX) / 2,
          cy: (a.clientY + b.clientY) / 2,
        };
      }
    }, { passive: false });
    stg.addEventListener('touchmove', e => {
      if (e.touches.length === 2 && touchPinch) {
        e.preventDefault();
        const [a, b] = [e.touches[0], e.touches[1]];
        const d = Math.hypot(b.clientX - a.clientX, b.clientY - a.clientY);
        const cx = (a.clientX + b.clientX) / 2;
        const cy = (a.clientY + b.clientY) / 2;
        if (touchPinch.dist > 10) {
          setZoomAt(touchPinch.zoom0 * (d / touchPinch.dist), cx, cy);
        }
        stg.scrollLeft -= (cx - touchPinch.cx);
        stg.scrollTop -= (cy - touchPinch.cy);
        touchPinch.cx = cx;
        touchPinch.cy = cy;
      }
    }, { passive: false });
    stg.addEventListener('touchend', e => {
      if (e.touches.length < 2) touchPinch = null;
    });

    // Safari native Trackpad Pinch Gesture fallback
    let gestStartZoom = 1;
    stg.addEventListener('gesturestart', e => { e.preventDefault(); gestStartZoom = zoom; });
    stg.addEventListener('gesturechange', e => { e.preventDefault(); setZoomAt(gestStartZoom * (e.scale || 1), e.clientX, e.clientY); });
    stg.addEventListener('gestureend', e => { e.preventDefault(); });
    stg.classList.toggle('pan-ready', handMode || spaceDown);
  }

  // Drag out horizontal guide from top ruler
  if (rx) {
    rx.addEventListener('pointerdown', e => {
      e.preventDefault();
      const p = clientToRootSvg(e.clientX, e.clientY);
      const gd = addUserGuide('h', p.y);
      dragOp = { type: 'guide', gd, moved: true };
      window.addEventListener('pointermove', onWindowPointerMove);
      window.addEventListener('pointerup', onWindowPointerUp);
      showToast('Horizontale Hilfslinie — zum Löschen doppelklicken');
    });
  }
  // Drag out vertical guide from left ruler
  if (ry) {
    ry.addEventListener('pointerdown', e => {
      e.preventDefault();
      const p = clientToRootSvg(e.clientX, e.clientY);
      const gd = addUserGuide('v', p.x);
      dragOp = { type: 'guide', gd, moved: true };
      window.addEventListener('pointermove', onWindowPointerMove);
      window.addEventListener('pointerup', onWindowPointerUp);
      showToast('Vertikale Hilfslinie — zum Löschen doppelklicken');
    });
  }
  if (rc) {
    rc.addEventListener('click', () => {
      if (userGuides.length) clearAllGuides();
      else { addUserGuide('h'); addUserGuide('v'); showToast('Mittel-Hilfslinien angelegt'); }
    });
  }
}

// --- Inspector ---
function syncInspectorNumerics(st) {
  const setV = (id, val) => { const el = document.getElementById(id); if (el && document.activeElement !== el) el.value = String(val); };
  setV('inpTx', r2(st.tx)); setV('inpTy', r2(st.ty));
  setV('inpSx', Math.round(st.sx * 100)); setV('inpSy', Math.round(st.sy * 100));
  setV('inpRot', Math.round(st.rot)); setV('rngRot', Math.round(st.rot));
}

function getEffectiveStyle(el) {
  let cs = null, target = el;
  try { cs = window.getComputedStyle(el); } catch {}
  if (el.tagName.toLowerCase() === 'g') {
    const first = el.querySelector('path,rect,circle,ellipse,polygon,line,text');
    if (first) { target = first; try { cs = window.getComputedStyle(first); } catch {} }
  }
  const fillRaw = target.getAttribute('fill') ?? (cs ? cs.fill : '');
  const strokeRaw = target.getAttribute('stroke') ?? (cs ? cs.stroke : '');
  const fillNone = !fillRaw || fillRaw === 'none' || fillRaw === 'transparent';
  const strokeNone = !strokeRaw || strokeRaw === 'none' || strokeRaw === 'transparent';
  const swRaw = parseFloat(target.getAttribute('stroke-width') || (cs ? cs.strokeWidth : '1') || '1');
  const opRaw = parseFloat(el.getAttribute('opacity') || (cs ? cs.opacity : '1') || '1');
  const fsRaw = parseFloat(target.getAttribute('font-size') || (cs ? cs.fontSize : '14') || '14');
  const fwRaw = target.getAttribute('font-weight') || (cs ? cs.fontWeight : '400');
  return {
    fillHex: rgbToHex(fillRaw) || '#1c1b21', fillNone,
    strokeHex: rgbToHex(strokeRaw) || '#1c1b21', strokeNone,
    strokeWidth: isNaN(swRaw) ? 1 : r2(swRaw),
    opacity: isNaN(opRaw) ? 1 : clamp(opRaw, 0, 1),
    fontSize: isNaN(fsRaw) ? 14 : r2(fsRaw),
    isBold: fwRaw === 'bold' || Number(fwRaw) >= 600
  };
}

function applyStyleToEl(el, attr, val) {
  if (el.tagName.toLowerCase() === 'g' && (attr === 'fill' || attr === 'stroke' || attr === 'stroke-width')) {
    el.setAttribute(attr, val);
    el.querySelectorAll('path,rect,circle,ellipse,polygon,polyline,line,text').forEach(ch => {
      if (attr === 'fill' && ch.getAttribute('fill') === 'none') return;
      if (attr === 'stroke' && ch.getAttribute('stroke') === 'none') return;
      ch.setAttribute(attr, val);
    });
  } else {
    el.setAttribute(attr, val);
  }
}

function renderGuidesSectionHtml() {
  const chips = userGuides.map(g =>
    `<span class="gchip">${g.axis === 'h' ? 'H' : 'V'} ${Math.round(g.pos)} <button type="button" data-del-guide="${g.id}" title="Entfernen">×</button></span>`
  ).join('');
  return `
    <div class="sec">
      <div class="sec-head">
        <span class="sec-title">Lineale &amp; Hilfslinien (${userGuides.length})</span>
        ${userGuides.length ? '<button type="button" class="btn sm" id="btnClearGuides">Leeren</button>' : ''}
      </div>
      <div class="act-grid">
        <button type="button" class="btn sm" id="btnAddHGuide">+ H-Hilfslinie</button>
        <button type="button" class="btn sm" id="btnAddVGuide">+ V-Hilfslinie</button>
      </div>
      ${chips ? `<div class="guide-chips">${chips}</div>` : '<div style="font-size:11px;color:var(--muted)">Aus dem oberen/linken Lineal herausziehen oder hier anlegen · Objekte rasten magnetisch ein.</div>'}
    </div>`;
}

function wireGuidesSectionEvents() {
  const ah = document.getElementById('btnAddHGuide');
  const av = document.getElementById('btnAddVGuide');
  const cg = document.getElementById('btnClearGuides');
  if (ah) ah.addEventListener('click', () => { addUserGuide('h'); showToast('H-Hilfslinie hinzugefügt'); });
  if (av) av.addEventListener('click', () => { addUserGuide('v'); showToast('V-Hilfslinie hinzugefügt'); });
  if (cg) cg.addEventListener('click', clearAllGuides);
  document.querySelectorAll('[data-del-guide]').forEach(b => b.addEventListener('click', () => {
    removeUserGuide(Number(b.dataset.delGuide));
  }));
}

function renderAlignSectionHtml(count) {
  const scopeLbl = count >= 2 ? `${count} Objekte aneinander` : 'An Zeichenfläche';
  return `
    <div class="sec">
      <div class="sec-head">
        <span class="sec-title">Ausrichten &amp; Verteilen</span>
        <span style="font-family:var(--mono);font-size:10px;color:var(--muted)">${scopeLbl}</span>
      </div>
      <div class="align-grid">
        <button type="button" class="abtn" data-align="left" title="Links ausrichten"><svg width="16" height="16" viewBox="0 0 16 16" fill="currentColor"><rect x="2" y="2" width="1.5" height="12" rx=".7"/><rect x="5" y="4" width="9" height="3" rx="1"/><rect x="5" y="9" width="6" height="3" rx="1"/></svg></button>
        <button type="button" class="abtn" data-align="centerH" title="Horizontal mittig ausrichten"><svg width="16" height="16" viewBox="0 0 16 16" fill="currentColor"><rect x="7.25" y="1.5" width="1.5" height="13" rx=".7"/><rect x="3" y="4" width="10" height="3" rx="1"/><rect x="5" y="9" width="6" height="3" rx="1"/></svg></button>
        <button type="button" class="abtn" data-align="right" title="Rechts ausrichten"><svg width="16" height="16" viewBox="0 0 16 16" fill="currentColor"><rect x="12.5" y="2" width="1.5" height="12" rx=".7"/><rect x="2" y="4" width="9" height="3" rx="1"/><rect x="5" y="9" width="6" height="3" rx="1"/></svg></button>
        <button type="button" class="abtn" data-align="top" title="Oben ausrichten"><svg width="16" height="16" viewBox="0 0 16 16" fill="currentColor"><rect x="2" y="2" width="12" height="1.5" rx=".7"/><rect x="4" y="5" width="3" height="9" rx="1"/><rect x="9" y="5" width="3" height="6" rx="1"/></svg></button>
        <button type="button" class="abtn" data-align="centerV" title="Vertikal mittig ausrichten"><svg width="16" height="16" viewBox="0 0 16 16" fill="currentColor"><rect x="1.5" y="7.25" width="13" height="1.5" rx=".7"/><rect x="4" y="3" width="3" height="10" rx="1"/><rect x="9" y="5" width="3" height="6" rx="1"/></svg></button>
        <button type="button" class="abtn" data-align="bottom" title="Unten ausrichten"><svg width="16" height="16" viewBox="0 0 16 16" fill="currentColor"><rect x="2" y="12.5" width="12" height="1.5" rx=".7"/><rect x="4" y="2" width="3" height="9" rx="1"/><rect x="9" y="5" width="3" height="6" rx="1"/></svg></button>
      </div>
      <div class="dist-grid">
        <button type="button" class="btn sm" data-dist="h" ${count < 3 ? 'disabled' : ''} title="Ab 3 ausgewählten Objekten: horizontal gleichmäßig verteilen">${phIcon('distH', 13)}<span>Horiz. verteilen</span></button>
        <button type="button" class="btn sm" data-dist="v" ${count < 3 ? 'disabled' : ''} title="Ab 3 ausgewählten Objekten: vertikal gleichmäßig verteilen">${phIcon('distV', 13)}<span>Vert. verteilen</span></button>
      </div>
    </div>`;
}

function wireAlignSectionEvents() {
  document.querySelectorAll('[data-align]').forEach(b => b.addEventListener('click', () => alignSelection(b.dataset.align)));
  document.querySelectorAll('[data-dist]').forEach(b => b.addEventListener('click', () => distributeSelection(b.dataset.dist)));
}

function renderInspector() {
  const box = document.getElementById('inspectorBody');
  if (!box) return;
  const validSel = selectedEls.filter(el => masterSvg && masterSvg.contains(el));

  // Case A: Nothing selected
  if (!validSel.length) {
    box.innerHTML = `
      <div class="empty-card">
        <h4>Vektor- &amp; Ausrichtungs-Editor</h4>
        <p>Klicke auf beliebige Formen, Möbel, Stühle, Boxen oder Texte — oder ziehe einen Auswahlrahmen auf freier Fläche.</p>
        <ul class="tip-list">
          <li><span class="tip-badge">Shift+Klick / Rahmen</span><span>Mehrere Objekte wählen &amp; exakt ausrichten/verteilen</span></li>
          <li><span class="tip-badge">Lineal ziehen</span><span>Eigene Hilfslinien aus oberem/linkem Lineal ziehen</span></li>
          <li><span class="tip-badge">Smart Snap</span><span>Objekte rasten magnetisch an Kanten, Mitten &amp; Linien ein</span></li>
          <li><span class="tip-badge">Trackpad Pinch</span><span>2-Finger-Zoom direkt unter dem Cursor · Leertaste = Pan</span></li>
        </ul>
      </div>
      ${renderGuidesSectionHtml()}
      __DEMO_PICK_CARD__`;
    wireGuidesSectionEvents();
    const btnPick = document.getElementById('btnPickDemo');
    if (btnPick) btnPick.addEventListener('click', () => {
      const target = masterSvg.querySelector('#bedroom-storage path')
        || masterSvg.querySelector('#candidate-cpu-panel')
        || masterSvg.querySelector('path[data-editable="1"], rect[data-editable="1"]');
      if (target) { selectElement(target); showToast('Ausgewählt — jetzt ziehen, skalieren oder Shift+Klick!'); }
    });
    return;
  }

  // Case B: Multi-Selection (2+ objects!)
  if (validSel.length > 1) {
    const sty = getEffectiveStyle(validSel[0]);
    box.innerHTML = `
      <div class="sec">
        <div class="sec-head">
          <div class="sel-badge"><span class="sel-tag multi">${validSel.length} Objekte</span><span>Mehrfachauswahl</span></div>
          <button type="button" class="btn sm icon" id="btnDeselect" title="Auswahl aufheben" aria-label="Auswahl aufheben">${phIcon('x', 13)}</button>
        </div>
        <div class="act-grid">
          <button type="button" class="btn sm" id="btnDup">${phIcon('copy', 13)}<span>Alle duplizieren</span></button>
          <button type="button" class="btn sm danger" id="btnDelete">${phIcon('trash', 13)}<span>Alle löschen</span></button>
        </div>
      </div>
      ${renderAlignSectionHtml(validSel.length)}
      <div class="sec">
        <div class="sec-head"><span class="sec-title">Gemeinsamer Stil</span></div>
        <div class="grid2">
          <div class="field"><label><span>Füllung</span><span>alle</span></label>
            <div class="color-row"><input type="color" class="color-pick" id="inpFill" value="${sty.fillHex}"><button type="button" class="btn sm" id="btnFillNone" style="flex:1;height:30px">Keine</button></div></div>
          <div class="field"><label><span>Kontur</span><span>alle</span></label>
            <div class="color-row"><input type="color" class="color-pick" id="inpStroke" value="${sty.strokeHex}"><button type="button" class="btn sm" id="btnStrokeNone" style="flex:1;height:30px">Keine</button></div></div>
        </div>
      </div>
      ${renderGuidesSectionHtml()}`;

    document.getElementById('btnDeselect').addEventListener('click', () => selectElement(null));
  if (bcFmt) {
    const pb = document.getElementById('bcPayloadBox');
    if (pb) pb.textContent = bcTxt;
    const ou = document.getElementById('btnOpenBcUrl');
    if (ou) ou.href = bcTxt;
    document.getElementById('btnCopyBc')?.addEventListener('click', async () => {
      try { await navigator.clipboard.writeText(bcTxt); showToast('Barcode-Inhalt kopiert ✓'); } catch {}
    });
  }
    document.getElementById('btnDup').addEventListener('click', duplicateSelected);
    document.getElementById('btnDelete').addEventListener('click', deleteSelected);
    wireAlignSectionEvents();
    wireGuidesSectionEvents();

    const fPick = document.getElementById('inpFill');
    fPick.addEventListener('input', () => validSel.forEach(el => applyStyleToEl(el, 'fill', fPick.value)));
    fPick.addEventListener('change', () => { renderLayerList(); pushHistory(); });
    document.getElementById('btnFillNone').addEventListener('click', () => { validSel.forEach(el => applyStyleToEl(el, 'fill', 'none')); renderLayerList(); pushHistory(); });
    const sPick = document.getElementById('inpStroke');
    sPick.addEventListener('input', () => validSel.forEach(el => applyStyleToEl(el, 'stroke', sPick.value)));
    sPick.addEventListener('change', () => { renderLayerList(); pushHistory(); });
    document.getElementById('btnStrokeNone').addEventListener('click', () => { validSel.forEach(el => applyStyleToEl(el, 'stroke', 'none')); renderLayerList(); pushHistory(); });
    return;
  }

  // Case C: Single Selection
  const el = validSel[0];
  const tag = el.tagName.toLowerCase();
  const isText = tag === 'text';
  const bcFmt = el.getAttribute('data-barcode-format') || '';
  const bcTxt = el.getAttribute('data-barcode-text') || '';
  const bcIsUrl = /^https?:\/\//i.test(bcTxt);
  const st = ensureElState(el);
  const sty = getEffectiveStyle(el);
  const parentGrp = findSemanticGroup(el);

  box.innerHTML = `
    <div class="sec">
      <div class="sec-head">
        <div class="sel-badge"><span class="sel-tag">&lt;${tag}&gt;</span><span class="inline-ic-row">${bcFmt ? (phIcon('barcode', 13, 'ph-duotone') + escHtml(bcFmt)) : (el.getAttribute('id') ? '#'+escHtml(el.getAttribute('id')) : (isText ? escHtml((el.textContent||'').trim().slice(0,18)) : (parentGrp ? 'in #'+escHtml(parentGrp.getAttribute('id')) : 'Vektorform')))}</span></div>
        <button type="button" class="btn sm icon" id="btnDeselect" title="Auswahl aufheben" aria-label="Auswahl aufheben">${phIcon('x', 13)}</button>
      </div>
      <div class="act-grid">
        <button type="button" class="btn sm" id="btnSelGroup" ${parentGrp ? '' : 'disabled'}>${phIcon('arrowUp', 13)}<span>Gruppe${parentGrp ? ' (#'+escHtml(parentGrp.getAttribute('id').slice(0,11))+')' : ''}</span></button>
        <button type="button" class="btn sm" id="btnDup">${phIcon('copy', 13)}<span>Duplizieren</span></button>
      </div>
    </div>

    ${bcFmt ? `
    <div class="sec bc-card">
      <div class="sec-head"><span class="sec-title" style="color:#34D399">2D-Barcode · Bit-exakt &amp; scanbar</span><span class="sc-badge ok">${bcFmt}</span></div>
      <div class="bc-payload" id="bcPayloadBox"></div>
      <div class="act-grid">
        <button type="button" class="btn sm" id="btnCopyBc">${phIcon('copy', 13)}<span>Inhalt kopieren</span></button>
        ${bcIsUrl ? `<a class="btn sm" id="btnOpenBcUrl" target="_blank" rel="noopener noreferrer" style="text-decoration:none"><span>Link öffnen</span>${phIcon('arrowSquareOut', 12)}</a>` : '<span class="btn sm" style="opacity:.55;cursor:default">100 % Vektor</span>'}
      </div>
    </div>` : ''}

    ${renderAlignSectionHtml(1)}

    ${isText ? `
    <div class="sec">
      <div class="sec-head"><span class="sec-title">Text &amp; Typografie</span></div>
      <div class="field"><label>Inhalt (live im SVG)</label><input type="text" class="finp text-inp" id="inpTextContent"></div>
      <div class="grid2">
        <div class="field"><label>Schriftgröße</label><input type="number" class="finp" id="inpFontSize" min="4" max="180" step="1" value="${sty.fontSize}"></div>
        <div class="field"><label>Schriftschnitt</label><button type="button" class="btn sm ${sty.isBold ? 'active' : ''}" id="btnBold" style="height:30px">Fett: ${sty.isBold ? 'An' : 'Aus'}</button></div>
      </div>
    </div>` : ''}

    <div class="sec">
      <div class="sec-head"><span class="sec-title">Position &amp; Transformation</span><button type="button" class="btn sm" id="btnResetEl">Zurücksetzen</button></div>
      <div class="grid2">
        <div class="field"><label><span>Versatz X</span><span>px</span></label><input type="number" class="finp" id="inpTx" step="1" value="${r2(st.tx)}"></div>
        <div class="field"><label><span>Versatz Y</span><span>px</span></label><input type="number" class="finp" id="inpTy" step="1" value="${r2(st.ty)}"></div>
        <div class="field"><label><span>Skala X</span><span>%</span></label><input type="number" class="finp" id="inpSx" min="8" max="1200" step="5" value="${Math.round(st.sx*100)}"></div>
        <div class="field"><label><span>Skala Y</span><span>%</span></label><input type="number" class="finp" id="inpSy" min="8" max="1200" step="5" value="${Math.round(st.sy*100)}"></div>
      </div>
      <button type="button" class="btn sm lock-btn ${lockAspect ? 'active' : ''}" id="btnLockAspect">Proportional skalieren: ${lockAspect ? 'An' : 'Aus'}</button>
      <div class="field">
        <label><span>Drehung</span><span><input type="number" class="finp" id="inpRot" min="-180" max="180" step="1" value="${Math.round(st.rot)}" style="width:62px;height:24px;font-size:11px"> °</span></label>
        <input type="range" class="range-full" id="rngRot" min="-180" max="180" step="1" value="${Math.round(st.rot)}">
      </div>
    </div>

    <div class="sec">
      <div class="sec-head"><span class="sec-title">Farbe, Kontur &amp; Deckkraft</span></div>
      <div class="grid2">
        <div class="field"><label><span>Füllung</span><span>${sty.fillNone ? 'keine' : sty.fillHex}</span></label>
          <div class="color-row"><input type="color" class="color-pick" id="inpFill" value="${sty.fillHex}"><button type="button" class="btn sm ${sty.fillNone ? 'active' : ''}" id="btnFillNone" style="flex:1;height:30px">Keine</button></div></div>
        <div class="field"><label><span>Kontur</span><span>${sty.strokeNone ? 'keine' : sty.strokeHex}</span></label>
          <div class="color-row"><input type="color" class="color-pick" id="inpStroke" value="${sty.strokeHex}"><button type="button" class="btn sm ${sty.strokeNone ? 'active' : ''}" id="btnStrokeNone" style="flex:1;height:30px">Keine</button></div></div>
      </div>
      <div class="grid2">
        <div class="field"><label><span>Konturstärke</span><span id="lblSw">${sty.strokeWidth}</span></label><input type="range" class="range-full" id="rngSw" min="0" max="12" step="0.5" value="${sty.strokeWidth}"></div>
        <div class="field"><label><span>Deckkraft</span><span id="lblOp">${Math.round(sty.opacity*100)}%</span></label><input type="range" class="range-full" id="rngOp" min="5" max="100" step="5" value="${Math.round(sty.opacity*100)}"></div>
      </div>
    </div>

    <div class="sec">
      <div class="sec-head"><span class="sec-title">Ebenen-Reihenfolge &amp; Aktion</span></div>
      <div class="act-grid">
        <button type="button" class="btn sm" id="btnFront">${phIcon('arrowUp', 13)}<span>Nach vorne</span></button>
        <button type="button" class="btn sm" id="btnBack">${phIcon('arrowDown', 13)}<span>Nach hinten</span></button>
        <button type="button" class="btn sm" id="btnToggleVis">${el.style.display === 'none' ? (phIcon('eye', 13) + '<span>Einblenden</span>') : (phIcon('eyeOff', 13) + '<span>Ausblenden</span>')}</button>
        <button type="button" class="btn sm danger" id="btnDelete">${phIcon('trash', 13)}<span>Löschen</span></button>
      </div>
    </div>
    ${renderGuidesSectionHtml()}`;

  document.getElementById('btnDeselect').addEventListener('click', () => selectElement(null));
  if (bcFmt) {
    const pb = document.getElementById('bcPayloadBox');
    if (pb) pb.textContent = bcTxt;
    const ou = document.getElementById('btnOpenBcUrl');
    if (ou) ou.href = bcTxt;
    document.getElementById('btnCopyBc')?.addEventListener('click', async () => {
      try { await navigator.clipboard.writeText(bcTxt); showToast('Barcode-Inhalt kopiert ✓'); } catch {}
    });
  }
  document.getElementById('btnSelGroup').addEventListener('click', () => {
    if (parentGrp) { selectElement(parentGrp); showToast('Gruppe gewählt: #' + parentGrp.getAttribute('id')); }
  });
  document.getElementById('btnDup').addEventListener('click', duplicateSelected);
  document.getElementById('btnResetEl').addEventListener('click', () => {
    const cur = ensureElState(el);
    applyElState(el, { ...cur, tx: 0, ty: 0, sx: 1, sy: 1, rot: 0 });
    renderGizmo(); renderInspector(); pushHistory(); showToast('Transformation zurückgesetzt');
  });
  document.getElementById('btnLockAspect').addEventListener('click', () => { lockAspect = !lockAspect; renderInspector(); });
  wireAlignSectionEvents();
  wireGuidesSectionEvents();

  const bindTf = (id, fn) => {
    const inp = document.getElementById(id); if (!inp) return;
    inp.addEventListener('input', () => {
      const val = parseFloat(inp.value); if (isNaN(val)) return;
      const cur = { ...ensureElState(el) }; fn(cur, val);
      applyElState(el, cur); renderGizmo(); syncInspectorNumerics(cur);
    });
    inp.addEventListener('change', () => pushHistory());
  };
  bindTf('inpTx', (s, v) => { s.tx = v; });
  bindTf('inpTy', (s, v) => { s.ty = v; });
  bindTf('inpSx', (s, v) => { const ns = clamp(v/100, 0.08, 12); if (lockAspect) s.sy = r3(clamp(s.sy*(ns/Math.max(0.001,s.sx)),0.08,12)); s.sx = r3(ns); });
  bindTf('inpSy', (s, v) => { const ns = clamp(v/100, 0.08, 12); if (lockAspect) s.sx = r3(clamp(s.sx*(ns/Math.max(0.001,s.sy)),0.08,12)); s.sy = r3(ns); });
  bindTf('inpRot', (s, v) => { s.rot = clamp(v, -180, 180); });
  bindTf('rngRot', (s, v) => { s.rot = clamp(v, -180, 180); });

  if (isText) {
    const tc = document.getElementById('inpTextContent'); tc.value = el.textContent || '';
    tc.addEventListener('input', () => { el.textContent = tc.value; renderTextList(); renderGizmo(); });
    tc.addEventListener('change', () => pushHistory());
    const fs = document.getElementById('inpFontSize');
    fs.addEventListener('input', () => { const v = parseFloat(fs.value); if (!isNaN(v) && v >= 4) { el.setAttribute('font-size', String(v)); renderGizmo(); } });
    fs.addEventListener('change', () => pushHistory());
    document.getElementById('btnBold').addEventListener('click', () => {
      el.setAttribute('font-weight', getEffectiveStyle(el).isBold ? '400' : '700');
      renderInspector(); pushHistory();
    });
  }

  const fPick = document.getElementById('inpFill');
  fPick.addEventListener('input', () => applyStyleToEl(el, 'fill', fPick.value));
  fPick.addEventListener('change', () => { renderInspector(); renderLayerList(); pushHistory(); });
  document.getElementById('btnFillNone').addEventListener('click', () => { applyStyleToEl(el, 'fill', 'none'); renderInspector(); renderLayerList(); pushHistory(); });

  const sPick = document.getElementById('inpStroke');
  sPick.addEventListener('input', () => { applyStyleToEl(el, 'stroke', sPick.value); if (getEffectiveStyle(el).strokeWidth === 0) applyStyleToEl(el, 'stroke-width', '1.5'); });
  sPick.addEventListener('change', () => { renderInspector(); renderLayerList(); pushHistory(); });
  document.getElementById('btnStrokeNone').addEventListener('click', () => { applyStyleToEl(el, 'stroke', 'none'); renderInspector(); renderLayerList(); pushHistory(); });

  const rngSw = document.getElementById('rngSw');
  rngSw.addEventListener('input', () => {
    document.getElementById('lblSw').textContent = rngSw.value;
    applyStyleToEl(el, 'stroke-width', rngSw.value);
    if (getEffectiveStyle(el).strokeNone && Number(rngSw.value) > 0) applyStyleToEl(el, 'stroke', sPick.value);
  });
  rngSw.addEventListener('change', () => pushHistory());

  const rngOp = document.getElementById('rngOp');
  rngOp.addEventListener('input', () => { document.getElementById('lblOp').textContent = rngOp.value + '%'; el.setAttribute('opacity', String(r2(Number(rngOp.value)/100))); });
  rngOp.addEventListener('change', () => pushHistory());

  document.getElementById('btnFront').addEventListener('click', () => {
    if (el.parentNode) { el.parentNode.appendChild(el); if (masterSvg.lastChild !== uiLayer) masterSvg.appendChild(uiLayer); pushHistory(); showToast('Nach vorne geholt'); }
  });
  document.getElementById('btnBack').addEventListener('click', () => {
    if (el.parentNode && el.parentNode.firstChild !== el) { el.parentNode.insertBefore(el, el.parentNode.firstChild); pushHistory(); showToast('Nach hinten gestellt'); }
  });
  document.getElementById('btnToggleVis').addEventListener('click', () => {
    el.style.display = el.style.display === 'none' ? '' : 'none';
    renderGizmo(); renderInspector(); renderLayerList(); pushHistory();
  });
  document.getElementById('btnDelete').addEventListener('click', deleteSelected);
}

function duplicateSelected() {
  const valid = selectedEls.filter(el => masterSvg && masterSvg.contains(el));
  if (!valid.length) return;
  const clones = [];
  valid.forEach(el => {
    const srcSt = ensureElState(el);
    const clone = el.cloneNode(true);
    if (clone.getAttribute('id')) clone.setAttribute('id', clone.getAttribute('id') + '-kopie');
    applyElState(clone, { ...srcSt, tx: r2(srcSt.tx + 20), ty: r2(srcSt.ty + 20) });
    el.parentNode.insertBefore(clone, el.nextSibling);
    clones.push(clone);
  });
  indexSvgNodes(); setSelection(clones); renderLayerList(); renderTextList(); pushHistory();
  showToast(clones.length > 1 ? `${clones.length} Elemente dupliziert` : 'Element dupliziert');
}

function deleteSelected() {
  const valid = selectedEls.filter(el => masterSvg && masterSvg.contains(el));
  if (!valid.length) return;
  const n = valid.length;
  selectElement(null);
  valid.forEach(el => el.remove());
  indexSvgNodes(); renderLayerList(); renderTextList(); pushHistory();
  showToast(n > 1 ? `${n} Elemente gelöscht` : 'Element gelöscht');
}

// --- Sidebar Lists & Local AI Data Chat ---
let aiChatHistory = [];
let aiLastExtracted = null;
let aiBusy = false;

function setSidebarTab(tab) {
  activeTab = tab;
  document.querySelectorAll('.stab').forEach(b => b.classList.toggle('active', b.dataset.stab === tab));
  document.querySelectorAll('.spanel').forEach(p => p.classList.toggle('active', p.id === 'panel-' + tab));
  if (tab === 'ai' && !aiLastExtracted && !aiBusy && hasLiveAiBackend() && masterSvg && !liveDrawingActive) {
    runAiExtract(false);
  }
}

function highlightSidebarLists(scroll) {
  const eids = new Set(selectedEls.map(el => el.getAttribute('data-eid')).filter(Boolean));
  document.querySelectorAll('.litem').forEach(el => {
    const on = eids.has(el.dataset.eid);
    el.classList.toggle('active', on);
    if (on && scroll && activeTab === 'layers') el.scrollIntoView({ block: 'nearest' });
  });
  const selSet = new Set(selectedEls);
  document.querySelectorAll('.titem').forEach(el => {
    const n = textNodes[Number(el.dataset.idx)];
    const on = n && selSet.has(n);
    el.classList.toggle('active', Boolean(on));
    if (on && scroll && activeTab === 'texts') el.scrollIntoView({ block: 'nearest' });
  });
}

function renderLayerList() {
  const q = (document.getElementById('layerSearch').value || '').trim().toLowerCase();
  document.getElementById('layerClear').classList.toggle('vis', q.length > 0);
  const groups = [...masterSvg.querySelectorAll('g[id]')].filter(g => !isInNonDrawable(g) && g.getAttribute('id') !== 'background');
  const shapes = allEditable.filter(el => !isBackgroundEl(el));
  document.getElementById('layerCnt').textContent = String(shapes.length);
  const list = document.getElementById('layerList'); list.innerHTML = '';
  let shown = 0;

  const addRow = (el, isGrp) => {
    const tag = el.tagName.toLowerCase();
    const id = el.getAttribute('id') || '';
    const sty = getEffectiveStyle(el);
    const bcFmt = el.getAttribute('data-barcode-format') || '';
    const bcTxt = el.getAttribute('data-barcode-text') || '';
    const title = bcFmt ? `${bcFmt} (${bcTxt.slice(0, 20)}${bcTxt.length > 20 ? '…' : ''})` : (isGrp ? `#${id} (Gruppe)` : describeEl(el));
    const sub = bcFmt ? `Bit-exakt & 100 % scanbar · #${id}` : (isGrp ? `${el.querySelectorAll(SHAPE_SEL).length} Elemente` : `${sty.fillNone ? 'kein Fill' : sty.fillHex} · ${sty.strokeNone ? 'keine Kontur' : 'Kontur ' + sty.strokeHex}`);
    if (q && !(title + ' ' + sub + ' ' + tag).toLowerCase().includes(q)) return;
    shown++;
    const row = document.createElement('div');
    row.className = 'litem' + (isGrp ? ' is-group' : '') + (selectedEls.includes(el) ? ' active' : '');
    row.dataset.eid = el.getAttribute('data-eid') || '';
    const swColor = sty.fillNone ? (sty.strokeNone ? 'transparent' : sty.strokeHex) : sty.fillHex;
    const bcLead = bcFmt ? phIcon('barcode', 12, 'ph-duotone') + ' ' : '';
    row.innerHTML = `<span class="swatch" style="background:${swColor}"></span><div class="linfo"><div class="lname">${bcLead}${escHtml(title)}</div><div class="lsub">${escHtml(sub)}</div></div><button type="button" class="eye-btn ${el.style.display === 'none' ? 'hidden-el' : ''}" title="Ein-/Ausblenden" aria-label="Sichtbarkeit umschalten">${el.style.display === 'none' ? phIcon('eyeOff', 14) : phIcon('eye', 14)}</button>`;
    row.addEventListener('click', e => {
      if (e.target.closest('.eye-btn')) return;
      if (e.shiftKey) toggleSelectElement(el, { switchToInspector: true, fromList: true });
      else selectElement(el, { switchToInspector: true, fromList: true });
    });
    row.querySelector('.eye-btn').addEventListener('click', e => {
      e.stopPropagation();
      el.style.display = el.style.display === 'none' ? '' : 'none';
      if (selectedEls.includes(el)) { renderGizmo(); renderInspector(); }
      renderLayerList(); pushHistory();
    });
    list.appendChild(row);
  };
  groups.forEach(g => addRow(g, true));
  shapes.forEach(s => addRow(s, false));
  if (shown === 0) {
    list.innerHTML = `<div class="empty-filter"><span>Keine passenden Elemente gefunden.</span><button type="button" class="btn sm" id="btnResetLayerFilter">Filter zurücksetzen</button></div>`;
    document.getElementById('btnResetLayerFilter').addEventListener('click', () => { document.getElementById('layerSearch').value = ''; renderLayerList(); });
  }
}

function renderTextList() {
  const q = (document.getElementById('txtSearch').value || '').trim().toLowerCase();
  document.getElementById('txtClear').classList.toggle('vis', q.length > 0);
  document.getElementById('txtCnt').textContent = String(textNodes.length);
  const list = document.getElementById('txtList'); list.innerHTML = '';
  let shown = 0;
  textNodes.forEach((n, i) => {
    const val = n.textContent || '';
    if (q && !val.toLowerCase().includes(q)) return;
    shown++;
    const item = document.createElement('div');
    item.className = 'titem' + (selectedEls.includes(n) ? ' active' : '');
    item.dataset.idx = String(i);
    item.innerHTML = `<div class="tmeta"><span>&lt;text #${i+1}&gt;</span><span>x=${n.getAttribute('x')||'-'} y=${n.getAttribute('y')||'-'}</span></div>`;
    const inp = document.createElement('input'); inp.type = 'text'; inp.className = 'tinput'; inp.value = val;
    inp.addEventListener('focus', () => selectElement(n, { switchToInspector: false }));
    inp.addEventListener('input', () => {
      n.textContent = inp.value; renderGizmo();
      if (primarySel() === n) { const ti = document.getElementById('inpTextContent'); if (ti && document.activeElement !== ti) ti.value = inp.value; }
      if (mode === 'code') renderView();
    });
    inp.addEventListener('change', () => pushHistory());
    item.appendChild(inp); list.appendChild(item);
  });
  if (shown === 0) {
    list.innerHTML = textNodes.length === 0
      ? '<div class="empty-filter"><span>Keine &lt;text&gt;-Elemente in diesem SVG erkannt.</span></div>'
      : `<div class="empty-filter"><span>Keine Texte gefunden.</span><button type="button" class="btn sm" id="btnResetTxtFilter">Filter zurücksetzen</button></div>`;
    const b = document.getElementById('btnResetTxtFilter');
    if (b) b.addEventListener('click', () => { document.getElementById('txtSearch').value = ''; renderTextList(); });
  }
}

function applyBuild() {
  if (!masterSvg) return;
  const cut = Math.round((buildPct / 100) * allEditable.length);
  allEditable.forEach((el, i) => { el.style.opacity = i < cut ? '' : '0'; });
}

function wireZoomControls() {
  document.getElementById('btnZoomIn')?.addEventListener('click', () => zoomAroundViewportCenter(1.25));
  document.getElementById('btnZoomOut')?.addEventListener('click', () => zoomAroundViewportCenter(1 / 1.25));
  document.getElementById('btnZoomReset')?.addEventListener('click', () => fitCanvasZoom());
  document.getElementById('btnZoomFit')?.addEventListener('click', () => fitCanvasZoom());
  document.getElementById('btnHandTool')?.addEventListener('click', () => {
    setHandMode(!handMode);
    showToast(handMode ? 'Hand-Werkzeug aktiv — auf dem Canvas ziehen zum Verschieben (H / Esc)' : 'Auswahl-Werkzeug aktiv');
  });
  document.getElementById('btnCanvasFs')?.addEventListener('click', () => toggleCanvasFullscreen());
  document.getElementById('btnFsPanel')?.addEventListener('click', () => {
    setSidebarOpen(!sidebarOpen, false);
    updateFullscreenButtons();
    if (Math.abs(zoom - 1) < 0.02) { baseFitW = 0; requestAnimationFrame(() => applyZoom()); }
  });
  document.getElementById('btnFsUndo')?.addEventListener('click', doUndo);
  document.getElementById('btnFsRedo')?.addEventListener('click', doRedo);
  updateFullscreenButtons();
  updateHistoryBtns();
  setHandMode(handMode);
}

// --- Vektor-CRUD: Create New Shapes Directly at Visible Canvas Center ---
let crudSeq = 1;
function getVisibleSvgCenter() {
  const vb = getViewBoxObj(masterSvg);
  const stg = document.getElementById('svgStage');
  const sCtm = masterSvg && masterSvg.getScreenCTM();
  if (stg && sCtm) {
    const sr = stg.getBoundingClientRect();
    const p = svgPt(sCtm.inverse(), sr.left + sr.width / 2, sr.top + sr.height / 2);
    if (p.x >= vb.x && p.x <= vb.x + vb.w && p.y >= vb.y && p.y <= vb.y + vb.h) {
      return { x: r2(p.x), y: r2(p.y) };
    }
  }
  return { x: r2(vb.x + vb.w / 2), y: r2(vb.y + vb.h / 2) };
}

function addNewShape(kind) {
  if (!masterSvg) return;
  if (mode === 'curtain' || mode === 'code') {
    mode = 'editor';
    document.querySelectorAll('[data-mode]').forEach(x => x.classList.toggle('active', x.dataset.mode === mode));
    renderView();
  }
  const vb = getViewBoxObj(masterSvg);
  const c = getVisibleSvgCenter();
  const unit = Math.max(20, Math.min(vb.w, vb.h));
  let el = null;
  let label = 'Element';

  if (kind === 'rect') {
    const w = r2(unit * 0.16), h = r2(unit * 0.10);
    el = document.createElementNS(SVG_NS, 'rect');
    el.setAttribute('x', r2(c.x - w / 2)); el.setAttribute('y', r2(c.y - h / 2));
    el.setAttribute('width', w); el.setAttribute('height', h);
    el.setAttribute('rx', r2(Math.max(4, unit * 0.01)));
    el.setAttribute('fill', '#eef4ff'); el.setAttribute('stroke', '#2563eb');
    el.setAttribute('stroke-width', r2(Math.max(1.5, unit * 0.003)));
    label = 'Rechteck';
  } else if (kind === 'circle') {
    const rad = r2(Math.max(8, unit * 0.022));
    el = document.createElementNS(SVG_NS, 'circle');
    el.setAttribute('cx', c.x); el.setAttribute('cy', c.y); el.setAttribute('r', rad);
    el.setAttribute('fill', '#e2efd8'); el.setAttribute('stroke', '#3c632b');
    el.setAttribute('stroke-width', r2(Math.max(1.2, unit * 0.002)));
    label = 'Kreis';
  } else if (kind === 'line') {
    const len = r2(unit * 0.18);
    el = document.createElementNS(SVG_NS, 'line');
    el.setAttribute('x1', r2(c.x - len / 2)); el.setAttribute('y1', c.y);
    el.setAttribute('x2', r2(c.x + len / 2)); el.setAttribute('y2', c.y);
    el.setAttribute('stroke', '#1e293b');
    el.setAttribute('stroke-width', r2(Math.max(2, unit * 0.004)));
    el.setAttribute('stroke-linecap', 'round');
    label = 'Linie';
  } else if (kind === 'arrow') {
    const len = r2(unit * 0.18), ah = r2(Math.max(7, unit * 0.018));
    const sw = r2(Math.max(2, unit * 0.004));
    el = document.createElementNS(SVG_NS, 'g');
    el.setAttribute('id', 'pfeil-' + (crudSeq++));
    el.setAttribute('data-atomic', '1');
    const ln = document.createElementNS(SVG_NS, 'line');
    ln.setAttribute('x1', r2(c.x - len / 2)); ln.setAttribute('y1', c.y);
    ln.setAttribute('x2', r2(c.x + len / 2 - ah * 0.7)); ln.setAttribute('y2', c.y);
    ln.setAttribute('stroke', '#e63946'); ln.setAttribute('stroke-width', sw); ln.setAttribute('stroke-linecap', 'round');
    const hd = document.createElementNS(SVG_NS, 'polygon');
    const xTip = r2(c.x + len / 2), xBase = r2(c.x + len / 2 - ah);
    hd.setAttribute('points', `${xTip},${c.y} ${xBase},${r2(c.y - ah * 0.55)} ${xBase},${r2(c.y + ah * 0.55)}`);
    hd.setAttribute('fill', '#e63946');
    el.appendChild(ln); el.appendChild(hd);
    label = 'Pfeil';
  } else if (kind === 'text') {
    el = document.createElementNS(SVG_NS, 'text');
    el.setAttribute('x', c.x); el.setAttribute('y', c.y);
    el.setAttribute('text-anchor', 'middle');
    el.setAttribute('font-family', 'Inter, Arial, Helvetica, sans-serif');
    el.setAttribute('font-size', r2(Math.max(14, unit * 0.032)));
    el.setAttribute('font-weight', '700');
    el.setAttribute('fill', '#111827');
    el.textContent = 'Neuer Text';
    label = 'Text';
  }
  if (!el) return;

  masterSvg.insertBefore(el, uiLayer || null);
  indexSvgNodes();
  selectElement(el, { switchToInspector: true });
  renderLayerList();
  renderTextList();
  pushHistory();
  showToast(label + ' hinzugefügt');
  if (kind === 'text') {
    const ti = document.getElementById('inpTextContent');
    if (ti) { ti.focus(); ti.select(); }
  }
}

// --- Pure-JS Client Vectorizer (Multi-Color Connected-Component Contours -> Real Editable SVG!) ---
function rdpSimplify(pts, eps) {
  if (pts.length <= 3) return pts;
  let maxD = 0, idx = 0;
  const [x1, y1] = pts[0], [x2, y2] = pts[pts.length - 1];
  const dx = x2 - x1, dy = y2 - y1;
  const lenSq = dx * dx + dy * dy;
  for (let i = 1; i < pts.length - 1; i++) {
    const [px, py] = pts[i];
    let d;
    if (lenSq === 0) d = Math.hypot(px - x1, py - y1);
    else {
      const t = clamp(((px - x1) * dx + (py - y1) * dy) / lenSq, 0, 1);
      d = Math.hypot(px - (x1 + t * dx), py - (y1 + t * dy));
    }
    if (d > maxD) { maxD = d; idx = i; }
  }
  if (maxD > eps) {
    const left = rdpSimplify(pts.slice(0, idx + 1), eps);
    const right = rdpSimplify(pts.slice(idx), eps);
    return left.slice(0, -1).concat(right);
  }
  return [pts[0], pts[pts.length - 1]];
}

function simplifyClosedLoop(pts, eps) {
  if (pts.length <= 4) return pts;
  // Find vertex farthest from pts[0] so closed loop never collapses!
  let farIdx = 1, maxD = -1;
  const [x0, y0] = pts[0];
  for (let i = 1; i < pts.length; i++) {
    const d = (pts[i][0] - x0) ** 2 + (pts[i][1] - y0) ** 2;
    if (d > maxD) { maxD = d; farIdx = i; }
  }
  const h1 = rdpSimplify(pts.slice(0, farIdx + 1), eps);
  const h2 = rdpSimplify(pts.slice(farIdx).concat([pts[0]]), eps);
  return h1.slice(0, -1).concat(h2.slice(0, -1));
}

function traceComponentLoops(cmask, bw, bh) {
  // Exact pixel-cell boundary edges (outer contours + inner holes!)
  const adj = new Map();
  const addEdge = (x1, y1, x2, y2) => {
    const k = x1 + ',' + y1;
    let arr = adj.get(k);
    if (!arr) { arr = []; adj.set(k, arr); }
    arr.push([x2, y2]);
  };
  for (let y = 0; y < bh; y++) {
    for (let x = 0; x < bw; x++) {
      if (!cmask[y * bw + x]) continue;
      if (y === 0 || !cmask[(y - 1) * bw + x]) addEdge(x, y, x + 1, y);
      if (x === bw - 1 || !cmask[y * bw + x + 1]) addEdge(x + 1, y, x + 1, y + 1);
      if (y === bh - 1 || !cmask[(y + 1) * bw + x]) addEdge(x + 1, y + 1, x, y + 1);
      if (x === 0 || !cmask[y * bw + x - 1]) addEdge(x, y + 1, x, y);
    }
  }
  const loops = [];
  for (const [startK, list] of adj) {
    while (list.length) {
      const [sx, sy] = startK.split(',').map(Number);
      const pts = [[sx, sy]];
      let cur = list.pop();
      let guard = 0;
      while (cur && guard++ < bw * bh * 4) {
        if (cur[0] === sx && cur[1] === sy) break;
        pts.push(cur);
        const nextList = adj.get(cur[0] + ',' + cur[1]);
        if (!nextList || !nextList.length) break;
        cur = nextList.pop();
      }
      if (pts.length >= 3) {
        // Remove collinear grid-step points first for super-clean straight CAD/box edges!
        const clean = [];
        for (let i = 0; i < pts.length; i++) {
          const prev = pts[(i - 1 + pts.length) % pts.length];
          const p = pts[i];
          const next = pts[(i + 1) % pts.length];
          const cross = (p[0] - prev[0]) * (next[1] - p[1]) - (p[1] - prev[1]) * (next[0] - p[0]);
          if (cross !== 0) clean.push(p);
        }
        if (clean.length >= 3) loops.push(clean);
      }
    }
  }
  return loops;
}

function vectorizeCanvasToSvg(srcCanvas, maxColors = 4, detail = 2) {
  const sw = srcCanvas.width, sh = srcCanvas.height;
  const maxDim = detail >= 3 ? 480 : (detail === 2 ? 360 : 240);
  const scale = Math.min(1, maxDim / Math.max(sw, sh));
  const w = Math.max(16, Math.round(sw * scale));
  const h = Math.max(16, Math.round(sh * scale));

  const work = document.createElement('canvas');
  work.width = w; work.height = h;
  const ctx = work.getContext('2d', { willReadFrequently: true });
  ctx.fillStyle = '#ffffff';
  ctx.fillRect(0, 0, w, h);
  ctx.drawImage(srcCanvas, 0, 0, w, h);
  const data = ctx.getImageData(0, 0, w, h).data;

  let bgR = 0, bgG = 0, bgB = 0, bgN = 0;
  for (let x = 0; x < w; x++) {
    for (const y of [0, h - 1]) { const o = (y * w + x) * 4; bgR += data[o]; bgG += data[o+1]; bgB += data[o+2]; bgN++; }
  }
  for (let y = 0; y < h; y++) {
    for (const x of [0, w - 1]) { const o = (y * w + x) * 4; bgR += data[o]; bgG += data[o+1]; bgB += data[o+2]; bgN++; }
  }
  bgR = Math.round(bgR / bgN); bgG = Math.round(bgG / bgN); bgB = Math.round(bgB / bgN);
  const bgHex = '#' + [bgR, bgG, bgB].map(v => v.toString(16).padStart(2, '0')).join('');

  const buckets = new Map();
  const fgMask = new Uint8Array(w * h);
  const bgThresh = 38;
  for (let i = 0; i < w * h; i++) {
    const o = i * 4;
    const r = data[o], g = data[o+1], b = data[o+2];
    const dist = Math.abs(r - bgR) + Math.abs(g - bgG) + Math.abs(b - bgB);
    if (dist < bgThresh) continue;
    fgMask[i] = 1;
    const qr = r >> 5, qg = g >> 5, qb = b >> 5;
    const key = (qr << 6) | (qg << 3) | qb;
    let bk = buckets.get(key);
    if (!bk) { bk = { n: 0, r: 0, g: 0, b: 0 }; buckets.set(key, bk); }
    bk.n++; bk.r += r; bk.g += g; bk.b += b;
  }

  const sorted = [...buckets.values()].sort((a, b) => b.n - a.n);
  const palette = [];
  for (const bk of sorted) {
    const cr = Math.round(bk.r / bk.n), cg = Math.round(bk.g / bk.n), cb = Math.round(bk.b / bk.n);
    if (palette.every(p => Math.abs(p.r - cr) + Math.abs(p.g - cg) + Math.abs(p.b - cb) > 75)) {
      palette.push({ r: cr, g: cg, b: cb, hex: '#' + [cr, cg, cb].map(v => v.toString(16).padStart(2, '0')).join('') });
      if (palette.length >= maxColors) break;
    }
  }
  if (!palette.length) palette.push({ r: 28, g: 27, b: 33, hex: '#1c1b21' });

  const labels = new Int8Array(w * h).fill(-1);
  for (let i = 0; i < w * h; i++) {
    if (!fgMask[i]) continue;
    const o = i * 4;
    const r = data[o], g = data[o+1], b = data[o+2];
    let best = 0, bestD = 9999;
    for (let p = 0; p < palette.length; p++) {
      const d = Math.abs(r - palette[p].r) + Math.abs(g - palette[p].g) + Math.abs(b - palette[p].b);
      if (d < bestD) { bestD = d; best = p; }
    }
    labels[i] = best;
  }

  const visited = new Uint8Array(w * h);
  const comps = [];
  const queue = new Int32Array(w * h);
  const minArea = detail >= 3 ? 4 : (detail === 2 ? 7 : 14);
  const eps = detail >= 3 ? 0.85 : (detail === 2 ? 1.2 : 1.8);

  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      const idx0 = y * w + x;
      const col = labels[idx0];
      if (col < 0 || visited[idx0]) continue;
      let qh = 0, qt = 0;
      queue[qt++] = idx0;
      visited[idx0] = 1;
      let minX = x, maxX = x, minY = y, maxY = y;
      const pixels = [];
      while (qh < qt) {
        const cur = queue[qh++];
        pixels.push(cur);
        const cx = cur % w, cy = (cur - cx) / w;
        if (cx < minX) minX = cx; if (cx > maxX) maxX = cx;
        if (cy < minY) minY = cy; if (cy > maxY) maxY = cy;
        if (cx + 1 < w && !visited[cur + 1] && labels[cur + 1] === col) { visited[cur + 1] = 1; queue[qt++] = cur + 1; }
        if (cx - 1 >= 0 && !visited[cur - 1] && labels[cur - 1] === col) { visited[cur - 1] = 1; queue[qt++] = cur - 1; }
        if (cy + 1 < h && !visited[cur + w] && labels[cur + w] === col) { visited[cur + w] = 1; queue[qt++] = cur + w; }
        if (cy - 1 >= 0 && !visited[cur - w] && labels[cur - w] === col) { visited[cur - w] = 1; queue[qt++] = cur - w; }
      }
      if (pixels.length < minArea) continue;
      comps.push({ col, pixels, minX, maxX, minY, maxY });
    }
  }

  comps.sort((a, b) => b.pixels.length - a.pixels.length);
  const kept = comps.slice(0, detail >= 3 ? 260 : 180);
  const sxFactor = sw / w, syFactor = sh / h;
  const groups = palette.map(() => []);

  for (const c of kept) {
    const bw = c.maxX - c.minX + 1, bh = c.maxY - c.minY + 1;
    const cmask = new Uint8Array(bw * bh);
    for (const pi of c.pixels) {
      const px = pi % w, py = (pi - px) / w;
      cmask[(py - c.minY) * bw + (px - c.minX)] = 1;
    }
    const loops = traceComponentLoops(cmask, bw, bh);
    if (!loops.length) continue;
    const dParts = [];
    for (const lp of loops) {
      const simp = simplifyClosedLoop(lp, eps);
      if (simp.length < 3) continue;
      dParts.push('M' + simp.map(([px, py]) => `${r2((px + c.minX) * sxFactor)} ${r2((py + c.minY) * syFactor)}`).join('L') + 'Z');
    }
    if (!dParts.length) continue;
    groups[c.col].push(`<path d="${dParts.join(' ')}" fill="${palette[c.col].hex}" fill-rule="evenodd"/>`);
  }

  let body = `<g id="background"><rect x="0" y="0" width="${sw}" height="${sh}" fill="${bgHex}"/></g>`;
  let totalShapes = 0;
  groups.forEach((paths, gi) => {
    if (!paths.length) return;
    totalShapes += paths.length;
    body += `\n  <g id="farbe-${gi + 1}" fill="${palette[gi].hex}">\n    ${paths.join('\n    ')}\n  </g>`;
  });
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${sw}" height="${sh}" viewBox="0 0 ${sw} ${sh}">\n  ${body}\n</svg>`;
  return { svg, shapes: totalShapes, colors: palette.length };
}

// --- Upload & Interactive 8-Handle Crop Modal (PNG / JPG / WebP + Multi-Page PDF) ---
let cropImg = null;
let cropFileName = 'eigenes-bild.png';
let cropRot = 0; // 0, 90, 180, 270
let cropBox = { x: 0.04, y: 0.04, w: 0.92, h: 0.92 }; // normalized 0..1
let cropDrag = null;
let cropPdfState = null; // { file, baseName, page, pageCount, maxPages, truncatedPages, pageCache }
let cropPdfBusy = false;
let _queuePollTimer = null;
let _refreshLiveStatusFn = null;

function getPdfRenderApiUrl(pageNum) {
  const q = `?page=${encodeURIComponent(pageNum)}&max_dim=2048`;
  if (window.__GEX45_DIRECT__) return '/render-pdf' + q;
  if (window.__LAB_PUBLIC_API__) return window.__LAB_PUBLIC_API__.replace(/\/$/, '') + '/render-pdf' + q;
  return '';
}

let _gexDisabledBeforeLoad = false;

function setCropLoading(active, msg) {
  cropPdfBusy = Boolean(active);
  const ov = document.getElementById('cropLoadingOv');
  const txt = document.getElementById('cropLoadingTxt');
  if (txt && msg) txt.textContent = msg;
  if (ov) {
    ov.classList.toggle('active', cropPdfBusy);
    ov.setAttribute('aria-busy', cropPdfBusy ? 'true' : 'false');
  }
  ['btnPdfPrev', 'btnPdfNext', 'btnCropChangeImg', 'btnCropTrace'].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.disabled = cropPdfBusy;
  });
  const gexBtn = document.getElementById('btnCropGex45');
  if (gexBtn) {
    if (cropPdfBusy) {
      _gexDisabledBeforeLoad = Boolean(gexBtn.disabled);
      gexBtn.disabled = true;
    } else {
      gexBtn.disabled = _gexDisabledBeforeLoad;
    }
  }
}

function clearCropPdfState() {
  cropPdfState = null;
  const bar = document.getElementById('cropPdfBar');
  const ws = document.getElementById('cropWorkspace');
  if (bar) bar.classList.remove('active');
  if (ws) ws.classList.remove('is-pdf');
}

function updateCropPdfBarUI(res) {
  const bar = document.getElementById('cropPdfBar');
  const ws = document.getElementById('cropWorkspace');
  const pageTxt = document.getElementById('pdfPageTxt');
  const prevBtn = document.getElementById('btnPdfPrev');
  const nextBtn = document.getElementById('btnPdfNext');
  const kindPill = document.getElementById('pdfKindPill');
  const metaTxt = document.getElementById('pdfMetaTxt');
  if (!res || !cropPdfState) {
    if (bar) bar.classList.remove('active');
    if (ws) ws.classList.remove('is-pdf');
    return;
  }
  if (bar) bar.classList.add('active');
  if (ws) ws.classList.add('is-pdf');
  const pg = Number(res.page || 1);
  const total = Number(res.page_count || 1);
  const maxPg = Number(res.max_pages || total);
  if (pageTxt) pageTxt.textContent = `Seite ${pg} / ${total}`;
  if (prevBtn) prevBtn.disabled = cropPdfBusy || pg <= 1;
  if (nextBtn) nextBtn.disabled = cropPdfBusy || pg >= maxPg;
  if (kindPill) {
    kindPill.textContent = res.pdf_kind_label || 'Bild-PDF (Scan)';
    kindPill.className = 'pdf-kind-pill' + (res.pdf_kind === 'hybrid' ? ' hybrid' : (res.pdf_kind === 'vector' ? ' vector' : ''));
  }
  if (metaTxt) {
    const truncNote = res.truncated_pages ? ` · max. ${maxPg} S.` : '';
    metaTxt.textContent = `${res.dpi || 175} DPI · ${res.render_ms || 0} ms · RAM-only${truncNote}`;
  }
  const base = cropPdfState.baseName || 'dokument';
  cropFileName = total > 1 ? `${base} (S. ${pg}/${total}).png` : `${base}.png`;
}

function applyCropImageDataUrl(dataUrl) {
  return new Promise((resolve, reject) => {
    const img = new Image();
    img.onload = () => {
      cropImg = img;
      cropRot = 0;
      cropBox = { x: 0.03, y: 0.03, w: 0.94, h: 0.94 };
      const dz = document.getElementById('cropDropZone');
      const ws = document.getElementById('cropWorkspace');
      if (dz) dz.style.display = 'none';
      if (ws) ws.classList.add('has-img');
      renderCropPreview();
      resolve(img);
    };
    img.onerror = () => reject(new Error('Gerenderte Bildvorschau konnte nicht geladen werden.'));
    img.src = dataUrl;
  });
}

async function renderCropPdfPage(pageNum) {
  if (!cropPdfState || cropPdfBusy) return;
  const targetPage = Math.max(1, Number(pageNum || 1));
  const cached = cropPdfState.pageCache.get(targetPage);
  if (cached) {
    cropPdfState.page = cached.page;
    await applyCropImageDataUrl(cached.image_data_url);
    updateCropPdfBarUI(cached);
    return;
  }
  const apiUrl = getPdfRenderApiUrl(targetPage);
  if (!apiUrl) {
    showToast('PDF-Upload benötigt die aktive Live-Engine im cdbLAB (cdblab.de/raum/oeffentlich/unlimited-svg).');
    return;
  }
  const totalHint = cropPdfState.pageCount ? ` / ${cropPdfState.pageCount}` : '';
  setCropLoading(true, `PDF-Seite ${targetPage}${totalHint} wird im RAM gerastert (0 Bytes gespeichert) …`);
  try {
    const resp = await fetch(apiUrl, {
      method: 'POST',
      headers: { 'Content-Type': 'application/pdf' },
      body: cropPdfState.file,
    });
    let j = null;
    try { j = await resp.json(); } catch (_e) { j = null; }
    if (!resp.ok || !j || !j.ok || !j.image_data_url) {
      const msg = (j && j.error)
        || (resp.status === 413 ? 'PDF ist zu groß für die Demo (max. 10 MB).' : `PDF-Renderer meldete HTTP ${resp.status}`);
      throw new Error(msg);
    }
    cropPdfState.page = Number(j.page || targetPage);
    cropPdfState.pageCount = Number(j.page_count || 1);
    cropPdfState.maxPages = Number(j.max_pages || cropPdfState.pageCount);
    cropPdfState.truncatedPages = Boolean(j.truncated_pages);
    if (cropPdfState.pageCache.size >= 10) {
      const firstKey = cropPdfState.pageCache.keys().next().value;
      cropPdfState.pageCache.delete(firstKey);
    }
    cropPdfState.pageCache.set(cropPdfState.page, j);
    await applyCropImageDataUrl(j.image_data_url);
    updateCropPdfBarUI(j);
    if (targetPage === 1) {
      const sNote = j.page_count > 1 ? ` · ${j.page_count} Seiten (oben blättern)` : '';
      showToast(`PDF geladen (${j.pdf_kind_label || 'Scan'} · ${j.dpi} DPI${sNote})`);
    }
  } catch (err) {
    if (!cropImg) clearCropPdfState();
    showToast('PDF-Fehler: ' + (err && err.message ? err.message : 'Unbekannter Fehler'));
  } finally {
    setCropLoading(false);
    if (cropPdfState) {
      const curCached = cropPdfState.pageCache.get(cropPdfState.page);
      if (curCached) updateCropPdfBarUI(curCached);
    }
  }
}

function openCropModal() {
  const ov = document.getElementById('cropOverlay');
  if (ov) ov.classList.add('open');
  if (_refreshLiveStatusFn) {
    _refreshLiveStatusFn();
    if (_queuePollTimer) clearInterval(_queuePollTimer);
    _queuePollTimer = setInterval(_refreshLiveStatusFn, 1800);
  }
}
function closeCropModal() {
  const ov = document.getElementById('cropOverlay');
  if (ov) ov.classList.remove('open');
  if (_queuePollTimer) { clearInterval(_queuePollTimer); _queuePollTimer = null; }
}

function loadCropImageFile(file) {
  if (!file) return;
  const isPdf = (file.type === 'application/pdf') || /\.pdf$/i.test(file.name || '');
  if (isPdf) {
    if (!getPdfRenderApiUrl(1)) {
      showToast('PDF-Upload benötigt die aktive Live-Engine im cdbLAB (cdblab.de/raum/oeffentlich/unlimited-svg) — hier bitte PNG/JPG/WebP nutzen.');
      return;
    }
    const maxMb = window.__GEX45_DIRECT__ ? 25 : 10;
    if (file.size > maxMb * 1024 * 1024) {
      showToast(`PDF zu groß (${(file.size / (1024 * 1024)).toFixed(1).replace('.', ',')} MB · max. ${maxMb} MB).`);
      return;
    }
    cropPdfState = {
      file,
      baseName: (file.name || 'dokument.pdf').replace(/\.pdf$/i, ''),
      page: 1,
      pageCount: 0,
      maxPages: 1,
      truncatedPages: false,
      pageCache: new Map(),
    };
    renderCropPdfPage(1);
    return;
  }
  clearCropPdfState();
  cropFileName = file.name || 'eigenes-bild.png';
  const reader = new FileReader();
  reader.onload = ev => {
    applyCropImageDataUrl(ev.target.result).catch(err => showToast(err.message));
  };
  reader.readAsDataURL(file);
}

function getRotatedCanvas() {
  const c = document.createElement('canvas');
  const swap = (cropRot % 180) !== 0;
  c.width = swap ? cropImg.naturalHeight : cropImg.naturalWidth;
  c.height = swap ? cropImg.naturalWidth : cropImg.naturalHeight;
  const ctx = c.getContext('2d');
  ctx.translate(c.width / 2, c.height / 2);
  ctx.rotate(cropRot * Math.PI / 180);
  ctx.drawImage(cropImg, -cropImg.naturalWidth / 2, -cropImg.naturalHeight / 2);
  return c;
}

function renderCropPreview() {
  if (!cropImg) return;
  const rotC = getRotatedCanvas();
  const cv = document.getElementById('cropCanvas');
  cv.width = rotC.width; cv.height = rotC.height;
  cv.getContext('2d').drawImage(rotC, 0, 0);
  updateCropRectUI();
}

function updateCropRectUI() {
  const rectEl = document.getElementById('cropRect');
  if (!rectEl || !cropImg) return;
  rectEl.style.left = (cropBox.x * 100) + '%';
  rectEl.style.top = (cropBox.y * 100) + '%';
  rectEl.style.width = (cropBox.w * 100) + '%';
  rectEl.style.height = (cropBox.h * 100) + '%';
  const cv = document.getElementById('cropCanvas');
  const pw = Math.max(1, Math.round(cropBox.w * cv.width));
  const ph = Math.max(1, Math.round(cropBox.h * cv.height));
  const dim = document.getElementById('cropDims');
  if (dim) dim.textContent = `${pw} × ${ph} px`;
}

function getCroppedOutputCanvas() {
  const rotC = getRotatedCanvas();
  const sx = Math.round(cropBox.x * rotC.width);
  const sy = Math.round(cropBox.y * rotC.height);
  const sw = Math.max(8, Math.round(cropBox.w * rotC.width));
  const sh = Math.max(8, Math.round(cropBox.h * rotC.height));
  const maxOut = 1600;
  const sc = Math.min(1, maxOut / Math.max(sw, sh));
  const out = document.createElement('canvas');
  out.width = Math.max(8, Math.round(sw * sc));
  out.height = Math.max(8, Math.round(sh * sc));
  out.getContext('2d').drawImage(rotC, sx, sy, sw, sh, 0, 0, out.width, out.height);
  return out;
}

function wireCropModal(onApplyCustomSvg, liveHooks) {
  const ov = document.getElementById('cropOverlay');
  if (!ov) return;
  const inp = document.getElementById('cropFileInput');
  const dz = document.getElementById('cropDropZone');
  const rectEl = document.getElementById('cropRect');

  document.getElementById('btnOpenCrop').addEventListener('click', openCropModal);
  document.getElementById('btnCloseCrop').addEventListener('click', closeCropModal);
  ov.addEventListener('click', e => { if (e.target === ov) closeCropModal(); });

  dz.addEventListener('click', () => inp.click());
  document.getElementById('btnCropChangeImg').addEventListener('click', () => inp.click());
  inp.addEventListener('change', e => { if (e.target.files && e.target.files[0]) loadCropImageFile(e.target.files[0]); inp.value = ''; });

  ['dragenter','dragover'].forEach(ev => dz.addEventListener(ev, e => { e.preventDefault(); dz.classList.add('dragover'); }));
  ['dragleave','drop'].forEach(ev => dz.addEventListener(ev, e => { e.preventDefault(); dz.classList.remove('dragover'); }));
  dz.addEventListener('drop', e => {
    const f = e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files[0];
    if (f) loadCropImageFile(f);
  });

  // Also allow dropping a new image or PDF onto the open crop workspace to replace cleanly
  const cropWs = document.getElementById('cropWorkspace');
  if (cropWs) {
    ['dragenter','dragover'].forEach(ev => cropWs.addEventListener(ev, e => { e.preventDefault(); }));
    cropWs.addEventListener('drop', e => {
      e.preventDefault();
      const f = e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files[0];
      if (f) loadCropImageFile(f);
    });
  }

  // Multi-page PDF stepper controls
  const btnPdfPrev = document.getElementById('btnPdfPrev');
  const btnPdfNext = document.getElementById('btnPdfNext');
  if (btnPdfPrev) btnPdfPrev.addEventListener('click', () => {
    if (cropPdfState && cropPdfState.page > 1 && !cropPdfBusy) renderCropPdfPage(cropPdfState.page - 1);
  });
  if (btnPdfNext) btnPdfNext.addEventListener('click', () => {
    if (cropPdfState && cropPdfState.page < (cropPdfState.maxPages || cropPdfState.pageCount) && !cropPdfBusy) renderCropPdfPage(cropPdfState.page + 1);
  });
  window.addEventListener('keydown', e => {
    if (!ov.classList.contains('open') || !cropPdfState || cropPdfBusy) return;
    if (e.target && ['INPUT', 'SELECT', 'TEXTAREA'].includes(e.target.tagName)) return;
    if (e.key === 'ArrowLeft' && cropPdfState.page > 1) { e.preventDefault(); renderCropPdfPage(cropPdfState.page - 1); }
    else if (e.key === 'ArrowRight' && cropPdfState.page < (cropPdfState.maxPages || cropPdfState.pageCount)) { e.preventDefault(); renderCropPdfPage(cropPdfState.page + 1); }
  });

  // Paste image directly from clipboard (⌘V) while modal is open!
  window.addEventListener('paste', e => {
    if (!ov.classList.contains('open')) return;
    const items = e.clipboardData && e.clipboardData.items;
    if (!items) return;
    for (const it of items) {
      if (it.type && it.type.startsWith('image/')) {
        const f = it.getAsFile();
        if (f) { loadCropImageFile(f); showToast('Bild aus Zwischenablage eingefügt'); break; }
      }
    }
  });

  // Crop presets & Rotate 90°
  document.getElementById('btnCropAll').addEventListener('click', () => { cropBox = { x: 0, y: 0, w: 1, h: 1 }; updateCropRectUI(); });
  document.getElementById('btnCropRot').addEventListener('click', () => { cropRot = (cropRot + 90) % 360; cropBox = { x: 0.03, y: 0.03, w: 0.94, h: 0.94 }; renderCropPreview(); });
  document.querySelectorAll('[data-crop-ar]').forEach(b => b.addEventListener('click', () => {
    if (!cropImg) return;
    const cv = document.getElementById('cropCanvas');
    const ar = Number(b.dataset.cropAr);
    const imgAr = cv.width / cv.height;
    let w = 0.88, h = w * (imgAr / ar);
    if (h > 0.88) { h = 0.88; w = h * (ar / imgAr); }
    cropBox = { x: (1 - w) / 2, y: (1 - h) / 2, w, h };
    updateCropRectUI();
  }));

  // 8-Handle Interactive Crop Box Dragging
  rectEl.addEventListener('pointerdown', e => {
    e.preventDefault(); e.stopPropagation();
    const ch = e.target.getAttribute && e.target.getAttribute('data-ch');
    const cv = document.getElementById('cropCanvas');
    const br = cv.getBoundingClientRect();
    cropDrag = { mode: ch || 'move', sx: e.clientX, sy: e.clientY, br, b0: { ...cropBox } };
    const onMove = ev => {
      if (!cropDrag) return;
      const dx = (ev.clientX - cropDrag.sx) / cropDrag.br.width;
      const dy = (ev.clientY - cropDrag.sy) / cropDrag.br.height;
      const b0 = cropDrag.b0;
      const m = cropDrag.mode;
      const minS = 0.06;
      if (m === 'move') {
        cropBox.x = clamp(b0.x + dx, 0, 1 - b0.w);
        cropBox.y = clamp(b0.y + dy, 0, 1 - b0.h);
      } else {
        let x1 = b0.x, y1 = b0.y, x2 = b0.x + b0.w, y2 = b0.y + b0.h;
        if (m.includes('w')) x1 = clamp(b0.x + dx, 0, x2 - minS);
        if (m.includes('e')) x2 = clamp(b0.x + b0.w + dx, x1 + minS, 1);
        if (m.includes('n')) y1 = clamp(b0.y + dy, 0, y2 - minS);
        if (m.includes('s')) y2 = clamp(b0.y + b0.h + dy, y1 + minS, 1);
        cropBox = { x: x1, y: y1, w: x2 - x1, h: y2 - y1 };
      }
      updateCropRectUI();
    };
    const onUp = () => {
      cropDrag = null;
      window.removeEventListener('pointermove', onMove);
      window.removeEventListener('pointerup', onUp);
    };
    window.addEventListener('pointermove', onMove);
    window.addEventListener('pointerup', onUp);
  });

  // Action 1: Instant Client-Side Trace straight into Editor
  document.getElementById('btnCropTrace').addEventListener('click', () => {
    if (!cropImg) return;
    const btn = document.getElementById('btnCropTrace');
    const origLbl = btn.textContent;
    btn.disabled = true; btn.textContent = 'Zeichnet nach …';
    requestAnimationFrame(() => {
      try {
        const outCanvas = getCroppedOutputCanvas();
        const maxColors = Number(document.getElementById('selTraceColors').value || 4);
        const detail = Number(document.getElementById('selTraceDetail').value || 2);
        const res = vectorizeCanvasToSvg(outCanvas, maxColors, detail);
        const dataUri = outCanvas.toDataURL('image/png');
        onApplyCustomSvg({
          filename: cropFileName,
          origUri: dataUri,
          svg: res.svg,
          shapes: res.shapes,
          engine: 'Browser-Schnelltrace',
          width: outCanvas.width,
          height: outCanvas.height,
        });
        closeCropModal();
        showToast(`Nachgezeichnet: ${res.shapes} editierbare Vektor-Shapes!`);
      } finally {
        btn.disabled = false; btn.textContent = origLbl;
      }
    });
  });

  // Action 2: Download cropped PNG (for GEX45 /form/svg or HF Space)
  document.getElementById('btnCropSavePng').addEventListener('click', () => {
    if (!cropImg) return;
    const outCanvas = getCroppedOutputCanvas();
    const a = document.createElement('a');
    a.href = outCanvas.toDataURL('image/png');
    a.download = cropFileName.replace(/\.[^.]+$/, '') + '-crop.png';
    a.click();
    showToast('Zugeschnittenes PNG gespeichert');
  });

  // Action 3: Live Neural Convert + Real-Time Anonymized GPU Queue & Daily Quota Side Panel!
  const gexBtn = document.getElementById('btnCropGex45');
  const traceBtn = document.getElementById('btnCropTrace');
  const bannerStatic = document.getElementById('cropBannerStatic');
  const quotaCard = document.getElementById('gpuQuotaCard');
  const queueCard = document.getElementById('gpuQueueCard');
  const ackWrap = document.getElementById('cropPublicAckWrap');
  const ackChk = document.getElementById('cropPublicAck');
  const gexModeWrap = document.getElementById('cropGexModeWrap');
  const progBox = document.getElementById('gpuProgBox');
  const openCropBtn = document.getElementById('btnOpenCrop');
  const publicApiBase = (window.__LAB_PUBLIC_API__ || '').replace(/\/$/, '');
  const liveApiBase = window.__GEX45_DIRECT__ ? '' : publicApiBase;
  const hasLiveGpu = Boolean(window.__GEX45_DIRECT__ || publicApiBase);
  let _gpuRunBusy = false;

  const renderQueueAndQuota = (s) => {
    const qNum = document.getElementById('gpuQuotaNum');
    const qBadge = document.getElementById('gpuQuotaBadge');
    const qFill = document.getElementById('gpuQuotaFill');
    const qSub = document.getElementById('gpuQuotaSub');
    const qList = document.getElementById('gpuQueueList');
    const qStatBadge = document.getElementById('gpuQueueBadge');

    if (window.__GEX45_DIRECT__) {
      if (quotaCard) { quotaCard.classList.remove('warn', 'full'); quotaCard.classList.add('live'); }
      if (qNum) qNum.textContent = 'Unlimitiert (Tailnet)';
      if (qBadge) { qBadge.className = 'sc-badge ok'; qBadge.textContent = `Public: ${s.remaining_today}/${s.daily_limit} frei`; }
      if (qFill) { qFill.className = 'quota-fill'; qFill.style.width = '100%'; }
      if (qSub) qSub.textContent = 'Privates BIK-Direkt-Studio (RTX PRO 4000 · 24 GB · Session-only · 0 Bytes gespeichert).';
    } else if (s.kill_switch) {
      if (quotaCard) { quotaCard.classList.remove('live', 'full'); quotaCard.classList.add('warn'); }
      if (qNum) qNum.textContent = 'Live-GPU pausiert';
      if (qBadge) { qBadge.className = 'sc-badge warn'; qBadge.textContent = 'Pause'; }
      if (qFill) { qFill.className = 'quota-fill low'; qFill.style.width = '0%'; }
      if (qSub) qSub.textContent = 'Demo-GPU vorübergehend pausiert — alle 8 Referenzbeispiele & Browser-Konturtrace sind voll nutzbar.';
      if (gexBtn && !_gpuRunBusy) gexBtn.disabled = true;
    } else {
      const rem = Number(s.remaining_today || 0);
      const lim = Number(s.daily_limit || 50);
      const pct = Math.max(0, Math.min(100, Math.round((rem / Math.max(1, lim)) * 100)));
      if (qNum) qNum.textContent = `${rem} / ${lim} Läufe frei`;
      if (qFill) {
        qFill.style.width = pct + '%';
        qFill.className = 'quota-fill' + (rem === 0 ? ' empty' : (rem <= 10 ? ' low' : ''));
      }
      if (rem <= 0) {
        if (quotaCard) { quotaCard.classList.remove('live', 'warn'); quotaCard.classList.add('full'); }
        if (qBadge) { qBadge.className = 'sc-badge err'; qBadge.textContent = 'Ausgeschöpft'; }
        if (qSub) qSub.textContent = `Heute sind alle ${lim} kostenlosen GPU-Läufe verbraucht — morgen ab 00:00 Uhr wieder ${lim} frei!`;
        if (gexBtn && !_gpuRunBusy) gexBtn.disabled = true;
      } else {
        if (quotaCard) { quotaCard.classList.remove('full', 'warn'); quotaCard.classList.add(rem <= 10 ? 'warn' : 'live'); }
        if (qBadge) { qBadge.className = 'sc-badge ' + (rem <= 10 ? 'warn' : 'ok'); qBadge.textContent = 'Reset 00:00'; }
        if (qSub) qSub.textContent = `Fair Use: max. ${s.ip_hourly_limit}/Std. · ${s.max_mb} MB Bild / ${s.max_pdf_mb || 10} MB PDF · Session-only (0 Bytes gespeichert).`;
        if (gexBtn && !_gpuRunBusy) gexBtn.disabled = false;
      }
    }

    // Live anonymized GPU Queue list
    const items = Array.isArray(s.queue_items) ? s.queue_items : [];
    const activeCnt = items.filter(it => it.state === 'running').length;
    const waitCnt = items.filter(it => it.state === 'queued').length;
    if (qStatBadge) {
      if (items.length === 0) { qStatBadge.className = 'sc-badge ok'; qStatBadge.textContent = 'GPU frei'; }
      else if (waitCnt > 0) { qStatBadge.className = 'sc-badge warn'; qStatBadge.textContent = `${activeCnt} aktiv · ${waitCnt} wartet`; }
      else { qStatBadge.className = 'sc-badge ok'; qStatBadge.textContent = `${activeCnt} Lauf aktiv`; }
    }
    if (qList) {
      if (items.length === 0) {
        qList.innerHTML = `<div class="q-row idle">${phIcon('check', 13)}<span>Keine laufenden Jobs — dein Zuschnitt startet sofort ohne Wartezeit.</span></div>`;
      } else {
        qList.innerHTML = items.map(it => {
          const isInt = it.scope === 'internal';
          const isWait = it.state === 'queued';
          const dotCls = isInt ? 'q-dot int' : (isWait ? 'q-dot wait' : 'q-dot');
          const rowCls = isWait ? 'q-row wait' : 'q-row active';
          const left = isInt
            ? `${phIcon('lock', 12)} Interner BIK-Lauf (Vorrang)`
            : (isWait ? `${phIcon('spinner', 12, 'ph-spin')} Lauf #${it.slot} (anonym · wartet)` : `${phIcon('lightning', 12, 'ph-duotone')} Lauf #${it.slot} (anonym · aktiv)`);
          const right = isInt
            ? `${Number(it.elapsed_s || 0).toFixed(0)} s`
            : (isWait ? `${Number(it.elapsed_s || 0).toFixed(0)} s` : `${it.tokens || 0} Tok · ${Number(it.tok_per_s || 0).toFixed(0)} t/s · ${Number(it.elapsed_s || 0).toFixed(0)} s`);
          return `<div class="${rowCls}"><span style="display:flex;align-items:center;gap:6px;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap"><span class="${dotCls}"></span>${left}</span><span style="flex:none">${right}</span></div>`;
        }).join('');
      }
    }
  };

  const refreshPublicQuota = async () => {
    if (!hasLiveGpu) return;
    try {
      const r = await fetch(liveApiBase + '/status', { cache: 'no-store' });
      const s = await r.json();
      if (s && s.ok) renderQueueAndQuota(s);
    } catch (_e) {
      const qSub = document.getElementById('gpuQuotaSub');
      if (qSub && !window.__GEX45_DIRECT__) qSub.textContent = 'Live-Status wird geprüft … 8 Beispiele & Browser-Konturtrace sind jederzeit nutzbar.';
    }
  };
  _refreshLiveStatusFn = hasLiveGpu ? refreshPublicQuota : null;

  if (hasLiveGpu) {
    if (openCropBtn) {
      openCropBtn.classList.add('live-gex');
      openCropBtn.innerHTML = phIcon('upload', 14, 'ph-duotone') + '<span>Bild / PDF</span>';
      openCropBtn.title = window.__GEX45_DIRECT__
        ? 'Bild oder PDF (auch Bild-PDFs) zuschneiden & direkt auf GEX45 GPU vektorisieren (unlimitiert)'
        : 'Bild oder PDF (auch Bild-PDFs) zuschneiden & live auf deutscher GPU vektorisieren (50 Läufe/Tag)';
    }
    if (bannerStatic) bannerStatic.style.display = 'none';
    if (quotaCard) quotaCard.style.display = 'flex';
    if (queueCard) queueCard.style.display = 'flex';
    if (!window.__GEX45_DIRECT__ && ackWrap) ackWrap.style.display = 'flex';
    refreshPublicQuota();
    if (gexModeWrap) gexModeWrap.style.display = 'flex';
    if (gexBtn) gexBtn.style.display = 'inline-flex';
    if (traceBtn) {
      traceBtn.classList.remove('primary');
      traceBtn.innerHTML = phIcon('vector', 14) + '<span>Schnelltrace</span>';
    }
    if (gexBtn) {
      gexBtn.addEventListener('click', async () => {
        if (!cropImg) { showToast('Bitte zuerst links ein Bild oder PDF ablegen oder per ⌘V einfügen.'); return; }
        if (publicApiBase && !window.__GEX45_DIRECT__ && ackChk && !ackChk.checked) {
          showToast('Bitte kurz das Datenschutz-Häkchen (Session-only · keine vertraulichen Daten) bestätigen.');
          return;
        }
        const origHtml = gexBtn.innerHTML;
        _gpuRunBusy = true;
        gexBtn.disabled = true;
        if (traceBtn) traceBtn.disabled = true;
        if (progBox) { progBox.classList.remove('error'); progBox.classList.add('active'); }
        let lastToks = 0, lastTps = 0, lastElap = 0, lastPartialLen = 0, startedLiveCanvas = false;
        const ldBar = document.getElementById('liveDrawBar');
        const setLiveBar = (phase, pct, toks, tps, elap, lsh, ltx, preview, isErr) => {
          if (!ldBar) return;
          ldBar.classList.add('active');
          ldBar.classList.toggle('error', !!isErr);
          const ph = document.getElementById('ldPhase'); if (ph) ph.textContent = phase;
          const bf = document.getElementById('ldBarFill'); if (bf) bf.style.width = clamp(pct, 6, 100) + '%';
          const kt = document.getElementById('ldTok'); if (kt) kt.textContent = `Tok: ${toks}`;
          const ks = document.getElementById('ldTps'); if (ks) ks.textContent = `${Number(tps||0).toFixed(1).replace('.',',')} t/s`;
          const ke = document.getElementById('ldTime'); if (ke) ke.textContent = `${Number(elap||0).toFixed(1).replace('.',',')} s`;
          const ksh = document.getElementById('ldShapes'); if (ksh) ksh.textContent = `${lsh||0} Shapes · ${ltx||0} <text>`;
          const st = document.getElementById('ldStream'); if (st && preview) st.textContent = preview;
        };
        const setProg = (phase, pct, toks, tps, elap, preview, lsh, ltx) => {
          lastToks = toks; lastTps = tps; lastElap = elap;
          const ph = document.getElementById('gpuProgPhaseTxt'); if (ph) ph.textContent = phase;
          const bf = document.getElementById('gpuBarFill'); if (bf) bf.style.width = clamp(pct, 6, 100) + '%';
          const kt = document.getElementById('gpuKpiTok'); if (kt) kt.textContent = `Tok: ${toks}`;
          const ks = document.getElementById('gpuKpiTps'); if (ks) ks.textContent = `${Number(tps||0).toFixed(1).replace('.',',')} t/s`;
          const ke = document.getElementById('gpuKpiTime'); if (ke) ke.textContent = `${Number(elap||0).toFixed(1).replace('.',',')} s`;
          const st = document.getElementById('gpuStreamLine'); if (st && preview) st.textContent = preview;
          if (startedLiveCanvas) setLiveBar(phase, pct, toks, tps, elap, lsh || 0, ltx || 0, preview, false);
        };
        setProg('Sende Zuschnitt an GEX45 …', 8, 0, 0, 0, 'POST /convert/start …', 0, 0);
        try {
          const outCanvas = getCroppedOutputCanvas();
          const dataUri = outCanvas.toDataURL('image/png');
          const b64 = dataUri.split(',')[1];
          const gexMode = (document.getElementById('selGexMode') || {}).value || 'cad';
          const payload = { image_b64: b64, filename: cropFileName, mode: gexMode, clean: 'clean' };
          if (publicApiBase && !window.__GEX45_DIRECT__) {
            payload.ack_public = Boolean(ackChk && ackChk.checked);
            payload.hp = (document.getElementById('cropHp') || {}).value || '';
          }
          const startResp = await fetch(liveApiBase + '/convert/start', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload),
          });
          const sj = await startResp.json();
          if (!sj.ok || !sj.job_id) throw new Error(sj.error || 'Job konnte nicht gestartet werden');
          const jobId = sj.job_id;
          activeLiveJobId = jobId;
          activeLiveApiBase = liveApiBase;
          const cb = document.getElementById('btnCancelLive');
          if (cb) { cb.style.display = 'inline-flex'; cb.disabled = false; cb.innerHTML = phIcon('stop', 12) + '<span>Abbrechen</span>'; }
          refreshPublicQuota();

          // Switch straight into Live Split-View Drawing mode (just like the demo video!)
          if (liveHooks && typeof liveHooks.onLiveStart === 'function') {
            startedLiveCanvas = true;
            closeCropModal();
            liveHooks.onLiveStart({
              filename: cropFileName, origUri: dataUri,
              width: outCanvas.width, height: outCanvas.height,
            });
            setLiveBar('DeepEncoder bereitet Zeichnung auf GEX45 vor …', 10, 0, 0, 0, 0, 0, 'Warte auf erste Vektor-Striche …', false);
          }

          while (true) {
            await new Promise(res => setTimeout(res, 380));
            const pr = await fetch(liveApiBase + '/convert/status/' + encodeURIComponent(jobId));
            const st = await pr.json();
            if (!st.ok) throw new Error(st.error || 'Status-Fehler');
            const toks = st.tokens || 0;
            const estPct = st.status === 'done' ? 100 : Math.min(95, 12 + Math.round((toks / 4500) * 80));
            setProg(st.phase || 'GPU zeichnet live …', estPct, toks, st.tok_per_s || 0, st.elapsed_s || 0, st.preview || '<svg …', st.live_shapes || 0, st.live_texts || 0);
            if (startedLiveCanvas && st.partial_svg && st.partial_svg.length !== lastPartialLen && liveHooks && typeof liveHooks.onLiveFrame === 'function') {
              lastPartialLen = st.partial_svg.length;
              liveHooks.onLiveFrame(st.partial_svg, st.live_shapes || 0, st.live_texts || 0, Boolean(st.live_in_defs));
            }
            if (st.status === 'done') {
              const j = st.result;
              if (!j || !j.ok || !j.svg) throw new Error((j && j.error) || 'Kein SVG erhalten');
              if (ldBar) { ldBar.classList.remove('active', 'error'); }
              onApplyCustomSvg({
                filename: cropFileName, origUri: dataUri, svg: j.svg,
                shapes: j.meta?.shapes || 0, texts: j.meta?.texts_count || 0,
                wall_s: j.meta?.wall_s || 0, tokens: j.meta?.tokens || 0, tok_per_s: j.meta?.tok_per_s || 0,
                peak_vram_gb: j.meta?.peak_vram_gb || 0, ids_fixed: j.meta?.ids_fixed || 0,
                cropped: j.meta?.viewbox_cropped ?? true, temp: j.meta?.temperature ?? 0,
                truncated: !!j.meta?.truncated, notice: j.meta?.notice || '',
                engine: 'GEX45 Unlimited-SVG (DeepSeek-OCR · MIT)', width: outCanvas.width, height: outCanvas.height,
              });
              closeCropModal();
              refreshPublicQuota();
              const extra = j.meta?.truncated ? ' (automatisch abgeschlossen ✓)' : '!';
              showToast(`GEX45 fertig: ${j.meta?.shapes||0} Shapes · ${j.meta?.texts_count||0} <text> in ${Number(j.meta?.wall_s||0).toFixed(1).replace('.',',')} s${extra}`);
              break;
            }
            if (st.status === 'error') throw new Error(st.error || 'GPU-Konvertierung fehlgeschlagen');
          }
        } catch (err) {
          if (startedLiveCanvas) {
            liveDrawingActive = false;
            const sp = document.getElementById('svgPane'); if (sp) sp.classList.remove('live-drawing');
            setLiveBar('Fehler: ' + err.message, 100, lastToks, lastTps, lastElap, 0, 0, err.message, true);
          } else {
            if (progBox) progBox.classList.add('error');
            setProg('Fehler: ' + err.message, 100, lastToks, lastTps, lastElap, err.message, 0, 0);
          }
          showToast('GEX45-Fehler: ' + err.message);
          refreshPublicQuota();
        } finally {
          activeLiveJobId = null;
          const cb = document.getElementById('btnCancelLive');
          if (cb) { cb.style.display = 'none'; cb.disabled = false; cb.innerHTML = phIcon('stop', 12) + '<span>Abbrechen</span>'; }
          _gpuRunBusy = false;
          gexBtn.disabled = false; gexBtn.innerHTML = origHtml;
          if (traceBtn) traceBtn.disabled = false;
          if (progBox && !progBox.classList.contains('error')) progBox.classList.remove('active');
        }
      });
    }
  } else {
    if (progBox) progBox.style.display = 'none';
  }
}

function buildOrigPaneHtml(origSrc, subtitleText) {
  const titleTip = subtitleText ? ('ORIGINAL · ' + subtitleText) : 'ORIGINAL';
  return `
    <div class="pane orig-pane" id="origPane">
      <div class="phead">
        <span class="phead-title orig-title" title="${escHtml(titleTip)}"><span class="phead-dot orig-dot"></span><span>ORIGINAL</span></span>
        <div class="phead-controls">
          <button type="button" class="zbtn zsync ${syncPanes ? 'active' : ''}" id="btnSyncPanes" aria-pressed="${syncPanes ? 'true' : 'false'}" title="Zoom, Verschieben &amp; Optik-Check synchron mit dem SVG koppeln">${phIcon('link', 12)}<span>Sync</span></button>
          <button type="button" class="zbtn zhand ${handMode ? 'active' : ''}" id="btnOrigHand" aria-pressed="${handMode ? 'true' : 'false'}" aria-label="Hand-Werkzeug" title="Hand-Werkzeug zum Verschieben (H oder Leertaste halten)">${phIcon('hand', 14)}</button>
          <button type="button" class="zbtn" id="btnOrigZoomOut" title="Original verkleinern (−)" aria-label="Original verkleinern">${phIcon('minus', 12)}</button>
          <button type="button" class="zbtn zpct" id="btnOrigZoomReset" title="Klick: Einpassen · Pinch / Strg+Rad bis 1200%">${Math.round(origZoom * 100)}%</button>
          <button type="button" class="zbtn" id="btnOrigZoomIn" title="Original vergrößern (+)" aria-label="Original vergrößern">${phIcon('plus', 12)}</button>
          <button type="button" class="zbtn zfit" id="btnOrigZoomFit" title="Original einpassen (0)">Fit</button>
          <button type="button" class="zbtn zfs ${origFullscreen ? 'active' : ''}" id="btnOrigFs" aria-pressed="${origFullscreen ? 'true' : 'false'}" title="Originalbild im Vollbild prüfen">${origFullscreen ? (phIcon('compress', 13) + '<span>Verlassen</span>') : (phIcon('expand', 13) + '<span>Vollbild</span>')}</button>
        </div>
      </div>
      <div class="stage-shell ${showRulers ? '' : 'no-rulers'}" id="origStageShell">
        <div class="ruler-corner orig-rc" id="origRulerCorner" title="Original-Lineale im selben Koordinatensystem wie das SVG">${phIcon('crosshair', 11)}</div>
        <canvas class="ruler-x orig-ruler" id="origRulerX"></canvas>
        <canvas class="ruler-y orig-ruler" id="origRulerY"></canvas>
        <div class="stage" id="origStage">
          <div class="stage-inner fit" id="origMount">
            <div class="orig-canvas-wrap" id="origCanvasWrap">
              <img id="origImgEl" src="${origSrc}" alt="Original" draggable="false">
              <svg class="orig-overlay-svg" id="origOverlaySvg" data-studio-ui="1" aria-hidden="true"></svg>
            </div>
          </div>
        </div>
        <div class="ar-scan-ov" aria-hidden="true">
          <div class="ar-scan-tint"></div>
          <div class="ar-scan-beam"></div>
          <span class="ar-c nw"></span><span class="ar-c ne"></span><span class="ar-c sw"></span><span class="ar-c se"></span>
          <div class="ar-scan-hud">${phIcon('crosshair', 12, 'ph-duotone')}<span>Referenz-Scan</span></div>
        </div>
      </div>
    </div>`;
}

function wireOrigPane() {
  const ostg = document.getElementById('origStage');
  const img = document.getElementById('origImgEl');
  document.getElementById('btnSyncPanes')?.addEventListener('click', () => setSyncPanes(!syncPanes, true));
  document.getElementById('btnOrigHand')?.addEventListener('click', () => {
    setHandMode(!handMode);
    showToast(handMode ? 'Hand-Werkzeug aktiv — auf dem Canvas ziehen zum Verschieben (H / Esc)' : 'Auswahl-Werkzeug aktiv');
  });
  document.getElementById('btnOrigZoomIn')?.addEventListener('click', () => zoomOrigAroundCenter(1.25));
  document.getElementById('btnOrigZoomOut')?.addEventListener('click', () => zoomOrigAroundCenter(1 / 1.25));
  document.getElementById('btnOrigZoomReset')?.addEventListener('click', () => fitOrigZoom());
  document.getElementById('btnOrigZoomFit')?.addEventListener('click', () => fitOrigZoom());
  document.getElementById('btnOrigFs')?.addEventListener('click', () => toggleOrigFullscreen());

  if (img) {
    const onImgReady = () => {
      origBaseFitW = 0;
      applyOrigZoom();
      requestAnimationFrame(() => { drawOrigRulers(); renderOrigOverlay(); });
    };
    img.addEventListener('load', onImgReady);
    if (img.complete && img.naturalWidth > 0) onImgReady();
  }

  if (ostg) {
    ostg.addEventListener('scroll', () => {
      drawOrigRulers();
      if (syncPanes && !_syncingScroll) syncScrollOrigToSvg();
    }, { passive: true });
    ostg.addEventListener('pointermove', e => {
      if (!img || !masterSvg) return;
      const ir = img.getBoundingClientRect();
      if (ir.width < 10 || ir.height < 10) return;
      const vb = getViewBoxObj(masterSvg);
      cursorSvgPt = {
        x: vb.x + ((e.clientX - ir.left) / ir.width) * vb.w,
        y: vb.y + ((e.clientY - ir.top) / ir.height) * vb.h,
      };
      drawRulers();
    }, { passive: true });
    ostg.addEventListener('pointerleave', () => { cursorSvgPt = null; drawRulers(); });

    ostg.addEventListener('wheel', e => {
      if (e.ctrlKey || e.metaKey || e.altKey) {
        e.preventDefault();
        const delta = clamp(e.deltaY, -90, 90);
        const factor = Math.exp(-delta * 0.011);
        setOrigZoomAt(origZoom * factor, e.clientX, e.clientY);
      }
    }, { passive: false });

    // Natural drag-to-pan on Original when zoomed in OR Hand/Space/Middle-click active
    ostg.addEventListener('pointerdown', e => {
      if (e.button === 1 || (e.button === 0 && (spaceDown || handMode || origZoom > 1.01))) {
        if (panOp) return;
        e.preventDefault();
        panOp = { stg: ostg, sx: e.clientX, sy: e.clientY, sl: ostg.scrollLeft, st: ostg.scrollTop };
        ostg.classList.add('panning');
        window.addEventListener('pointermove', onWindowPanMove);
        window.addEventListener('pointerup', onWindowPanUp);
      }
    });

    // 2-Finger Touch Pinch + Pan on Original (Tablet PWA)
    let oPinch = null;
    ostg.addEventListener('touchstart', e => {
      if (e.touches.length === 2) {
        e.preventDefault();
        const [a, b] = [e.touches[0], e.touches[1]];
        oPinch = {
          dist: Math.hypot(b.clientX - a.clientX, b.clientY - a.clientY),
          zoom0: origZoom,
          cx: (a.clientX + b.clientX) / 2,
          cy: (a.clientY + b.clientY) / 2,
        };
      }
    }, { passive: false });
    ostg.addEventListener('touchmove', e => {
      if (e.touches.length === 2 && oPinch) {
        e.preventDefault();
        const [a, b] = [e.touches[0], e.touches[1]];
        const d = Math.hypot(b.clientX - a.clientX, b.clientY - a.clientY);
        const cx = (a.clientX + b.clientX) / 2;
        const cy = (a.clientY + b.clientY) / 2;
        if (oPinch.dist > 10) setOrigZoomAt(oPinch.zoom0 * (d / oPinch.dist), cx, cy);
        ostg.scrollLeft -= (cx - oPinch.cx);
        ostg.scrollTop -= (cy - oPinch.cy);
        if (syncPanes) syncScrollOrigToSvg();
        oPinch.cx = cx; oPinch.cy = cy;
      }
    }, { passive: false });
    ostg.addEventListener('touchend', e => { if (e.touches.length < 2) oPinch = null; });

    let oGestZoom = 1;
    ostg.addEventListener('gesturestart', e => { e.preventDefault(); oGestZoom = origZoom; });
    ostg.addEventListener('gesturechange', e => { e.preventDefault(); setOrigZoomAt(oGestZoom * (e.scale || 1), e.clientX, e.clientY); });
    ostg.addEventListener('gestureend', e => { e.preventDefault(); });
    ostg.classList.toggle('pan-ready', handMode || spaceDown || origZoom > 1.01);
  }
}

function buildSvgPaneHtml(titleText) {
  const crudHtml = `
    <div class="crud-strip" role="group" aria-label="Form hinzufügen">
      <button type="button" class="cbtn" data-add="rect" title="Rechteck hinzufügen" aria-label="Rechteck hinzufügen">${phIcon('rect', 13)}</button>
      <button type="button" class="cbtn" data-add="circle" title="Kreis / Stuhl hinzufügen" aria-label="Kreis hinzufügen">${phIcon('circle', 13)}</button>
      <button type="button" class="cbtn" data-add="line" title="Linie hinzufügen" aria-label="Linie hinzufügen">${phIcon('line', 13)}</button>
      <button type="button" class="cbtn" data-add="arrow" title="Pfeil hinzufügen" aria-label="Pfeil hinzufügen">${phIcon('arrow', 13)}</button>
      <button type="button" class="cbtn" data-add="text" title="Textfeld hinzufügen" aria-label="Textfeld hinzufügen">${phIcon('textT', 13)}</button>
    </div>`;
  const zoomHtml = `
    <div class="phead-controls">
      <button type="button" class="zbtn fs-only" id="btnFsUndo" title="Rückgängig (⌘Z)" aria-label="Rückgängig" disabled>${phIcon('undo', 13)}</button>
      <button type="button" class="zbtn fs-only" id="btnFsRedo" title="Wiederholen (⇧⌘Z)" aria-label="Wiederholen" disabled>${phIcon('redo', 13)}</button>
      <button type="button" class="zbtn zhand ${handMode ? 'active' : ''}" id="btnHandTool" aria-pressed="${handMode ? 'true' : 'false'}" aria-label="Hand-Werkzeug" title="Hand-Werkzeug zum Verschieben (H oder Leertaste halten)">${phIcon('hand', 14)}</button>
      <button type="button" class="zbtn" id="btnZoomOut" title="Verkleinern (−)" aria-label="Verkleinern">${phIcon('minus', 12)}</button>
      <button type="button" class="zbtn zpct" id="btnZoomReset" title="Klick: Einpassen · Pinch / Strg+Rad bis 1200%">${Math.round(zoom*100)}%</button>
      <button type="button" class="zbtn" id="btnZoomIn" title="Vergrößern (+)" aria-label="Vergrößern">${phIcon('plus', 12)}</button>
      <button type="button" class="zbtn zfit" id="btnZoomFit" title="Ganze Zeichnung einpassen (0)">Fit</button>
      <button type="button" class="zbtn fs-only zfs-panel ${sidebarOpen ? 'active' : ''}" id="btnFsPanel" aria-pressed="${sidebarOpen ? 'true' : 'false'}" title="Inspektor &amp; Optik-Check im Vollbild ein-/ausblenden">${phIcon('sidebar', 13)}<span>Panel</span></button>
      <button type="button" class="zbtn zfs ${canvasFullscreen ? 'active' : ''}" id="btnCanvasFs" aria-pressed="${canvasFullscreen ? 'true' : 'false'}" title="SVG-Canvas im Vollbild bearbeiten (F)">${canvasFullscreen ? (phIcon('compress', 13) + '<span>Verlassen</span>') : (phIcon('expand', 13) + '<span>Vollbild</span>')}</button>
    </div>`;
  return `
    <div class="pane svg-pane ${liveDrawingActive ? 'live-drawing' : ''}" id="svgPane">
      <div class="phead"><span id="svgPaneTitle" class="phead-title" title="${escHtml(titleText)}">${liveDrawingActive ? '<span class="live-pulse-dot"></span>' : '<span class="phead-dot"></span>'}<span>${escHtml(titleText)}</span></span>${crudHtml}${zoomHtml}</div>
      <div class="stage-shell ${showRulers ? '' : 'no-rulers'}" id="stageShell">
        <div class="ruler-corner" id="rulerCorner" title="Klick: Mittel-Hilfslinien anlegen / alle leeren">${phIcon('crosshair', 11)}</div>
        <canvas class="ruler-x" id="rulerX" title="Nach unten ziehen für horizontale Hilfslinie"></canvas>
        <canvas class="ruler-y" id="rulerY" title="Nach rechts ziehen für vertikale Hilfslinie"></canvas>
        <div class="stage" id="svgStage"><div class="stage-inner fit" id="svgMount"></div></div>
        <div class="ar-scan-ov" aria-hidden="true">
          <div class="ar-scan-tint"></div>
          <div class="ar-scan-beam"></div>
          <span class="ar-c nw"></span><span class="ar-c ne"></span><span class="ar-c sw"></span><span class="ar-c se"></span>
          <div class="ar-scan-hud">${phIcon('spinner', 12, 'ph-spin')}<span>Vision-Scan · Original ↔ SVG</span></div>
        </div>
      </div>
    </div>`;
}

function wireCrudButtons() {
  document.querySelectorAll('[data-add]').forEach(b => b.addEventListener('click', () => addNewShape(b.dataset.add)));
}

// --- Keyboard Shortcuts ---
window.addEventListener('keydown', e => {
  const inField = ['INPUT','TEXTAREA','SELECT'].includes(document.activeElement?.tagName || '');
  if (e.code === 'Space' && !inField && !spaceDown) {
    spaceDown = true;
    const stg = document.getElementById('svgStage');
    const ostg = document.getElementById('origStage');
    if (stg) stg.classList.add('pan-ready');
    if (ostg) ostg.classList.add('pan-ready');
    e.preventDefault();
    return;
  }
  if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'z') { if (inField) return; e.preventDefault(); if (e.shiftKey) doRedo(); else doUndo(); return; }
  if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'd') { if (inField || !selectedEls.length) return; e.preventDefault(); duplicateSelected(); return; }
  if (inField) return;
  if (e.key === 'Escape') {
    const ov = document.getElementById('cropOverlay');
    if (ov && ov.classList.contains('open')) { closeCropModal(); return; }
    if (handMode) { setHandMode(false); showToast('Auswahl-Werkzeug aktiv'); return; }
    if (origFullscreen) { toggleOrigFullscreen(false); return; }
    if (canvasFullscreen) { toggleCanvasFullscreen(false); return; }
    if (selectedEls.length) { selectElement(null); return; }
  }
  if (!e.metaKey && !e.ctrlKey && !e.altKey) {
    const k = e.key.toLowerCase();
    if (k === 'f') { e.preventDefault(); toggleCanvasFullscreen(); return; }
    if (k === 'h') { e.preventDefault(); setHandMode(!handMode); showToast(handMode ? 'Hand-Werkzeug aktiv' : 'Auswahl-Werkzeug aktiv'); return; }
    if (e.key === '+' || e.key === '=') { e.preventDefault(); zoomAroundViewportCenter(1.25); return; }
    if (e.key === '-') { e.preventDefault(); zoomAroundViewportCenter(1 / 1.25); return; }
    if (e.key === '0') { e.preventDefault(); fitCanvasZoom(); return; }
  }
  if ((e.metaKey || e.ctrlKey) && e.key === '0') { e.preventDefault(); fitCanvasZoom(); return; }
  if ((e.key === 'Delete' || e.key === 'Backspace') && selectedEls.length) { e.preventDefault(); deleteSelected(); return; }
  if (['ArrowUp','ArrowDown','ArrowLeft','ArrowRight'].includes(e.key) && selectedEls.length) {
    e.preventDefault();
    const step = e.shiftKey ? 10 : 2;
    const dx = e.key === 'ArrowLeft' ? -step : (e.key === 'ArrowRight' ? step : 0);
    const dy = e.key === 'ArrowUp' ? -step : (e.key === 'ArrowDown' ? step : 0);
    selectedEls.forEach(el => nudgeElRoot(el, dx, dy));
    renderGizmo();
    if (selectedEls.length === 1) syncInspectorNumerics(ensureElState(selectedEls[0]));
    pushHistory();
  }
});

window.addEventListener('keyup', e => {
  if (e.code === 'Space') {
    spaceDown = false;
    const stg = document.getElementById('svgStage');
    const ostg = document.getElementById('origStage');
    if (stg && !handMode) stg.classList.remove('pan-ready');
    if (ostg && !handMode && origZoom <= 1.01) ostg.classList.remove('pan-ready');
  }
});

window.addEventListener('resize', () => requestAnimationFrame(() => {
  if (Math.abs(origZoom - 1) < 0.02) { origBaseFitW = 0; applyOrigZoom(); }
  renderGizmo(); drawRulers();
}));

function wireSharedToolbar() {
  document.querySelectorAll('[data-mode]').forEach(b => b.addEventListener('click', () => {
    mode = b.dataset.mode; zoom = 1; baseFitW = 0;
    document.querySelectorAll('[data-mode]').forEach(x => x.classList.toggle('active', x === b));
    renderView();
  }));
  document.querySelectorAll('.stab').forEach(b => b.addEventListener('click', () => setSidebarTab(b.dataset.stab)));
  document.getElementById('btnUndo').addEventListener('click', doUndo);
  document.getElementById('btnRedo').addEventListener('click', doRedo);
  document.getElementById('btnCancelLive')?.addEventListener('click', async () => {
    if (!activeLiveJobId) return;
    const cb = document.getElementById('btnCancelLive');
    if (cb) { cb.disabled = true; cb.textContent = 'Stoppt …'; }
    try {
      await fetch(activeLiveApiBase + '/convert/cancel/' + encodeURIComponent(activeLiveJobId), { method: 'POST' });
      showToast('Lauf wird abgebrochen …');
    } catch {}
  });
  document.getElementById('btnToggleSidebar')?.addEventListener('click', () => setSidebarOpen(!sidebarOpen, true));
  document.getElementById('btnCloseSidebar')?.addEventListener('click', () => setSidebarOpen(false, true));
  document.getElementById('btnRulers').addEventListener('click', () => {
    showRulers = !showRulers;
    const b = document.getElementById('btnRulers');
    b.classList.toggle('active', showRulers);
    b.setAttribute('aria-pressed', showRulers ? 'true' : 'false');
    const sh = document.getElementById('stageShell');
    const osh = document.getElementById('origStageShell');
    if (sh) sh.classList.toggle('no-rulers', !showRulers);
    if (osh) osh.classList.toggle('no-rulers', !showRulers);
    requestAnimationFrame(() => { renderGizmo(); drawRulers(); });
  });
  document.getElementById('btnSnap').addEventListener('click', () => {
    snapEnabled = !snapEnabled;
    const b = document.getElementById('btnSnap');
    b.classList.toggle('active', snapEnabled);
    b.setAttribute('aria-pressed', snapEnabled ? 'true' : 'false');
  });
  document.getElementById('btnWire').addEventListener('click', () => {
    wire = !wire; const b = document.getElementById('btnWire');
    b.classList.toggle('active', wire);
    b.setAttribute('aria-pressed', wire ? 'true' : 'false');
    document.getElementById('canvasArea').classList.toggle('wireframe', wire);
  });
  document.getElementById('rngBuild').addEventListener('input', e => { buildPct = Number(e.target.value); applyBuild(); });
  document.getElementById('btnPlay').addEventListener('click', () => {
    const b = document.getElementById('btnPlay');
    if (playTimer) { clearInterval(playTimer); playTimer = null; b.innerHTML = phIcon('play', 13) + '<span>Aufbau</span>'; b.classList.remove('active'); return; }
    buildPct = 0; document.getElementById('rngBuild').value = '0'; applyBuild(); b.innerHTML = phIcon('stop', 13) + '<span>Stopp</span>'; b.classList.add('active');
    playTimer = setInterval(() => {
      buildPct = Math.min(100, buildPct + 2); document.getElementById('rngBuild').value = String(buildPct); applyBuild();
      if (buildPct >= 100) { clearInterval(playTimer); playTimer = null; b.innerHTML = phIcon('play', 13) + '<span>Aufbau</span>'; b.classList.remove('active'); }
    }, 55);
  });
  document.getElementById('layerSearch').addEventListener('input', renderLayerList);
  document.getElementById('layerSearch').addEventListener('keydown', e => { if (e.key==='Escape'){ document.getElementById('layerSearch').value=''; renderLayerList(); } });
  document.getElementById('layerClear').addEventListener('click', () => { document.getElementById('layerSearch').value=''; renderLayerList(); });
  document.getElementById('txtSearch').addEventListener('input', renderTextList);
  document.getElementById('txtSearch').addEventListener('keydown', e => { if (e.key==='Escape'){ document.getElementById('txtSearch').value=''; renderTextList(); } });
  document.getElementById('txtClear').addEventListener('click', () => { document.getElementById('txtSearch').value=''; renderTextList(); });
  document.getElementById('btnCopy').addEventListener('click', async () => {
    const b = document.getElementById('btnCopy');
    try { await navigator.clipboard.writeText(getSvgStr()); b.innerHTML = phIcon('check', 13) + '<span>Kopiert</span>'; showToast('Editiertes SVG in Zwischenablage'); }
    catch { b.innerHTML = phIcon('copy', 13) + '<span>Code-Tab</span>'; }
    setTimeout(() => { b.innerHTML = phIcon('copy', 13) + '<span>Kopieren</span>'; }, 1500);
  });
  wireAiPanelEvents();
  wireVisualCheckEvents();
}

// --- Local AI Data Extraction & Document Chat (GEX45 Ollama qwen3.5:4b) ---
function hasLiveAiBackend() {
  return Boolean(window.__GEX45_DIRECT__ || window.__LAB_PUBLIC_API__);
}

function getAiEndpointUrl() {
  if (window.__GEX45_DIRECT__) return '/analyze-svg';
  if (window.__LAB_PUBLIC_API__) return window.__LAB_PUBLIC_API__.replace(/\/$/, '') + '/analyze-svg';
  return '';
}

function escHtml(s) {
  return String(s == null ? '' : s)
    .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function renderAiMarkdown(raw) {
  const txt = String(raw == null ? '' : raw);
  const blocks = [];
  const withPlaceholders = txt.replace(/```[a-zA-Z0-9_-]*\n?([\s\S]*?)```/g, (_, code) => {
    const idx = blocks.length;
    blocks.push(`<pre class="ai-code">${escHtml(code.trim())}</pre>`);
    return `@@CODEBLOCK_${idx}@@`;
  });
  const lines = withPlaceholders.split('\n').map(ln => {
    const t = ln.trim();
    if (/^@@CODEBLOCK_\d+@@$/.test(t)) return t;
    let safe = escHtml(ln);
    safe = safe.replace(/`([^`]+)`/g, '<code class="ai-inline-code">$1</code>');
    safe = safe.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
    if (/^#{1,4}\s+/.test(safe)) {
      return `<div class="ai-md-h">${safe.replace(/^#{1,4}\s+/, '')}</div>`;
    }
    if (/^[-*]\s+/.test(safe)) {
      return `<div style="padding-left:10px;text-indent:-8px;margin:2px 0">• ${safe.replace(/^[-*]\s+/, '')}</div>`;
    }
    return safe === '' ? '<div style="height:5px"></div>' : `<div>${safe}</div>`;
  });
  let out = lines.join('');
  blocks.forEach((b, i) => { out = out.replace(`@@CODEBLOCK_${i}@@`, b); });
  return out;
}

function buildAiExtractHtml(payload) {
  if (!payload || !payload.data) return '';
  const d = payload.data;
  const typ = escHtml(d.dokumenttyp || 'Dokument');
  const metaParts = [];
  if (payload.wall_s) metaParts.push(String(payload.wall_s).replace('.', ',') + ' s');
  if (payload.tok_per_s) metaParts.push(String(payload.tok_per_s).replace('.', ',') + ' tok/s');
  const metaStr = metaParts.join(' · ') || 'Lokal ausgelesen';
  const felder = Array.isArray(d.felder) ? d.felder : [];
  const pos = Array.isArray(d.positionen) ? d.positionen : [];
  const bcs = Array.isArray(d.barcodes) ? d.barcodes : [];
  const hints = Array.isArray(d.hinweise) ? d.hinweise : [];

  let html = `<div class="ai-msg assistant">`;
  html += `<div class="ai-extract-hdr"><span class="ai-doc-badge">${typ}</span><span class="ai-meta">${escHtml(metaStr)}</span></div>`;
  if (d.kurzfazit) html += `<div style="margin-bottom:8px;color:#E2E8F0">${escHtml(d.kurzfazit)}</div>`;

  if (felder.length) {
    html += `<div class="ai-kv">`;
    felder.forEach(f => {
      html += `<span class="k">${escHtml(f.label || '')}</span><span class="v">${escHtml(f.wert || '')}</span>`;
    });
    html += `</div>`;
  }
  if (pos.length) {
    html += `<table class="ai-pos-tbl"><thead><tr><th>#</th><th>Position / Element</th><th>Wert</th></tr></thead><tbody>`;
    pos.forEach((p, idx) => {
      html += `<tr><td>${escHtml(p.pos || (idx + 1))}</td><td>${escHtml(p.bezeichnung || '')}</td><td style="font-family:var(--mono);font-size:10.5px">${escHtml(p.wert || '')}</td></tr>`;
    });
    html += `</tbody></table>`;
  }
  if (bcs.length) {
    bcs.forEach(b => {
      html += `<div class="ai-bc-pill"><strong class="inline-ic-row">${phIcon('barcode', 13, 'ph-duotone')}${escHtml(b.format || '2D-Code')}:</strong> ${escHtml(b.inhalt || '')}${b.abgleich ? '<br><span class="inline-ic-row" style="color:#A7F3D0">' + phIcon('check', 12) + escHtml(b.abgleich) + '</span>' : ''}</div>`;
    });
  }
  if (hints.length) {
    html += `<ul class="ai-hints">${hints.map(h => `<li>${escHtml(h)}</li>`).join('')}</ul>`;
  }
  html += `</div>`;
  return html;
}

function renderAiChatLog() {
  const log = document.getElementById('aiChatLog');
  if (!log) return;
  let html = '';
  if (aiLastExtracted && aiLastExtracted.data) {
    html += buildAiExtractHtml(aiLastExtracted);
  } else {
    html += `<div class="ai-msg sys">Klicke oben auf <strong>Aus SVG auslesen</strong>, um strukturierte Felder, Tabellenzeilen &amp; 2D-Barcodes direkt mit unserem lokalen GEX45-Modell (<code>qwen3.5:4b</code>) aus dem Vektor-DOM auszulesen — 100 % lokal, 0 Bytes Cloud.</div>`;
  }
  aiChatHistory.forEach(m => {
    const cls = m.role === 'user' ? 'user' : (m.role === 'sys' ? 'sys' : 'assistant');
    const body = m.role === 'assistant' ? renderAiMarkdown(m.content || '') : escHtml(m.content || '').replace(/\n/g, '<br>');
    const foot = m.meta ? `<div class="ai-meta">${escHtml(m.meta)}</div>` : '';
    html += `<div class="ai-msg ${cls}">${body}${foot}</div>`;
  });
  if (aiBusy) {
    html += `<div class="ai-msg sys"><span class="gpu-spin" style="display:inline-block;vertical-align:-2px;margin-right:6px"></span>GEX45 <code>qwen3.5:4b</code> analysiert das SVG lokal …</div>`;
  }
  log.innerHTML = html;
  log.scrollTop = log.scrollHeight;
  const copyBtn = document.getElementById('btnAiCopyJson');
  if (copyBtn) copyBtn.disabled = !(aiLastExtracted && aiLastExtracted.data);
  const metaEl = document.getElementById('aiModelMeta');
  if (metaEl) {
    metaEl.textContent = (aiLastExtracted && aiLastExtracted.tok_per_s)
      ? `${String(aiLastExtracted.tok_per_s).replace('.', ',')} tok/s · 0 Bytes Cloud`
      : (hasLiveAiBackend() ? 'Live auf GEX45 · 0 Bytes Cloud' : 'Vorab auf GEX45 extrahiert');
  }
}

function resetAiPanelForCase(caseObj) {
  aiChatHistory = [];
  aiBusy = false;
  aiLastExtracted = (caseObj && caseObj.ai_extract && caseObj.ai_extract.data) ? caseObj.ai_extract : null;
  renderAiChatLog();
}

function setAiBusyState(busy, label) {
  aiBusy = busy;
  const extBtn = document.getElementById('btnAiExtract');
  const sendBtn = document.getElementById('btnAiSend');
  if (extBtn) {
    extBtn.disabled = busy;
    extBtn.setAttribute('aria-busy', busy ? 'true' : 'false');
    extBtn.innerHTML = (busy && label === 'extract')
      ? (phIcon('spinner', 14, 'ph-spin') + '<span>Liest SVG aus …</span>')
      : (phIcon('lightning', 14, 'ph-duotone') + '<span>Aus SVG auslesen</span>');
  }
  if (sendBtn) {
    sendBtn.disabled = busy;
    sendBtn.setAttribute('aria-busy', busy ? 'true' : 'false');
    sendBtn.textContent = busy && label === 'chat' ? 'Denkt …' : 'Senden';
  }
  renderAiChatLog();
}

async function runAiExtract(notifyToast = true) {
  if (aiBusy || !masterSvg) return;
  const url = getAiEndpointUrl();
  if (!url) {
    if (aiLastExtracted && aiLastExtracted.data) {
      renderAiChatLog();
      if (notifyToast) showToast('Vorab-Extrakt geladen · Live-Neuextraktion im cdbLAB verfügbar');
    } else {
      aiChatHistory.push({ role: 'sys', content: 'Für Live-KI-Extraktion aus eigenen Uploads öffne das öffentliche Studio unter cdblab.de/raum/oeffentlich/unlimited-svg.' });
      renderAiChatLog();
    }
    return;
  }
  setAiBusyState(true, 'extract');
  try {
    const fn = (typeof CASES !== 'undefined' && CASES[curIdx]) ? (CASES[curIdx].filename || CASES[curIdx].id + '.svg') : (typeof DL_NAME !== 'undefined' ? DL_NAME : 'zeichnung.svg');
    const resp = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ action: 'extract', filename: fn, svg: getSvgStr() }),
    });
    const data = await resp.json();
    if (!resp.ok || !data.ok) throw new Error(data.error || ('HTTP ' + resp.status));
    aiLastExtracted = data;
    if (typeof CASES !== 'undefined' && CASES[curIdx]) CASES[curIdx].ai_extract = data;
    if (notifyToast) showToast(`Datensatz lokal ausgelesen (${String(data.wall_s || '').replace('.', ',')} s) ✓`);
  } catch (err) {
    aiChatHistory.push({ role: 'sys', content: 'Fehler bei lokaler KI-Extraktion: ' + (err.message || err) });
    showToast('KI-Extraktion fehlgeschlagen');
  } finally {
    setAiBusyState(false, 'extract');
  }
}

async function sendAiChat(promptText) {
  const txt = String(promptText || '').trim();
  if (!txt || aiBusy || !masterSvg) return;
  const inp = document.getElementById('aiChatInput');
  if (inp) inp.value = '';
  aiChatHistory.push({ role: 'user', content: txt });

  const url = getAiEndpointUrl();
  if (!url) {
    aiChatHistory.push({
      role: 'sys',
      content: 'Auf der statischen GitHub-Pages-Vorschau ist kein GPU-Backend angebunden. Der strukturierte Datensatz oben wurde bereits auf GEX45 vorab ausgelesen — für freien Live-Chat mit qwen3.5:4b öffne cdblab.de/raum/oeffentlich/unlimited-svg.',
    });
    renderAiChatLog();
    return;
  }
  setAiBusyState(true, 'chat');
  try {
    const fn = (typeof CASES !== 'undefined' && CASES[curIdx]) ? (CASES[curIdx].filename || CASES[curIdx].id + '.svg') : (typeof DL_NAME !== 'undefined' ? DL_NAME : 'zeichnung.svg');
    const msgs = aiChatHistory
      .filter(m => m.role === 'user' || m.role === 'assistant')
      .slice(-8)
      .map(m => ({ role: m.role, content: m.content }));
    const resp = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ action: 'chat', filename: fn, svg: getSvgStr(), messages: msgs }),
    });
    const data = await resp.json();
    if (!resp.ok || !data.ok) throw new Error(data.error || ('HTTP ' + resp.status));
    const meta = `${data.model || 'qwen3.5:4b'} · ${String(data.wall_s || '').replace('.', ',')} s · ${String(data.tok_per_s || '').replace('.', ',')} tok/s`;
    aiChatHistory.push({ role: 'assistant', content: data.reply || '(keine Antwort)', meta });
  } catch (err) {
    aiChatHistory.push({ role: 'sys', content: 'Chat-Fehler: ' + (err.message || err) });
  } finally {
    setAiBusyState(false, 'chat');
  }
}

function wireAiPanelEvents() {
  document.getElementById('btnAiExtract')?.addEventListener('click', () => runAiExtract(true));
  document.getElementById('btnAiCopyJson')?.addEventListener('click', async () => {
    if (!aiLastExtracted || !aiLastExtracted.data) return;
    const b = document.getElementById('btnAiCopyJson');
    try {
      await navigator.clipboard.writeText(JSON.stringify(aiLastExtracted.data, null, 2));
      if (b) b.innerHTML = phIcon('check', 13) + '<span>Kopiert</span>';
      showToast('JSON-Datensatz in Zwischenablage');
      setTimeout(() => { if (b) b.innerHTML = phIcon('braces', 13) + '<span>JSON</span>'; }, 1500);
    } catch { showToast('Kopieren fehlgeschlagen'); }
  });
  document.getElementById('btnAiSend')?.addEventListener('click', () => {
    const inp = document.getElementById('aiChatInput');
    if (inp) sendAiChat(inp.value);
  });
  document.getElementById('aiChatInput')?.addEventListener('keydown', e => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendAiChat(e.target.value);
    }
  });
  document.querySelectorAll('.ai-chip').forEach(ch => {
    ch.addEventListener('click', () => sendAiChat(ch.dataset.aiPrompt || ch.textContent));
  });
}

// --- Visual QA / Optik-Check (Sub-Pixel Alignment + Local Vision Model + Per-Proposal Confirmation) ---
let visualCheckState = null;
let visualCheckBusy = false;
let visualDiffVisible = false;
let visualHoverProposalId = null;
let visualSelectedProposalId = null;

function getVisualCheckEndpointUrl() {
  if (window.__GEX45_DIRECT__) return '/visual-check';
  if (window.__LAB_PUBLIC_API__) return window.__LAB_PUBLIC_API__.replace(/\/$/, '') + '/visual-check';
  return '';
}

function getCurrentOrigImageUri() {
  if (typeof CASES !== 'undefined' && CASES[curIdx] && CASES[curIdx].orig) return CASES[curIdx].orig;
  if (typeof ORIG_URI !== 'undefined' && ORIG_URI) return ORIG_URI;
  return '';
}

function resetVisualCheckState() {
  visualCheckState = null;
  visualCheckBusy = false;
  visualDiffVisible = false;
  visualHoverProposalId = null;
  visualSelectedProposalId = null;
  document.body.classList.remove('vc-scanning');
  const diffBtn = document.getElementById('btnVisualDiff');
  if (diffBtn) {
    diffBtn.disabled = true;
    diffBtn.classList.remove('active');
    diffBtn.setAttribute('aria-pressed', 'false');
  }
  const cntBadge = document.getElementById('vcTabCnt');
  if (cntBadge) cntBadge.textContent = '';
  renderVisualPanel();
}

function setVisualBusy(busy) {
  visualCheckBusy = Boolean(busy);
  document.body.classList.toggle('vc-scanning', visualCheckBusy);
  const runBtn = document.getElementById('btnVisualRun');
  if (runBtn) {
    runBtn.disabled = visualCheckBusy;
    runBtn.innerHTML = visualCheckBusy
      ? (phIcon('spinner', 14, 'ph-spin') + '<span>Prüft Bild &amp; SVG …</span>')
      : (phIcon('crosshair', 14, 'ph-duotone') + '<span>Jetzt abgleichen</span>');
    runBtn.setAttribute('aria-busy', visualCheckBusy ? 'true' : 'false');
  }
}

function setSvgTextContentClean(el, oldTxt, newTxt) {
  if (!el) return;
  const tspans = [...el.querySelectorAll('tspan')];
  if (tspans.length === 1) {
    tspans[0].textContent = newTxt;
  } else if (tspans.length > 1) {
    let replaced = false;
    for (const ts of tspans) {
      if (ts.textContent && oldTxt && ts.textContent.includes(oldTxt)) {
        ts.textContent = ts.textContent.replace(oldTxt, newTxt);
        replaced = true;
        break;
      }
    }
    if (!replaced) el.textContent = newTxt;
  } else {
    el.textContent = newTxt;
  }
}

function renderVisualOverlaysInUiLayer(vb, s) {
  if (!uiLayer || !masterSvg) return;
  if (visualDiffVisible && visualCheckState && visualCheckState.diff_overlay_data_url) {
    const img = document.createElementNS(SVG_NS, 'image');
    img.setAttribute('href', visualCheckState.diff_overlay_data_url);
    img.setAttribute('x', r2(vb.x));
    img.setAttribute('y', r2(vb.y));
    img.setAttribute('width', r2(vb.w));
    img.setAttribute('height', r2(vb.h));
    img.setAttribute('preserveAspectRatio', 'none');
    img.setAttribute('opacity', '0.88');
    img.style.pointerEvents = 'none';
    uiLayer.appendChild(img);
  }
  const activePid = visualHoverProposalId || visualSelectedProposalId;
  if (activePid && visualCheckState && Array.isArray(visualCheckState.proposals)) {
    const p = visualCheckState.proposals.find(x => x.id === activePid);
    if (p && p.status === 'pending') {
      const liveEl = masterSvg.querySelector('[data-eid="' + CSS.escape(p.eid) + '"]');
      const b = liveEl ? getElRootBox(liveEl) : (Array.isArray(p.vb_box) && p.vb_box.length === 4 ? {
        x1: p.vb_box[0], y1: p.vb_box[1], x2: p.vb_box[2], y2: p.vb_box[3],
        w: p.vb_box[2] - p.vb_box[0], h: p.vb_box[3] - p.vb_box[1],
        cx: (p.vb_box[0] + p.vb_box[2]) / 2, cy: (p.vb_box[1] + p.vb_box[3]) / 2,
      } : null);
      if (b && b.w > 0 && b.h > 0) {
        const g = document.createElementNS(SVG_NS, 'g');
        g.style.pointerEvents = 'none';
        const pad = s * 3;
        const curR = document.createElementNS(SVG_NS, 'rect');
        curR.setAttribute('x', r2(b.x1 - pad)); curR.setAttribute('y', r2(b.y1 - pad));
        curR.setAttribute('width', r2(b.w + pad * 2)); curR.setAttribute('height', r2(b.h + pad * 2));
        curR.setAttribute('fill', p.type === 'text' ? 'rgba(99,102,241,0.16)' : 'rgba(245,158,11,0.12)');
        curR.setAttribute('stroke', p.type === 'text' ? '#818CF8' : '#F59E0B');
        curR.setAttribute('stroke-width', r2(s * 2.2));
        curR.setAttribute('rx', r2(s * 3));
        g.appendChild(curR);

        if (p.type === 'move') {
          const tx1 = b.x1 + Number(p.dx || 0), ty1 = b.y1 + Number(p.dy || 0);
          const tcx = b.cx + Number(p.dx || 0), tcy = b.cy + Number(p.dy || 0);
          const tgtR = document.createElementNS(SVG_NS, 'rect');
          tgtR.setAttribute('x', r2(tx1 - pad)); tgtR.setAttribute('y', r2(ty1 - pad));
          tgtR.setAttribute('width', r2(b.w + pad * 2)); tgtR.setAttribute('height', r2(b.h + pad * 2));
          tgtR.setAttribute('fill', 'rgba(16,185,129,0.16)');
          tgtR.setAttribute('stroke', '#10B981');
          tgtR.setAttribute('stroke-width', r2(s * 2.4));
          tgtR.setAttribute('stroke-dasharray', `${r2(s * 6)} ${r2(s * 4)}`);
          tgtR.setAttribute('rx', r2(s * 3));
          g.appendChild(tgtR);
          const ln = document.createElementNS(SVG_NS, 'line');
          ln.setAttribute('x1', r2(b.cx)); ln.setAttribute('y1', r2(b.cy));
          ln.setAttribute('x2', r2(tcx)); ln.setAttribute('y2', r2(tcy));
          ln.setAttribute('stroke', '#10B981'); ln.setAttribute('stroke-width', r2(s * 2.2));
          g.appendChild(ln);
          const dot = document.createElementNS(SVG_NS, 'circle');
          dot.setAttribute('cx', r2(tcx)); dot.setAttribute('cy', r2(tcy)); dot.setAttribute('r', r2(s * 4.5));
          dot.setAttribute('fill', '#10B981'); dot.setAttribute('stroke', '#04281B'); dot.setAttribute('stroke-width', r2(s * 1.4));
          g.appendChild(dot);
        }
        uiLayer.appendChild(g);
      }
    }
  }
}

async function collectVisualCheckPayload() {
  const origUri = getCurrentOrigImageUri();
  if (!origUri) throw new Error('Kein Originalbild für den Vergleich vorhanden.');
  if (!masterSvg) throw new Error('Kein SVG geladen.');

  const origImg = await new Promise((resolve, reject) => {
    const im = new Image();
    im.onload = () => resolve(im);
    im.onerror = () => reject(new Error('Originalbild konnte nicht geladen werden.'));
    im.src = origUri;
  });

  const ow = origImg.naturalWidth || 1024;
  const oh = origImg.naturalHeight || 768;
  const sc = Math.min(1, 1024 / Math.max(ow, oh));
  const W = Math.max(64, Math.round(ow * sc));
  const H = Math.max(64, Math.round(oh * sc));

  const cOrig = document.createElement('canvas');
  cOrig.width = W; cOrig.height = H;
  const ctxO = cOrig.getContext('2d');
  ctxO.fillStyle = '#ffffff';
  ctxO.fillRect(0, 0, W, H);
  ctxO.drawImage(origImg, 0, 0, W, H);
  const origPng = cOrig.toDataURL('image/png');

  const vb = getViewBoxObj(masterSvg);
  const clone = masterSvg.cloneNode(true);
  clone.querySelectorAll('[data-studio-ui="1"]').forEach(n => n.remove());
  clone.style.width = ''; clone.style.height = ''; clone.style.maxWidth = ''; clone.style.maxHeight = '';
  clone.setAttribute('xmlns', SVG_NS);
  clone.setAttribute('width', String(W));
  clone.setAttribute('height', String(H));
  clone.setAttribute('viewBox', `${vb.x} ${vb.y} ${vb.w} ${vb.h}`);
  clone.setAttribute('preserveAspectRatio', 'none');
  const svgXml = new XMLSerializer().serializeToString(clone);
  const svgBlob = new Blob([svgXml], { type: 'image/svg+xml;charset=utf-8' });
  const svgUrl = URL.createObjectURL(svgBlob);
  let svgPng = '';
  try {
    const svgImg = await new Promise((resolve, reject) => {
      const im = new Image();
      im.onload = () => resolve(im);
      im.onerror = () => reject(new Error('SVG-Vorschau konnte nicht gerastert werden.'));
      im.src = svgUrl;
    });
    const cSvg = document.createElement('canvas');
    cSvg.width = W; cSvg.height = H;
    const ctxS = cSvg.getContext('2d');
    ctxS.fillStyle = '#ffffff';
    ctxS.fillRect(0, 0, W, H);
    ctxS.drawImage(svgImg, 0, 0, W, H);
    svgPng = cSvg.toDataURL('image/png');
  } finally {
    URL.revokeObjectURL(svgUrl);
  }

  const sx = W / Math.max(1, vb.w);
  const sy = H / Math.max(1, vb.h);
  const elements = [];
  const seenEids = new Set();

  masterSvg.querySelectorAll('g[data-atomic="1"]').forEach(g => {
    const eid = g.getAttribute('data-eid');
    if (!eid || seenEids.has(eid)) return;
    const b = getElRootBox(g);
    if (!b || b.w < 4 || b.h < 4) return;
    seenEids.add(eid);
    elements.push({
      eid,
      tag: 'g',
      label: describeEl(g),
      text: '',
      vb_box: [r2(b.x1), r2(b.y1), r2(b.x2), r2(b.y2)],
      px_box: [
        r2((b.x1 - vb.x) * sx), r2((b.y1 - vb.y) * sy),
        r2((b.x2 - vb.x) * sx), r2((b.y2 - vb.y) * sy),
      ],
    });
  });

  allEditable.forEach(el => {
    if (el.getAttribute('data-editable') !== '1') return;
    if (el.closest('g[data-atomic="1"]')) return;
    const eid = el.getAttribute('data-eid');
    if (!eid || seenEids.has(eid)) return;
    const b = getElRootBox(el);
    if (!b || b.w < 2 || b.h < 2) return;
    if (b.w > vb.w * 0.9 && b.h > vb.h * 0.9) return;
    seenEids.add(eid);
    const tag = el.tagName.toLowerCase();
    elements.push({
      eid,
      tag,
      label: describeEl(el),
      text: tag === 'text' ? (el.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 100) : '',
      vb_box: [r2(b.x1), r2(b.y1), r2(b.x2), r2(b.y2)],
      px_box: [
        r2((b.x1 - vb.x) * sx), r2((b.y1 - vb.y) * sy),
        r2((b.x2 - vb.x) * sx), r2((b.y2 - vb.y) * sy),
      ],
    });
  });

  const fn = (typeof CASES !== 'undefined' && CASES[curIdx])
    ? (CASES[curIdx].filename || CASES[curIdx].id + '.svg')
    : (typeof DL_NAME !== 'undefined' ? DL_NAME : 'zeichnung.svg');

  return {
    orig_png_b64: origPng,
    svg_png_b64: svgPng,
    width: W,
    height: H,
    viewBox: [r2(vb.x), r2(vb.y), r2(vb.w), r2(vb.h)],
    fit_scale: r3(sx),
    filename: fn,
    elements,
  };
}

function applyVisualProposal(pid, silent = false) {
  if (!visualCheckState || !Array.isArray(visualCheckState.proposals) || !masterSvg) return false;
  const p = visualCheckState.proposals.find(x => x.id === pid);
  if (!p || p.status !== 'pending') return false;
  const el = masterSvg.querySelector('[data-eid="' + CSS.escape(p.eid) + '"]');
  if (!el) {
    if (!silent) showToast('Element nicht mehr im SVG vorhanden');
    p.status = 'dismissed';
    renderVisualPanel();
    return false;
  }
  if (p.type === 'move') {
    nudgeElRoot(el, Number(p.dx || 0), Number(p.dy || 0));
    p.status = 'applied';
    if (!silent) {
      visualHoverProposalId = null;
      if (visualSelectedProposalId === pid) visualSelectedProposalId = null;
      selectElement(el, { switchToInspector: false });
      pushHistory();
      showToast(`✓ Verschoben: ${p.label} (Δx ${p.dx_px >= 0 ? '+' : ''}${p.dx_px}, Δy ${p.dy_px >= 0 ? '+' : ''}${p.dy_px} px)`);
    }
  } else if (p.type === 'text') {
    setSvgTextContentClean(el, p.old_text, p.new_text);
    p.status = 'applied';
    if (!silent) {
      visualHoverProposalId = null;
      if (visualSelectedProposalId === pid) visualSelectedProposalId = null;
      selectElement(el, { switchToInspector: false });
      renderTextList();
      pushHistory();
      showToast(`✓ Text korrigiert: „${p.new_text.slice(0, 32)}“`);
    }
  }
  if (!silent) {
    renderGizmo();
    renderInspector();
    renderVisualPanel();
  }
  return true;
}

function revertVisualProposal(pid) {
  if (!visualCheckState || !Array.isArray(visualCheckState.proposals) || !masterSvg) return;
  const p = visualCheckState.proposals.find(x => x.id === pid);
  if (!p || p.status !== 'applied') return;
  const el = masterSvg.querySelector('[data-eid="' + CSS.escape(p.eid) + '"]');
  if (el) {
    if (p.type === 'move') {
      nudgeElRoot(el, -Number(p.dx || 0), -Number(p.dy || 0));
    } else if (p.type === 'text') {
      setSvgTextContentClean(el, p.new_text, p.old_text);
      renderTextList();
    }
    selectElement(el, { switchToInspector: false });
    pushHistory();
  }
  p.status = 'pending';
  renderGizmo();
  renderInspector();
  renderVisualPanel();
  showToast(`↶ Rückgängig: ${p.label}`);
}

function dismissVisualProposal(pid) {
  if (!visualCheckState || !Array.isArray(visualCheckState.proposals)) return;
  const p = visualCheckState.proposals.find(x => x.id === pid);
  if (!p) return;
  p.status = p.status === 'dismissed' ? 'pending' : 'dismissed';
  if (visualHoverProposalId === pid) visualHoverProposalId = null;
  if (visualSelectedProposalId === pid) visualSelectedProposalId = null;
  renderGizmo();
  renderVisualPanel();
}

function focusVisualProposalOnCanvas(p) {
  if (!p || !masterSvg) return;
  const stg = document.getElementById('svgStage');
  if (!stg) return;
  const liveEl = masterSvg.querySelector('[data-eid="' + CSS.escape(p.eid) + '"]');
  const b = liveEl ? getElRootBox(liveEl) : (Array.isArray(p.vb_box) && p.vb_box.length === 4 ? {
    x1: p.vb_box[0], y1: p.vb_box[1], x2: p.vb_box[2], y2: p.vb_box[3],
    w: p.vb_box[2] - p.vb_box[0], h: p.vb_box[3] - p.vb_box[1],
    cx: (p.vb_box[0] + p.vb_box[2]) / 2, cy: (p.vb_box[1] + p.vb_box[3]) / 2,
  } : null);
  if (!b || b.w <= 0 || b.h <= 0) return;

  const vb = getViewBoxObj(masterSvg);
  const fcx = (p.type === 'move' && p.status === 'pending') ? (b.cx + Number(p.dx || 0) * 0.5) : b.cx;
  const fcy = (p.type === 'move' && p.status === 'pending') ? (b.cy + Number(p.dy || 0) * 0.5) : b.cy;

  // If currently zoomed out, smoothly zoom in so the element & target ghost are large and crystal-clear!
  if (zoom < 1.8) {
    if (!baseFitW) {
      const r0 = masterSvg.getBoundingClientRect();
      baseFitW = r0.width > 40 ? r0.width / zoom : 640;
    }
    const targetZoom = clamp(r2(Math.min(3.2, Math.max(2.0, (vb.w / Math.max(b.w, vb.w * 0.28)) * 0.55))), 2.0, 3.2);
    zoom = targetZoom;
    const mount = document.getElementById('svgMount');
    if (mount) mount.classList.remove('fit');
    const w = Math.round(baseFitW * zoom);
    const h = Math.round(w * (vb.h / vb.w));
    masterSvg.style.maxWidth = 'none';
    masterSvg.style.maxHeight = 'none';
    masterSvg.style.width = w + 'px';
    masterSvg.style.height = h + 'px';
    const zp = document.getElementById('btnZoomReset');
    if (zp) zp.textContent = Math.round(zoom * 100) + '%';
  }

  // Center the element dead-center in BOTH the visible SVG canvas AND synchronized Original canvas!
  if (syncPanes && mode === 'split') {
    const img = document.getElementById('origImgEl');
    if (img) {
      if (!origBaseFitW) {
        const ir0 = img.getBoundingClientRect();
        origBaseFitW = ir0.width > 40 ? ir0.width / origZoom : (baseFitW || 460);
      }
      origZoom = zoom;
      const omount = document.getElementById('origMount');
      if (omount) omount.classList.remove('fit');
      const ratio = (img.naturalWidth > 0 && img.naturalHeight > 0) ? (img.naturalHeight / img.naturalWidth) : (vb.h / vb.w);
      const ow = Math.round(origBaseFitW * origZoom);
      const oh = Math.round(ow * ratio);
      img.style.maxWidth = 'none'; img.style.maxHeight = 'none';
      img.style.width = ow + 'px'; img.style.height = oh + 'px';
      const ozp = document.getElementById('btnOrigZoomReset');
      if (ozp) ozp.textContent = Math.round(origZoom * 100) + '%';
      const ostg = document.getElementById('origStage');
      if (ostg) ostg.classList.add('pan-ready');
    }
  }
  requestAnimationFrame(() => {
    const sCtm = masterSvg.getScreenCTM();
    if (!sCtm) return;
    const pt = svgPt(sCtm, fcx, fcy);
    const sr = stg.getBoundingClientRect();
    const nextL = Math.max(0, stg.scrollLeft + (pt.x - (sr.left + sr.width / 2)));
    const nextT = Math.max(0, stg.scrollTop + (pt.y - (sr.top + sr.height / 2)));
    _syncingScroll = true;
    stg.scrollTo({ left: nextL, top: nextT, behavior: 'smooth' });
    if (syncPanes && mode === 'split') {
      const ostg = document.getElementById('origStage');
      const img = document.getElementById('origImgEl');
      if (ostg && img) {
        const ir = img.getBoundingClientRect();
        const osr = ostg.getBoundingClientRect();
        const ox = ir.left + ((fcx - vb.x) / Math.max(1, vb.w)) * ir.width;
        const oy = ir.top + ((fcy - vb.y) / Math.max(1, vb.h)) * ir.height;
        const oNextL = Math.max(0, ostg.scrollLeft + (ox - (osr.left + osr.width / 2)));
        const oNextT = Math.max(0, ostg.scrollTop + (oy - (osr.top + osr.height / 2)));
        ostg.scrollTo({ left: oNextL, top: oNextT, behavior: 'smooth' });
      }
    }
    renderGizmo();
    setTimeout(() => { _syncingScroll = false; drawRulers(); }, 300);
  });
}

function applyAllVisualProposals() {
  if (!visualCheckState || !Array.isArray(visualCheckState.proposals)) return;
  const open = visualCheckState.proposals.filter(p => p.status === 'pending');
  if (!open.length) return;
  let count = 0;
  open.forEach(p => { if (applyVisualProposal(p.id, true)) count++; });
  if (count > 0) {
    visualHoverProposalId = null;
    visualSelectedProposalId = null;
    renderTextList();
    renderGizmo();
    renderInspector();
    pushHistory();
    renderVisualPanel();
    showToast(`✓ ${count} Korrektur${count === 1 ? '' : 'en'} übernommen (⌘Z macht rückgängig)`);
  }
}

function renderVisualPanel() {
  const box = document.getElementById('visualScroll');
  const diffBtn = document.getElementById('btnVisualDiff');
  const cntBadge = document.getElementById('vcTabCnt');
  if (!box) return;

  if (visualCheckBusy) {
    box.innerHTML = `
      <div class="vc-summary warn">
        <div class="vc-score-row">
          <span class="vc-score-pill mid">${phIcon('spinner', 12, 'ph-spin')}<span>Läuft …</span></span>
          <span class="vc-meta">Sub-Pixel + Lokales Vision-Modell</span>
        </div>
        <div class="vc-summary-txt">Rendere aktuelles SVG auf Original-Raster, messe Element-Versätze und prüfe mit unserem lokalen Vision-Modell auf GEX45 (0 Bytes Cloud) …</div>
      </div>
      <div class="vc-skel"></div>
      <div class="vc-skel"></div>`;
    return;
  }

  if (!visualCheckState) {
    if (cntBadge) cntBadge.textContent = '';
    const hasApi = Boolean(getVisualCheckEndpointUrl());
    box.innerHTML = `
      <div class="empty-card">
        <h4>${phIcon('crosshair', 15, 'ph-duotone')}<span>Visueller Bildabgleich (Original ↔ SVG)</span></h4>
        <p>Vergleicht dein aktuelles SVG per <strong>Sub-Pixel-Kantenabgleich + lokalem Vision-Modell (GEX45)</strong> direkt mit dem Originalbild und schlägt gezielte Positions- &amp; Textkorrekturen vor.</p>
        <p style="color:#CBD5E1">Jeder Vorschlag zeigt eine <strong>Live-Zielvorschau direkt auf der Zeichenfläche</strong> und lässt sich <strong>einzeln übernehmen oder ignorieren</strong> (mit vollem ⌘Z-Undo).</p>
        ${hasApi ? '' : '<p style="color:#FDE68A">Hinweis: Auf der statischen GitHub-Pages-Vorschau ist kein Vision-Server aktiv — nutze den Live-Optik-Check im <a href="https://cdblab.de/raum/oeffentlich/unlimited-svg" target="_blank" rel="noopener" style="color:#fff;font-weight:700">cdbLAB</a> oder im GEX45 Direkt-Studio.</p>'}
      </div>`;
    return;
  }

  const st = visualCheckState;
  const props = Array.isArray(st.proposals) ? st.proposals : [];
  const openCnt = props.filter(p => p.status === 'pending').length;
  const appliedCnt = props.filter(p => p.status === 'applied').length;
  if (cntBadge) cntBadge.textContent = openCnt > 0 ? String(openCnt) : (props.length ? '0' : '');
  if (diffBtn) {
    diffBtn.disabled = !st.diff_overlay_data_url;
    diffBtn.classList.toggle('active', visualDiffVisible);
    diffBtn.setAttribute('aria-pressed', visualDiffVisible ? 'true' : 'false');
  }

  const sc = Number(st.visual_score_pct || 0);
  const scCls = sc >= 85 ? 'vc-score-pill' : 'vc-score-pill mid';
  const sumCls = openCnt === 0 ? 'vc-summary ok' : 'vc-summary warn';
  const notesHtml = (st.visual_notes || []).length
    ? `<div style="display:flex;flex-direction:column;gap:3px;margin-top:2px">${st.visual_notes.map(n => `<div class="ai-hint-item">${phIcon('lightbulb', 13, 'ph-duotone')}<span>${escHtml(n)}</span></div>`).join('')}</div>`
    : '';

  let html = `
    <div class="${sumCls}">
      <div class="vc-score-row">
        <span class="${scCls}">${sc.toFixed(0)} % Kanten-Deckung</span>
        <span class="vc-meta">${escHtml(st.model || 'GEX45 Vision')} · ${String(st.wall_s || 0).replace('.', ',')} s</span>
      </div>
      <div class="vc-summary-txt">${escHtml(st.summary || '')}</div>
      <div class="vc-legend">
        <span><span class="vc-dot" style="background:#F59E0B"></span>Ist</span>
        <span><span class="vc-dot" style="background:#10B981"></span>Soll-Vorschlag</span>
        <span><span class="vc-dot" style="background:#EF4444"></span>Diff: Original</span>
        <span><span class="vc-dot" style="background:#38BDF8"></span>Diff: SVG</span>
      </div>
      ${notesHtml}
      ${openCnt > 1 ? `<button type="button" class="btn primary sm" id="btnVisualApplyAll" style="width:100%">${phIcon('check', 13)}<span>Alle ${openCnt} offenen Vorschläge übernehmen</span></button>` : ''}
      ${openCnt === 0 && appliedCnt > 0 ? `<div class="vc-status-lbl">${phIcon('check', 13)}<span>Alle gewählten Korrekturen übernommen — erneut „Jetzt abgleichen“ für frischen Score.</span></div>` : ''}
    </div>`;

  if (!props.length) {
    html += `
      <div class="empty-card" style="border-color:rgba(16,185,129,.42);border-style:solid">
        <h4 style="color:#6EE7B7">${phIcon('check', 15)}<span>Alles sauber ausgerichtet</span></h4>
        <p>Kein sichtbarer Positionsversatz (&ge; 3 px) und keine OCR-Tippfehler gegenüber dem Originalbild erkannt. Du kannst oben über <strong>Diff</strong> trotzdem die Pixel-Überlagerung einblenden.</p>
      </div>`;
  } else {
    props.forEach(p => {
      const cardCls = 'vc-card'
        + (p.status === 'applied' ? ' applied' : (p.status === 'dismissed' ? ' dismissed' : ''))
        + (visualSelectedProposalId === p.id ? ' selected' : '');
      const typePill = p.type === 'move'
        ? `<span class="vc-type move">${phIcon('arrowsLeftRight', 12)}<span>Position</span></span>`
        : `<span class="vc-type text">${phIcon('textT', 12)}<span>Text-Fix</span></span>`;
      const deltaTxt = p.type === 'move'
        ? `<span class="vc-delta">Δx ${p.dx_px >= 0 ? '+' : ''}${p.dx_px}, Δy ${p.dy_px >= 0 ? '+' : ''}${p.dy_px} px · +${p.gain_pct}%</span>`
        : `<span class="vc-delta">OCR-Check</span>`;
      const bodyExtra = p.type === 'text'
        ? `<div class="vc-text-diff"><span class="old">${escHtml(p.old_text)}</span><span class="new">→ ${escHtml(p.new_text)}</span></div>`
        : '';
      let foot = '';
      if (p.status === 'pending') {
        foot = `
          <button type="button" class="btn vc-btn-apply" data-vc-apply="${escHtml(p.id)}">${phIcon('check', 13)}<span>Übernehmen</span></button>
          <button type="button" class="btn vc-btn-skip" data-vc-skip="${escHtml(p.id)}">${phIcon('x', 13)}<span>Ignorieren</span></button>`;
      } else if (p.status === 'applied') {
        foot = `
          <span class="vc-status-lbl">${phIcon('check', 13)}<span>Übernommen</span></span>
          <button type="button" class="btn sm" data-vc-revert="${escHtml(p.id)}">${phIcon('undo', 13)}<span>Rückgängig</span></button>`;
      } else {
        foot = `
          <span class="vc-status-lbl muted">Ignoriert</span>
          <button type="button" class="btn sm" data-vc-skip="${escHtml(p.id)}">Wiederherstellen</button>`;
      }
      html += `
        <div class="${cardCls}" data-vc-card="${escHtml(p.id)}">
          <div class="vc-card-top">${typePill}${deltaTxt}</div>
          <div class="vc-el-title">${escHtml(p.label || p.eid)}</div>
          ${bodyExtra}
          <div class="vc-reason">${escHtml(p.reason || '')}</div>
          <div class="vc-card-foot">${foot}</div>
        </div>`;
    });
  }

  box.innerHTML = html;

  box.querySelector('#btnVisualApplyAll')?.addEventListener('click', applyAllVisualProposals);
  box.querySelectorAll('[data-vc-apply]').forEach(b => b.addEventListener('click', e => {
    e.stopPropagation();
    applyVisualProposal(b.dataset.vcApply);
  }));
  box.querySelectorAll('[data-vc-revert]').forEach(b => b.addEventListener('click', e => {
    e.stopPropagation();
    revertVisualProposal(b.dataset.vcRevert);
  }));
  box.querySelectorAll('[data-vc-skip]').forEach(b => b.addEventListener('click', e => {
    e.stopPropagation();
    dismissVisualProposal(b.dataset.vcSkip);
  }));
  box.querySelectorAll('[data-vc-card]').forEach(card => {
    const pid = card.dataset.vcCard;
    card.addEventListener('mouseenter', () => {
      visualHoverProposalId = pid;
      renderGizmo();
    });
    card.addEventListener('mouseleave', () => {
      if (visualHoverProposalId === pid) { visualHoverProposalId = null; renderGizmo(); }
    });
    card.addEventListener('click', () => {
      const p = (visualCheckState?.proposals || []).find(x => x.id === pid);
      if (!p || !masterSvg) return;
      visualSelectedProposalId = p.status === 'pending' ? pid : null;
      visualHoverProposalId = null;
      box.querySelectorAll('[data-vc-card]').forEach(c => c.classList.toggle('selected', c.dataset.vcCard === visualSelectedProposalId));
      const el = masterSvg.querySelector('[data-eid="' + CSS.escape(p.eid) + '"]');
      if (el) selectElement(el, { switchToInspector: false });
      focusVisualProposalOnCanvas(p);
      renderGizmo();
    });
  });
}

async function runVisualCheck() {
  if (visualCheckBusy || !masterSvg) return;
  if (liveDrawingActive) { showToast('Bitte warten, bis das Live-Zeichnen fertig ist.'); return; }
  if (!sidebarOpen) setSidebarOpen(true, false);
  setSidebarTab('visual');

  const url = getVisualCheckEndpointUrl();
  if (!url) {
    renderVisualPanel();
    showToast('Optik-Check benötigt die aktive Live-Engine (GEX45 / cdbLAB).');
    return;
  }

  if (mode === 'code' || mode === 'curtain') {
    mode = 'split';
    document.querySelectorAll('[data-mode]').forEach(x => x.classList.toggle('active', x.dataset.mode === mode));
    renderView();
    await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
  }

  setVisualBusy(true);
  visualHoverProposalId = null;
  renderVisualPanel();
  try {
    const payload = await collectVisualCheckPayload();
    const resp = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    let data = null;
    try { data = await resp.json(); } catch (_e) { data = null; }
    if (!resp.ok || !data || !data.ok) {
      throw new Error((data && data.error) || ('HTTP ' + resp.status));
    }
    const props = (Array.isArray(data.proposals) ? data.proposals : []).map(p => ({ ...p, status: 'pending' }));
    visualCheckState = { ...data, proposals: props };
    renderVisualPanel();
    renderGizmo();
    const n = props.length;
    showToast(n > 0
      ? `Optik-Check: ${n} Vorschlag${n === 1 ? '' : 'e'} gefunden (${Number(data.visual_score_pct || 0).toFixed(0)} % Deckung)`
      : `Optik-Check: Alles sauber (${Number(data.visual_score_pct || 0).toFixed(0)} % Deckung) ✓`);
  } catch (err) {
    showToast('Optik-Check Fehler: ' + (err && err.message ? err.message : 'Unbekannter Fehler'));
    visualCheckState = null;
    renderVisualPanel();
  } finally {
    setVisualBusy(false);
    renderVisualPanel();
  }
}

function wireVisualCheckEvents() {
  document.getElementById('btnVisualRun')?.addEventListener('click', runVisualCheck);
  document.getElementById('btnVisualDiff')?.addEventListener('click', () => {
    if (!visualCheckState || !visualCheckState.diff_overlay_data_url) return;
    visualDiffVisible = !visualDiffVisible;
    renderVisualPanel();
    renderGizmo();
    showToast(visualDiffVisible ? 'Pixel-Diff-Overlay eingeblendet (Rot=Original, Cyan=SVG)' : 'Pixel-Diff-Overlay ausgeblendet');
  });
}
'''

DEMO_PICK_CARD = r'''
      <div class="sec">
        <div class="sec-head"><span class="sec-title">Schnell-Einstieg</span></div>
        <p style="margin:0;font-size:11.5px;color:var(--muted);line-height:1.4">Probier es direkt am Besprechungstisch aus: Stühle per Rahmen oder <strong>Shift+Klick</strong> wählen → <strong>Oben</strong> + <strong>Horiz. verteilen</strong> klicken!</p>
        <button type="button" class="btn sm" id="btnPickDemo">Beispiel-Element auswählen</button>
      </div>'''

WORKBAR_LEFT_HTML = f'''
      <div class="seg-group" role="group" aria-label="Ansicht">
        <button type="button" class="btn active" data-mode="split">Split</button>
        <button type="button" class="btn" data-mode="editor">Editor</button>
        <button type="button" class="btn" data-mode="curtain">Vergleich</button>
        <button type="button" class="btn" data-mode="code">Code</button>
      </div>
      <span class="sep"></span>
      <button type="button" class="btn icon" id="btnUndo" title="Rückgängig (⌘Z)" aria-label="Rückgängig" disabled>{ph_svg("undo", 14)}</button>
      <button type="button" class="btn icon" id="btnRedo" title="Wiederholen (⇧⌘Z)" aria-label="Wiederholen" disabled>{ph_svg("redo", 14)}</button>
      <button type="button" class="btn" id="btnResetAll" title="Auf Original-Output zurücksetzen">{ph_svg("reset", 13)}<span>Reset</span></button>
      <span class="sep"></span>
      <button type="button" class="btn rulers active" id="btnRulers" aria-pressed="true" title="Lineale &amp; Hilfslinien ein-/ausblenden">{ph_svg("ruler", 13)}<span>Lineale</span></button>
      <button type="button" class="btn snap active" id="btnSnap" aria-pressed="true" title="Magnetisches Einrasten (Alt deaktiviert temporär)">{ph_svg("magnet", 13)}<span>Snap</span></button>
      <button type="button" class="btn wire" id="btnWire" aria-pressed="false" title="Vektor-Konturen (Wireframe) hervorheben">{ph_svg("vector", 13)}<span>Konturen</span></button>
      <span class="sep"></span>
      <button type="button" class="btn play" id="btnPlay" title="Vektor-Aufbau schrittweise abspielen">{ph_svg("play", 13)}<span>Aufbau</span></button>
      <input type="range" class="range" id="rngBuild" min="0" max="100" value="100" title="Vektor-Aufbau simulieren">
      <button type="button" class="btn copy" id="btnCopy" title="Aktuelles SVG in die Zwischenablage kopieren">{ph_svg("copy", 13)}<span>Kopieren</span></button>'''

CROP_MODAL_HTML = f'''
<div class="crop-overlay" id="cropOverlay" role="dialog" aria-modal="true" aria-label="Bild oder PDF hochladen &amp; zuschneiden">
  <div class="crop-modal">
    <div class="crop-head">
      <div>
        <h3>{ph_svg("crop", 16, "ph-duotone")}<span>Bild oder PDF zuschneiden (Crop) &amp; live auf GPU vektorisieren</span></h3>
        <div class="crop-sub">PNG, JPG, WebP oder PDF (auch mehrseitige Bild-PDFs / Scans) ablegen, auswählen oder per ⌘V einfügen — 0 Bytes gespeichert.</div>
      </div>
      <button type="button" class="btn sm" id="btnCloseCrop">{ph_svg("x", 13)}<span>Schließen</span></button>
    </div>
    <div class="crop-body">
      <div class="crop-left">
        <input type="file" id="cropFileInput" accept=".png,.jpg,.jpeg,.webp,.pdf,application/pdf,image/*" style="display:none">
        <div class="crop-drop" id="cropDropZone">
          <div class="crop-drop-icon">{ph_svg("image", 28, "ph-duotone")}</div>
          <strong>Bild oder PDF hier ablegen, klicken oder per ⌘V einfügen</strong>
          <span>CAD-Ausschnitt, Grundriss, Typenschild, Beleg / Rechnung oder mehrseitiges Bild-PDF (PNG / JPG / WebP / PDF)</span>
        </div>
        <div class="crop-workspace" id="cropWorkspace">
          <div class="crop-tools">
            <div class="tgroup">
              <button type="button" class="btn sm" id="btnCropAll">Ganze Seite</button>
              <button type="button" class="btn sm" data-crop-ar="1.6">16:10</button>
              <button type="button" class="btn sm" data-crop-ar="1.333">4:3</button>
              <button type="button" class="btn sm" data-crop-ar="1">1:1</button>
              <button type="button" class="btn sm" id="btnCropRot">{ph_svg("rotateCw", 13)}<span>90°</span></button>
              <button type="button" class="btn sm" id="btnCropChangeImg">Andere Datei …</button>
            </div>
            <span class="pill acc" id="cropDims">0 × 0 px</span>
          </div>
          <div class="pdf-bar" id="cropPdfBar" role="region" aria-label="PDF-Seitenauswahl">
            <div class="pdf-nav">
              <span class="pdf-tag">{ph_svg("filePdf", 13, "ph-duotone")}<span>PDF</span></span>
              <button type="button" class="btn sm pdf-step" id="btnPdfPrev" title="Vorherige Seite (←)" aria-label="Vorherige Seite">{ph_svg("chevronLeft", 14)}</button>
              <span class="pdf-page-txt" id="pdfPageTxt">Seite 1 / 1</span>
              <button type="button" class="btn sm pdf-step" id="btnPdfNext" title="Nächste Seite (→)" aria-label="Nächste Seite">{ph_svg("chevronRight", 14)}</button>
            </div>
            <div class="pdf-meta">
              <span class="pdf-kind-pill" id="pdfKindPill">Bild-PDF (Scan)</span>
              <span class="pdf-meta-txt" id="pdfMetaTxt">RAM-only</span>
            </div>
          </div>
          <div class="crop-stage-wrap">
            <div class="crop-canvas-box">
              <canvas id="cropCanvas"></canvas>
              <div class="crop-rect" id="cropRect">
                <span class="crop-h" data-ch="nw"></span><span class="crop-h" data-ch="n"></span><span class="crop-h" data-ch="ne"></span>
                <span class="crop-h" data-ch="e"></span><span class="crop-h" data-ch="se"></span><span class="crop-h" data-ch="s"></span>
                <span class="crop-h" data-ch="sw"></span><span class="crop-h" data-ch="w"></span>
              </div>
            </div>
          </div>
        </div>
        <div class="crop-left-tip">
          <strong>Tipp:</strong> Bei A3/A4-Zeichnungen oder mehrseitigen Bild-PDFs erst die gewünschte Seite wählen und den Detailbereich eng zuschneiden — schärfere Linien, klarere &lt;text&gt;-Knoten und deutlich schneller fertig.
        </div>
        <div class="crop-loading-ov" id="cropLoadingOv" role="status" aria-live="polite">
          <div class="crop-loading-card">
            <span class="gpu-spin"></span>
            <div id="cropLoadingTxt">PDF wird im RAM gerastert (0 Bytes gespeichert) …</div>
          </div>
        </div>
      </div>

      <aside class="crop-side">
        <div class="crop-banner warn" id="cropBannerStatic">
          {ph_svg("info", 16, "ph-duotone")}
          <div><strong>Statische GitHub-Pages-Demo (kein KI-Server):</strong> 0 Bytes Upload. Für echtes <strong>baidu/Unlimited-SVG live auf unserer deutschen GPU (50 Läufe/Tag)</strong>: im <a href="https://cdblab.de/raum/oeffentlich/unlimited-svg" target="_blank" rel="noopener" style="color:#fff;font-weight:700">öffentlichen cdbLAB testen</a>!</div>
        </div>

        <div class="side-card live" id="gpuQuotaCard" style="display:none">
          <div class="sc-head">
            <span class="sc-title"><span class="live-dot-sm"></span><span>Tageskontingent (GEX45 GPU)</span></span>
            <span class="sc-badge ok" id="gpuQuotaBadge">Reset 00:00</span>
          </div>
          <div class="quota-big">
            <span class="quota-num" id="gpuQuotaNum">50 / 50 Läufe frei</span>
          </div>
          <div class="quota-bar"><div class="quota-fill" id="gpuQuotaFill"></div></div>
          <div class="quota-sub" id="gpuQuotaSub">Prüfe Live-Status der deutschen BIK-GPU …</div>
        </div>

        <div class="side-card" id="gpuQueueCard" style="display:none">
          <div class="sc-head">
            <span class="sc-title">{ph_svg("activity", 13, "ph-duotone")}<span>Aktive GPU-Queue (anonym)</span></span>
            <span class="sc-badge ok" id="gpuQueueBadge">GPU frei</span>
          </div>
          <div class="q-list" id="gpuQueueList">
            <div class="q-row idle">{ph_svg("check", 13)}<span>Keine laufenden Jobs — dein Zuschnitt startet sofort.</span></div>
          </div>
        </div>

        <div class="side-card">
          <div class="sc-head"><span class="sc-title">{ph_svg("gear", 13, "ph-duotone")}<span>Einstellungen</span></span></div>
          <div class="crop-params">
            <label class="crop-param" id="cropGexModeWrap" style="display:none">Unlimited-SVG Modus
              <select class="crop-select" id="selGexMode">
                <option value="cad" selected>CAD / Grundriss / Diagramm (Temp 0,0 · präzise)</option>
                <option value="logo">Logo / Schaubild (Temp 0,2)</option>
                <option value="foto">Foto / Illustration (Temp 0,6 · freier)</option>
              </select>
            </label>
            <div class="crop-param-row">
              <label class="crop-param">Schnelltrace-Farben
                <select class="crop-select" id="selTraceColors">
                  <option value="2">2 (S/W · CAD)</option>
                  <option value="4" selected>4 (Diagramm)</option>
                  <option value="6">6 (Logo/Bunt)</option>
                </select>
              </label>
              <label class="crop-param">Detailgrad
                <select class="crop-select" id="selTraceDetail">
                  <option value="1">Grob</option>
                  <option value="2" selected>Ausgewogen</option>
                  <option value="3">Fein</option>
                </select>
              </label>
            </div>
          </div>
          <label class="crop-ack" id="cropPublicAckWrap">
            <input type="checkbox" id="cropPublicAck" checked>
            <span><strong>Session-only (0 Bytes gespeichert):</strong> Keine vertraulichen/personenbezogenen Daten — Upload wird sofort nach Auslieferung gelöscht.</span>
          </label>
          <input type="text" id="cropHp" name="website_url" style="display:none" tabindex="-1" autocomplete="off">
        </div>

        <div class="gpu-prog" id="gpuProgBox">
          <div class="gpu-prog-top">
            <div class="gpu-prog-phase"><span class="gpu-spin"></span><span id="gpuProgPhaseTxt">Bereit — Bild zuschneiden &amp; unten starten</span></div>
          </div>
          <div class="gpu-kpis">
            <span id="gpuKpiTok">Tok: 0</span>
            <span id="gpuKpiTps">0,0 t/s</span>
            <span id="gpuKpiTime">0,0 s</span>
          </div>
          <div class="gpu-bar-bg"><div class="gpu-bar-fill" id="gpuBarFill"></div></div>
          <div class="gpu-stream" id="gpuStreamLine">Live-XML-Vorschau erscheint hier während des Laufs …</div>
        </div>

        <div class="side-actions">
          <button type="button" class="btn primary" id="btnCropGex45" style="display:none">{ph_svg("lightning", 14, "ph-duotone")}<span>Mit Unlimited-SVG (GEX45 GPU)</span></button>
          <div class="side-actions-sub">
            <button type="button" class="btn primary" id="btnCropTrace">{ph_svg("vector", 14)}<span>Browser-Konturtrace</span></button>
            <button type="button" class="btn" id="btnCropSavePng">{ph_svg("download", 14)}<span>Zuschnitt (PNG)</span></button>
          </div>
        </div>
      </aside>
    </div>
  </div>
</div>'''

SIDEBAR_HTML = f'''
    <aside class="sidebar" id="studioSidebar">
      <div class="stabs">
        <button type="button" class="stab active" data-stab="inspector">{ph_svg("sliders", 13)}<span>Inspektor</span></button>
        <button type="button" class="stab" data-stab="layers">{ph_svg("stack", 13)}<span>Elem</span><span class="cnt" id="layerCnt">0</span></button>
        <button type="button" class="stab" data-stab="texts">{ph_svg("textT", 13)}<span>Texte</span><span class="cnt" id="txtCnt">0</span></button>
        <button type="button" class="stab vcheck-tab" data-stab="visual" title="Visueller Bildabgleich (Original ↔ SVG) mit Positions- &amp; Textvorschlägen">{ph_svg("crosshair", 13)}<span>Optik</span><span class="cnt" id="vcTabCnt"></span></button>
        <button type="button" class="stab ai-tab" data-stab="ai" title="Strukturierte Daten &amp; lokaler KI-Chat direkt aus dem SVG">{ph_svg("sparkle", 13)}<span>KI-Daten</span></button>
        <button type="button" class="stab-close" id="btnCloseSidebar" title="Seitenleiste ausblenden" aria-label="Seitenleiste ausblenden">{ph_svg("x", 13)}</button>
      </div>
      <div class="spanel active" id="panel-inspector"><div class="insp-scroll" id="inspectorBody"></div></div>
      <div class="spanel" id="panel-layers">
        <div class="shead">
          <p>Jedes einzelne Element &amp; jede semantische Gruppe (&lt;g&gt;). <strong>Shift+Klick</strong> für Mehrfachauswahl.</p>
          <div class="search-wrap">
            <input type="text" class="search-in" id="layerSearch" placeholder="Gruppe, Tag oder Farbe filtern …">
            <button type="button" class="search-clear" id="layerClear" aria-label="Suche leeren">×</button>
          </div>
        </div>
        <div class="tlist" id="layerList"></div>
      </div>
      <div class="spanel" id="panel-texts">
        <div class="shead">
          <p>Alle &lt;text&gt;-Elemente live editierbar (z. B. OCR-Tippfehler „Workstatt“ → „Werkstatt“).</p>
          <div class="search-wrap">
            <input type="text" class="search-in" id="txtSearch" placeholder="Texte filtern …">
            <button type="button" class="search-clear" id="txtClear" aria-label="Suche leeren">×</button>
          </div>
        </div>
        <div class="tlist" id="txtList"></div>
      </div>
      <div class="spanel" id="panel-visual">
        <div class="vc-head">
          <div class="ai-model-row">
            <span class="inline-ic-row" style="color:#C7D2FE;font-weight:700">{ph_svg("crosshair", 14, "ph-duotone")}<span>GEX45 Vision · Bildabgleich</span></span>
            <span>Sub-Pixel + Lokal</span>
          </div>
          <div class="vc-acts">
            <button type="button" class="btn vcheck vcheck-cta" id="btnVisualRun" style="flex:1;min-width:154px">{ph_svg("crosshair", 14, "ph-duotone")}<span>Jetzt abgleichen</span></button>
            <button type="button" class="btn" id="btnVisualDiff" style="min-width:74px" aria-pressed="false" disabled title="Rot/Cyan Pixel-Diff-Overlay direkt auf dem SVG ein-/ausblenden">{ph_svg("eye", 14)}<span>Diff</span></button>
          </div>
        </div>
        <div class="vc-scroll" id="visualScroll"></div>
      </div>
      <div class="spanel" id="panel-ai">
        <div class="ai-head">
          <div class="ai-model-row">
            <span class="inline-ic-row" style="color:#6EE7B7;font-weight:700">{ph_svg("cpu", 14, "ph-duotone")}<span>GEX45 Lokal · qwen3.5:4b</span></span>
            <span id="aiModelMeta">0 Bytes Cloud</span>
          </div>
          <div class="ai-head-acts">
            <button type="button" class="btn primary" id="btnAiExtract" style="flex:1;min-width:168px">{ph_svg("lightning", 14, "ph-duotone")}<span>Aus SVG auslesen</span></button>
            <button type="button" class="btn" id="btnAiCopyJson" style="min-width:78px" title="Ausgelesenen JSON-Datensatz kopieren">{ph_svg("braces", 13)}<span>JSON</span></button>
          </div>
        </div>
        <div class="ai-chat-log" id="aiChatLog"></div>
        <div class="ai-composer">
          <div class="ai-chips">
            <button type="button" class="ai-chip" data-ai-prompt="Gib mir den kompletten Datensatz als sauberes ERP-/API-JSON aus.">ERP-JSON</button>
            <button type="button" class="ai-chip" data-ai-prompt="Prüfe alle Zahlen, Summen, Barcodes und möglichen OCR-Tippfehler auf Plausibilität.">Plausibilität prüfen</button>
            <button type="button" class="ai-chip" data-ai-prompt="Übersetze alle Beschriftungen und Positionen sauber ins Englische (Tabelle DE → EN).">Auf Englisch</button>
          </div>
          <div class="ai-input-row">
            <input type="text" class="ai-input" id="aiChatInput" placeholder="Frage zum Dokument stellen …">
            <button type="button" class="btn primary ai-send-btn" id="btnAiSend">Senden</button>
          </div>
        </div>
      </div>
    </aside>'''


def build_demo_html(cases_js: str, direct: bool = False, public_lab_api: str = "") -> str:
    js_core = (
        SHARED_JS_CORE
        .replace("__DEMO_PICK_CARD__", DEMO_PICK_CARD)
        .replace("__PH_ICONS_JSON__", json.dumps(PH_ICONS, ensure_ascii=False))
    )
    if direct:
        env_badge = "GEX45 DIREKT"
        pwa_head = (
            '<link rel="manifest" href="/manifest.webmanifest">\n'
            '<link rel="icon" type="image/svg+xml" href="/favicon.svg">\n'
            '<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">\n'
            '<link rel="apple-touch-icon" sizes="192x192" href="/icon-192.png">'
        )
        pwa_sw_js = (
            "if ('serviceWorker' in navigator && window.isSecureContext && location.protocol.startsWith('http')) {\n"
            "  window.addEventListener('load', () => {\n"
            "    navigator.serviceWorker.register('/sw.js', { scope: '/' }).catch(() => {});\n"
            "  });\n"
            "}"
        )
    elif public_lab_api:
        env_badge = "LIVE-GPU · 50/TAG"
        pwa_head = (
            '<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 64 64%27%3E%3Crect width=%2764%27 height=%2764%27 rx=%2714%27 fill=%27%23080e1a%27/%3E%3Cpath d=%27M14 26 C22 12,42 12,50 26%27 fill=%27none%27 stroke=%27%23ffaa3a%27 stroke-width=%274%27 stroke-linecap=%27round%27/%3E%3Ctext x=%2732%27 y=%2747%27 text-anchor=%27middle%27 font-family=%27sans-serif%27 font-size=%2718%27 font-weight=%27900%27 fill=%27%23f8fafc%27%3ESVG%3C/text%3E%3C/svg%3E">'
        )
        pwa_sw_js = ""
    else:
        env_badge = "GEX45 DEMO"
        pwa_head = (
            '<link rel="manifest" href="./unlimited-svg.webmanifest">\n'
            '<link rel="icon" type="image/svg+xml" href="./unlimited-svg-favicon.svg">\n'
            '<link rel="icon" type="image/png" sizes="32x32" href="./unlimited-svg-favicon-32.png">\n'
            '<link rel="apple-touch-icon" sizes="192x192" href="./unlimited-svg-icon-192.png">'
        )
        pwa_sw_js = (
            "if ('serviceWorker' in navigator && window.isSecureContext && location.protocol.startsWith('http')) {\n"
            "  window.addEventListener('load', () => {\n"
            "    navigator.serviceWorker.register('./unlimited-svg-sw.js', { scope: './' }).catch(() => {});\n"
            "  });\n"
            "}"
        )
    direct_flag = "true" if direct else "false"
    pub_api_js = json.dumps(public_lab_api)
    return f'''<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#080e1a">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="SVG-Studio">
<title>Unlimited-SVG · Interaktiver Vektor- &amp; Ausrichtungs-Editor (GEX45 Local-AI-Test)</title>
{pwa_head}
<style>{SHARED_CSS}</style>
</head>
<body>
<div class="app">
  <header class="topbar">
    <div class="top-left">
      <div class="brand">
        <span class="dot"></span>
        <span class="btitle" id="topTitle" title="Baidu Unlimited-SVG · Interaktiver Vektor-Editor">Unlimited-SVG</span>
        <span class="bsub-pill">{env_badge}</span>
      </div>
      <div class="case-nav" id="caseBtns" role="group" aria-label="Beispiele &amp; eigenes Bild"></div>
    </div>
    <div class="top-right">
      <button type="button" class="btn upload" id="btnOpenCrop" title="Bild oder PDF (auch Bild-PDFs) hochladen, zuschneiden (Crop) &amp; vektorisieren">{ph_svg("upload", 14, "ph-duotone")}<span>Bild / PDF</span></button>
      <button type="button" class="btn dl-svg" id="btnDl" title="Aktuelles SVG herunterladen">{ph_svg("download", 14)}<span>SVG</span></button>
      <button type="button" class="btn toggle-insp active" id="btnToggleSidebar" aria-expanded="true" title="Inspektor, Elemente &amp; Texte rechts ein-/ausblenden">{ph_svg("sidebar", 14)}<span>Inspektor</span></button>
    </div>
  </header>
  <div class="workbar">
    <div class="tgroup">{WORKBAR_LEFT_HTML}</div>
    <div class="meta-strip" id="metaPills"></div>
  </div>
  <div class="live-draw-bar" id="liveDrawBar" role="status">
    <div class="ld-left">
      <span class="gpu-spin"></span>
      <span class="ld-phase" id="ldPhase">DeepSeek-OCR zeichnet live …</span>
      <span class="ld-stream" id="ldStream">Warte auf erste SVG-Striche …</span>
    </div>
    <div class="ld-right">
      <span class="ld-kpi acc" id="ldShapes">0 Shapes · 0 &lt;text&gt;</span>
      <span class="ld-kpi" id="ldTok">Tok: 0</span>
      <span class="ld-kpi" id="ldTps">0,0 t/s</span>
      <span class="ld-kpi" id="ldTime">0,0 s</span>
      <div class="ld-bar-wrap"><div class="ld-bar-fill" id="ldBarFill"></div></div>
      <button type="button" class="btn sm danger" id="btnCancelLive" style="display:none;min-width:96px" title="Aktuellen GPU-Lauf sofort abbrechen">{ph_svg("stop", 12)}<span>Abbrechen</span></button>
      <button type="button" class="btn sm icon" id="btnDismissLiveBar" title="Leiste ausblenden" aria-label="Leiste ausblenden">{ph_svg("x", 13)}</button>
    </div>
  </div>
  <div class="repair-bar" id="repairNotice" role="status">
    <span id="repairNoticeTxt" class="inline-ic-row"></span>
    <button type="button" class="btn sm" id="btnDismissRepair">{ph_svg("x", 13)}<span>Ausblenden</span></button>
  </div>
  <div class="main">
    <div class="canvas-area" id="canvasArea"></div>
    {SIDEBAR_HTML}
  </div>
</div>
{CROP_MODAL_HTML}
<script>
window.__GEX45_DIRECT__ = {direct_flag};
window.__LAB_PUBLIC_API__ = {pub_api_js};
const CASES = {cases_js};
const BASE_CASE_COUNT = CASES.length;
let curIdx = CASES.length >= 4 ? 3 : 1;
{js_core}

function shortCaseLabel(c, i) {{
  const num = String(i + 1).padStart(2, '0');
  if (c.isCustom) return liveDrawingActive ? `${{num}} · Live-Zeichnung …` : `${{num}} · Eigenes Bild (Session)`;
  return String(c.title || `${{num}} · Beispiel`);
}}

function renderView() {{
  const area = document.getElementById('canvasArea');
  area.innerHTML = '';
  area.classList.toggle('wireframe', wire);
  const c = CASES[curIdx];
  const paneLbl = liveDrawingActive
    ? 'LIVE …'
    : (mode === 'split'
      ? (c.isCustom ? 'SVG' : 'SVG')
      : (c.isCustom ? ('EIGENES SVG · ' + (c.filename || c.sub || '').slice(0, 32)) : (c.title + ' · SVG-EDITOR')));
  if (mode === 'split') {{
    const sp = document.createElement('div'); sp.className = 'split';
    const origSub = c.isCustom ? `${{c.width}}×${{c.height}} px Crop` : '1600 px Input';
    sp.innerHTML = buildOrigPaneHtml(c.orig, origSub) + buildSvgPaneHtml(paneLbl);
    area.appendChild(sp);
    document.getElementById('svgMount').appendChild(masterSvg);
    wireOrigPane(); wireZoomControls(); wireCrudButtons(); wireStageInteractions(); applyZoom(); applyOrigZoom();
  }} else if (mode === 'editor') {{
    const sg = document.createElement('div'); sg.className = 'single';
    sg.innerHTML = buildSvgPaneHtml(paneLbl);
    area.appendChild(sg);
    document.getElementById('svgMount').appendChild(masterSvg);
    wireZoomControls(); wireCrudButtons(); wireStageInteractions(); applyZoom();
  }} else if (mode === 'curtain') {{
    const cw = document.createElement('div'); cw.className = 'curtain-wrap';
    cw.innerHTML = `
      <span class="curtain-tag" style="left:14px;background:#0F172A;color:#fff">ORIGINAL PNG</span>
      <span class="curtain-tag" style="right:14px;background:#065F46;color:#6EE7B7">${{c.isCustom ? 'EIGENES SVG' : 'GEX45 UNLIMITED-SVG'}}</span>
      <div class="curtain-layer" id="svgMount"></div>
      <div class="curtain-layer curtain-top" id="cTop"><img src="${{c.orig}}" alt="Original"></div>
      <div class="curtain-line" id="cLine"></div>
      <input type="range" min="0" max="100" value="50" class="curtain-slider" id="cRange">`;
    area.appendChild(cw);
    document.getElementById('svgMount').appendChild(masterSvg);
    document.getElementById('cRange').addEventListener('input', e => {{
      const v = e.target.value;
      document.getElementById('cTop').style.clipPath = 'inset(0 ' + (100 - v) + '% 0 0)';
      document.getElementById('cLine').style.left = v + '%';
    }});
  }} else {{
    const pre = document.createElement('pre'); pre.className = 'code-pane'; pre.textContent = getSvgStr();
    area.appendChild(pre);
  }}
  applyBuild();
  requestAnimationFrame(() => {{ renderGizmo(); drawRulers(); }});
}}

function resetSessionToExamples() {{
  liveDrawingActive = false;
  while (CASES.length > BASE_CASE_COUNT) CASES.pop();
  cropImg = null;
  const ws = document.getElementById('cropWorkspace'); if (ws) ws.classList.remove('has-img');
  const dz = document.getElementById('cropDropZone'); if (dz) dz.style.display = 'flex';
  const pb = document.getElementById('gpuProgBox'); if (pb) {{ pb.classList.remove('active'); pb.classList.remove('error'); }}
  const lb = document.getElementById('liveDrawBar'); if (lb) lb.classList.remove('active', 'error');
  loadCase(CASES.length >= 4 ? 3 : 1);
  showToast(`Session bereinigt · eigenes Bild gelöscht (${{BASE_CASE_COUNT}} Beispiele aktiv)`);
}}

function renderCaseButtons() {{
  const cb = document.getElementById('caseBtns');
  cb.innerHTML = '';

  const prev = document.createElement('button');
  prev.type = 'button'; prev.className = 'btn icon'; prev.id = 'btnPrevCase';
  prev.innerHTML = phIcon('chevronLeft', 14); prev.title = 'Vorheriges Beispiel'; prev.setAttribute('aria-label', 'Vorheriges Beispiel');
  prev.disabled = liveDrawingActive || curIdx <= 0;
  prev.addEventListener('click', () => {{ if (!liveDrawingActive && curIdx > 0) loadCase(curIdx - 1); }});
  cb.appendChild(prev);

  const sel = document.createElement('select');
  sel.id = 'caseSelect'; sel.className = 'case-select';
  sel.setAttribute('aria-label', 'Referenzbeispiel wählen');
  sel.disabled = liveDrawingActive;
  CASES.forEach((c, i) => {{
    const opt = document.createElement('option');
    opt.value = String(i);
    opt.textContent = shortCaseLabel(c, i);
    if (i === curIdx) opt.selected = true;
    sel.appendChild(opt);
  }});
  sel.addEventListener('change', () => {{
    if (liveDrawingActive) return;
    const ni = Number(sel.value);
    if (!Number.isNaN(ni) && ni >= 0 && ni < CASES.length) loadCase(ni);
  }});
  cb.appendChild(sel);

  const next = document.createElement('button');
  next.type = 'button'; next.className = 'btn icon'; next.id = 'btnNextCase';
  next.innerHTML = phIcon('chevronRight', 14); next.title = 'Nächstes Beispiel'; next.setAttribute('aria-label', 'Nächstes Beispiel');
  next.disabled = liveDrawingActive || curIdx >= CASES.length - 1;
  next.addEventListener('click', () => {{ if (!liveDrawingActive && curIdx < CASES.length - 1) loadCase(curIdx + 1); }});
  cb.appendChild(next);

  const cnt = document.createElement('span');
  cnt.className = 'case-count-pill';
  cnt.textContent = `${{curIdx + 1}}/${{CASES.length}}`;
  cnt.title = `${{CASES.length}} Beispiele im Studio`;
  cb.appendChild(cnt);

  if (CASES.length > BASE_CASE_COUNT && !liveDrawingActive) {{
    const rb = document.createElement('button'); rb.type = 'button';
    rb.className = 'btn session-reset icon';
    rb.id = 'btnResetSession';
    rb.title = 'Session leeren: eigenes Bild rückstandslos aus dem Speicher löschen';
    rb.setAttribute('aria-label', 'Session leeren');
    rb.innerHTML = phIcon('reset', 14);
    rb.addEventListener('click', resetSessionToExamples);
    cb.appendChild(rb);
  }}
}}

function loadCase(idx) {{
  curIdx = idx; selectedEls = []; userGuides = []; buildPct = 100; zoom = 1; baseFitW = 0; origZoom = 1; origBaseFitW = 0; undoStack = []; redoStack = [];
  document.getElementById('rngBuild').value = '100';
  const c = CASES[idx];
  const tt = document.getElementById('topTitle');
  if (tt) tt.title = c.title + ' — ' + c.sub;
  const rb = document.getElementById('repairNotice');
  const rt = document.getElementById('repairNoticeTxt');
  if (rb && rt) {{
    if (c.notice) {{
      const isOk = c.notice.startsWith('✓') && !c.truncated;
      const cleanNotice = c.notice.replace(/^✓\s*/, '');
      rt.innerHTML = (isOk ? phIcon('check', 14) : phIcon('info', 14, 'ph-duotone')) + '<span>' + escHtml(cleanNotice) + '</span>';
      rb.classList.add('active');
      rb.classList.toggle('success', isOk);
    }} else {{
      rb.classList.remove('active', 'success');
    }}
  }}
  const kb = ((c.svg_bytes || 0) / 1024).toFixed(1).replace('.', ',');
  const detailTitle = c.isCustom
    ? `${{c.engine || 'Browser-Trace'}} · ${{c.width || 0}}×${{c.height || 0}} px · ${{kb}} KB · Session-only (0 Bytes gespeichert)`
    : `RTX PRO 4000 Blackwell · Peak VRAM ${{(c.peak_vram_gb || 0).toFixed(2).replace('.', ',')}} GB · ${{c.tokens}} Tokens · ${{kb}} KB`;
  const statTxt = c.wall_s
    ? `${{Number(c.wall_s).toFixed(1).replace('.', ',')}} s · ${{c.shapes}} Shapes · ${{c.texts_count || 0}} Text`
    : (liveDrawingActive ? 'Zeichnet live …' : `${{c.shapes}} Shapes · ${{c.texts_count || 0}} Text · ${{kb}} KB`);
  const rightPill = (window.__GEX45_DIRECT__ || window.__LAB_PUBLIC_API__)
    ? `<span class="pill" title="0 Bytes gespeichert · Upload wird sofort nach Auslieferung gelöscht">${{phIcon('lock', 12)}}<span>Session-only</span></span>`
    : `<a class="pill pill-link" href="https://cdblab.de/raum/oeffentlich/unlimited-svg" target="_blank" rel="noopener"><span>cdbLAB Live-Demo</span>${{phIcon('arrowSquareOut', 12)}}</a>`;
  document.getElementById('metaPills').innerHTML = `<span class="pill ok" title="${{detailTitle}}">${{statTxt}}</span>${{rightPill}}`;
  renderCaseButtons();

  masterSvg = parseSvgSafe(c.svg);
  ensureUiLayer(); indexSvgNodes();
  masterSvg.addEventListener('pointerdown', onSvgPointerDown);
  masterSvg.addEventListener('dblclick', onSvgDblClick);
  renderView(); renderInspector(); renderLayerList(); renderTextList(); pushHistory();
  resetAiPanelForCase(c);
  resetVisualCheckState();
}}

document.getElementById('btnDismissRepair')?.addEventListener('click', () => {{
  document.getElementById('repairNotice')?.classList.remove('active');
}});
document.getElementById('btnDismissLiveBar')?.addEventListener('click', () => {{
  document.getElementById('liveDrawBar')?.classList.remove('active', 'error');
}});
window.addEventListener('beforeunload', () => {{
  while (CASES.length > BASE_CASE_COUNT) CASES.pop();
  cropImg = null;
}});

renderCaseButtons();
wireSharedToolbar();
wireCropModal(res => {{
  liveDrawingActive = false;
  const nextNum = String(BASE_CASE_COUNT + 1).padStart(2, '0');
  const customObj = {{
    id: 'eigenes-bild',
    title: `${{nextNum}} · Eigenes Bild (Session)`,
    filename: res.filename,
    sub: res.filename + ' (' + res.engine + ')',
    orig: res.origUri,
    svg: res.svg,
    shapes: res.shapes,
    texts_count: res.texts || 0,
    svg_bytes: res.svg.length,
    width: res.width,
    height: res.height,
    engine: res.engine,
    notice: res.notice || '',
    truncated: !!res.truncated,
    isCustom: true,
    wall_s: res.wall_s || 0, tokens: res.tokens || 0, tok_per_s: res.tok_per_s || 0, peak_vram_gb: res.peak_vram_gb || 0,
  }};
  const existIdx = CASES.findIndex(x => x.isCustom);
  if (existIdx >= 0) {{ CASES[existIdx] = customObj; loadCase(existIdx); }}
  else {{ CASES.push(customObj); loadCase(CASES.length - 1); }}
  // Cleanly reveal Inspector once drawing finishes so user can edit immediately (and toggle off anytime!)
  setSidebarOpen(true, false);
}}, {{
  onLiveStart: info => {{
    liveDrawingActive = true;
    mode = 'split';
    document.querySelectorAll('[data-mode]').forEach(b => b.classList.toggle('active', b.dataset.mode === 'split'));
    // Auto-collapse right Inspector during live drawing for 100% focus on Original | Live Canvas!
    setSidebarOpen(false, false);
    const nextNum = String(BASE_CASE_COUNT + 1).padStart(2, '0');
    const blankSvg = `<svg xmlns="http://www.w3.org/2000/svg" width="${{info.width}}" height="${{info.height}}" viewBox="0 0 ${{info.width}} ${{info.height}}"><rect width="100%" height="100%" fill="#ffffff"/></svg>`;
    const liveObj = {{
      id: 'eigenes-bild',
      title: `${{nextNum}} · Live-Zeichnung …`,
      filename: info.filename,
      sub: info.filename + ' (GEX45 zeichnet live)',
      orig: info.origUri,
      svg: blankSvg,
      shapes: 0, texts_count: 0, svg_bytes: blankSvg.length,
      width: info.width, height: info.height,
      engine: 'GEX45 Unlimited-SVG · Live-Zeichnung',
      notice: '', truncated: false, isCustom: true,
      wall_s: 0, tokens: 0, tok_per_s: 0, peak_vram_gb: 0,
    }};
    const existIdx = CASES.findIndex(x => x.isCustom);
    if (existIdx >= 0) {{ CASES[existIdx] = liveObj; loadCase(existIdx); }}
    else {{ CASES.push(liveObj); loadCase(CASES.length - 1); }}
  }},
  onLiveFrame: (partialSvg, lsh, ltx, inDefs) => {{
    const mount = document.getElementById('svgMount');
    if (!mount) return;
    const liveSvg = parseSvgSafe(partialSvg);
    const cur = CASES[curIdx] || {{}};
    if (!liveSvg.getAttribute('width') && cur.width) liveSvg.setAttribute('width', String(cur.width));
    if (!liveSvg.getAttribute('height') && cur.height) liveSvg.setAttribute('height', String(cur.height));
    masterSvg = liveSvg;
    mount.innerHTML = '';
    mount.appendChild(masterSvg);
    if (inDefs) {{
      // Auto-frame <defs> templates big & centered so user sees every stroke live while building reusable parts!
      try {{
        const bb = masterSvg.getBBox();
        if (bb && bb.width > 1 && bb.height > 1) {{
          const pad = Math.max(12, Math.max(bb.width, bb.height) * 0.12);
          masterSvg.setAttribute('viewBox', `${{r2(bb.x - pad)}} ${{r2(bb.y - pad)}} ${{r2(bb.width + pad * 2)}} ${{r2(bb.height + pad * 2)}}`);
        }}
      }} catch {{}}
    }}
    const pt = document.getElementById('svgPaneTitle');
    if (pt) {{
      pt.innerHTML = inDefs
        ? `<span class="live-pulse-dot"></span>BAUTEIL-VORLAGEN (&lt;defs&gt;) · ${{lsh}} Shapes · Gesamtblatt folgt …`
        : `<span class="live-pulse-dot"></span>ZEICHNET LIVE · ${{lsh}} Shapes · ${{ltx}} &lt;text&gt;`;
    }}
    const lc = document.getElementById('layerCnt'); if (lc) lc.textContent = String(lsh);
    const tc = document.getElementById('txtCnt'); if (tc) tc.textContent = String(ltx);
    zoom = 1; baseFitW = 0;
    requestAnimationFrame(() => {{ applyZoom(); drawRulers(); }});
  }}
}});
document.getElementById('btnResetAll').addEventListener('click', () => {{ loadCase(curIdx); showToast('Original-Output wiederhergestellt'); }});
document.getElementById('btnDl').addEventListener('click', () => {{
  const blob = new Blob([getSvgStr()], {{ type: 'image/svg+xml;charset=utf-8' }});
  const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = CASES[curIdx].id + '-edited.svg'; a.click();
  showToast('SVG heruntergeladen'); setTimeout(() => URL.revokeObjectURL(a.href), 1500);
}});
loadCase(curIdx);
{pwa_sw_js}
</script>
</body></html>'''


def build_gex45_module() -> str:
    js_core = (
        SHARED_JS_CORE
        .replace("__DEMO_PICK_CARD__", "")
        .replace("__PH_ICONS_JSON__", json.dumps(PH_ICONS, ensure_ascii=False))
    )
    html_tpl = f'''<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#080e1a">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="SVG-Studio">
<title>Unlimited-SVG Vektor-Editor · __TITLE__</title>
<link rel="manifest" href="/manifest.webmanifest">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">
<link rel="apple-touch-icon" sizes="192x192" href="/icon-192.png">
<style>{SHARED_CSS}</style>
</head>
<body>
<div class="app">
  <header class="topbar">
    <div class="top-left">
      <div class="brand">
        <span class="dot"></span>
        <span class="btitle" id="topTitle">__TITLE__</span>
        <span class="bsub-pill">GEX45 · BAIDU UNLIMITED-SVG</span>
      </div>
    </div>
    <div class="top-right">
      <button type="button" class="btn upload" id="btnOpenCrop" title="Bild oder PDF (auch Bild-PDFs) hochladen, zuschneiden &amp; vektorisieren">{ph_svg("upload", 14, "ph-duotone")}<span>Bild / PDF</span></button>
      <button type="button" class="btn dl-svg" id="btnDl" title="SVG herunterladen">{ph_svg("download", 14)}<span>SVG</span></button>
      <button type="button" class="btn toggle-insp active" id="btnToggleSidebar" aria-expanded="true" title="Inspektor ein-/ausblenden">{ph_svg("sidebar", 14)}<span>Inspektor</span></button>
    </div>
  </header>
  <div class="workbar">
    <div class="tgroup">{WORKBAR_LEFT_HTML}</div>
    <div class="meta-strip" id="metaPills">
      <span class="pill ok" title="__GPU__ · Peak VRAM __VRAM__ GB · Temp __TEMP__ · ViewBox: __CROP_LBL__ · IDs: __IDS_FIXED__">__WALL_S__ s · __TPS__ t/s · __SHAPES__ Shapes · __TEXTS_N__ Text</span>
      <span class="pill" title="Upload wird nach der Konvertierung sofort gelöscht (0 Bytes gespeichert)">{ph_svg("lock", 12)}<span>Session-only</span></span>
    </div>
  </div>
  <div class="live-draw-bar" id="liveDrawBar" role="status">
    <div class="ld-left">
      <span class="gpu-spin"></span>
      <span class="ld-phase" id="ldPhase">DeepSeek-OCR zeichnet live …</span>
      <span class="ld-stream" id="ldStream">Warte auf erste SVG-Striche …</span>
    </div>
    <div class="ld-right">
      <span class="ld-kpi acc" id="ldShapes">0 Shapes · 0 &lt;text&gt;</span>
      <span class="ld-kpi" id="ldTok">Tok: 0</span>
      <span class="ld-kpi" id="ldTps">0,0 t/s</span>
      <span class="ld-kpi" id="ldTime">0,0 s</span>
      <div class="ld-bar-wrap"><div class="ld-bar-fill" id="ldBarFill"></div></div>
      <button type="button" class="btn sm danger" id="btnCancelLive" style="display:none;min-width:96px" title="Aktuellen GPU-Lauf sofort abbrechen">{ph_svg("stop", 12)}<span>Abbrechen</span></button>
      <button type="button" class="btn sm icon" id="btnDismissLiveBar" title="Leiste ausblenden" aria-label="Leiste ausblenden">{ph_svg("x", 13)}</button>
    </div>
  </div>
  <div class="repair-bar __NOTICE_CLASS__" id="repairNotice" role="status">
    <span id="repairNoticeTxt" class="inline-ic-row">{ph_svg("info", 14, "ph-duotone")}<span>__NOTICE_TEXT__</span></span>
    <button type="button" class="btn sm" id="btnDismissRepair">{ph_svg("x", 13)}<span>Ausblenden</span></button>
  </div>
  <div class="main">
    <div class="canvas-area" id="canvasArea"></div>
    {SIDEBAR_HTML}
  </div>
</div>
{CROP_MODAL_HTML}
<script>
window.__GEX45_DIRECT__ = __DIRECT_FLAG__;
let ORIG_URI = __ORIG_JSON__;
let INITIAL_SVG = __SVG_JSON__;
let DL_NAME = __DL_JSON__;
{js_core}

function renderView() {{
  const area = document.getElementById('canvasArea');
  area.innerHTML = '';
  area.classList.toggle('wireframe', wire);
  const paneLbl = liveDrawingActive ? 'LIVE …' : (mode === 'split' ? 'SVG' : 'GEX45 SVG-EDITOR');
  if (mode === 'split') {{
    const sp = document.createElement('div'); sp.className = 'split';
    sp.innerHTML = buildOrigPaneHtml(ORIG_URI, 'Input') + buildSvgPaneHtml(paneLbl);
    area.appendChild(sp);
    document.getElementById('svgMount').appendChild(masterSvg);
    wireOrigPane(); wireZoomControls(); wireCrudButtons(); wireStageInteractions(); applyZoom(); applyOrigZoom();
  }} else if (mode === 'editor') {{
    const sg = document.createElement('div'); sg.className = 'single';
    sg.innerHTML = buildSvgPaneHtml(paneLbl);
    area.appendChild(sg);
    document.getElementById('svgMount').appendChild(masterSvg);
    wireZoomControls(); wireCrudButtons(); wireStageInteractions(); applyZoom();
  }} else if (mode === 'curtain') {{
    const cw = document.createElement('div'); cw.className = 'curtain-wrap';
    cw.innerHTML = `
      <span class="curtain-tag" style="left:14px;background:#0F172A;color:#fff">ORIGINAL</span>
      <span class="curtain-tag" style="right:14px;background:#065F46;color:#6EE7B7">UNLIMITED-SVG</span>
      <div class="curtain-layer" id="svgMount"></div>
      <div class="curtain-layer curtain-top" id="cTop"><img src="${{ORIG_URI}}" alt="Original"></div>
      <div class="curtain-line" id="cLine"></div>
      <input type="range" min="0" max="100" value="50" class="curtain-slider" id="cRange">`;
    area.appendChild(cw);
    document.getElementById('svgMount').appendChild(masterSvg);
    document.getElementById('cRange').addEventListener('input', e => {{
      const v = e.target.value;
      document.getElementById('cTop').style.clipPath = 'inset(0 ' + (100 - v) + '% 0 0)';
      document.getElementById('cLine').style.left = v + '%';
    }});
  }} else {{
    const pre = document.createElement('pre'); pre.className = 'code-pane'; pre.textContent = getSvgStr();
    area.appendChild(pre);
  }}
  applyBuild();
  requestAnimationFrame(() => {{ renderGizmo(); drawRulers(); }});
}}

function initSvg() {{
  selectedEls = []; userGuides = []; buildPct = 100; zoom = 1; baseFitW = 0; origZoom = 1; origBaseFitW = 0; undoStack = []; redoStack = [];
  document.getElementById('rngBuild').value = '100';
  masterSvg = parseSvgSafe(INITIAL_SVG);
  ensureUiLayer(); indexSvgNodes();
  masterSvg.addEventListener('pointerdown', onSvgPointerDown);
  masterSvg.addEventListener('dblclick', onSvgDblClick);
  renderView(); renderInspector(); renderLayerList(); renderTextList(); pushHistory();
  resetAiPanelForCase(null);
  resetVisualCheckState();
}}

wireSharedToolbar();
document.getElementById('btnDismissRepair')?.addEventListener('click', () => {{
  document.getElementById('repairNotice')?.classList.remove('active');
}});
document.getElementById('btnDismissLiveBar')?.addEventListener('click', () => {{
  document.getElementById('liveDrawBar')?.classList.remove('active', 'error');
}});
wireCropModal(res => {{
  liveDrawingActive = false;
  ORIG_URI = res.origUri;
  INITIAL_SVG = res.svg;
  DL_NAME = res.filename.replace(/\.[^.]+$/, '') + '.svg';
  document.getElementById('topTitle').textContent = res.filename;
  const rb = document.getElementById('repairNotice');
  const rt = document.getElementById('repairNoticeTxt');
  if (rb && rt) {{
    if (res.notice) {{
      const isOk = res.notice.startsWith('✓') && !res.truncated;
      const cleanNotice = res.notice.replace(/^✓\s*/, '');
      rt.innerHTML = (isOk ? phIcon('check', 14) : phIcon('info', 14, 'ph-duotone')) + '<span>' + escHtml(cleanNotice) + '</span>';
      rb.classList.add('active');
      rb.classList.toggle('success', isOk);
    }} else {{
      rb.classList.remove('active', 'success');
    }}
  }}
  if (res.wall_s) {{
    document.getElementById('metaPills').innerHTML = `
      <span class="pill ok" title="Peak VRAM ${{Number(res.peak_vram_gb||0).toFixed(2).replace('.',',')}} GB · ${{res.tokens}} Tokens · Temp ${{Number(res.temp||0).toFixed(1).replace('.',',')}}">${{Number(res.wall_s).toFixed(1).replace('.',',')}} s · ${{Number(res.tok_per_s||0).toFixed(0)}} t/s · ${{res.shapes}} Shapes · ${{res.texts||0}} Text</span>
      <span class="pill">${{phIcon('lock', 12)}}<span>Session-only</span></span>`;
  }}
  initSvg();
  setSidebarOpen(true, false);
}}, {{
  onLiveStart: info => {{
    liveDrawingActive = true;
    mode = 'split';
    document.querySelectorAll('[data-mode]').forEach(b => b.classList.toggle('active', b.dataset.mode === 'split'));
    setSidebarOpen(false, false);
    ORIG_URI = info.origUri;
    INITIAL_SVG = `<svg xmlns="http://www.w3.org/2000/svg" width="${{info.width}}" height="${{info.height}}" viewBox="0 0 ${{info.width}} ${{info.height}}"><rect width="100%" height="100%" fill="#ffffff"/></svg>`;
    initSvg();
  }},
  onLiveFrame: (partialSvg, lsh, ltx, inDefs) => {{
    const mount = document.getElementById('svgMount');
    if (!mount) return;
    masterSvg = parseSvgSafe(partialSvg);
    mount.innerHTML = '';
    mount.appendChild(masterSvg);
    if (inDefs) {{
      try {{
        const bb = masterSvg.getBBox();
        if (bb && bb.width > 1 && bb.height > 1) {{
          const pad = Math.max(12, Math.max(bb.width, bb.height) * 0.12);
          masterSvg.setAttribute('viewBox', `${{r2(bb.x - pad)}} ${{r2(bb.y - pad)}} ${{r2(bb.width + pad * 2)}} ${{r2(bb.height + pad * 2)}}`);
        }}
      }} catch {{}}
    }}
    const pt = document.getElementById('svgPaneTitle');
    if (pt) {{
      pt.innerHTML = inDefs
        ? `<span class="live-pulse-dot"></span>BAUTEIL-VORLAGEN (&lt;defs&gt;) · ${{lsh}} Shapes · Gesamtblatt folgt …`
        : `<span class="live-pulse-dot"></span>ZEICHNET LIVE · ${{lsh}} Shapes · ${{ltx}} &lt;text&gt;`;
    }}
    zoom = 1; baseFitW = 0;
    requestAnimationFrame(() => {{ applyZoom(); drawRulers(); }});
  }}
}});
if (window.__GEX45_DIRECT__ && __AUTO_OPEN_CROP__) {{ openCropModal(); }}
document.getElementById('btnResetAll').addEventListener('click', () => {{ initSvg(); showToast('Original-Output wiederhergestellt'); }});
document.getElementById('btnDl').addEventListener('click', () => {{
  const blob = new Blob([getSvgStr()], {{ type: 'image/svg+xml;charset=utf-8' }});
  const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = DL_NAME; a.click();
  showToast('SVG heruntergeladen'); setTimeout(() => URL.revokeObjectURL(a.href), 1500);
}});
initSvg();
if ('serviceWorker' in navigator && window.isSecureContext && location.protocol.startsWith('http')) {{
  window.addEventListener('load', () => {{
    navigator.serviceWorker.register('/sw.js', {{ scope: '/' }}).catch(() => {{}});
  }});
}}
</script>
</body></html>'''

    return (
        '"""Self-contained interactive HTML5 Unlimited-SVG Pro Vector Studio (GEX45 cdbLAB)."""\n'
        'import html as _h\n'
        'import json\n\n'
        '_TEMPLATE = ' + repr(html_tpl) + '\n\n'
        'def render_studio_html(orig_data_uri: str, svg_code: str, meta: dict, filename: str = "zeichnung.svg", direct: bool = False, auto_open_crop: bool = False) -> str:\n'
        '    title = _h.escape(meta.get("filename") or filename)\n'
        '    gpu = _h.escape(str(meta.get("gpu", "NVIDIA RTX PRO 4000 Blackwell")))\n'
        '    wall_s = f"{float(meta.get(\'wall_s\', 0)):.1f}".replace(".", ",")\n'
        '    tokens = int(meta.get("tokens", 0))\n'
        '    tps = f"{float(meta.get(\'tok_per_s\', 0)):.1f}".replace(".", ",")\n'
        '    vram = f"{float(meta.get(\'peak_vram_gb\', 0)):.2f}".replace(".", ",")\n'
        '    shapes = int(meta.get("shapes", 0))\n'
        '    texts_n = int(meta.get("texts_count", 0))\n'
        '    ids_fixed = int(meta.get("ids_fixed", 0))\n'
        '    cropped = bool(meta.get("viewbox_cropped", False))\n'
        '    temp = f"{float(meta.get(\'temperature\', 0)):.1f}".replace(".", ",")\n'
        '    dl_name = filename if filename.endswith(".svg") else (filename.rsplit(".", 1)[0] + ".svg")\n'
        '    notice_raw = str(meta.get("notice") or "").strip()\n'
        '    repls = {\n'
        '        "__TITLE__": title,\n'
        '        "__GPU__": gpu,\n'
        '        "__WALL_S__": wall_s,\n'
        '        "__TOKENS__": str(tokens),\n'
        '        "__TPS__": tps,\n'
        '        "__VRAM__": vram,\n'
        '        "__TEMP__": temp,\n'
        '        "__SHAPES__": str(shapes),\n'
        '        "__TEXTS_N__": str(texts_n),\n'
        '        "__CROP_LBL__": "zugeschnitten ✓" if cropped else "original",\n'
        '        "__IDS_FIXED__": str(ids_fixed),\n'
        '        "__NOTICE_CLASS__": "active" if notice_raw else "",\n'
        '        "__NOTICE_TEXT__": _h.escape(notice_raw) if notice_raw else "",\n'
        '        "__ORIG_JSON__": json.dumps(orig_data_uri).replace("</", "<\\\\/"),\n'
        '        "__SVG_JSON__": json.dumps(svg_code).replace("</", "<\\\\/"),\n'
        '        "__DL_JSON__": json.dumps(dl_name),\n'
        '        "__DIRECT_FLAG__": "true" if direct else "false",\n'
        '        "__AUTO_OPEN_CROP__": "true" if auto_open_crop else "false",\n'
        '    }\n'
        '    out = _TEMPLATE\n'
        '    for k, v in repls.items():\n'
        '        out = out.replace(k, v)\n'
        '    return out\n'
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases-json", default="", help="Optional JSON file overriding the embedded CASES array")
    ap.add_argument("--emit-gex45", default="", help="Optional path to emit studio_html.py for GEX45")
    ap.add_argument("--emit-direct-html", default="", help="Optional path to emit full multi-example direct_studio.html for GEX45")
    ap.add_argument("--emit-public-lab-html", default="", help="Optional path to emit public cdbLAB Live-GPU studio.html")
    args = ap.parse_args()

    if args.cases_json:
        cases_data = json.loads(Path(args.cases_json).read_text(encoding="utf-8"))
        cases_js = json.dumps(cases_data, ensure_ascii=False).replace("</", "<\\/")
    else:
        src = TARGET_DEMO.read_text(encoding="utf-8")
        m = re.search(r"const CASES = (\[.*?\]);", src, re.S)
        if not m:
            raise RuntimeError("Could not find CASES JSON payload in existing HTML!")
        cases_js = m.group(1)
    demo_out = build_demo_html(cases_js, direct=False, public_lab_api="")
    TARGET_DEMO.write_text(demo_out, encoding="utf-8")
    print(f"Wrote {TARGET_DEMO} ({len(demo_out):,} bytes)")

    if args.emit_direct_html:
        dp = Path(args.emit_direct_html)
        direct_out = build_demo_html(cases_js, direct=True, public_lab_api="")
        dp.write_text(direct_out, encoding="utf-8")
        print(f"Wrote Direct GEX45 Studio {dp} ({len(direct_out):,} bytes)")

    if args.emit_public_lab_html:
        pp = Path(args.emit_public_lab_html)
        pub_out = build_demo_html(cases_js, direct=False, public_lab_api="https://cdblab.de/public-svg-demo")
        pp.write_text(pub_out, encoding="utf-8")
        print(f"Wrote Public cdbLAB Live-GPU Studio {pp} ({len(pub_out):,} bytes)")

    if args.emit_gex45:
        p = Path(args.emit_gex45)
        mod = build_gex45_module()
        p.write_text(mod, encoding="utf-8")
        print(f"Wrote GEX45 module {p} ({len(mod):,} bytes)")


if __name__ == "__main__":
    main()
