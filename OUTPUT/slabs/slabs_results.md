# Slab screening results (PBE+D3, 45/360 Ry, QE; film strained to substrate lattice)

| Substrate | W_adh v1 (J/m2) | W_adh v2 (J/m2) | E_ads(N) fcc, vs 1/2 N2 (eV) | E_ads(N) hcp (eV) | E_ads(Cl) on film v1 (eV) | all converged |
|---|---|---|---|---|---|---|
| Al | 4.84 | 4.71 | -1.295 | -1.055 | -2.012 | True |
| Cu | 5.18 | 5.14 | 1.165 | 1.281 | -0.347 | True |
| Ru | 7.44 | 7.71 | -0.359 | -0.977 | -1.449 | True |

W_adh = (E_sub + E_film_strained - E_comb)/A, positive = film binds to substrate. v1: V1 in fcc hollow, N hcp; v2: V1 hcp, N fcc; V2 above top atom.
E_ads(N) = E(slab+N) - E(slab 2x2) - 1/2 E(N2); negative = N prefers to bind to the surface (N2 activation/uptake).
