"""Wrap the figure SVGs into self-contained, editable HTML pages.

Run fig1.py / fig2.py / fig3.py / fig4.py / fig5.py first (they write PNG + SVG), then this script.
"""
import html
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "docs", "diagrams", "vision_upgrade")

FIGS = [
    ("fig1_target_architecture", "图 1 · 小艺视觉升级系统架构 — 目标版"),
    ("fig2_compromise_architecture", "图 2 · 小艺视觉升级系统架构 — 妥协版"),
    ("fig3_encyclopedia_multi_path", "图 3 · 百科推荐多链路方案详解"),
    ("fig4_capture_recommend_sequence", "图 4 · 小艺视觉相机帧采集与推荐系统 · 端云时序"),
    ("fig5_encyclopedia_search_sequence", "图 5 · 小艺视觉升级 · 百科搜索链路时序（样图）"),
]

FONT_FALLBACK = [
    ("'WenQuanYi Micro Hei'", "'WenQuanYi Micro Hei', 'Microsoft YaHei', 'PingFang SC', 'Noto Sans CJK SC'"),
    ("'DejaVu Sans Mono'", "'DejaVu Sans Mono', Consolas, Menlo, monospace"),
]

TEMPLATE = r"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
  body { margin: 0; background: #E5E7EB; font-family: system-ui, "Microsoft YaHei", "PingFang SC", sans-serif; }
  #bar { position: sticky; top: 0; z-index: 30; display: flex; flex-wrap: wrap; gap: 6px; align-items: center;
         padding: 8px 12px; background: #1F2937; color: #F9FAFB; font-size: 13px; }
  #bar strong { margin-right: 8px; }
  #bar button { border: 1px solid #4B5563; background: #374151; color: #F9FAFB; border-radius: 6px;
                padding: 4px 10px; font-size: 13px; cursor: pointer; }
  #bar button:hover { background: #4B5563; }
  #bar button.on { background: #2563EB; border-color: #2563EB; }
  #bar .sep { width: 1px; height: 20px; background: #4B5563; margin: 0 4px; }
  #help { width: 100%; color: #CBD5E1; font-size: 12px; line-height: 1.5; }
  #wrap { padding: 16px; overflow: auto; }
  #stage { position: relative; margin: 0 auto; background: #fff; box-shadow: 0 2px 12px rgba(0,0,0,.15); }
  #stage > svg { display: block; width: 100%; height: auto; user-select: none; -webkit-user-select: none; }
  body.m-text #stage svg text { cursor: text; }
  body.m-text #stage svg text:hover { fill: #2563EB; }
  body.m-move #stage svg { cursor: crosshair; }
  body.m-move #stage svg g.el:hover { cursor: move; }
  body.m-add #stage svg { cursor: copy; }
  #stage svg .sel { filter: drop-shadow(0 0 2px #2563EB) drop-shadow(0 0 2px #2563EB); }
  #editor { position: absolute; z-index: 40; padding: 2px 4px; border: 2px solid #2563EB; border-radius: 4px;
            background: #fff; color: #111827; line-height: 1.25; resize: both; box-shadow: 0 4px 16px rgba(0,0,0,.2);
            font-family: "Microsoft YaHei", "PingFang SC", "WenQuanYi Micro Hei", sans-serif; }
  #band { position: absolute; z-index: 35; border: 1px dashed #2563EB; background: rgba(37,99,235,.08);
          pointer-events: none; }
  #toast { position: fixed; right: 16px; bottom: 16px; z-index: 50; background: #111827; color: #fff;
           padding: 8px 14px; border-radius: 6px; font-size: 13px; opacity: 0; transition: opacity .3s; }
</style>
</head>
<body class="m-text">
<div id="bar">
  <strong>__TITLE__</strong>
  <button data-mode="text" class="on" title="点击任意文字直接修改">✎ 改文字</button>
  <button data-mode="move" title="点选 / Shift 多选后拖动；在空白处或按住 Ctrl 拖框框选">✥ 移动 / 框选</button>
  <button data-mode="add" title="在画布上点一下，新建一行文字">＋ 加文字</button>
  <span class="sep"></span>
  <button id="undo" title="Ctrl+Z">↶ 撤销</button>
  <button id="del" title="Delete">删除所选</button>
  <span class="sep"></span>
  <button id="zoomout">－</button><span id="zv">适应</span><button id="zoomin">＋</button><button id="fit">适应宽度</button>
  <span class="sep"></span>
  <button id="savehtml" title="下载包含修改的 HTML，下次直接打开继续改">保存 HTML</button>
  <button id="savesvg" title="可导入 PPT / Figma / draw.io">导出 SVG</button>
  <button id="savepng">导出 PNG</button>
  <div id="help">改文字：点文字即可改，Enter 确认，Shift+Enter 换行，清空后确认即删除该行。
    移动：点选元素（Shift 多选）后拖动；在空白处或按住 Ctrl 拖框，可把一个模块的框、文字、角标一起框选再拖。方向键微调，Delete 删除。
    改完点「保存 HTML」下载新文件（连线不会自动跟随，移动模块后需单独挪线）。</div>
</div>
<div id="wrap"><div id="stage">
__SVG__
</div></div>
<div id="toast"></div>
<script>
(() => {
  const stage = document.getElementById('stage');
  const svg = stage.querySelector('svg');
  const axes = svg.querySelector('g[id^="axes_"]');
  const NS = 'http://www.w3.org/2000/svg';
  let mode = 'text', zoom = 0, dirty = false;
  const hist = [];
  let sel = new Set();

  const toast = (msg) => {
    const t = document.getElementById('toast');
    t.textContent = msg; t.style.opacity = 1;
    clearTimeout(toast._h); toast._h = setTimeout(() => { t.style.opacity = 0; }, 1600);
  };

  for (const g of axes.children) if (g.tagName === 'g') g.classList.add('el');

  const snapshot = () => {
    hist.push(axes.innerHTML);
    if (hist.length > 80) hist.shift();
    dirty = true;
  };
  const clearSel = () => { sel.forEach(g => g.classList.remove('sel')); sel = new Set(); };
  const select = (g, add) => {
    if (!add) clearSel();
    if (add && sel.has(g)) { sel.delete(g); g.classList.remove('sel'); return; }
    sel.add(g); g.classList.add('sel');
  };
  const elOf = (n) => {
    while (n && n !== svg) {
      if (n.parentNode === axes) return n;
      n = n.parentNode;
    }
    return null;
  };
  const svgPt = (e) => {
    const p = svg.createSVGPoint();
    p.x = e.clientX; p.y = e.clientY;
    return p.matrixTransform(svg.getScreenCTM().inverse());
  };
  const moveBy = (g, dx, dy) => {
    if (g.dataset.t0 === undefined) g.dataset.t0 = g.getAttribute('transform') || '';
    const x = (+g.dataset.dx || 0) + dx, y = (+g.dataset.dy || 0) + dy;
    g.dataset.dx = x; g.dataset.dy = y;
    g.setAttribute('transform', `translate(${x.toFixed(2)} ${y.toFixed(2)}) ${g.dataset.t0}`.trim());
  };
  const isBackground = (g) => {
    const r = g.getBoundingClientRect(), s = svg.getBoundingClientRect();
    return r.width * r.height > 0.04 * s.width * s.height;
  };

  // ---------- 文字编辑
  let editing = null;
  const userFontSize = (t) => parseFloat(getComputedStyle(t).fontSize) || 10;
  const editText = (t, isNew) => {
    if (editing) editing.commit();
    const r = t.getBoundingClientRect(), sr = stage.getBoundingClientRect();
    const scale = svg.getScreenCTM().a;
    const fs = Math.max(userFontSize(t) * scale, 12);
    const ta = document.createElement('textarea');
    ta.id = 'editor';
    ta.value = t.textContent;
    ta.style.left = Math.max(0, r.left - sr.left - 6) + 'px';
    ta.style.top = Math.max(0, r.top - sr.top - 6) + 'px';
    ta.style.fontSize = fs + 'px';
    ta.style.width = Math.max(r.width + fs * 4, 160) + 'px';
    ta.rows = 1;
    const fit = () => { ta.style.height = 'auto'; ta.style.height = ta.scrollHeight + 4 + 'px'; };
    stage.appendChild(ta);
    fit(); ta.focus(); ta.select();
    let done = false;
    const finish = (ok) => {
      if (done) return; done = true;
      editing = null;
      const val = ta.value;
      ta.remove();
      if (!ok) { if (isNew) { const g = elOf(t); g && g.remove(); } return; }
      if (val === t.textContent && !isNew) return;
      if (!isNew) snapshot();
      const lines = val.split('\n');
      if (lines.length === 1 && lines[0] === '') {
        const g = elOf(t);
        t.remove();
        if (g && !g.querySelector('text')) g.remove();
        return;
      }
      t.textContent = lines[0];
      const lh = userFontSize(t) * 1.3;
      let prev = t;
      for (let i = 1; i < lines.length; i++) {
        const c = t.cloneNode(false);
        c.textContent = lines[i];
        c.setAttribute('transform', `translate(0 ${(lh * i).toFixed(2)}) ${t.getAttribute('transform') || ''}`.trim());
        prev.after(c); prev = c;
      }
    };
    editing = { commit: () => finish(true) };
    ta.addEventListener('input', fit);
    ta.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); finish(true); }
      else if (e.key === 'Escape') { e.preventDefault(); finish(false); }
      e.stopPropagation();
    });
    ta.addEventListener('blur', () => finish(true));
  };

  const addText = (e) => {
    snapshot();
    const p = svgPt(e);
    const g = document.createElementNS(NS, 'g');
    g.classList.add('el');
    const t = document.createElementNS(NS, 'text');
    t.setAttribute('x', p.x.toFixed(2)); t.setAttribute('y', p.y.toFixed(2));
    t.setAttribute('style', "font-size: 8px; font-family: 'WenQuanYi Micro Hei', 'Microsoft YaHei', 'PingFang SC', sans-serif; fill: #1F2937");
    t.textContent = '新文字';
    g.appendChild(t); axes.appendChild(g);
    editText(t, true);
  };

  // ---------- 指针
  let drag = null;
  svg.addEventListener('pointerdown', (e) => {
    if (e.button !== 0) return;
    if (mode === 'text') {
      const t = e.target.closest('text');
      if (t) { e.preventDefault(); editText(t, false); }
      return;
    }
    if (mode === 'add') { e.preventDefault(); addText(e); return; }
    e.preventDefault();
    const g = elOf(e.target);
    const band = e.ctrlKey || e.metaKey || e.altKey || !g || (isBackground(g) && !sel.has(g));
    if (band) {
      const sr = stage.getBoundingClientRect();
      const b = document.createElement('div');
      b.id = 'band'; stage.appendChild(b);
      drag = { type: 'band', x0: e.clientX, y0: e.clientY, b, sr, add: e.shiftKey };
    } else {
      if (!sel.has(g)) select(g, e.shiftKey);
      else if (e.shiftKey) { select(g, true); return; }
      drag = { type: 'move', last: svgPt(e), moved: false };
    }
    svg.setPointerCapture(e.pointerId);
  });
  svg.addEventListener('pointermove', (e) => {
    if (!drag) return;
    if (drag.type === 'move') {
      const p = svgPt(e);
      const dx = p.x - drag.last.x, dy = p.y - drag.last.y;
      if (!drag.moved) { if (Math.abs(dx) + Math.abs(dy) < 0.5) return; snapshot(); drag.moved = true; }
      sel.forEach(g => moveBy(g, dx, dy));
      drag.last = p;
    } else {
      const { x0, y0, b, sr } = drag;
      const x = Math.min(x0, e.clientX), y = Math.min(y0, e.clientY);
      Object.assign(b.style, { left: (x - sr.left) + 'px', top: (y - sr.top) + 'px',
        width: Math.abs(e.clientX - x0) + 'px', height: Math.abs(e.clientY - y0) + 'px' });
      drag.rect = { l: x, t: y, r: Math.max(x0, e.clientX), b: Math.max(y0, e.clientY) };
    }
  });
  svg.addEventListener('pointerup', () => {
    if (!drag) return;
    if (drag.type === 'band') {
      drag.b.remove();
      if (!drag.add) clearSel();
      const R = drag.rect;
      if (R && R.r - R.l > 3) {
        for (const g of axes.children) {
          if (g.tagName !== 'g') continue;
          const r = g.getBoundingClientRect();
          if (r.width === 0 && r.height === 0) continue;
          if (r.left >= R.l && r.right <= R.r && r.top >= R.t && r.bottom <= R.b) { sel.add(g); g.classList.add('sel'); }
        }
        toast(`已选中 ${sel.size} 个元素，拖动其中任一个即可整体移动`);
      }
    }
    drag = null;
  });

  // ---------- 按钮与快捷键
  const setMode = (m) => {
    mode = m;
    document.body.className = 'm-' + m;
    document.querySelectorAll('#bar [data-mode]').forEach(b => b.classList.toggle('on', b.dataset.mode === m));
    if (m !== 'move') clearSel();
  };
  document.querySelectorAll('#bar [data-mode]').forEach(b => b.addEventListener('click', () => setMode(b.dataset.mode)));
  const undo = () => {
    if (editing) editing.commit();
    if (!hist.length) { toast('没有可撤销的操作'); return; }
    axes.innerHTML = hist.pop();
    sel = new Set();
  };
  const del = () => {
    if (!sel.size) { toast('先在「移动 / 框选」模式下选中元素'); return; }
    snapshot(); sel.forEach(g => g.remove()); sel = new Set();
  };
  document.getElementById('undo').onclick = undo;
  document.getElementById('del').onclick = del;
  document.addEventListener('keydown', (e) => {
    if (e.target.tagName === 'TEXTAREA') return;
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'z') { e.preventDefault(); undo(); }
    else if ((e.key === 'Delete' || e.key === 'Backspace') && sel.size) { e.preventDefault(); del(); }
    else if (sel.size && e.key.startsWith('Arrow')) {
      e.preventDefault();
      const s = e.shiftKey ? 5 : 0.5;
      const d = { ArrowLeft: [-s, 0], ArrowRight: [s, 0], ArrowUp: [0, -s], ArrowDown: [0, s] }[e.key];
      snapshot(); sel.forEach(g => moveBy(g, d[0], d[1]));
    }
  });

  const natural = parseFloat(svg.getAttribute('width')) * (svg.getAttribute('width').endsWith('pt') ? 4 / 3 : 1);
  const applyZoom = () => {
    const fitW = Math.max(320, document.getElementById('wrap').clientWidth - 32);
    const w = zoom ? natural * zoom : fitW;
    stage.style.width = w + 'px';
    document.getElementById('zv').textContent = zoom ? Math.round(zoom * 100) + '%' : '适应';
  };
  const curZoom = () => zoom || stage.clientWidth / natural;
  document.getElementById('zoomin').onclick = () => { zoom = Math.min(4, curZoom() * 1.25); applyZoom(); };
  document.getElementById('zoomout').onclick = () => { zoom = Math.max(0.2, curZoom() / 1.25); applyZoom(); };
  document.getElementById('fit').onclick = () => { zoom = 0; applyZoom(); };
  window.addEventListener('resize', () => { if (!zoom) applyZoom(); });
  applyZoom();

  const baseName = (decodeURIComponent(location.pathname.split('/').pop() || '__NAME__.html')).replace(/\.html?$/i, '');
  const download = (blob, name) => {
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob); a.download = name;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 2000);
  };
  const cleanSvg = () => {
    const c = svg.cloneNode(true);
    c.querySelectorAll('.sel').forEach(n => n.classList.remove('sel'));
    return c;
  };
  document.getElementById('savehtml').onclick = () => {
    if (editing) editing.commit();
    const doc = document.documentElement.cloneNode(true);
    doc.querySelectorAll('#editor, #band').forEach(n => n.remove());
    doc.querySelectorAll('.sel').forEach(n => n.classList.remove('sel'));
    const st = doc.querySelector('#stage'); if (st) st.removeAttribute('style');
    const b = doc.querySelector('body'); if (b) b.className = 'm-text';
    download(new Blob(['<!doctype html>\n' + doc.outerHTML], { type: 'text/html' }), baseName + '.html');
    dirty = false; toast('已下载 HTML');
  };
  const svgText = () => '<?xml version="1.0" encoding="utf-8"?>\n' + new XMLSerializer().serializeToString(cleanSvg());
  document.getElementById('savesvg').onclick = () => {
    download(new Blob([svgText()], { type: 'image/svg+xml' }), baseName + '.svg');
  };
  document.getElementById('savepng').onclick = () => {
    const img = new Image();
    const url = URL.createObjectURL(new Blob([svgText()], { type: 'image/svg+xml' }));
    img.onload = () => {
      const k = 2, c = document.createElement('canvas');
      c.width = natural * k; c.height = natural * k * svg.viewBox.baseVal.height / svg.viewBox.baseVal.width;
      const ctx = c.getContext('2d');
      ctx.fillStyle = '#fff'; ctx.fillRect(0, 0, c.width, c.height);
      ctx.drawImage(img, 0, 0, c.width, c.height);
      URL.revokeObjectURL(url);
      c.toBlob(b => download(b, baseName + '.png'), 'image/png');
    };
    img.src = url;
  };
  window.addEventListener('beforeunload', (e) => { if (dirty) { e.preventDefault(); e.returnValue = ''; } });
})();
</script>
</body>
</html>
"""


def build(name, title):
    with open(os.path.join(OUT, name + ".svg"), encoding="utf-8") as f:
        svg = f.read()
    svg = re.sub(r"^.*?(?=<svg)", "", svg, flags=re.S)
    svg = re.sub(r"<metadata>.*?</metadata>\s*", "", svg, flags=re.S)
    for a, b in FONT_FALLBACK:
        svg = svg.replace(a, b)
    page = TEMPLATE.replace("__TITLE__", html.escape(title)).replace("__NAME__", name).replace("__SVG__", svg)
    with open(os.path.join(OUT, name + ".html"), "w", encoding="utf-8") as f:
        f.write(page)


if __name__ == "__main__":
    for n, t in FIGS:
        build(n, t)
