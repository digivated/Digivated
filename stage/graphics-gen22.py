#!/usr/bin/env python3
"""Digivated graphics gen22 (Dec 5 ~01:20 UTC batch 24, g101-g104), SELF-CONTAINED, phone-legible (min 30px text, full-opacity, weight 700+)."""
import html, math, os, sys

W, H = 1600, 900
FONT = "Inter, 'Helvetica Neue', Arial, sans-serif"
SWOOSH = ("M-30.0,214.5L-17.1,217.6L-4.5,218.9L7.8,218.9L19.7,217.8L31.3,215.5L42.6,212.1L53.4,207.6L63.8,202.1"
          "L73.8,195.6L83.2,188.2L92.2,180.1L100.8,171.2L108.9,161.6L116.7,151.4L124.0,140.7L131.0,129.6L137.8,117.9"
          "L144.2,105.9L150.5,93.5L156.6,80.9L185.1,94.2L171.0,1.5L90.9,50.2L119.4,63.5L118.0,66.6L113.7,75.8L108.0,87.7"
          "L102.3,99.2L96.7,110.2L91.0,120.8L85.3,130.9L79.5,140.5L73.6,149.5L67.5,158.0L61.2,165.9L54.7,173.3L47.8,180.1"
          "L40.5,186.4L32.8,192.1L24.4,197.2L15.2,201.8L5.3,205.7L-5.4,208.8L-17.2,211.3L-30.0,213.5Z")
DMARK = "M0,0 H84 A100,100 0 0 1 84,200 H0 Z M46,46 V154 H84 A54,54 0 0 0 84,46 Z"


def esc(s):
    return html.escape(s, quote=False)


def text(x, top, lines, size, weight=700, fill="#000", lh=None, ls=0, anchor="start", font=None):
    if isinstance(lines, str):
        lines = [lines]
    lh = lh or round(size * 1.2)
    font = font or FONT
    out = []
    for i, ln in enumerate(lines):
        base = top + i * lh + lh / 2 + size * 0.36
        out.append(f'<text x="{x}" y="{base:.1f}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
                   f'fill="{fill}" letter-spacing="{ls}" text-anchor="{anchor}" xml:space="preserve">{esc(ln)}</text>')
    return "".join(out)


def rect(x, y, w, h, rx=0, fill="none", stroke=None, sw=0, opacity=1, extra=""):
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if stroke:
        x, y, w, h, rx = x + sw / 2, y + sw / 2, w - sw, h - sw, max(rx - sw / 2, 0)
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" fill-opacity="{opacity}"{st}{extra}/>'


def circle(cx, cy, r, fill, stroke=None, sw=0, opacity=1):
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" fill-opacity="{opacity}"{st}/>'


def line(x1, y1, x2, y2, stroke, sw=3, dash=None, opacity=1, cap="round"):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{sw}" '
            f'stroke-linecap="{cap}" stroke-opacity="{opacity}"{d}/>')


def path(d, fill="none", stroke=None, sw=0, opacity=1, dash=None, extra=""):
    st = f' stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"' if stroke else ""
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path d="{d}" fill="{fill}" fill-opacity="{opacity}"{st}{da}{extra}/>'


def logo(x, y, h, bg, fg):
    s = h / 221
    return (f'<g id="Logo" transform="translate({x} {y}) scale({s:.4f}) translate(31 1)">'
            f'<path d="{DMARK}" fill="{fg}" fill-rule="evenodd"/>'
            f'<path d="{SWOOSH}" fill="{bg}" stroke="{bg}" stroke-width="22" stroke-linejoin="round"/>'
            f'<path d="{SWOOSH}" fill="{fg}"/></g>')


def footer_big(src, fg, bg):
    return ('<g id="Footer / Brand stack">' + logo(96, 744, 50, bg, fg) +
            text(96, 806, src, 28, 600, fg, lh=34) + text(96, 840, "@digivatedx", 30, 800, fg, lh=36) + '</g>')


def chip_big(label, fill, ink, dot, x=96, y=84, size=30):
    w = round(len(label) * size * 0.66 + 92)
    return ('<g id="Chip / Tag">' + rect(x, y, w, 62, 31, fill) + circle(x + 38, y + 31, 9, dot) +
            text(x + 60, y, label, size, 800, ink, lh=62, ls=2.5) + '</g>')


def headline(lines, size, fills, y=176, lh=None, ls=-3, weight=800):
    lh = lh or round(size * 0.93)
    return '<g id="Headline">' + "".join(text(96, y + i * lh, ln, size, weight, fills[i], lh=lh, ls=ls) for i, ln in enumerate(lines)) + '</g>'


def svg(body, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f'<defs>{defs}</defs><g id="Graphic">{body}</g></svg>')


# =====================================================================
# 101) NVIDIA LATE 10-Q: graphite + lime audit-log look, proportional filing-window bar
# =====================================================================
def g101():
    BG, LIME, RED, WH = "#0D0F0E", "#C6FF3D", "#E5352B", "#FFFFFF"
    defs = (f'<pattern id="hatch" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            f'<rect width="14" height="14" fill="{RED}"/><rect width="7" height="14" fill="#7A140D"/></pattern>')
    s = [rect(0, 0, W, H, 0, BG)]
    for x in range(0, W, 80):
        s.append(line(x, 0, x, H, "#FFFFFF", 1, opacity=0.05, cap="butt"))
    for y in range(0, H, 80):
        s.append(line(0, y, W, y, "#FFFFFF", 1, opacity=0.05, cap="butt"))
    s.append(chip_big("MARKETS  ·  DEC 4", LIME, "#0A0A14", "#0A0A14"))
    s.append(headline(["Nvidia's 10-Q", "is late."], 112, [WH, LIME], lh=104, ls=-4))
    s.append('<g id="Callout">' + text(96, 404, ["First late 10-Q since 2006.", "Flags material weaknesses in controls."], 36, 700, WH, lh=46) + '</g>')
    bx, by, bw, bh = 1100, 96, 404, 244
    s.append('<g id="Card / Stat">' + rect(bx, by, bw, bh, 28, RED) +
             text(bx + 28, by + 22, "-7.8%", 104, 800, WH, lh=112, ls=-3) +
             text(bx + 30, by + 150, ["Nvidia stock", "fell Friday"], 34, 700, WH, lh=40) + '</g>')
    # window bar: Oct 25 (quarter end) -> Dec 4 (due, day 40) -> Dec 9 (extended, day 45)
    x0, x1, ay = 120, 1480, 566
    ppd = (x1 - x0) / 45.0
    X = lambda d: round(x0 + d * ppd)
    s.append('<g id="Main / Window">')
    s.append(rect(X(0), ay - 9, X(40) - X(0), 18, 9, LIME))
    s.append(rect(X(40), ay - 14, X(45) - X(40), 28, 6, "url(#hatch)"))
    s.append(circle(X(0), ay, 22, BG, LIME, 8))
    s.append(circle(X(40), ay, 24, RED, WH, 6))
    s.append(circle(X(45), ay, 20, BG, WH, 8))
    s.append(text(X(40), 416, "Dec 4", 66, 800, WH, lh=74, anchor="middle", ls=-1))
    s.append(text(X(40), 492, "Deadline missed", 36, 700, WH, lh=42, anchor="middle"))
    s.append(text(X(0) - 24, 608, "Oct 25", 66, 800, LIME, lh=74, ls=-1))
    s.append(text(X(0) - 24, 684, "Quarter ends", 36, 700, WH, lh=42))
    s.append(text(1504, 608, "Dec 9", 66, 800, WH, lh=74, anchor="end", ls=-1))
    s.append(text(1504, 684, "New deadline", 36, 700, WH, lh=42, anchor="end"))
    s.append('</g>')
    s.append(footer_big("Sources: Nvidia SEC filing, WSJ, Business Insider", WH, BG))
    return svg("".join(s), defs)


# =====================================================================
# 102) TSMC +$100B ARIZONA: navy wafer blueprint + proportional job bars
# =====================================================================
def g102():
    BG, TEAL, WH, DK = "#071326", "#2EE6C5", "#FFFFFF", "#04121F"
    cx, cy, R = 1330, 290, 178
    defs = (f'<clipPath id="wf"><circle cx="{cx}" cy="{cy}" r="{R}"/></clipPath>'
            f'<radialGradient id="wg" cx="0.35" cy="0.3" r="0.9"><stop offset="0" stop-color="#2D6F8F"/><stop offset="1" stop-color="#0B2C4D"/></radialGradient>'
            f'<radialGradient id="gl"><stop offset="0" stop-color="{TEAL}" stop-opacity="0.35"/><stop offset="1" stop-color="{TEAL}" stop-opacity="0"/></radialGradient>')
    s = [rect(0, 0, W, H, 0, BG)]
    for x in range(0, W, 40):
        s.append(line(x, 0, x, H, "#7FB2FF", 1, opacity=0.07 if x % 200 else 0.16, cap="butt"))
    for y in range(0, H, 40):
        s.append(line(0, y, W, y, "#7FB2FF", 1, opacity=0.07 if y % 200 else 0.16, cap="butt"))
    s.append(f'<circle cx="{cx}" cy="{cy}" r="330" fill="url(#gl)"/>')
    s.append(circle(cx, cy, R + 12, "none", TEAL, 4))
    s.append(circle(cx, cy, R, "url(#wg)"))
    g = ['<g clip-path="url(#wf)">']
    step = 28
    for i in range(-8, 9):
        g.append(line(cx + i * step, cy - R, cx + i * step, cy + R, DK, 2, opacity=0.65, cap="butt"))
        g.append(line(cx - R, cy + i * step, cx + R, cy + i * step, DK, 2, opacity=0.65, cap="butt"))
    # a few lit dice
    for (i, j) in [(-2, -3), (0, -1), (3, 1), (-4, 2), (1, 4), (-1, 0), (4, -2)]:
        g.append(rect(cx + i * step + 3, cy + j * step + 3, step - 6, step - 6, 3, TEAL))
    g.append('</g>')
    s.append("".join(g))
    s.append(path(f"M{cx-30},{cy+R-4} L{cx+30},{cy+R-4}", None, BG, 10))
    s.append(chip_big("CHIPS  ·  ARIZONA FAB 5", TEAL, DK, DK))
    s.append(headline(["TSMC adds", "$100B to its", "US chip bet."], 104, [WH, TEAL, WH], lh=94, ls=-3.5))
    s.append(text(96, 488, "JOBS EXPECTED, PER TSMC CEO", 30, 800, TEAL, lh=36, ls=2))
    rows = [("Construction", 40000), ("At TSMC", 18000), ("Indirect", 20000)]
    bx, maxw = 400, 960
    s.append('<g id="Main / Job bars">')
    for i, (lab, v) in enumerate(rows):
        y = 534 + i * 64
        w = round(maxw * v / 40000)
        s.append(text(96, y, lab, 34, 700, WH, lh=54))
        s.append(rect(bx, y, w, 54, 14, TEAL))
        s.append(text(bx + w - 20, y, f"{v:,}", 38, 800, DK, lh=54, anchor="end"))
    s.append('</g>')
    s.append(footer_big("Sources: Reuters, CNBC, Al Jazeera", WH, BG))
    return svg("".join(s), defs)


# =====================================================================
# 103) ANTHROPIC PACING: sky blue, scatter of loss vs capability (data from Anthropic post)
# =====================================================================
def g103():
    BG, INK, OR, BL, WH = "#D3E8FF", "#0A0A14", "#FF6A1A", "#2A4BFF", "#FFFFFF"
    s = [rect(0, 0, W, H, 0, BG)]
    for i in range(0, 1700, 40):
        s.append(circle(i % 1640, (i * 7) % 900, 3, BL, opacity=0.18))
    s.append(chip_big("AI RESEARCH  ·  DEC 4", INK, WH, OR))
    s.append(headline(["Loss alone", "can't pace", "AI progress."], 96, [INK, BL, INK], lh=90, ls=-3))
    s.append('<g id="Card / Stat">' + text(96, 470, "<1e26", 112, 800, INK, lh=120, ls=-3) +
             text(96, 592, ["FLOPs of training for", "most 2026 Claude models"], 34, 700, INK, lh=42) + '</g>')
    cx, cy, cw, ch = 820, 96, 684, 724
    s.append(rect(cx, cy, cw, ch, 36, WH, INK, 5))
    s.append(text(cx + 36, cy + 24, "Loss vs capability", 36, 800, INK, lh=44))
    s.append(text(cx + 36, cy + 70, "OpenAI models, per Anthropic", 30, 700, INK, lh=38))
    px, pw = cx + 120, 500
    ytop, ybot = 290, 670
    Y = lambda v: round(ybot - (v - 130) / 22 * (ybot - ytop))
    Xl = lambda l: round(px + (l - 0.870) / 0.04 * pw)
    for v in (130, 140, 150):
        s.append(line(px, Y(v), px + pw, Y(v), INK, 2, opacity=0.18, cap="butt"))
        s.append(text(px - 14, Y(v) - 18, str(v), 30, 700, INK, lh=36, anchor="end"))
    for l in (0.88, 0.90):
        s.append(line(Xl(l), ytop - 10, Xl(l), ybot, INK, 2, opacity=0.18, cap="butt"))
        s.append(text(Xl(l), ybot + 14, f"{l:.2f}", 30, 700, INK, lh=36, anchor="middle"))
    s.append(text(px + pw / 2, ybot + 58, "Pretraining loss (lower = better)", 30, 800, INK, lh=36, anchor="middle"))
    s.append(text(cx + 36, ytop - 56, "Capability score", 30, 800, INK, lh=36))
    pts = [("GPT-4.5", 0.876, 137, OR), ("o1", 0.904, 142.5, BL), ("o3", 0.902, 149, BL)]
    # arrow GPT-4.5 -> o3
    ax0, ay0 = Xl(0.876) + 22, Y(137) - 16
    ax1, ay1 = Xl(0.902) - 30, Y(149) + 18
    s.append(line(ax0, ay0, ax1, ay1, INK, 4, dash="3 12"))
    ang = math.atan2(ay1 - ay0, ax1 - ax0)
    h1 = (ax1 - 22 * math.cos(ang - 0.45), ay1 - 22 * math.sin(ang - 0.45))
    h2 = (ax1 - 22 * math.cos(ang + 0.45), ay1 - 22 * math.sin(ang + 0.45))
    s.append(path(f"M{h1[0]:.1f},{h1[1]:.1f} L{ax1},{ay1} L{h2[0]:.1f},{h2[1]:.1f}", None, INK, 4))
    for name, l, v, col in pts:
        s.append(circle(Xl(l), Y(v), 20, col, INK, 4))
    s.append(text(Xl(0.876) + 30, Y(137) + 10, "GPT-4.5", 34, 800, INK, lh=40))
    s.append(text(Xl(0.902) - 30, Y(149) - 24, "o3", 36, 800, INK, lh=42, anchor="end"))
    s.append(text(Xl(0.904) + 28, Y(142.5) - 22, "o1", 36, 800, INK, lh=42))
    s.append(text(px + 16, ytop + 70, ["Lower loss,", "weaker score"], 32, 800, INK, lh=40))
    s.append(footer_big("Sources: Anthropic, MLQ, aiweekly", INK, BG))
    return svg("".join(s))


# =====================================================================
# 104) WEAVON: peach + tomato, LOG-SCALE paired bars (developer's own benchmark)
# =====================================================================
def g104():
    BG, INK, TO, WH = "#FFE7D1", "#0A0A14", "#E5361A", "#FFFFFF"
    s = [rect(0, 0, W, H, 0, BG)]
    for i in range(0, 1600, 48):
        s.append(line(i, 0, i - 300, 900, TO, 2, opacity=0.08, cap="butt"))
    s.append(chip_big("OPEN SOURCE  ·  DEC 4", INK, WH, TO))
    s.append(headline(["Pandoc, now", "50x faster."], 100, [INK, TO], lh=94, ls=-3.5))
    s.append('<g id="Stats">' + text(96, 392, "99.93%", 92, 800, INK, lh=100, ls=-2) +
             text(96, 492, "of Pandoc 3.13 tests pass", 34, 700, INK, lh=42) +
             text(96, 546, "9.3 MB", 92, 800, TO, lh=100, ls=-2) +
             text(96, 646, "single Rust binary", 34, 700, INK, lh=42) + '</g>')
    cx, cy, cw, ch = 790, 96, 714, 724
    s.append(rect(cx, cy, cw, ch, 36, WH, INK, 5))
    s.append(text(cx + 36, cy + 22, "Median time, log scale", 36, 800, INK, lh=44))
    bx, span = cx + 36, 440
    L = lambda v: round(span * (math.log10(v) - 1) / (math.log10(3000) - 1))
    rows = [("Markdown to HTML", 62.61, 2300.01, "36.7x"), ("DOCX to JSON", 54.65, 1805.26, "33.0x"), ("HTML to JSON", 19.53, 807.27, "41.3x")]
    for i, (lab, a, b, mult) in enumerate(rows):
        y = 190 + i * 150
        s.append(text(bx, y, lab, 34, 800, INK, lh=42))
        pw_ = 150
        s.append(rect(cx + cw - 36 - pw_, y, pw_, 46, 23, TO))
        s.append(text(cx + cw - 36 - pw_ / 2, y, mult, 34, 800, WH, lh=46, anchor="middle"))
        s.append(rect(bx, y + 54, L(a), 34, 8, TO))
        s.append(text(bx + L(a) + 14, y + 54, f"{a:,.0f} ms", 32, 800, INK, lh=34))
        s.append(rect(bx, y + 94, L(b), 34, 8, INK))
        s.append(text(bx + L(b) + 14, y + 94, f"{b:,.0f} ms", 32, 800, INK, lh=34))
    ty = 646
    for v, lab in ((10, "10 ms"), (100, "100 ms"), (1000, "1 s")):
        x = bx + L(v)
        s.append(line(x, 180, x, ty, INK, 2, opacity=0.2, cap="butt"))
        s.append(text(x, ty + 6, lab, 30, 700, INK, lh=36, anchor="start" if v == 10 else "middle"))
    s.append(path(f"M{bx},{ty+66} h28", None, TO, 12))
    s.append(text(bx + 44, ty + 48, "Weavon", 30, 800, INK, lh=36))
    s.append(path(f"M{bx+230},{ty+66} h28", None, INK, 12))
    s.append(text(bx + 274, ty + 48, "Pandoc 3.13", 30, 800, INK, lh=36))
    s.append(text(bx, ty + 100, "Developer's own benchmark, 1 MB inputs", 30, 700, INK, lh=36))
    s.append(footer_big("Sources: Weavon repo, MLQ, Show HN", INK, BG))
    return svg("".join(s))


GRAPHICS = {"101-nvidia-late-10q": g101, "102-tsmc-arizona-100b": g102,
            "103-anthropic-loss-pacing": g103, "104-weavon-pandoc-rust": g104}

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "out"
    os.makedirs(out, exist_ok=True)
    for name, fn in GRAPHICS.items():
        with open(os.path.join(out, name + ".svg"), "w") as f:
            f.write(fn())
        print("wrote", name)
