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
import re
from pathlib import Path

REPO = Path("/Users/zeigewasgmbh/Developer/local-ai-tests")
TARGET_DEMO = REPO / "docs/demos/v2/unlimited-svg-gex45.html"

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

/* Top bar */
.topbar{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;padding:8px 16px;background:var(--surface);border-bottom:1px solid var(--border)}
.brand{display:flex;align-items:center;gap:10px;min-width:0}
.dot{width:10px;height:10px;border-radius:50%;background:var(--green);box-shadow:0 0 10px var(--green);flex:none}
.bsub{font-family:var(--mono);font-size:10.5px;color:var(--accent);text-transform:uppercase;letter-spacing:.08em;font-weight:700}
.btitle{font-weight:800;font-size:14px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pills{display:flex;flex-wrap:wrap;gap:6px;font-family:var(--mono);font-size:11px;font-variant-numeric:tabular-nums}
.pill{padding:4px 9px;border-radius:999px;background:rgba(255,255,255,.05);border:1px solid var(--border);color:#CBD5E1;white-space:nowrap}
.pill.ok{background:rgba(16,185,129,.14);border-color:rgba(16,185,129,.4);color:#34D399}
.pill.acc{background:rgba(255,170,58,.14);border-color:rgba(255,170,58,.4);color:#FFCA7A}

/* Action bar */
.casebar{display:flex;align-items:center;justify-content:space-between;gap:7px;flex-wrap:wrap;padding:6px 14px;background:#0C1322;border-bottom:1px solid var(--border)}
.tgroup{display:flex;align-items:center;gap:5px;flex-wrap:wrap}
.sep{width:1px;height:20px;background:var(--border);margin:0 2px}
.btn{appearance:none;border:1px solid var(--border);background:var(--surface2);color:#E2E8F0;font-family:var(--font);font-size:12px;font-weight:600;height:30px;padding:0 9px;border-radius:7px;cursor:pointer;white-space:nowrap;display:inline-flex;align-items:center;justify-content:center;gap:4px;font-variant-numeric:tabular-nums;transition:border-color .12s,background .12s,color .12s}
.btn:hover:not(:disabled){border-color:var(--accent);color:#fff}
.btn:disabled{opacity:.38;cursor:not-allowed}
.btn.active{background:var(--accent);border-color:var(--accent);color:#08101E;font-weight:700}
.btn.case-btn.active{background:var(--red);border-color:var(--red);color:#fff}
.btn.primary{background:var(--green);border-color:var(--green);color:#04281B;font-weight:700;min-width:134px}
.btn.danger{border-color:rgba(230,57,70,.45);color:#FCA5A5}
.btn.danger:hover:not(:disabled){background:rgba(230,57,70,.16);border-color:var(--red);color:#fff}
.btn.wire{min-width:104px}
.btn.rulers{min-width:94px}
.btn.snap{min-width:80px}
.btn.play{min-width:86px}
.btn.copy{min-width:104px}
.btn.icon{min-width:30px;padding:0 7px}
.btn.sm{height:27px;font-size:11.5px;padding:0 8px;border-radius:6px}
.range{accent-color:var(--accent);width:80px;cursor:pointer}

/* Workspace */
.main{flex:1;min-height:0;display:grid;grid-template-columns:1fr 336px}
@media(max-width:1040px){
  html,body{overflow:auto}
  .app{height:auto;min-height:100vh}
  .main{grid-template-columns:1fr;min-height:70vh}
  .sidebar{border-left:0;border-top:1px solid var(--border);max-height:560px}
}
.canvas-area{position:relative;overflow:hidden;background:#0A101D;padding:10px;display:flex;align-items:center;justify-content:center;min-height:0}
.split{display:grid;grid-template-columns:1fr 1fr;gap:10px;width:100%;height:100%;min-height:360px}
.single{display:flex;width:100%;height:100%;min-height:360px}
.pane{background:var(--surface);border:1px solid var(--border);border-radius:11px;display:flex;flex-direction:column;overflow:hidden;min-height:0;flex:1}
.pane.svg-pane{border-color:rgba(16,185,129,.45)}
.phead{padding:5px 10px;background:var(--surface2);border-bottom:1px solid var(--border);display:flex;justify-content:space-between;align-items:center;gap:8px;font-family:var(--mono);font-size:11px;color:var(--muted);flex-wrap:wrap}
.phead-controls{display:flex;align-items:center;gap:4px}
.zbtn{appearance:none;border:1px solid var(--border);background:#0C1322;color:#E2E8F0;font-family:var(--mono);font-size:11px;height:23px;min-width:25px;padding:0 6px;border-radius:5px;cursor:pointer;display:inline-flex;align-items:center;justify-content:center;font-variant-numeric:tabular-nums}
.zbtn:hover{border-color:var(--accent);color:#fff}
.zbtn.zpct{min-width:46px}

/* Ruler Shell */
.stage-shell{flex:1;min-height:0;display:grid;grid-template-columns:22px 1fr;grid-template-rows:22px 1fr;background:#0E1627;overflow:hidden}
.stage-shell.no-rulers{grid-template-columns:1fr;grid-template-rows:1fr}
.stage-shell.no-rulers .ruler-corner,.stage-shell.no-rulers .ruler-x,.stage-shell.no-rulers .ruler-y{display:none}
.ruler-corner{background:#0C1322;border-right:1px solid var(--border);border-bottom:1px solid var(--border);display:flex;align-items:center;justify-content:center;font-family:var(--mono);font-size:10px;color:var(--blue);cursor:pointer;user-select:none}
.ruler-corner:hover{background:#172238;color:#fff}
.ruler-x{display:block;width:100%;height:22px;background:#0C1322;border-bottom:1px solid var(--border);cursor:ns-resize;touch-action:none}
.ruler-y{display:block;width:22px;height:100%;background:#0C1322;border-right:1px solid var(--border);cursor:ew-resize;touch-action:none}

.stage{flex:1;min-height:0;min-width:0;overflow:auto;background:#fff;background-image:radial-gradient(rgba(15,23,42,.09) 1px,transparent 1px);background-size:16px 16px;display:flex;padding:16px;position:relative;user-select:none;-webkit-user-select:none}
.stage.panning{cursor:grabbing !important}
.stage.pan-ready{cursor:grab !important}
.stage-inner{margin:auto;display:flex;align-items:center;justify-content:center;flex:none}
.stage-inner img{max-width:100%;max-height:calc(100vh - 220px);width:auto;height:auto;display:block;pointer-events:none}
.stage-inner svg{max-width:100%;max-height:calc(100vh - 220px);width:auto;height:auto;display:block;overflow:visible;touch-action:none}
.single .stage-inner svg{max-height:calc(100vh - 205px)}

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
.sidebar{background:var(--surface);border-left:1px solid var(--border);display:flex;flex-direction:column;min-height:0}
.stabs{display:grid;grid-template-columns:repeat(3,1fr);gap:4px;padding:7px 9px;background:#0C1322;border-bottom:1px solid var(--border)}
.stab{appearance:none;border:1px solid transparent;background:transparent;color:var(--muted);font-family:var(--font);font-size:12px;font-weight:700;height:29px;border-radius:7px;cursor:pointer;white-space:nowrap;display:inline-flex;align-items:center;justify-content:center;gap:4px;font-variant-numeric:tabular-nums}
.stab:hover{color:#fff;background:rgba(255,255,255,.04)}
.stab.active{background:var(--surface2);border-color:var(--border);color:var(--accent)}
.stab .cnt{font-family:var(--mono);font-size:10.5px;opacity:.8}

.spanel{flex:1;min-height:0;display:none;flex-direction:column}
.spanel.active{display:flex}

/* Inspector */
.insp-scroll{flex:1;overflow-y:auto;padding:10px;display:flex;flex-direction:column;gap:9px}
.empty-card{background:#0C1322;border:1px dashed var(--border);border-radius:10px;padding:12px;display:flex;flex-direction:column;gap:7px}
.empty-card h4{margin:0;font-size:13px;color:#fff}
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
'''

SHARED_JS_CORE = r'''
const SVG_NS = 'http://www.w3.org/2000/svg';
const SHAPE_SEL = 'path,rect,circle,ellipse,polygon,polyline,line,use,text';

let mode = 'split';
let activeTab = 'inspector';
let wire = false;
let showRulers = true;
let snapEnabled = true;
let buildPct = 100;
let playTimer = null;
let zoom = 1;
let baseFitW = 0;
let lockAspect = true;
let spaceDown = false;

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
    if (tag === 'defs' || tag === 'clippath' || tag === 'mask' || tag === 'pattern' || tag === 'marker') return true;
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
  if (u) u.disabled = undoStack.length <= 1;
  if (r) r.disabled = redoStack.length === 0;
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
  if (selectedEls.length && opts.switchToInspector !== false && activeTab !== 'inspector') {
    setSidebarTab('inspector');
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
  while (cur && cur !== masterSvg) {
    if (cur.getAttribute && cur.getAttribute('data-studio-ui') === '1') return null;
    const tag = (cur.tagName || '').toLowerCase();
    if (tag === 'tspan') { cur = cur.parentNode; continue; }
    if (cur.getAttribute && cur.getAttribute('data-editable') === '1') return cur;
    cur = cur.parentNode;
  }
  return null;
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
  // Middle button or Spacebar -> Pan canvas
  if (e.button === 1 || (e.button === 0 && spaceDown)) {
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
  drawRulers();
}

function onWindowPanUp() {
  if (!panOp) return;
  panOp.stg.classList.remove('panning');
  panOp = null;
  window.removeEventListener('pointermove', onWindowPanMove);
  window.removeEventListener('pointerup', onWindowPanUp);
}

// --- Trackpad Pinch-to-Zoom & Cursor-Anchored Zoom ---
function setZoomAt(newZoom, clientX, clientY) {
  if (!masterSvg) return;
  const stg = document.getElementById('svgStage');
  const clamped = clamp(r2(newZoom), 0.35, 5.0);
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

  if (Math.abs(zoom - 1) < 0.005 && !hasAnchor) {
    masterSvg.style.width = ''; masterSvg.style.height = '';
    masterSvg.style.maxWidth = ''; masterSvg.style.maxHeight = '';
  } else {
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
    stg.scrollLeft += (targetX - clientX);
    stg.scrollTop += (targetY - clientY);
  }
  renderGizmo();
  drawRulers();
}

function applyZoom() {
  if (!masterSvg) return;
  const zp = document.getElementById('btnZoomReset');
  if (zp) zp.textContent = Math.round(zoom * 100) + '%';
  if (Math.abs(zoom - 1) < 0.005) {
    masterSvg.style.width = ''; masterSvg.style.height = '';
    masterSvg.style.maxWidth = ''; masterSvg.style.maxHeight = '';
    requestAnimationFrame(() => {
      const rect = masterSvg.getBoundingClientRect();
      if (rect.width > 40) baseFitW = rect.width;
      renderGizmo(); drawRulers();
    });
  } else {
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
    stg.addEventListener('scroll', drawRulers, { passive: true });
    stg.addEventListener('pointermove', e => {
      cursorSvgPt = clientToRootSvg(e.clientX, e.clientY);
      drawRulers();
    }, { passive: true });
    stg.addEventListener('pointerleave', () => { cursorSvgPt = null; drawRulers(); });

    // Laptop Trackpad Pinch-to-Zoom (Chrome/Edge/Firefox fire ctrlKey+wheel)
    stg.addEventListener('wheel', e => {
      if (e.ctrlKey || e.metaKey) {
        e.preventDefault();
        const delta = clamp(e.deltaY, -80, 80);
        const factor = Math.exp(-delta * 0.011);
        setZoomAt(zoom * factor, e.clientX, e.clientY);
      }
    }, { passive: false });

    // Safari native Trackpad Pinch Gesture fallback
    let gestStartZoom = 1;
    stg.addEventListener('gesturestart', e => { e.preventDefault(); gestStartZoom = zoom; });
    stg.addEventListener('gesturechange', e => { e.preventDefault(); setZoomAt(gestStartZoom * (e.scale || 1), e.clientX, e.clientY); });
    stg.addEventListener('gestureend', e => { e.preventDefault(); });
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
        <button type="button" class="btn sm" data-dist="h" ${count < 3 ? 'disabled' : ''} title="Ab 3 ausgewählten Objekten: horizontal gleichmäßig verteilen">⫴ Horiz. verteilen</button>
        <button type="button" class="btn sm" data-dist="v" ${count < 3 ? 'disabled' : ''} title="Ab 3 ausgewählten Objekten: vertikal gleichmäßig verteilen">☰ Vert. verteilen</button>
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
          <button type="button" class="btn sm" id="btnDeselect" title="Auswahl aufheben">✕</button>
        </div>
        <div class="act-grid">
          <button type="button" class="btn sm" id="btnDup">⧉ Alle duplizieren</button>
          <button type="button" class="btn sm danger" id="btnDelete">🗑 Alle löschen</button>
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
  const st = ensureElState(el);
  const sty = getEffectiveStyle(el);
  const parentGrp = findSemanticGroup(el);

  box.innerHTML = `
    <div class="sec">
      <div class="sec-head">
        <div class="sel-badge"><span class="sel-tag">&lt;${tag}&gt;</span><span>${el.getAttribute('id') ? '#'+el.getAttribute('id') : (isText ? (el.textContent||'').trim().slice(0,18) : (parentGrp ? 'in #'+parentGrp.getAttribute('id') : 'Vektorform'))}</span></div>
        <button type="button" class="btn sm" id="btnDeselect" title="Auswahl aufheben">✕</button>
      </div>
      <div class="act-grid">
        <button type="button" class="btn sm" id="btnSelGroup" ${parentGrp ? '' : 'disabled'}>↑ Gruppe${parentGrp ? ' (#'+parentGrp.getAttribute('id').slice(0,11)+')' : ''}</button>
        <button type="button" class="btn sm" id="btnDup">⧉ Duplizieren</button>
      </div>
    </div>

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
        <button type="button" class="btn sm" id="btnFront">↑ Nach vorne</button>
        <button type="button" class="btn sm" id="btnBack">↓ Nach hinten</button>
        <button type="button" class="btn sm" id="btnToggleVis">${el.style.display === 'none' ? '👁 Einblenden' : '🚫 Ausblenden'}</button>
        <button type="button" class="btn sm danger" id="btnDelete">🗑 Löschen</button>
      </div>
    </div>
    ${renderGuidesSectionHtml()}`;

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

// --- Sidebar Lists ---
function setSidebarTab(tab) {
  activeTab = tab;
  document.querySelectorAll('.stab').forEach(b => b.classList.toggle('active', b.dataset.stab === tab));
  document.querySelectorAll('.spanel').forEach(p => p.classList.toggle('active', p.id === 'panel-' + tab));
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
    const title = isGrp ? `#${id} (Gruppe)` : describeEl(el);
    const sub = isGrp ? `${el.querySelectorAll(SHAPE_SEL).length} Elemente` : `${sty.fillNone ? 'kein Fill' : sty.fillHex} · ${sty.strokeNone ? 'keine Kontur' : 'Kontur ' + sty.strokeHex}`;
    if (q && !(title + ' ' + sub + ' ' + tag).toLowerCase().includes(q)) return;
    shown++;
    const row = document.createElement('div');
    row.className = 'litem' + (isGrp ? ' is-group' : '') + (selectedEls.includes(el) ? ' active' : '');
    row.dataset.eid = el.getAttribute('data-eid') || '';
    const swColor = sty.fillNone ? (sty.strokeNone ? 'transparent' : sty.strokeHex) : sty.fillHex;
    row.innerHTML = `<span class="swatch" style="background:${swColor}"></span><div class="linfo"><div class="lname">${title}</div><div class="lsub">${sub}</div></div><button type="button" class="eye-btn ${el.style.display === 'none' ? 'hidden-el' : ''}" title="Ein-/Ausblenden">👁</button>`;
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
  const zi = document.getElementById('btnZoomIn'), zo = document.getElementById('btnZoomOut'), zr = document.getElementById('btnZoomReset');
  if (zi) zi.addEventListener('click', () => { zoom = clamp(r2(zoom + 0.25), 0.35, 5); applyZoom(); });
  if (zo) zo.addEventListener('click', () => { zoom = clamp(r2(zoom - 0.25), 0.35, 5); applyZoom(); });
  if (zr) zr.addEventListener('click', () => { zoom = 1; applyZoom(); });
}

function buildSvgPaneHtml(titleText) {
  const zoomHtml = `
    <div class="phead-controls">
      <span style="color:#94A3B8;margin-right:4px">Shift+Klick / Rahmen = Multi · Pinch = Zoom</span>
      <button type="button" class="zbtn" id="btnZoomOut" title="Verkleinern">−</button>
      <button type="button" class="zbtn zpct" id="btnZoomReset" title="100%">${Math.round(zoom*100)}%</button>
      <button type="button" class="zbtn" id="btnZoomIn" title="Vergrößern">+</button>
    </div>`;
  return `
    <div class="pane svg-pane">
      <div class="phead"><span style="color:#34D399">● ${titleText}</span>${zoomHtml}</div>
      <div class="stage-shell ${showRulers ? '' : 'no-rulers'}" id="stageShell">
        <div class="ruler-corner" id="rulerCorner" title="Klick: Mittel-Hilfslinien anlegen / alle leeren">✛</div>
        <canvas class="ruler-x" id="rulerX" title="Nach unten ziehen für horizontale Hilfslinie"></canvas>
        <canvas class="ruler-y" id="rulerY" title="Nach rechts ziehen für vertikale Hilfslinie"></canvas>
        <div class="stage" id="svgStage"><div class="stage-inner" id="svgMount"></div></div>
      </div>
    </div>`;
}

// --- Keyboard Shortcuts ---
window.addEventListener('keydown', e => {
  const inField = ['INPUT','TEXTAREA','SELECT'].includes(document.activeElement?.tagName || '');
  if (e.code === 'Space' && !inField && !spaceDown) {
    spaceDown = true;
    const stg = document.getElementById('svgStage');
    if (stg) stg.classList.add('pan-ready');
    e.preventDefault();
    return;
  }
  if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'z') { if (inField) return; e.preventDefault(); if (e.shiftKey) doRedo(); else doUndo(); return; }
  if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'd') { if (inField || !selectedEls.length) return; e.preventDefault(); duplicateSelected(); return; }
  if (inField) return;
  if (e.key === 'Escape' && selectedEls.length) { selectElement(null); return; }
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
    if (stg) stg.classList.remove('pan-ready');
  }
});

window.addEventListener('resize', () => requestAnimationFrame(() => { renderGizmo(); drawRulers(); }));

function wireSharedToolbar() {
  document.querySelectorAll('[data-mode]').forEach(b => b.addEventListener('click', () => {
    mode = b.dataset.mode; zoom = 1; baseFitW = 0;
    document.querySelectorAll('[data-mode]').forEach(x => x.classList.toggle('active', x === b));
    renderView();
  }));
  document.querySelectorAll('.stab').forEach(b => b.addEventListener('click', () => setSidebarTab(b.dataset.stab)));
  document.getElementById('btnUndo').addEventListener('click', doUndo);
  document.getElementById('btnRedo').addEventListener('click', doRedo);
  document.getElementById('btnRulers').addEventListener('click', () => {
    showRulers = !showRulers;
    const b = document.getElementById('btnRulers');
    b.textContent = showRulers ? 'Lineale: An' : 'Lineale: Aus';
    b.classList.toggle('active', showRulers);
    const sh = document.getElementById('stageShell');
    if (sh) sh.classList.toggle('no-rulers', !showRulers);
    requestAnimationFrame(() => { renderGizmo(); drawRulers(); });
  });
  document.getElementById('btnSnap').addEventListener('click', () => {
    snapEnabled = !snapEnabled;
    const b = document.getElementById('btnSnap');
    b.textContent = snapEnabled ? 'Snap: An' : 'Snap: Aus';
    b.classList.toggle('active', snapEnabled);
  });
  document.getElementById('btnWire').addEventListener('click', () => {
    wire = !wire; const b = document.getElementById('btnWire');
    b.textContent = wire ? 'Konturen: An' : 'Konturen: Aus'; b.classList.toggle('active', wire);
    document.getElementById('canvasArea').classList.toggle('wireframe', wire);
  });
  document.getElementById('rngBuild').addEventListener('input', e => { buildPct = Number(e.target.value); applyBuild(); });
  document.getElementById('btnPlay').addEventListener('click', () => {
    const b = document.getElementById('btnPlay');
    if (playTimer) { clearInterval(playTimer); playTimer = null; b.textContent = '▶ Aufbau'; return; }
    buildPct = 0; document.getElementById('rngBuild').value = '0'; applyBuild(); b.textContent = '■ Stopp';
    playTimer = setInterval(() => {
      buildPct = Math.min(100, buildPct + 2); document.getElementById('rngBuild').value = String(buildPct); applyBuild();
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
}
'''

DEMO_PICK_CARD = r'''
      <div class="sec">
        <div class="sec-head"><span class="sec-title">Schnell-Einstieg</span></div>
        <p style="margin:0;font-size:11.5px;color:var(--muted);line-height:1.4">Probier es direkt am Besprechungstisch aus: Stühle per Rahmen oder <strong>Shift+Klick</strong> wählen → <strong>Oben</strong> + <strong>Horiz. verteilen</strong> klicken!</p>
        <button type="button" class="btn sm" id="btnPickDemo">Beispiel-Element auswählen</button>
      </div>'''

TOOLBAR_RIGHT_HTML = r'''
      <button type="button" class="btn active" data-mode="split">Nebeneinander</button>
      <button type="button" class="btn" data-mode="editor">SVG-Editor</button>
      <button type="button" class="btn" data-mode="curtain">Vorher / Nachher</button>
      <button type="button" class="btn" data-mode="code">SVG-Code</button>
      <span class="sep"></span>
      <button type="button" class="btn icon" id="btnUndo" title="Rückgängig (⌘Z)" disabled>↶</button>
      <button type="button" class="btn icon" id="btnRedo" title="Wiederholen (⇧⌘Z)" disabled>↷</button>
      <button type="button" class="btn" id="btnResetAll" title="Auf Original-GEX45-Output zurücksetzen">Reset</button>
      <span class="sep"></span>
      <button type="button" class="btn rulers active" id="btnRulers" title="Lineale &amp; Hilfslinien ein-/ausblenden">Lineale: An</button>
      <button type="button" class="btn snap active" id="btnSnap" title="Magnetisches Einrasten (Alt deaktiviert temporär)">Snap: An</button>
      <button type="button" class="btn wire" id="btnWire">Konturen: Aus</button>
      <button type="button" class="btn play" id="btnPlay">▶ Aufbau</button>
      <input type="range" class="range" id="rngBuild" min="0" max="100" value="100" title="Vektor-Aufbau simulieren">
      <button type="button" class="btn copy" id="btnCopy">SVG kopieren</button>
      <button type="button" class="btn primary" id="btnDl">SVG herunterladen</button>'''

SIDEBAR_HTML = r'''
    <aside class="sidebar">
      <div class="stabs">
        <button type="button" class="stab active" data-stab="inspector">Inspektor</button>
        <button type="button" class="stab" data-stab="layers">Elemente <span class="cnt" id="layerCnt">0</span></button>
        <button type="button" class="stab" data-stab="texts">Texte <span class="cnt" id="txtCnt">0</span></button>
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
    </aside>'''


def build_demo_html(cases_js: str) -> str:
    js_core = SHARED_JS_CORE.replace("__DEMO_PICK_CARD__", DEMO_PICK_CARD)
    return f'''<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Unlimited-SVG · Interaktiver Vektor- &amp; Ausrichtungs-Editor (GEX45 Local-AI-Test)</title>
<style>{SHARED_CSS}</style>
</head>
<body>
<div class="app">
  <header class="topbar">
    <div class="brand"><span class="dot"></span><div>
      <div class="bsub">CH. LOCAL AI · EIGENER TEST AUF GEX45 (RTX PRO 4000 BLACKWELL · 24 GB) · SVG VEKTOR-EDITOR</div>
      <div class="btitle" id="topTitle">Baidu Unlimited-SVG · Live-Test im cdbLAB</div>
    </div></div>
    <div class="pills" id="metaPills"></div>
  </header>
  <div class="casebar">
    <div class="tgroup" id="caseBtns"></div>
    <div class="tgroup">{TOOLBAR_RIGHT_HTML}</div>
  </div>
  <div class="main">
    <div class="canvas-area" id="canvasArea"></div>
    {SIDEBAR_HTML}
  </div>
</div>
<script>
const CASES = {cases_js};
let curIdx = 1;
{js_core}

function renderView() {{
  const area = document.getElementById('canvasArea');
  area.innerHTML = '';
  area.classList.toggle('wireframe', wire);
  const c = CASES[curIdx];
  if (mode === 'split') {{
    const sp = document.createElement('div'); sp.className = 'split';
    sp.innerHTML = `<div class="pane"><div class="phead"><span>ORIGINAL (RASTER-PNG)</span><span>1600 px Input</span></div><div class="stage"><div class="stage-inner"><img src="${{c.orig}}" alt="Original"></div></div></div>` + buildSvgPaneHtml('GEX45 SVG-EDITOR');
    area.appendChild(sp);
    document.getElementById('svgMount').appendChild(masterSvg);
    wireZoomControls(); wireStageInteractions(); applyZoom();
  }} else if (mode === 'editor') {{
    const sg = document.createElement('div'); sg.className = 'single';
    sg.innerHTML = buildSvgPaneHtml('VOLLBILD SVG-VEKTOR-EDITOR (GEX45)');
    area.appendChild(sg);
    document.getElementById('svgMount').appendChild(masterSvg);
    wireZoomControls(); wireStageInteractions(); applyZoom();
  }} else if (mode === 'curtain') {{
    const cw = document.createElement('div'); cw.className = 'curtain-wrap';
    cw.innerHTML = `
      <span class="curtain-tag" style="left:14px;background:#0F172A;color:#fff">ORIGINAL PNG</span>
      <span class="curtain-tag" style="right:14px;background:#065F46;color:#6EE7B7">GEX45 UNLIMITED-SVG</span>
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

function loadCase(idx) {{
  curIdx = idx; selectedEls = []; userGuides = []; buildPct = 100; zoom = 1; baseFitW = 0; undoStack = []; redoStack = [];
  document.getElementById('rngBuild').value = '100';
  const c = CASES[idx];
  document.getElementById('topTitle').textContent = c.title + ' — ' + c.sub;
  document.getElementById('metaPills').innerHTML = `
    <span class="pill acc">RTX PRO 4000 Blackwell · 24 GB</span>
    <span class="pill ok">${{c.wall_s.toFixed(1).replace('.',',')}} s · ${{c.tokens}} Tokens (${{c.tok_per_s.toFixed(1).replace('.',',')}} tok/s)</span>
    <span class="pill">Peak VRAM ${{c.peak_vram_gb.toFixed(2).replace('.',',')}} GB</span>
    <span class="pill">${{c.shapes}} Shapes · ${{c.texts_count}} &lt;text&gt; · ${{(c.svg_bytes/1024).toFixed(1).replace('.',',')}} KB</span>`;
  document.querySelectorAll('.case-btn').forEach((b, i) => b.classList.toggle('active', i === idx));

  const doc = new DOMParser().parseFromString(c.svg, 'image/svg+xml');
  masterSvg = doc.documentElement;
  if (!masterSvg.getAttribute('xmlns')) masterSvg.setAttribute('xmlns', SVG_NS);
  ensureUiLayer(); indexSvgNodes();
  masterSvg.addEventListener('pointerdown', onSvgPointerDown);
  masterSvg.addEventListener('dblclick', onSvgDblClick);
  renderView(); renderInspector(); renderLayerList(); renderTextList(); pushHistory();
}}

const cb = document.getElementById('caseBtns');
CASES.forEach((c, i) => {{
  const b = document.createElement('button'); b.type = 'button'; b.className = 'btn case-btn'; b.textContent = c.title;
  b.addEventListener('click', () => loadCase(i)); cb.appendChild(b);
}});
wireSharedToolbar();
document.getElementById('btnResetAll').addEventListener('click', () => {{ loadCase(curIdx); showToast('Original-Output wiederhergestellt'); }});
document.getElementById('btnDl').addEventListener('click', () => {{
  const blob = new Blob([getSvgStr()], {{ type: 'image/svg+xml;charset=utf-8' }});
  const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = CASES[curIdx].id + '-edited.svg'; a.click();
  showToast('SVG heruntergeladen'); setTimeout(() => URL.revokeObjectURL(a.href), 1500);
}});
loadCase(1);
</script>
</body></html>'''


def build_gex45_module() -> str:
    js_core = SHARED_JS_CORE.replace("__DEMO_PICK_CARD__", "")
    html_tpl = f'''<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Unlimited-SVG Vektor-Editor · __TITLE__</title>
<style>{SHARED_CSS}</style>
</head>
<body>
<div class="app">
  <header class="topbar">
    <div class="brand"><span class="dot"></span><div>
      <div class="bsub">cdbLAB · GEX45 LOKALER KI-SERVER · BAIDU UNLIMITED-SVG (MIT) · VEKTOR-EDITOR</div>
      <div class="btitle">__TITLE__</div>
    </div></div>
    <div class="pills">
      <span class="pill acc">__GPU__</span>
      <span class="pill ok">__WALL_S__ s · __TOKENS__ Tokens (__TPS__ tok/s)</span>
      <span class="pill">Peak VRAM __VRAM__ GB · Temp __TEMP__</span>
      <span class="pill">__SHAPES__ Shapes · __TEXTS_N__ &lt;text&gt;</span>
      <span class="pill ok">ViewBox: __CROP_LBL__ · IDs bereinigt: __IDS_FIXED__</span>
    </div>
  </header>
  <div class="casebar">
    <div class="tgroup">{TOOLBAR_RIGHT_HTML}</div>
  </div>
  <div class="main">
    <div class="canvas-area" id="canvasArea"></div>
    {SIDEBAR_HTML}
  </div>
</div>
<script>
const ORIG_URI = __ORIG_JSON__;
const INITIAL_SVG = __SVG_JSON__;
const DL_NAME = __DL_JSON__;
{js_core}

function renderView() {{
  const area = document.getElementById('canvasArea');
  area.innerHTML = '';
  area.classList.toggle('wireframe', wire);
  if (mode === 'split') {{
    const sp = document.createElement('div'); sp.className = 'split';
    sp.innerHTML = `<div class="pane"><div class="phead"><span>ORIGINAL-UPLOAD</span><span>Input</span></div><div class="stage"><div class="stage-inner"><img src="${{ORIG_URI}}" alt="Original"></div></div></div>` + buildSvgPaneHtml('GEX45 SVG-EDITOR');
    area.appendChild(sp);
    document.getElementById('svgMount').appendChild(masterSvg);
    wireZoomControls(); wireStageInteractions(); applyZoom();
  }} else if (mode === 'editor') {{
    const sg = document.createElement('div'); sg.className = 'single';
    sg.innerHTML = buildSvgPaneHtml('VOLLBILD SVG-VEKTOR-EDITOR (GEX45)');
    area.appendChild(sg);
    document.getElementById('svgMount').appendChild(masterSvg);
    wireZoomControls(); wireStageInteractions(); applyZoom();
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
  selectedEls = []; userGuides = []; buildPct = 100; zoom = 1; baseFitW = 0; undoStack = []; redoStack = [];
  document.getElementById('rngBuild').value = '100';
  const doc = new DOMParser().parseFromString(INITIAL_SVG, 'image/svg+xml');
  masterSvg = doc.documentElement;
  if (!masterSvg.getAttribute('xmlns')) masterSvg.setAttribute('xmlns', SVG_NS);
  ensureUiLayer(); indexSvgNodes();
  masterSvg.addEventListener('pointerdown', onSvgPointerDown);
  masterSvg.addEventListener('dblclick', onSvgDblClick);
  renderView(); renderInspector(); renderLayerList(); renderTextList(); pushHistory();
}}

wireSharedToolbar();
document.getElementById('btnResetAll').addEventListener('click', () => {{ initSvg(); showToast('Original-Output wiederhergestellt'); }});
document.getElementById('btnDl').addEventListener('click', () => {{
  const blob = new Blob([getSvgStr()], {{ type: 'image/svg+xml;charset=utf-8' }});
  const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = DL_NAME; a.click();
  showToast('SVG heruntergeladen'); setTimeout(() => URL.revokeObjectURL(a.href), 1500);
}});
initSvg();
</script>
</body></html>'''

    return (
        '"""Self-contained interactive HTML5 Unlimited-SVG Pro Vector Studio (GEX45 cdbLAB)."""\n'
        'import html as _h\n'
        'import json\n\n'
        '_TEMPLATE = ' + repr(html_tpl) + '\n\n'
        'def render_studio_html(orig_data_uri: str, svg_code: str, meta: dict, filename: str = "zeichnung.svg") -> str:\n'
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
        '        "__ORIG_JSON__": json.dumps(orig_data_uri).replace("</", "<\\\\/"),\n'
        '        "__SVG_JSON__": json.dumps(svg_code).replace("</", "<\\\\/"),\n'
        '        "__DL_JSON__": json.dumps(dl_name),\n'
        '    }\n'
        '    out = _TEMPLATE\n'
        '    for k, v in repls.items():\n'
        '        out = out.replace(k, v)\n'
        '    return out\n'
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--emit-gex45", default="", help="Optional path to emit studio_html.py for GEX45")
    args = ap.parse_args()

    src = TARGET_DEMO.read_text(encoding="utf-8")
    m = re.search(r"const CASES = (\[.*?\]);", src, re.S)
    if not m:
        raise RuntimeError("Could not find CASES JSON payload in existing HTML!")
    demo_out = build_demo_html(m.group(1))
    TARGET_DEMO.write_text(demo_out, encoding="utf-8")
    print(f"Wrote {TARGET_DEMO} ({len(demo_out):,} bytes)")

    if args.emit_gex45:
        p = Path(args.emit_gex45)
        mod = build_gex45_module()
        p.write_text(mod, encoding="utf-8")
        print(f"Wrote GEX45 module {p} ({len(mod):,} bytes)")


if __name__ == "__main__":
    main()
