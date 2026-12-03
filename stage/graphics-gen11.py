#!/usr/bin/env python3
"""Digivated graphics batch 13 (Dec 3 19:18 UTC), SELF-CONTAINED. g64-g67.
g64 MedGemma 2: clinical light/teal Swiss layout, memory-ladder columns + dot-plot of gains
g65 Method Security $140M: phosphor RADAR SCOPE with control rings + investor chips
g66 Mistral Crashtral: hazard-yellow industrial, 3-frame crash strip (illustrative), mesh funnel, paired bars
g67 Rex terminal: sunset gradient mesh + terminal window, real CLI flags, Activity Mode lanes
"""
import html, os, sys, math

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


def text(x, top, lines, size, weight=700, fill=INK, lh=None, opacity=1, ls=0, anchor="start", name=None):
    if isinstance(lines, str):
        lines = [lines]
    lh = lh or round(size * 1.2)
    out = []
    for i, ln in enumerate(lines):
        base = top + i * lh + lh / 2 + size * 0.36
        out.append(f'<text x="{x}" y="{base:.1f}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" '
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
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{fill}" fill-opacity="{opacity}"{st}/>'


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


def headline(lines, size, fills, y=172, ls=-3, k=0.93):
    lh = round(size * k)
    o = "".join(text(96, y + i * lh, ln, size, 800, fills[i] if isinstance(fills, list) else fills, lh=lh, ls=ls) for i, ln in enumerate(lines))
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


# =====================================================================
# g64  MEDGEMMA 2  (clinical light / teal, memory ladder + dot plot)
# =====================================================================
def g64():
    BG, NAVY, TEAL, AMB = "#F1FAF7", "#0B2A33", "#0FA89B", "#F29D1F"
    defs = rglow("a", "#9BE8DA", 0.9) + rglow("b", "#CFE9FF", 0.9) + grad("gt", TEAL, "#2B7BE4", 0, 0, 1, 0)
    ekg = "M0 0H60L72 -26L90 40L104 -52L120 30L130 0H220L232 -14L244 14L252 0H360"
    b = [rect(0, 0, W, H, 0, BG, name="BG"),
         '<circle cx="160" cy="80" r="520" fill="url(#a)"/><circle cx="1500" cy="860" r="500" fill="url(#b)"/>',
         f'<g transform="translate(40 700)">{path(ekg, stroke=TEAL, sw=3, op=0.22)}</g>']
    b.append(tag("AI NEWS  ·  DEC 3", "#FFFFFF", NAVY, TEAL, NAVY, 3))
    hd, y = headline(["MedGemma 2:", "health AI from", "rack to phone."], 84, [NAVY, NAVY, "url(#gt)"], k=0.95)
    b.append(hd)
    sh, y = subhead(y + 22, ["Google's open model adds tool calling,", "EHR queries and cited answers."], NAVY, 28, 38, 0.85)
    b.append(sh)
    b.append(callout(y + 16, "Not for direct clinical decisions:", "developers must validate it first.", "#FFFFFF", NAVY, NAVY, TEAL, 640, 3))
    b.append(footer("Sources: Google Research blog, Healthcare Dive", BG, NAVY, 0.7))
    cx, cw = 860, 644
    px, pw = cx + 34, cw - 68
    c = [rect(cx, 92, cw, 752, 40, "#FFFFFF", NAVY, 5, opacity=0.9, name="Card")]
    c.append(text(px, 118, "MEDGEMMA 2 · OPEN WEIGHTS", 22, 800, NAVY, lh=40, ls=3.5))
    c.append(rect(cx + cw - 34 - 124, 118, 124, 40, 20, NAVY) + text(cx + cw - 34 - 62, 118, "Gemma 4", 19, 700, "#FFFFFF", lh=40, anchor="middle"))
    # memory ladder
    c.append(text(px, 176, "INFERENCE MEMORY NEEDED", 16, 800, NAVY, lh=22, ls=2.5, opacity=0.6))
    cols = [("~58 GB", 58, "26B MoE", "4B active/token", "A100 80GB, H100", TEAL),
            ("~18 GB", 18, "E4B · 16-bit", "single 24GB GPU", "L4, RTX 4090", AMB),
            ("~4-5 GB", 4.5, "E4B · 4/8-bit", "Android + iOS", "Pixel 11 Pro, S26", AMB)]
    colw = (pw - 24) / 3
    base = 368
    for i, (val, gb, n1, n2, n3, col) in enumerate(cols):
        x = px + i * (colw + 12)
        hh = max(10, 128 * gb / 58)
        c.append(rect(x, 200, colw, 168, 16, "#EAF6F3"))
        c.append(rect(x + 18, base - hh, colw - 36, hh, 8, col))
        c.append(text(x + colw / 2, base - hh - 38, val, 28, 800, NAVY, lh=34, anchor="middle", ls=-0.5))
        c.append(text(x + colw / 2, base + 12, n1, 17, 800, NAVY, lh=24, anchor="middle"))
        c.append(text(x + colw / 2, base + 36, [n2, n3], 14, 500, NAVY, lh=19, anchor="middle", opacity=0.72))
    # dot plot
    py = 478
    c.append(text(px, py, "GAIN OVER GEMMA 4 (RELATIVE)", 16, 800, NAVY, lh=22, ls=2.5, opacity=0.6))
    lx = px + pw
    c.append(circle(lx - 196, py + 11, 7, TEAL) + text(lx - 182, py, "26B MoE", 15, 700, NAVY, lh=22))
    c.append(circle(lx - 90, py + 11, 7, AMB) + text(lx - 76, py, "E4B", 15, 700, NAVY, lh=22))
    ax0, ax1 = px + 168, px + pw - 14
    scale = (ax1 - ax0) / 60.0
    rows = [("MedAgentBench", 6, 9, None), ("MedCalc-Bench", 10, 56, None),
            ("Grounded Q&A*", 5, 11, None), ("AgentEHR (F1)", 31, None, ">2.5x")]
    ry = py + 40
    for i, (lab, a, bv, big) in enumerate(rows):
        yy = ry + i * 58
        c.append(text(px, yy - 4, lab, 16, 700, NAVY, lh=26))
        c.append(line(ax0, yy + 9, ax1, yy + 9, NAVY, 2, op=0.12))
        xa = ax0 + a * scale
        if bv is not None:
            xb = ax0 + bv * scale
            c.append(line(xa, yy + 9, xb, yy + 9, NAVY, 4, op=0.25))
            c.append(circle(xb, yy + 9, 8, AMB, "#FFFFFF", 2))
            if xb > ax1 - 44:
                c.append(text(xb, yy - 20, f"+{bv}%", 14, 800, NAVY, lh=18, anchor="middle"))
            else:
                c.append(text(xb + 14, yy, f"+{bv}%", 14, 800, NAVY, lh=18, anchor="start"))
        else:
            c.append(line(xa, yy + 9, ax1, yy + 9, NAVY, 4, op=0.25))
            c.append(path(f"M{ax1-6} {yy+1}L{ax1+4} {yy+9}L{ax1-6} {yy+17}", stroke=AMB, sw=4))
            c.append(text(ax1 - 4, yy - 20, big, 14, 800, NAVY, lh=18, anchor="end"))
        c.append(circle(xa, yy + 9, 8, TEAL, "#FFFFFF", 2))
        c.append(text(xa - 14, yy, f"+{a}%", 14, 800, NAVY, lh=18, anchor="end"))
    c.append(text(px, 724, "*Google's internal grounded clinical Q&A benchmark", 13, 500, NAVY, lh=18, opacity=0.55))
    c.append(rect(px, 752, pw, 60, 22, NAVY))
    c.append(text(px + pw / 2, 752, "Hugging Face · Ollama · vLLM · llama.cpp · MLX", 18, 700, "#FFFFFF", lh=60, anchor="middle"))
    b.append('<g id="Card / Main">' + "".join(c) + '</g>')
    return svg("".join(b), defs)


# =====================================================================
# g65  METHOD SECURITY  (phosphor radar scope)
# =====================================================================
def g65():
    BG, PH, AM, CR = "#06100C", "#52F2A0", "#FFB547", "#E6FFF1"
    defs = (rglow("gl", "#0F6B45", 0.55) + rglow("g2", AM, 0.12) +
            '<radialGradient id="sw" cx="0" cy="1" r="1"><stop offset="0" stop-color="#52F2A0" stop-opacity="0.55"/>'
            '<stop offset="1" stop-color="#52F2A0" stop-opacity="0"/></radialGradient>')
    grid = "".join(f"M{x} 0V{H}" for x in range(0, W + 1, 40)) + "".join(f"M0 {y}H{W}" for y in range(0, H + 1, 40))
    b = [rect(0, 0, W, H, 0, BG, name="BG"),
         '<circle cx="1180" cy="400" r="640" fill="url(#gl)"/><circle cx="150" cy="860" r="420" fill="url(#g2)"/>',
         f'<path d="{grid}" stroke="{PH}" stroke-opacity="0.045" fill="none"/>']
    b.append(tag("FUNDING  ·  DEC 3", "none", CR, AM, PH, 2))
    hd, y = headline(["Method hits", "$1.4 billion."], 100, [CR, PH])
    b.append(hd)
    sh, y = subhead(y + 28, ["The AI cyber-ops platform raised a $140M", "Series B led by Elad Gil and Thrive."], CR, 29, 39, 0.8)
    b.append(sh)
    b.append(callout(y + 18, "Customers set where it runs, what it", "acts on, and which steps need a human.", "#0B1F17", PH, CR, PH, 640, 2))
    b.append(footer("Sources: Method blog, Unite.AI, beinsure, WSJ", BG, CR, 0.7))
    cx, cw = 860, 644
    px, pw = cx + 34, cw - 68
    c = [rect(cx, 92, cw, 752, 36, "#09170F", PH, 2, so=0.5, name="Card")]
    c.append(text(px, 118, "CONTROL RINGS", 22, 800, CR, lh=40, ls=5))
    c.append(rect(cx + cw - 34 - 168, 118, 168, 40, 20, "none", AM, 2) + text(cx + cw - 34 - 84, 118, "Series B · $140M", 16, 800, AM, lh=40, anchor="middle"))
    ox, oy = px + 176, 366
    rr = [52, 106, 160]
    for r in rr:
        c.append(circle(ox, oy, r, "none", PH, 2, so=0.55))
    c.append(line(ox - 170, oy, ox + 170, oy, PH, 1, op=0.2))
    c.append(line(ox, oy - 170, ox, oy + 170, PH, 1, op=0.2))
    # sweep wedge (clipped to outer ring via path)
    a0, a1 = math.radians(-150), math.radians(-100)
    R = 160
    wd = f"M{ox} {oy}L{ox+R*math.cos(a0):.1f} {oy+R*math.sin(a0):.1f}A{R} {R} 0 0 1 {ox+R*math.cos(a1):.1f} {oy+R*math.sin(a1):.1f}Z"
    c.append(path(wd, "url(#sw)", fo=0.9))
    c.append(line(ox, oy, ox + R * math.cos(a1), oy + R * math.sin(a1), PH, 3, op=0.9))
    c.append(circle(ox, oy, 24, PH))
    c.append(text(ox, oy - 20, "YOU", 14, 800, "#06100C", lh=40, anchor="middle"))
    labels = [("Environment", "cloud, on-prem or restricted", rr[0], -50, 226),
              ("Permitted actions", "limits on what agents touch", rr[1], 5, 346),
              ("Human approval", "required for selected steps", rr[2], 50, 462)]
    lx = ox + 190
    for n, sub, r, ang, ly in labels:
        a = math.radians(ang)
        ex, ey = ox + r * math.cos(a), oy + r * math.sin(a)
        c.append(circle(ex, ey, 7, AM, "#06100C", 2))
        c.append(path(f"M{ex+7:.1f} {ey:.1f}L{lx-8} {ly+22}", stroke=AM, sw=1.5, op=0.8, dash="4 4"))
        c.append(text(lx, ly, n, 17, 800, CR, lh=24))
        c.append(text(lx, ly + 24, sub, 13, 500, CR, lh=18, opacity=0.7))
    c.append(text(ox, oy + 184, "Rings paraphrase Method's blog and Unite.AI", 13, 600, CR, lh=20, anchor="middle", opacity=0.55))
    # investors
    iy = 590
    c.append(text(px, iy, "INVESTORS", 16, 800, PH, lh=22, ls=3, opacity=0.8))
    row, xc = 0, px
    items = [("Elad Gil", True), ("Thrive Capital", True), ("a16z", False), ("General Catalyst", False), ("Blackstone*", False),
             ("Pax Ventures", False), ("137 Ventures", False), ("Positive Sum", False)]
    for n, lead in items:
        ch, w = chip(0, 0, n, 15, "none", PH if lead else CR, PH if lead else CR, 2 if lead else 1.5, 34, 14, 1 if lead else 0.5)
        if xc + w > px + pw:
            row += 1
            xc = px
        c.append(f'<g transform="translate({xc} {iy+28+row*42})">{ch}</g>')
        xc += w + 8
    c.append(text(px + pw, iy + 28 + 2 * 42 - 4, "*also a customer  ·  + Glynn Capital, Cognition", 12, 500, CR, lh=18, anchor="end", opacity=0.55))
    sy = 722
    tw = (pw - 24) / 3
    stats = [("$1.4B", ["valuation", "(Series B)"]), ("2023", ["founded; ex-Palantir,", "Shield AI, US cyber"]), ("Fortune 100", ["customers, plus US gov", "and Dept of War"])]
    for i, (v, ls_) in enumerate(stats):
        x = px + i * (tw + 12)
        c.append(rect(x, sy, tw, 100, 18, "#0E2218", PH, 1.5, so=0.4))
        c.append(text(x + 14, sy + 8, v, 30 if i < 2 else 24, 800, AM if i == 0 else PH, lh=40, ls=-1))
        c.append(text(x + 14, sy + 48, ls_, 14, 500, CR, lh=19, opacity=0.75))
    b.append('<g id="Card / Main">' + "".join(c) + '</g>')
    return svg("".join(b), defs)


# =====================================================================
# g66  MISTRAL CRASHTRAL  (hazard yellow industrial)
# =====================================================================
def car(x, y, s, crush, col, mesh=True):
    """side-view car, nose to the right; crush 0..1 shortens the front. returns svg group."""
    L = 150 * s
    nose = L - crush * 62 * s
    hood = max(nose - 38 * s, L * 0.55)
    d = (f"M0 {40*s}L0 {22*s}L{26*s} {20*s}L{52*s} {2*s}L{98*s} {2*s}L{hood:.1f} {20*s}L{nose:.1f} {26*s}"
         f"L{nose:.1f} {40*s}Z")
    if crush > 0.5:
        d = (f"M0 {40*s}L0 {22*s}L{26*s} {20*s}L{50*s} {4*s}L{90*s} {6*s}L{hood-6*s:.1f} {16*s}L{nose-4*s:.1f} {24*s}"
             f"L{nose:.1f} {30*s}L{nose-3*s:.1f} {40*s}Z")
    o = [f'<g transform="translate({x} {y})">', path(d, col, INK, 3 * s)]
    if mesh:
        for i in range(1, 6):
            xx = i * nose / 6
            o.append(line(xx, 6 * s, xx, 40 * s, INK, 1, op=0.35))
        o.append(line(0, 24 * s, nose, 24 * s, INK, 1, op=0.35))
    o.append(path(f"M{56*s:.1f} {4*s:.1f}L{50*s:.1f} {20*s:.1f}L{96*s:.1f} {20*s:.1f}L{92*s:.1f} {4*s:.1f}Z", "#FFFFFF", INK, 2, fo=0.8))
    for wx in (30 * s, min(120 * s, nose - 16 * s)):
        o.append(circle(round(wx, 1), 42 * s, 9 * s, INK) + circle(round(wx, 1), 42 * s, 3.5 * s, "#FFFFFF"))
    o.append('</g>')
    return "".join(o)


def g66():
    BG, Y, CR = "#FFD21F", "#FFD21F", "#FFFBE6"
    defs = rglow("g1", "#FFF1A8", 0.9) + (
        '<pattern id="hz" width="40" height="40" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
        f'<rect width="20" height="40" fill="{INK}"/></pattern>')
    b = [rect(0, 0, W, H, 0, BG, name="BG"),
         '<circle cx="200" cy="120" r="520" fill="url(#g1)"/>',
         f'<rect x="0" y="0" width="{W}" height="30" fill="url(#hz)"/><rect x="0" y="870" width="{W}" height="30" fill="url(#hz)"/>']
    b.append(tag("AI NEWS  ·  DEC 3", "#FFFFFF", INK, "#FF5A36", INK, 3))
    hd, y = headline(["Crash tests", "in seconds."], 108, [INK, INK])
    b.append(hd)
    sh, y = subhead(y + 26, ["Mistral's Crashtral predicts how a vehicle", "deforms in a frontal crash."], INK, 29, 39, 0.9)
    b.append(sh)
    b.append(callout(y + 18, "Early preview. Open weights are", "promised for January 2027.", "#FFFFFF", INK, INK, "#E5381C", 640, 4))
    b.append(footer("Sources: Mistral AI, The Decoder, MLQ.ai, Korea Herald", BG, INK, 0.85))
    cx, cw = 860, 644
    px, pw = cx + 34, cw - 68
    c = [rect(cx, 62, cw, 782, 40, "#FFFFFF", INK, 5, name="Card")]
    c.append(text(px, 84, "CRASHTRAL", 24, 800, INK, lh=40, ls=5))
    c.append(rect(cx + cw - 34 - 190, 84, 190, 40, 20, "#E5381C", INK, 3) + text(cx + cw - 34 - 95, 84, "illustrative frames", 15, 800, "#FFFFFF", lh=40, anchor="middle"))
    # frames
    fy, fh = 138, 168
    fw = (pw - 24) / 3
    crushes = [0.0, 0.45, 1.0]
    caps = ["t0", "mid-crash", "late"]
    for i, cr in enumerate(crushes):
        x = px + i * (fw + 12)
        c.append(rect(x, fy, fw, fh, 18, "#FFF6C7", INK, 3))
        c.append(rect(x + fw - 16, fy + 22, 10, fh - 54, 3, INK))
        c.append(line(x + 12, fy + fh - 40, x + fw - 12, fy + fh - 40, INK, 3, op=0.5))
        c.append(car(x + 14, fy + 58, 0.92, cr, "#8FD3FF" if i == 0 else ("#FFB38A" if i == 1 else "#FF8A66")))
        c.append(text(x + fw / 2, fy + fh - 34, caps[i], 14, 800, INK, lh=26, anchor="middle"))
    c.append(text(px + pw / 2, fy + fh + 4, "Model outputs stress, strain and motion every 5 ms", 13, 600, INK, lh=20, anchor="middle", opacity=0.6))
    # mesh -> tokens
    uy = 346
    c.append(text(px, uy, "WHAT IT READS", 15, 800, INK, lh=22, ls=2.5, opacity=0.6))
    fy2 = uy + 30
    gw, gh = 250, 64
    c.append(rect(px, fy2, gw, gh, 12, "#FFE98A", INK, 3))
    for k in range(1, 20):
        c.append(line(px + 3 + k * (gw - 6) / 20, fy2 + 4, px + 3 + k * (gw - 6) / 20, fy2 + gh - 4, INK, 1, op=0.22))
    for k in range(1, 5):
        c.append(line(px + 4, fy2 + k * gh / 5, px + gw - 4, fy2 + k * gh / 5, INK, 1, op=0.22))
    c.append(rect(px + 62, fy2 + 16, 126, 32, 16, "#FFFFFF", INK, 2.5))
    c.append(text(px + 125, fy2 + 16, "20M+ nodes", 16, 800, INK, lh=32, anchor="middle"))
    c.append(path(f"M{px+gw+14} {fy2+32}H{px+gw+70}M{px+gw+58} {fy2+20}L{px+gw+70} {fy2+32}L{px+gw+58} {fy2+44}", stroke=INK, sw=4))
    tx0 = px + gw + 92
    for r_ in range(2):
        for k in range(5):
            c.append(rect(tx0 + k * 26, fy2 + 6 + r_ * 28, 20, 22, 5, INK))
    c.append(text(tx0, fy2 + 62, "a few thousand tokens", 13, 800, INK, lh=18))
    # paired bars
    by = 470
    c.append(text(px, by, "SIMS NEEDED TO ADAPT TO AN UNSEEN TRUCK", 15, 800, INK, lh=22, ls=2.5, opacity=0.6))
    mx = pw - 188 - 56
    for j, (lab, v, col) in enumerate([("Pre-trained on 1 vehicle", 108, "#C9C2A0"), ("Pre-trained on 8 vehicles", 44, "#E5381C")]):
        yy = by + 30 + j * 44
        c.append(text(px, yy, lab, 15, 700, INK, lh=34))
        c.append(rect(px + 188, yy + 2, mx * v / 108, 30, 12, col, INK, 2.5))
        c.append(text(px + 188 + mx * v / 108 + 10, yy, str(v), 20, 800, INK, lh=34))
    # tiles
    ty = 592
    tw = (pw - 24) / 3
    tiles = [("40,000", ["full-vehicle crash", "simulations in training"]), ("1.5B", ["parameters in the", "largest version"]),
             ("18x", ["fewer sims on a 5x", "finer mesh vs scratch"])]
    for i, (v, ls_) in enumerate(tiles):
        x = px + i * (tw + 12)
        c.append(rect(x, ty, tw, 118, 20, "#FFF6C7", INK, 3))
        c.append(text(x + 14, ty + 8, v, 36, 800, "#E5381C" if i == 2 else INK, lh=48, ls=-1))
        c.append(text(x + 14, ty + 60, ls_, 13, 600, INK, lh=18, opacity=0.8))
    c.append(rect(px, ty + 134, pw, 80, 22, INK))
    c.append(text(px + 24, ty + 142, "Classic FEA runs: hours on hundreds to", 16, 600, "#FFFFFF", lh=26, opacity=0.9))
    c.append(text(px + 24, ty + 168, "thousands of CPU cores. Crashtral: seconds.", 16, 800, Y, lh=26))
    b.append('<g id="Card / Main">' + "".join(c) + '</g>')
    return svg("".join(b), defs)


# =====================================================================
# g67  REX  (sunset mesh + terminal window)
# =====================================================================
def g67():
    BG = "#FFF1E6"
    DK, PNK, VIO, ORG = "#2A1235", "#FF5E8A", "#6A4DFF", "#FF8A3D"
    TB, TXT, DIM, GRN, YEL, CYN = "#14101C", "#F4ECFF", "#8E86A8", "#6BE3A0", "#FFD66B", "#6FD6FF"
    defs = (rglow("a", "#FFB26B", 0.95) + rglow("b", "#FF7FA8", 0.8) + rglow("c", "#B79CFF", 0.9) + rglow("d", "#FFD6A0", 0.9)
            + grad("gp", PNK, VIO, 0, 0, 1, 0))
    b = [rect(0, 0, W, H, 0, BG, name="BG"),
         '<circle cx="160" cy="130" r="520" fill="url(#a)"/><circle cx="700" cy="900" r="460" fill="url(#d)"/>'
         '<circle cx="1500" cy="150" r="480" fill="url(#c)"/><circle cx="1520" cy="860" r="460" fill="url(#b)"/>']
    b.append(tag("DEV TOOLS  ·  DEC 3", "#FFFFFF", DK, PNK, DK, 3))
    hd, y = headline(["Rex is open", "to everyone."], 100, [DK, "url(#gp)"])
    b.append(hd)
    sh, y = subhead(y + 28, ["The multiplexing terminal drops its waitlist.", "Free, no account, no telemetry."], DK, 29, 39, 0.85)
    b.append(sh)
    b.append(callout(y + 18, "macOS and iOS clients ship today.", "Windows client: early 2027.", "#FFFFFF", DK, DK, VIO, 640, 3))
    b.append(footer("Sources: Superlogical blog, Mitchell Hashimoto + @almonk on X", BG, DK, 0.75))
    cx, cw = 860, 644
    px, pw = cx + 34, cw - 68
    c = [rect(cx, 92, cw, 752, 30, TB, "#FFFFFF", 2, so=0.25, name="Card")]
    for i, col in enumerate(["#FF5F57", "#FEBC2E", "#28C840"]):
        c.append(circle(cx + 40 + i * 26, 124, 8, col))
    c.append(text(cx + cw / 2, 108, "rex  ·  studio", 17, 600, TXT, lh=32, anchor="middle", opacity=0.6))
    c.append(line(cx, 154, cx + cw, 154, "#FFFFFF", 1, op=0.1))
    cmds = [[("$ ", DIM), ("rex run ", GRN), ("--label tests --split=below ", YEL), ("-- make test", TXT)],
            [("$ ", DIM), ("rex wait ", GRN), ("tests", YEL), ("; echo $?", TXT)],
            [("$ ", DIM), ("rex capture ", GRN), ("-b tests ", YEL), ("| grep -- '--- FAIL'", TXT)]]
    notes = ["# start a command in a new pane, any host", "# wait for it to finish, read the exit code", "# read its screen and scrollback"]
    yy = 172
    for cm, nt in zip(cmds, notes):
        c.append(mono(px, yy, cm, 16, 30))
        c.append(text(px + 26, yy + 28, nt, 13, 500, DIM, lh=20))
        yy += 66
    c.append(text(px, yy + 4, "Programs can report working / waiting / done through open protocols.", 13, 500, DIM, lh=20))
    # activity mode
    ay = 424
    c.append(text(px, ay, "ACTIVITY MODE", 15, 800, "#FFFFFF", lh=22, ls=3, opacity=0.6))
    c.append(rect(px + pw - 130, ay, 130, 24, 12, "none", DIM, 1.5, so=0.8) + text(px + pw - 65, ay, "example panes", 12, 700, DIM, lh=24, anchor="middle"))
    lanes = [("Working", ORG, ["claude code", "vite dev"]), ("Waiting on you", PNK, ["agent: approve?"]), ("Done", GRN, ["deploy", "make test"])]
    lw = (pw - 24) / 3
    for i, (nm, col, items) in enumerate(lanes):
        x = px + i * (lw + 12)
        c.append(rect(x, ay + 36, lw, 150, 18, "#1E1829", col, 1.5, so=0.7))
        c.append(circle(x + 18, ay + 58, 6, col))
        c.append(text(x + 32, ay + 46, nm, 15, 800, TXT, lh=24))
        for k, it in enumerate(items):
            c.append(rect(x + 12, ay + 84 + k * 44, lw - 24, 36, 12, "#2A2338"))
            c.append(text(x + lw / 2, ay + 84 + k * 44, it, 13, 600, TXT, lh=36, anchor="middle", opacity=0.9))
    # platforms
    py = 636
    c.append(text(px, py, "WHERE IT RUNS", 15, 800, "#FFFFFF", lh=22, ls=3, opacity=0.6))
    plats = [("macOS 15+", "native app"), ("iPhone · iPad", "iOS 18+"), ("Server", "Linux, FreeBSD, Windows")]
    for i, (a, s_) in enumerate(plats):
        x = px + i * (lw + 12)
        c.append(rect(x, py + 30, lw, 62, 16, "none", CYN, 1.5, so=0.6))
        c.append(text(x + 14, py + 36, a, 15, 800, CYN, lh=24))
        c.append(text(x + 14, py + 60, s_, 12, 500, TXT, lh=20, opacity=0.7))
    sy = 746
    c.append(rect(px, sy, pw, 66, 20, "url(#gp)"))
    c.append(text(px + pw / 2, sy, "~140,000 beta invites in 2 months · 41 built-in themes", 17, 800, "#FFFFFF", lh=66, anchor="middle"))
    b.append('<g id="Card / Main">' + "".join(c) + '</g>')
    return svg("".join(b), defs)


GRAPHICS = {
    "64-medgemma-2": g64,
    "65-method-security-140m": g65,
    "66-mistral-crashtral": g66,
    "67-rex-terminal-open": g67,
}

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "out13"
    os.makedirs(out, exist_ok=True)
    for name, fn in GRAPHICS.items():
        with open(os.path.join(out, name + ".svg"), "w") as f:
            f.write(fn())
        print("wrote", name)
