"""Projet 3 : un réducteur imprimable 1:16, calculé, dessiné et vérifié dent par dent."""
import math, cadquery as cq; from rendu import image, A, B, C, G; from projet1_pince import denture
M, Z1, Z2, EP, JEU = 1.25, 12, 48, 8., .2; ENT = M * (Z1 + Z2) / 2
def conduite(m, z1, z2, a=20):
    """Nombre moyen de couples de dents en prise : il doit dépasser 1, sinon le mouvement s'interrompt."""
    a = math.radians(a); r = lambda z: m * z / 2; g = sum(math.sqrt((r(z) + m) ** 2 - (r(z) * math.cos(a)) ** 2) - r(z) * math.sin(a) for z in (z1, z2)); return g / (math.pi * m * math.cos(a))
def effort(couple, m, z, ep): F = 2 * couple * 1e3 / (m * z); return F, F / (ep * m * .32)      # N ; MPa à la racine (Lewis, facteur de forme moyen 0,32)
def roue(z, trou): return denture(M, z, EP, JEU).cut(cq.Workplane("XY").circle(trou).extrude(EP))
moteur = roue(Z1, 1.05)                                                                       # collé sur un axe de 2 mm
double = roue(Z2, 1.6).cut(cq.Workplane("XY").polarArray(M * Z2 / 4 + 1, 0, 360, 6).circle(4.6).extrude(EP)).union(roue(Z1, 1.6).translate((0, 0, EP)))
sortie = roue(Z2, 2.6).cut(cq.Workplane("XY").polarArray(M * Z2 / 4 + 1.5, 0, 360, 6).circle(5).extrude(EP))
COINS = [(-4, 22), (1.5 * ENT, 34), (108, 20), (108, -20), (1.5 * ENT, -34), (-4, -22)]                 # les colonnes passent à côté des roues
def flasque(colonnes, ep=3.):
    p = cq.Workplane("XY").polyline(COINS).close().offset2D(7).extrude(ep)
    if colonnes: p = p.union(cq.Workplane("XY").pushPoints(COINS).circle(4).extrude(ep + 2 * EP + 1.2))
    return p.cut(cq.Workplane("XY").pushPoints(COINS).circle(1.6).extrude(99)).cut(cq.Workplane("XY").circle(5).extrude(ep)).cut(cq.Workplane("XY").center(ENT, 0).circle(1.6).extrude(ep)).cut(cq.Workplane("XY").center(2 * ENT, 0).circle(4.1).extrude(ep))
def placer(ang):
    """ang : angle du pignon moteur. Les autres suivent, avec leur calage de départ."""
    d = 180 / Z2 * ((Z2 + 1) % 2); a2 = -ang * Z1 / Z2; a3 = -a2 * Z1 / Z2; m = moteur.rotate((0, 0, 0), (0, 0, 1), ang); r = double.rotate((0, 0, 0), (0, 0, 1), a2 + 180 + d).translate((ENT, 0, 0)); cal = (180 + d) * Z1 / Z2; s = sortie.rotate((0, 0, 0), (0, 0, 1), a3 - cal + 180 + d).translate((2 * ENT, 0, EP)); return m, r, s
commun = lambda a, b: sum(x.Volume() for x in a.intersect(b).solids().vals())
if __name__ == "__main__":
    print(f"module {M}, {Z1} et {Z2} dents : rapport par étage {Z2 // Z1}, total {(Z2 // Z1) ** 2}, entraxe {ENT} mm"); print(f"conduite : {conduite(M, Z1, Z2):.2f} (il faut plus de 1,2)"); print(f"petit nombre de dents : sous 17 dents à 20°, la théorie prévoit un pied creusé ; ici {Z1} dents, pied évidé tout droit")
    c = .02
    for n, z, k in (("pignon moteur", Z1, 1), ("grande roue 1", Z2, 4), ("pignon 2", Z1, 4), ("roue de sortie", Z2, 16)):
        q = c * k * (.9 ** (math.log(k, 4) if k > 1 else 0)); F, s = effort(q, M, z, EP); print(f"  {n:15s} couple {q:5.3f} N.m   effort sur la dent {F:5.1f} N   contrainte {s:4.1f} MPa   {'trop' if s > 15 else 'bien'}")
    print("un tour de dent complet du pignon, en huit positions : volume en commun (mm³)"); V = [placer(360 / Z1 * k / 8) for k in range(8)]; print("  étage 1 :", *[f"{commun(m, r):.2f}" for m, r, s in V]); print("  étage 2 :", *[f"{commun(r, s):.2f}" for m, r, s in V])
    m, r, s = V[0]; t = 0; print("jeu : on tourne la sortie, le reste bloqué, jusqu'au contact")
    while commun(r, s.rotate((2 * ENT, 0, 0), (2 * ENT, 0, 1), t)) < .02 and t < 3: t += .05
    u = 0
    while commun(r, s.rotate((2 * ENT, 0, 0), (2 * ENT, 0, 1), -u)) < .02 and u < 3: u += .05
    print(f"  {t + u:.1f}° en sortie, soit {math.radians(t + u) * 50:.1f} mm au bout d'un levier de 50 mm")
    for n, p in (("moteur", moteur), ("double", double), ("sortie", sortie), ("flasque_bas", flasque(True)), ("flasque_haut", flasque(False))): b = p.val().BoundingBox(); print(f"{n:12s} {b.xlen:5.1f} x {b.ylen:4.1f} x {b.zlen:4.1f} mm  {p.val().Volume() / 1e3 * 1.24:4.1f} g  valide : {p.val().isValid()}"); cq.exporters.export(p, f"reducteur_{n}.stl", tolerance=.03, angularTolerance=.15)
    f = flasque(True).translate((0, 0, -3.6)); print(f"colonnes et roues se touchent : {commun(f, r) + commun(f, s) + commun(f, m):.2f} mm³"); image("reducteur.png", [[(m, C), (r, A), (s, B), (f, G)], [(double, A)]], ["l'ensemble, flasque du dessus retiré", "la roue double"], 540)
