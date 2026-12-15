import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, FancyBboxPatch, Rectangle  # noqa: E402

plt.rcParams["font.family"] = ["WenQuanYi Micro Hei", "DejaVu Sans"]
plt.rcParams["svg.fonttype"] = "none"
plt.rcParams["svg.hashsalt"] = "vision-upgrade"

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "docs", "视觉chips", "diagrams", "vision_upgrade")

INK = "#1F2937"
MUTED = "#6B7280"
GRAY = "#9E9E9E"
HAL, HAL_BG = "#D4A017", "#FFF3CD"
HAL_EDGE = "#F9C74F"
VIS, VIS_BG = "#F8961E", "#FFE8CC"
CLD, CLD_BG = "#4A90E2", "#E7F0FB"
PERC = "#7EA8D9"
AR = "#43AA8B"
APP = "#B07AA1"
NEW = "#16A34A"
ASSUME = "#AAAAAA"
DOUBT = "#DC2626"
TEAL = "#2A9D8F"
PURPLE = "#9D4EDD"

PT = 7.2  # points per canvas unit (figure is 10 units per inch)


def canvas(w, h):
    fig, ax = plt.subplots(figsize=(w / 10, h / 10), dpi=150)
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.set_position([0, 0, 1, 1])
    ax.axis("off")
    return fig, ax


def save(fig, name):
    os.makedirs(OUT, exist_ok=True)
    fig.savefig(os.path.join(OUT, name), facecolor="white")
    fig.savefig(os.path.join(OUT, os.path.splitext(name)[0] + ".svg"), facecolor="white", metadata={"Date": None})
    plt.close(fig)


def title(ax, h, text, sub=None):
    ax.text(2, h - 2.6, text, fontsize=17, color=INK, weight="bold", va="center")
    if sub:
        ax.text(2, h - 5.4, sub, fontsize=10, color=MUTED, va="center")


def panel(ax, x, y, w, h, label, color, fc=None, sub=None, ls=(0, (5, 3)), lw=1.3, fs=10.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.8",
                                fc=fc or "#F8FAFC", ec=color, lw=lw, ls=ls, zorder=0))
    ax.text(x + 1.0, y + h - 1.4, label, fontsize=fs, color=color, weight="bold", va="center", zorder=1)
    if sub:
        ax.text(x + 1.0, y + h - 3.3, sub, fontsize=7.5, color=MUTED, va="center", zorder=1)


def badge(ax, x, y, text, color, fs=6.5):
    w = len(text) * fs / PT * (0.62 if text.isascii() else 1.0) + 1.0
    ax.add_patch(FancyBboxPatch((x - w, y - 0.85), w, 1.7, boxstyle="round,pad=0,rounding_size=0.5",
                                fc=color, ec="none", zorder=6))
    ax.text(x - w / 2, y, text, fontsize=fs, color="white", ha="center", va="center", zorder=7, weight="bold")
    return w


STATUS = {
    "new": ("NEW", NEW),
    "mod": ("改造", VIS),
    "assume": ("假设", ASSUME),
    "doubt": ("存疑", DOUBT),
}


def box(ax, x, y, w, h, t, sub=None, ec=INK, fc="white", fs=9.5, sfs=7.3, lw=1.3, ls="-",
        status=(), tcolor=INK, align="center", z=3, valign="center"):
    status = (status,) if isinstance(status, str) else tuple(status)
    if "assume" in status:
        ec, ls = ASSUME, (0, (4, 2.5))
        fc = "#F4F4F4" if fc == "white" else fc
    if "doubt" in status:
        ec, ls = DOUBT, (0, (4, 2.5))
    if "new" in status:
        lw = 2.3
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.6",
                                fc=fc, ec=ec, lw=lw, ls=ls, zorder=z))
    lt = t.count("\n") + 1
    ls_ = (sub.count("\n") + 1) if sub else 0
    th = lt * fs * 1.3 / PT
    sh = ls_ * sfs * 1.35 / PT
    gap = 0.5 if sub else 0
    top = y + h / 2 + (th + gap + sh) / 2 if valign == "center" else y + h - 0.7
    if align == "center":
        tx, ha = x + w / 2, "center"
    else:
        tx, ha = x + 1.0, "left"
    ax.text(tx, top, t, fontsize=fs, color=tcolor, ha=ha, va="top", weight="bold", linespacing=1.15, zorder=z + 1)
    if sub:
        ax.text(tx, top - th - gap, sub, fontsize=sfs, color=MUTED, ha=ha, va="top", linespacing=1.3, zorder=z + 1)
    bx = x + w + 0.4
    for s in status:
        if s in STATUS:
            label, c = STATUS[s]
            bx -= badge(ax, bx, y + h, label, c) + 0.3


def cross(ax, x, y, w, h, note=None):
    ax.plot([x + 0.6, x + w - 0.6], [y + 0.6, y + h - 0.6], color=DOUBT, lw=2.2, zorder=8)
    ax.plot([x + 0.6, x + w - 0.6], [y + h - 0.6, y + 0.6], color=DOUBT, lw=2.2, zorder=8)
    if note:
        ax.text(x + w / 2, y - 0.9, note, fontsize=7, color=DOUBT, ha="center", va="top", zorder=8)


def dropped(ax, x, y, w, h, t, sub=None, note=None, fs=9.5):
    box(ax, x, y, w, h, t, sub, ec="#BDBDBD", fc="#EEEEEE", fs=fs, tcolor="#9E9E9E")
    cross(ax, x, y, w, h, note)


def cylinder(ax, x, y, w, h, t, sub=None, ec=CLD, fc="white", status=(), fs=9.5, sfs=7.3):
    status = (status,) if isinstance(status, str) else tuple(status)
    lw = 2.3 if "new" in status else 1.3
    e = 1.6
    ax.add_patch(Rectangle((x, y + e / 2), w, h - e, fc=fc, ec="none", zorder=3))
    ax.add_patch(Ellipse((x + w / 2, y + e / 2), w, e, fc=fc, ec=ec, lw=lw, zorder=3))
    ax.plot([x, x], [y + e / 2, y + h - e / 2], color=ec, lw=lw, zorder=4)
    ax.plot([x + w, x + w], [y + e / 2, y + h - e / 2], color=ec, lw=lw, zorder=4)
    ax.add_patch(Ellipse((x + w / 2, y + h - e / 2), w, e, fc=fc, ec=ec, lw=lw, zorder=4))
    lt = t.count("\n") + 1
    ls_ = (sub.count("\n") + 1) if sub else 0
    th, sh = lt * fs * 1.3 / PT, ls_ * sfs * 1.35 / PT
    top = y + (h - e) / 2 + (th + 0.5 + sh) / 2
    ax.text(x + w / 2, top, t, fontsize=fs, color=INK, ha="center", va="top", weight="bold", zorder=5)
    if sub:
        ax.text(x + w / 2, top - th - 0.5, sub, fontsize=sfs, color=MUTED, ha="center", va="top",
                linespacing=1.3, zorder=5)
    bx = x + w + 0.4
    for s in status:
        if s in STATUS:
            label, c = STATUS[s]
            bx -= badge(ax, bx, y + h, label, c) + 0.3


def num(ax, x, y, n, color):
    ax.add_patch(Circle((x, y), 1.05, fc=color, ec="white", lw=0.8, zorder=9))
    ax.text(x, y - 0.05, str(n), fontsize=6.6, color="white", ha="center", va="center", zorder=10, weight="bold")


def route(ax, pts, color=GRAY, lw=1.3, ls="-", n=None, npos=None, label=None, lpos=None, lfs=7.2,
          lha="center", both=False, z=2, lcolor=INK):
    for (x0, y0), (x1, y1) in zip(pts[:-2], pts[1:-1]):
        ax.plot([x0, x1], [y0, y1], color=color, lw=lw, ls=ls, zorder=z, solid_capstyle="butt")
    style = "<|-|>" if (both and len(pts) == 2) else "-|>"
    ax.add_patch(FancyArrowPatch(pts[-2], pts[-1], arrowstyle=style, mutation_scale=11, color=color,
                                 lw=lw, ls=ls, shrinkA=0, shrinkB=0, zorder=z))
    if both and len(pts) > 2:
        ax.add_patch(FancyArrowPatch(pts[1], pts[0], arrowstyle="-|>", mutation_scale=11, color=color,
                                     lw=lw, ls=ls, shrinkA=0, shrinkB=0, zorder=z))
    if n is not None or label:
        if npos is None:
            segs = list(zip(pts[:-1], pts[1:]))
            (a, b) = max(segs, key=lambda s: abs(s[1][0] - s[0][0]) + abs(s[1][1] - s[0][1]))
            npos = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        if n is not None:
            num(ax, npos[0], npos[1], n, color if color not in (GRAY,) else "#6B7280")
        if label:
            lx, ly = lpos if lpos else (npos[0], npos[1] + 1.7)
            ax.text(lx, ly, label, fontsize=lfs, color=lcolor, ha=lha, va="center", zorder=9, linespacing=1.25,
                    bbox=dict(fc="white", ec="none", pad=0.8, alpha=0.92))


def person(ax, x, y, s=1.0, color=GRAY):
    ax.add_patch(Circle((x, y + 1.5 * s), 0.9 * s, fc=color, ec="none", zorder=4))
    ax.add_patch(FancyBboxPatch((x - 1.5 * s, y - 1.4 * s), 3.0 * s, 2.0 * s,
                                boxstyle="round,pad=0,rounding_size=0.9", fc=color, ec="none", zorder=4))


def note(ax, x, y, text, fs=7.5, color=MUTED, ha="left", va="center", z=5, **kw):
    ax.text(x, y, text, fontsize=fs, color=color, ha=ha, va=va, zorder=z, linespacing=1.35, **kw)


def legend(ax, x, y, w, h, items, cols=2, fs=7.3, title_="图例"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.6",
                                fc="white", ec="#CBD5E1", lw=1.0, zorder=3))
    ax.text(x + 1.0, y + h - 1.3, title_, fontsize=8.5, color=INK, weight="bold", va="center", zorder=4)
    rows = (len(items) + cols - 1) // cols
    cw = (w - 2) / cols
    rh = (h - 3.0) / rows
    for i, (kind, txt) in enumerate(items):
        c, r = i // rows, i % rows
        ix, iy = x + 1.0 + c * cw, y + h - 3.0 - r * rh - rh / 2 + 0.2
        if kind[0] == "line":
            ax.plot([ix, ix + 4], [iy, iy], color=kind[1], lw=1.5, ls=kind[2], zorder=4)
        elif kind[0] == "badge":
            badge(ax, ix + 4.2, iy, kind[1], kind[2])
        elif kind[0] == "num":
            num(ax, ix + 2, iy, 1, kind[1])
        elif kind[0] == "cross":
            ax.add_patch(Rectangle((ix + 0.5, iy - 0.8), 3, 1.6, fc="#EEEEEE", ec="#BDBDBD", zorder=4))
            ax.plot([ix + 0.5, ix + 3.5], [iy - 0.8, iy + 0.8], color=DOUBT, lw=1.5, zorder=5)
            ax.plot([ix + 0.5, ix + 3.5], [iy + 0.8, iy - 0.8], color=DOUBT, lw=1.5, zorder=5)
        elif kind[0] == "fill":
            ax.add_patch(Rectangle((ix + 0.5, iy - 0.8), 3, 1.6, fc=kind[1], ec=kind[2], zorder=4))
        ax.text(ix + 5.0, iy, txt, fontsize=fs, color=INK, va="center", zorder=4)
