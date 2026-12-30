"""Le fichier STL : des triangles, rien d'autre. Combien en faut-il ?"""
import struct, numpy as np, math, os, cadquery as cq
def lire(f):
    d = open(f, "rb").read(); n = struct.unpack("<I", d[80:84])[0]; return np.frombuffer(d[84:], np.dtype([("n", "<3f4"), ("t", "<(3,3)f4"), ("a", "<u2")]), n)["t"].astype(float)
def volume(T): return np.einsum("ij,ij->", T[:, 0], np.cross(T[:, 1], T[:, 2])) / 6                 # somme de tétraèdres signés
def controle(T):
    P, i = np.unique(np.round(T.reshape(-1, 3), 4), axis=0, return_inverse=True); F = i.reshape(-1, 3); F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
    A = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); sens = {}
    for a, b in map(tuple, A): sens[a, b] = sens.get((a, b), 0) + 1
    return sum((b, a) not in sens for a, b in sens), sum(v > 1 for v in sens.values())           # bords ouverts ; triangles retournés
print("un cylindre de 20 mm découpé en n côtés : erreur = R (1 - cos(180°/n))"); [print(f"  {n:4d} côtés : erreur {10 * (1 - math.cos(math.pi / n)) * 1000:6.1f} µm") for n in (12, 36, 100, 360)]
cyl = cq.Workplane("XY").circle(10).extrude(20); vrai = cyl.val().Volume(); print("\nmême pièce exportée avec trois précisions")
for tol, ang in ((.5, 1.), (.05, .3), (.005, .05)): cq.exporters.export(cyl, "_t.stl", tolerance=tol, angularTolerance=ang); T = lire("_t.stl"); print(f"  {len(T):5d} triangles, {os.path.getsize('_t.stl') / 1e3:6.1f} ko, volume {100 * (volume(T) / vrai - 1):+.2f} %, bords ouverts {controle(T)[0]}")
print("\ncontrôles"); T = lire("equerre.stl"); print("  équerre         :", len(T), "triangles, bords ouverts et triangles retournés :", controle(T)); print("  un triangle ôté :", controle(T[1:])); R = T.copy(); R[5] = R[5][::-1]; print("  un retourné     :", controle(R)); os.remove("_t.stl")
