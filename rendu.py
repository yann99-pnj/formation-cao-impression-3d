"""Dessiner une ou plusieurs pièces en image, sans logiciel de CAO : un petit moteur 3D à tampon de profondeur."""
import numpy as np; from PIL import Image, ImageDraw, ImageFont
def police(n):
    for f in ("DejaVuSans.ttf", "Arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf"):
        try: return ImageFont.truetype(f, n)
        except OSError: pass
    return ImageFont.load_default(n)
def triangles(solide, tol=.05, ang=.2): v, t = solide.val().tessellate(tol, ang); return np.array([p.toTuple() for p in v])[np.array(t)]
def dessiner(pieces, taille=420, vue=(28, -55), sur=2):
    """Pour chaque pixel, on garde le triangle le plus proche de l'œil."""
    W = taille * sur; e, a = np.radians(vue); reg = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)]); X = np.array([-np.sin(a), np.cos(a), 0]); Y = np.cross(reg, X); L = reg * .55 + X * -.35 + Y * .75; L /= np.linalg.norm(L)
    T, C = [], []
    for s, c in pieces: t = s if isinstance(s, np.ndarray) else triangles(s); T.append(t); C += [[int(c[k:k + 2], 16) for k in (1, 3, 5)]] * len(t)
    T, C = np.concatenate(T), np.array(C, float); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    P = np.stack([T @ X, -(T @ Y), T @ reg], -1); lo, hi = P[..., :2].min((0, 1)), P[..., :2].max((0, 1)); P[..., :2] = (P[..., :2] - (lo + hi) / 2) * (.9 * W / (hi - lo).max()) + W / 2
    img = np.full((W, W, 3), 255.); prof = np.full((W, W), -1e9); teinte = np.clip(C * (.38 + .62 * np.clip(n @ L, 0, 1))[:, None], 0, 255)
    for p, c, m in zip(P, teinte, n @ reg):
        if m <= 0: continue                              # le triangle nous tourne le dos
        x0, y0 = np.maximum(np.floor(p[:, :2].min(0)).astype(int), 0); x1, y1 = np.minimum(np.ceil(p[:, :2].max(0)).astype(int) + 1, W); (ax, ay, az), (bx, by, bz), (cx, cy, cz) = p; d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(d) < 1e-9: continue
        yy, xx = np.mgrid[y0:y1, x0:x1] + .5; u = ((by - cy) * (xx - cx) + (cx - bx) * (yy - cy)) / d; v = ((cy - ay) * (xx - cx) + (ax - cx) * (yy - cy)) / d; w = 1 - u - v; z = u * az + v * bz + w * cz; ok = (u > -1e-3) & (v > -1e-3) & (w > -1e-3) & (z > prof[y0:y1, x0:x1])
        prof[y0:y1, x0:x1][ok] = z[ok]; img[y0:y1, x0:x1][ok] = c
    return Image.fromarray(img.astype(np.uint8)).resize((taille, taille), Image.LANCZOS)
def image(nom, vues, titres=None, taille=420, vue=(28, -55)):
    """vues : une liste de listes (pièce, couleur)."""
    R = [dessiner(v, taille, vue) for v in vues]; lig = np.where(np.min([np.array(r).min((1, 2)) for r in R], 0) < 250)[0]; h0, h1 = max(lig[0] - 8, 0), lig[-1] + 9      # sans les bandes vides
    I = Image.new("RGB", (taille * len(vues), h1 - h0 + 34), "white"); d = ImageDraw.Draw(I)
    for i, r in enumerate(R):
        I.paste(r.crop((0, h0, taille, h1)), (i * taille, 34))
        if titres: d.text((i * taille + taille / 2, 6), titres[i], fill="black", anchor="ma", font=police(18))
    I.quantize(220).save(nom)
A, B, C, G = "#ff9d5c", "#4aa3df", "#f2c94c", "#b9c0c7"
