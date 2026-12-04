#!/usr/bin/env python3
"""Digivated graphics gen15 (Dec 4 17:18 UTC batch 17), SELF-CONTAINED. g78-g81.
78 Qwen4 ICEBERG (ocean navy), 79 Cognition VALUATION STEPS (light/electric blue),
80 DoorDash REDACTED NOTICE (cream paper, mono, red stamp), 81 Acronis VERSION MATRIX (Swiss white/red)."""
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
# 78) QWEN4-35B-A3B: ICEBERG
# =====================================================================
def g78():
    bgd = ('<linearGradient id="sea" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0E3A66"/>'
           '<stop offset="1" stop-color="#050E1A"/></linearGradient>'
           '<radialGradient id="gl" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#27E0F0" stop-opacity="0.35"/>'
           '<stop offset="1" stop-color="#27E0F0" stop-opacity="0"/></radialGradient>'
           '<linearGradient id="gt" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8FE9FF"/><stop offset="1" stop-color="#5CF2C8"/></linearGradient>'
           '<linearGradient id="wat" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1B6FA8" stop-opacity="0.55"/>'
           '<stop offset="1" stop-color="#06203A" stop-opacity="0.9"/></linearGradient>'
           '<clipPath id="pan"><rect x="894" y="190" width="576" height="360" rx="30"/></clipPath>'
           '<clipPath id="ice"><path d="M1138,310 L1160,266 L1182,232 L1206,268 L1230,310 L1302,310 L1358,382 L1334,444 L1282,522 L1182,540 L1090,512 L1030,442 L1050,372 L1100,310 Z"/></clipPath>')
    s = [rect(0, 0, W, H, 0, "url(#sea)"), circle(280, 130, 520, "url(#gl)")]
    for i in range(14):  # faint bubbles
        s.append(circle(100 + (i * 233) % 700, 300 + (i * 97) % 520, 3 + i % 4, "#8FE9FF", opacity=0.12))
    s.append(tag("AI NEWS  ·  DEC 4", "#FFFFFF", "#FFFFFF", "#27E0F0", stroke="#27E0F0", sw=2).replace('fill="#FFFFFF" fill-opacity="1"', 'fill="#FFFFFF" fill-opacity="0.08"', 1))
    h, y = headline(["Qwen4 goes", "open-weight."], 96, ["#FFFFFF", "url(#gt)"])
    s.append(h)
    sh, y = subhead(["Alibaba's first downloadable Qwen4:", "a 35B mixture-of-experts, Apache 2.0,", "with a 1M-token context."], y + 24, "#FFFFFF", 30, 40, 0.8)
    s.append(sh)
    s.append(callout(y + 26, "\"35B\" hides ~20B of lookup tables.", "Plan for ~114 GB of BF16 weights.", "#FFFFFF", "#27E0F0", "#FFFFFF", "#8FE9FF", sw=2).replace('fill="#FFFFFF" fill-opacity="1"', 'fill="#FFFFFF" fill-opacity="0.08"', 1))
    s.append(footer("Sources: Hugging Face blog, Artificial Analysis, Pandaily", "#050E1A", "#FFFFFF", 0.65))
    # card
    c = ['<g id="Card / Main">', rect(860, 92, 644, 752, 40, "#FFFFFF", "#27E0F0", 3, opacity=0.06),
         text(894, 114, "QWEN4-35B-A3B", 22, 700, "#FFFFFF", lh=40, ls=5, opacity=0.9)]
    c.append(rect(1346, 122, 124, 40, 20, "#FFFFFF", "#27E0F0", 2, opacity=0.1) + text(1408, 122, "Apache-2.0", 18, 700, "#8FE9FF", lh=40, anchor="middle"))
    # panel
    c.append('<g id="Illustration / Iceberg">')
    c.append(rect(894, 190, 576, 360, 30, "#0A2E52", "#27E0F0", 2))
    c.append('<g clip-path="url(#pan)">')
    c.append(rect(894, 190, 576, 120, 0, "#2A6FA8", opacity=0.35))      # sky
    c.append(rect(894, 310, 576, 240, 0, "url(#wat)"))                    # water
    c.append('<g clip-path="url(#ice)">' + rect(1000, 200, 400, 110, 0, "#F2FBFF") +
             rect(1000, 310, 400, 118, 0, "#9ADFF7") + rect(1000, 428, 400, 130, 0, "#3F9AD6") + '</g>')
    c.append(path("M1138,310 L1160,266 L1182,232 L1206,268 L1230,310 L1302,310 L1358,382 L1334,444 L1282,522 L1182,540 L1090,512 L1030,442 L1050,372 L1100,310 Z", stroke="#FFFFFF", sw=2.5, opacity=0))
    wave = "M894,310 " + " ".join(f"L{894 + k * 12},{310 + 4 * math.sin(k * 0.7):.1f}" for k in range(1, 49))
    c.append(path(wave, stroke="#BFF3FF", sw=3))
    c.append('</g>')
    # labels + leaders
    c.append(line(1210, 262, 1250, 250, "#BFF3FF", 2, "4 5") + text(1258, 222, "~3.8B", 36, 800, "#FFFFFF", lh=44, ls=-1) +
             text(1260, 262, ["active per token", "(the part that computes)"], 15, 500, "#FFFFFF", lh=20, opacity=0.8))
    c.append(line(1060, 380, 1010, 380, "#BFF3FF", 2, "4 5") + text(910, 336, "~35B", 34, 800, "#FFFFFF", lh=44, ls=-1) +
             text(910, 376, ["main params", "256 experts"], 15, 500, "#FFFFFF", lh=20, opacity=0.8))
    c.append(line(1316, 470, 1346, 470, "#BFF3FF", 2, "4 5") + text(1350, 424, "~20.5B", 30, 800, "#FFFFFF", lh=40, ls=-1) +
             text(1350, 462, ["n-gram", "lookup", "table"], 15, 500, "#FFFFFF", lh=20, opacity=0.8))
    c.append(text(910, 500, ["water line =", "what each token", "actually runs"], 13, 500, "#BFF3FF", lh=17, opacity=0.7))
    c.append(text(1458, 528, "schematic, not to scale", 12, 500, "#FFFFFF", lh=16, anchor="end", opacity=0.55))
    c.append('</g>')
    # total strip
    tw = (576 - 24) / 3
    tiles = [("1M", ["token context", "(1,048,576)"], 2), ("114 GB", ["BF16 weights,", "33 shards"], 2), ("~56B", ["total params", "(HF + Qwen card)"], 2)]
    for i, (v, l, _) in enumerate(tiles):
        c.append(tile(894 + i * (tw + 12), 568, tw, 128, v, l, "url(#gt)", "#FFFFFF", "#27E0F0", 2, "#FFFFFF", 38, 16, 21).replace('fill="#FFFFFF" fill-opacity="1"', 'fill="#FFFFFF" fill-opacity="0.08"', 1))
    c.append(rect(894, 712, 576, 100, 24, "#FFFFFF", "#8FE9FF", 2, opacity=0.1))
    c.append(text(918, 722, "Alibaba's own scores (vendor-reported)", 15, 700, "#8FE9FF", lh=22, ls=1))
    bars = [("Qwen4-35B-A3B", 61.8, "#5CF2C8"), ("Qwen3.8-27B", 42.2, "#6C88A6")]
    for i, (lab, v, col) in enumerate(bars):
        by = 750 + i * 26
        c.append(text(918, by, lab, 14, 600, "#FFFFFF", lh=22, opacity=0.9))
        c.append(rect(1068, by + 3, round(300 * v / 61.8), 16, 8, col))
        c.append(text(1068 + round(300 * v / 61.8) + 10, by, f"{v}", 15, 800, "#FFFFFF", lh=22))
    c.append(text(1458, 722, "DeepSWE v1.1", 13, 600, "#FFFFFF", lh=22, anchor="end", opacity=0.6))
    c.append('</g>')
    s.append("".join(c))
    return svg("".join(s), bgd)


# =====================================================================
# 79) COGNITION: VALUATION STEPS
# =====================================================================
def g79():
    BL, INK, BG, LINEC = "#2447FF", "#0E1020", "#EEF0F6", "#C9CFE6"
    defs = ('<pattern id="dots" width="28" height="28" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.6" fill="#0E1020" fill-opacity="0.12"/></pattern>'
            '<linearGradient id="bb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4B6BFF"/><stop offset="1" stop-color="#2447FF"/></linearGradient>')
    s = [rect(0, 0, W, H, 0, BG), rect(0, 0, W, H, 0, "url(#dots)")]
    s.append(tag("FUNDING  ·  DEC 3", "#FFFFFF", INK, BL))
    h, y = headline(["Cognition:", "3x in 7 months."], 92, [INK, BL], ls=-3)
    s.append(h)
    sh, y = subhead(["Devin's maker raised over $3B", "at a $78B valuation."], y + 24, INK, 32, 42, 0.85)
    s.append(sh)
    s.append(callout(y + 26, "$78B is ~56x its run-rate revenue.", "Derived: 78 / 1.4 (our math).", "#FFFFFF", INK, INK, BL, w=600))
    s.append(footer("Sources: Cognition blog, TechCrunch, Reuters, TNW", BG, INK, 0.75))
    c = ['<g id="Card / Main">', rect(860, 92, 644, 752, 40, "#FFFFFF", INK, 5),
         text(894, 116, "VALUATION, POST-MONEY", 22, 800, INK, lh=40, ls=4)]
    c.append(rect(1370, 122, 100, 40, 20, BL, None, 0) + text(1420, 122, "2026", 19, 800, "#FFFFFF", lh=40, anchor="middle"))
    # chart panel
    c.append(rect(894, 184, 576, 408, 28, "#F4F6FF", INK, 3))
    base = 520
    bars = [("May", 26, "$1B raised", "#9AA9FF"), ("Sep", 48, "$2B raised", "#6C85FF"), ("Dec 3", 78, ">$3B raised", BL)]
    bw, gap = 128, 44
    x0 = 894 + (576 - (3 * bw + 2 * gap)) / 2
    for gy in (base - 100, base - 200, base - 300):
        c.append(line(912, gy, 1452, gy, LINEC, 1.5, "3 6"))
    tops = []
    for i, (lab, v, rd, col) in enumerate(bars):
        hh = round(v * 3.6 * 0.82)  # 78 -> ~230
        hh = round(v * 3.55)
        x = x0 + i * (bw + gap)
        tops.append((x, base - hh, hh))
        c.append(rect(x, base - hh, bw, hh, 14, col if i < 2 else "url(#bb)", INK, 3))
        c.append(text(x + bw / 2, base - hh - 54, f"${v}B", 40, 800, INK if i < 2 else BL, lh=48, anchor="middle", ls=-1))
        c.append(text(x + bw / 2, base + 6, lab, 20, 700, INK, lh=28, anchor="middle"))
        pw = 124
        c.append(rect(x + bw / 2 - pw / 2, base + 38, pw, 34, 17, "#FFFFFF", INK, 2.5) + text(x + bw / 2, base + 38, rd, 15, 700, INK, lh=34, anchor="middle"))
    # growth multipliers
    for (i, lab) in [(0, "1.8x"), (1, "1.6x")]:
        xa = tops[i][0] + bw + 4
        xb = tops[i + 1][0] - 4
        ymid = (tops[i][1] + tops[i + 1][1]) / 2 - 30
        c.append(rect(xa - 4, ymid - 16, xb - xa + 8, 32, 16, INK) + text((xa + xb) / 2, ymid - 16, lab, 17, 800, "#FFFFFF", lh=32, anchor="middle"))
    # run-rate bars
    c.append(rect(894, 608, 576, 128, 24, "#FFFFFF", INK, 3))
    c.append(text(918, 620, "RUN-RATE REVENUE", 15, 800, INK, lh=22, ls=3))
    rr = [("Sep", 0.9, "nearly $900M", "#9AA9FF"), ("Dec", 1.4, "over $1.4B", BL)]
    for i, (lab, v, t, col) in enumerate(rr):
        by = 650 + i * 38
        c.append(text(918, by, lab, 16, 700, INK, lh=30))
        w = round(330 * v / 1.4)
        c.append(rect(980, by + 3, w, 24, 12, col, INK, 2.5))
        c.append(text(980 + w + 12, by, t, 16, 800, INK, lh=30))
    c.append(text(1452, 620, "1.8x / 1.6x derived", 12, 600, INK, lh=22, anchor="end", opacity=0.55))
    c.append(rect(894, 752, 576, 62, 22, INK))
    c.append(text(1182, 752, ["Daily merged Devin PRs +95% since Sept", "(company-reported)"], 17, 700, "#FFFFFF", lh=28, anchor="middle"))
    c.append('</g>')
    s.append("".join(c))
    return svg("".join(s), defs)


# =====================================================================
# 80) DOORDASH: REDACTED NOTICE
# =====================================================================
def g80():
    PAPER, INK, RED, HI = "#F1ECDD", "#14110C", "#D8321F", "#FFE45C"
    defs = ('<pattern id="rule" width="1600" height="36" patternUnits="userSpaceOnUse"><line x1="0" y1="35.5" x2="1600" y2="35.5" stroke="#14110C" stroke-opacity="0.06"/></pattern>')
    s = [rect(0, 0, W, H, 0, PAPER), rect(0, 0, W, H, 0, "url(#rule)")]
    s.append(tag("SECURITY  ·  DEC 3", "#FFFFFF", INK, RED))
    h, y = headline(["AI tools broke", "into DoorDash."], 88, [INK, RED], ls=-3)
    s.append(h)
    sh, y = subhead(["DoorDash says attackers used", "automated AI tools to exploit a flaw", "and take user data."], y + 24, INK, 30, 40, 0.85)
    s.append(sh)
    s.append(callout(y + 26, "Mostly contact info. No passwords or cards.", "Users affected: undisclosed.", "#FFFFFF", INK, INK, RED, w=640, size=22))
    s.append(footer("Sources: DoorDash Help Center, BleepingComputer, CBC, Help Net Security", PAPER, INK, 0.75))
    c = ['<g id="Card / Main">', rect(872, 104, 644, 752, 12, INK), rect(860, 92, 644, 752, 12, "#FBF8EF", INK, 4)]
    c.append(text(892, 112, "NOTICE OF SECURITY INCIDENT", 19, 700, INK, lh=32, ls=1, font=MONO))
    c.append(line(892, 150, 1472, 150, INK, 2))
    # timeline
    tx0, tx1 = 906, 1446
    unit = (tx1 - tx0) / 42
    c.append(text(892, 160, "ATTACKER ACTIVITY WINDOW", 14, 700, INK, lh=22, ls=2, font=MONO, opacity=0.7))
    ty = 214
    c.append(line(tx0, ty, tx1, ty, INK, 3))
    xa, xb = tx0, tx0 + 34 * unit
    c.append(rect(xa, ty - 14, xb - xa, 28, 4, RED, INK, 2.5))
    c.append(text((xa + xb) / 2, ty - 14, "34 days (~5 weeks)", 15, 700, "#FFFFFF", lh=28, anchor="middle", font=MONO))
    for x, lab, al in [(xa, "Oct 22", "start"), (xb, "Nov 25", "middle"), (tx1, "Dec 3", "end")]:
        c.append(line(x, ty + 14, x, ty + 28, INK, 2.5))
        c.append(text(x, ty + 28, lab, 15, 700, INK, lh=22, anchor=al, font=MONO))
    c.append(text(tx1, ty - 46, "notices sent", 12, 600, RED, lh=16, anchor="end", font=MONO))
    c.append(path(f"M{tx1} {ty-30}V{ty-14}", stroke=RED, sw=2.5))
    # exposed
    c.append(text(892, 282, "EXPOSED (per DoorDash)", 15, 800, RED, lh=24, ls=2, font=MONO))
    ex = ["names, email addresses, phone numbers", "delivery addresses, drop-off locations",
          "Dasher subset: delivery counts, first-", "delivery date, referral bonus amounts"]
    for i, ln in enumerate(ex):
        yy = 312 + i * 34
        wd = round(len(ln) * 10.0) + 14
        c.append(rect(886, yy - 1, wd, 28, 3, HI))
        c.append(text(892, yy, ln, 16.5, 700, INK, lh=26, font=MONO))
    # not accessed
    c.append(text(892, 462, "NOT ACCESSED (per DoorDash)", 15, 800, INK, lh=24, ls=2, font=MONO))
    items = ["passwords", "payment cards", "full bank accounts", "Dasher gov. IDs", "driver's licenses"]
    px, py = 892, 498
    for it in items:
        wd = round(len(it) * 10.4 + 30)
        if px + wd > 1470:
            px, py = 892, py + 46
        c.append(rect(px, py, wd, 34, 3, INK) + text(px + wd / 2, py, it, 15.5, 700, "#FBF8EF", lh=34, anchor="middle", font=MONO))
        px += wd + 12
    c.append(text(892, py + 44, "black bar = confirmed not touched", 12.5, 500, INK, lh=18, opacity=0.55, font=MONO))
    # unknown
    uy = 676
    c.append(text(892, uy, "STILL UNKNOWN", 15, 800, INK, lh=24, ls=2, font=MONO))
    unk = [("users affected", "undisclosed"), ("entry point", "undisclosed"), ("attackers", "unknown")]
    for i, (k, v) in enumerate(unk):
        yy = uy + 34 + i * 32
        c.append(text(892, yy, k, 16, 600, INK, lh=26, font=MONO))
        c.append(line(1100, yy + 22, 1330, yy + 22, INK, 1.5, "2 5"))
        c.append(text(1340, yy, v, 16, 800, RED, lh=26, font=MONO))
    # stamp
    c.append(f'<g transform="rotate(-9 1380 640)">' + rect(1272, 596, 214, 56, 6, "none", RED, 4) +
             text(1379, 596, "AI-ASSISTED", 25, 800, RED, lh=56, anchor="middle", ls=2, font=MONO) + '</g>')
    c.append('</g>')
    s.append("".join(c))
    return svg("".join(s), defs)


# =====================================================================
# 81) ACRONIS: VERSION x PLATFORM MATRIX
# =====================================================================
def g81():
    RED, INK, BG, GRN, AMB = "#E4002B", "#111111", "#F5F4F0", "#0E9F6E", "#F2A400"
    s = [rect(0, 0, W, H, 0, BG), rect(0, 0, 14, H, 0, RED), rect(1586, 0, 14, H, 0, RED)]
    s.append(tag("SECURITY  ·  EXPLOITED", "#FFFFFF", INK, RED))
    h, y = headline(["Acronis backup", "plugin: patch now."], 80, [INK, RED], ls=-2.5)
    s.append(h)
    sh, y = subhead(["CVE-2026-87887 hits cPanel and", "Plesk servers. CISA lists it as", "exploited."], y + 24, INK, 30, 40, 0.85)
    s.append(sh)
    s.append(callout(y + 26, "1.9.4 has no fixed build yet.", "Acronis says: downgrade to 1.9.3.1031.", "#FFFFFF", INK, INK, RED, w=600))
    s.append(footer("Sources: Acronis SEC-12645, CISA KEV, SecurityWeek, Help Net Security", BG, INK, 0.75))
    c = ['<g id="Card / Main">', rect(860, 92, 644, 752, 8, "#FFFFFF", INK, 4),
         text(884, 112, "WHICH BUILDS ARE AFFECTED", 20, 800, INK, lh=36, ls=3)]
    cols = [(884, 150, "PRODUCT"), (1034, 178, "AFFECTED"), (1212, 150, "FIX"), (1362, 118, "ATTACKS")]
    hy = 164
    c.append(rect(872, hy, 620, 40, 0, INK))
    for x, w, lab in cols:
        c.append(text(x + 4, hy, lab, 14, 800, "#FFFFFF", lh=40, ls=2.5))
    rows = [
        (["cPanel & WHM", "plugin 1.9.3"], ["before", "1.9.3.1031"], ("ok", ["1.9.3.1031", "(HF4)"]), ("bad", ["Yes,", "limited"])),
        (["cPanel & WHM", "plugin 1.9.4"], ["through", "1.9.4.1022"], ("warn", ["No fix yet:", "downgrade"]), ("bad", ["Yes,", "limited"])),
        (["Plesk", "extension"], ["before", "1.8.12.659"], ("ok", ["1.8.12-659", "(manual ok)"]), ("na", ["Not", "stated"])),
    ]
    ry0, rh = hy + 40, 132
    for i, (name, aff, fix, att) in enumerate(rows):
        y0 = ry0 + i * rh
        c.append(rect(872, y0, 620, rh, 0, "#F5F4F0" if i % 2 == 0 else "#FFFFFF"))
        c.append(line(872, y0 + rh, 1492, y0 + rh, INK, 1.5, opacity=0.25))
        c.append(text(888, y0 + 22, name, 19, 800, INK, lh=26))
        c.append(text(1038, y0 + 22, aff, 18, 600, INK, lh=26, font=MONO))
        # fix
        kind, txt = fix
        col = GRN if kind == "ok" else AMB
        c.append(circle(1226, y0 + 34, 14, col))
        if kind == "ok":
            c.append(path(f"M1219 {y0+34}L1224 {y0+40}L1234 {y0+28}", stroke="#FFFFFF", sw=3.5))
        else:
            c.append(text(1226, y0 + 22, "!", 22, 800, "#FFFFFF", lh=24, anchor="middle"))
        c.append(text(1250, y0 + 20, txt, 16, 700, INK, lh=22))
        # attacks
        kind, txt = att
        if kind == "bad":
            c.append(circle(1376, y0 + 34, 14, RED) + path(f"M1370 {y0+28}L1382 {y0+40}M1382 {y0+28}L1370 {y0+40}", stroke="#FFFFFF", sw=3.5))
        else:
            c.append(circle(1376, y0 + 34, 14, "#FFFFFF", INK, 2.5) + text(1376, y0 + 22, "?", 18, 800, INK, lh=24, anchor="middle"))
        c.append(text(1400, y0 + 20, txt, 16, 700, INK, lh=22))
        c.append(text(888, y0 + 82, "Linux only" if i < 2 else "Linux only", 13, 600, INK, lh=20, opacity=0.5, font=MONO))
    c.append(rect(872, ry0, 620, 3 * rh, 0, "none", INK, 2))
    ty = ry0 + 3 * rh + 18
    tw = (620 - 24) / 3
    for i, (v, l, col) in enumerate([("7.5", ["CVSS, High", "(Acronis score)"], RED), ("Dec 17", ["CISA KEV due date", "for US agencies"], INK), ("Dec 3", ["advisory + KEV", "added same day"], INK)]):
        x = 872 + i * (tw + 12)
        c.append(rect(x, ty, tw, 106, 0, "#FFFFFF", INK, 3) + text(x + 14, ty + 8, v, 40, 800, col, lh=48, ls=-1) +
                 text(x + 14, ty + 58, l, 15, 500, INK, lh=20, opacity=0.8))
    sy = ty + 106 + 14
    c.append(rect(872, sy, 620, 70, 0, RED))
    c.append(text(1182, sy + 11, ["Also check for unexpected protection-plan changes", "and unknown pre/post commands in Backup Options"], 16, 700, "#FFFFFF", lh=24, anchor="middle"))
    c.append('</g>')
    s.append("".join(c))
    return svg("".join(s))


GRAPHICS = {"78-qwen4-open-weights-iceberg": g78, "79-cognition-78b-valuation-steps": g79,
            "80-doordash-ai-breach-redacted": g80, "81-acronis-cve-2026-87887-matrix": g81}

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "out"
    os.makedirs(out, exist_ok=True)
    for name, fn in GRAPHICS.items():
        with open(os.path.join(out, name + ".svg"), "w") as f:
            f.write(fn())
        print("wrote", name)
