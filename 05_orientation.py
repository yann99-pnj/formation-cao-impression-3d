"""Dans quel sens poser la pièce sur le plateau ?"""
import struct, numpy as np
def lire(f): d = open(f, "rb").read(); n = struct.unpack("<I", d[80:84])[0]; return np.frombuffer(d[84:], np.dtype([("n", "<3f4"), ("t", "<(3,3)f4"), ("a", "<u2")]), n)["t"].astype(float)
def tourner(T, bas): b = np.array(bas, float); b /= np.linalg.norm(b); u = np.array([1., 0, 0]) if abs(b[0]) < .9 else np.array([0, 1., 0]); x = np.cross(b, u); x /= np.linalg.norm(x); M = np.array([x, np.cross(-b, x), -b]); return T @ M.T
def juger(T, seuil=45.):
    T = T - [0, 0, T[..., 2].min()]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); a = np.linalg.norm(n, axis=1) / 2; nz = n[:, 2] / (2 * a + 1e-12); z = T[..., 2].mean(1); pose = (nz < -.999) & (z < .02)
    sup = (nz < -np.sin(np.radians(seuil))) & ~pose; return dict(contact=a[pose].sum(), surplomb=a[sup].sum(), support=(a * -nz * z)[sup].sum() / 1e3, hauteur=T[..., 2].max())
if __name__ == "__main__":
    T = lire("equerre.stl"); print("équerre, six poses  (contact et surplomb en mm², support en cm³ s'il descend jusqu'au plateau)")
    for n, d in (("à plat", (0, 0, -1)), ("sur le mur", (-1, 0, 0)), ("sur la tranche", (0, 1, 0)), ("debout", (1, 0, 0)), ("à l'envers", (0, 0, 1)), ("penchée à 45°", (-1, 0, -1))): j = juger(tourner(T, d)); print(f"  {n:16s} contact {j['contact']:5.0f}   surplomb {j['surplomb']:5.0f}   support {j['support']:5.1f}   hauteur {j['hauteur']:3.0f} mm")
