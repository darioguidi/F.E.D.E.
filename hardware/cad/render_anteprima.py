# F.E.D.E. - anteprima PNG del telaio (docs/anteprima_frontale.png) dai file STEP in hardware/step.
# Render software con z-buffer (numpy): niente triangoli disegnati nell'ordine sbagliato.
# Uso:  python hardware/cad/render_anteprima.py
import math, os
import numpy as np
import cadquery as cq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
STEP = os.path.join(ROOT, "hardware", "step")
OUT = os.path.join(ROOT, "docs", "anteprima_frontale.png")

PARTS = [("FEDE_blocco1_base.step", "#e0b000"), ("FEDE_blocco2_testa.step", "#f5c518"), ("FEDE_tettuccio.step", "#d9a400")]
SIZE, SS = (1000, 900), 2            # immagine finale e sovracampionamento (antialias)
ELEV, AZIM = 18.0, 205.0             # vista da davanti a sinistra, un po' dall'alto
LIGHT = np.array([-0.6, -0.5, 0.65])


def mesh(fn):
    sh = cq.importers.importStep(os.path.join(STEP, fn)).val()
    vs, tris = sh.tessellate(0.1, 0.2)
    return np.array([(p.x, p.y, p.z) for p in vs]), np.array(tris)


def main():
    e, a = math.radians(ELEV), math.radians(AZIM)
    d = np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])   # verso la camera
    right = np.cross([0, 0, 1], d); right /= np.linalg.norm(right)
    up = np.cross(d, right)
    light = LIGHT / np.linalg.norm(LIGHT)

    data = []
    for fn, col in PARTS:
        v, t = mesh(fn)
        data.append((v, t, np.array(matplotlib.colors.to_rgb(col))))
    allv = np.vstack([v for v, _, _ in data])
    sx, sy = allv @ right, allv @ up
    W, H = SIZE[0] * SS, SIZE[1] * SS
    scale = 0.8 * min(W / np.ptp(sx), H / np.ptp(sy))
    cx, cy = (sx.max() + sx.min()) / 2, (sy.max() + sy.min()) / 2

    img = np.ones((H, W, 3))
    zbuf = np.full((H, W), -np.inf)
    for v, t, col in data:
        px = (v @ right - cx) * scale + W / 2
        py = H / 2 - (v @ up - cy) * scale
        pz = v @ d
        p0, p1, p2 = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
        n = np.cross(p1 - p0, p2 - p0)
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        n[(n @ d) < 0] *= -1                                     # faccia rivolta alla camera
        shade = 0.35 + 0.5 * np.clip(n @ light, 0, 1) + 0.15 * np.clip(n @ d, 0, 1)
        for i, (i0, i1, i2) in enumerate(t):
            xs, ys, zs = px[[i0, i1, i2]], py[[i0, i1, i2]], pz[[i0, i1, i2]]
            x0, x1 = max(int(xs.min()), 0), min(int(xs.max()) + 1, W - 1)
            y0, y1 = max(int(ys.min()), 0), min(int(ys.max()) + 1, H - 1)
            if x1 < x0 or y1 < y0:
                continue
            den = (ys[1] - ys[2]) * (xs[0] - xs[2]) + (xs[2] - xs[1]) * (ys[0] - ys[2])
            if abs(den) < 1e-9:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            w0 = ((ys[1] - ys[2]) * (gx - xs[2]) + (xs[2] - xs[1]) * (gy - ys[2])) / den
            w1 = ((ys[2] - ys[0]) * (gx - xs[2]) + (xs[0] - xs[2]) * (gy - ys[2])) / den
            w2 = 1 - w0 - w1
            m = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
            if not m.any():
                continue
            z = w0 * zs[0] + w1 * zs[1] + w2 * zs[2]
            zb = zbuf[y0:y1 + 1, x0:x1 + 1]
            m &= z > zb
            zb[m] = z[m]
            img[y0:y1 + 1, x0:x1 + 1][m] = np.clip(col * shade[i], 0, 1)

    # contorni: salti di profondita'
    zf = np.where(np.isinf(zbuf), zbuf[~np.isinf(zbuf)].min() - 50, zbuf)
    edge = np.zeros_like(zf, dtype=bool)
    edge[:, 1:] |= np.abs(np.diff(zf, axis=1)) > 1.5
    edge[1:, :] |= np.abs(np.diff(zf, axis=0)) > 1.5
    img[edge] *= 0.35

    img = img.reshape(SIZE[1], SS, SIZE[0], SS, 3).mean(axis=(1, 3))
    plt.imsave(OUT, img)
    print("ok", OUT)


if __name__ == "__main__":
    main()
