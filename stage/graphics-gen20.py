#!/usr/bin/env python3
"""Digivated graphics gen20 (Dec 4 ~21:30 UTC), SELF-CONTAINED. Phone-legible: min text 30px, full opacity, weight 700+.
g94 Woolworths rewards DB (teal/mint accessed-vs-not matrix), g95 Monash IVF (plum two-door merge diagram),
g96 TIP: breach-notice checklist (paper/orange numbered rows)."""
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


def arrowhead(x, y, angle, color, sw=6, s=16):
    a = math.radians(angle)
    pts = []
    for da in (150, -150):
        b = a + math.radians(da)
        pts.append((x + s * math.cos(b), y + s * math.sin(b)))
    return path(f"M{pts[0][0]:.1f},{pts[0][1]:.1f}L{x},{y}L{pts[1][0]:.1f},{pts[1][1]:.1f}", stroke=color, sw=sw)


def logo(x, y, h, bg, fg):
    s = h / 221
    return (f'<g id="Logo" transform="translate({x} {y}) scale({s:.4f}) translate(31 1)">'
            f'<path d="{DMARK}" fill="{fg}" fill-rule="evenodd"/>'
            f'<path d="{SWOOSH}" fill="{bg}" stroke="{bg}" stroke-width="22" stroke-linejoin="round"/>'
            f'<path d="{SWOOSH}" fill="{fg}"/></g>')


def footer_big(src, fg, bg):
    return ('<g id="Footer / Brand stack">' + logo(96, 744, 50, bg, fg) +
            text(96, 806, src, 28, 600, fg, lh=34, name="Source") +
            text(96, 840, "@digivatedx", 30, 800, fg, lh=36, name="Handle") + '</g>')


def chip_big(label, fill, ink, dot, x=96, y=84, size=30):
    w = round(len(label) * size * 0.66 + 92)
    return ('<g id="Chip / Tag">' + rect(x, y, w, 62, 31, fill) + circle(x + 38, y + 31, 9, dot) +
            text(x + 60, y, label, size, 800, ink, lh=62, ls=2.5) + '</g>')


def headline(lines, size, fills, y=172, lh=None, ls=-3, weight=800, font=None):
    lh = lh or round(size * 0.93)
    out = [text(96, y + i * lh, ln, size, weight, fills[i], lh=lh, ls=ls, font=font) for i, ln in enumerate(lines)]
    return '<g id="Headline">' + "".join(out) + '</g>', y + lh * len(lines)


def svg(body, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f'<defs>{defs}</defs><g id="Graphic">{body}</g></svg>')


# =====================================================================
# 94) WOOLWORTHS: accessed vs not-affected matrix (teal / mint / coral)
# =====================================================================
def g94():
    BG, MINT, CORAL, WH, INK = "#06201C", "#5CF2B0", "#FF6B57", "#FFFFFF", "#04120F"
    s = [rect(0, 0, W, H, 0, BG)]
    s.append(circle(1560, 40, 300, "#0B3A32", opacity=0.8))
    s.append(chip_big("BREACH  ·  DEC 4", CORAL, INK, WH))
    h, y = headline(["Woolworths'", "rewards data", "was accessed."], 88, [WH, WH, CORAL], y=176, lh=84, ls=-3)
    s.append(h)
    # stat tile
    ty = 500
    s.append('<g id="Card / Stat">' + rect(96, ty, 660, 196, 28, MINT) +
             text(126, ty + 10, "≈14M", 96, 800, INK, lh=100, ls=-3) +
             text(126, ty + 108, ["records in the database. People", "affected: still being assessed."], 30, 800, INK, lh=34) + '</g>')
    # matrix
    x0, w = 830, 674
    s.append('<g id="Main / Matrix">')
    a_items = ["First + last name", "Date of birth", "Address", "Email", "Phone number", "Rewards card number"]
    ay, ah = 84, 64 + 6 * 46 + 26
    s.append(rect(x0, ay, w, ah, 28, "#10302A", CORAL, 4))
    s.append(rect(x0 + 4, ay + 4, w - 8, 60, 24, CORAL))
    s.append(text(x0 + 30, ay + 4, "ACCESSED", 32, 800, INK, lh=60, ls=3))
    for i, it in enumerate(a_items):
        yy = ay + 78 + i * 46
        s.append(circle(x0 + 44, yy + 23, 12, CORAL))
        s.append(text(x0 + 74, yy, it, 33, 800, WH, lh=46))
    by = ay + ah + 24
    n_items = ["Card details", "Bank details", "Passwords", "NZ customers"]
    bh = 64 + 2 * 46 + 28
    s.append(rect(x0, by, w, bh, 28, "#10302A", MINT, 4))
    s.append(rect(x0 + 4, by + 4, w - 8, 60, 24, MINT))
    s.append(text(x0 + 30, by + 4, "NOT AFFECTED, SAYS WOOLWORTHS", 29, 800, INK, lh=60, ls=1))
    for i, it in enumerate(n_items):
        cx = x0 + 30 + (i % 2) * 330
        yy = by + 78 + (i // 2) * 46
        s.append(path(f"M{cx},{yy+24}L{cx+10},{yy+34}L{cx+28},{yy+12}", stroke=MINT, sw=6))
        s.append(text(cx + 44, yy, it, 33, 800, WH, lh=46))
    s.append('</g>')
    s.append(footer_big("Sources: Woolworths ASX filing, iTnews", WH, BG))
    return svg("".join(s))


# =====================================================================
# 95) MONASH IVF: two pathways merge (plum / pink / cyan)
# =====================================================================
def g95():
    BG, PINK, CREAM, CY, INK, PANEL = "#1A0B2E", "#FF5FA2", "#FFF1F7", "#5CE1FF", "#0F0620", "#2B1650"
    s = [rect(0, 0, W, H, 0, BG)]
    s.append(circle(80, 860, 300, PANEL, opacity=0.8))
    s.append(chip_big("BREACH  ·  DEC 4", PINK, INK, CREAM))
    h, y = headline(["Monash IVF:", "two ways in,", "health data out."], 84, [CREAM, CREAM, PINK], y=176, lh=82, ls=-3)
    s.append(h)
    s.append('<g id="Subhead">' + text(96, y + 22, ["Spotted Dec 1–2.", "Patient count not yet known."], 36, 700, CREAM, lh=46) + '</g>')
    x0, w = 820, 684
    bw = 332
    s.append('<g id="Main / Diagram">')
    for i, (a, b) in enumerate([("Social", "engineering"), ("Website", "vulnerability")]):
        bx = x0 + i * (bw + 20)
        s.append(rect(bx, 84, bw, 120, 26, CY if i == 0 else CREAM))
        s.append(text(bx + bw / 2, 84 + 12, [a, b], 38, 800, INK, lh=48, anchor="middle"))
        cx = bx + bw / 2
        tx = x0 + w / 2 + (-70 if i == 0 else 70)
        s.append(line(cx, 212, tx, 292, CREAM, 6) + arrowhead(tx, 300, 90 if i == 0 else 90, CREAM, 6, 16))
    s.append(rect(x0, 312, w, 96, 26, PANEL, CREAM, 4) + text(x0 + w / 2, 312, "Monash IVF systems", 40, 800, CREAM, lh=96, anchor="middle"))
    s.append(line(x0 + w / 2, 416, x0 + w / 2, 468, PINK, 6) + arrowhead(x0 + w / 2, 476, 90, PINK, 6, 16))
    s.append(rect(x0, 490, w, 210, 28, PINK))
    s.append(text(x0 + 32, 490 + 18, "Copied, for some people:", 32, 800, INK, lh=42))
    s.append(text(x0 + 32, 490 + 66, "Health + treatment info", 44, 800, INK, lh=56, ls=-1))
    s.append(text(x0 + 32, 490 + 126, ["Maybe Medicare no. + bank details"], 33, 800, INK, lh=44))
    s.append(rect(x0, 716, w, 84, 26, "none", CY, 4) + text(x0 + w / 2, 716, "Not affected: stored embryos, eggs, sperm", 30, 800, CY, lh=84, anchor="middle"))
    s.append('</g>')
    s.append(footer_big("Sources: Monash IVF ASX filing, iTnews", CREAM, BG))
    return svg("".join(s))


# =====================================================================
# 96) TIP: breach notice checklist (paper / orange / ink)
# =====================================================================
def g96():
    BG, INK, OR, WH = "#FFF4DC", "#14110A", "#FF6A13", "#FFFFFF"
    s = [rect(0, 0, W, H, 0, BG)]
    for i in range(0, 1600, 40):
        s.append(line(i, 0, i, H, INK, 1, opacity=0.05, cap="butt"))
    s.append(chip_big("TIP  ·  NOT NEWS", INK, WH, OR))
    h, y = headline(["Breach notice", "in your inbox?", "Do this."], 94, [INK, INK, OR], y=176, lh=90, ls=-3)
    s.append(h)
    s.append('<g id="Subhead">' + text(96, y + 22, ["A checklist, prompted by", "this week's AU breaches."], 36, 700, INK, lh=46) + '</g>')
    x0, w = 830, 674
    rows = [("Skip the links", "Open the app or site yourself"),
            ("Share no codes", "Or passwords, with anyone"),
            ("Fix reused passwords", "Start with email and banking"),
            ("Turn on 2-step login", "Use an app, not SMS, if offered")]
    s.append('<g id="Main / Checklist">')
    for i, (t, sub) in enumerate(rows):
        ry = 84 + i * 168
        s.append(rect(x0, ry, w, 148, 28, WH, INK, 5))
        s.append(circle(x0 + 76, ry + 74, 44, OR if i % 2 == 0 else INK))
        s.append(text(x0 + 76, ry, str(i + 1), 54, 800, WH, lh=148, anchor="middle"))
        s.append(text(x0 + 148, ry + 22, t, 40, 800, INK, lh=52, ls=-1))
        s.append(text(x0 + 148, ry + 78, sub, 30, 700, INK, lh=40))
    s.append('</g>')
    s.append(footer_big("Basis: Woolworths + Monash IVF advice", INK, BG))
    return svg("".join(s))


GRAPHICS = {"94-woolworths-rewards-database": g94, "95-monash-ivf-two-pathways": g95, "96-tip-breach-notice-checklist": g96}

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "out"
    os.makedirs(out, exist_ok=True)
    for name, fn in GRAPHICS.items():
        with open(os.path.join(out, name + ".svg"), "w") as f:
            f.write(fn())
        print("wrote", name)
