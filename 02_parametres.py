"""Un boîtier qui s'adapte à la carte qu'on lui donne : des règles, pas des cotes."""
import cadquery as cq; from rendu import image, B, C
def boitier(L, l, h, trous, d_vis=3., paroi=2., jeu=.5, pied=5.):
    """L, l, h : carte et hauteur des composants. trous : positions des trous depuis le coin de la carte."""
    Li, li, Hi = L + 2 * jeu, l + 2 * jeu, pied + 1.6 + h; r = 3.
    fond = cq.Workplane("XY").rect(Li + 2 * paroi, li + 2 * paroi).extrude(Hi + paroi).edges("|Z").fillet(r).faces(">Z").shell(-paroi)
    P = [(x - L / 2, y - l / 2) for x, y in trous]; plots = cq.Workplane("XY").workplane(offset=paroi).pushPoints(P).circle(d_vis / 2 + 1.6).extrude(pied); avant = cq.Workplane("XY").workplane(offset=paroi).pushPoints(P).circle(d_vis * .42).extrude(pied)
    corps = fond.union(plots).cut(avant)
    couv = cq.Workplane("XY").rect(Li + 2 * paroi, li + 2 * paroi).extrude(paroi).edges("|Z").fillet(r); levre = cq.Workplane("XY").rect(Li - .4, li - .4).rect(Li - 2.8, li - 2.8).extrude(-3); fentes = cq.Workplane("XY").rarray(5, 1, max(3, int(L // 9)), 1).slot2D(l * .5, 2, 90).extrude(paroi)
    return corps, couv.union(levre).cut(fentes)
CARTES = {"Arduino Uno": (68.6, 53.4, 14, [(14, 2.5), (15.3, 50.7), (66.1, 7.6), (66.1, 35.5)]), "ESP32 (30 broches)": (52, 28, 10, [(2.5, 2.5), (49.5, 2.5), (2.5, 25.5), (49.5, 25.5)]), "Raspberry Pi 4": (85, 56, 17, [(3.5, 3.5), (61.5, 3.5), (3.5, 52.5), (61.5, 52.5)])}
if __name__ == "__main__":
    V = []
    for n, (L, l, h, t) in CARTES.items():
        c, k = boitier(L, l, h, t); b = c.val().BoundingBox(); print(f"{n:20s} boîtier {b.xlen:.1f} x {b.ylen:.1f} x {b.zlen:.1f} mm, corps {c.val().Volume() / 1e3 * 1.24:.0f} g, couvercle {k.val().Volume() / 1e3 * 1.24:.0f} g, valides : {c.val().isValid() and k.val().isValid()}"); V.append([(c, B), (k.translate((0, 0, h + 30)), C)])
        if "Uno" in n: cq.exporters.export(c, "boitier_uno.stl", tolerance=.05, angularTolerance=.2); cq.exporters.export(k, "couvercle_uno.stl", tolerance=.05, angularTolerance=.2)
    image("boitiers.png", V, list(CARTES))
