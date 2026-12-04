#!/usr/bin/env python3
"""Digivated graphics gen18 (Dec 4 ~19:30 UTC), SELF-CONTAINED. g90 = PHONE-LEGIBLE test: min text 30px, near-black ink, weight 700+, no opacity on text."""
import html, math, os, sys

W, H = 1600, 900
FONT = "Inter, 'Helvetica Neue', Arial, sans-serif"
MONO = "'DejaVu Sans Mono', 'JetBrains Mono', Menlo, monospace"
SWOOSH = ("M-30.0,214.5L-17.1,217.6L-4.5,218.9L7.8,218.9L19.7,217.8L31.3,215.5L42.6,212.1L53.4,207.6L63.8,202.1"
          "L73.8,195.6L83.2,188.2L92.2,180.1L100.8,171.2L108.9,161.6L116.7,151.4L124.0,140.7L131.0,129.6L137.8,117.9"
          "L144.2,105.9L150.5,93.5L156.6,80.9L185.1,94.2L171.0,1.5L90.9,50.2L119.4,63.5L118.0,66.6L113.7,75.8L108.0,87.7"
          "L102.3,99.2L96.7,110.2L91.0,120.8L85.3,130.9L79.5,140.5L73.6,149.5L67.5,158.0L61.2,165.9L54.7,173.3L47.8,180.1"
          "L40.5,186.4L32.8,192.1L24.4,197.2L15.2,201.8L5.3,205.7L-5.4,208.8L-17.2,211.3L-30.0,213.5Z")
DMARK = "M0,0 H84 A100,100 0 0 1 84,200 H0 Z M46,46 V154 H84 A54,54 0 0 0 84,46 Z"


def esc(s):
    return html.escape(s, quote=False)


def text(x, top, lines, size, weight=700, fill="#000", lh=None, opacity=1, ls=0, anchor="start", font=None, name=None):
    if isinstance(lines, str):
        lines = [lines]
    lh = lh or round(size * 1.2)
    font = font or FONT
    out = []
    for i, ln in enumerate(lines):
        base = top + i * lh + lh / 2 + size * 0.36
        out.append(f'<text x="{x}" y="{base:.1f}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
                   f'fill="{fill}" fill-opacity="{opacity}" letter-spacing="{ls}" text-anchor="{anchor}" xml:space="preserve">{esc(ln)}</text>')
    g = "".join(out)
    return f'<g id="{name}">{g}</g>' if name else g


def rect(x, y, w, h, rx=0, fill="none", stroke=None, sw=0, opacity=1, name=None, extra=""):
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    idp = f' id="{name}"' if name else ""
    if stroke:
        x, y, w, h, rx = x + sw / 2, y + sw / 2, w - sw, h - sw, max(rx - sw / 2, 0)
    return f'<rect{idp} x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" fill-opacity="{opacity}"{st}{extra}/>'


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


def footer(src, bg, fg, op=0.78):
    return ('<g id="Footer / Brand stack">' + logo(96, 748, 44, bg, fg) +
            text(96, 800, src, 19, 500, fg, lh=24, opacity=op, name="Source") +
            text(96, 826, "@digivatedx", 21, 700, fg, lh=26, name="Handle") + '</g>')


def tag(label, fill, ink, dot, stroke=None, sw=3, x=96, y=92):
    size = 22
    w = round(len(label) * size * 0.70 + 78)
    return ('<g id="Chip / Tag">' + rect(x, y, w, 52, 26, fill, stroke or ink, sw) + circle(x + 34, y + 26, 7, dot) +
            text(x + 54, y, label, size, 700, ink, lh=52, ls=3.5) + '</g>')


def headline(lines, size, fills, y=172, lh=None, ls=-3, weight=800, font=None):
    lh = lh or round(size * 0.93)
    out = [text(96, y + i * lh, ln, size, weight, fills[i], lh=lh, ls=ls, font=font) for i, ln in enumerate(lines)]
    return '<g id="Headline">' + "".join(out) + '</g>', y + lh * len(lines)


def subhead(lines, top, fill, size=32, lh=42, op=0.9, font=None):
    return '<g id="Subhead">' + text(96, top, lines, size, 500, fill, lh=lh, opacity=op, font=font) + '</g>', top + lh * len(lines)


def callout(top, l1, l2, fill, stroke, c1, c2, w=640, sw=4, rx=22, h=84, size=23):
    return ('<g id="Callout">' + rect(96, top, w, h, rx, fill, stroke, sw) +
            text(122, top + 6, l1, size, 800, c1, lh=36) + text(122, top + 40, l2, size, 700, c2, lh=36) + '</g>')


def svg(body, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f'<defs>{defs}</defs><g id="Graphic">{body}</g></svg>')


def tile(x, y, w, h, value, lines, vfill, fill, stroke, sw, lfill, vsize=40, lsize=16, lh=21, rx=22, vls=-1, op=0.85):
    return ('<g id="Card / Stat tile">' + rect(x, y, w, h, rx, fill, stroke, sw) +
            text(x + 18, y + 12, value, vsize, 800, vfill, lh=vsize + 8, ls=vls) +
            text(x + 18, y + 12 + vsize + 12, lines, lsize, 500, lfill, lh=lh, opacity=op) + '</g>')


# =====================================================================

# =====================================================================
# 90) ANTHROPIC -> NASDAQ-100, PHONE-LEGIBLE TIMELINE (cream paper, near-black ink, cobalt)
# =====================================================================
def footer_big(src, fg, bg):
    return ('<g id="Footer / Brand stack">' + logo(96, 744, 50, bg, fg) +
            text(96, 806, src, 28, 600, fg, lh=34, name="Source") +
            text(96, 840, "@digivatedx", 30, 800, fg, lh=36, name="Handle") + '</g>')


def chip_big(label, fill, ink, dot, x=96, y=84, size=30):
    w = round(len(label) * size * 0.66 + 92)
    return ('<g id="Chip / Tag">' + rect(x, y, w, 62, 31, fill) + circle(x + 38, y + 31, 9, dot) +
            text(x + 60, y, label, size, 800, ink, lh=62, ls=2.5) + '</g>')


def g90():
    BG, INK, BLUE = "#FAF7F0", "#0A0A14", "#1F3BFF"
    s = [rect(0, 0, W, H, 0, BG)]
    # faint ruled paper lines for texture (decor only)
    for i in range(0, 900, 60):
        s.append(line(0, i, W, i, INK, 1, opacity=0.05, cap="butt"))
    s.append(chip_big("MARKETS  ·  DEC 4", INK, "#FFFFFF", "#FFD24A"))
    h, y = headline(["Anthropic joins", "the Nasdaq-100."], 112, [INK, BLUE], y=176, lh=104, ls=-4, weight=800)
    s.append(h)
    # stat box (right)
    bx, by, bw, bh = 1130, 176, 374, 208
    s.append('<g id="Card / Stat">' + rect(bx, by, bw, bh, 28, BLUE) +
             text(bx + 28, by + 18, "$800B+", 80, 800, "#FFFFFF", lh=100, ls=-2) +
             text(bx + 30, by + 124, ["in assets tracked", "by 200+ products"], 34, 700, "#FFFFFF", lh=40) + '</g>')
    # timeline: Nov 19 -> Dec 21 proportional (32 days)
    x0, x1, ay = 120, 1480, 500
    ppd = (x1 - x0) / 32.0
    X = lambda d: round(x0 + d * ppd)          # d = days after Nov 19
    stops = [(0, "Nov 19", ["Trading starts", "(IPO at $83)"], "start"),
             (14, "Dec 3", ["Nasdaq", "announces it"], "middle"),
             (22, "Dec 11", ["Full list of", "changes out"], "middle"),
             (32, "Dec 21", ["Joins index", "before open"], "end")]
    t = ['<g id="Main / Timeline">']
    t.append(line(X(0), ay, X(14), ay, INK, 10, cap="butt"))
    t.append(line(X(14), ay, X(32), ay, BLUE, 10, dash="2 18", cap="round"))
    # today marker (Dec 4 = day 15)
    tx = X(15)
    t.append(text(tx, 408, "TODAY", 32, 800, BLUE, lh=40, anchor="middle", ls=2))
    t.append(path(f"M{tx-14},448 L{tx+14},448 L{tx},474 Z", BLUE))
    for d, date, desc, anc in stops:
        cx = X(d)
        final = d == 32
        t.append(circle(cx, ay, 24 if final else 20, BLUE if final else BG, INK if not final else BLUE, 8 if not final else 0))
        if final:
            t.append(circle(cx, ay, 9, "#FFFFFF"))
        if d == 14:
            t.append(circle(cx, ay, 9, INK))
        tx0 = cx if anc != "start" else cx - 24
        if anc == "end":
            tx0 = cx + 24
        elif anc == "start":
            tx0 = cx - 20
        t.append(text(tx0, 540, date, 62, 800, BLUE if final else INK, lh=70, anchor=anc, ls=-1))
        t.append(text(tx0, 616, desc, 36, 700, INK, lh=42, anchor=anc))
    t.append('</g>')
    s.append("".join(t))
    s.append(footer_big("Sources: Nasdaq, CNBC, Seeking Alpha", INK, BG))
    return svg("".join(s))


GRAPHICS = {"90-anthropic-nasdaq100-timeline-phone": g90}

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "out"
    os.makedirs(out, exist_ok=True)
    for name, fn in GRAPHICS.items():
        with open(os.path.join(out, name + ".svg"), "w") as f:
            f.write(fn())
        print("wrote", name)
