"""Un empilage de pièces : le jeu sera-t-il toujours positif ?"""
import numpy as np
r = np.random.default_rng(0)
C = [("logement", +1, 30.0, .20), ("roulement 1", -1, 7.0, .02), ("entretoise", -1, 15.6, .15), ("roulement 2", -1, 7.0, .02)]    # nom, sens, cote, tolérance ±
nom = sum(s * c for _, s, c, _ in C); pire = sum(t for *_, t in C); rss = np.sqrt(sum(t * t for *_, t in C)); print(f"jeu nominal {nom:.2f} mm ; au pire {nom - pire:+.2f} à {nom + pire:+.2f} ; statistique (3 sigma) {nom - rss:+.2f} à {nom + rss:+.2f}")
X = sum(s * r.normal(c, t / 3, 1000000) for _, s, c, t in C); print(f"un million d'assemblages tirés au sort : {1e6 * np.mean(X < 0) :.0f} par million ne se montent pas ; jeu supérieur à 0,6 mm : {100 * np.mean(X > .6):.1f} %")
Y = sum(s * r.normal(c - (.1 if n == "logement" else 0), t / 3, 1000000) for n, s, c, t in C); print(f"même chose si l'imprimante fait tous les logements 0,1 mm trop courts : {1e6 * np.mean(Y < 0):.0f} par million")
print("\narbre et alésage, diamètre 8 mm (norme ISO 286, en microns)")
H7, AR = (0, 15), {"g6 glissant": (-14, -5), "h6 ajusté": (-9, 0), "p6 serré": (15, 24)}
for n, (a, b) in AR.items(): lo, hi = H7[0] - b, H7[1] - a; print(f"  H7/{n:12s} jeu de {lo:+3d} à {hi:+3d} µm   {'toujours libre' if lo > 0 else 'toujours serré' if hi <= 0 else 'peut toucher'}")
print("en impression à fil fondu, une cote varie d'environ ±0,1 à ±0,2 mm : dix fois ces ajustements")
