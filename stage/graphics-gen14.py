#!/usr/bin/env python3
"""Digivated graphics batch 16 (Dec 4 01:18 UTC), SELF-CONTAINED. g74-g77.
g74 Amazon Leo x Blue Origin 120 launches: deep-space SPLIT-FLAP DEPARTURE BOARD + 144-square launch waffle
g75 YouTube pays $415M for Oscars: burgundy + gold TICKET STUB (notched, perforated) with proportional bars + year strip
g76 Twitch names Stephen Gillett CEO: PIXEL / 8-bit SUCCESSION ORG CHART (notched pixel boxes, hard shadows)
g77 Tether VisionPsy2: BAUHAUS primary shapes, SCATTER chart (params vs score) + phone memory bars
"""
import html, os, sys, math, random

W, H = 1600, 900
FONT = "Inter, 'Helvetica Neue', Arial, sans-serif"
MONO = "'JetBrains Mono', 'DejaVu Sans Mono', Menlo, monospace"
INK = "#15121F"
DMARK = "M0,0 H84 A100,100 0 0 1 84,200 H0 Z M46,46 V154 H84 A54,54 0 0 0 84,46 Z"
SWOOSH = ("M-30.0,214.5L-17.1,217.6L-4.5,218.9L7.8,218.9L19.7,217.8L31.3,215.5L42.6,212.1L53.4,207.6L63.8,202.1"
          "L73.8,195.6L83.2,188.2L92.2,180.1L100.8,171.2L108.9,161.6L116.7,151.4L124.0,140.7L131.0,129.6L137.8,117.9"
          "L144.2,105.9L150.5,93.5L156.6,80.9L185.1,94.2L171.0,1.5L90.9,50.2L119.4,63.5L118.0,66.6L113.7,75.8L108.0,87.7"
          "L102.3,99.2L96.7,110.2L91.0,120.8L85.3,130.9L79.5,140.5L73.6,149.5L67.5,158.0L61.2,165.9L54.7,173.3L47.8,180.1"
          "L40.5,186.4L32.8,192.1L24.4,197.2L15.2,201.8L5.3,205.7L-5.4,208.8L-17.2,211.3L-30.0,213.5Z")


def esc(s):
    return html.escape(s, quote=False)


def text(x, top, lines, size, weight=700, fill=INK, lh=None, opacity=1, ls=0, anchor="start", name=None, font=None, style=None):
    if isinstance(lines, str):
        lines = [lines]
    lh = lh or round(size * 1.2)
    ff = font or FONT
    st = f' font-style="{style}"' if style else ""
    out = []
    for i, ln in enumerate(lines):
        base = top + i * lh + lh / 2 + size * 0.36
        out.append(f'<text x="{x:.1f}" y="{base:.1f}" font-family="{ff}" font-size="{size}" font-weight="{weight}"{st} '
                   f'fill="{fill}" fill-opacity="{opacity}" letter-spacing="{ls}" text-anchor="{anchor}">{esc(ln)}</text>')
    g = "".join(out)
    return f'<g id="{name}">{g}</g>' if name else g


def mono(x, top, parts, size=17, lh=30):
    base = top + lh / 2 + size * 0.36
    spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
    return f'<text x="{x}" y="{base:.1f}" font-family="{MONO}" font-size="{size}" font-weight="700" xml:space="preserve">{spans}</text>'


def rect(x, y, w, h, rx=0, fill="none", stroke=None, sw=0, opacity=1, name=None, dash=None, so=1):
    st = f' stroke="{stroke}" stroke-width="{sw}" stroke-opacity="{so}"' if stroke else ""
    if dash:
        st += f' stroke-dasharray="{dash}"'
    idp = f' id="{name}"' if name else ""
    if stroke:
        x, y, w, h, rx = x + sw / 2, y + sw / 2, w - sw, h - sw, max(rx - sw / 2, 0)
    return f'<rect{idp} x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" fill-opacity="{opacity}"{st}/>'


def circle(cx, cy, r, fill, stroke=None, sw=0, opacity=1, so=1, dash=None):
    st = f' stroke="{stroke}" stroke-width="{sw}" stroke-opacity="{so}"' if stroke else ""
    if dash:
        st += f' stroke-dasharray="{dash}"'
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}" fill-opacity="{opacity}"{st}/>'


def line(x1, y1, x2, y2, stroke, sw=2, dash=None, op=1, cap="round"):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path d="M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}" stroke="{stroke}" stroke-width="{sw}" stroke-opacity="{op}" stroke-linecap="{cap}" fill="none"{d}/>'


def path(d, fill="none", stroke=None, sw=0, op=1, dash=None, fo=1, cap="round"):
    st = f' stroke="{stroke}" stroke-width="{sw}" stroke-opacity="{op}" stroke-linecap="{cap}" stroke-linejoin="round"' if stroke else ""
    if dash:
        st += f' stroke-dasharray="{dash}"'
    return f'<path d="{d}" fill="{fill}" fill-opacity="{fo}"{st}/>'


def logo(x, y, h, bg, fg):
    s = h / 221
    return (f'<g id="Logo" transform="translate({x} {y}) scale({s:.4f}) translate(31 1)">'
            f'<path d="{DMARK}" fill="{fg}" fill-rule="evenodd"/>'
            f'<path d="{SWOOSH}" fill="{bg}" stroke="{bg}" stroke-width="22" stroke-linejoin="round"/>'
            f'<path d="{SWOOSH}" fill="{fg}"/></g>')


def footer(src, bg, fg, op=0.75):
    return ('<g id="Footer / Brand stack">' + logo(96, 748, 44, bg, fg) +
            text(96, 800, src, 19, 500, fg, lh=24, opacity=op, name="Source") +
            text(96, 826, "@digivatedx", 21, 700, fg, lh=26, name="Handle") + '</g>')


def tag(label, fill, ink, dot, stroke=None, sw=0, x=96, y=92, size=22):
    w = round(len(label) * size * 0.70 + 78)
    return ('<g id="Chip / Tag">' + rect(x, y, w, 52, 26, fill, stroke, sw) + circle(x + 34, y + 26, 7, dot) +
            text(x + 54, y, label, size, 700, ink, lh=52, ls=round(size * 0.16, 1)) + '</g>')


def headline(lines, size, fills, y=172, ls=-3, k=0.93, font=None, weight=800):
    lh = round(size * k)
    o = "".join(text(96, y + i * lh, ln, size, weight, fills[i] if isinstance(fills, list) else fills, lh=lh, ls=ls, font=font) for i, ln in enumerate(lines))
    return f'<g id="Headline">{o}</g>', y + lh * len(lines)


def subhead(top, lines, fill, size=32, lh=42, op=0.9):
    return text(96, top, lines, size, 500, fill, lh=lh, opacity=op, name="Subhead"), top + lh * len(lines)


def svg(body, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f'<defs>{defs}</defs><g id="Graphic">{body}</g></svg>')


def callout(top, l1, l2, fill, stroke, c1, c2, w=640, sw=2, rx=22):
    return ('<g id="Callout">' + rect(96, top, w, 92, rx, fill, stroke, sw) +
            text(124, top + 8, l1, 24, 700, c1, lh=36) + text(124, top + 46, l2, 24, 800, c2, lh=36) + '</g>')


def grad(id_, c1, c2, x1=0, y1=0, x2=1, y2=1):
    return (f'<linearGradient id="{id_}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'
            f'<stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>')


def rglow(id_, c, op=0.5):
    return (f'<radialGradient id="{id_}"><stop offset="0" stop-color="{c}" stop-opacity="{op}"/>'
            f'<stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>')


def chip(x, y, label, size, fill, stroke, ink, sw=2, h=40, pad=17, so=1):
    w = round(len(label) * size * 0.58 + pad * 2)
    return rect(x, y, w, h, h / 2, fill, stroke, sw, so=so) + text(x + w / 2, y, label, size, 700, ink, lh=h, anchor="middle"), w


def arrowhead(x, y, ang, col, sw=3, s=9):
    a = math.radians(ang)
    p1 = (x - s * math.cos(a - 0.5), y - s * math.sin(a - 0.5))
    p2 = (x - s * math.cos(a + 0.5), y - s * math.sin(a + 0.5))
    return path(f"M{p1[0]:.1f} {p1[1]:.1f}L{x:.1f} {y:.1f}L{p2[0]:.1f} {p2[1]:.1f}", stroke=col, sw=sw)


def notch(x, y, w, h, n, fill, stroke=None, sw=0, op=1):
    """pixel-notched rectangle (corner cut n px)"""
    d = (f"M{x+n} {y}H{x+w-n}V{y+n}H{x+w}V{y+h-n}H{x+w-n}V{y+h}H{x+n}V{y+h-n}H{x}V{y+n}H{x+n}Z")
    return path(d, fill, stroke, sw, fo=op)


# =====================================================================
# g74  AMAZON LEO x BLUE ORIGIN  (departure board)
# =====================================================================
def g74():
    BG, AMB, CY, WH = "#070B1A", "#FFB547", "#4DE1FF", "#F4F7FF"
    rnd = random.Random(7)
    defs = rglow("g1", "#1E2D7A", 0.75) + rglow("g2", "#0E6A86", 0.45)
    b = [rect(0, 0, W, H, 0, BG, name="BG"),
         '<circle cx="300" cy="120" r="560" fill="url(#g1)"/><circle cx="1500" cy="860" r="520" fill="url(#g2)"/>']
    for _ in range(90):
        x, y = rnd.randint(10, 1590), rnd.randint(10, 890)
        if 860 < x < 1510 and 80 < y < 856:
            continue
        b.append(circle(x, y, rnd.choice([1, 1.2, 1.6, 2]), WH, opacity=rnd.choice([0.25, 0.4, 0.6])))
    b.append(path("M-40 880Q380 560 900 640", stroke=CY, sw=1.5, op=0.18))
    b.append(path("M-40 930Q380 600 900 700", stroke=CY, sw=1.5, op=0.12, dash="3 9"))
    b.append(tag("SPACE NEWS  ·  DEC 3", "#101A3E", WH, AMB, CY, 2))
    hd, y = headline(["Amazon books", "120 more", "launches."], 92, [WH, WH, AMB], k=0.93)
    b.append(hd)
    sh, y = subhead(y + 18, ["Leo's next-gen satellites will ride Blue", "Origin's New Glenn, starting in 2029."], WH, 27, 37, 0.85)
    b.append(sh)
    b.append(callout(y + 14, "Financial terms were not disclosed.", "New Glenn is still working to return to flight.", "#101A3E", CY, WH, AMB, 640, 2))
    b.append(footer("Sources: Amazon, Blue Origin, GeekWire, CNBC, Aviation Week", BG, WH, 0.7))
    cx, cw = 860, 644
    px, pw = cx + 34, cw - 68
    c = [rect(cx, 92, cw, 752, 36, "#FFFFFF", CY, 2.5, opacity=0.05, so=0.7, name="Card")]
    c.append(text(px, 112, "LAUNCH MANIFEST", 22, 700, WH, lh=40, ls=5, opacity=0.9))
    c.append(rect(cx + cw - 34 - 130, 112, 130, 40, 20, "#2A1C06", AMB, 2) + text(cx + cw - 34 - 65, 112, "NEW ORDER", 15, 800, AMB, lh=40, anchor="middle", ls=1))
    c.append(text(px, 164, "SPLIT-FLAP BOARD", 13, 800, WH, lh=22, ls=2.5, opacity=0.5))
    rows = [("050", "NEW GLENN 7x2", "50 launches, from 2029", "NEW", AMB), ("070", "NEW GLENN 9x4", "70 launches, Amazon is first customer", "NEW", AMB),
            ("024", "NEW GLENN (EARLIER)", "24 already booked for Gen 1", "BOOKED", CY)]
    ry = 190
    for i, (n, t1, t2, st, col) in enumerate(rows):
        yy = ry + i * 80
        c.append(rect(px, yy, pw, 70, 14, "#0C1432", col, 1.5, so=0.45))
        for k, d in enumerate(n):
            fx = px + 12 + k * 42
            c.append(rect(fx, yy + 8, 38, 54, 6, "#1A2552", "#2D3C7A", 1.5))
            c.append(text(fx + 19, yy + 8, d, 40, 800, col, lh=54, anchor="middle", font=MONO))
            c.append(line(fx + 2, yy + 35, fx + 36, yy + 35, "#070B1A", 2))
        c.append(text(px + 150, yy + 10, t1, 19, 800, WH, lh=26))
        c.append(text(px + 150, yy + 37, t2, 13.5, 500, WH, lh=22, opacity=0.7))
        sw_ = 76 if st == "NEW" else 88
        c.append(rect(px + pw - sw_ - 12, yy + 23, sw_, 24, 12, col, None, 0, opacity=0.18) + text(px + pw - sw_ / 2 - 12, yy + 23, st, 12, 800, col, lh=24, anchor="middle", ls=1))
    c.append(text(px, 430, "144 New Glenn launches now on contract with Amazon", 15, 700, AMB, lh=24))
    c.append(text(px, 466, "EVERY SQUARE = ONE LAUNCH", 13, 800, WH, lh=22, ls=2.5, opacity=0.5))
    wy = 494
    for i in range(144):
        col = "#5C6B9E" if i < 24 else (CY if i < 74 else AMB)
        r_, cc = divmod(i, 24)
        c.append(rect(px + cc * 24, wy + r_ * 24, 20, 20, 4, col, None, 0, opacity=0.95))
    ly = wy + 6 * 24 + 8
    x = px
    for lab, col in [("24 earlier", "#5C6B9E"), ("50 on 7x2", CY), ("70 on 9x4", AMB)]:
        c.append(rect(x, ly + 5, 14, 14, 3, col) + text(x + 22, ly, lab, 14, 600, WH, lh=24, opacity=0.85))
        x += 22 + len(lab) * 8.2 + 26
    ty = 690
    tw = (pw - 24) / 3
    tiles = [(">5,000", ["next-gen Leo + D2D", "satellites to carry"]), ("7,000+", ["satellites in the", "Gen 2 constellation"]), ("400+", ["in orbit today,", "1,000+ built"])]
    for i, (v, l) in enumerate(tiles):
        x = px + i * (tw + 12)
        c.append(rect(x, ty, tw, 124, 18, "#FFFFFF", CY, 1.5, opacity=0.07, so=0.5))
        c.append(text(x + 16, ty + 14, v, 37, 800, AMB if i != 2 else CY, lh=46, ls=-1))
        c.append(text(x + 16, ty + 70, l, 14, 600, WH, lh=20, opacity=0.78))
    b.append('<g id="Card / Main">' + "".join(c) + '</g>')
    return svg("".join(b), defs)


# =====================================================================
# g75  YOUTUBE x OSCARS  (ticket stub)
# =====================================================================
def g75():
    BG, CR, GOLD, GD, BUR = "#3A0A14", "#F7EDD6", "#E8C268", "#B8841C", "#3A0A14"
    defs = rglow("g1", "#8A1D36", 0.75) + rglow("g2", "#C9962B", 0.3)
    b = [rect(0, 0, W, H, 0, BG, name="BG"),
         '<circle cx="260" cy="130" r="600" fill="url(#g1)"/><circle cx="1500" cy="860" r="560" fill="url(#g2)"/>']
    for k in range(9):  # curtain folds on the left column
        b.append(rect(k * 90, 0, 44, H, 0, "#FFFFFF", None, 0, opacity=0.018))
    b.append(tag("MEDIA NEWS  ·  DEC 3", "#521523", CR, GOLD, GOLD, 2))
    hd, y = headline(["YouTube pays", "$415M for", "the Oscars."], 92, [CR, GOLD, CR], k=0.93)
    b.append(hd)
    sh, y = subhead(y + 18, ["Five years of global rights, 2029-2033:", "about $83 million a year."], CR, 27, 37, 0.85)
    b.append(sh)
    b.append(callout(y + 14, "Less than ABC owes for 2027 and 2028,", "but the Academy now sells sponsors.", "#521523", GOLD, CR, GOLD, 640, 2))
    b.append(footer("Sources: Academy MSRB filing via Variety, THR, WSJ, Reuters", BG, CR, 0.7))
    cx, cw, cy0, ch = 860, 644, 92, 752
    perf = 714
    r, n = 26, 20
    d = (f"M{cx+r} {cy0}H{cx+cw-r}A{r} {r} 0 0 1 {cx+cw} {cy0+r}V{perf-n}A{n} {n} 0 0 0 {cx+cw} {perf+n}V{cy0+ch-r}"
         f"A{r} {r} 0 0 1 {cx+cw-r} {cy0+ch}H{cx+r}A{r} {r} 0 0 1 {cx} {cy0+ch-r}V{perf+n}A{n} {n} 0 0 0 {cx} {perf-n}V{cy0+r}A{r} {r} 0 0 1 {cx+r} {cy0}Z")
    px, pw = cx + 36, cw - 72
    c = [path(d, CR, GOLD, 4)]
    c.append(rect(cx + 14, cy0 + 14, cw - 28, perf - cy0 - 28, 14, "none", GD, 1.5, so=0.5))
    c.append(text(px, 112, "THE RIGHTS TICKET", 21, 800, BUR, lh=40, ls=5))
    c.append(rect(cx + cw - 36 - 150, 112, 150, 38, 19, BUR) + text(cx + cw - 36 - 75, 112, "ACADEMY FILING", 13.5, 800, GOLD, lh=38, anchor="middle", ls=1))
    c.append(text(px, 168, "WHAT THE ACADEMY IS OWED PER YEAR", 13, 800, BUR, lh=22, ls=2.5, opacity=0.6))
    bars = [("ABC (Disney)  ·  2027", 145.0, "$145M", BUR, CR), ("ABC (Disney)  ·  2028", 149.3, "$149.3M", BUR, CR), ("YouTube  ·  2029-33, average", 83.0, "$83M", GOLD, BUR)]
    sc = 3.0
    for i, (lab, v, vt, fill, tc) in enumerate(bars):
        yy = 196 + i * 74
        c.append(text(px, yy, lab, 16, 800, BUR, lh=24))
        bw = v * sc
        c.append(rect(px, yy + 28, bw, 34, 8, fill, BUR, 2.5))
        c.append(text(px + bw - 14, yy + 28, vt, 20, 800, tc, lh=34, anchor="end"))
    c.append(text(px, 424, ["ABC figures are remaining obligations; per WSJ they include", "foreign sales that Disney handles. Bars are to scale."], 12.5, 500, BUR, lh=17, opacity=0.65))
    c.append(text(px, 474, "WHO CARRIES THE SHOW", 13, 800, BUR, lh=22, ls=2.5, opacity=0.6))
    cwid = pw / 7
    for i, yr in enumerate(range(2027, 2034)):
        x = px + i * cwid
        yt = i >= 2
        c.append(rect(x + 2, 500, cwid - 4, 46, 8, GOLD if yt else BUR, BUR, 2.5))
        c.append(text(x + cwid / 2, 500, str(yr), 15, 800, BUR if yt else CR, lh=46, anchor="middle"))
    c.append(text(px + cwid, 552, "ABC", 13, 800, BUR, lh=20, anchor="middle", ls=1.5))
    c.append(text(px + cwid * 4.5, 552, "YOUTUBE, GLOBAL, FREE TO WATCH", 13, 800, GD, lh=20, anchor="middle", ls=1.5))
    c.append(text(px, 598, "$415M", 76, 800, BUR, lh=84, ls=-3))
    c.append(text(px + 300, 612, ["total licence fees,", "2029 through 2033,", "no revenue share"], 17, 700, BUR, lh=24, opacity=0.85))
    c.append(line(cx + 30, perf, cx + cw - 30, perf, GD, 2.5, dash="3 9"))
    st = [("VETO", ["Google can block major", "changes to the show"]), ("SPONSORS", ["Academy sells brands,", "no Google rivals"]), ("+1,000", ["seats at a bigger", "venue in downtown LA"])]
    sw_ = pw / 3
    for i, (v, l) in enumerate(st):
        x = px + i * sw_
        c.append(text(x, 728, v, 30 if i != 1 else 25, 800, GD, lh=40, ls=-0.5))
        c.append(text(x, 770, l, 13.5, 600, BUR, lh=19, opacity=0.8))
        if i:
            c.append(line(x - 10, 734, x - 10, 812, GD, 1.5, op=0.5))
    b.append('<g id="Card / Main">' + "".join(c) + '</g>')
    return svg("".join(b), defs)


# =====================================================================
# g76  TWITCH CEO  (pixel succession org chart)
# =====================================================================
def g76():
    BG, PUR, GRN, PNK, WH, CARD = "#120A24", "#9B6BFF", "#7CFF6B", "#FF5FA2", "#F5F0FF", "#1D1237"
    defs = rglow("g1", "#4A1F9E", 0.65) + rglow("g2", "#16793C", 0.35)
    b = [rect(0, 0, W, H, 0, BG, name="BG"),
         '<circle cx="260" cy="140" r="560" fill="url(#g1)"/><circle cx="1500" cy="860" r="520" fill="url(#g2)"/>']
    dots = "".join(f"M{x} {y}h3v3h-3z" for x in range(24, W, 48) for y in range(24, H, 48))
    b.append(path(dots, WH, fo=0.08))
    b.append(tag("PEOPLE NEWS  ·  DEC 3", "#241548", WH, GRN, GRN, 2))
    hd, y = headline(["Twitch picks", "its next CEO."], 100, [WH, GRN], k=0.95)
    b.append(hd)
    sh, y = subhead(y + 18, ["Stephen Gillett, Discord's board chair and", "Verily's CEO, takes over in January."], WH, 27, 37, 0.85)
    b.append(sh)
    b.append(callout(y + 14, "Dan Clancy announced his exit on Wednesday", "and stays CEO until the handover.", "#241548", PUR, WH, GRN, 640, 2))
    b.append(footer("Sources: Twitch blog, Bloomberg, PC Gamer, Insider Gaming", BG, WH, 0.7))
    cx, cw = 860, 644
    px, pw = cx + 34, cw - 68
    mid = cx + cw / 2
    c = [notch(cx + 8, 100, cw, 752, 16, "#000000", op=0.35), notch(cx, 92, cw, 752, 16, CARD, GRN, 4)]
    c.append(text(px, 112, "SUCCESSION CHART", 22, 800, WH, lh=40, ls=5, font=MONO))
    c.append(notch(cx + cw - 34 - 124, 114, 124, 36, 6, GRN) + text(cx + cw - 34 - 62, 114, "DEC 2 - 3", 15, 800, "#0B2A10", lh=36, anchor="middle", font=MONO))
    # tree
    c.append(notch(mid - 120, 176, 240, 50, 8, "#2B1B55", PUR, 3))
    c.append(text(mid, 176, "AMAZON", 20, 800, WH, lh=50, anchor="middle", ls=3, font=MONO))
    c.append(line(mid, 226, mid, 250, PUR, 4, cap="butt"))
    c.append(notch(mid - 150, 250, 300, 54, 8, "#0F2A1A", GRN, 3))
    c.append(text(mid, 250, "TWITCH CEO SEAT", 20, 800, GRN, lh=54, anchor="middle", ls=2, font=MONO))
    cw2 = 262
    xl, xr = px, px + pw - cw2
    c.append(path(f"M{mid} 304V326H{xl+cw2/2}V346M{mid} 326H{xr+cw2/2}V346", stroke=PUR, sw=4, cap="butt"))
    # OUT card
    c.append(notch(xl, 346, cw2, 190, 10, "#2A1030", PNK, 3))
    c.append(notch(xl + 16, 360, 64, 28, 6, PNK) + text(xl + 48, 360, "OUT", 15, 800, "#2A0A18", lh=28, anchor="middle", font=MONO))
    c.append(text(xl + 16, 398, "Dan Clancy", 27, 800, WH, lh=36, ls=-0.5))
    c.append(text(xl + 16, 440, ["7 years at Twitch,", "nearly 4 as CEO", "Announced Dec 2"], 15, 600, WH, lh=24, opacity=0.8))
    c.append(text(xl + 16, 512, "Stays until handover", 13.5, 800, PNK, lh=20))
    # IN card
    c.append(notch(xr, 346, cw2, 190, 10, "#0F2A1A", GRN, 3))
    c.append(notch(xr + 16, 360, 64, 28, 6, GRN) + text(xr + 48, 360, "IN", 15, 800, "#0B2A10", lh=28, anchor="middle", font=MONO))
    c.append(text(xr + 16, 398, "Stephen Gillett", 27, 800, WH, lh=36, ls=-0.5))
    c.append(text(xr + 16, 440, ["Joins in January", "Outside hire", "Announced Dec 3"], 15, 600, WH, lh=24, opacity=0.8))
    c.append(text(xr + 16, 512, "First job: listen", 13.5, 800, GRN, lh=20))
    gx = xl + cw2
    c.append(line(gx + 8, 441, xr - 8, 441, WH, 4, cap="butt") + arrowhead(xr - 6, 441, 0, WH, 4, 10))
    c.append(text((gx + xr) / 2, 452, "HAND", 11, 800, WH, lh=14, anchor="middle", ls=1, opacity=0.6) + text((gx + xr) / 2, 462, "OFF", 11, 800, WH, lh=14, anchor="middle", ls=1, opacity=0.6))
    # branches
    bw_ = (pw - 12) / 2
    cxr = xr + cw2 / 2
    c.append(path(f"M{cxr} 536V560H{px+bw_/2}V578M{cxr} 560V578", stroke=GRN, sw=3, dash="2 6"))
    for i, (t1, t2) in enumerate([("Verily CEO", "leaving, there since 2020"), ("Discord board chair", "stepping down, 6 years")]):
        x = px + i * (bw_ + 12)
        c.append(notch(x, 578, bw_, 70, 8, "#241548", PUR, 2.5))
        c.append(text(x + 16, 586, t1, 19, 800, WH, lh=28))
        c.append(text(x + 16, 616, t2, 14, 600, WH, lh=22, opacity=0.7))
    c.append(text(px, 662, "TWITCH, JAN-AUG 2026 (PER TWITCH)", 12.5, 800, WH, lh=22, ls=2.5, opacity=0.5, font=MONO))
    tw = (pw - 12) / 2
    for i, (v, l) in enumerate([("8.6B", ["hours of gaming", "watched on Twitch"]), ("+50%", ["growth in indie", "viewership"])]):
        x = px + i * (tw + 12)
        c.append(notch(x, 692, tw, 128, 10, "#241548", GRN if i == 0 else PNK, 3))
        c.append(text(x + 18, 704, v, 50, 800, GRN if i == 0 else PNK, lh=60, ls=-1.5))
        c.append(text(x + 18, 768, l, 15, 600, WH, lh=22, opacity=0.8))
    b.append('<g id="Card / Main">' + "".join(c) + '</g>')
    return svg("".join(b), defs)


# =====================================================================
# g77  TETHER VISIONPSY2  (Bauhaus + scatter)
# =====================================================================
def g77():
    BG, BLU, RED, YEL, INKB = "#F2EBDD", "#1F4FD8", "#E8412E", "#F7C531", "#15121F"
    b = [rect(0, 0, W, H, 0, BG, name="BG")]
    b.append('<g id="BG / Decor">' + circle(710, 236, 62, BLU) + rect(690, 330, 90, 90, 0, YEL, INKB, 5) +
             path("M610 430L650 340L690 430Z", RED, INKB, 5) + line(560, 250, 620, 250, INKB, 5, cap="butt") + '</g>')
    b.append(tag("OPEN MODEL  ·  DEC 3", "#FFFFFF", INKB, RED, INKB, 3))
    hd, y = headline(["Vision AI", "under 1B", "params."], 100, [INKB, BLU, INKB], k=0.93)
    b.append(hd)
    sh, y = subhead(y + 18, ["Tether's VisionPsy2 is built for phones:", "850M and 490M, Apache 2.0 weights."], INKB, 27, 37, 0.85)
    b.append(sh)
    b.append(callout(y + 14, "Scores are Tether's own 26-test average.", "No outside lab has checked them yet.", "#FFFFFF", INKB, INKB, RED, 640, 3))
    b.append(footer("Sources: Hugging Face blog, OnchainBeat, CryptoBriefing, TechBytes", BG, INKB, 0.75))
    cx, cw = 860, 644
    px, pw = cx + 34, cw - 68
    c = [rect(cx + 12, 104, cw, 752, 6, BLU), rect(cx, 92, cw, 752, 6, "#FFFFFF", INKB, 6, name="Card")]
    c.append(text(px, 114, "WEIGHT VS SCORE", 22, 800, INKB, lh=40, ls=5))
    c.append(rect(cx + cw - 34 - 160, 114, 160, 38, 4, YEL, INKB, 3) + text(cx + cw - 34 - 80, 114, "26 BENCHMARKS", 14, 800, INKB, lh=38, anchor="middle", ls=1))
    X0, PW_, Y0, PH_ = px + 56, 500, 196, 270
    xmin, xmax, ymin, ymax = 0.3, 2.2, 56.0, 72.0
    X = lambda p: X0 + (p - xmin) / (xmax - xmin) * PW_
    Y = lambda s: Y0 + (ymax - s) / (ymax - ymin) * PH_
    for s in (56, 60, 64, 68, 72):
        c.append(line(X0, Y(s), X0 + PW_, Y(s), INKB, 1, op=0.15, cap="butt"))
        c.append(text(X0 - 10, Y(s) - 10, str(s), 13, 600, INKB, lh=20, anchor="end", opacity=0.6))
    for p in (0.5, 1.0, 1.5, 2.0):
        c.append(line(X(p), Y0 + PH_, X(p), Y0 + PH_ + 6, INKB, 2, cap="butt"))
        c.append(text(X(p), Y0 + PH_ + 8, f"{p:g}B", 13, 600, INKB, lh=20, anchor="middle", opacity=0.6))
    c.append(line(X0, Y0 + PH_, X0 + PW_, Y0 + PH_, INKB, 3, cap="butt") + line(X0, Y0, X0, Y0 + PH_, INKB, 3, cap="butt"))
    c.append(text(X0 + PW_, Y0 + PH_ + 30, "parameters", 12, 700, INKB, lh=16, anchor="end", opacity=0.55))
    c.append(text(px, Y0 - 24, "avg score", 12, 700, INKB, lh=16, opacity=0.55))
    # arrow base -> 490M
    bx, by, mx_, my_ = X(0.8), Y(59.70), X(0.49), Y(60.98)
    c.append(path(f"M{bx-14:.1f} {by-4:.1f}L{mx_+16:.1f} {my_+8:.1f}", stroke=INKB, sw=2.5, dash="5 5") + arrowhead(mx_ + 14, my_ + 7, 200, INKB, 2.5, 9))
    c.append(circle(bx, by, 12, "#FFFFFF", INKB, 3, dash="4 3"))
    c.append(text(bx + 18, by - 2, ["Qwen3.5-0.8B", "base: 59.70"], 13, 700, INKB, lh=17, opacity=0.75))
    c.append(circle(mx_, my_, 15, YEL, INKB, 4))
    c.append(text(mx_ - 6, my_ - 44, "VisionPsy2-490M  60.98", 14, 800, INKB, lh=18))
    c.append(text(bx + 18, by + 34, "-44% params", 12, 800, RED, lh=16))
    p850 = (X(0.85), Y(69.30))
    c.append(circle(p850[0], p850[1], 24, RED, INKB, 4))
    c.append(text(p850[0] - 30, p850[1] - 52, "VisionPsy2-850M  69.30", 15, 800, RED, lh=19))
    p2 = (X(2.0), Y(69.25))
    c.append(circle(p2[0], p2[1], 24, BLU, INKB, 4))
    c.append(text(p2[0] + 20, p2[1] + 32, ["Qwen3.5-2B", "69.25"], 15, 800, BLU, lh=19, anchor="end"))
    c.append(line(p850[0] + 30, p850[1], p2[0] - 30, p2[1], INKB, 2.5, dash="2 6") + text((p850[0] + p2[0]) / 2, p850[1] + 12, ["same score, about", "2.4x fewer params"], 13, 800, INKB, lh=17, anchor="middle"))
    # phone memory bars
    c.append(text(px, 508, "ON A GALAXY S26+ (TETHER'S TEST)", 13, 800, INKB, lh=22, ls=2.5, opacity=0.55))
    rows = [("850M", 1.2, "under 4 s  ·  1.2 GB", RED), ("490M", 0.8, "2.9 s  ·  0.8 GB", YEL)]
    for i, (lab, gb, tx, col) in enumerate(rows):
        yy = 540 + i * 62
        c.append(text(px, yy, lab, 18, 800, INKB, lh=40))
        bw = gb / 1.2 * 300
        c.append(rect(px + 76, yy + 4, bw, 32, 4, col, INKB, 3))
        c.append(text(px + 76 + bw + 14, yy, tx, 16, 800, INKB, lh=40))
    c.append(text(px, 668, "Also ahead of Gemma4-E4B and LFM3-VL-2B in Tether's tests.", 13.5, 600, INKB, lh=22, opacity=0.7))
    x = px
    for lab, col in [("Apache 2.0", YEL), ("GGUF Q4 / Q8", "#FFFFFF"), ("llama.cpp", "#FFFFFF"), ("vLLM", "#FFFFFF")]:
        sv, w = chip(x, 706, lab, 15.5, col, INKB, INKB, 3, 40, 16)
        c.append(sv)
        x += w + 10
    c.append(rect(px, 764, pw, 56, 4, INKB) + text(px + pw / 2, 764, "Images stay on the device: no cloud round trip", 17, 700, "#FFFFFF", lh=56, anchor="middle"))
    b.append('<g id="Card / Main">' + "".join(c) + '</g>')
    return svg("".join(b))


GRAPHICS = {
    "74-amazon-leo-120-new-glenn-launches": g74,
    "75-youtube-415m-oscars-rights": g75,
    "76-twitch-new-ceo-stephen-gillett": g76,
    "77-tether-visionpsy2-on-device": g77,
}

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "out16"
    os.makedirs(out, exist_ok=True)
    for name, fn in GRAPHICS.items():
        with open(os.path.join(out, name + ".svg"), "w") as f:
            f.write(fn())
        print("wrote", name)
