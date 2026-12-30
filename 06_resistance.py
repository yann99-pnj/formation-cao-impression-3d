"""Une barre imprimée en flexion : parois ou remplissage ? Et dans quel sens ?"""
b, h, L, F, E, s_plan, s_couche = 20., 10., 100., 30., 3000., 50., 25.    # mm, N, MPa. Ordres de grandeur pour du PLA ; 'couche' : collage entre deux couches
def section(paroi, rempl):
    """Coque pleine, cœur de densité r. La raideur d'un remplissage suit à peu près r^1,5 : loi approchée."""
    bi, hi = b - 2 * paroi, h - 2 * paroi; I = b * h ** 3 / 12 - bi * hi ** 3 / 12 + rempl ** 1.5 * bi * hi ** 3 / 12; A = b * h - bi * hi + rempl * bi * hi; return I, A
I0, A0 = section(5, 1); print("barre 100 x 20 x 10 mm, encastrée, 30 N au bout"); print(f"{'':28s}{'masse':>8s}{'flèche':>10s}{'contrainte':>12s}")
for n, p, r in (("2 parois, 15 %", .9, .15), ("2 parois, 50 %", .9, .5), ("4 parois, 15 %", 1.8, .15), ("6 parois, 15 %", 2.7, .15), ("plein", 5, 1)): I, A = section(p, r); print(f"{n:28s}{A * L / 1e3 * 1.24:6.1f} g{F * L ** 3 / 3 / E / I:8.2f} mm{F * L * h / 2 / I:8.1f} MPa")
I, _ = section(1.8, .15); s = F * L * h / 2 / I; print(f"\ncouché : tient {s_plan / s:.1f} fois la charge ; debout, les couches s'ouvrent : {s_couche / s:.1f} fois"); r, d, D = 1, 10, 14
for r in (.5, 2, 5): print(f"angle vif ou congé de {r} mm : contrainte locale multipliée par environ {1 + .5 * (10 / 2 / r) ** .65:.1f}")
