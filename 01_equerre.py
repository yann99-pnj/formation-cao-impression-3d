"""Une équerre de fixation, étape par étape : esquisse, extrusion, perçage, congé."""
import cadquery as cq; from rendu import image, A
L, l, e, H = 60, 40, 5, 45                               # longueur, largeur, épaisseur, hauteur (mm)
s1 = cq.Workplane("XY").rect(L, l).extrude(e)                                                   # 1. un rectangle, puis de l'épaisseur
s2 = s1.faces("<X").workplane(origin=(0, 0, 0)).move(0, H / 2).rect(l, H).extrude(-e)                          # 2. un second mur, posé sur la face gauche
s3 = s2.faces(">Z[1]").workplane(origin=(5, 0, 0)).rect(30, 24, forConstruction=True).vertices().cboreHole(4.5, 8, 2.5)   # 3. quatre trous lamés, aux coins d'un rectangle de construction
s4 = s3.edges("|Y").edges(cq.selectors.NearestToPointSelector((-L / 2 + e, 0, e))).fillet(8)   # 4. un congé dans l'angle, là où ça casse
if __name__ == "__main__":
    for n, s in (("plaque", s1), ("équerre", s2), ("percée", s3), ("congé", s4)): b = s.val().BoundingBox(); print(f"{n:8s} {b.xlen:.0f} x {b.ylen:.0f} x {b.zlen:.0f} mm, volume {s.val().Volume() / 1e3:6.2f} cm³, {len(s.faces().vals()):2d} faces, valide : {s.val().isValid()}")
    print(f"en PLA plein : {s4.val().Volume() / 1e3 * 1.24:.1f} g"); cq.exporters.export(s4, "equerre.stl", tolerance=.05, angularTolerance=.2); cq.exporters.export(s4, "equerre.step"); image("equerre.png", [[(s, A)] for s in (s1, s2, s3, s4)], ["1. plaque", "2. mur", "3. trous", "4. congé"], 300)
