#!/usr/bin/env python3
"""Digivated graphics batch 15 (Dec 3 23:18 UTC), SELF-CONTAINED. g71-g73.
g71 Huang Senate hearing: Capitol navy + brass, serif transcript card, 3-day timeline, guardrail tiles, quote block
g72 Forma 3D engine for agents: drafting-vellum + orange, ISOMETRIC pipe-stage drawings, paired proportional bars
g73 Mitel exploited flaws, no patch: wine/crimson mesh, ADVISORY STATUS MATRIX (CVE / patch / exploited), build chips, action list
"""
import html, os, sys, math

W, H = 1600, 900
FONT = "Inter, 'Helvetica Neue', Arial, sans-serif"
SERIF = "'Liberation Serif', Georgia, 'Times New Roman', 'DejaVu Serif', serif"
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
        out.append(f'<text x="{x}" y="{base:.1f}" font-family="{ff}" font-size="{size}" font-weight="{weight}"{st} '
                   f'fill="{fill}" fill-opacity="{opacity}" letter-spacing="{ls}" text-anchor="{anchor}">{esc(ln)}</text>')
    g = "".join(out)
    return f'<g id="{name}">{g}</g>' if name else g


def mono(x, top, parts, size=17, lh=30):
    base = top + lh / 2 + size * 0.36
    spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>' for t, c in parts)
    return f'<text x="{x}" y="{base:.1f}" font-family="{MONO}" font-size="{size}" font-weight="600" xml:space="preserve">{spans}</text>'


def rect(x, y, w, h, rx=0, fill="none", stroke=None, sw=0, opacity=1, name=None, dash=None, so=1):
    st = f' stroke="{stroke}" stroke-width="{sw}" stroke-opacity="{so}"' if stroke else ""
    if dash:
        st += f' stroke-dasharray="{dash}"'
    idp = f' id="{name}"' if name else ""
    if stroke:
        x, y, w, h, rx = x + sw / 2, y + sw / 2, w - sw, h - sw, max(rx - sw / 2, 0)
    return f'<rect{idp} x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" fill-opacity="{opacity}"{st}/>'


def circle(cx, cy, r, fill, stroke=None, sw=0, opacity=1, so=1):
    st = f' stroke="{stroke}" stroke-width="{sw}" stroke-opacity="{so}"' if stroke else ""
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


# =====================================================================
# g71  HUANG SENATE HEARING (Capitol navy + brass, serif transcript)
# =====================================================================
def g71():
    BG, CREAM, BRASS, PAPER, NAVY2 = "#0E1A2F", "#F3EBD8", "#D6A84C", "#F6F0E1", "#16294A"
    defs = rglow("g1", "#27457A", 0.8) + rglow("g2", "#D6A84C", 0.18)
    cols = "".join(rect(120 + i * 118, 600, 40, 130, 4, "none", CREAM, 1.5, so=0.07) for i in range(6))
    b = [rect(0, 0, W, H, 0, BG, name="BG"),
         '<circle cx="260" cy="140" r="560" fill="url(#g1)"/><circle cx="1500" cy="860" r="520" fill="url(#g2)"/>',
         cols,
         line(96, 74, 780, 74, BRASS, 1.5, op=0.5), line(96, 79, 780, 79, BRASS, 1, op=0.3)]
    b.append(tag("POLICY  ·  DEC 3", "#16294A", CREAM, BRASS, BRASS, 2, y=96))
    hd, y = headline(["Huang, under", "oath: smuggling", "is real."], 84, [CREAM, CREAM, BRASS], y=172, ls=-1.5, k=0.98, font=SERIF, weight=700)
    b.append(hd)
    sh, y = subhead(y + 18, ["Nvidia's CEO told the Senate he believes", "computers carrying its chips are being", "smuggled into China."], CREAM, 27, 37, 0.88)
    b.append(sh)
    b.append(callout(y + 14, "He also said he \"did not believe\" Megaspeed", "was diverting chips. Nvidia will investigate.", "#16294A", BRASS, CREAM, BRASS, 640, 2))
    b.append(footer("Sources: Senate Banking Cmte, ABC News, Engadget, Yahoo Finance", BG, CREAM, 0.7))
    cx, cw = 860, 644
    px, pw = cx + 34, cw - 68
    c = [rect(cx, 92, cw, 752, 14, PAPER, BRASS, 4, name="Card"),
         rect(cx + 10, 102, cw - 20, 732, 8, "none", "#16294A", 1.2, so=0.35)]
    c.append(text(px, 114, "HEARING RECORD", 22, 700, "#16294A", lh=40, ls=5, font=SERIF))
    c.append(rect(cx + cw - 34 - 120, 114, 120, 38, 19, "#16294A") + text(cx + cw - 34 - 60, 114, "Dec 1 - 3", 16, 700, CREAM, lh=38, anchor="middle"))
    # S1 timeline
    c.append(text(px, 164, "THREE DAYS ON CAPITOL HILL", 14, 800, "#16294A", lh=22, ls=2.5, opacity=0.6))
    ty = 232
    c.append(line(px + 20, ty, px + pw - 20, ty, "#16294A", 3))
    colw = pw / 3
    nodes = [("TUE DEC 1", ["House committees:", "closed-door", "interview"], False),
             ("WED DEC 2", ["Nvidia counsel Tim", "Teter testifies,", "closed-door"], False),
             ("THU DEC 3", ["Senate Banking:", "public hearing,", "3+ hours"], True)]
    for i, (d, ls_, hot) in enumerate(nodes):
        nx = px + colw * i + colw / 2
        c.append(circle(nx, ty, 13 if hot else 10, BRASS if hot else PAPER, "#16294A", 3))
        c.append(text(nx, 190, d, 15, 800, "#16294A" if not hot else "#9A6B12", lh=22, anchor="middle", ls=1.5))
        c.append(text(nx, ty + 24, ls_, 15, 600, "#16294A", lh=21, anchor="middle", opacity=0.85))
    # S2 guardrails
    sy = 346
    c.append(text(px, sy, "NEW GUARDRAILS, PER HIS STATEMENT", 14, 800, "#16294A", lh=22, ls=2.5, opacity=0.6))
    tiles = [("Chief Compliance", "Officer", "new role"), ("VP, Global", "Intelligence", "new role"),
             ("Board committee:", "security + export", "new oversight body"), ("Fleet Intelligence", "", "new tech to spot smuggling")]
    tw = (pw - 12) / 2
    for i, (a1, a2, sub) in enumerate(tiles):
        x = px + (i % 2) * (tw + 12)
        yy = sy + 30 + (i // 2) * 100
        c.append(rect(x, yy, tw, 88, 10, "#FFFFFF", "#16294A", 2.5))
        c.append(circle(x + 30, yy + 44, 16, BRASS, "#16294A", 2.5))
        c.append(text(x + 30, yy + 4, str(i + 1), 18, 800, "#16294A", lh=80, anchor="middle", font=SERIF))
        ln = [a1] + ([a2] if a2 else [])
        c.append(text(x + 58, yy + 8, ln, 17, 800, "#16294A", lh=21, font=SERIF))
        c.append(text(x + 58, yy + 8 + 21 * len(ln) + 4, sub, 13, 600, "#16294A", lh=18, opacity=0.65))
    # S3 quote
    qy = 592
    c.append(rect(px, qy, pw, 150, 10, "#16294A"))
    c.append(text(px + 22, qy + 6, "“", 84, 700, BRASS, lh=84, font=SERIF))
    c.append(text(px + 84, qy + 24, ["Regretfully, I do believe that", "computers are being smuggled", "with our chips in it."], 24, 700, CREAM, lh=32, font=SERIF, style="italic"))
    c.append(text(px + 84, qy + 24 + 32 * 3 + 6, "Jensen Huang, Senate Banking Committee (ABC News)", 13, 600, BRASS, lh=18))
    c.append(rect(px, 756, pw, 54, 10, "none", "#16294A", 2))
    c.append(text(px + pw / 2, 756, "Grilled by senators from both parties on chip diversion", 16, 700, "#16294A", lh=54, anchor="middle", font=SERIF))
    b.append('<g id="Card / Main">' + "".join(c) + '</g>')
    return svg("".join(b), defs)


# =====================================================================
# g72  FORMA (drafting vellum, isometric pipe stages, paired proportional bars)
# =====================================================================
def iso(cx, cy, x, y, z, s=1.0):
    return (cx + (x - y) * 0.866 * s, cy + (x + y) * 0.5 * s - z * s)


def poly(pts, fill, stroke, sw=2.5):
    d = "M" + "L".join(f"{p[0]:.1f} {p[1]:.1f}" for p in pts) + "Z"
    return path(d, fill, stroke, sw)


def iso_box(cx, cy, a, b, c_, cols, ink, inset=0, cav=None, hole=False, bevel=False):
    top, left, right = cols
    P = lambda x, y, z: iso(cx, cy, x, y, z)
    o = []
    o.append(poly([P(0, b, 0), P(a, b, 0), P(a, b, c_), P(0, b, c_)], left, ink))
    o.append(poly([P(a, 0, 0), P(a, b, 0), P(a, b, c_), P(a, 0, c_)], right, ink))
    o.append(poly([P(0, 0, c_), P(a, 0, c_), P(a, b, c_), P(0, b, c_)], top, ink))
    if bevel:
        k = 9
        o.append(poly([P(k, k, c_), P(a - k, k, c_), P(a - k, b - k, c_), P(k, b - k, c_)], "#FFFFFF", ink, 1.8))
    if cav:
        k = 11
        o.append(poly([P(k, k, c_), P(a - k, k, c_), P(a - k, b - k, c_), P(k, b - k, c_)], cav, ink, 2.2))
        o.append(poly([P(k, k, c_), P(a - k, k, c_), P(a - k, k, c_ - 26), P(k, k, c_ - 26)], "#C9D2DB", ink, 1.5))
        o.append(poly([P(k, k, c_), P(k, b - k, c_), P(k, b - k, c_ - 26), P(k, k, c_ - 26)], "#B3BEC9", ink, 1.5))
    if hole:
        pts = []
        for t in range(0, 360, 20):
            yy = b * 0.5 + 12 * math.cos(math.radians(t))
            zz = c_ * 0.5 + 12 * math.sin(math.radians(t))
            pts.append(P(a, yy, zz))
        o.append(poly(pts, ink, ink, 1.5))
    return "".join(o)


def g72():
    BG, OR, SLATE, GRID = "#EEF1F4", "#FF5A1F", "#5B6B7A", "#C9D2DB"
    DK = "#101820"
    grid = "".join(f"M{x} 0V{H}" for x in range(0, W + 1, 24)) + "".join(f"M0 {y}H{W}" for y in range(0, H + 1, 24))
    big = "".join(f"M{x} 0V{H}" for x in range(0, W + 1, 120)) + "".join(f"M0 {y}H{W}" for y in range(0, H + 1, 120))
    b = [rect(0, 0, W, H, 0, BG, name="BG"),
         f'<path d="{grid}" stroke="{GRID}" stroke-width="1" stroke-opacity="0.45" fill="none"/>',
         f'<path d="{big}" stroke="{GRID}" stroke-width="1.5" stroke-opacity="0.9" fill="none"/>']
    b.append(tag("OPEN SOURCE  ·  DEC 3", "#FFFFFF", DK, OR, DK, 3))
    hd, y = headline(["A 3D engine", "for agents,", "in 1.7 MB."], 100, [DK, DK, OR], y=172, k=0.94)
    b.append(hd)
    sh, y = subhead(y + 20, ["Forma swaps headless Blender's 953 MB", "for one Rust binary and an MCP server."], DK, 28, 38, 0.85)
    b.append(sh)
    b.append(callout(y + 14, "Benchmarks are the developer's own,", "not independently verified.", "#FFFFFF", DK, DK, OR, 640, 3))
    b.append(footer("Sources: Forma GitHub repo, 3Druck, IlPunto.AI, AlphaSignal", BG, DK, 0.75))
    cx, cw = 860, 644
    px, pw = cx + 34, cw - 68
    c = [rect(cx, 92, cw, 752, 24, "#FFFFFF", DK, 5, name="Card")]
    c.append(text(px, 114, "FORMA-PIPE", 24, 800, DK, lh=40, ls=5))
    c.append(rect(cx + cw - 34 - 110, 114, 110, 38, 19, OR, DK, 2.5) + text(cx + cw - 34 - 55, 114, "GPL-3.0", 16, 800, "#FFFFFF", lh=38, anchor="middle"))
    # S1 isometric pipeline
    c.append(text(px, 164, "ONE LINE, FOUR STAGES (SCHEMATIC)", 13, 800, DK, lh=22, ls=2.5, opacity=0.55))
    stw = pw / 4
    cols = ("#FFD9C7", "#FF9468", "#FF5A1F")
    labels = [[("box", DK)], [("| bevel", OR)], [("| shell", OR)], [("| cut", OR)]]
    for i in range(4):
        sx = px + stw * i + stw / 2
        a_, b_, h_ = 56, 56, 40
        base = iso(0, 0, 0, 0, 0)
        cxx, cyy = sx - (a_ - b_) * 0.433, 258 - (a_ + b_) * 0.25 + 20
        c.append(iso_box(cxx, cyy, a_, b_, h_, cols, DK, bevel=(i == 1), cav=("#3B4651" if i >= 2 else None), hole=(i == 3)))
        c.append(rect(sx - 38, 308, 76, 28, 14, "#F4F6F8", DK, 2) + mono(sx - 31, 308, [(labels[i][0][0], labels[i][0][1])], 15, 28))
        if i < 3:
            c.append(path(f"M{sx+56} 258H{sx+stw-60}", stroke=DK, sw=2.5, dash="2 6") + arrowhead(sx + stw - 56, 258, 0, DK, 2.5, 8))
    # S2 paired bars
    c.append(text(px, 352, "FORMA vs HEADLESS BLENDER 5.3 (REPORTED)", 13, 800, DK, lh=22, ls=2.5, opacity=0.55))
    rows = [("Install size", 953, 1.7, "953 MB", "~1.7 MB", "~530x smaller"),
            ("Cold start + GLB export", 1306.8, 16.9, "1,306.8 ms", "16.9 ms", "~77x faster"),
            ("Completion tokens, 12 models", 294661, 84551, "294,661", "84,551", "3.49x fewer"),
            ("Pass@3, 67 paired trials", 79.1, 95.5, "79.1%", "95.5%", "+16.4 pp")]
    L = 330
    ry = 378
    for i, (lab, vb, vf, tb, tf, mult) in enumerate(rows):
        yy = ry + i * 70
        c.append(text(px, yy, lab, 15, 800, DK, lh=20))
        c.append(rect(px + pw - 118, yy - 1, 118, 22, 11, "#FFF1EB", OR, 1.8) + text(px + pw - 59, yy - 1, mult, 12.5, 800, OR, lh=22, anchor="middle"))
        if i == 3:
            wb, wf = L * vb / 100, L * vf / 100
        else:
            wb, wf = L, max(6, L * vf / vb)
        c.append(rect(px, yy + 24, wb, 16, 8, "#9AA7B4", DK, 1.8))
        c.append(text(px + wb + 10, yy + 22, tb, 13, 700, SLATE, lh=20))
        c.append(rect(px, yy + 44, wf, 16, 8, OR, DK, 1.8))
        c.append(text(px + wf + 10, yy + 42, tf, 13, 800, OR, lh=20))
    # tiles + terminal
    ty = 662
    tw = (pw - 24) / 3
    tiles = [("4", "MCP tools", "789-token schema"), ("12", "models, 10 labs", "tested head to head"), ("0", "GPU needed", "for the 4-view renderer")]
    for i, (v, l1, l2) in enumerate(tiles):
        x = px + i * (tw + 12)
        c.append(rect(x, ty, tw, 80, 14, "#F4F6F8", DK, 2.5))
        c.append(text(x + 14, ty + 6, v, 34, 800, OR, lh=40, ls=-1))
        c.append(text(x + 14 + (len(v) * 22 + 12), ty + 10, l1, 13, 800, DK, lh=18))
        c.append(text(x + 14, ty + 48, l2, 12.5, 600, DK, lh=18, opacity=0.7))
    c.append(rect(px, 756, pw, 54, 14, DK))
    c.append(mono(px + 20, 756, [("$ ", "#7C8B99"), ("npx -y forma-3d", "#FFFFFF"), (" eval --strict part.forma", "#FF9468")], 17, 54))
    b.append('<g id="Card / Main">' + "".join(c) + '</g>')
    return svg("".join(b))


# =====================================================================
# g73  MITEL (wine mesh, advisory status matrix)
# =====================================================================
def g73():
    BG, RED, AMB, GRN, CR = "#16060E", "#FF3B4E", "#FFB020", "#3DDC97", "#FFEDEA"
    defs = rglow("g1", "#8A1636", 0.85) + rglow("g2", "#FF5A36", 0.35) + rglow("g3", "#4B0F2A", 0.9)
    b = [rect(0, 0, W, H, 0, BG, name="BG"),
         '<circle cx="240" cy="120" r="600" fill="url(#g1)"/><circle cx="1500" cy="860" r="520" fill="url(#g2)"/><circle cx="900" cy="500" r="480" fill="url(#g3)"/>']
    b.append(tag("SECURITY  ·  DEC 3", "#2A0B18", CR, RED, RED, 2))
    hd, y = headline(["Mitel flaws", "exploited.", "No patch yet."], 92, [CR, CR, RED], y=172, k=0.94)
    b.append(hd)
    sh, y = subhead(y + 18, ["MiCollab and MiVB SVI: Mitel offers only", "a hardening script, and says it hurts service."], CR, 27, 37, 0.8)
    b.append(sh)
    b.append(callout(y + 14, "Even 10.3.0.18, the November fix build,", "is listed as affected.", "#2A0B18", RED, CR, AMB, 640, 2))
    b.append(footer("Sources: Mitel MISA-2026-0015, NHS England, CERT-FR, Rescana", BG, CR, 0.65))
    cx, cw = 860, 644
    px, pw = cx + 34, cw - 68
    c = [rect(cx, 92, cw, 752, 34, "#FFFFFF", "#FF3B4E", 2.5, opacity=0.06, so=0.7, name="Card")]
    c.append(text(px, 112, "ADVISORY MATRIX", 22, 700, CR, lh=40, ls=5, opacity=0.9))
    c.append(rect(cx + cw - 34 - 168, 112, 168, 40, 20, "#2A0B18", RED, 2) + text(cx + cw - 34 - 84, 112, "MISA-2026-0015", 14.5, 800, RED, lh=40, anchor="middle"))
    # matrix
    c.append(text(px, 166, "NOVEMBER VS TODAY", 13, 800, CR, lh=22, ls=2.5, opacity=0.55))
    lw = 128
    gw = (pw - lw - 3 * 8) / 3
    heads = ["CVE IDs", "Patch", "Exploited"]
    for j, h in enumerate(heads):
        c.append(text(px + lw + 8 + j * (gw + 8) + gw / 2, 190, h, 14, 800, CR, lh=22, anchor="middle", opacity=0.75, ls=1))
    matrix = [
        (["Nov 16", "MISA-2026-0012"], [("ok", ["5 CVEs"]), ("ok", ["10.3.0.18", "+ KB patch"]), ("bad", ["CISA KEV", "Nov 25"])]),
        (["Dec 2", "MISA-2026-0015"], [("no", ["none", "assigned"]), ("no", ["in", "development"]), ("bad", ["confirmed", "by Mitel"])]),
    ]
    for i, (lab, cells) in enumerate(matrix):
        yy = 216 + i * 104
        c.append(text(px, yy + 10, lab[0], 22, 800, CR, lh=28, ls=-0.5))
        c.append(text(px, yy + 42, lab[1], 12.5, 600, CR, lh=18, opacity=0.65))
        for j, (kind, ls_) in enumerate(cells):
            x = px + lw + 8 + j * (gw + 8)
            if kind == "ok":
                c.append(rect(x, yy, gw, 94, 16, GRN, GRN, 2, opacity=0.14))
                col = GRN
            elif kind == "no":
                c.append(rect(x, yy, gw, 94, 16, RED, RED, 2, opacity=0.2))
                col = RED
            else:
                c.append(rect(x, yy, gw, 94, 16, AMB, AMB, 2, opacity=0.18))
                col = AMB
            mx, my = x + 24, yy + 24
            if kind == "ok":
                c.append(path(f"M{mx-8} {my}L{mx-2} {my+7}L{mx+9} {my-8}", stroke=col, sw=4))
            elif kind == "no":
                c.append(path(f"M{mx-7} {my-7}L{mx+7} {my+7}M{mx+7} {my-7}L{mx-7} {my+7}", stroke=col, sw=4))
            else:
                c.append(path(f"M{mx} {my-9}V{my+3}", stroke=col, sw=4) + circle(mx, my + 9, 2.6, col))
            c.append(text(x + 10, yy + 40, ls_, 14.5, 700, CR, lh=20))
    # affected builds
    by = 438
    c.append(text(px, by, "AFFECTED BUILDS (SUPPORTED VERSIONS)", 13, 800, CR, lh=22, ls=2.5, opacity=0.55))
    x = px
    for lab, col in [("MiCollab 10.3.0.18 and earlier", RED), ("MiVB SVI R2.1.0.9-2 and earlier", AMB)]:
        sv, w = chip(x, by + 28, lab, 14, "#2A0B18", col, CR, 2, 40, 16)
        c.append(sv)
        x += w + 10
    # stat tiles
    sy = 528
    tw = (pw - 12) / 2
    c.append(rect(px, sy, tw, 112, 18, "#FFFFFF", "#FF3B4E", 2, opacity=0.07, so=0.5))
    c.append(text(px + 16, sy + 8, "32 min", 44, 800, RED, lh=54, ls=-1.5))
    c.append(text(px + 16, sy + 62, ["Nov attacks: first request to", "domain-controller login (Accenture)"], 13, 600, CR, lh=18, opacity=0.78))
    x2 = px + tw + 12
    c.append(rect(x2, sy, tw, 112, 18, "#FFFFFF", "#FF3B4E", 2, opacity=0.07, so=0.5))
    c.append(text(x2 + 16, sy + 8, "0", 44, 800, AMB, lh=54, ls=-1.5))
    c.append(text(x2 + 16, sy + 62, ["public indicators of compromise,", "and no CVE numbers yet"], 13, 600, CR, lh=18, opacity=0.78))
    # actions
    ay = 656
    c.append(text(px, ay, "WHAT TO DO NOW", 13, 800, CR, lh=22, ls=2.5, opacity=0.55))
    acts = [("Apply the hardening in Mitel KB000129466 (test first)", RED),
            ("Pull exposed systems off untrusted networks", AMB),
            ("Hunt for compromise; rotate stored credentials", GRN)]
    for i, (t, col) in enumerate(acts):
        yy = ay + 26 + i * 50
        c.append(rect(px, yy, pw, 42, 21, "#FFFFFF", None, 0, opacity=0.06))
        c.append(circle(px + 21, yy + 21, 13, col) + text(px + 21, yy, str(i + 1), 15, 800, "#16060E", lh=42, anchor="middle"))
        c.append(text(px + 46, yy, t, 14.5, 600, CR, lh=42))
    b.append('<g id="Card / Main">' + "".join(c) + '</g>')
    return svg("".join(b), defs)


GRAPHICS = {
    "71-huang-senate-hearing": g71,
    "72-forma-3d-engine-for-agents": g72,
    "73-mitel-micollab-exploited-no-patch": g73,
}

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "out15"
    os.makedirs(out, exist_ok=True)
    for name, fn in GRAPHICS.items():
        with open(os.path.join(out, name + ".svg"), "w") as f:
            f.write(fn())
        print("wrote", name)
