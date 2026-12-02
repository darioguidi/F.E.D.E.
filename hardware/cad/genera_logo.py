# F.E.D.E. - genera docs/logo.svg (tema chiaro) e docs/logo-dark.svg (tema scuro) con il robottino ricavato dalla forma esterna del telaio
# (stesse quote e raccordi di fede_telaio.py, senza aperture interne), proiettato e ombreggiato in vettoriale.
# Uso:  python hardware/cad/genera_logo.py
import math, os, sys
import numpy as np
import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from misure import CS_H

DOCS = os.path.join(os.path.dirname(os.path.dirname(HERE)), "docs")

# --- quote del telaio (come in fede_telaio.py) ---
W, D, T = 135.0, 108.0, 2.5
B1_BOT, B1_TOP, B2_FLOOR = CS_H, 51.0, 54.0
PL, ANG = 64.0, 15.0
RF, RB, RT = 10.0, 5.0, 2.5
a = math.radians(ANG); s, c = math.sin(a), math.cos(a)
ZTOP = B2_FLOOR + PL * c
XTOP = PL * s
G0 = W / 2 - (21 + 1 + 77.1 + 4.6) / 2
RD_V = G0 + 10.5
DSP_V = G0 + 21 + 1 + 2.3 + 77.1 / 2
WIN_U = (13.0, 51.0)

# --- proiezione obliqua: w = verso destra di chi guarda (W - y), d = profondita' (x), h = altezza ---
K, X0, Y0, DX, DY = 1.15, 10.0, 178.0, 0.35, 0.20
CAM = np.array([-1.0, -DX, DY]); CAM /= np.linalg.norm(CAM)          # verso chi guarda (coordinate x, y, z)
LIGHT = np.array([-0.75, 0.25, 0.85]); LIGHT /= np.linalg.norm(LIGHT)


def proj(p):
    x, y, z = p
    return X0 + K * (W - y) + K * DX * x, Y0 - K * (z - B1_BOT) - K * DY * x


def rbox(x0, x1, y0, y1, z0, z1, r):
    return (cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False)
            .translate((x0, y0, z0)).edges("|Z").fillet(r))


def head():
    prof = [(0, B2_FLOOR), (D, B2_FLOOR), (D, ZTOP), (XTOP, ZTOP)]
    body = cq.Workplane("XZ").polyline(prof).close().extrude(-W)
    sel = [e for e in body.edges().vals()
           if abs(e.startPoint().y - e.endPoint().y) < 1e-6 and abs(e.startPoint().z - e.endPoint().z) > 1]
    body = body.newObject(sel).fillet(RF)
    return body.union(rbox(0, D, 0, W, B1_TOP, B2_FLOOR, RF))


PIECES = [
    ("base", rbox(0, D, 0, W, B1_BOT, B1_TOP, RF).faces("<Z").edges().chamfer(1.5), "#eaa900"),
    ("testa", head(), "#f7c21a"),
    ("tettuccio", rbox(XTOP, D, 0, W, ZTOP, ZTOP + 3, RF).faces(">Z").edges().fillet(RT), "#ffd23c"),
]


def shade(hexcol, k):
    rgb = np.array([int(hexcol[i:i + 2], 16) for i in (1, 3, 5)]) / 255
    rgb = np.clip(rgb * k, 0, 1)
    return "#%02x%02x%02x" % tuple(int(round(v * 255)) for v in rgb)


def piece_svg(shape, col):
    out = []
    for f in shape.val().Faces():
        if f.geomType() == "PLANE":                  # faccia piana: un solo poligono dal contorno
            nv = f.normalAt()
            n = np.array([nv.x, nv.y, nv.z])
            if n @ CAM <= 1e-4:
                continue
            wire = f.outerWire()
            pts = [wire.positionAt(i / 120) for i in range(120)]   # contorno in ordine
            fill = shade(col, 0.62 + 0.45 * max(0.0, n @ LIGHT))
            cen = np.mean([(p.x, p.y, p.z) for p in pts], axis=0)
            out.append((cen @ CAM, '<polygon points="%s" fill="%s" stroke="%s" stroke-width="0.35"/>'
                        % (" ".join("%.2f,%.2f" % proj((p.x, p.y, p.z)) for p in pts), fill, fill)))
            continue
        vs, tris = f.tessellate(0.4, 0.3)
        v = np.array([(p.x, p.y, p.z) for p in vs])
        for t in tris:
            p = v[list(t)]
            cen = p.mean(axis=0)
            nv = f.normalAt(cq.Vector(*cen))
            n = np.array([nv.x, nv.y, nv.z])
            if n @ CAM <= 1e-4:
                continue
            k = 0.62 + 0.45 * max(0.0, n @ LIGHT)
            q = [proj(pp) for pp in p]
            fill = shade(col, k)
            out.append((cen @ CAM, '<polygon points="%s" fill="%s" stroke="%s" stroke-width="0.35"/>'
                        % (" ".join("%.2f,%.2f" % xy for xy in q), fill, fill)))
    out.sort(key=lambda e: e[0])
    return [e[1] for e in out]


def seam(z, x0, r, inset=0.0):
    """Linea di giunzione visibile lungo il contorno (rettangolo raccordato) alla quota z."""
    pts = []
    corners = [((x0 + r, r), math.pi, 1.5 * math.pi), ((D - r, r), 1.5 * math.pi, 2 * math.pi),
               ((D - r, W - r), 0, 0.5 * math.pi), ((x0 + r, W - r), 0.5 * math.pi, math.pi)]
    for (cx, cy), a0, a1 in corners:
        for i in range(13):
            t = a0 + (a1 - a0) * i / 12
            nx, ny = math.cos(t), math.sin(t)
            pts.append(((cx + r * nx, cy + r * ny, z), np.array([nx, ny, 0.0])))
    vis = [proj(p) if n @ CAM > 0 else None for p, n in pts]
    segs, cur = [], []
    for q in vis + vis[:1]:
        if q is None:
            if len(cur) > 1:
                segs.append(cur)
            cur = []
        else:
            cur.append(q)
    if len(cur) > 1:
        segs.append(cur)
    return ['<polyline points="%s" fill="none" stroke="#b37f00" stroke-width="1.6" stroke-linecap="round"/>'
            % " ".join("%.2f,%.2f" % q for q in sg) for sg in segs]


def front_matrix():
    """Piano del frontale inclinato: locale (px = mm verso destra di chi guarda, py = -u mm lungo il pendio)."""
    return "matrix(%.4f 0 %.4f %.4f %.2f %.2f)" % (K, -K * DX * s, K * (c + DY * s), X0, Y0 - K * (B2_FLOOR - B1_BOT))


def roof_matrix():
    h = ZTOP + 3 - B1_BOT
    return "matrix(%.4f %.4f %.4f 0 %.2f %.2f)" % (K * DX, -K * DY, -K, X0 + K * W, Y0 - K * h)


def main():
    body = []
    for name, shp, col in PIECES:
        body.append(f"    <!-- {name} -->")
        body += ["    " + e for e in piece_svg(shp, col)]
    body += ["    " + e for e in seam(B1_TOP, 0, RF) + seam(ZTOP, XTOP, RF)]

    # feritoie del tettuccio (coordinate del modello x, y)
    vcx, vcy = (XTOP + D) / 2, W / 2
    holes = "".join('<circle cx="%.2f" cy="%.2f" r="1.3"/>' % (vcx + (i - 2.5) * 5, vcy + (j - 1.5) * 5)
                    for i in range(6) for j in range(4))
    body.append(f'    <g transform="{roof_matrix()}" fill="#b88a00" opacity="0.8">{holes}</g>')

    # display e radar nelle finestre del frontale (mm)
    dv0, dv1 = W - (DSP_V - 3.25 + 25), W - (DSP_V - 3.25 - 25)
    rv0, rv1 = W - (RD_V + 6.5), W - (RD_V - 6.5)
    u0, u1 = WIN_U
    ex = dv0 + 12
    face = f"""    <g transform="{front_matrix()}">
      <rect x="{dv0 - 1.5:.2f}" y="{-u1 - 1.5:.2f}" width="{dv1 - dv0 + 3:.2f}" height="{u1 - u0 + 3:.2f}" rx="2.5" fill="#0d0f17"/>
      <rect x="{dv0:.2f}" y="{-u1:.2f}" width="{dv1 - dv0:.2f}" height="{u1 - u0:.2f}" rx="2" fill="url(#gScreen)"/>
      <path d="M{dv0 + 3:.2f} {-u1 + 3:.2f} h10 l-7 16 h-3 z" fill="#ffffff" opacity="0.08"/>
      <g filter="url(#glow)">
        <rect x="{ex:.2f}" y="{-u1 + 8:.2f}" width="9.5" height="15.5" rx="4.75" fill="url(#gEye)"/>
        <rect x="{ex + 16.5:.2f}" y="{-u1 + 8:.2f}" width="9.5" height="15.5" rx="4.75" fill="url(#gEye)"/>
      </g>
      <circle cx="{ex + 5.9:.2f}" cy="{-u1 + 14:.2f}" r="2.8" fill="#12141f"/>
      <circle cx="{ex + 22.4:.2f}" cy="{-u1 + 14:.2f}" r="2.8" fill="#12141f"/>
      <circle cx="{ex + 6.9:.2f}" cy="{-u1 + 13:.2f}" r="0.95" fill="#fff"/>
      <circle cx="{ex + 23.4:.2f}" cy="{-u1 + 13:.2f}" r="0.95" fill="#fff"/>
      <path d="M{ex + 9.5:.2f} {-u0 - 9:.2f} q3.75 3.5 7.5 0" stroke="#bfe9ff" stroke-width="1.6" fill="none" stroke-linecap="round"/>
      <ellipse cx="{ex - 2.5:.2f}" cy="{-u0 - 8.5:.2f}" rx="3.5" ry="1.8" fill="#ff6f91" opacity="0.8"/>
      <ellipse cx="{ex + 28.5:.2f}" cy="{-u0 - 8.5:.2f}" rx="3.5" ry="1.8" fill="#ff6f91" opacity="0.8"/>
      <rect x="{rv0:.2f}" y="{-u1:.2f}" width="{rv1 - rv0:.2f}" height="{u1 - u0:.2f}" rx="1.5" fill="#1f6b2c"/>
      <rect x="{rv0 + 2:.2f}" y="{-u1 + 3:.2f}" width="9" height="8" rx="1" fill="#d9c27a"/>
      <rect x="{rv0 + 2:.2f}" y="{-u1 + 13:.2f}" width="9" height="8" rx="1" fill="#d9c27a"/>
      <rect x="{rv0 + 3.8:.2f}" y="{-u1 + 25:.2f}" width="5.4" height="5" rx="0.8" fill="#111"/>
      <circle cx="{rv0 + 6.5:.2f}" cy="{-u0 - 4:.2f}" r="1.3" fill="#7dff8a"/>
    </g>"""
    sx, sy = proj((D / 2, W / 2, B1_BOT))
    for fn, th in THEMES.items():
        svg = TEMPLATE.replace("{SHADOW}", '<ellipse cx="%.1f" cy="%.1f" rx="112" ry="11" fill="#000" opacity="%s" filter="url(#soft)"/>'
                               % (sx, sy + 14, th["SHO"])).replace("{BODY}", "\n".join(body)).replace("{FACE}", face)
        for k, v in th.items():
            svg = svg.replace("{%s}" % k, v)
        out = os.path.join(DOCS, fn)
        open(out, "w", encoding="utf-8", newline="\n").write(svg)
        print("ok", out, len(svg) // 1024, "KB")


# colori della scritta e dell'ombra per tema chiaro e scuro (sfondi GitHub: #ffffff e #0d1117)
THEMES = {
    "logo.svg": {"T0": "#2a2f4a", "T1": "#11131c", "TSH": "0.35", "SUB": "#5d6275", "SMALL": "#9aa0b2", "SHO": "0.18"},
    "logo-dark.svg": {"T0": "#ffffff", "T1": "#dde2ee", "TSH": "0.55", "SUB": "#c9d1d9", "SMALL": "#8b949e", "SHO": "0.55"},
}


TEMPLATE = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 632 230" width="632" height="230">
  <title>F.E.D.E. - robot da compagnia</title>
  <!-- generato da hardware/cad/genera_logo.py: non modificare a mano il robottino -->
  <defs>
    <radialGradient id="gScreen" cx="0.5" cy="0.35" r="0.8">
      <stop offset="0" stop-color="#2d3350"/>
      <stop offset="1" stop-color="#12141f"/>
    </radialGradient>
    <radialGradient id="gEye" cx="0.5" cy="0.4" r="0.6">
      <stop offset="0" stop-color="#ffffff"/>
      <stop offset="1" stop-color="#bfe9ff"/>
    </radialGradient>
    <radialGradient id="gHeart" cx="0.35" cy="0.3" r="0.8">
      <stop offset="0" stop-color="#ff8fa6"/>
      <stop offset="1" stop-color="#e8264f"/>
    </radialGradient>
    <linearGradient id="gText" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{T0}"/>
      <stop offset="1" stop-color="{T1}"/>
    </linearGradient>
    <linearGradient id="gSwoosh" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#f5c518"/>
      <stop offset="1" stop-color="#f5c518" stop-opacity="0"/>
    </linearGradient>
    <filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur stdDeviation="1.6" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="soft" x="-20%" y="-50%" width="140%" height="200%">
      <feGaussianBlur stdDeviation="4"/>
    </filter>
  </defs>

  <g transform="translate(18 8)">
    {SHADOW}
{BODY}
{FACE}
    <!-- onde del radar -->
    <g fill="none" stroke="#2e9e44" stroke-linecap="round" stroke-width="3">
      <path d="M218 82 Q225 95 218 108" opacity="0.85"/>
      <path d="M227 74 Q238 95 227 116" opacity="0.55"/>
      <path d="M236 66 Q251 95 236 124" opacity="0.3"/>
    </g>
    <!-- cuore con scintille -->
    <g transform="translate(200 6) rotate(12)">
      <path d="M0 8 C-4 -2 -18 0 -16 11 C-14 19 -5 24 0 30 C5 24 14 19 16 11 C18 0 4 -2 0 8 Z" fill="url(#gHeart)"/>
      <ellipse cx="-8" cy="6" rx="3.5" ry="2" fill="#fff" opacity="0.55" transform="rotate(-30 -8 6)"/>
    </g>
    <g fill="#f5c518">
      <path d="M228 20 l2 5 l5 2 l-5 2 l-2 5 l-2 -5 l-5 -2 l5 -2 z"/>
      <path d="M176 12 l1.4 3.5 l3.5 1.4 l-3.5 1.4 l-1.4 3.5 l-1.4 -3.5 l-3.5 -1.4 l3.5 -1.4 z"/>
    </g>
  </g>

  <g font-family="Verdana, 'DejaVu Sans', Arial, sans-serif">
    <text x="284" y="112" font-size="66" font-weight="bold" fill="#f5c518" opacity="{TSH}" letter-spacing="3" transform="translate(3 4)">F.E.D.E.</text>
    <text x="284" y="112" font-size="66" font-weight="bold" fill="url(#gText)" letter-spacing="3">F.E.D.E.</text>
    <rect x="286" y="126" width="330" height="6" rx="3" fill="url(#gSwoosh)"/>
    <text x="288" y="160" font-size="19" fill="{SUB}" letter-spacing="1.5">robot da compagnia</text>
    <text x="288" y="186" font-size="13" fill="{SMALL}" letter-spacing="1">ESP32  &#183;  stampa 3D  &#183;  open source</text>
  </g>
</svg>
"""

if __name__ == "__main__":
    main()
