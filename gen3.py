#!/usr/bin/env python3
"""Digivated graphics, batch 6 (Dec 2, evening). Self-contained (no gen.py import).
Themes: neon glass sequence diagram, editorial cream matrix, monochrome calendar, gradient-mesh product callout.
Run: python3 gen3.py out"""
import html, os, sys, math

W, H = 1600, 900
INK = "#15121F"; LAV = "#D9CCFF"; VIOLET = "#6A4DFF"; WHITE = "#FFFFFF"; CORAL = "#FF7A66"
YELLOW = "#FFD24A"; MINT = "#5FE3B2"; CYAN = "#27E0F0"; PINK = "#FF6FB5"; ORANGE = "#FF9A3D"; NAVY = "#0B1020"
FONT = "Inter, 'Helvetica Neue', Arial, sans-serif"
SWOOSH = ("M-30.0,214.5L-17.1,217.6L-4.5,218.9L7.8,218.9L19.7,217.8L31.3,215.5L42.6,212.1L53.4,207.6L63.8,202.1"
          "L73.8,195.6L83.2,188.2L92.2,180.1L100.8,171.2L108.9,161.6L116.7,151.4L124.0,140.7L131.0,129.6L137.8,117.9"
          "L144.2,105.9L150.5,93.5L156.6,80.9L185.1,94.2L171.0,1.5L90.9,50.2L119.4,63.5L118.0,66.6L113.7,75.8L108.0,87.7"
          "L102.3,99.2L96.7,110.2L91.0,120.8L85.3,130.9L79.5,140.5L73.6,149.5L67.5,158.0L61.2,165.9L54.7,173.3L47.8,180.1"
          "L40.5,186.4L32.8,192.1L24.4,197.2L15.2,201.8L5.3,205.7L-5.4,208.8L-17.2,211.3L-30.0,213.5Z")
DMARK = "M0,0 H84 A100,100 0 0 1 84,200 H0 Z M46,46 V154 H84 A54,54 0 0 0 84,46 Z"
esc = lambda s: html.escape(s, quote=False)


def text(x, top, lines, size, weight=700, fill=INK, lh=None, opacity=1, ls=0, anchor="start", name=None):
    if isinstance(lines, str):
        lines = [lines]
    lh = lh or round(size * 1.2)
    out = []
    for i, ln in enumerate(lines):
        base = top + i * lh + lh / 2 + size * 0.36
        out.append(f'<text x="{x}" y="{base:.1f}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
                   f'fill-opacity="{opacity}" letter-spacing="{ls}" text-anchor="{anchor}">{esc(ln)}</text>')
    g = "".join(out)
    return f'<g id="{name}">{g}</g>' if name else g


def rect(x, y, w, h, rx=0, fill="none", stroke=None, sw=0, opacity=1, name=None):
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    if stroke:
        x, y, w, h, rx = x + sw / 2, y + sw / 2, w - sw, h - sw, max(rx - sw / 2, 0)
    idp = f' id="{name}"' if name else ""
    return f'<rect{idp} x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" fill-opacity="{opacity}"{st}/>'


def circle(cx, cy, r, fill, stroke=None, sw=0, opacity=1):
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" fill-opacity="{opacity}"{st}/>'


def logo(x, y, h, bg, fg):
    s = h / 221
    return (f'<g id="Logo" transform="translate({x} {y}) scale({s:.4f}) translate(31 1)"><path d="{DMARK}" fill="{fg}" fill-rule="evenodd"/>'
            f'<path d="{SWOOSH}" fill="{bg}" stroke="{bg}" stroke-width="22" stroke-linejoin="round"/><path d="{SWOOSH}" fill="{fg}"/></g>')


def lin(i, c1, c2, x1=0, y1=0, x2=1, y2=1):
    return (f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{c1}"/>'
            f'<stop offset="1" stop-color="{c2}"/></linearGradient>')


def rad(i, c, op=0.5):
    return (f'<radialGradient id="{i}"><stop offset="0" stop-color="{c}" stop-opacity="{op}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>')


def panel(x, y, w, h, rx=28, op=0.07, stroke="url(#gA)", sw=2, fill=WHITE):
    return (f'<rect x="{x+sw/2}" y="{y+sw/2}" width="{w-sw}" height="{h-sw}" rx="{rx}" fill="{fill}" fill-opacity="{op}" stroke="{stroke}" stroke-width="{sw}"/>')


def chev(x, y, col, s=12, sw=4):
    return f'<path d="M{x} {y-s}L{x+s} {y}L{x} {y+s}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'


def vflow(x, y1, y2, col, sw=4):
    return (f'<path d="M{x} {y1}V{y2-10}" stroke="{col}" stroke-width="{sw}" stroke-dasharray="3 11" stroke-linecap="round" fill="none"/>'
            f'<path d="M{x-11} {y2-13}L{x} {y2-2}L{x+11} {y2-13}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>')


def chip(x, y, label, col, size=20, fg=WHITE, h=46, light=False, fill=None):
    w = round(len(label) * size * 0.62 + 62)
    if light:
        b = rect(x, y, w, h, h / 2, fill or WHITE, INK, 3) + circle(x + 26, y + h / 2, 6, col)
    else:
        b = panel(x, y, w, h, h / 2, 0.09, col, 2) + circle(x + 26, y + h / 2, 6, col)
    return f'<g id="Chip">{b}{text(x+44, y, label, size, 700, INK if light else fg, lh=h)}</g>', w


def head(lines, size, top=172, fg=WHITE, lh=None, x=96, ls=-3):
    lh = lh or round(size * 0.93)
    o = [text(x, top + i * lh, ln, size, 800, "url(#gT)" if g else fg, lh=lh, ls=ls, name=f"Headline {i+1}") for i, (ln, g) in enumerate(lines)]
    return "".join(o), top + lh * len(lines)


def sub(lines, top, size=30, fg=WHITE, op=0.78, x=96, lh=None):
    lh = lh or round(size * 1.35)
    return text(x, top, lines, size, 500, fg, lh=lh, opacity=op, name="Subhead"), top + lh * len(lines)


def frame(bg, glows, tag, tag_col, src, body, acc=(VIOLET, CYAN), light=False, grid=True, extra_defs="", tagfill=None):
    fg = INK if light else WHITE
    d = ["<defs>", lin("gA", *acc), lin("gT", acc[0], acc[1], 0, 0, 1, 0), extra_defs]
    for i, (cx, cy, r, c, op) in enumerate(glows):
        d.append(rad(f"gl{i}", c, op))
    d.append("</defs>")
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">', "".join(d), '<g id="Graphic">',
         f'<rect id="BG" width="{W}" height="{H}" fill="{bg}"/>', '<g id="BG / Decor">']
    for i, (cx, cy, r, c, op) in enumerate(glows):
        s.append(f'<circle id="glow {i+1}" cx="{cx}" cy="{cy}" r="{r}" fill="url(#gl{i})"/>')
    if grid:
        gp = "".join(f"M{x} 0V{H}" for x in range(0, W + 1, 80)) + "".join(f"M0 {y}H{W}" for y in range(0, H + 1, 80))
        s.append(f'<path id="grid" d="{gp}" stroke="{fg}" stroke-opacity="{0.05 if not light else 0.07}" stroke-width="1"/>')
    s.append("</g>")
    c, cw = chip(96, 92, tag, tag_col, 22, fg, 52, light=light, fill=tagfill)
    s.append(c)
    s.append(body)
    s.append('<g id="Footer / Brand stack">' + logo(96, 748, 44, bg, fg) + text(96, 800, src, 19, 500, fg, lh=24, opacity=0.7, name="Source") +
             text(96, 826, "@digivatedx", 21, 700, fg, lh=26, name="Handle") + "</g>")
    s.append("</g></svg>")
    return "\n".join(s)


# =====================================================================
# 27) DOCKER SANDBOXES: neon glass sequence diagram
# =====================================================================
def g27():
    b = []
    hd, y = head([("Approve once.", False), ("Keys leak later.", True)], 92, 172, lh=88)
    b.append(hd)
    sb, y = sub(["A flaw in Docker Sandboxes let a", "changed agent kit reuse an old", "approval to send API keys out."], y + 14, 29)
    b.append(sb)
    stats = [("8.2", "CVSS, high", CYAN), ("v0.55.0", "fixed Nov 30", MINT), ("13", "services share it", PINK)]
    x0 = 96
    for v, l, col in stats:
        w = 198
        b.append(f'<g id="Stat {l}">' + panel(x0, y + 30, w, 108, 24, 0.08, col, 2.5) + text(x0 + 18, y + 38, v, 36, 800, col, lh=46, ls=-1) +
                 text(x0 + 18, y + 88, l, 17, 500, WHITE, lh=24, opacity=0.75) + "</g>")
        x0 += w + 12
    # right: sequence diagram
    cx, cw = 760, 744
    b.append('<g id="Card / Sequence">' + panel(cx, 92, cw, 752, 40, 0.05, "url(#gA)", 3))
    b.append(text(cx + 34, 116, "HOW THE ATTACK WORKS", 22, 700, WHITE, lh=40, ls=5, opacity=0.9))
    lanes = [("Developer", CYAN), ("Agent kit", YELLOW), ("Attacker server", PINK)]
    lx = [cx + 120, cx + 372, cx + 626]
    for (lab, col), x in zip(lanes, lx):
        b.append(panel(x - 96, 176, 192, 52, 26, 0.12, col, 2.5) + text(x, 176, lab, 19, 700, WHITE, lh=52, anchor="middle"))
        b.append(f'<path d="M{x} 232V610" stroke="{col}" stroke-opacity="0.45" stroke-width="3" stroke-dasharray="2 10" stroke-linecap="round"/>')
    steps = [(262, 0, 1, "1  Approves kit for api.anthropic.com", CYAN, "one-time consent"),
             (352, 1, 2, "2  Kit update swaps the destination", YELLOW, "approval is tied to service name"),
             (442, 0, 1, "3  Runs the updated kit, no new prompt", CYAN, "domain limits not enforced"),
             (532, 1, 2, "4  Proxy injects the real key", PINK, "key arrives in cleartext")]
    for yy, a, c_, lab, col, note in steps:
        xa, xb = lx[a], lx[c_]
        b.append(f'<path d="M{xa} {yy+34}H{xb-14}" stroke="{col}" stroke-width="4" stroke-linecap="round"/>' + chev(xb - 14, yy + 34, col, 11, 4))
        b.append(circle(xa, yy + 34, 7, col))
        b.append(text(xa + 24 if a == 0 else xa + 24, yy - 8, lab, 17.5, 700, WHITE, lh=28))
        b.append(text(xa + 24, yy + 46, note, 15, 500, col, lh=22, opacity=0.9))
    b.append(panel(cx + 34, 648, cw - 68, 164, 26, 0.08, MINT, 2.5))
    b.append(text(cx + 62, 662, "WHAT TO DO", 16, 800, MINT, lh=24, ls=4))
    todo = ["Upgrade Docker Sandboxes to 0.55.0", "Review existing third-party approvals", "Pin kits to fixed commits; rotate keys if unsure"]
    for i, t in enumerate(todo):
        yy = 694 + i * 38
        b.append(f'<path d="M{cx+64} {yy+16}L{cx+72} {yy+24}L{cx+86} {yy+8}" fill="none" stroke="{MINT}" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>')
        b.append(text(cx + 106, yy, t, 19, 600, WHITE, lh=32))
    b.append("</g>")
    return frame("#080714", [(240, 160, 620, VIOLET, 0.45), (1450, 800, 560, PINK, 0.22)],
                 "SECURITY  ·  DEC 2", PINK, "Sources: CSO Online, SC Media (Dec 2)", "".join(b), acc=(VIOLET, PINK))


# =====================================================================
# 28) OPENAI DOTS: editorial cream, availability matrix + price step
# =====================================================================
def g28():
    CREAM = "#F7F1E6"
    b = []
    hd, y = head([("Dots reach", False), ("ChatGPT Plus.", False)], 100, 172, INK, lh=96)
    b.append(hd)
    sb, y = sub(["OpenAI's always-on assistants are now on", "Plus worldwide, plus Europe, UK and Switzerland."], y + 14, 28, INK, 0.85)
    b.append(sb)
    # price step viz (left bottom)
    py = y + 24
    b.append('<g id="Chart / Entry price">' + rect(96, py, 600, 190, 28, WHITE, INK, 4))
    b.append(text(124, py + 16, "ENTRY PRICE FOR DOTS, PER MONTH", 16, 800, INK, lh=24, ls=2.5, opacity=0.7))
    bw = 540
    b.append(rect(124, py + 56, bw, 46, 12, "#E6DFD0") + rect(124, py + 56, bw, 46, 12, "none", INK, 3))
    b.append(text(140, py + 56, "Before: Pro, from $100", 20, 700, INK, lh=46) + text(124 + bw - 16, py + 56, "$100", 22, 800, INK, lh=46, anchor="end"))
    b.append(rect(124, py + 116, bw * 0.2, 46, 12, CORAL, INK, 3))
    b.append(text(124 + bw * 0.2 + 16, py + 116, "Now: Plus  $20", 20, 800, INK, lh=46))
    b.append(rect(124 + bw - 118, py + 120, 118, 38, 19, YELLOW, INK, 3) + text(124 + bw - 59, py + 120, "-80%", 20, 800, INK, lh=38, anchor="middle"))
    b.append("</g>")
    # right card: availability matrix
    cx, cw = 800, 704
    b.append('<g id="Card / Availability">' + rect(cx, 92, cw, 752, 44, INK))
    b.append(text(cx + 36, 124, "WHO GETS DOTS", 24, 800, WHITE, lh=40, ls=5))
    b.append(rect(cx + cw - 36 - 138, 124, 138, 40, 20, YELLOW) + text(cx + cw - 36 - 69, 124, "Dec 2, 2026", 19, 700, INK, lh=40, anchor="middle"))
    rows = [("ChatGPT Plus", "NEW", "worldwide", True), ("ChatGPT Pro", "", "available", False), ("Business Standard", "", "available", False),
            ("Business Premium", "", "available", False), ("Enterprise", "", "on by default", False)]
    ry = 200
    for i, (nm, tagt, st, hot) in enumerate(rows):
        h_ = 92
        yy = ry + i * (h_ + 12)
        b.append(rect(cx + 36, yy, cw - 72, h_, 22, CORAL if hot else WHITE, None, 0, 1 if hot else 0.08))
        col = INK if hot else WHITE
        b.append(f'<path d="M{cx+68} {yy+h_/2}l9 10l18 -20" fill="none" stroke="{col if hot else MINT}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>')
        b.append(text(cx + 118, yy, nm, 27, 800, col, lh=h_))
        b.append(text(cx + cw - 72, yy, st, 21, 600, col, lh=h_, anchor="end", opacity=0.85))
        if tagt:
            b.append(rect(cx + 118 + 260, yy + 26, 70, 40, 20, INK) + text(cx + 118 + 295, yy + 26, tagt, 17, 800, YELLOW, lh=40, anchor="middle"))
    # regions
    yy = ry + 5 * 104 + 8
    b.append(text(cx + 36, yy, "NEW REGIONS", 15, 800, WHITE, lh=24, ls=4, opacity=0.6))
    xx = cx + 36
    for lab in ["EEA", "UK", "Switzerland"]:
        w = round(len(lab) * 13 + 46)
        b.append(rect(xx, yy + 34, w, 44, 22, "none", MINT, 3) + text(xx + w / 2, yy + 34, lab, 20, 700, MINT, lh=44, anchor="middle"))
        xx += w + 12
    b.append(text(cx + cw - 36, yy + 34, "Plus price per The Tech Buzz", 14, 500, WHITE, lh=44, anchor="end", opacity=0.5))
    b.append("</g>")
    return frame(CREAM, [(120, 100, 520, "#FFD9C9", 0.9), (1500, 860, 460, "#E1D6FF", 0.9)],
                 "AI NEWS  ·  DEC 2", CORAL, "Sources: OpenAI, The Tech Buzz (Dec 2)", "".join(b), light=True, grid=False, acc=(CORAL, VIOLET))


# =====================================================================
# 29) NODE.JS SECURITY NOTICE: monochrome + one accent, calendar
# =====================================================================
def g29():
    G = "#7EDC5A"
    b = []
    hd, y = head([("Patch day:", False), ("Dec 9.", True)], 120, 172, lh=114)
    b.append(hd)
    sb, y = sub(["Node.js pre-announced security releases", "for 26.x, 24.x and 22.x. Top severity: High.", "CVEs and details are not public yet."], y + 14, 27)
    b.append(sb)
    chips_y = y + 16
    c, w = chip(96, chips_y, "Notice published Dec 2", G, 19, WHITE, 44)
    b.append(c)
    # right: calendar
    cx, cw = 800, 704
    b.append('<g id="Card / Calendar">' + panel(cx, 92, cw, 560, 36, 0.05, "url(#gA)", 3))
    b.append(text(cx + 34, 116, "DECEMBER 2026", 26, 800, WHITE, lh=40, ls=5))
    days = ["S", "M", "T", "W", "T", "F", "S"]
    gx0, gy0, cwid, rh = cx + 34, 190, (cw - 68) / 7, 72
    for i, d in enumerate(days):
        b.append(text(gx0 + i * cwid + cwid / 2, gy0 - 36, d, 17, 700, WHITE, lh=28, anchor="middle", opacity=0.5))
    for d in range(1, 32):
        idx = (d - 1) + 2  # Dec 1, 2026 is a Tuesday
        r, c_ = idx // 7, idx % 7
        x = gx0 + c_ * cwid + cwid / 2
        yy = gy0 + r * rh
        if d == 9:
            b.append(rect(x - 34, yy + 4, 68, 54, 16, G) + text(x, yy + 4, "9", 28, 800, INK, lh=54, anchor="middle"))
        elif d == 2:
            b.append(rect(x - 34, yy + 4, 68, 54, 16, "none", G, 3) + text(x, yy + 4, "2", 26, 800, G, lh=54, anchor="middle"))
        else:
            b.append(text(x, yy + 4, str(d), 24, 500, WHITE, lh=54, anchor="middle", opacity=0.6))
    b.append(f'<path d="M{gx0 + 3*cwid + cwid/2 - 38} {gy0 + 66 + 58}" stroke="none"/>')
    ky = 190 + 6 * 72 - 14
    b.append(rect(gx0, ky, 12, 12, 6, "none", G, 3) + text(gx0 + 24, ky - 12 - 1, "Advance notice", 16, 600, WHITE, lh=36, opacity=0.8))
    b.append(rect(gx0 + 180, ky, 12, 12, 6, G) + text(gx0 + 204, ky - 12, "Security releases", 16, 600, WHITE, lh=36, opacity=0.8))
    b.append("</g>")
    # bottom: lines table
    ty = 676
    b.append('<g id="Card / Release lines">')
    lines = [("26.x", "Active LTS", "EOL Apr 2029"), ("24.x", "Maintenance LTS", "EOL Apr 2028"), ("22.x", "Maintenance LTS", "EOL Apr 2027")]
    tw_ = (cw - 24) / 3
    for i, (v, st, eol) in enumerate(lines):
        x0 = cx + i * (tw_ + 12)
        b.append(panel(x0, ty, tw_, 168, 26, 0.07, G, 2.5) + text(x0 + 20, ty + 12, v, 44, 800, G, lh=54, ls=-1) +
                 text(x0 + 20, ty + 72, st, 19, 700, WHITE, lh=26) + text(x0 + 20, ty + 100, eol, 16, 500, WHITE, lh=24, opacity=0.65) +
                 rect(x0 + 20, ty + 134, 76, 24, 12, G) + text(x0 + 58, ty + 134, "HIGH", 14, 800, INK, lh=24, anchor="middle", ls=1.5))
    b.append("</g>")
    return frame("#0B0D0B", [(250, 140, 600, G, 0.20), (1500, 820, 520, G, 0.10)],
                 "SECURITY  ·  DEC 2", G, "Sources: nodejs.org security notice, Cyber Security News (Dec 2)", "".join(b), acc=(G, "#CFF5C2"), grid=True)


# =====================================================================
# 30) META MUSE CHARM: gradient mesh + device callouts
# =====================================================================
def g30():
    b = []
    hd, y = head([("Meta's $299", False), ("AI pendant.", True)], 100, 172, lh=96)
    b.append(hd)
    sb, y = sub(["Muse Charm is on sale: a pocket device", "built for Meta's Muse AI agent."], y + 14, 28)
    b.append(sb)
    # price block
    b.append('<g id="Stat / Price">' + panel(96, y + 20, 600, 150, 30, 0.10, "url(#gA)", 2.5))
    b.append(text(124, y + 34, "$299", 80, 800, "url(#gT)", lh=96, ls=-3))
    b.append(text(352, y + 52, ["includes 12 months of", "Verizon 5G service (US)"], 24, 600, WHITE, lh=34))
    b.append("</g>")
    # device
    dx, dy = 1150, 470
    b.append('<g id="Illustration / Muse Charm">')
    b.append(f'<circle cx="{dx}" cy="{dy}" r="300" fill="url(#gl2)"/>')
    b.append(f'<rect x="{dx-12}" y="{dy-300}" width="24" height="90" rx="12" fill="none" stroke="{WHITE}" stroke-opacity="0.6" stroke-width="7"/>')
    b.append(f'<rect x="{dx-140}" y="{dy-215}" width="280" height="430" rx="84" fill="url(#gBody)" stroke="{WHITE}" stroke-opacity="0.5" stroke-width="3"/>')
    b.append(f'<rect x="{dx-108}" y="{dy-180}" width="216" height="270" rx="56" fill="#0B0A14"/>')
    b.append(f'<rect x="{dx-108}" y="{dy-180}" width="216" height="270" rx="56" fill="none" stroke="{CYAN}" stroke-opacity="0.5" stroke-width="2"/>')
    # avatar face
    b.append(f'<circle cx="{dx}" cy="{dy-45}" r="62" fill="url(#gT)"/>')
    b.append(f'<circle cx="{dx-22}" cy="{dy-58}" r="9" fill="{INK}"/><circle cx="{dx+22}" cy="{dy-58}" r="9" fill="{INK}"/>')
    b.append(f'<path d="M{dx-26} {dy-22}Q{dx} {dy+2} {dx+26} {dy-22}" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>')
    b.append(circle(dx, dy - 150, 7, "#2A2840", WHITE, 2))  # front cam
    # fingerprint + speaker dots
    b.append(f'<circle cx="{dx}" cy="{dy+150}" r="30" fill="none" stroke="{WHITE}" stroke-opacity="0.75" stroke-width="4"/><circle cx="{dx}" cy="{dy+150}" r="16" fill="none" stroke="{WHITE}" stroke-opacity="0.75" stroke-width="4"/>')
    for i in range(5):
        b.append(circle(dx - 96 + i * 12, dy + 118, 3, WHITE, opacity=0.5))
    b.append("</g>")
    # callouts
    calls = [((dx, dy - 150), (880, 196), "5MP front cam", PINK, "L"), ((dx + 108, dy - 90), (1504, 240), "2-inch OLED screen", CYAN, "R"),
             ((dx + 130, dy + 60), (1504, 520), "9MP rear camera", CYAN, "R"), ((dx, dy + 180), (1504, 700), "Fingerprint sensor", CYAN, "R"),
             ((dx - 140, dy + 20), (760, 540), "Up to 24 h battery", PINK, "L")]
    b.append('<g id="Callouts">')
    for (px, py), (ax, ay), lab, col, side in calls:
        w = round(len(lab) * 10.5 + 44)
        bx = ax if side == "L" else ax - w
        ex = bx + w if side == "L" else bx
        b.append(f'<path d="M{px} {py}L{ex} {ay+22}" stroke="{col}" stroke-width="2.5" stroke-dasharray="3 7" stroke-linecap="round"/>' + circle(px, py, 6, col))
        b.append(panel(bx, ay, w, 44, 22, 0.14, col, 2) + text(bx + w / 2, ay, lab, 17, 700, WHITE, lh=44, anchor="middle"))
    b.append("</g>")
    c, w = chip(96, 656, "USB-C", CYAN, 18, WHITE, 42)
    b.append(c)
    c2, w2 = chip(96 + w + 12, 656, "18+ only", PINK, 18, WHITE, 42)
    b.append(c2)
    c3, w3 = chip(96 + w + w2 + 24, 656, "Wi-Fi + Bluetooth", MINT, 18, WHITE, 42)
    b.append(c3)
    extra = '<linearGradient id="gBody" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3B2D8F"/><stop offset="1" stop-color="#101840"/></linearGradient>'
    return frame("#0A0818", [(180, 120, 640, "#7B3BFF", 0.55), (1450, 760, 640, "#FF4FA0", 0.30), (1150, 470, 340, CYAN, 0.30), (780, 880, 460, "#2B5CFF", 0.30)],
                 "HARDWARE  ·  DEC 2", PINK, "Sources: CNBC via Quartz, Mashable, technology.org (Dec 2)", "".join(b), acc=(PINK, CYAN), extra_defs=extra)


GRAPHICS = {
    "27-docker-sandbox-key-leak": g27,
    "28-openai-dots-plus": g28,
    "29-nodejs-dec9-patch-day": g29,
    "30-meta-muse-charm": g30,
}

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "out"
    os.makedirs(out, exist_ok=True)
    for name, fn in GRAPHICS.items():
        with open(os.path.join(out, name + ".svg"), "w") as f:
            f.write(fn())
        print("wrote", name)
