#!/usr/bin/env python3
"""Digivated graphics batch 14 (Dec 3 21:18 UTC), SELF-CONTAINED. g68-g70.
g68 Linux conntrack IPv6 firewall bypass: RFC/paper packet-diagram, u8 overflow ruler, port plates, kernel-fix chips
g69 FLUX 3.1 Image: Klein-blue poster, lollipop speed lanes, price coins (area-proportional), mask-edit triptych
g70 NixOS 26.11: gruvbox warm-dark, release-support Gantt with TODAY marker, feature tiles, rollback terminal
"""
import html, os, sys, math, datetime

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


def arrowhead(x, y, ang, col, sw=3, s=9):
    a = math.radians(ang)
    p1 = (x - s * math.cos(a - 0.5), y - s * math.sin(a - 0.5))
    p2 = (x - s * math.cos(a + 0.5), y - s * math.sin(a + 0.5))
    return path(f"M{p1[0]:.1f} {p1[1]:.1f}L{x:.1f} {y:.1f}L{p2[0]:.1f} {p2[1]:.1f}", stroke=col, sw=sw)


# =====================================================================
# g68  LINUX CONNTRACK (paper / RFC packet diagram + one red accent)
# =====================================================================
def g68():
    BG, RED, CARD, SOFT = "#F4F1EA", "#E5381C", "#FFFFFF", "#ECE7DA"
    defs = ('<pattern id="hx" width="12" height="12" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            f'<rect width="5" height="12" fill="{RED}"/></pattern>' + rglow("gA", "#FFD9CF", 0.9))
    ruler = "".join(f"M{x} 0V{14 if x % 80 else 26}" for x in range(0, W + 1, 16))
    b = [rect(0, 0, W, H, 0, BG, name="BG"), '<circle cx="1480" cy="840" r="520" fill="url(#gA)"/>',
         f'<path d="{ruler}" stroke="{INK}" stroke-width="2" stroke-opacity="0.35" fill="none"/>']
    b.append(tag("SECURITY  ·  DEC 3", "#FFFFFF", INK, RED, INK, 3, y=60))
    hd, y = headline(["A 21-year-old", "bug walks past", "your firewall."], 84, [INK, INK, RED], y=140, k=0.94)
    b.append(hd)
    sh, y = subhead(y + 20, ["Crafted IPv6 fragments fool Linux", "conntrack. CVSS 9.1 per Red Hat."], INK, 28, 38, 0.85)
    b.append(sh)
    b.append(callout(y + 14, "No patch yet? Disable IPv6 where", "you don't need it (Red Hat).", "#FFFFFF", INK, INK, RED, 640, 4))
    b.append(footer("Sources: BleepingComputer, The Hacker News, Red Hat, Debian", BG, INK, 0.8))
    cx, cw = 860, 644
    px, pw = cx + 34, cw - 68
    c = [rect(cx, 92, cw, 752, 30, CARD, INK, 5, name="Card")]
    c.append(text(px, 112, "CVE-2026-139281", 24, 800, INK, lh=40, ls=3))
    c.append(rect(cx + cw - 34 - 190, 112, 190, 40, 20, RED, INK, 3) + text(cx + cw - 34 - 95, 112, "netfilter conntrack", 15, 800, "#FFFFFF", lh=40, anchor="middle"))
    # S1 ruler
    c.append(text(px, 168, "1  THE BUG: AN 8-BIT OFFSET", 15, 800, INK, lh=22, ls=2.5, opacity=0.6))
    py = 194
    c.append(rect(px, py, pw, 150, 18, "#FAF8F2", INK, 3))
    c.append(rect(px + pw - 118, py + 10, 108, 22, 11, "none", INK, 1.5, so=0.5) + text(px + pw - 64, py + 10, "illustrative", 12, 700, INK, lh=22, anchor="middle", opacity=0.6))
    x0, sc = px + 24, 1.3
    ty = py + 50
    c.append(rect(x0, ty, 255 * sc, 30, 6, SOFT, INK, 2.5))
    for v in (0, 64, 128, 192, 255):
        xx = x0 + v * sc
        c.append(line(xx, ty + 30, xx, ty + 38, INK, 2))
        c.append(text(xx, ty + 38, str(v), 12, 700, INK, lh=18, anchor="middle", opacity=0.7))
    xe = x0 + 255 * sc
    c.append(rect(xe, ty, 190, 30, 6, "url(#hx)", RED, 2.5))
    c.append(text(xe + 95, ty - 22, "bytes 256+", 13, 800, RED, lh=18, anchor="middle"))
    c.append(text(x0 + 127 * sc, ty - 22, "IPv6 header chain, bytes 0-255", 13, 700, INK, lh=18, anchor="middle", opacity=0.7))
    mx = xe + 120
    c.append(circle(mx, ty + 15, 8, RED, "#FFFFFF", 2.5))
    loop = f"M{mx} {ty+26}V{ty+86}H{x0+16}V{ty+40}"
    c.append(path(loop, stroke=RED, sw=3, dash="6 6"))
    c.append(arrowhead(x0 + 16, ty + 40, -90, RED, 3, 10))
    c.append(text(px + pw / 2 - 20, ty + 66, "u8 overflow: offset wraps to a small number", 13, 800, RED, lh=18, anchor="middle"))
    # S2 plates
    sy = 362
    c.append(text(px, sy, "2  THE RESULT: TWO DIFFERENT PORTS", 15, 800, INK, lh=22, ls=2.5, opacity=0.6))
    pwid = (pw - 54) / 2
    y2 = sy + 28
    c.append(rect(px, y2, pwid, 104, 16, "#FFFFFF", INK, 3))
    c.append(text(px + 18, y2 + 10, "Conntrack records", 14, 700, INK, lh=20, opacity=0.65))
    c.append(text(px + 18, y2 + 34, "UDP :53", 34, 800, INK, lh=44, ls=-1))
    c.append(text(px + 18, y2 + 76, "looks like DNS", 14, 600, INK, lh=20, opacity=0.65))
    x2 = px + pwid + 54
    c.append(rect(x2, y2, pwid, 104, 16, RED, INK, 3))
    c.append(text(x2 + 18, y2 + 10, "Payload delivered to", 14, 700, "#FFFFFF", lh=20, opacity=0.85))
    c.append(text(x2 + 18, y2 + 34, "UDP :9999", 34, 800, "#FFFFFF", lh=44, ls=-1))
    c.append(text(x2 + 18, y2 + 76, "a restricted service", 14, 600, "#FFFFFF", lh=20, opacity=0.85))
    c.append(circle(px + pwid + 27, y2 + 52, 20, "#FFFFFF", INK, 3) + text(px + pwid + 27, y2 + 32, "≠", 28, 800, INK, lh=40, anchor="middle"))
    c.append(text(px, y2 + 110, "Example from the kernel developers' patch note (Debian tracker)", 12, 500, INK, lh=18, opacity=0.55))
    # S3 fixed in
    fy = 524
    c.append(text(px, fy, "3  FIXED IN KERNEL", 15, 800, INK, lh=22, ls=2.5, opacity=0.6))
    vers = ["5.10.275", "5.15.226", "6.1.193", "6.6.163", "6.12.119", "6.18.65", "7.3.6", "7.4-rc1"]
    cwid = (pw - 3 * 10) / 4
    for i, v in enumerate(vers):
        xx = px + (i % 4) * (cwid + 10)
        yy = fy + 30 + (i // 4) * 46
        c.append(rect(xx, yy, cwid, 38, 19, "#FFFFFF" if i < 7 else INK, INK, 2.5))
        c.append(text(xx + cwid / 2, yy, v, 16, 800, INK if i < 7 else "#FFFFFF", lh=38, anchor="middle"))
    # tiles
    ty2 = 654
    tw = (pw - 12) / 2
    tiles = [("Jan 2006", ["introduced in 2.6.15,", "nearly 21 years ago"]), ("ANSSI", ["found by Jérémy Jean,", "Deputy Head, Crypto Lab"])]
    for i, (v, ls_) in enumerate(tiles):
        x = px + i * (tw + 12)
        c.append(rect(x, ty2, tw, 84, 16, SOFT, INK, 3))
        c.append(text(x + 16, ty2 + 8, v, 26, 800, RED if i == 0 else INK, lh=34, ls=-0.5))
        c.append(text(x + 16, ty2 + 42, ls_, 13, 600, INK, lh=18, opacity=0.8))
    c.append(rect(px, 748, pw, 62, 20, INK))
    c.append(text(px + pw / 2, 748, "Canonical rates it medium (6.9); Red Hat rates it critical (9.1)", 15, 700, "#FFFFFF", lh=62, anchor="middle"))
    b.append('<g id="Card / Main">' + "".join(c) + '</g>')
    return svg("".join(b), defs)


# =====================================================================
# g69  FLUX 3.1 IMAGE (Klein-blue poster, speed lanes, price coins, mask triptych)
# =====================================================================
def g69():
    BG, PINK, YEL, WH = "#1B3BFF", "#FF6EC7", "#FFE45E", "#FFFFFF"
    defs = rglow("g1", "#5E78FF", 0.9) + rglow("g2", "#FF6EC7", 0.45) + grad("gp", PINK, YEL, 0, 0, 1, 0)
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="2.2"/>' for x in range(30, W, 44) for y in range(30, H, 44))
    b = [rect(0, 0, W, H, 0, BG, name="BG"), '<circle cx="200" cy="140" r="560" fill="url(#g1)"/><circle cx="1500" cy="860" r="520" fill="url(#g2)"/>',
         f'<g fill="{WH}" fill-opacity="0.12">{dots}</g>']
    b.append(tag("AI NEWS  ·  DEC 3", "none", WH, YEL, WH, 3))
    hd, y = headline(["FLUX 3.1:", "an image in", "3 seconds."], 100, [WH, WH, "url(#gp)"], k=0.93)
    b.append(hd)
    sh, y = subhead(y + 24, ["Black Forest Labs adds mask edits,", "hex colours and box placement."], WH, 28, 38, 0.9)
    b.append(sh)
    b.append(callout(y + 14, "Speed and Elo claims are BFL's own.", "Ranked by Artificial Analysis.", "none", WH, WH, YEL, 640, 3))
    b.append(footer("Sources: Black Forest Labs, Artificial Analysis, fal, Superpower Daily", BG, WH, 0.85))
    cx, cw = 860, 644
    px, pw = cx + 34, cw - 68
    c = [rect(cx, 92, cw, 752, 36, WH, WH, 2, opacity=0.1, so=0.55, name="Card")]
    c.append(text(px, 112, "FLUX 3.1 IMAGE", 24, 800, WH, lh=40, ls=5))
    c.append(rect(cx + cw - 34 - 142, 112, 142, 40, 20, YEL) + text(cx + cw - 34 - 71, 112, "API + free studio", 14, 800, INK, lh=40, anchor="middle"))
    # A lollipop lanes
    c.append(text(px, 166, "SECONDS PER 1 MEGAPIXEL IMAGE", 15, 800, WH, lh=22, ls=2.5, opacity=0.7))
    ay = 194
    c.append(rect(px, ay, pw, 192, 20, WH, WH, 1.5, opacity=0.08, so=0.4))
    ax0, ax1 = px + 164, px + pw - 30
    sc = (ax1 - ax0) / 5.0
    for s in range(0, 6):
        xx = ax0 + s * sc
        c.append(line(xx, ay + 18, xx, ay + 156, WH, 1, op=0.2, dash="3 5"))
        c.append(text(xx, ay + 160, f"{s}s", 12, 700, WH, lh=22, anchor="middle", opacity=0.7))
    lanes = [("Generate", "Fast", 2.7, YEL), ("Generate", "Quality", 3.2, PINK), ("Edit", "Fast", 4.0, YEL), ("Edit", "Quality", 4.5, PINK)]
    for i, (kind, mode, secs, col) in enumerate(lanes):
        yy = ay + 28 + i * 32
        c.append(text(px + 16, yy - 1, kind, 14, 700, WH, lh=18, opacity=0.9))
        c.append(text(px + 16 + 72, yy - 1, mode, 14, 800, col, lh=18))
        xe = ax0 + secs * sc
        c.append(line(ax0, yy + 8, xe, yy + 8, col, 4))
        c.append(circle(xe, yy + 8, 9, col, WH, 2.5))
        c.append(text(xe + 16, yy - 1, f"{secs}s", 15, 800, WH, lh=18))
    # B coins + C scale
    by = 404
    bw = (pw - 12) / 2
    c.append(rect(px, by, bw, 128, 20, WH, WH, 1.5, opacity=0.08, so=0.4))
    c.append(text(px + 16, by + 10, "PRICE PER IMAGE", 12, 800, WH, lh=18, ls=2, opacity=0.7))
    r1 = 26
    r2 = r1 * math.sqrt(2)
    c.append(circle(px + 16 + r2, by + 62, r1, YEL, WH, 2.5))
    c.append(circle(px + 16 + 2 * r2 + 22 + r2, by + 62, r2, PINK, WH, 2.5))
    c.append(text(px + 16 + r2, by + 64, "$0.015", 14, 800, INK, lh=28, anchor="middle")) if False else None
    c.append(text(px + 16 + r2, by + 100, "$0.015", 15, 800, WH, lh=20, anchor="middle"))
    c.append(text(px + 16 + 2 * r2 + 22 + r2, by + 100, "$0.030", 15, 800, WH, lh=20, anchor="middle"))
    c.append(text(px + 16 + r2, by + 50, "Fast", 12, 800, INK, lh=24, anchor="middle"))
    c.append(text(px + 16 + 2 * r2 + 22 + r2, by + 50, "Quality", 12, 800, INK, lh=24, anchor="middle"))
    x2 = px + bw + 12
    c.append(rect(x2, by, bw, 128, 20, WH, WH, 1.5, opacity=0.08, so=0.4))
    c.append(text(x2 + 16, by + 10, "BIGGER IMAGES", 12, 800, WH, lh=18, ls=2, opacity=0.7))
    c.append(text(x2 + 16, by + 36, "16x", 38, 800, YEL, lh=46, ls=-1))
    c.append(text(x2 + 108, by + 40, "the pixels", 14, 700, WH, lh=20))
    c.append(text(x2 + 16, by + 84, "<5x", 38, 800, PINK, lh=46, ls=-1))
    c.append(text(x2 + 108, by + 88, "the time (1 MP ~3 s,", 14, 700, WH, lh=20))
    c.append(text(x2 + 108, by + 106, "16 MP <15 s)", 14, 700, WH, lh=20))
    # D mask triptych
    dy = 548
    c.append(text(px, dy, "MASK EDIT: ONLY THE BRUSHED PIXELS CHANGE", 15, 800, WH, lh=22, ls=2.5, opacity=0.7))
    pa = dy + 30
    fw = (pw - 2 * 40) / 3
    labels = ["Input", "Mask", "Output"]
    for i in range(3):
        x = px + i * (fw + 40)
        bgc = ["#BFD0FF", "#0B1A8A", "#BFD0FF"][i]
        c.append(rect(x, pa, fw, 120, 16, bgc, WH, 2.5))
        for r in range(3):
            for k in range(4):
                sx = x + 16 + k * ((fw - 32) / 4)
                sy_ = pa + 16 + r * 30
                hit = (r == 0 and k == 3)
                if i == 1:
                    col = WH if hit else "#1B2FA8"
                elif i == 2:
                    col = YEL if hit else "#8FA8FF"
                else:
                    col = "#8FA8FF"
                c.append(rect(sx, sy_, (fw - 32) / 4 - 8, 22, 6, col))
        c.append(text(x + fw / 2, pa + 124, labels[i], 14, 800, WH, lh=22, anchor="middle"))
        if i < 2:
            c.append(path(f"M{x+fw+8} {pa+60}H{x+fw+30}", stroke=WH, sw=3) + arrowhead(x + fw + 32, pa + 60, 0, WH, 3, 9))
    c.append(text(px + pw / 2, pa + 146, "Illustrative, after BFL's 'make the seat bright yellow' example", 12, 500, WH, lh=18, anchor="middle", opacity=0.7))
    c.append(rect(px, 758, pw, 52, 18, YEL))
    c.append(text(px + pw / 2, 758, "Up to 10 references · weights licensable for fine-tuning", 16, 800, INK, lh=52, anchor="middle"))
    b.append('<g id="Card / Main">' + "".join(c) + '</g>')
    return svg("".join(b), defs)


# =====================================================================
# g70  NIXOS 26.11 (gruvbox warm dark, support-window Gantt)
# =====================================================================
def g70():
    BG, CR, OR, YL, AQ, BL, PANEL = "#282828", "#EBDBB2", "#FE8019", "#FABD2F", "#8EC07C", "#83A598", "#32302F"
    defs = rglow("g1", "#504945", 0.9) + rglow("g2", OR, 0.18)
    b = [rect(0, 0, W, H, 0, BG, name="BG"), '<circle cx="240" cy="120" r="520" fill="url(#g1)"/><circle cx="1500" cy="860" r="520" fill="url(#g2)"/>']
    b.append(tag("LINUX  ·  DEC 3", "#3C3836", CR, OR, CR, 2))
    hd, y = headline(["NixOS 26.11", "is out."], 108, [CR, OR], k=0.94)
    b.append(hd)
    sh, y = subhead(y + 24, ["Codename Zokor: GNOME 51, GCC 16,", "Nix 2.35 and boot counting."], CR, 29, 39, 0.85)
    b.append(sh)
    b.append(callout(y + 18, "26.05 stops getting security fixes", "after December 31, 2026.", "#32302F", OR, CR, YL, 640, 3))
    b.append(footer("Sources: NixOS blog (Dec 3), FOSS Linux, AlternativeTo", BG, CR, 0.7))
    cx, cw = 860, 644
    px, pw = cx + 34, cw - 68
    c = [rect(cx, 92, cw, 752, 28, PANEL, CR, 2, so=0.25, name="Card")]
    c.append(text(px, 112, "SUPPORT WINDOWS", 22, 800, CR, lh=40, ls=5))
    c.append(rect(cx + cw - 34 - 150, 112, 150, 40, 20, "none", AQ, 2) + text(cx + cw - 34 - 75, 112, "NixOS stable", 15, 800, AQ, lh=40, anchor="middle"))
    # Gantt
    d0, d1 = datetime.date(2026, 5, 1), datetime.date(2027, 8, 1)
    x0, x1 = px + 8, px + pw - 8
    sc = (x1 - x0) / (d1 - d0).days

    def X(d):
        return x0 + (d - d0).days * sc
    gy = 170
    c.append(rect(px, gy, pw, 238, 18, "#1D2021", CR, 1.5, so=0.2))
    months = [datetime.date(2026, m, 1) for m in range(5, 13)] + [datetime.date(2027, m, 1) for m in range(1, 9)]
    for i, m in enumerate(months):
        xx = X(m)
        c.append(line(xx, gy + 44, xx, gy + 222, CR, 1, op=0.12))
        if m.month in (5, 8, 11, 2) and m < datetime.date(2027, 8, 1):
            lab = m.strftime("%b") + (" '" + m.strftime("%y") if m.month == 5 else "")
            c.append(text(xx + 2, gy + 14, lab, 12, 700, CR, lh=18, opacity=0.7))
    # lanes
    def lane(yy, name, sub, d_a, d_b, col, fuzzy=False, ghost=False, endlab=None):
        xa, xb = X(d_a), X(d_b)
        if ghost:
            c.append(text(xb, yy - 2, name + "  ·  " + sub, 14, 800, col, lh=20, anchor="end"))
        else:
            c.append(text(max(xa, px + 12), yy - 2, name, 15, 800, col, lh=20))
            c.append(text(max(xa, px + 12) + len(name) * 8.6 + 10, yy - 2, sub, 12, 500, CR, lh=20, opacity=0.65))
        if ghost:
            c.append(rect(xa, yy + 22, xb - xa, 30, 15, "none", col, 2, dash="6 6", so=0.8))
        else:
            c.append(rect(xa, yy + 22, xb - xa, 30, 15, col))
            if fuzzy:
                c.append(rect(xa, yy + 22, 26, 30, 15, BG, opacity=0.35))
        if endlab:
            c.append(text(xb - 10, yy + 22, endlab, 12, 800, BG, lh=30, anchor="end"))
    lane(gy + 52, "26.05 Yarara", "deprecated", datetime.date(2026, 5, 1), datetime.date(2026, 12, 31), "#D3869B", fuzzy=True, endlab="EOL Dec 31")
    lane(gy + 110, "26.11 Zokor", "7 months of fixes", datetime.date(2026, 12, 3), datetime.date(2027, 6, 30), AQ, endlab="to Jun 30, 2027")
    lane(gy + 168, "27.05 Axolotl", "next", datetime.date(2027, 5, 15), datetime.date(2027, 8, 1), YL, ghost=True)
    tx = X(datetime.date(2026, 12, 3))
    c.append(line(tx, gy + 30, tx, gy + 226, OR, 2.5, dash="5 4"))
    c.append(rect(tx - 34, gy + 150, 68, 22, 11, OR) + text(tx, gy + 150, "TODAY", 12, 800, BG, lh=22, anchor="middle"))
    c.append(text(px + 14, gy + 212, "26.05 start is approximate (May)", 11, 500, CR, lh=14, opacity=0.45))
    # feature tiles
    fy = 426
    c.append(text(px, fy, "WHAT'S IN THE BOX", 14, 800, CR, lh=20, ls=2.5, opacity=0.6))
    feats = [("GNOME 51", "desktop refresh", BL), ("GCC 16", "LLVM stays at 21", YL), ("Nix 2.35", "package manager", AQ),
             ("PostgreSQL 18", "default, new installs", OR), ("ML-DSA-44 + Ed25519", "hybrid SSH host key", "#D3869B"), ("Boot counting", "systemd-boot option", BL)]
    tw = (pw - 20) / 3
    for i, (a, s_, col) in enumerate(feats):
        x = px + (i % 3) * (tw + 10)
        yy = fy + 26 + (i // 3) * 76
        c.append(rect(x, yy, tw, 66, 14, "#3C3836", col, 2, so=0.8))
        c.append(rect(x + 12, yy + 12, 4, 42, 2, col))
        sz = 15 if len(a) < 14 else 12
        c.append(text(x + 24, yy + 8, a, sz, 800, CR, lh=24))
        c.append(text(x + 24, yy + 34, s_, 11.5, 500, CR, lh=20, opacity=0.65))
    # stats row
    sy = fy + 26 + 2 * 76 + 6
    stats = [("73,910", "commits"), ("3,348", "contributors"), ("8,486", "new packages")]
    for i, (v, l_) in enumerate(stats):
        x = px + i * (tw + 10)
        c.append(text(x, sy, v, 30, 800, YL if i == 0 else (OR if i == 1 else AQ), lh=40, ls=-1))
        c.append(text(x, sy + 36, l_, 13, 600, CR, lh=20, opacity=0.7))
    # terminal
    ty = 676
    c.append(rect(px, ty, pw, 134, 16, "#1D2021", CR, 1.5, so=0.25))
    for i, col in enumerate(["#FB4934", YL, AQ]):
        c.append(circle(px + 22 + i * 20, ty + 20, 6, col))
    c.append(text(px + pw - 16, ty + 8, "before you switch", 12, 700, CR, lh=24, anchor="end", opacity=0.55))
    c.append(mono(px + 18, ty + 38, [("$ ", "#928374"), ("nixos-rebuild ", AQ), ("test", YL)], 16, 26))
    c.append(text(px + 18, ty + 62, "# activates the new generation, not the boot default", 12, 500, "#928374", lh=20))
    c.append(mono(px + 18, ty + 86, [("$ ", "#928374"), ("nixos-rebuild ", AQ), ("switch --rollback", OR)], 16, 26))
    c.append(text(px + 18, ty + 110, "# back to the previous generation", 12, 500, "#928374", lh=20))
    b.append('<g id="Card / Main">' + "".join(c) + '</g>')
    return svg("".join(b), defs)


GRAPHICS = {
    "68-linux-conntrack-ipv6-firewall-bypass": g68,
    "69-flux-3-1-image": g69,
    "70-nixos-26-11-zokor": g70,
}

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "out14"
    os.makedirs(out, exist_ok=True)
    for name, fn in GRAPHICS.items():
        with open(os.path.join(out, name + ".svg"), "w") as f:
            f.write(fn())
        print("wrote", name)
