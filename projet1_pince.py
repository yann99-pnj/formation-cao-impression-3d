"""Projet 1 : une pince de robot pour un petit servomoteur. Deux doigts engrenés, une base, un seul servo."""
import math, cadquery as cq; from rendu import image, A, B, C, G
M, Z, EP = 2.0, 16, 6.                                   # module, dents, épaisseur (mm)
SERVO = (22.8, 12.2, 27.5)                               # corps d'un servo de 9 g : MESURE LE TIEN
E = M * Z                                                # entraxe : les deux engrenages roulent l'un sur l'autre
def developpante(rb, t): return rb * (math.cos(t) + t * math.sin(t)), rb * (math.sin(t) - t * math.cos(t))
def denture(m, z, ep, jeu=.15, alpha=20):
    """Roue droite à développante. jeu : amincissement de chaque dent, pour l'impression."""
    a = math.radians(alpha); rp, rb, ra, rf = m * z / 2, m * z / 2 * math.cos(a), m * z / 2 + m, m * z / 2 - 1.25 * m; demi = math.pi / 2 / z + math.tan(a) - a - jeu / 2 / rp; tm = math.sqrt((ra / rb) ** 2 - 1); P = []
    for k in range(z):
        c = 2 * math.pi * k / z; F = [developpante(rb, tm * i / 8) for i in range(9)]; F = ([(rf, 0.)] if rf < rb else []) + F
        rot = lambda x, y, u: (x * math.cos(u) - y * math.sin(u), x * math.sin(u) + y * math.cos(u)); P += [rot(x, y, c - demi) for x, y in F] + [rot(x, -y, c + demi) for x, y in reversed(F)]
    return cq.Workplane("XY").polyline(P).close().extrude(ep)
def doigt(cote):
    """cote : +1 à droite, -1 à gauche. Le doigt part vers le haut (y)."""
    d = denture(M, Z, EP)
    if cote < 0: d = d.rotate((0, 0, 0), (0, 0, 1), 180 / Z)
    s = -cote; bras = cq.Workplane("XY").polyline([(cote * 13, 6), (cote * 13, 34), (s * (E / 2 - 4), 58), (s * (E / 2 - 4), 78), (s * (E / 2 - 1), 78), (s * (E / 2 - 1), 50), (cote * 3, 28), (cote * 3, 6)]).close().extrude(EP)
    d = d.union(bras.cut(cq.Workplane("XY").circle(M * Z / 2 - 3).extrude(EP)).intersect(cq.Workplane("XY").rect(200, 200).extrude(EP)))
    for y in (56, 62, 68, 74): d = d.cut(cq.Workplane("XY").center(s * (E / 2 - 1), y).circle(.8).extrude(EP))        # stries : le doigt accroche mieux
    return d.cut(cq.Workplane("XY").circle(2.15 if cote < 0 else 2.4).extrude(EP))          # trou de l'axe ou du servo
def base():
    p = cq.Workplane("XY").center(E / 2, 0).rect(E + 44, 40).extrude(4).edges("|Z").fillet(6)
    p = p.cut(cq.Workplane("XY").center(E + 5.5, 0).rect(SERVO[0] + .4, SERVO[1] + .4).extrude(4)).cut(cq.Workplane("XY").pushPoints([(E + 5.5 - 14, 0), (E + 5.5 + 14, 0)]).circle(.9).extrude(4))
    return p.union(cq.Workplane("XY").circle(5).extrude(5)).cut(cq.Workplane("XY").circle(1.7).extrude(5)).cut(cq.Workplane("XY").pushPoints([(-14, 14), (-14, -14), (14, 14), (14, -14)]).circle(1.7).extrude(4))
def assembler(ang):
    """Le servo tourne le doigt droit de ang degrés ; l'autre suit, en sens inverse."""
    g = doigt(-1).rotate((0, 0, 0), (0, 0, 1), ang).translate((0, 0, 5.4)); d = doigt(1).rotate((0, 0, 0), (0, 0, 1), -ang).translate((E, 0, 5.4)); return g, d
if __name__ == "__main__":
    P = {"base": base(), "doigt_gauche": doigt(-1), "doigt_droit": doigt(1)}; tot = 0
    for n, p in P.items(): b = p.val().BoundingBox(); m = p.val().Volume() / 1e3 * 1.24; tot += m; print(f"{n:13s} {b.xlen:5.1f} x {b.ylen:4.1f} x {b.zlen:3.1f} mm  {m:4.1f} g  d'un seul bloc : {len(p.solids().vals()) == 1}  valide : {p.val().isValid()}"); cq.exporters.export(p, f"pince_{n}.stl", tolerance=.03, angularTolerance=.15)
    print(f"total {tot:.0f} g\n\nles pièces se touchent-elles là où elles ne doivent pas ?")
    for a in (0, 5, 10, 20, 30, 40, 50):
        g, d = assembler(a); v = g.intersect(d); vol = sum(s.Volume() for s in v.solids().vals()); r = math.radians(a); ouv = E - 2 * ((E / 2 - 1) * math.cos(r) - 68 * math.sin(r)); print(f"  servo {a:2d}° : écart des doigts {ouv:5.1f} mm, volume en commun {vol:.3f} mm³")
    c, lev = .16 * .5, .068; print(f"\nservo de 1,6 kg.cm (0,16 N.m) utilisé à 50 %, partagé entre deux doigts de {lev * 1000:.0f} mm : {c / 2 / lev:.2f} N par doigt\nmasse tenue par frottement (mu 0,5, marge 2) : {2 * .5 * c / 2 / lev / 9.81 / 2 * 1000:.0f} g")
    S = cq.Workplane("XY").box(SERVO[0], SERVO[1], SERVO[2]).translate((E + 5.5, 0, 4 - SERVO[2] / 2)); V = []
    for a in (0, 30): g, d = assembler(a); V.append([(base(), G), (g, A), (d, B), (S, "#5b6b7a")])
    image("pince.png", V, ["fermée", "ouverte de 30°"], 520)
