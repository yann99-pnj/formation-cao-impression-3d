"""Projet 2 : un trancheur complet, du fichier STL au G-code."""
import struct, math, sys, numpy as np; from shapely.geometry import LineString, MultiLineString, Polygon, box; from shapely.ops import unary_union, polygonize; from shapely import affinity
COUCHE, LARG, PAROIS, PLEINES, REMPL, FIL = .2, .45, 3, 4, .15, 1.75        # mm ; couches pleines en haut et en bas ; taux ; diamètre du fil
VP, VR, VD, ACC = 50., 80., 150., 1500.                                      # vitesses : paroi, remplissage, déplacement (mm/s) ; accélération
AIRE = LARG * COUCHE - COUCHE ** 2 * (1 - math.pi / 4)
def lire(f): d = open(f, "rb").read(); n = struct.unpack("<I", d[80:84])[0]; T = np.frombuffer(d[84:], np.dtype([("n", "<3f4"), ("t", "<(3,3)f4"), ("a", "<u2")]), n)["t"].astype(float); return T - [*(T.reshape(-1, 3).min(0) + T.reshape(-1, 3).max(0))[:2] / 2 - 100, T[..., 2].min()]     # au centre d'un plateau de 200 mm
def tranche(T, z):
    """Chaque triangle coupé par le plan donne un segment ; bout à bout, ils forment les contours."""
    S = []
    for t in T[(T[..., 2].min(1) < z) & (T[..., 2].max(1) > z)]:
        P = [a + (z - a[2]) / (b[2] - a[2]) * (b - a) for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])) if (a[2] - z) * (b[2] - z) < 0]; p, q = np.round(P[0][:2], 3), np.round(P[1][:2], 3)
        if (p != q).any(): S.append(LineString([p, q]))
    A = sorted(polygonize(unary_union(S)), key=lambda p: -p.area); R = Polygon()
    for a in A: a = Polygon(a.exterior); R = R.symmetric_difference(a)       # un contour dans un contour : c'est un trou
    return R.buffer(0)
def lignes(P, pas, angle):
    if P.is_empty: return []
    c = (100, 100); Q = affinity.rotate(P, -angle, c); x0, y0, x1, y1 = Q.bounds; k0 = math.floor(y0 / pas); H = MultiLineString([[(x0 - 1, k * pas), (x1 + 1, k * pas)] for k in range(k0, int(y1 / pas) + 2)]).intersection(Q); G = [affinity.rotate(g, angle, c) for g in getattr(H, "geoms", [H]) if g.length > .8]; return [list(g.coords)[::(-1) ** i] for i, g in enumerate(G)]
polys = lambda g: [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon" and p.area > .05]
def trancher(T):
    n = round(T[..., 2].max() / COUCHE); C = [tranche(T, (k + .5) * COUCHE) for k in range(n)]; R = []
    for k in range(n):
        ch = []
        for i in range(PAROIS):
            for p in polys(C[k].buffer(-LARG * (i + .5))): ch += [("paroi", list(r.coords)) for r in (p.exterior, *p.interiors)]
        coeur = C[k].buffer(-LARG * (PAROIS - .1)); couvert = coeur
        for j in [*range(1, PLEINES), *range(-PLEINES + 1, 0)]: couvert = couvert.intersection(C[k + j]) if 0 <= k + j < n else Polygon()      # matière sur 3 couches dessus et dessous ?
        plein = coeur.difference(couvert).buffer(-.05).buffer(.05); ch += [("plein", l) for l in lignes(plein, LARG, 45 if k % 2 else -45)]; ch += [("remplissage", l) for l in lignes(couvert, LARG / REMPL * 2, 45)] + [("remplissage", l) for l in lignes(couvert, LARG / REMPL * 2, -45)]; R.append(ch)
    return C, R
def duree(d, v): return d / v + v / ACC if d > v * v / ACC else 2 * math.sqrt(d / ACC)
def gcode(R, f):
    E, t, pos, L = 0., 0., np.array([0., 0.]), ["G21 ; millimetres", "G90 ; positions absolues", "M82 ; fil en absolu", "M140 S60", "M104 S205", "G28 ; origine", "M190 S60", "M109 S205", "G92 E0"]; G = {}
    for k, ch in enumerate(R):
        L.append(f"; couche {k + 1}\nG1 Z{(k + 1) * COUCHE:.2f} F600")
        for typ, P in ch:
            v = 20. if k == 0 else VP if typ == "paroi" else VR; a = np.array(P[0]); d = np.hypot(*(a - pos)); ret = d > 4
            if ret: L.append(f"G1 E{E - .8:.4f} F2400")                     # on retire un peu de fil avant un long trajet : moins de cheveux
            L.append(f"G0 X{a[0]:.3f} Y{a[1]:.3f} F{VD * 60:.0f}"); t += duree(d, VD)
            if ret: L.append(f"G1 E{E:.4f} F2400"); t += .04
            for q in P[1:]: q = np.array(q); d = np.hypot(*(q - a)); E += d * AIRE / (math.pi * FIL ** 2 / 4); G[typ] = G.get(typ, 0) + d * AIRE; t += duree(d, v) if d > 3 else d / v; L.append(f"G1 X{q[0]:.3f} Y{q[1]:.3f} E{E:.4f} F{v * 60:.0f}"); a = q
            pos = a
    L += ["M104 S0", "M140 S0", "G91", "G1 Z10 F600", "M84"]; open(f, "w").write("\n".join(L)); return E, t, G, len(L)
def dessin(C, R, choix, nom):
    from PIL import Image, ImageDraw; from rendu import police
    X = [c.bounds for c in C if not c.is_empty]; x0, y0, x1, y1 = min(b[0] for b in X), min(b[1] for b in X), max(b[2] for b in X), max(b[3] for b in X); s, W = 1100 / 2 / (x1 - x0 + 4), 420; H = int((y1 - y0 + 4) * s) + 34; I = Image.new("RGB", (int((x1 - x0 + 4) * s) * len(choix), H), "white"); d = ImageDraw.Draw(I)
    for i, k in enumerate(choix):
        o = i * int((x1 - x0 + 4) * s); d.text((o + (x1 - x0 + 4) * s / 2, 6), f"couche {k + 1}", fill="black", anchor="ma", font=police(18))
        for typ, P in sorted(R[k], key=lambda c: c[0] != "remplissage"): d.line([(o + (x - x0 + 2) * s, H - (y - y0 + 2) * s) for x, y in P], fill={"paroi": "#e8703a", "plein": "#4aa3df", "remplissage": "#9aa3ab"}[typ], width=max(1, int(LARG * s * .8)), joint="curve")
    I.quantize(64).save(nom)
if __name__ == "__main__":
    f = sys.argv[1] if len(sys.argv) > 1 else "equerre.stl"; T = lire(f); C, R = trancher(T); E, t, G, n = gcode(R, f.replace(".stl", ".gcode")); V = np.einsum("ij,ij->", T[:, 0], np.cross(T[:, 1], T[:, 2])) / 6
    print(f"{f} : {len(R)} couches, {sum(map(len, R))} chemins, {n} lignes de G-code"); print(f"volume de la pièce {V / 1e3:.2f} cm³ ; somme des tranches {sum(c.area for c in C) * COUCHE / 1e3:.2f} cm³"); tot = sum(G.values()); print("plastique déposé " + ", ".join(f"{k} {v / 1e3:.2f}" for k, v in G.items()) + f" = {tot / 1e3:.2f} cm³, soit {tot / 1e3 * 1.24:.1f} g et {E / 1e3:.2f} m de fil"); print(f"durée estimée : {t / 3600:.0f} h {t % 3600 / 60:02.0f} min" if t > 3600 else f"durée estimée : {t / 60:.0f} min")
    if f == "equerre.stl": dessin(C, R, (2, 12), "couches.png")
    print("extrait :"); L = open(f.replace(".stl", ".gcode")).read().split("\n"); print("  " + "\n  ".join(L[9:17]))
