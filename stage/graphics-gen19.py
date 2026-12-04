#!/usr/bin/env python3
"""Digivated graphics gen19 (Dec 4 19:18 UTC), SELF-CONTAINED. Phone-legible rules: min text 30px, full-opacity text, weight 700+.
g91 banks leak SSNs to ad trackers (dark browser-window flow), g92 TeraWulf bond (indigo/orange finance chain + 5:1 bar),
g93 MDA CHORUS radar launch (light topo map, swath + zoom inset)."""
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
# 91) BANKS SEND SSNs TO AD TRACKERS: dark browser window + two routes
# =====================================================================
def g91():
    BG, WH, RED, YEL, PANEL = "#0E1016", "#FFFFFF", "#FF3B5C", "#FFE14D", "#1B1F2B"
    s = [rect(0, 0, W, H, 0, BG)]
    # faint scanline decor
    for i in range(0, 900, 36):
        s.append(line(0, i, W, i, "#FFFFFF", 1, opacity=0.04, cap="butt"))
    s.append(chip_big("PRIVACY  ·  DEC 3", WH, "#0A0A14", RED))
    h, y = headline(["Banks sent", "your SSN to", "ad platforms."], 92, [WH, WH, RED], y=176, lh=88, ls=-3)
    s.append(h)
    s.append('<g id="Subhead">' + text(96, y + 22, ["Even if you never", "hit submit."], 38, 700, WH, lh=48) + '</g>')
    # browser window
    bx, by, bw, bh = 860, 84, 644, 330
    s.append('<g id="Card / Browser">' + rect(bx, by, bw, bh, 28, PANEL, "#3A4156", 3))
    s.append(rect(bx + 3, by + 3, bw - 6, 62, 26, "#262B3A"))
    for i, c in enumerate(["#FF5F57", "#FEBC2E", "#28C840"]):
        s.append(circle(bx + 40 + i * 36, by + 34, 11, c))
    s.append(text(bx + 40, by + 92, "Open an account", 34, 800, WH, lh=44))
    s.append(text(bx + 40, by + 144, "Social Security no.", 30, 700, WH, lh=40))
    s.append(rect(bx + 40, by + 190, bw - 80, 92, 18, "#0E1016", YEL, 4))
    s.append(text(bx + 70, by + 190, "●●●  ●●  ●●●●", 52, 800, YEL, lh=92, ls=4, font=MONO))
    s.append('</g>')
    # trackers: arrow down from window
    s.append(text(bx + bw, by + bh + 4, "tracker fires as you type", 30, 800, RED, lh=30, anchor="end"))
    # routes
    rows = [("Northwest Bank", "Reddit", by + bh + 56), ("CIT Bank", "X + Acoustic", by + bh + 56 + 108)]
    for bank, plat, ry in rows:
        s.append('<g id="Route">' + rect(bx, ry, 300, 88, 22, WH) +
                 text(bx + 150, ry, bank, 31, 800, "#0A0A14", lh=88, anchor="middle"))
        s.append(line(bx + 300, ry + 44, bx + 372, ry + 44, RED, 6, dash="2 14"))
        s.append(arrowhead(bx + 392, ry + 44, 0, RED, 7, 18))
        s.append(rect(bx + 410, ry, bw - 410, 88, 22, RED) + text(bx + 410 + (bw - 410) / 2, ry, plat, 34, 800, "#FFFFFF", lh=88, anchor="middle") + '</g>')
    # stat strip
    sy = by + bh + 56 + 108 * 2 + 4
    s.append('<g id="Card / Stat">' + rect(bx, sy, bw, 100, 24, YEL) +
             text(bx + 30, sy, "8 banks warned.", 44, 800, "#0A0A14", lh=100) +
             text(bx + bw - 30, sy, "1 acted.", 44, 800, "#0A0A14", lh=100, anchor="end") + '</g>')
    s.append(footer_big("Sources: TechCrunch, Business Upturn", WH, BG))
    return svg("".join(s))


# =====================================================================
# 92) TERAWULF $5B BOND: indigo + orange finance chain + 5:1 funding bar
# =====================================================================
def g92():
    BG, CREAM, OR, INK, VIO = "#17124A", "#FFF3E2", "#FF7A1A", "#0A0A14", "#2B2390"
    s = [rect(0, 0, W, H, 0, BG)]
    # decor: big faint circles
    s.append(circle(1500, 120, 340, VIO, opacity=0.55))
    s.append(circle(60, 880, 260, VIO, opacity=0.5))
    s.append(chip_big("AI INFRA  ·  FT REPORT", OR, INK, CREAM))
    h, y = headline(["A $5B bond", "for Anthropic's", "data center."], 90, [CREAM, CREAM, OR], y=176, lh=86, ls=-3)
    s.append(h)
    s.append('<g id="Subhead">' + text(96, y + 22, ["Google backs the rent", "until Anthropic is", "investment grade."], 36, 700, CREAM, lh=46) + '</g>')
    x0, w = 820, 684
    # node A
    s.append('<g id="Main / Chain">')
    s.append(rect(x0, 84, w, 100, 26, CREAM) + text(x0 + 34, 84, "Anthropic", 46, 800, INK, lh=100) +
             text(x0 + w - 34, 84, "tenant", 32, 700, INK, lh=100, anchor="end"))
    # arrow A->B
    ax = x0 + 60
    s.append(line(ax, 190, ax, 262, CREAM, 6) + arrowhead(ax, 270, 90, CREAM, 6, 16))
    s.append(text(ax + 34, 196, "$19B lease", 32, 800, CREAM, lh=70))
    # google shield pill on the arrow
    s.append(rect(x0 + w - 320, 202, 320, 54, 27, OR) + text(x0 + w - 160, 202, "GOOGLE BACKSTOP", 29, 800, INK, lh=54, anchor="middle", ls=1))
    s.append(line(x0 + w - 320, 229, x0 + 330, 229, OR, 4, dash="2 12"))
    # node B
    s.append(rect(x0, 282, w, 100, 26, CREAM) + text(x0 + 34, 282, "TeraWulf", 46, 800, INK, lh=100) +
             text(x0 + w - 34, 282, "Kentucky site", 32, 700, INK, lh=100, anchor="end"))
    s.append(line(ax, 388, ax, 452, CREAM, 6) + arrowhead(ax, 460, 90, CREAM, 6, 16))
    s.append('</g>')
    # funding bar 5:1
    s.append('<g id="Chart / Funding bar">')
    s.append(text(ax + 34, 394, "Build funding (about)", 32, 800, CREAM, lh=70))
    by, bh = 480, 100
    bw5 = round(w * 5 / 6)
    s.append(rect(x0, by, bw5 - 4, bh, 26, OR) + text(x0 + 34, by, "$5B bonds", 44, 800, INK, lh=bh))
    s.append(rect(x0 + bw5, by, w - bw5, bh, 26, CREAM) + text(x0 + bw5 + (w - bw5) / 2, by, "$1B", 40, 800, INK, lh=bh, anchor="middle"))
    s.append(text(x0 + w, by + bh + 8, "equity from TeraWulf", 32, 700, CREAM, lh=44, anchor="end"))
    s.append('</g>')
    # stat tiles
    ty = 680
    tw = (w - 20) / 2
    s.append('<g id="Card / Stat tiles">')
    s.append(rect(x0, ty, tw, 150, 26, VIO, CREAM, 4) + text(x0 + 28, ty + 12, "401 MW", 60, 800, CREAM, lh=70) + text(x0 + 28, ty + 86, "20-year lease", 32, 700, CREAM, lh=44))
    s.append(rect(x0 + tw + 20, ty, tw, 150, 26, VIO, CREAM, 4) + text(x0 + tw + 48, ty + 12, "Mid-2028", 56, 800, OR, lh=70) + text(x0 + tw + 48, ty + 86, "last hall online", 32, 700, CREAM, lh=44))
    s.append('</g>')
    s.append(footer_big("Sources: FT via Dealroom, TeraWulf 8-K", CREAM, BG))
    return svg("".join(s))


# =====================================================================
# 93) MDA CHORUS: light topo map, 700 km swath, X-band zoom inset
# =====================================================================
def contour(cx, cy, r, k, ph, n=90):
    pts = []
    for i in range(n + 1):
        a = 2 * math.pi * i / n
        rr = r * (1 + 0.16 * math.sin(3 * a + ph) + 0.09 * math.sin(5 * a + ph * 2.1) + 0.05 * math.sin(7 * a + k))
        pts.append((cx + rr * 1.35 * math.cos(a), cy + rr * math.sin(a)))
    return "M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + "Z"


def g93():
    BG, INK, RED, BLUE, LINE = "#F3F6FA", "#0A0A14", "#E4002B", "#1F4E8C", "#B9C6D8"
    px, py, pw, ph = 860, 84, 644, 540
    clip = f'<clipPath id="cp"><rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="30"/></clipPath>'
    s = [rect(0, 0, W, H, 0, BG)]
    s.append(chip_big("SPACE  ·  DEC 4", INK, "#FFFFFF", RED))
    h, y = headline(["Two radar", "satellites", "are up."], 104, [INK, INK, RED], y=176, lh=96, ls=-4)
    s.append(h)
    s.append('<g id="Subhead">' + text(96, y + 22, ["MDA's CHORUS sees", "through clouds and", "darkness."], 38, 700, INK, lh=48) + '</g>')
    # panel
    s.append('<g id="Main / Map">' + rect(px, py, pw, ph, 30, "#FFFFFF", INK, 5))
    s.append('<g clip-path="url(#cp)">')
    for i, r in enumerate(range(30, 330, 34)):
        s.append(path(contour(px + 250, py + 330, r, i, 0.4), stroke=LINE, sw=3))
    for i, r in enumerate(range(24, 200, 34)):
        s.append(path(contour(px + 520, py + 470, r, i + 2, 1.7), stroke=LINE, sw=3))
    # swath band (rotated)
    s.append(f'<g transform="rotate(-16 {px+pw/2} {py+300})">' + rect(px - 100, py + 215, pw + 200, 180, 0, RED, opacity=0.22) +
             line(px - 100, py + 215, px + pw + 100, py + 215, RED, 4) + line(px - 100, py + 395, px + pw + 100, py + 395, RED, 4) + '</g>')
    s.append('</g>')
    # satellites with beams
    for sx, sy in [(px + 100, py + 76), (px + 230, py + 76)]:
        s.append(rect(sx - 50, sy - 8, 30, 16, 3, BLUE) + rect(sx + 20, sy - 8, 30, 16, 3, BLUE) + rect(sx - 20, sy - 16, 40, 32, 7, INK))
    s.append(path(f"M{px+100},{py+94}L{px+60},{py+300}L{px+290},{py+270}L{px+230},{py+94}Z", fill=RED, opacity=0.14))
    s.append(text(px + pw - 28, py + 20, "700 km", 62, 800, RED, lh=70, anchor="end", ls=-1))
    s.append(text(px + pw - 28, py + 88, "C-band swath", 31, 800, INK, lh=40, anchor="end"))
    # zoom: small square on swath + inset
    zx, zy = px + 420, py + 270
    s.append(rect(zx, zy, 34, 34, 4, "none", INK, 5))
    ix, iy, isz = px + 70, py + 330, 190
    s.append(line(zx + 34, zy + 34, ix + isz, iy + isz, INK, 3, dash="3 10"))
    s.append(line(zx, zy + 34, ix, iy + isz, INK, 3, dash="3 10", opacity=0.0))
    s.append(rect(ix, iy, isz, isz, 18, "#FFFFFF", INK, 5))
    for gx in range(ix + 30, ix + isz - 10, 32):
        s.append(line(gx, iy + 14, gx, iy + isz - 14, LINE, 2))
    for gy in range(iy + 30, iy + isz - 10, 32):
        s.append(line(ix + 14, gy, ix + isz - 14, gy, LINE, 2))
    s.append(path(f"M{ix+40},{iy+110}L{ix+135},{iy+96}L{ix+156},{iy+114}L{ix+135},{iy+132}L{ix+40},{iy+124}Z", fill=INK))
    s.append(text(px + pw - 28, py + 408, ["X-band", "zoom-in"], 38, 800, INK, lh=46, anchor="end"))
    s.append('</g>')
    # tiles
    ty = 648
    tw = (pw - 20) / 2
    s.append('<g id="Card / Stat tiles">')
    s.append(rect(px, ty, tw, 150, 26, INK) + text(px + 28, ty + 12, "7:55 ET", 56, 800, "#FFFFFF", lh=70) + text(px + 28, ty + 86, "Falcon 9 liftoff", 32, 700, "#FFFFFF", lh=44))
    s.append(rect(px + tw + 20, ty, tw, 150, 26, RED) + text(px + tw + 48, ty + 12, "2027", 56, 800, "#FFFFFF", lh=70) + text(px + tw + 48, ty + 86, "service begins", 32, 700, "#FFFFFF", lh=44))
    s.append('</g>')
    s.append(footer_big("Sources: MDA Space, Spaceflight Now", INK, BG))
    return svg("".join(s), clip)


GRAPHICS = {"91-banks-ssn-ad-trackers": g91, "92-terawulf-5b-bond-anthropic": g92, "93-mda-chorus-radar-launch": g93}

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "out"
    os.makedirs(out, exist_ok=True)
    for name, fn in GRAPHICS.items():
        with open(os.path.join(out, name + ".svg"), "w") as f:
            f.write(fn())
        print("wrote", name)
