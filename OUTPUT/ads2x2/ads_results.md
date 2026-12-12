# Adsorption on V-terminated V-N-V monolayer, 2x2 cell (1/4 ML), PBE+D3, 45/360 Ry

E_ads = E(ML+X) - E(ML) - ref;  ref: 1/2 Cl2, 1/2 N2, V bcc (condensation). Negative = binds.
Adsorbate xy fixed at the site, z and film relaxed. hop_barrier_proxy = E(bridge) - E(best hollow): upper-bound estimate for hopping between hollows (not a NEB).

## lattice Ru

| adsorbate | top | bridge | hollowB (above V_b) | hollowN (above N) | best | hop barrier proxy |
|---|---|---|---|---|---|---|
| Cl | -2.48 | -3.377 | -3.527 | -3.633 | hollowN | 0.256 |

## lattice nat

| adsorbate | top | bridge | hollowB (above V_b) | hollowN (above N) | best | hop barrier proxy |
|---|---|---|---|---|---|---|
| Cl | -2.827 | -3.491 | -3.755 | -3.354 | hollowB | 0.264 |
| N | -0.203 | -1.665 | -2.22 | -1.981 | hollowB | 0.555 |
| V | 1.872 | 1.219 | 1.48 | 1.226 | bridge | -0.007 |

