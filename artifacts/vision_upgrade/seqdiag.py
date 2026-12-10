"""时序图的公共画法（图 4、图 5 共用）。

时序条目：
  ("msg", src, dst, label, kind, tags)       kind: req / ret
  ("self", lane, label, tags)
  ("phase", label, color)
  ("frag", "open" / "else" / "close", name, guard, lane_from, lane_to[, inset])
  ("ref", label, lane_from, lane_to)         引用另一张时序图
"""

import re

from vu_common import CLD, DOUBT, INK, MUTED, NEW, VIS, FancyArrowPatch, FancyBboxPatch, canvas, plt, save, title

DIFF = "#D97706"
END_BG, CLD_BAND = "#FFF7ED", "#EFF6FF"

FS = 7.6
FS2 = 9.6
LH2 = 2.75
ROW = 5.0
SELF_ROW = 6.4
HEAD_TOP = 9.0
HEAD_H = 7.4
LEG_H = 8.0


def tw(text, fs):
    return sum((0.56 if ord(c) < 128 else 1.0) * fs / 7.2 for c in text)


def wrap(text, fs, width):
    out = []
    for para in text.split("\n"):
        tokens = re.findall(r"[A-Za-z0-9_.\-/]+|.", para)
        line = ""
        for tok in tokens:
            if line and tw(line + tok, fs) > width and tok not in "，。、；：）」":
                out.append(line.rstrip())
                line = tok.lstrip()
            else:
                line += tok
        out.append(line)
    return out


def item_height(it):
    k = it[0]
    if k == "msg":
        return ROW
    if k == "self":
        return SELF_ROW + 2.3 * it[2].count("\n")
    if k == "phase":
        return 5.2
    if k == "frag":
        return {"open": 4.2, "else": 4.2, "close": 1.8}[it[1]]
    if k == "ref":
        return 6.4
    return 0


def tag(ax, x, y, t):
    c = DOUBT if t.startswith("Q") else (NEW if t.startswith("C") or t in ("共用", "已定") else DIFF)
    w = tw(t, 7.0) + 1.4
    ax.add_patch(FancyBboxPatch((x, y - 1.15), w, 2.3, boxstyle="round,pad=0,rounding_size=0.8", fc=c, ec="none",
                                zorder=8))
    ax.text(x + w / 2, y, t, fontsize=7.0, color="white", ha="center", va="center", weight="bold", zorder=9)
    return w


def right_edge(ax, t):
    r = ax.figure.canvas.get_renderer()
    bb = t.get_window_extent(renderer=r)
    return ax.transData.inverted().transform((bb.x1, bb.y1))[0]


def side_box(ax, x, ytop, w, h):
    ax.add_patch(FancyBboxPatch((x, ytop - h), w, h, boxstyle="round,pad=0,rounding_size=0.8", fc="white",
                                ec="#CBD5E1", lw=1.0, zorder=0))


def tagged_lines(ax, x, y, w, items, fs=FS2, lh=LH2, gap=1.1):
    """右栏里的「角标 + 自动换行文字」条目，返回下一行的 y。"""
    for code, txt in items:
        tag(ax, x, y, code)
        for ln in wrap(txt, fs, w - 4.4):
            ax.text(x + 4.4, y, ln, fontsize=fs, color=INK, va="center")
            y -= lh
        y -= gap
    return y


def section(ax, x, y, w, head):
    ax.plot([x, x + w], [y + 1.2, y + 1.2], color="#E2E8F0", lw=1.0)
    ax.text(x, y - 0.6, head, fontsize=11, color=INK, weight="bold", va="center")
    return y - 3.6


def render(*, W, lanes, seq, n_end, name, heading, sub, side, legend_items, x0=11.0, dx=18.4, head_w=16.4):
    """lanes: [(名称, 副标题, 颜色, 是否共用)]；前 n_end 条是端侧。side(ax, x, ytop, w, h) 画右栏。"""
    lx = [x0 + i * dx for i in range(len(lanes))]
    right = lx[-1] + head_w / 2 + 1.3
    body = sum(item_height(it) for it in seq)
    H = HEAD_TOP + 2.6 + HEAD_H + 2.0 + body + 2.0 + LEG_H + 2.0

    def side_color(lane):
        return VIS if lane < n_end else CLD

    fig, ax = canvas(W, H)
    title(ax, H, heading, sub)

    top = H - HEAD_TOP
    bottom = 2.0 + LEG_H + 2.0
    end_l, end_r = lx[0] - head_w / 2 - 0.8, (lx[n_end - 1] + lx[n_end]) / 2
    ax.add_patch(FancyBboxPatch((end_l, bottom - 0.5), end_r - end_l - 0.4, top - bottom + 0.5,
                                boxstyle="round,pad=0,rounding_size=0.8", fc=END_BG, ec=VIS, lw=1.0, zorder=0))
    ax.add_patch(FancyBboxPatch((end_r + 0.4, bottom - 0.5), right - end_r - 0.4, top - bottom + 0.5,
                                boxstyle="round,pad=0,rounding_size=0.8", fc=CLD_BAND, ec=CLD, lw=1.0,
                                ls=(0, (5, 3)), zorder=0))
    ax.text(end_l + 1.0, top - 1.3, "端侧", fontsize=8.5, color=VIS, weight="bold", va="center", zorder=1)
    ax.text(end_r + 1.4, top - 1.3, "云侧", fontsize=8.5, color=CLD, weight="bold", va="center", zorder=1)

    hy = top - 2.6 - HEAD_H
    for x, lane in zip(lx, lanes):
        lname, lsub, c = lane[:3]
        shared = len(lane) > 3 and lane[3]
        ax.add_patch(FancyBboxPatch((x - head_w / 2, hy), head_w, HEAD_H - 0.6,
                                    boxstyle="round,pad=0,rounding_size=0.6", fc="white", ec=c,
                                    lw=2.4 if shared else 1.5, zorder=3))
        ax.text(x, hy + HEAD_H - 2.4, lname, fontsize=8.8, color=INK, weight="bold", ha="center", va="center",
                zorder=4)
        ax.text(x, hy + 1.9, lsub, fontsize=7.0, color=MUTED, ha="center", va="center", zorder=4)
        if shared:
            tag(ax, x + head_w / 2 - tw("共用", 7.0) - 1.0, hy + HEAD_H - 0.6, "共用")
        ax.plot([x, x], [bottom + 0.5, hy], color="#94A3B8", lw=0.9, ls=(0, (3, 2.5)), zorder=1)

    y = hy - 2.0
    frags = []
    for it in seq:
        h = item_height(it)
        k = it[0]
        if k == "phase":
            _, label, c = it
            yy = y - 2.4
            ax.plot([end_l + 0.6, right - 0.6], [yy, yy], color=c, lw=0.9, ls=(0, (1, 1.5)), zorder=2)
            w = tw(label, 8.0) + 2.0
            ax.add_patch(FancyBboxPatch((end_l + 1.0, yy - 1.35), w, 2.7, boxstyle="round,pad=0,rounding_size=1.0",
                                        fc=c, ec="none", zorder=6))
            ax.text(end_l + 1.0 + w / 2, yy, label, fontsize=8.0, color="white", weight="bold", ha="center",
                    va="center", zorder=7)
        elif k == "msg":
            _, a, b, label, kind, tags = it
            yy = y - h + 1.0
            c = side_color(a)
            ls = "-" if kind == "req" else (0, (4, 2.5))
            ax.add_patch(FancyArrowPatch((lx[a], yy), (lx[b], yy), arrowstyle="-|>", mutation_scale=9, color=c,
                                         lw=1.2, ls=ls, shrinkA=0, shrinkB=0, zorder=4))
            t_ = ax.text(min(lx[a], lx[b]) + 1.2, yy + 1.6, label, fontsize=FS, color=INK, va="center", zorder=7,
                         bbox=dict(fc="white", ec="none", pad=0.5, alpha=0.9))
            tx = right_edge(ax, t_) + 1.0
            for t in tags:
                tx += tag(ax, tx, yy + 1.6, t) + 0.5
        elif k == "self":
            _, ln, label, tags = it
            x = lx[ln]
            y1 = y - 1.2
            y2 = y - h + 1.0
            c = side_color(ln)
            ax.plot([x, x + 3.2, x + 3.2], [y1, y1, y2], color=c, lw=1.2, zorder=4)
            ax.add_patch(FancyArrowPatch((x + 3.2, y2), (x, y2), arrowstyle="-|>", mutation_scale=9, color=c,
                                         lw=1.2, shrinkA=0, shrinkB=0, zorder=4))
            t_ = ax.text(x + 4.2, (y1 + y2) / 2, label, fontsize=FS, color=INK, va="center", linespacing=1.35,
                         zorder=7, bbox=dict(fc="white", ec="none", pad=0.5, alpha=0.9))
            tx = right_edge(ax, t_) + 1.0
            for t in tags:
                tx += tag(ax, tx, (y1 + y2) / 2, t) + 0.5
        elif k == "frag":
            _, phase, fname, guard, fa, fb = it[:6]
            inset = it[6] if len(it) > 6 else 0.0
            xl, xr = lx[fa] - 6.0 + inset, lx[fb] + 6.0 - inset
            if phase == "open":
                frags.append([xl, xr, y - 0.6, fname, guard, []])
            elif phase == "else":
                frags[-1][5].append((y - 0.6, guard))
            else:
                xl, xr, ytop, fname, guard0, elses = frags.pop()
                ybot = y - 0.6
                ax.add_patch(plt.Rectangle((xl, ybot), xr - xl, ytop - ybot, fc="none", ec="#475569", lw=0.9,
                                           zorder=3))
                tab_w = tw(fname, 7.4) + 2.4
                ax.add_patch(plt.Polygon([(xl, ytop), (xl + tab_w, ytop), (xl + tab_w, ytop - 1.4),
                                          (xl + tab_w - 0.9, ytop - 2.3), (xl, ytop - 2.3)],
                                         closed=True, fc="#E2E8F0", ec="#475569", lw=0.9, zorder=5))
                ax.text(xl + 1.0, ytop - 1.15, fname, fontsize=7.4, color=INK, weight="bold", va="center", zorder=6)
                ax.text(xl + tab_w + 1.0, ytop - 1.15, f"[{guard0}]", fontsize=7.2, color=MUTED, va="center",
                        zorder=6)
                for ey, eg in elses:
                    ax.plot([xl, xr], [ey, ey], color="#475569", lw=0.9, ls=(0, (4, 2.5)), zorder=3)
                    ax.text(xl + 1.0, ey - 1.15, f"[{eg}]", fontsize=7.2, color=MUTED, va="center", zorder=6)
        elif k == "ref":
            _, label, fa, fb = it
            xl, xr = lx[fa] - 4.0, lx[fb] + 4.0
            yt, yb = y - 0.8, y - h + 0.6
            ax.add_patch(plt.Rectangle((xl, yb), xr - xl, yt - yb, fc="#F8FAFC", ec="#475569", lw=1.0, zorder=5))
            ax.add_patch(plt.Polygon([(xl, yt), (xl + 4.6, yt), (xl + 4.6, yt - 1.4), (xl + 3.7, yt - 2.3),
                                      (xl, yt - 2.3)], closed=True, fc="#E2E8F0", ec="#475569", lw=0.9, zorder=6))
            ax.text(xl + 0.9, yt - 1.15, "ref", fontsize=7.4, color=INK, weight="bold", va="center", zorder=7)
            ax.text((xl + xr) / 2, (yt + yb) / 2, label, fontsize=FS, color=INK, ha="center", va="center", zorder=7)
        y -= h

    side(ax, right + 1.5, H - HEAD_TOP, W - 1.0 - (right + 1.5), top - bottom + 0.5)
    draw_legend(ax, end_l, 2.0, right - end_l, LEG_H, legend_items)
    save(fig, name)


def draw_legend(ax, x, y, w, h, items):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.6", fc="white", ec="#CBD5E1",
                                lw=1.0, zorder=3))
    ax.text(x + 1.2, y + h / 2, "图例", fontsize=8.5, color=INK, weight="bold", va="center", zorder=4)
    cx = x + 8.0
    cy = y + h / 2
    items = [
        ("arrow", VIS, "-", "端侧发起"),
        ("arrow", CLD, "-", "云侧发起"),
        ("arrow", "#64748B", (0, (4, 2.5)), "返回"),
    ] + list(items)
    for kind, a, b, label in items:
        if kind == "arrow":
            ax.add_patch(FancyArrowPatch((cx, cy), (cx + 6, cy), arrowstyle="-|>", mutation_scale=9, color=a,
                                         lw=1.2, ls=b, shrinkA=0, shrinkB=0, zorder=4))
            cx += 7.0
        elif kind == "frag":
            ax.add_patch(plt.Rectangle((cx, cy - 1.2), 6, 2.4, fc="none", ec="#475569", lw=0.9, zorder=4))
            cx += 7.0
        else:
            cx += tag(ax, cx, cy, a) + 1.0
        ax.text(cx, cy, label, fontsize=7.0, color=INK, va="center", zorder=4)
        cx += tw(label, 7.0) + 5.0
