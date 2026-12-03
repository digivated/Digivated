#!/usr/bin/env python3
"""Digivated graphics batch 12 (Dec 3 17:18 UTC), SELF-CONTAINED. g60-g63.
g60 MiniMax M4: charcoal + hot orange SPEC SHEET with zoom-lens sliver + paired bars
g61 Tokedex: pastel gradient mesh + SANKEY-style gateway flow + rule card
g62 Crunchbase Nov funding: forest/gold data-viz TREEMAP + 100% bar + chips
g63 Molmo 3: thermal depth-map scene illustration + win/lose bars
"""
import html, os, sys, math

W, H = 1600, 900
FONT = "Inter, 'Helvetica Neue', Arial, sans-serif"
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


def rect(x, y, w, h, rx=0, fill="none", stroke=None, sw=0, opacity=1, name=None, dash=None, so=1):
    st = f' stroke="{stroke}" stroke-width="{sw}" stroke-opacity="{so}"' if stroke else ""
    if dash:
        st += f' stroke-dasharray="{dash}"'
    idp = f' id="{name}"' if name else ""
    if stroke:
        x, y, w, h, rx = x + sw / 2, y + sw / 2, w - sw, h - sw, max(rx - sw / 2, 0)
    return f'<rect{idp} x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" fill-opacity="{opacity}"{st}/>'


def circle(cx, cy, r, fill, stroke=None, sw=0, opacity=1):
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" fill-opacity="{opacity}"{st}/>'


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


# =====================================================================
# g60  MINIMAX M4  (spec sheet)
# =====================================================================
def g60():
    BG, OR, CR, GR = "#0E0F12", "#FF5B2E", "#F4EFE6", "#2A2C33"
    defs = grad("gO", "#FF8A3D", "#FF3D6E") + rglow("gl", OR, 0.35)
    grid = "".join(f"M{x} 0V{H}" for x in range(0, W + 1, 100)) + "".join(f"M0 {y}H{W}" for y in range(0, H + 1, 100))
    b = [rect(0, 0, W, H, 0, BG, name="BG"),
         '<circle cx="1500" cy="140" r="520" fill="url(#gl)"/>',
         f'<path d="{grid}" stroke="#FFFFFF" stroke-opacity="0.04" fill="none"/>']
    b.append(tag("AI NEWS  ·  DEC 3", "none", CR, OR, CR, 2))
    hd, y = headline(["2.74 trillion", "parameters."], 100, [CR, "url(#gO)"])
    b.append(hd)
    sh, y = subhead(y + 28, ["MiniMax M4 uses only 66B of them", "per token, and runs on Huawei Ascend."], CR, 30, 40, 0.8)
    b.append(sh)
    b.append(callout(y + 20, "Open-weight, but weights are not out yet.", "Hosted API only at launch.", "#1B1D22", OR, CR, OR, 640, 2))
    b.append(footer("Sources: MiniMax GitHub, Unite.AI, Bloomberg", BG, CR))
    cx, cw = 860, 644
    px, pw = cx + 34, cw - 68
    c = [rect(cx, 92, cw, 752, 36, "#16181D", "#FFFFFF", 2, so=0.18, name="Card")]
    c.append(text(px, 122, "MINIMAX-M4", 24, 700, CR, lh=40, ls=5, opacity=0.9))
    c.append(rect(cx + cw - 34 - 150, 122, 150, 40, 20, OR) + text(cx + cw - 34 - 75, 122, "1M context", 19, 800, "#14090A", lh=40, anchor="middle"))
    c.append(text(px, 184, "ACTIVE PARAMS PER TOKEN", 18, 700, CR, lh=26, ls=3, opacity=0.6))
    sy, sh_ = 222, 56
    c.append(rect(px, sy, pw, sh_, 10, GR))
    c.append(f'<path d="{"".join(f"M{px+i*24} {sy}V{sy+sh_}" for i in range(1, 24))}" stroke="#FFFFFF" stroke-opacity="0.07" fill="none"/>')
    sw_ = max(6, pw * 66 / 2740)
    c.append(rect(px, sy, sw_, sh_, 4, "url(#gO)"))
    c.append(text(px + pw, sy + sh_ + 6, "2.74T total", 20, 700, CR, lh=28, anchor="end", opacity=0.75))
    zy, zh = sy + sh_ + 40, 96
    c.append(path(f"M{px} {sy+sh_}L{px} {zy}M{px+sw_} {sy+sh_}L{px+190} {zy}", stroke=OR, sw=2, op=0.8, dash="5 6"))
    c.append(rect(px, zy, 190, zh, 18, "#241513", OR, 3))
    c.append(text(px + 95, zy + 8, "66B", 50, 800, OR, lh=56, anchor="middle", ls=-1))
    c.append(text(px + 95, zy + 60, "active = 2.4%", 20, 600, CR, lh=28, anchor="middle", opacity=0.85))
    c.append(text(px + 214, zy + 4, ["Mixture-of-experts:", "384 routed experts per layer,", "4 picked per text token."], 19, 500, CR, lh=28, opacity=0.78))
    py = 424
    c.append(text(px, py, "ASCEND 950DT SPEC vs NVIDIA GB300", 18, 700, CR, lh=26, ls=3, opacity=0.6))
    rows = [("HBM capacity + bandwidth", "0.5x", 0.5), ("FP4 peak compute", "0.13x", 0.13)]
    for i, (lab, v, f) in enumerate(rows):
        by = py + 40 + i * 70
        c.append(text(px, by, lab, 19, 600, CR, lh=28, opacity=0.9))
        c.append(rect(px, by + 32, pw, 20, 10, GR))
        c.append(rect(px, by + 32, pw * f, 20, 10, "url(#gO)"))
        c.append(text(px + pw, by, v, 22, 800, OR, lh=28, anchor="end"))
    c.append(text(px, py + 186, "Yet M4 hits 1,589 tokens/s per chip on Ascend,", 19, 700, CR, lh=26))
    c.append(text(px, py + 212, "matching smaller peer models on GB300 (MiniMax report).", 17, 500, CR, lh=24, opacity=0.7))
    ty, th = 672, 86
    tw = (pw - 28) / 3
    for i, (v, l1, l2) in enumerate([("$0.80", "per 1M input", "tokens"), ("$3.10", "per 1M output", "tokens"), ("$0.05", "per 1M cached", "reads")]):
        x = px + i * (tw + 14)
        c.append(rect(x, ty, tw, th, 18, "#1F2127", "#FFFFFF", 1.5, so=0.15))
        c.append(text(x + 16, ty + 6, v, 32, 800, CR, lh=42, ls=-1))
        c.append(text(x + 16, ty + 46, [l1, l2], 15, 500, CR, lh=19, opacity=0.65))
    c.append(rect(px, 770, pw, 42, 21, "none", OR, 2))
    c.append(circle(px + 30, 791, 7, OR))
    c.append(text(px + 50, 770, "Weights status: “released soon” (repo + API docs)", 18, 700, CR, lh=42))
    b.append('<g id="Card / Main">' + "".join(c) + '</g>')
    return svg("".join(b), defs)


# =====================================================================
# g61  TOKEDEX  (pastel mesh + sankey-style gateway)
# =====================================================================
def band(x1, y1, x2, y2, w, fill, op=0.55):
    my = (y1 + y2) / 2
    d = (f"M{x1-w/2:.1f} {y1}C{x1-w/2:.1f} {my},{x2-w/2:.1f} {my},{x2-w/2:.1f} {y2}"
         f"L{x2+w/2:.1f} {y2}C{x2+w/2:.1f} {my},{x1+w/2:.1f} {my},{x1+w/2:.1f} {y1}Z")
    return path(d, fill, fo=op)


def g61():
    BG = "#F7F1FF"
    PUR, PINK, MINT_, INKB = "#6A4DFF", "#FF6FA8", "#35D6A0", "#1A1530"
    defs = (rglow("a", "#FFC9B0", 0.9) + rglow("b", "#CDB8FF", 0.95) + rglow("c", "#B7F2DC", 0.9) + rglow("d", "#FFB8D8", 0.7)
            + grad("gp", PUR, PINK, 0, 0, 1, 0))
    b = [rect(0, 0, W, H, 0, BG, name="BG"),
         '<circle cx="180" cy="120" r="520" fill="url(#a)"/><circle cx="780" cy="880" r="480" fill="url(#c)"/>'
         '<circle cx="1480" cy="150" r="460" fill="url(#b)"/><circle cx="1500" cy="860" r="420" fill="url(#d)"/>']
    b.append(tag("DEV NEWS  ·  OPEN SOURCE", "#FFFFFF", INKB, PUR, INKB, 3))
    hd, y = headline(["One gateway", "for every model."], 96, [INKB, "url(#gp)"])
    b.append(hd)
    sh, y = subhead(y + 28, ["Artificial Analysis open-sourced Tokedex:", "a router that picks models by score and cost."], INKB, 30, 40, 0.85)
    b.append(sh)
    b.append(callout(y + 20, "MIT license, self-hosted, v0.1.1.", "Public code, but no outside pull requests.", "#FFFFFF", INKB, INKB, PUR, 640, 3))
    b.append(footer("Sources: Artificial Analysis, GitHub, Unite.AI", BG, INKB, 0.7))
    cx, cw = 860, 644
    px, pw = cx + 34, cw - 68
    c = [rect(cx, 92, cw, 752, 40, "#FFFFFF", INKB, 5, opacity=0.78, name="Card")]
    c.append(text(px, 122, "ROUTING FLOW", 24, 800, INKB, lh=40, ls=5))
    c.append(rect(cx + cw - 34 - 156, 122, 156, 40, 20, "#FFFFFF", INKB, 3) + text(cx + cw - 34 - 78, 122, "illustrative", 19, 700, INKB, lh=40, anchor="middle"))
    cl = ["Claude Code", "Codex", "Cursor"]
    cwid = (pw - 24) / 3
    cxs = [px + i * (cwid + 12) + cwid / 2 for i in range(3)]
    for i, n in enumerate(cl):
        c.append(rect(cxs[i] - cwid / 2, 190, cwid, 52, 26, "#FFFFFF", INKB, 3) + text(cxs[i], 190, n, 19, 800, INKB, lh=52, anchor="middle"))
    gy, gh = 330, 226
    for i in range(3):
        c.append(band(cxs[i], 244, px + 90 + i * ((pw - 180) / 2), gy, 40, [PUR, PINK, MINT_][i], 0.45))
    c.append(rect(px, gy, pw, gh, 30, INKB))
    c.append(text(px + 28, gy + 14, "TOKEDEX GATEWAY", 22, 800, "#FFFFFF", lh=32, ls=3))
    c.append(text(px + pw - 28, gy + 14, "self-hosted", 17, 600, "#B9A8FF", lh=32, anchor="end"))
    feats = [("Benchmark routing", PUR), ("Request traces", PINK), ("Team budgets", MINT_), ("Retries + fallbacks", "#FFD24A")]
    fw = (pw - 56 - 12) / 2
    for i, (f, col) in enumerate(feats):
        fx = px + 28 + (i % 2) * (fw + 12)
        fy = gy + 60 + (i // 2) * 56
        c.append(rect(fx, fy, fw, 44, 22, "#2A2347") + circle(fx + 24, fy + 22, 7, col) + text(fx + 42, fy, f, 17, 700, "#FFFFFF", lh=44))
    c.append(text(px + 28, gy + gh - 42, "Speaks: Chat Completions · Responses · Anthropic Messages", 15, 600, "#CFC4FF", lh=28))
    pv = ["OpenAI", "Anthropic", "Google", "xAI"]
    pwid = (pw - 36) / 4
    pxs = [px + i * (pwid + 12) + pwid / 2 for i in range(4)]
    widths = [38, 30, 26, 16]
    cols = [PUR, PINK, MINT_, "#FFD24A"]
    for i in range(4):
        bx = px + 60 + i * ((pw - 120) / 3)
        c.append(band(bx, gy + gh, pxs[i], 640, widths[i], cols[i], 0.5))
    for i, n in enumerate(pv):
        c.append(rect(pxs[i] - pwid / 2, 642, pwid, 48, 24, "#FFFFFF", INKB, 3) + text(pxs[i], 642, n, 18, 800, INKB, lh=48, anchor="middle"))
    ry = 712
    c.append(rect(px, ry, pw, 100, 24, "#EFE7FF", INKB, 3))
    c.append(text(px + 22, ry + 10, "DOCUMENTED EXAMPLE RULE", 15, 800, PUR, lh=24, ls=2))
    c.append(text(px + 22, ry + 36, "cheapest model with Intelligence Index ≥ 50", 20, 800, INKB, lh=30))
    c.append(text(px + 22, ry + 66, "SDKs: Python, TypeScript, Rust", 16, 600, INKB, lh=26, opacity=0.65))
    b.append('<g id="Card / Main">' + "".join(c) + '</g>')
    return svg("".join(b), defs)


# =====================================================================
# g62  CRUNCHBASE NOV 2026 (treemap)
# =====================================================================
def g62():
    BG, GOLD, MINT_, CR = "#0B1F17", "#F2C14E", "#7FE0B0", "#F1ECDD"
    defs = rglow("g1", "#1E6B4A", 0.6) + rglow("g2", GOLD, 0.18) + grad("gg", GOLD, "#FFEFA8", 0, 0, 1, 0)
    b = [rect(0, 0, W, H, 0, BG, name="BG"),
         '<circle cx="200" cy="100" r="560" fill="url(#g1)"/><circle cx="1500" cy="860" r="520" fill="url(#g2)"/>']
    b.append(tag("FUNDING DATA  ·  NOV 2026", "none", CR, GOLD, GOLD, 2))
    hd, y = headline(["11 deals =", "half of $50B."], 104, [CR, "url(#gg)"])
    b.append(hd)
    sh, y = subhead(y + 28, ["Global venture funding rose 18% year", "over year. Every $500M+ round was AI."], CR, 30, 40, 0.8)
    b.append(sh)
    b.append(callout(y + 20, "AI took $37B of the month: 75%.", "Anthropic's IPO: nearly 2x all VC.", "#12301F", GOLD, CR, GOLD, 640, 2))
    b.append(footer("Source: Crunchbase News (data as of Dec 2)", BG, CR))
    cx, cw = 860, 644
    px, pw = cx + 34, cw - 68
    c = [rect(cx, 92, cw, 752, 36, "#10281D", GOLD, 2, so=0.5, name="Card")]
    c.append(text(px, 122, "WHERE $50B WENT", 24, 700, CR, lh=40, ls=5))
    c.append(rect(cx + cw - 34 - 150, 122, 150, 40, 20, GOLD) + text(cx + cw - 34 - 75, 122, "by region", 19, 800, "#1A1403", lh=40, anchor="middle"))
    ty, th = 190, 246
    uw = 357
    c.append(rect(px, ty, uw - 4, th, 14, "#1F8A5B"))
    c.append(text(px + 22, ty + 18, "United States", 21, 700, "#EFFFF6", lh=30, opacity=0.9))
    c.append(text(px + 22, ty + 52, "$31B", 66, 800, "#FFFFFF", lh=76, ls=-2))
    c.append(text(px + 22, ty + 134, "62% of global funding", 19, 600, "#EFFFF6", lh=28, opacity=0.9))
    rx, rw = px + uw, pw - uw
    tot = 19.0
    hs = [th * 10.7 / tot, th * 6.0 / tot, th * 2.3 / tot]
    yy = ty
    items = [("Europe", "$10.7B", "#C99A2E", "#1A1403"), ("Asia", "$6B", "#2E7BB5", "#F3FAFF"), ("Other", "$2.3B", "#4B5A52", "#F1ECDD")]
    for (n, v, col, tc), h_ in zip(items, hs):
        gap = 4
        c.append(rect(rx, yy, rw, h_ - gap, 12, col))
        if h_ > 100:
            c.append(text(rx + 16, yy + 10, n, 17, 700, tc, lh=24, opacity=0.9))
            c.append(text(rx + 16, yy + 36, v, 36, 800, tc, lh=44, ls=-1))
        elif h_ > 60:
            c.append(text(rx + 16, yy + 6, n, 16, 700, tc, lh=22, opacity=0.9))
            c.append(text(rx + 16, yy + 28, v, 28, 800, tc, lh=36, ls=-1))
        else:
            c.append(text(rx + 14, yy, f"{n} {v}", 15, 700, tc, lh=h_ - gap))
        yy += h_
    c.append(text(px + pw, ty + th + 6, "Other = $50B minus the three regions (our calc)", 14, 500, CR, lh=22, anchor="end", opacity=0.55))
    ay = 490
    c.append(text(px, ay, "AI-RELATED SHARE OF THE MONTH", 16, 700, CR, lh=24, ls=2.5, opacity=0.6))
    c.append(rect(px, ay + 34, pw, 40, 20, "#1E3A2D"))
    c.append(rect(px, ay + 34, pw * 0.75, 40, 20, "url(#gg)"))
    c.append(text(px + 20, ay + 34, "AI  $37B", 19, 800, "#1A1403", lh=40))
    c.append(text(px + pw - 18, ay + 34, "other $13B", 16, 600, CR, lh=40, anchor="end", opacity=0.7))
    c.append(text(px + pw * 0.75 - 14, ay + 34, "75%", 19, 800, "#1A1403", lh=40, anchor="end"))
    by = 592
    c.append(text(px, by, "OTHER $1B+ ROUNDS ALONGSIDE OPENAI", 16, 700, CR, lh=24, ls=2.5, opacity=0.6))
    names = ["Isomorphic Labs", "Shield AI", "Sierra", "Zipline", "Mirendil"]
    row, xcur = 0, px
    for n in names:
        wchip = round(len(n) * 10.2 + 34)
        if xcur + wchip > px + pw:
            row += 1
            xcur = px
        c.append(rect(xcur, by + 32 + row * 50, wchip, 40, 20, "none", MINT_, 2) + text(xcur + wchip / 2, by + 32 + row * 50, n, 17, 700, MINT_, lh=40, anchor="middle"))
        xcur += wchip + 10
    sy = 750
    c.append(rect(px, sy, pw, 62, 22, GOLD))
    c.append(text(px + pw / 2, sy, "OpenAI $11B first tranche: over 1/5 of the month", 19, 800, "#1A1403", lh=62, anchor="middle"))
    b.append('<g id="Card / Main">' + "".join(c) + '</g>')
    return svg("".join(b), defs)


# =====================================================================
# g63  MOLMO 3 (thermal depth scene)
# =====================================================================
def g63():
    BG = "#120A22"
    HOT, PINK, CY, CR = "#FF8A3D", "#FF3D8B", "#27E0F0", "#F6EEFF"
    defs = (rglow("h1", "#7B3FE4", 0.5) + rglow("h2", HOT, 0.28) + grad("tg", HOT, PINK, 0, 0, 1, 0)
            + grad("fl", "#3A1E78", "#FF8A3D", 0, 0, 0, 1) + grad("wl", "#1C0F3D", "#4A2796", 0, 0, 0, 1)
            + '<clipPath id="sc"><rect x="894" y="190" width="576" height="262" rx="22"/></clipPath>')
    b = [rect(0, 0, W, H, 0, BG, name="BG"),
         '<circle cx="260" cy="80" r="560" fill="url(#h1)"/><circle cx="1500" cy="860" r="520" fill="url(#h2)"/>']
    b.append(tag("AI NEWS  ·  DEC 3", "none", CR, CY, CY, 2))
    hd, y = headline(["Molmo 3 sees", "in 3D."], 104, [CR, "url(#tg)"])
    b.append(hd)
    sh, y = subhead(y + 28, ["Ai2's open 4B and 8B models estimate", "depth, surface normals and 3D boxes."], CR, 30, 40, 0.8)
    b.append(sh)
    b.append(callout(y + 20, "Beats Gemini 4 Argon on depth.", "Still trails on pointing + segmentation.", "#1E1238", CY, CR, CY, 640, 2))
    b.append(footer("Sources: Ai2 blog, Unite.AI (Ai2 tech report)", BG, CR))
    cx, cw = 860, 644
    px, pw = cx + 34, cw - 68
    c = [rect(cx, 92, cw, 752, 36, "#1A0F2E", "#FFFFFF", 2, so=0.18, name="Card")]
    c.append(text(px, 122, "MOLMO3 · 4B + 8B", 24, 700, CR, lh=40, ls=5))
    c.append(rect(cx + cw - 34 - 160, 122, 160, 40, 20, "none", CY, 2) + text(cx + cw - 34 - 80, 122, "Apache 2.0", 19, 700, CY, lh=40, anchor="middle"))
    sx, sy, sw_, sh_ = px, 190, pw, 262
    sc = ['<g clip-path="url(#sc)">']
    sc.append(rect(sx, sy, sw_, sh_, 0, "url(#wl)"))
    hor = sy + 112
    sc.append(f'<path d="M{sx} {hor}H{sx+sw_}V{sy+sh_}H{sx}Z" fill="url(#fl)"/>')
    vx = sx + sw_ / 2
    for i in range(-6, 7):
        sc.append(line(vx + i * 14, hor, vx + i * 130, sy + sh_, "#FFFFFF", 1, op=0.14))
    for k in range(1, 5):
        yy = hor + (sy + sh_ - hor) * (k / 4) ** 1.6
        sc.append(line(sx, yy, sx + sw_, yy, "#FFFFFF", 1, op=0.12))
    bx, by_, s = sx + 60, hor + 40, 110
    top = f"M{bx} {by_}L{bx+s*0.55} {by_-30}L{bx+s*1.45} {by_-30}L{bx+s*0.9} {by_}Z"
    front = f"M{bx} {by_}L{bx+s*0.9} {by_}L{bx+s*0.9} {by_+s}L{bx} {by_+s}Z"
    side = f"M{bx+s*0.9} {by_}L{bx+s*1.45} {by_-30}L{bx+s*1.45} {by_+s-30}L{bx+s*0.9} {by_+s}Z"
    sc.append(path(top, "#FFB36B") + path(front, "#FF7A3D") + path(side, "#D9482F"))
    fx, fy, fs = sx + 300, hor - 18, 62
    sc.append(path(f"M{fx} {fy}L{fx+fs*0.5} {fy-16}L{fx+fs*1.3} {fy-16}L{fx+fs*0.8} {fy}Z", "#8F6BFF"))
    sc.append(path(f"M{fx} {fy}L{fx+fs*0.8} {fy}L{fx+fs*0.8} {fy+fs}L{fx} {fy+fs}Z", "#6A45E0"))
    sc.append(path(f"M{fx+fs*0.8} {fy}L{fx+fs*1.3} {fy-16}L{fx+fs*1.3} {fy+fs-16}L{fx+fs*0.8} {fy+fs}Z", "#4B2CB0"))
    kx, ky = sx + 430, hor + 62
    sc.append(f'<ellipse cx="{kx}" cy="{ky+66}" rx="50" ry="14" fill="#C23B6B"/>')
    sc.append(rect(kx - 50, ky, 100, 66, 0, "#E8517F"))
    sc.append(f'<ellipse cx="{kx}" cy="{ky}" rx="50" ry="14" fill="#FF8DB0"/>')
    sc.append(path(f"M{kx+50} {ky+14}C{kx+86} {ky+14},{kx+86} {ky+48},{kx+50} {ky+48}", stroke="#FF8DB0", sw=8))
    bb = [(bx - 10, by_ - 40), (bx + s * 1.55, by_ - 40), (bx + s * 1.55, by_ + s + 8), (bx - 10, by_ + s + 8)]
    sc.append(path("M" + "L".join(f"{x:.1f} {y_:.1f}" for x, y_ in bb) + "Z", stroke=CY, sw=2.5, dash="7 6"))
    sc.append(text(bx - 6, by_ - 74, "3D box", 15, 800, CY, lh=22))
    for (px_, py_, lab) in [(bx + 44, by_ + 54, "near"), (fx + 28, fy + 34, "far")]:
        sc.append(circle(round(px_, 1), round(py_, 1), 9, "#FFFFFF", CY, 3))
        sc.append(rect(px_ + 14, py_ - 14, 56, 26, 13, "#0E0820", opacity=0.8) + text(round(px_ + 42, 1), py_ - 14, lab, 14, 700, CY, lh=26, anchor="middle"))
    sc.append(path(f"M{kx} {ky} L{kx} {ky-44}", stroke="#FFFFFF", sw=3))
    sc.append(path(f"M{kx-7} {ky-34}L{kx} {ky-44}L{kx+7} {ky-34}", stroke="#FFFFFF", sw=3))
    sc.append(text(kx + 12, ky - 62, "normal", 14, 700, "#FFFFFF", lh=20))
    sc.append('</g>')
    c.append("".join(sc))
    c.append(rect(sx, sy, sw_, sh_, 22, "none", "#FFFFFF", 2, so=0.2))
    c.append(rect(sx + sw_ - 226, sy + 12, 214, 28, 14, "#0E0820", opacity=0.75) + text(sx + sw_ - 119, sy + 12, "illustrative depth view", 14, 700, CR, lh=28, anchor="middle"))
    gy = 472
    groups = [("Depth-Eval (higher = better)", [("Molmo 3 8B", 83.0, HOT, True), ("Gemini 4 Argon", 62.0, "#6E5C99", False)]),
              ("Pointing F1 (PixMoPoints-Eval2)", [("Gemini 4 Argon", 89.0, "#6E5C99", False), ("Molmo 3", 86.8, HOT, True)]),
              ("Segmentation mIoU (SACo/Gold)", [("SAM 3", 92.2, "#6E5C99", False), ("Molmo 3", 84.0, HOT, True)])]
    lw = 128
    maxw = pw - lw - 70
    for gt, rows_ in groups:
        c.append(text(px, gy, gt, 16, 700, CR, lh=24, opacity=0.65))
        for j, (lab, v, col, hi) in enumerate(rows_):
            ry = gy + 28 + j * 32
            c.append(text(px, ry, lab, 15, 600, CR, lh=26, opacity=0.9))
            c.append(rect(px + lw, ry + 3, maxw * v / 100, 20, 10, col))
            c.append(text(round(px + lw + maxw * v / 100 + 8, 1), ry, f"{v:.1f}", 15, 800, HOT if hi else CR, lh=26))
        gy += 28 + 64 + 10
    c.append(rect(px, 770, pw, 44, 22, "none", CY, 2))
    c.append(text(px + pw / 2, 770, "4B model: 64.5 vs 55.1 (Qwen3.8-27B) on 7 spatial tests", 16, 700, CY, lh=44, anchor="middle"))
    b.append('<g id="Card / Main">' + "".join(c) + '</g>')
    return svg("".join(b), defs)


GRAPHICS = {
    "60-minimax-m4": g60,
    "61-tokedex-router": g61,
    "62-crunchbase-nov-funding": g62,
    "63-molmo3-3d-vision": g63,
}

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "out12"
    os.makedirs(out, exist_ok=True)
    for name, fn in GRAPHICS.items():
        with open(os.path.join(out, name + ".svg"), "w") as f:
            f.write(fn())
        print("wrote", name)
