#!/usr/bin/env python3
"""Digivated graphics gen16 (Dec 4 15:18 UTC batch 18, SELF-CONTAINED). g82-g85."""
import html, os, sys, math, calendar, datetime
W, H = 1600, 900
SANS = "Inter, 'Helvetica Neue', Arial, sans-serif"
MONO = "'JetBrains Mono', 'DejaVu Sans Mono', Menlo, monospace"
DMARK = "M0,0 H84 A100,100 0 0 1 84,200 H0 Z M46,46 V154 H84 A54,54 0 0 0 84,46 Z"
SWOOSH = ("M-30.0,214.5L-17.1,217.6L-4.5,218.9L7.8,218.9L19.7,217.8L31.3,215.5L42.6,212.1L53.4,207.6L63.8,202.1"
          "L73.8,195.6L83.2,188.2L92.2,180.1L100.8,171.2L108.9,161.6L116.7,151.4L124.0,140.7L131.0,129.6L137.8,117.9"
          "L144.2,105.9L150.5,93.5L156.6,80.9L185.1,94.2L171.0,1.5L90.9,50.2L119.4,63.5L118.0,66.6L113.7,75.8L108.0,87.7"
          "L102.3,99.2L96.7,110.2L91.0,120.8L85.3,130.9L79.5,140.5L73.6,149.5L67.5,158.0L61.2,165.9L54.7,173.3L47.8,180.1"
          "L40.5,186.4L32.8,192.1L24.4,197.2L15.2,201.8L5.3,205.7L-5.4,208.8L-17.2,211.3L-30.0,213.5Z")

def esc(s): return html.escape(s, quote=False)

def text(x, top, lines, size, weight=700, fill="#000", lh=None, opacity=1, ls=0, anchor="start", name=None, font=None, style=None):
    if isinstance(lines, str): lines = [lines]
    lh = lh or round(size * 1.2); ff = font or SANS
    st = f' font-style="{style}"' if style else ""
    out = []
    for i, ln in enumerate(lines):
        base = top + i * lh + lh / 2 + size * 0.36
        out.append(f'<text x="{x}" y="{base:.1f}" font-family="{ff}" font-size="{size}" font-weight="{weight}"{st} fill="{fill}" fill-opacity="{opacity}" letter-spacing="{ls}" text-anchor="{anchor}">{esc(ln)}</text>')
    g = "".join(out)
    return f'<g id="{name}">{g}</g>' if name else g

def rect(x, y, w, h, rx=0, fill="none", stroke=None, sw=0, opacity=1, name=None, extra=""):
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    idp = f' id="{name}"' if name else ""
    if stroke: x, y, w, h, rx = x + sw/2, y + sw/2, w - sw, h - sw, max(rx - sw/2, 0)
    return f'<rect{idp} x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" fill-opacity="{opacity}"{st} {extra}/>'

def circle(cx, cy, r, fill, stroke=None, sw=0, opacity=1):
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" fill-opacity="{opacity}"{st}/>'

def line(x1, y1, x2, y2, c, sw=2, dash=None, op=1, cap="round"):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{c}" stroke-width="{sw}" stroke-opacity="{op}" stroke-linecap="{cap}"{d} fill="none"/>'

def path(d, fill="none", stroke=None, sw=0, op=1, dash=None, extra=""):
    st = f' stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"' if stroke else ""
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path d="{d}" fill="{fill}" fill-opacity="{op}"{st}{ds} {extra}/>'

def arrowhead(x, y, ang, c, sw=4, s=11):
    a = math.radians(ang); pts = []
    for da in (150, -150):
        b = a + math.radians(da); pts.append((x + s*math.cos(b), y + s*math.sin(b)))
    return path(f"M{pts[0][0]:.1f} {pts[0][1]:.1f}L{x} {y}L{pts[1][0]:.1f} {pts[1][1]:.1f}", stroke=c, sw=sw)

def logo(x, y, h, bg, fg):
    s = h / 221
    return (f'<g id="Logo" transform="translate({x} {y}) scale({s:.4f}) translate(31 1)"><path d="{DMARK}" fill="{fg}" fill-rule="evenodd"/>'
            f'<path d="{SWOOSH}" fill="{bg}" stroke="{bg}" stroke-width="22" stroke-linejoin="round"/><path d="{SWOOSH}" fill="{fg}"/></g>')

def footer(bg, fg, src, op=0.75):
    return ('<g id="Footer">' + logo(96, 748, 44, bg, fg) + text(96, 800, src, 19, 500, fg, lh=24, opacity=op, name="Source")
            + text(96, 826, "@digivatedx", 21, 700, fg, lh=26, name="Handle") + '</g>')

def tag(x, y, label, fill, stroke, ink, dot, size=22, sw=3, ls=3):
    w = round(len(label) * size * 0.68 + 78)
    return ('<g id="Chip / Tag">' + rect(x, y, w, 52, 26, fill, stroke, sw) + circle(x + 34, y + 26, 7, dot)
            + text(x + 54, y, label, size, 700, ink, lh=52, ls=ls) + '</g>'), w

def headline(top, lines, size, fills, k=0.93, ls=-3, weight=800, font=None, x=96):
    lh = round(size * k)
    return "".join(text(x, top + i * lh, ln, size, weight, fills[i % len(fills)] if isinstance(fills, list) else fills, lh=lh, ls=ls, font=font, name=f"Headline {i+1}") for i, ln in enumerate(lines)), lh * len(lines)

def chip(x, y, label, fill, ink, size=18, h=40, stroke=None, sw=0, padx=20):
    w = round(len(label) * size * 0.60 + padx * 2)
    return rect(x, y, w, h, h/2, fill, stroke, sw) + text(x + w/2, y, label, size, 700, ink, lh=h, anchor="middle"), w

def svg(body, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs>{defs}</defs><g id="Graphic">{body}</g></svg>')


# =====================================================================
# g82  CHROME DISTRUSTS P-256 CA KEYS : deep teal + lime, countdown calendar
# =====================================================================
def g82():
    BG, LIME, AMB, RED, WH = "#04201F", "#C6FF3D", "#FFB020", "#FF5A47", "#F4FFF8"
    b = [rect(0, 0, W, H, 0, BG, name="BG")]
    b.append(f'<circle cx="300" cy="140" r="520" fill="url(#gl)"/>')
    grid = "".join(f"M{x} 0V{H}" for x in range(0, W + 1, 80)) + "".join(f"M0 {y}H{W}" for y in range(0, H + 1, 80))
    b.append(path(grid, stroke=WH, sw=1, extra='stroke-opacity="0.04"'))
    b.append('<g id="Chip / Tag">' + rect(96, 92, 330, 52, 26, "none", LIME, 2) + circle(130, 118, 7, LIME) + text(150, 92, "SECURITY  ·  DEC 3", 21, 700, WH, lh=52, ls=3) + '</g>')
    h, hh = headline(172, ["Chrome sets a", "deadline for", "P-256 CAs."], 92, [WH, WH, LIME], k=0.94, ls=-3)
    b.append(h)
    y = 172 + hh + 22
    b.append(text(96, y, ["From March 15, 2027, sites that chain", "to a CA with an ECDSA P-256 key get", "a full-page warning in Chrome."], 28, 500, WH, lh=38, opacity=0.82, name="Subhead"))
    y += 114 + 22
    b.append(rect(96, y, 640, 78, 14, "none", AMB, 2))
    b.append(text(120, y + 4, "Only CA keys are hit. A leaf cert with a", 20, 700, AMB, lh=34))
    b.append(text(120, y + 38, "P-256 key still works \"at this time\".", 20, 700, AMB, lh=34))
    b.append(footer(BG, WH, "Sources: Chrome blog + CCADB note (Dec 3), Help Net Security", 0.65))
    cx, cw = 860, 644
    b.append(rect(cx, 92, cw, 752, 30, WH, None, 0, opacity=0.05))
    b.append(rect(cx + 1.5, 93.5, cw - 3, 749, 29, "none", LIME, 3, opacity=0.9))
    b.append(text(cx + 34, 112, "102 DAYS FROM ANNOUNCEMENT TO ENFORCEMENT", 17, 800, WH, lh=36, ls=2.5, opacity=0.9))
    # legend
    lx = cx + 34; ly = 152
    for col, lab in ((LIME, "Dec 3 announced"), (AMB, "Dec 15"), (RED, "Mar 15 enforced")):
        b.append(circle(lx + 8, ly + 14, 8, col)); b.append(text(lx + 24, ly, lab, 15, 600, WH, lh=28, opacity=0.8)); lx += 24 + len(lab) * 8.6 + 22
    # calendars
    d0, d1, dA = datetime.date(2026, 12, 3), datetime.date(2027, 3, 15), datetime.date(2026, 12, 15)
    months = [(2026, 12, "DECEMBER"), (2027, 1, "JANUARY"), (2027, 2, "FEBRUARY"), (2027, 3, "MARCH")]
    px = cx + 34; pitch, rowp = 40, 27
    for i, (yr, mo, nm) in enumerate(months):
        bx = px + (i % 2) * 300; by = 196 + (i // 2) * 214
        b.append(text(bx, by, nm, 15, 800, LIME, lh=26, ls=3))
        for c, dn in enumerate("MTWTFSS"):
            b.append(text(bx + c * pitch + 15, by + 22, dn, 11, 600, WH, lh=18, anchor="middle", opacity=0.4))
        for r, week in enumerate(calendar.Calendar(0).monthdayscalendar(yr, mo)):
            for c, dd in enumerate(week):
                if not dd: continue
                dt = datetime.date(yr, mo, dd)
                cxx, cyy = bx + c * pitch + 15, by + 52 + r * rowp
                inside = d0 <= dt <= d1
                if dt == d1:
                    b.append(circle(cxx, cyy, 14, RED)); b.append(text(cxx, cyy - 12, str(dd), 14, 800, BG, lh=24, anchor="middle"))
                elif dt == d0:
                    b.append(circle(cxx, cyy, 14, LIME)); b.append(text(cxx, cyy - 12, str(dd), 14, 800, BG, lh=24, anchor="middle"))
                elif dt == dA:
                    b.append(circle(cxx, cyy, 14, AMB)); b.append(text(cxx, cyy - 12, str(dd), 14, 800, BG, lh=24, anchor="middle"))
                elif inside:
                    b.append(rect(cxx - 15, cyy - 12, 30, 24, 7, LIME, None, 0, opacity=0.16)); b.append(text(cxx, cyy - 12, str(dd), 13, 600, WH, lh=24, anchor="middle", opacity=0.9))
                else:
                    b.append(text(cxx, cyy - 12, str(dd), 13, 500, WH, lh=24, anchor="middle", opacity=0.28))
    # tiles
    ty = 626; tw_ = (cw - 68 - 24) / 3
    tiles = [("8", "CA owners run the", "affected CAs"), ("~25%", "of unexpired Chrome-", "trusted TLS certs"), ("164+", "Chrome version", "expected to enforce")]
    for i, (v, l1, l2) in enumerate(tiles):
        x = px + i * (tw_ + 12)
        b.append(rect(x, ty, tw_, 112, 16, WH, None, 0, opacity=0.06)); b.append(rect(x, ty, tw_, 112, 16, "none", LIME, 1.5, opacity=0.6))
        b.append(text(x + 16, ty + 6, v, 38, 800, LIME, lh=48, ls=-1))
        b.append(text(x + 16, ty + 58, [l1, l2], 15, 500, WH, lh=22, opacity=0.8))
    b.append(rect(px, 752, cw - 68, 64, 14, AMB, None, 0, opacity=0.12)); b.append(rect(px, 752, cw - 68, 64, 14, "none", AMB, 1.5))
    b.append(text(px + 16, 752 + 6, "Dec 15 catch: a 90-day cert from a P-256 CA issued on or", 16, 600, WH, lh=26))
    b.append(text(px + 16, 752 + 31, "after Dec 15 stops working in Chrome before it expires.", 16, 600, WH, lh=26))
    gl = f'<radialGradient id="gl"><stop offset="0" stop-color="#12D6B0" stop-opacity="0.28"/><stop offset="1" stop-color="#12D6B0" stop-opacity="0"/></radialGradient>'
    return svg("".join(b), gl)


# =====================================================================
# g83  OPENAI MISSES Q4 TARGET : salmon-paper financial editorial, bars + diverging bars
# =====================================================================
def g83():
    BG, INK, BUR, TEAL, GREY = "#FFF1E5", "#33302E", "#990F3D", "#0D7680", "#8C857D"
    b = [rect(0, 0, W, H, 0, BG, name="BG")]
    b.append(rect(0, 0, W, 14, 0, BUR))
    b.append(text(96, 30, "DIGIVATED  /  MARKETS & AI", 15, 700, INK, lh=34, ls=4))
    b.append(text(1504, 30, "FRI 4 DEC 2026", 15, 700, INK, lh=34, ls=4, anchor="end"))
    b.append(line(96, 72, 1504, 72, INK, 1.5))
    t, tw = tag(96, 100, "AI MARKETS  ·  DEC 3-4", BG, INK, INK, BUR, sw=2)
    b.append(t)
    h, hh = headline(180, ["OpenAI is", "missing its", "revenue goal."], 92, [INK, INK, BUR], k=0.94, ls=-3)
    b.append(h)
    y = 180 + hh + 22
    b.append(text(96, y, ["Annualized revenue was about $50B at", "end of November. Flat since September,", "nearly 20% below its internal Q4 outlook."], 27, 500, INK, lh=37, opacity=0.88, name="Subhead"))
    y += 111 + 22
    b.append(rect(96, y, 640, 74, 0, "none", INK, 2))
    b.append(text(118, y + 4, "WSJ report citing people familiar. OpenAI did not", 19, 700, INK, lh=32))
    b.append(text(118, y + 36, "publish the figures; it pointed to ads and security.", 19, 500, INK, lh=32, opacity=0.8))
    b.append(footer(BG, INK, "Sources: WSJ via Reuters, CNBC, Guardian, Quartz (Dec 3-4)"))
    cx, cw = 860, 644
    b.append(rect(cx, 100, cw, 744, 0, "#FFFFFF", INK, 2))
    px, pw = cx + 32, cw - 64
    b.append(text(px, 118, "ANNUALIZED REVENUE, $ BILLION", 18, 800, INK, lh=32, ls=3))
    base = 440; sc = 4.0
    b.append(line(px, base, px + pw, base, INK, 2))
    for v in (0, 20, 40, 60):
        b.append(line(px, base - v * sc, px + pw, base - v * sc, INK, 1, op=0.15 if v else 0))
        if v: b.append(text(px + pw, base - v * sc - 22, str(v), 13, 600, GREY, lh=18, anchor="end"))
    bars = [("END SEP", 50, TEAL, False), ("END NOV", 50, BUR, False), ("OUTLOOK*", 62, None, True)]
    bw = 120; gap = (pw - 3 * bw) / 4
    xs = []
    for i, (lab, v, col, dashed) in enumerate(bars):
        x = px + gap + i * (bw + gap); xs.append(x)
        if dashed:
            b.append(rect(x, base - v * sc, bw, v * sc, 0, "none", INK, 2.5, extra='stroke-dasharray="8 6"'))
            b.append(text(x + bw / 2, base - v * sc - 38, "~$60B+", 26, 800, INK, lh=32, anchor="middle"))
            b.append(rect(x + 2, base - v * sc + 2, bw - 4, (v - 50) * sc - 2, 0, BUR, None, 0, opacity=0.18))
            b.append(text(x + bw / 2, base - v * sc + 2, "~20% gap", 15, 800, BUR, lh=(v - 50) * sc, anchor="middle"))
        else:
            b.append(rect(x, base - v * sc, bw, v * sc, 0, col))
            b.append(text(x + bw / 2, base - v * sc - 40, "$50B", 30, 800, col, lh=36, anchor="middle"))
        b.append(text(x + bw / 2, base + 8, lab, 14, 700, INK, lh=24, anchor="middle", ls=1.5))
    b.append(text(px, base + 44, "*Q4 outlook is implied from \"nearly 20% lower\"; not a reported figure.", 13, 500, GREY, lh=22))
    # market reaction
    my = 520
    b.append(line(px, my - 8, px + pw, my - 8, INK, 1, op=0.4))
    b.append(text(px, my, "MARKET REACTION, FRIDAY", 17, 800, INK, lh=30, ls=3))
    rows = [("CoreWeave", -7.5, "premarket"), ("Nebius", -7.0, "premarket"), ("Iren", -6.0, "premarket"), ("Kospi", -5.2, "index"), ("Nikkei", -2.7, "index")]
    lab_w = 120; zx = px + lab_w + 20; maxw = pw - lab_w - 20 - 120
    for i, (n, v, k) in enumerate(rows):
        yy = my + 40 + i * 34
        b.append(text(px, yy, n, 17, 700, INK, lh=30))
        w_ = maxw * abs(v) / 7.5
        b.append(rect(zx, yy + 5, w_, 20, 3, BUR if k == "premarket" else TEAL))
        b.append(text(zx + w_ + 10, yy, f"{v:.1f}%".replace("-", "−"), 17, 800, BUR if k == "premarket" else TEAL, lh=30))
    b.append(circle(px + 8, my + 40 + 5 * 34 + 20, 6, BUR)); b.append(text(px + 22, my + 40 + 5 * 34 + 6, "stocks (Quartz)", 13, 600, GREY, lh=28))
    b.append(circle(px + 150, my + 40 + 5 * 34 + 20, 6, TEAL)); b.append(text(px + 164, my + 40 + 5 * 34 + 6, "indices (Guardian)", 13, 600, GREY, lh=28))
    # tiles
    ty = 764; tw_ = (pw - 12) / 2
    for i, (v, l1, l2) in enumerate([("$3B", "ChatGPT ads,", "annualized (Quartz)"), ("GPT-6.2", "weak debut blamed", "(WSJ sources)")]):
        x = px + i * (tw_ + 12)
        b.append(rect(x, ty, tw_, 66, 0, "none", INK, 2))
        b.append(text(x + 14, ty + 4, v, 28, 800, TEAL if i == 0 else BUR, lh=58, ls=-1))
        b.append(text(x + 92 if i == 0 else x + 148, ty + 8, [l1, l2], 14, 500, INK, lh=22, opacity=0.85))
    return svg("".join(b))


# =====================================================================
# g84  FRONTIER FOR ALL : organic green flat illustration, 3 inputs merging into a team
# =====================================================================
def g84():
    BG, CREAM, MAR, MINT, COR, DK = "#0E3B2E", "#FFF4DC", "#FFB627", "#8FE3B5", "#FF7A59", "#0A2A20"
    b = [rect(0, 0, W, H, 0, BG, name="BG")]
    # leaf decor
    for (x, y, r, c, o) in [(1540, 70, 130, MINT, 0.10), (60, 700, 150, MAR, 0.08), (700, 860, 120, MINT, 0.07)]:
        b.append(circle(x, y, r, c, opacity=o))
    for k in range(6):
        b.append(path(f"M{40+k*26} 60q14 -34 28 0q-14 34 -28 0z", MINT, op=0.18))
    b.append('<g id="Chip / Tag">' + rect(96, 92, 400, 52, 26, CREAM, None, 0) + circle(130, 118, 7, COR) + text(150, 92, "OPENAI FOUNDATION  ·  DEC 3", 19, 800, DK, lh=52, ls=2) + '</g>')
    h, hh = headline(172, ["$100M to", "put AI builders", "in nonprofits."], 86, [CREAM, CREAM, MAR], k=0.95, ls=-3)
    b.append(h)
    y = 172 + hh + 22
    b.append(text(96, y, ["Frontier for All funds paid two-year", "fellows, grants and hands-on", "expert help."], 28, 500, CREAM, lh=38, opacity=0.88, name="Subhead"))
    y += 114 + 22
    b.append(rect(96, y, 640, 78, 20, MAR, None, 0))
    b.append(text(122, y + 4, "30 organizations invited to host the first", 21, 800, DK, lh=34))
    b.append(text(122, y + 38, "cohort. Fellow applications are open now.", 21, 700, DK, lh=34, opacity=0.85))
    b.append(footer(BG, CREAM, "Sources: OpenAI Foundation (Dec 3), MLQ, EdTech Innovation Hub", 0.7))
    cx, cw = 860, 644
    b.append(rect(cx, 92, cw, 752, 40, CREAM))
    px, pw = cx + 32, cw - 64
    b.append(text(px, 112, "THREE FORMS OF SUPPORT", 20, 800, DK, lh=36, ls=4))
    b.append(text(px + pw, 112, "use one or combine", 15, 600, DK, lh=36, anchor="end", opacity=0.6))
    cards = [("1", "OpenAI Foundation Fellows", ["Hosts hire skilled AI engineers as paid,", "embedded two-year Fellows; mentor from OpenAI."], MINT),
             ("2", "Technical Enablement Grants", ["Flexible funding for technical teams. First", "for hosts of a Fellow, wider later."], MAR),
             ("3", "Hands-on Expert Support", ["OpenAI Foundation and OpenAI experts help", "scope, build and deploy projects."], COR)]
    cy = 160; chh = 118
    for i, (n, t, ls_, col) in enumerate(cards):
        yy = cy + i * (chh + 12)
        b.append(rect(px, yy, pw, chh, 24, col, DK, 4))
        b.append(circle(px + 46, yy + chh / 2, 26, CREAM, DK, 4))
        b.append(text(px + 46, yy + chh / 2 - 22, n, 28, 800, DK, lh=44, anchor="middle"))
        b.append(text(px + 92, yy + 12, t, 23, 800, DK, lh=34))
        b.append(text(px + 92, yy + 48, ls_, 16, 600, DK, lh=24, opacity=0.85))
    # merge
    my = cy + 3 * chh + 2 * 12 + 10
    mx = px + pw / 2
    b.append(path(f"M{mx} {my}V{my+16}", stroke=DK, sw=5)); b.append(arrowhead(mx, my + 20, 90, DK, 5, 12))
    b.append(rect(px, my + 28, pw, 64, 24, DK))
    b.append(text(mx, my + 28, "Hundreds of mission-driven orgs expected", 20, 800, CREAM, lh=64, anchor="middle"))
    # example
    ey = my + 108
    b.append(rect(px, ey, pw, 118, 24, "none", DK, 3, extra='stroke-dasharray="3 8"'))
    b.append(text(px + 20, ey + 10, "EXAMPLE ALREADY UNDERWAY", 14, 800, COR, lh=24, ls=2.5))
    b.append(text(px + 20, ey + 38, "Digital Green's FarmerChat: voice and photo Q&A", 17, 800, DK, lh=26))
    b.append(text(px + 20, ey + 66, "for farmers, 3M reached across six countries.", 17, 600, DK, lh=26, opacity=0.9))
    b.append(text(px + 20, ey + 94, "Early tests of the new flow: +30% engagement (partner-reported).", 15, 600, DK, lh=24, opacity=0.75))
    return svg("".join(b))


# =====================================================================
# g85  ROGUE ENTRA DEVICES : classified-file / manila + redaction + red stamp
# =====================================================================
def g85():
    BG, INK, RED, PAPER = "#E8DFC6", "#1B1B1B", "#C4261D", "#F7F2E3"
    b = [rect(0, 0, W, H, 0, BG, name="BG")]
    b.append(text(96, 28, "CASE FILE  ·  HUNTRESS  ·  NOV 2026", 14, 700, INK, lh=30, ls=3, font=MONO, opacity=0.7))
    b.append(text(1504, 28, "FILED 04.12.2026", 14, 700, INK, lh=30, ls=3, font=MONO, anchor="end", opacity=0.7))
    b.append(line(96, 64, 1504, 64, INK, 1.5, op=0.6))
    b.append('<g id="Chip / Tag">' + rect(96, 90, 372, 52, 4, "none", INK, 2.5) + text(116, 90, "MICROSOFT 365  ·  DEC 3", 20, 700, INK, lh=52, ls=2, font=MONO) + '</g>')
    h, hh = headline(172, ["468 rogue", "devices hid in", "305 tenants."], 90, [INK, INK, RED], k=0.94, ls=-3)
    b.append(h)
    y = 172 + hh + 22
    b.append(text(96, y, ["A device-code phishing campaign", "registered attacker PCs in Entra ID", "during November."], 28, 500, INK, lh=38, opacity=0.88, name="Subhead"))
    # redaction decor
    ry = y + 114 + 16
    for i, w_ in enumerate((300, 220, 260)):
        b.append(rect(96, ry + i * 14, w_, 9, 0, INK))
    b.append(rect(96, ry + 52, 640, 74 - 4, 4, RED, None, 0))
    b.append(text(120, ry + 54, "A password reset is not enough.", 22, 800, "#FFFFFF", lh=34))
    b.append(text(120, ry + 86, "The rogue device must be deleted.", 22, 600, "#FFFFFF", lh=34, opacity=0.95))
    b.append(footer(BG, INK, "Sources: Huntress (Dec 3), Help Net Security (Dec 4)", 0.7))
    cx, cw = 860, 644
    b.append(rect(cx + 8, 100, cw, 744, 4, INK, opacity=0.15))
    b.append(rect(cx, 92, cw, 744, 4, PAPER, INK, 2.5))
    px, pw = cx + 30, cw - 60
    b.append(text(px, 108, "ATTACK CHAIN", 18, 800, INK, lh=34, ls=4, font=MONO))
    # stamp
    b.append(f'<g transform="rotate(-8 {px+pw-100} 128)">' + rect(px + pw - 200, 108, 190, 44, 4, "none", RED, 3) + text(px + pw - 105, 108, "ACTIVE CAMPAIGN", 17, 800, RED, lh=44, anchor="middle", ls=2, font=MONO) + '</g>')
    steps = [("1", "NDA lure \"protected by Adobe\"", "Victim enters a code on the real Microsoft page"),
             ("2", "Attacker receives tokens", "Access + refresh tokens via Authentication Broker app"),
             ("3", "Script registers a device", "From another IP: name MH- + 16 hex characters"),
             ("4", "Device earns a Primary Refresh Token", "Survives password change, can pass device checks"),
             ("5", "Office, OneDrive, SharePoint, Exchange", "Reached with the rogue device's single sign-on")]
    sy = 168; sh = 70; gap = 12
    for i, (n, t, s) in enumerate(steps):
        yy = sy + i * (sh + gap)
        last = i == 4
        b.append(rect(px, yy, pw, sh, 4, RED if last else "none", INK, 2, opacity=0.1 if last else 1))
        if last: b.append(rect(px, yy, pw, sh, 4, "none", RED, 2))
        b.append(circle(px + 36, yy + sh / 2, 20, RED if last else INK))
        b.append(text(px + 36, yy + sh / 2 - 22, n, 20, 800, "#FFFFFF", lh=44, anchor="middle", font=MONO))
        b.append(text(px + 74, yy + 8, t, 19, 800, INK, lh=28))
        b.append(text(px + 74, yy + 36, s, 14.5, 500, INK, lh=24, opacity=0.78))
        if i < 4:
            b.append(path(f"M{px+36} {yy+sh+1}V{yy+sh+gap-1}", stroke=INK, sw=3))
    # stats
    ty = sy + 5 * (sh + gap) + 8
    tw_ = (pw - 24) / 3
    for i, (v, l) in enumerate([("468", "rogue devices"), ("326", "user identities"), ("305", "organizations")]):
        x = px + i * (tw_ + 12)
        b.append(rect(x, ty, tw_, 98, 4, "none", INK, 2))
        b.append(text(x + 14, ty + 6, v, 42, 800, RED if i == 0 else INK, lh=52, ls=-1))
        b.append(text(x + 14, ty + 58, l, 16, 600, INK, lh=26, opacity=0.8))
    dy = ty + 98 + 12
    b.append(rect(px, dy, pw, 86, 4, INK))
    b.append(text(px + 16, dy + 6, "FIX (Huntress): limit who can register devices,", 15, 600, PAPER, lh=24, font=MONO))
    b.append(text(px + 16, dy + 30, "MFA for registration, block device-code flow", 15, 600, PAPER, lh=24, font=MONO))
    b.append(text(px + 16, dy + 54, "in Conditional Access (Entra P1+).", 15, 600, PAPER, lh=24, font=MONO))
    return svg("".join(b))


GRAPHICS = {"82-chrome-p256-ca-distrust": g82, "83-openai-q4-revenue-miss": g83, "84-openai-frontier-for-all": g84, "85-entra-rogue-devices": g85}

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "out16"
    os.makedirs(out, exist_ok=True)
    for n, fn in GRAPHICS.items():
        open(os.path.join(out, n + ".svg"), "w").write(fn()); print("wrote", n)
