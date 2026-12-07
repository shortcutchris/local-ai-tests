#!/usr/bin/env python3
"""Rebuild docs/demos/v2/unlimited-svg-gex45.html with full interactive SVG vector editing:
- Click any shape, <use>, <text>, or semantic <g> group directly on the canvas
- Drag to move, 8-handle bounding box to scale (proportional or free), top handle to rotate
- Live Inspector for X/Y, Scale, Rotation, Fill, Stroke, Stroke-Width, Opacity, Text & Font
- Duplicate (Cmd/Ctrl+D), Bring Front / Send Back, Reset, Delete (Del/Backspace), Undo/Redo (Cmd/Ctrl+Z)
- Layers/Elements explorer + OCR Text list + Dedicated full-width SVG-Editor mode + Zoom
- Clean standards-compliant SVG export (strips editor gizmo & helper attrs automatically)
"""
from pathlib import Path
import re

REPO = Path("/Users/zeigewasgmbh/Developer/local-ai-tests")
TARGET = REPO / "docs/demos/v2/unlimited-svg-gex45.html"

src = TARGET.read_text(encoding="utf-8")
m = re.search(r"const CASES = (\[.*?\]);", src, re.S)
if not m:
    raise RuntimeError("Could not find CASES JSON payload in existing HTML!")
CASES_JS = m.group(1)

TEMPLATE = r'''<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Unlimited-SVG · Interaktiver Vektor-Editor &amp; GEX45 Local-AI-Test</title>
<style>
:root {
  --bg:#080E1A; --surface:#101829; --surface2:#172238; --border:#253452;
  --accent:#FFAA3A; --red:#E63946; --green:#10B981; --blue:#38BDF8;
  --text:#F1F5F9; --muted:#94A3B8;
  --font:Inter,system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;
  --mono:"JetBrains Mono",ui-monospace,SFMono-Regular,Menlo,monospace;
  color-scheme: dark;
}
*{box-sizing:border-box}
html,body{margin:0;padding:0;height:100%;background:var(--bg);color:var(--text);font-family:var(--font);overflow:hidden}
.app{display:flex;flex-direction:column;height:100vh}

/* Top bar */
.topbar{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;padding:9px 16px;background:var(--surface);border-bottom:1px solid var(--border)}
.brand{display:flex;align-items:center;gap:10px;min-width:0}
.dot{width:10px;height:10px;border-radius:50%;background:var(--green);box-shadow:0 0 10px var(--green);flex:none}
.bsub{font-family:var(--mono);font-size:10.5px;color:var(--accent);text-transform:uppercase;letter-spacing:.08em;font-weight:700}
.btitle{font-weight:800;font-size:14.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pills{display:flex;flex-wrap:wrap;gap:6px;font-family:var(--mono);font-size:11px;font-variant-numeric:tabular-nums}
.pill{padding:4px 9px;border-radius:999px;background:rgba(255,255,255,.05);border:1px solid var(--border);color:#CBD5E1;white-space:nowrap}
.pill.ok{background:rgba(16,185,129,.14);border-color:rgba(16,185,129,.4);color:#34D399}
.pill.acc{background:rgba(255,170,58,.14);border-color:rgba(255,170,58,.4);color:#FFCA7A}

/* Action / Case bar */
.casebar{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;padding:7px 16px;background:#0C1322;border-bottom:1px solid var(--border)}
.tgroup{display:flex;align-items:center;gap:6px;flex-wrap:wrap}
.sep{width:1px;height:20px;background:var(--border);margin:0 2px}
.btn{appearance:none;border:1px solid var(--border);background:var(--surface2);color:#E2E8F0;font-family:var(--font);font-size:12px;font-weight:600;height:32px;padding:0 10px;border-radius:8px;cursor:pointer;white-space:nowrap;display:inline-flex;align-items:center;justify-content:center;gap:5px;font-variant-numeric:tabular-nums;transition:border-color .12s,background .12s,color .12s}
.btn:hover:not(:disabled){border-color:var(--accent);color:#fff}
.btn:disabled{opacity:.4;cursor:not-allowed}
.btn.active{background:var(--accent);border-color:var(--accent);color:#08101E;font-weight:700}
.btn.case-btn.active{background:var(--red);border-color:var(--red);color:#fff}
.btn.primary{background:var(--green);border-color:var(--green);color:#04281B;font-weight:700;min-width:138px}
.btn.danger{border-color:rgba(230,57,70,.45);color:#FCA5A5}
.btn.danger:hover:not(:disabled){background:rgba(230,57,70,.16);border-color:var(--red);color:#fff}
.btn.wire{min-width:108px}
.btn.play{min-width:90px}
.btn.copy{min-width:108px}
.btn.icon{min-width:32px;padding:0 8px}
.btn.sm{height:28px;font-size:11.5px;padding:0 8px;border-radius:6px}
.range{accent-color:var(--accent);width:90px;cursor:pointer}

/* Main workspace */
.main{flex:1;min-height:0;display:grid;grid-template-columns:1fr 332px}
@media(max-width:1020px){
  html,body{overflow:auto}
  .app{height:auto;min-height:100vh}
  .main{grid-template-columns:1fr;min-height:70vh}
  .sidebar{border-left:0;border-top:1px solid var(--border);max-height:520px}
}
.canvas-area{position:relative;overflow:hidden;background:#0A101D;padding:12px;display:flex;align-items:center;justify-content:center;min-height:0}
.split{display:grid;grid-template-columns:1fr 1fr;gap:12px;width:100%;height:100%;min-height:360px}
.single{display:flex;width:100%;height:100%;min-height:360px}
.pane{background:var(--surface);border:1px solid var(--border);border-radius:12px;display:flex;flex-direction:column;overflow:hidden;min-height:0;flex:1}
.pane.svg-pane{border-color:rgba(16,185,129,.45)}
.phead{padding:6px 11px;background:var(--surface2);border-bottom:1px solid var(--border);display:flex;justify-content:space-between;align-items:center;gap:8px;font-family:var(--mono);font-size:11px;color:var(--muted);flex-wrap:wrap}
.phead-controls{display:flex;align-items:center;gap:4px}
.zbtn{appearance:none;border:1px solid var(--border);background:#0C1322;color:#E2E8F0;font-family:var(--mono);font-size:11px;height:24px;min-width:26px;padding:0 6px;border-radius:6px;cursor:pointer;display:inline-flex;align-items:center;justify-content:center;font-variant-numeric:tabular-nums}
.zbtn:hover{border-color:var(--accent);color:#fff}
.zbtn.zpct{min-width:48px}

.stage{flex:1;min-height:0;overflow:auto;background:#fff;background-image:radial-gradient(rgba(15,23,42,.09) 1px,transparent 1px);background-size:16px 16px;display:flex;padding:14px;position:relative;user-select:none;-webkit-user-select:none}
.stage-inner{margin:auto;display:flex;align-items:center;justify-content:center}
.stage-inner img{max-width:100%;max-height:calc(100vh - 210px);width:auto;height:auto;display:block;pointer-events:none}
.stage-inner svg{max-width:100%;max-height:calc(100vh - 210px);width:auto;height:auto;display:block;overflow:visible;touch-action:none}
.single .stage-inner svg{max-height:calc(100vh - 195px)}

/* Curtain */
.curtain-wrap{position:relative;width:100%;height:100%;background:#fff;border-radius:12px;overflow:hidden;border:1.5px solid var(--border);display:flex;align-items:center;justify-content:center}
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
svg text.sel-text{outline:none}

/* Code view */
.code-pane{width:100%;height:100%;background:#0B1220;border:1px solid var(--border);border-radius:12px;padding:14px 16px;overflow:auto;font-family:var(--mono);font-size:12px;line-height:1.55;color:#BAE6FD;white-space:pre-wrap;word-break:break-word}

/* Floating hint / toast */
.canvas-toast{position:absolute;bottom:20px;left:50%;transform:translateX(-50%) translateY(10px);background:rgba(8,14,26,.94);color:#F8FAFC;border:1px solid rgba(255,170,58,.55);padding:6px 13px;border-radius:999px;font-family:var(--mono);font-size:11.5px;pointer-events:none;opacity:0;transition:opacity .16s,transform .16s;z-index:20;box-shadow:0 8px 24px rgba(0,0,0,.45)}
.canvas-toast.show{opacity:1;transform:translateX(-50%) translateY(0)}

/* Sidebar */
.sidebar{background:var(--surface);border-left:1px solid var(--border);display:flex;flex-direction:column;min-height:0}
.stabs{display:grid;grid-template-columns:repeat(3,1fr);gap:4px;padding:8px 10px;background:#0C1322;border-bottom:1px solid var(--border)}
.stab{appearance:none;border:1px solid transparent;background:transparent;color:var(--muted);font-family:var(--font);font-size:12px;font-weight:700;height:30px;border-radius:7px;cursor:pointer;white-space:nowrap;display:inline-flex;align-items:center;justify-content:center;gap:4px;font-variant-numeric:tabular-nums}
.stab:hover{color:#fff;background:rgba(255,255,255,.04)}
.stab.active{background:var(--surface2);border-color:var(--border);color:var(--accent)}
.stab .cnt{font-family:var(--mono);font-size:10.5px;opacity:.8}

.spanel{flex:1;min-height:0;display:none;flex-direction:column}
.spanel.active{display:flex}

/* Inspector Panel */
.insp-scroll{flex:1;overflow-y:auto;padding:12px;display:flex;flex-direction:column;gap:10px}
.empty-card{background:#0C1322;border:1px dashed var(--border);border-radius:10px;padding:14px 12px;display:flex;flex-direction:column;gap:8px}
.empty-card h4{margin:0;font-size:13px;color:#fff}
.empty-card p{margin:0;font-size:12px;color:var(--muted);line-height:1.45}
.tip-list{margin:4px 0 0;padding:0;list-style:none;display:flex;flex-direction:column;gap:6px;font-size:11.5px;color:#CBD5E1}
.tip-list li{display:flex;align-items:flex-start;gap:7px}
.tip-badge{font-family:var(--mono);font-size:10px;padding:1px 6px;border-radius:5px;background:rgba(255,170,58,.14);border:1px solid rgba(255,170,58,.35);color:#FFCA7A;flex:none;margin-top:1px}

.sec{background:#0C1322;border:1px solid var(--border);border-radius:10px;padding:10px;display:flex;flex-direction:column;gap:8px}
.sec-head{display:flex;align-items:center;justify-content:space-between;gap:6px}
.sec-title{font-family:var(--mono);font-size:10.5px;font-weight:700;text-transform:uppercase;letter-spacing:.07em;color:var(--accent)}
.sel-badge{display:inline-flex;align-items:center;gap:6px;font-family:var(--mono);font-size:11.5px;font-weight:700;color:#fff;max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.sel-tag{padding:2px 6px;border-radius:5px;background:rgba(230,57,70,.2);border:1px solid rgba(230,57,70,.5);color:#FDA4AF;font-size:10.5px}
.sel-parent{font-family:var(--mono);font-size:10.5px;color:var(--muted);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}

.grid2{display:grid;grid-template-columns:1fr 1fr;gap:7px}
.field{display:flex;flex-direction:column;gap:3px;min-width:0}
.field label{font-family:var(--mono);font-size:10.5px;color:var(--muted);display:flex;justify-content:space-between;align-items:center}
.finp{width:100%;height:30px;padding:0 8px;border-radius:6px;border:1px solid var(--border);background:var(--surface);color:#fff;font-family:var(--mono);font-size:12px;font-variant-numeric:tabular-nums}
.finp.text-inp{font-family:var(--font);font-size:12.5px}
.finp:focus{outline:none;border-color:var(--accent)}
.color-row{display:flex;align-items:center;gap:6px}
.color-pick{width:32px;height:30px;padding:2px;border-radius:6px;border:1px solid var(--border);background:var(--surface);cursor:pointer;flex:none}
.range-full{width:100%;accent-color:var(--accent);cursor:pointer;margin:0}
.act-grid{display:grid;grid-template-columns:1fr 1fr;gap:6px}
.lock-btn{min-width:100%;justify-content:center}

/* Search & Lists */
.shead{padding:10px 12px;border-bottom:1px solid var(--border);display:flex;flex-direction:column;gap:7px}
.shead p{margin:0;font-size:11.5px;color:var(--muted);line-height:1.35}
.search-wrap{position:relative}
.search-in{width:100%;height:32px;padding:0 28px 0 10px;border-radius:8px;border:1px solid var(--border);background:#0B1220;color:var(--text);font-size:12px}
.search-in:focus{outline:none;border-color:var(--accent)}
.search-clear{position:absolute;right:5px;top:50%;transform:translateY(-50%);width:22px;height:22px;border:0;border-radius:50%;background:transparent;color:var(--muted);cursor:pointer;font-size:14px;display:none;align-items:center;justify-content:center}
.search-clear.vis{display:inline-flex}
.tlist{flex:1;overflow-y:auto;padding:8px 10px;display:flex;flex-direction:column;gap:6px}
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
</style>
</head>
<body>
<div class="app">
  <header class="topbar">
    <div class="brand"><span class="dot"></span><div>
      <div class="bsub">CH. LOCAL AI · EIGENER TEST AUF GEX45 (RTX PRO 4000 BLACKWELL · 24 GB) · INTERAKTIVER SVG-EDITOR</div>
      <div class="btitle" id="topTitle">Baidu Unlimited-SVG · Live-Test im cdbLAB</div>
    </div></div>
    <div class="pills" id="metaPills"></div>
  </header>

  <div class="casebar">
    <div class="tgroup" id="caseBtns"></div>
    <div class="tgroup">
      <button type="button" class="btn active" data-mode="split">Nebeneinander</button>
      <button type="button" class="btn" data-mode="editor">SVG-Editor</button>
      <button type="button" class="btn" data-mode="curtain">Vorher / Nachher</button>
      <button type="button" class="btn" data-mode="code">SVG-Code</button>
      <span class="sep"></span>
      <button type="button" class="btn icon" id="btnUndo" title="Rückgängig (⌘Z)" disabled>↶</button>
      <button type="button" class="btn icon" id="btnRedo" title="Wiederholen (⇧⌘Z)" disabled>↷</button>
      <button type="button" class="btn" id="btnResetAll" title="Zeichnung auf Original-GEX45-Output zurücksetzen">Reset</button>
      <span class="sep"></span>
      <button type="button" class="btn wire" id="btnWire">Konturen: Aus</button>
      <button type="button" class="btn play" id="btnPlay">▶ Aufbau</button>
      <input type="range" class="range" id="rngBuild" min="0" max="100" value="100" title="Vektor-Aufbau simulieren">
      <button type="button" class="btn copy" id="btnCopy">SVG kopieren</button>
      <button type="button" class="btn primary" id="btnDl">SVG herunterladen</button>
    </div>
  </div>

  <div class="main">
    <div class="canvas-area" id="canvasArea"></div>
    <aside class="sidebar">
      <div class="stabs">
        <button type="button" class="stab active" data-stab="inspector">Inspektor</button>
        <button type="button" class="stab" data-stab="layers">Elemente <span class="cnt" id="layerCnt">0</span></button>
        <button type="button" class="stab" data-stab="texts">Texte <span class="cnt" id="txtCnt">0</span></button>
      </div>

      <!-- TAB 1: INSPEKTOR -->
      <div class="spanel active" id="panel-inspector">
        <div class="insp-scroll" id="inspectorBody"></div>
      </div>

      <!-- TAB 2: ELEMENTE / EBENEN -->
      <div class="spanel" id="panel-layers">
        <div class="shead">
          <p>Jedes einzelne SVG-Element <strong>und</strong> jede semantische Gruppe (&lt;g&gt;) anklicken, ausblenden oder direkt verschieben &amp; skalieren.</p>
          <div class="search-wrap">
            <input type="text" class="search-in" id="layerSearch" placeholder="Gruppe, Tag oder Farbe filtern …">
            <button type="button" class="search-clear" id="layerClear" aria-label="Suche leeren">×</button>
          </div>
        </div>
        <div class="tlist" id="layerList"></div>
      </div>

      <!-- TAB 3: TEXTE -->
      <div class="spanel" id="panel-texts">
        <div class="shead">
          <p>Alle &lt;text&gt;-Elemente direkt editierbar (z. B. OCR-Tippfehler „Workstatt“ → „Werkstatt“).</p>
          <div class="search-wrap">
            <input type="text" class="search-in" id="txtSearch" placeholder="Texte filtern …">
            <button type="button" class="search-clear" id="txtClear" aria-label="Suche leeren">×</button>
          </div>
        </div>
        <div class="tlist" id="txtList"></div>
      </div>
    </aside>
  </div>
</div>

<script>
const CASES = __CASES_JSON__;

const SVG_NS = 'http://www.w3.org/2000/svg';
const SHAPE_SEL = 'path,rect,circle,ellipse,polygon,polyline,line,use,text';

let curIdx = 1; // Default: Büro-Grundriss
let mode = 'split';
let activeTab = 'inspector';
let wire = false;
let buildPct = 100;
let playTimer = null;
let zoom = 1;
let lockAspect = true;

let masterSvg = null;
let uiLayer = null;
let selectedEl = null;
let textNodes = [];
let allEditable = [];

let undoStack = [];
let redoStack = [];
let dragOp = null;
let toastTimer = null;

// --- Utility helpers ---
const r2 = n => Math.round(n * 100) / 100;
const r3 = n => Math.round(n * 1000) / 1000;
const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));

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
  toastTimer = setTimeout(() => el.classList.remove('show'), 1700);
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
    if (tag === 'defs' || tag === 'clippath' || tag === 'mask' || tag === 'pattern' || tag === 'marker') return true;
    if (cur.getAttribute && cur.getAttribute('data-studio-ui') === '1') return true;
    cur = cur.parentNode;
  }
  return false;
}

function isBackgroundEl(el) {
  let cur = el;
  while (cur && cur !== masterSvg) {
    if ((cur.getAttribute && cur.getAttribute('id') === 'background')) return true;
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

// --- Element Transform State (stored in data-st while editing, stripped on clean export!) ---
function ensureElState(el) {
  const raw = el.getAttribute('data-st');
  if (raw) {
    try { return JSON.parse(raw); } catch {}
  }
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
      bx0 = Math.min(...pts.map(p => p.x));
      bx1 = Math.max(...pts.map(p => p.x));
      by0 = Math.min(...pts.map(p => p.y));
      by1 = Math.max(...pts.map(p => p.y));
    } else {
      bx0 = bb.x; by0 = bb.y; bx1 = bb.x + bb.width; by1 = bb.y + bb.height;
    }
  } catch {}
  const hw = Math.max(4, (bx1 - bx0) / 2);
  const hh = Math.max(4, (by1 - by0) / 2);
  const cx = (bx0 + bx1) / 2;
  const cy = (by0 + by1) / 2;
  const st = { tx: 0, ty: 0, sx: 1, sy: 1, rot: 0, cx: r2(cx), cy: r2(cy), hw: r2(hw), hh: r2(hh), baseTf };
  if (masterSvg && masterSvg.isConnected) el.setAttribute('data-st', JSON.stringify(st));
  return st;
}

function applyElState(el, st) {
  el.setAttribute('data-st', JSON.stringify(st));
  const parts = [];
  if (Math.abs(st.tx) > 0.01 || Math.abs(st.ty) > 0.01) {
    parts.push(`translate(${r2(st.tx)} ${r2(st.ty)})`);
  }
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

// --- Undo / Redo History ---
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
  selectedEl = null;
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
  const cur = undoStack.pop();
  redoStack.push(cur);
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
  if (u) u.disabled = undoStack.length <= 1;
  if (r) r.disabled = redoStack.length === 0;
}

// --- Clean SVG Export (strips UI overlay & internal helper attrs) ---
function getSvgStr() {
  const clone = masterSvg.cloneNode(true);
  clone.style.width = ''; clone.style.height = ''; clone.style.maxWidth = ''; clone.style.maxHeight = '';
  if (clone.getAttribute('style') === '') clone.removeAttribute('style');
  clone.querySelectorAll('[data-studio-ui="1"]').forEach(n => n.remove());
  clone.querySelectorAll('*').forEach(n => {
    n.removeAttribute('data-st');
    n.removeAttribute('data-editable');
    n.removeAttribute('data-eid');
    n.classList.remove('sel-text');
    if (n.getAttribute('class') === '') n.removeAttribute('class');
    if (n.style && n.style.opacity === '0' && buildPct < 100) n.style.opacity = '';
  });
  return new XMLSerializer().serializeToString(clone);
}

// --- Indexing & Tagging SVG Elements ---
function ensureUiLayer() {
  masterSvg.querySelectorAll('[data-studio-ui="1"]').forEach(n => n.remove());
  uiLayer = document.createElementNS(SVG_NS, 'g');
  uiLayer.setAttribute('data-studio-ui', '1');
  masterSvg.appendChild(uiLayer);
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

// --- Selection & Interactive Transform Gizmo ---
function selectElement(el, opts = {}) {
  selectedEl = el || null;
  if (selectedEl && (mode === 'code' || mode === 'curtain') && opts.fromList) {
    mode = 'split';
    document.querySelectorAll('[data-mode]').forEach(x => x.classList.toggle('active', x.dataset.mode === mode));
    renderView();
  }
  textNodes.forEach(n => n.classList.toggle('sel-text', n === selectedEl));
  if (selectedEl && opts.switchToInspector !== false && activeTab !== 'inspector') {
    setSidebarTab('inspector');
  }
  renderGizmo();
  renderInspector();
  highlightSidebarLists(opts.scrollList);
}

function getGizmoGeometry(el) {
  const st = ensureElState(el);
  const rad = st.rot * Math.PI / 180;
  const ux = Math.cos(rad), uy = Math.sin(rad);
  const vx = -Math.sin(rad), vy = Math.cos(rad);
  const cx = st.cx + st.tx;
  const cy = st.cy + st.ty;
  const hw = st.hw * st.sx;
  const hh = st.hh * st.sy;

  const pCtm = el.parentNode.getScreenCTM();
  const sCtm = masterSvg.getScreenCTM();
  if (!pCtm || !sCtm) return null;
  const toSvg = sCtm.inverse().multiply(pCtm);
  const pxScale = 1 / Math.max(0.001, Math.hypot(sCtm.a, sCtm.b));

  const pt = (ax, ay, extraY = 0) => {
    const px = cx + ax * hw * ux + (ay * hh + extraY) * vx;
    const py = cy + ax * hw * uy + (ay * hh + extraY) * vy;
    return svgPt(toSvg, px, py);
  };

  // Compute rotation knob offset in parent space corresponding to ~26px visually
  const parentPxScale = 1 / Math.max(0.001, Math.hypot(pCtm.a, pCtm.b));
  const rotStem = -26 * parentPxScale;

  return {
    st, cx, cy, hw, hh, ux, uy, vx, vy, pxScale, toSvg,
    corners: [pt(-1,-1), pt(1,-1), pt(1,1), pt(-1,1)],
    center: pt(0, 0),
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
  if (!uiLayer) return;
  uiLayer.innerHTML = '';
  if (!selectedEl || !masterSvg.contains(selectedEl) || mode === 'curtain' || mode === 'code') return;
  const g = getGizmoGeometry(selectedEl);
  if (!g) return;
  const s = g.pxScale;

  // Transparent move hit-box inside selection polygon so thin lines & text are easy to drag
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

  // Rotation stem + knob
  const stem = document.createElementNS(SVG_NS, 'line');
  stem.setAttribute('x1', r2(g.topMid.x)); stem.setAttribute('y1', r2(g.topMid.y));
  stem.setAttribute('x2', r2(g.rotKnob.x)); stem.setAttribute('y2', r2(g.rotKnob.y));
  stem.setAttribute('stroke', '#E63946');
  stem.setAttribute('stroke-width', r2(1.5 * s));
  stem.style.pointerEvents = 'none';
  uiLayer.appendChild(stem);

  const rKnob = document.createElementNS(SVG_NS, 'circle');
  rKnob.setAttribute('cx', r2(g.rotKnob.x));
  rKnob.setAttribute('cy', r2(g.rotKnob.y));
  rKnob.setAttribute('r', r2(5.5 * s));
  rKnob.setAttribute('fill', '#FFAA3A');
  rKnob.setAttribute('stroke', '#080E1A');
  rKnob.setAttribute('stroke-width', r2(1.6 * s));
  rKnob.setAttribute('data-gizmo', 'rotate');
  rKnob.style.cursor = 'grab';
  uiLayer.appendChild(rKnob);

  // 8 scale handles
  const hs = 8.5 * s;
  g.handles.forEach(h => {
    const rect = document.createElementNS(SVG_NS, 'rect');
    rect.setAttribute('x', r2(h.p.x - hs / 2));
    rect.setAttribute('y', r2(h.p.y - hs / 2));
    rect.setAttribute('width', r2(hs));
    rect.setAttribute('height', r2(hs));
    rect.setAttribute('rx', r2(2 * s));
    rect.setAttribute('fill', '#FFFFFF');
    rect.setAttribute('stroke', '#E63946');
    rect.setAttribute('stroke-width', r2(1.6 * s));
    rect.setAttribute('data-gizmo', 'scale');
    rect.setAttribute('data-hx', String(h.hx));
    rect.setAttribute('data-hy', String(h.hy));
    rect.style.cursor = h.cur;
    uiLayer.appendChild(rect);
  });

  // Always keep uiLayer as topmost child of masterSvg
  if (masterSvg.lastChild !== uiLayer) masterSvg.appendChild(uiLayer);
}

// --- Pointer Interaction (Move, Scale, Rotate, Click-to-Select) ---
function findTargetElement(node) {
  let cur = node;
  while (cur && cur !== masterSvg) {
    if (cur.getAttribute && cur.getAttribute('data-studio-ui') === '1') return null;
    const tag = (cur.tagName || '').toLowerCase();
    if (tag === 'tspan') { cur = cur.parentNode; continue; }
    if (cur.getAttribute && cur.getAttribute('data-editable') === '1') return cur;
    cur = cur.parentNode;
  }
  return null;
}

function attachSvgInteraction() {
  masterSvg.addEventListener('pointerdown', onSvgPointerDown);
  masterSvg.addEventListener('dblclick', onSvgDblClick);
}

function onSvgDblClick(e) {
  if (mode === 'curtain' || mode === 'code') return;
  const hit = findTargetElement(e.target);
  if (hit && hit.tagName.toLowerCase() === 'text') {
    selectElement(hit);
    const ti = document.getElementById('inpTextContent');
    if (ti) { ti.focus(); ti.select(); }
  } else if (hit) {
    const grp = findSemanticGroup(hit);
    if (grp && grp !== selectedEl) {
      selectElement(grp);
      showToast('Gruppe gewählt: #' + grp.getAttribute('id'));
    }
  }
}

function onSvgPointerDown(e) {
  if (e.button !== 0 || mode === 'curtain' || mode === 'code') return;

  // 1. Check Gizmo handles first
  const gz = e.target.getAttribute && e.target.getAttribute('data-gizmo');
  if (gz && selectedEl && masterSvg.contains(selectedEl)) {
    e.preventDefault();
    e.stopPropagation();
    const st = { ...ensureElState(selectedEl) };
    const startP = clientToElSpace(selectedEl.parentNode, e.clientX, e.clientY);
    const rad = st.rot * Math.PI / 180;
    const ux = Math.cos(rad), uy = Math.sin(rad);
    const vx = -Math.sin(rad), vy = Math.cos(rad);
    const hx = Number(e.target.getAttribute('data-hx') || 0);
    const hy = Number(e.target.getAttribute('data-hy') || 0);
    const c0x = st.cx + st.tx, c0y = st.cy + st.ty;
    const ax = c0x - hx * st.hw * st.sx * ux - hy * st.hh * st.sy * vx;
    const ay = c0y - hx * st.hw * st.sx * uy - hy * st.hh * st.sy * vy;
    dragOp = {
      type: gz, el: selectedEl, st0: st, startP,
      ux, uy, vx, vy, hx, hy, ax, ay, c0x, c0y, moved: false
    };
    window.addEventListener('pointermove', onWindowPointerMove);
    window.addEventListener('pointerup', onWindowPointerUp);
    return;
  }

  // 2. Check editable SVG elements
  let hit = findTargetElement(e.target);
  if (hit && e.altKey) {
    const grp = findSemanticGroup(hit);
    if (grp) hit = grp;
  }
  if (hit) {
    e.preventDefault();
    e.stopPropagation();
    selectElement(hit, { scrollList: true });
    const st = { ...ensureElState(hit) };
    const startP = clientToElSpace(hit.parentNode, e.clientX, e.clientY);
    dragOp = { type: 'move', el: hit, st0: st, startP, moved: false };
    window.addEventListener('pointermove', onWindowPointerMove);
    window.addEventListener('pointerup', onWindowPointerUp);
    return;
  }

  // 3. Clicked empty canvas -> deselect
  if (selectedEl) selectElement(null);
}

function onWindowPointerMove(e) {
  if (!dragOp) return;
  const { type, el, st0, startP } = dragOp;
  const p = clientToElSpace(el.parentNode, e.clientX, e.clientY);
  const st = { ...st0 };

  if (type === 'move') {
    const dx = p.x - startP.x;
    const dy = p.y - startP.y;
    if (Math.hypot(dx, dy) < 0.4 && !dragOp.moved) return;
    dragOp.moved = true;
    st.tx = r2(st0.tx + dx);
    st.ty = r2(st0.ty + dy);
  } else if (type === 'scale') {
    dragOp.moved = true;
    const { ux, uy, vx, vy, hx, hy, ax, ay } = dragOp;
    const relX = p.x - ax, relY = p.y - ay;
    const projU = relX * ux + relY * uy;
    const projV = relX * vx + relY * vy;
    let newSx = st0.sx;
    let newSy = st0.sy;
    if (hx !== 0) newSx = clamp((hx * projU) / (2 * st0.hw), 0.08, 12);
    if (hy !== 0) newSy = clamp((hy * projV) / (2 * st0.hh), 0.08, 12);
    // Corner handles: proportional by default (Shift toggles free!)
    const proportional = (hx !== 0 && hy !== 0) && (lockAspect !== e.shiftKey);
    if (proportional) {
      const fx = newSx / Math.max(0.001, st0.sx);
      const fy = newSy / Math.max(0.001, st0.sy);
      const f = Math.abs(fx - 1) >= Math.abs(fy - 1) ? fx : fy;
      newSx = clamp(st0.sx * f, 0.08, 12);
      newSy = clamp(st0.sy * f, 0.08, 12);
    }
    const dU = hx !== 0 ? hx * st0.hw * (newSx - st0.sx) : 0;
    const dV = hy !== 0 ? hy * st0.hh * (newSy - st0.sy) : 0;
    st.sx = r3(newSx);
    st.sy = r3(newSy);
    st.tx = r2(st0.tx + dU * ux + dV * vx);
    st.ty = r2(st0.ty + dU * uy + dV * vy);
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
  const didMove = dragOp.moved;
  dragOp = null;
  window.removeEventListener('pointermove', onWindowPointerMove);
  window.removeEventListener('pointerup', onWindowPointerUp);
  if (didMove) {
    pushHistory();
    renderInspector();
  }
}

// --- Inspector Rendering & Live Controls ---
function syncInspectorNumerics(st) {
  const setV = (id, val) => { const el = document.getElementById(id); if (el && document.activeElement !== el) el.value = String(val); };
  setV('inpTx', r2(st.tx));
  setV('inpTy', r2(st.ty));
  setV('inpSx', Math.round(st.sx * 100));
  setV('inpSy', Math.round(st.sy * 100));
  setV('inpRot', Math.round(st.rot));
  setV('rngRot', Math.round(st.rot));
}

function getEffectiveStyle(el) {
  let cs = null;
  try { cs = window.getComputedStyle(el); } catch {}
  let target = el;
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
    fillHex: rgbToHex(fillRaw) || '#1c1b21',
    fillNone,
    strokeHex: rgbToHex(strokeRaw) || '#1c1b21',
    strokeNone,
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

function renderInspector() {
  const box = document.getElementById('inspectorBody');
  if (!box) return;

  if (!selectedEl || !masterSvg || !masterSvg.contains(selectedEl)) {
    box.innerHTML = `
      <div class="empty-card">
        <h4>Direkt auf das SVG klicken</h4>
        <p>Jedes einzelne Element aus unserem GEX45-Output — Wände, Möbel, Fenster, Boxen, Pfeile, Maßketten und Texte — ist echtes Vektor-DOM.</p>
        <ul class="tip-list">
          <li><span class="tip-badge">Klick + Ziehen</span><span>Element frei verschieben (Pfeiltasten für 1-px-Feinjustage)</span></li>
          <li><span class="tip-badge">8 Anfasser</span><span>Skalieren an Ecken &amp; Kanten (oben drehen)</span></li>
          <li><span class="tip-badge">Doppelklick</span><span>Text direkt ändern · bei Formen ganze Gruppe wählen</span></li>
          <li><span class="tip-badge">⌘D / ⌘Z</span><span>Duplizieren, Vorne/Hinten, Löschen &amp; Undo/Redo</span></li>
        </ul>
      </div>
      <div class="sec">
        <div class="sec-head"><span class="sec-title">Schnell-Einstieg</span></div>
        <p style="margin:0;font-size:12px;color:var(--muted);line-height:1.45">Probier es direkt aus: Klicke im Grundriss z.&nbsp;B. auf einen Schreibtisch, den Besprechungstisch, die Prüfbank oder ein Textlabel — oder wechsle oben auf <strong>SVG-Editor</strong> für die Vollbild-Zeichenfläche.</p>
        <button type="button" class="btn sm" id="btnPickDemo">Beispiel-Element auswählen</button>
      </div>`;
    const btnPick = document.getElementById('btnPickDemo');
    if (btnPick) btnPick.addEventListener('click', () => {
      const target = masterSvg.querySelector('#bedroom-storage path')
        || masterSvg.querySelector('#candidate-cpu-panel')
        || masterSvg.querySelector('path[data-editable="1"], rect[data-editable="1"]');
      if (target) { selectElement(target); showToast('Ausgewählt — jetzt ziehen oder skalieren!'); }
    });
    return;
  }

  const el = selectedEl;
  const tag = el.tagName.toLowerCase();
  const isText = tag === 'text';
  const st = ensureElState(el);
  const sty = getEffectiveStyle(el);
  const parentGrp = findSemanticGroup(el);
  const canGoUp = Boolean(parentGrp);

  box.innerHTML = `
    <div class="sec">
      <div class="sec-head">
        <div class="sel-badge"><span class="sel-tag">&lt;${tag}&gt;</span><span>${el.getAttribute('id') ? '#'+el.getAttribute('id') : (isText ? (el.textContent||'').trim().slice(0,18) : (parentGrp ? 'in #'+parentGrp.getAttribute('id') : 'Vektorform'))}</span></div>
        <button type="button" class="btn sm" id="btnDeselect" title="Auswahl aufheben">✕</button>
      </div>
      <div class="act-grid">
        <button type="button" class="btn sm" id="btnSelGroup" ${canGoUp ? '' : 'disabled'} title="Übergeordnete semantische SVG-Gruppe wählen">↑ Gruppe${parentGrp ? ' (#'+parentGrp.getAttribute('id').slice(0,11)+')' : ''}</button>
        <button type="button" class="btn sm" id="btnDup" title="Element duplizieren (⌘D)">⧉ Duplizieren</button>
      </div>
    </div>

    ${isText ? `
    <div class="sec">
      <div class="sec-head"><span class="sec-title">Text &amp; Typografie</span></div>
      <div class="field">
        <label>Inhalt (live im SVG)</label>
        <input type="text" class="finp text-inp" id="inpTextContent">
      </div>
      <div class="grid2">
        <div class="field">
          <label>Schriftgröße</label>
          <input type="number" class="finp" id="inpFontSize" min="4" max="180" step="1" value="${sty.fontSize}">
        </div>
        <div class="field">
          <label>Schriftschnitt</label>
          <button type="button" class="btn sm ${sty.isBold ? 'active' : ''}" id="btnBold" style="height:30px">Fett: ${sty.isBold ? 'An' : 'Aus'}</button>
        </div>
      </div>
    </div>` : ''}

    <div class="sec">
      <div class="sec-head">
        <span class="sec-title">Position &amp; Transformation</span>
        <button type="button" class="btn sm" id="btnResetEl" title="Transformation zurücksetzen">Zurücksetzen</button>
      </div>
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
        <div class="field">
          <label><span>Füllung</span><span>${sty.fillNone ? 'keine' : sty.fillHex}</span></label>
          <div class="color-row">
            <input type="color" class="color-pick" id="inpFill" value="${sty.fillHex}">
            <button type="button" class="btn sm ${sty.fillNone ? 'active' : ''}" id="btnFillNone" style="flex:1;height:30px">Keine</button>
          </div>
        </div>
        <div class="field">
          <label><span>Kontur</span><span>${sty.strokeNone ? 'keine' : sty.strokeHex}</span></label>
          <div class="color-row">
            <input type="color" class="color-pick" id="inpStroke" value="${sty.strokeHex}">
            <button type="button" class="btn sm ${sty.strokeNone ? 'active' : ''}" id="btnStrokeNone" style="flex:1;height:30px">Keine</button>
          </div>
        </div>
      </div>
      <div class="grid2">
        <div class="field">
          <label><span>Konturstärke</span><span id="lblSw">${sty.strokeWidth}</span></label>
          <input type="range" class="range-full" id="rngSw" min="0" max="12" step="0.5" value="${sty.strokeWidth}">
        </div>
        <div class="field">
          <label><span>Deckkraft</span><span id="lblOp">${Math.round(sty.opacity*100)}%</span></label>
          <input type="range" class="range-full" id="rngOp" min="5" max="100" step="5" value="${Math.round(sty.opacity*100)}">
        </div>
      </div>
    </div>

    <div class="sec">
      <div class="sec-head"><span class="sec-title">Ebenen-Reihenfolge &amp; Aktion</span></div>
      <div class="act-grid">
        <button type="button" class="btn sm" id="btnFront">↑ Nach vorne</button>
        <button type="button" class="btn sm" id="btnBack">↓ Nach hinten</button>
        <button type="button" class="btn sm" id="btnToggleVis">${el.style.display === 'none' ? '👁 Einblenden' : '🚫 Ausblenden'}</button>
        <button type="button" class="btn sm danger" id="btnDelete">🗑 Löschen</button>
      </div>
    </div>
  `;

  // Wire inspector events
  document.getElementById('btnDeselect').addEventListener('click', () => selectElement(null));
  document.getElementById('btnSelGroup').addEventListener('click', () => {
    if (parentGrp) { selectElement(parentGrp); showToast('Gruppe gewählt: #' + parentGrp.getAttribute('id')); }
  });
  document.getElementById('btnDup').addEventListener('click', duplicateSelected);
  document.getElementById('btnResetEl').addEventListener('click', () => {
    const cur = ensureElState(el);
    applyElState(el, { ...cur, tx: 0, ty: 0, sx: 1, sy: 1, rot: 0 });
    renderGizmo(); renderInspector(); pushHistory(); showToast('Transformation zurückgesetzt');
  });
  document.getElementById('btnLockAspect').addEventListener('click', () => {
    lockAspect = !lockAspect; renderInspector();
  });

  // Transform numeric inputs
  const bindTransformInput = (id, fn) => {
    const inp = document.getElementById(id);
    if (!inp) return;
    inp.addEventListener('input', () => {
      const val = parseFloat(inp.value);
      if (isNaN(val)) return;
      const cur = { ...ensureElState(el) };
      fn(cur, val);
      applyElState(el, cur);
      renderGizmo();
      syncInspectorNumerics(cur);
    });
    inp.addEventListener('change', () => pushHistory());
  };
  bindTransformInput('inpTx', (s, v) => { s.tx = v; });
  bindTransformInput('inpTy', (s, v) => { s.ty = v; });
  bindTransformInput('inpSx', (s, v) => {
    const ns = clamp(v / 100, 0.08, 12);
    if (lockAspect) s.sy = r3(clamp(s.sy * (ns / Math.max(0.001, s.sx)), 0.08, 12));
    s.sx = r3(ns);
  });
  bindTransformInput('inpSy', (s, v) => {
    const ns = clamp(v / 100, 0.08, 12);
    if (lockAspect) s.sx = r3(clamp(s.sx * (ns / Math.max(0.001, s.sy)), 0.08, 12));
    s.sy = r3(ns);
  });
  bindTransformInput('inpRot', (s, v) => { s.rot = clamp(v, -180, 180); });
  bindTransformInput('rngRot', (s, v) => { s.rot = clamp(v, -180, 180); });

  // Text controls
  if (isText) {
    const tc = document.getElementById('inpTextContent');
    tc.value = el.textContent || '';
    tc.addEventListener('input', () => {
      el.textContent = tc.value;
      renderTextList();
      renderGizmo();
    });
    tc.addEventListener('change', () => pushHistory());
    const fs = document.getElementById('inpFontSize');
    fs.addEventListener('input', () => {
      const v = parseFloat(fs.value);
      if (!isNaN(v) && v >= 4) { el.setAttribute('font-size', String(v)); renderGizmo(); }
    });
    fs.addEventListener('change', () => pushHistory());
    document.getElementById('btnBold').addEventListener('click', () => {
      const curBold = getEffectiveStyle(el).isBold;
      el.setAttribute('font-weight', curBold ? '400' : '700');
      renderInspector(); pushHistory();
    });
  }

  // Style controls
  const fPick = document.getElementById('inpFill');
  fPick.addEventListener('input', () => { applyStyleToEl(el, 'fill', fPick.value); });
  fPick.addEventListener('change', () => { renderInspector(); renderLayerList(); pushHistory(); });
  document.getElementById('btnFillNone').addEventListener('click', () => {
    applyStyleToEl(el, 'fill', 'none'); renderInspector(); renderLayerList(); pushHistory();
  });

  const sPick = document.getElementById('inpStroke');
  sPick.addEventListener('input', () => {
    applyStyleToEl(el, 'stroke', sPick.value);
    if (getEffectiveStyle(el).strokeWidth === 0) applyStyleToEl(el, 'stroke-width', '1.5');
  });
  sPick.addEventListener('change', () => { renderInspector(); renderLayerList(); pushHistory(); });
  document.getElementById('btnStrokeNone').addEventListener('click', () => {
    applyStyleToEl(el, 'stroke', 'none'); renderInspector(); renderLayerList(); pushHistory();
  });

  const rngSw = document.getElementById('rngSw');
  rngSw.addEventListener('input', () => {
    document.getElementById('lblSw').textContent = rngSw.value;
    applyStyleToEl(el, 'stroke-width', rngSw.value);
    if (getEffectiveStyle(el).strokeNone && Number(rngSw.value) > 0) applyStyleToEl(el, 'stroke', sPick.value);
  });
  rngSw.addEventListener('change', () => pushHistory());

  const rngOp = document.getElementById('rngOp');
  rngOp.addEventListener('input', () => {
    document.getElementById('lblOp').textContent = rngOp.value + '%';
    el.setAttribute('opacity', String(r2(Number(rngOp.value) / 100)));
  });
  rngOp.addEventListener('change', () => pushHistory());

  // Z-order, visibility, delete
  document.getElementById('btnFront').addEventListener('click', () => {
    if (el.parentNode) {
      el.parentNode.appendChild(el);
      if (masterSvg.lastChild !== uiLayer) masterSvg.appendChild(uiLayer);
      pushHistory(); showToast('Nach vorne geholt');
    }
  });
  document.getElementById('btnBack').addEventListener('click', () => {
    if (el.parentNode) {
      const first = el.parentNode.firstChild;
      if (first && first !== el) el.parentNode.insertBefore(el, first);
      pushHistory(); showToast('Nach hinten gestellt');
    }
  });
  document.getElementById('btnToggleVis').addEventListener('click', () => {
    el.style.display = el.style.display === 'none' ? '' : 'none';
    renderGizmo(); renderInspector(); renderLayerList(); pushHistory();
  });
  document.getElementById('btnDelete').addEventListener('click', deleteSelected);
}

function duplicateSelected() {
  if (!selectedEl || !masterSvg.contains(selectedEl)) return;
  const srcSt = ensureElState(selectedEl);
  const clone = selectedEl.cloneNode(true);
  if (clone.getAttribute('id')) clone.setAttribute('id', clone.getAttribute('id') + '-kopie');
  const newSt = { ...srcSt, tx: r2(srcSt.tx + 20), ty: r2(srcSt.ty + 20) };
  applyElState(clone, newSt);
  selectedEl.parentNode.insertBefore(clone, selectedEl.nextSibling);
  indexSvgNodes();
  selectElement(clone);
  renderLayerList();
  renderTextList();
  pushHistory();
  showToast('Element dupliziert');
}

function deleteSelected() {
  if (!selectedEl || !masterSvg.contains(selectedEl)) return;
  const victim = selectedEl;
  selectElement(null);
  victim.remove();
  indexSvgNodes();
  renderLayerList();
  renderTextList();
  pushHistory();
  showToast('Element gelöscht');
}

// --- Sidebar Lists: Elemente (Layers) & Texte ---
function setSidebarTab(tab) {
  activeTab = tab;
  document.querySelectorAll('.stab').forEach(b => b.classList.toggle('active', b.dataset.stab === tab));
  document.querySelectorAll('.spanel').forEach(p => p.classList.toggle('active', p.id === 'panel-' + tab));
}

function highlightSidebarLists(scroll) {
  const eid = selectedEl ? selectedEl.getAttribute('data-eid') : null;
  document.querySelectorAll('.litem').forEach(el => {
    const on = eid && el.dataset.eid === eid;
    el.classList.toggle('active', Boolean(on));
    if (on && scroll && activeTab === 'layers') el.scrollIntoView({ block: 'nearest' });
  });
  const tIdx = selectedEl ? textNodes.indexOf(selectedEl) : -1;
  document.querySelectorAll('.titem').forEach(el => {
    const on = tIdx >= 0 && Number(el.dataset.idx) === tIdx;
    el.classList.toggle('active', on);
    if (on && scroll && activeTab === 'texts') el.scrollIntoView({ block: 'nearest' });
  });
}

function renderLayerList() {
  const q = (document.getElementById('layerSearch').value || '').trim().toLowerCase();
  document.getElementById('layerClear').classList.toggle('vis', q.length > 0);
  const groups = [...masterSvg.querySelectorAll('g[id]')].filter(g => !isInNonDrawable(g) && g.getAttribute('id') !== 'background');
  const shapes = allEditable.filter(el => !isBackgroundEl(el));
  document.getElementById('layerCnt').textContent = String(shapes.length);

  const list = document.getElementById('layerList');
  list.innerHTML = '';
  let shown = 0;

  const addRow = (el, isGrp) => {
    const tag = el.tagName.toLowerCase();
    const id = el.getAttribute('id') || '';
    const sty = getEffectiveStyle(el);
    const title = isGrp ? `#${id} (Gruppe)` : describeEl(el);
    const sub = isGrp ? `${el.querySelectorAll(SHAPE_SEL).length} Elemente` : `${sty.fillNone ? 'kein Fill' : sty.fillHex} · ${sty.strokeNone ? 'keine Kontur' : 'Kontur ' + sty.strokeHex}`;
    if (q && !(title + ' ' + sub + ' ' + tag).toLowerCase().includes(q)) return;
    shown++;

    const row = document.createElement('div');
    row.className = 'litem' + (isGrp ? ' is-group' : '') + (el === selectedEl ? ' active' : '');
    row.dataset.eid = el.getAttribute('data-eid') || '';
    const swColor = sty.fillNone ? (sty.strokeNone ? 'transparent' : sty.strokeHex) : sty.fillHex;
    row.innerHTML = `
      <span class="swatch" style="background:${swColor}"></span>
      <div class="linfo"><div class="lname">${title}</div><div class="lsub">${sub}</div></div>
      <button type="button" class="eye-btn ${el.style.display === 'none' ? 'hidden-el' : ''}" title="Ein-/Ausblenden">👁</button>`;
    row.addEventListener('click', e => {
      if (e.target.closest('.eye-btn')) return;
      selectElement(el, { switchToInspector: true, fromList: true });
    });
    row.querySelector('.eye-btn').addEventListener('click', e => {
      e.stopPropagation();
      el.style.display = el.style.display === 'none' ? '' : 'none';
      if (el === selectedEl) { renderGizmo(); renderInspector(); }
      renderLayerList();
      pushHistory();
    });
    list.appendChild(row);
  };

  groups.forEach(g => addRow(g, true));
  shapes.forEach(s => addRow(s, false));

  if (shown === 0) {
    list.innerHTML = `<div class="empty-filter"><span>Keine passenden Elemente gefunden.</span><button type="button" class="btn sm" id="btnResetLayerFilter">Filter zurücksetzen</button></div>`;
    document.getElementById('btnResetLayerFilter').addEventListener('click', () => {
      document.getElementById('layerSearch').value = ''; renderLayerList();
    });
  }
}

function renderTextList() {
  const q = (document.getElementById('txtSearch').value || '').trim().toLowerCase();
  document.getElementById('txtClear').classList.toggle('vis', q.length > 0);
  document.getElementById('txtCnt').textContent = String(textNodes.length);
  const list = document.getElementById('txtList');
  list.innerHTML = '';
  let shown = 0;

  textNodes.forEach((n, i) => {
    const val = n.textContent || '';
    if (q && !val.toLowerCase().includes(q)) return;
    shown++;
    const item = document.createElement('div');
    item.className = 'titem' + (n === selectedEl ? ' active' : '');
    item.dataset.idx = String(i);
    item.innerHTML = `<div class="tmeta"><span>&lt;text #${i+1}&gt;</span><span>x=${n.getAttribute('x')||'-'} y=${n.getAttribute('y')||'-'}</span></div>`;
    const inp = document.createElement('input');
    inp.type = 'text'; inp.className = 'tinput'; inp.value = val;
    inp.addEventListener('focus', () => selectElement(n, { switchToInspector: false }));
    inp.addEventListener('input', () => {
      n.textContent = inp.value;
      renderGizmo();
      if (n === selectedEl) {
        const ti = document.getElementById('inpTextContent');
        if (ti && document.activeElement !== ti) ti.value = inp.value;
      }
      if (mode === 'code') renderView();
    });
    inp.addEventListener('change', () => pushHistory());
    item.appendChild(inp);
    list.appendChild(item);
  });

  if (shown === 0) {
    list.innerHTML = `<div class="empty-filter"><span>Keine Texte gefunden.</span><button type="button" class="btn sm" id="btnResetTxtFilter">Filter zurücksetzen</button></div>`;
    document.getElementById('btnResetTxtFilter').addEventListener('click', () => {
      document.getElementById('txtSearch').value = ''; renderTextList();
    });
  }
}

// --- Case Loading & View Rendering ---
function applyBuild() {
  if (!masterSvg) return;
  const cut = Math.round((buildPct / 100) * allEditable.length);
  allEditable.forEach((el, i) => { el.style.opacity = i < cut ? '' : '0'; });
}

let baseFitW = 0;
function applyZoom() {
  if (!masterSvg) return;
  const zp = document.getElementById('btnZoomReset');
  if (zp) zp.textContent = Math.round(zoom * 100) + '%';
  if (zoom === 1) {
    masterSvg.style.width = '';
    masterSvg.style.height = '';
    masterSvg.style.maxWidth = '';
    masterSvg.style.maxHeight = '';
    requestAnimationFrame(() => {
      const rect = masterSvg.getBoundingClientRect();
      if (rect.width > 40) baseFitW = rect.width;
      renderGizmo();
    });
  } else {
    if (!baseFitW) {
      const rect = masterSvg.getBoundingClientRect();
      baseFitW = rect.width > 40 ? rect.width : 640;
    }
    const vb = getViewBoxObj(masterSvg);
    const w = Math.round(baseFitW * zoom);
    const h = Math.round(w * (vb.h / vb.w));
    masterSvg.style.maxWidth = 'none';
    masterSvg.style.maxHeight = 'none';
    masterSvg.style.width = w + 'px';
    masterSvg.style.height = h + 'px';
    requestAnimationFrame(renderGizmo);
  }
}

function loadCase(idx) {
  curIdx = idx;
  selectedEl = null;
  buildPct = 100;
  zoom = 1;
  baseFitW = 0;
  undoStack = [];
  redoStack = [];
  document.getElementById('rngBuild').value = '100';
  const c = CASES[idx];
  document.getElementById('topTitle').textContent = c.title + ' — ' + c.sub;
  document.getElementById('metaPills').innerHTML = `
    <span class="pill acc">RTX PRO 4000 Blackwell · 24 GB</span>
    <span class="pill ok">${c.wall_s.toFixed(1).replace('.',',')} s · ${c.tokens} Tokens (${c.tok_per_s.toFixed(1).replace('.',',')} tok/s)</span>
    <span class="pill">Peak VRAM ${c.peak_vram_gb.toFixed(2).replace('.',',')} GB</span>
    <span class="pill">${c.shapes} Shapes · ${c.texts_count} &lt;text&gt; · ${(c.svg_bytes/1024).toFixed(1).replace('.',',')} KB</span>`;
  document.querySelectorAll('.case-btn').forEach((b, i) => b.classList.toggle('active', i === idx));

  const doc = new DOMParser().parseFromString(c.svg, 'image/svg+xml');
  masterSvg = doc.documentElement;
  if (!masterSvg.getAttribute('xmlns')) masterSvg.setAttribute('xmlns', SVG_NS);
  ensureUiLayer();
  indexSvgNodes();
  attachSvgInteraction();
  renderView();
  renderInspector();
  renderLayerList();
  renderTextList();
  pushHistory();
}

function wireZoomControls() {
  const zi = document.getElementById('btnZoomIn');
  const zo = document.getElementById('btnZoomOut');
  const zr = document.getElementById('btnZoomReset');
  if (zi) zi.addEventListener('click', () => { zoom = clamp(r2(zoom + 0.25), 0.5, 3); applyZoom(); });
  if (zo) zo.addEventListener('click', () => { zoom = clamp(r2(zoom - 0.25), 0.5, 3); applyZoom(); });
  if (zr) zr.addEventListener('click', () => { zoom = 1; applyZoom(); });
}

function renderView() {
  const area = document.getElementById('canvasArea');
  area.innerHTML = '';
  area.classList.toggle('wireframe', wire);
  const c = CASES[curIdx];
  const zoomHtml = `
    <div class="phead-controls">
      <span style="color:#94A3B8;margin-right:4px">Klick = Wählen · Ziehen = Bewegen · Ecken = Skalieren</span>
      <button type="button" class="zbtn" id="btnZoomOut" title="Verkleinern">−</button>
      <button type="button" class="zbtn zpct" id="btnZoomReset" title="100%">${Math.round(zoom*100)}%</button>
      <button type="button" class="zbtn" id="btnZoomIn" title="Vergrößern">+</button>
    </div>`;

  if (mode === 'split') {
    const sp = document.createElement('div'); sp.className = 'split';
    sp.innerHTML = `
      <div class="pane"><div class="phead"><span>ORIGINAL (RASTER-PNG)</span><span>1600 px Input</span></div>
        <div class="stage"><div class="stage-inner"><img src="${c.orig}" alt="Original"></div></div></div>
      <div class="pane svg-pane"><div class="phead"><span style="color:#34D399">● GEX45 SVG-EDITOR</span>${zoomHtml}</div>
        <div class="stage" id="svgStage"><div class="stage-inner" id="svgMount"></div></div></div>`;
    area.appendChild(sp);
    document.getElementById('svgMount').appendChild(masterSvg);
    wireZoomControls();
    applyZoom();
  } else if (mode === 'editor') {
    const sg = document.createElement('div'); sg.className = 'single';
    sg.innerHTML = `
      <div class="pane svg-pane"><div class="phead"><span style="color:#34D399">● VOLLBILD SVG-VEKTOR-EDITOR (GEX45)</span>${zoomHtml}</div>
        <div class="stage" id="svgStage"><div class="stage-inner" id="svgMount"></div></div></div>`;
    area.appendChild(sg);
    document.getElementById('svgMount').appendChild(masterSvg);
    wireZoomControls();
    applyZoom();
  } else if (mode === 'curtain') {
    const cw = document.createElement('div'); cw.className = 'curtain-wrap';
    cw.innerHTML = `
      <span class="curtain-tag" style="left:14px;background:#0F172A;color:#fff">ORIGINAL PNG</span>
      <span class="curtain-tag" style="right:14px;background:#065F46;color:#6EE7B7">GEX45 UNLIMITED-SVG</span>
      <div class="curtain-layer" id="svgMount"></div>
      <div class="curtain-layer curtain-top" id="cTop"><img src="${c.orig}" alt="Original"></div>
      <div class="curtain-line" id="cLine"></div>
      <input type="range" min="0" max="100" value="50" class="curtain-slider" id="cRange">`;
    area.appendChild(cw);
    document.getElementById('svgMount').appendChild(masterSvg);
    document.getElementById('cRange').addEventListener('input', e => {
      const v = e.target.value;
      document.getElementById('cTop').style.clipPath = 'inset(0 ' + (100 - v) + '% 0 0)';
      document.getElementById('cLine').style.left = v + '%';
    });
  } else {
    const pre = document.createElement('pre'); pre.className = 'code-pane'; pre.textContent = getSvgStr();
    area.appendChild(pre);
  }
  applyBuild();
  requestAnimationFrame(renderGizmo);
}

// --- Keyboard Shortcuts (Undo, Redo, Duplicate, Delete, Arrow Nudge, Escape) ---
window.addEventListener('keydown', e => {
  const inField = ['INPUT','TEXTAREA','SELECT'].includes(document.activeElement?.tagName || '');
  if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'z') {
    if (inField) return;
    e.preventDefault();
    if (e.shiftKey) doRedo(); else doUndo();
    return;
  }
  if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'd') {
    if (inField || !selectedEl) return;
    e.preventDefault();
    duplicateSelected();
    return;
  }
  if (inField) return;
  if (e.key === 'Escape' && selectedEl) { selectElement(null); return; }
  if ((e.key === 'Delete' || e.key === 'Backspace') && selectedEl) {
    e.preventDefault();
    deleteSelected();
    return;
  }
  if (['ArrowUp','ArrowDown','ArrowLeft','ArrowRight'].includes(e.key) && selectedEl) {
    e.preventDefault();
    const step = e.shiftKey ? 10 : 2;
    const st = { ...ensureElState(selectedEl) };
    if (e.key === 'ArrowUp') st.ty = r2(st.ty - step);
    if (e.key === 'ArrowDown') st.ty = r2(st.ty + step);
    if (e.key === 'ArrowLeft') st.tx = r2(st.tx - step);
    if (e.key === 'ArrowRight') st.tx = r2(st.tx + step);
    applyElState(selectedEl, st);
    renderGizmo();
    syncInspectorNumerics(st);
    pushHistory();
  }
});

window.addEventListener('resize', () => requestAnimationFrame(renderGizmo));

// --- Toolbar & Sidebar Wiring ---
const cb = document.getElementById('caseBtns');
CASES.forEach((c, i) => {
  const b = document.createElement('button');
  b.type = 'button'; b.className = 'btn case-btn'; b.textContent = c.title;
  b.addEventListener('click', () => loadCase(i));
  cb.appendChild(b);
});

document.querySelectorAll('[data-mode]').forEach(b => b.addEventListener('click', () => {
  mode = b.dataset.mode;
  zoom = 1;
  baseFitW = 0;
  document.querySelectorAll('[data-mode]').forEach(x => x.classList.toggle('active', x === b));
  renderView();
}));

document.querySelectorAll('.stab').forEach(b => b.addEventListener('click', () => setSidebarTab(b.dataset.stab)));

document.getElementById('btnUndo').addEventListener('click', doUndo);
document.getElementById('btnRedo').addEventListener('click', doRedo);
document.getElementById('btnResetAll').addEventListener('click', () => {
  loadCase(curIdx);
  showToast('Original-Output wiederhergestellt');
});

document.getElementById('btnWire').addEventListener('click', () => {
  wire = !wire;
  const b = document.getElementById('btnWire');
  b.textContent = wire ? 'Konturen: An' : 'Konturen: Aus';
  b.classList.toggle('active', wire);
  document.getElementById('canvasArea').classList.toggle('wireframe', wire);
});

document.getElementById('rngBuild').addEventListener('input', e => { buildPct = Number(e.target.value); applyBuild(); });
document.getElementById('btnPlay').addEventListener('click', () => {
  const b = document.getElementById('btnPlay');
  if (playTimer) { clearInterval(playTimer); playTimer = null; b.textContent = '▶ Aufbau'; return; }
  buildPct = 0; document.getElementById('rngBuild').value = '0'; applyBuild(); b.textContent = '■ Stopp';
  playTimer = setInterval(() => {
    buildPct = Math.min(100, buildPct + 2);
    document.getElementById('rngBuild').value = String(buildPct);
    applyBuild();
    if (buildPct >= 100) { clearInterval(playTimer); playTimer = null; b.textContent = '▶ Aufbau'; }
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
  try { await navigator.clipboard.writeText(getSvgStr()); b.textContent = 'Kopiert ✓'; showToast('Editiertes SVG in Zwischenablage'); }
  catch { b.textContent = 'Im Code-Tab'; }
  setTimeout(() => { b.textContent = 'SVG kopieren'; }, 1500);
});

document.getElementById('btnDl').addEventListener('click', () => {
  const blob = new Blob([getSvgStr()], { type: 'image/svg+xml;charset=utf-8' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = CASES[curIdx].id + '-edited.svg';
  a.click();
  showToast('SVG heruntergeladen');
  setTimeout(() => URL.revokeObjectURL(a.href), 1500);
});

loadCase(1);
</script>
</body></html>
'''

out = TEMPLATE.replace("__CASES_JSON__", CASES_JS)
TARGET.write_text(out, encoding="utf-8")
print(f"Wrote {TARGET} ({len(out):,} bytes)")
