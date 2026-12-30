"""Les nombres derrière un profil d'impression à fil fondu."""
import math
buse, couche, larg, fil = .4, .2, .45, 1.75
A = larg * couche - couche ** 2 * (1 - math.pi / 4); print(f"cordon {larg} x {couche} mm : section {A:.4f} mm², soit {A / (math.pi * fil ** 2 / 4):.4f} mm de fil poussé par mm parcouru")
print("débit de plastique demandé (une tête ordinaire fond environ 10 mm³/s)"); [print(f"  {v:3d} mm/s : {A * v:4.1f} mm³/s {'' if A * v <= 10 else ' trop pour elle'}") for v in (50, 100, 150, 200)]
print("ligne de 20 mm, accélération 1000 mm/s²")
for v in (50, 100, 200): d = v * v / 1000; t = 20 / v + v / 1000 if d <= 20 else 2 * math.sqrt(20 / 1000); print(f"  réglé à {v:3d} mm/s : pointe {min(v, math.sqrt(20 * 1000)):4.0f}, moyenne {20 / t:4.0f} mm/s")
demande, mesure, pas = 100, 94.5, 93.; print(f"extrudeur : demandé {demande} mm, sorti {mesure} mm : {pas} pas/mm deviennent {pas * demande / mesure:.1f}")
print("retrait au refroidissement, pièce de 100 mm"); [print(f"  {m:5s} {100 * a * 1e-6 * (T - 20) :.2f} mm") for m, a, T in (("PLA", 68, 60), ("PETG", 60, 80), ("ABS", 90, 105))]
