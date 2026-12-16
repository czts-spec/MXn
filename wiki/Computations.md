# Расчёты (OUTPUT)

Сводка по подпапкам `OUTPUT/`; сырые файлы QE (`raw/`) лежат в репозитории.


## ads2x2

Папка: [https://github.com/czts-spec/MXn/blob/main/OUTPUT/ads2x2](https://github.com/czts-spec/MXn/blob/main/OUTPUT/ads2x2)

### ads_results.md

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




## delay

Папка: [https://github.com/czts-spec/MXn/blob/main/OUTPUT/delay](https://github.com/czts-spec/MXn/blob/main/OUTPUT/delay)

### dde_scan_results.md

# Pure delay vs first-order lag as the slow restoring element (toy sputtering "multivibrator")
Model: theta_t, theta_c, p + slow element acting on the cleaning current, I=(1+g*theta_t)(1+beta*w).
lag model: w' = (theta_t - w)/tw (no dead time).  delay model: w(t) = theta_t(t - D), D drawn from the same distribution as tw (log-uniform 0.3..300).
Delay stability: loop transfer H(s)=e1^T (sI-J0)^-1 u; first destabilising delay D_crit = min over |H(i w)|=1 of (arg H mod 2 pi)/w (fixed point stable at D=0).
Method check: x'=-a x(t-tau), a=2: D_crit = 0.78525 vs pi/(2a) = 0.78540.

| samples | lag: no stable state | delay: no stable state | bistable lag | bistable delay |
|---|---|---|---|---|
| 2.0e5 (seed 31) | 55 (2.75e-4) | 836 (4.18e-3) | 2734 | 2632 |
| 1.0e6 (seed 32) | 222 (2.22e-4) | 4032 (4.03e-3) | 13350 | 12875 |
| combined 1.2e6 | 277 (2.3e-4) | 4868 (4.1e-3) | 16084 (1.34%) | 15507 (1.29%) |

Reading: with a pure delay the oscillator region is ~18x larger than with a first-order lag; bistability is unchanged.
Caveats: "no stable state" is a linear-stability criterion (not integrated as DDE here); parameter priors are arbitrary; D=0-unstable points are counted as unstable irrespective of delay.
Code: ENV/src/delay/dde_scan.py (imports scan_vec.py, same folder).


### dde_validation.md

# Integration check of the linear delay criterion (method of steps, LSODA)

Candidates flagged 'no stable state' by the delay criterion: 319 of 320 integrated cases show sustained oscillation (amplitude > 0.02 and not decaying).
Controls (single stable fixed point predicted): 0 of 320 oscillate (false positives).

Initial condition: fixed point with +0.05 on theta_t. Shards: 1, 2, 3, 4, 5, 6, 7, 8. Code: ENV/src/delay/dde_validate.py



## earlier

Папка: [https://github.com/czts-spec/MXn/blob/main/OUTPUT/earlier](https://github.com/czts-spec/MXn/blob/main/OUTPUT/earlier)


## nslab

Папка: [https://github.com/czts-spec/MXn/blob/main/OUTPUT/nslab](https://github.com/czts-spec/MXn/blob/main/OUTPUT/nslab)

### nslab_results.md

# Free-standing V(n+1)N(n)T2 slabs, in-plane relaxed, PBE+D3 45/360

Delta = E(slab) - n E(VN bulk) - E(V bcc) - E(T2 gas)  [eV per 2D cell]; Vrich = mu_V of bulk V, Nrich = mu_V lowered by |dHf(VN)| (mu_N of N2 gas).
increment = E(n+1)-E(n)-E(VN): extra energy of adding one VN pair relative to bulk VN (-> 0 for thick slabs, quantum-size/strain signal).

| n | T | a, A | Delta V-rich | Delta N-rich | increment to n+1 | conv |
|---|---|---|---|---|---|---|
| 1 | Cl | 3.154 | -3.395 | -1.264 | 0.757 | True |
| 1 | F | 3.019 | -6.95 | -4.818 | 0.366 | True |
| 1 | O | 2.896 | -6.319 | -4.187 | 0.025 | True |
| 1 | none | 2.876 | 2.215 | 4.346 | -0.055 | True |
| 2 | Cl | 3.015 | -2.639 | -0.507 | -0.32 | True |
| 2 | F | 2.903 | -6.584 | -4.452 | -0.313 | True |
| 2 | O | 2.892 | -6.294 | -4.162 | 0.004 | True |
| 2 | none | 2.843 | 2.159 | 4.291 | -0.048 | True |
| 3 | Cl | 3.033 | -2.958 | -0.826 | 0.287 | True |
| 3 | F | 2.965 | -6.897 | -4.765 | 0.139 | True |
| 3 | O | 2.903 | -6.29 | -4.158 | -0.018 | True |
| 3 | none | 2.912 | 2.111 | 4.243 | 0.052 | True |
| 4 | Cl | 2.992 | -2.671 | -0.539 |  | True |
| 4 | F | 2.927 | -6.758 | -4.626 |  | True |
| 4 | O | 2.902 | -6.308 | -4.176 |  | True |
| 4 | none | 2.881 | 2.163 | 4.295 |  | True |



## slabs

Папка: [https://github.com/czts-spec/MXn/blob/main/OUTPUT/slabs](https://github.com/czts-spec/MXn/blob/main/OUTPUT/slabs)

### slabs_results.md

# Slab screening results (PBE+D3, 45/360 Ry, QE; film strained to substrate lattice)

| Substrate | W_adh v1 (J/m2) | W_adh v2 (J/m2) | E_ads(N) fcc, vs 1/2 N2 (eV) | E_ads(N) hcp (eV) | E_ads(Cl) on film v1 (eV) | all converged |
|---|---|---|---|---|---|---|
| Al | 4.84 | 4.71 | -1.295 | -1.055 | -2.012 | True |
| Cu | 5.18 | 5.14 | 1.165 | 1.281 | -0.347 | True |
| Ru | 7.44 | 7.71 | -0.359 | -0.977 | -1.449 | True |

W_adh = (E_sub + E_film_strained - E_comb)/A, positive = film binds to substrate. v1: V1 in fcc hollow, N hcp; v2: V1 hcp, N fcc; V2 above top atom.
E_ads(N) = E(slab+N) - E(slab 2x2) - 1/2 E(N2); negative = N prefers to bind to the surface (N2 activation/uptake).



## solid_vcl

Папка: [https://github.com/czts-spec/MXn/blob/main/OUTPUT/solid_vcl](https://github.com/czts-spec/MXn/blob/main/OUTPUT/solid_vcl)

### solid_vcl.md

# Periodic vanadium chlorides (PBE+D3, FM, 45/360 Ry)

Delta_f E = [E(cell) - nV E(V bcc, same U) - nCl/2 E(Cl2)] / nV, eV per formula unit (0 K electronic, no ZPE).
U=0: corrected = Delta_f E - gas-phase PBE error; U=2: Hubbard U=2.0 eV on V in all V-containing species (reproduces verified gas V-Cl bond energies within 0.1 eV).

| phase | U | cell | vol/f.u. A3 | M_tot | Delta_f E | corrected (U=0 only) | converged |
|---|---|---|---|---|---|---|---|
| VCl2 | 0 | [3.6827, 3.6827, 6.5084, 90.0, 90.0, 120.0] | 76.44 | 3.0 | -3.588 | -4.211 | True |
| VCl2 | 2 | None | 0.0 | 3.0 | -5.074 | None | False |
| VCl3 | 0 | None | 0.0 | 4.0 | -5.413 | -5.715 | False |
| VCl3 | 2 | None | 0.0 | 4.0 | -6.201 | None | True |

VCl3 sublimation implied by verified gas dHf (JPCA 2008) and the SECONDARY solid dHf (-580.7 kJ/mol): 2.307 eV (cross-check only).
VCl3_U0: DFT sublimation 2.003 eV
VCl3_U2: DFT sublimation 1.752 eV



## vcl_gas

Папка: [https://github.com/czts-spec/MXn/blob/main/OUTPUT/vcl_gas](https://github.com/czts-spec/MXn/blob/main/OUTPUT/vcl_gas)

### vcl_gas.md

# Gas-phase V-Cl calibration (PBE, PAW, 45/360 Ry, 12 A box); lowest spin state per species

BDE_DFT = E(fragment) + E(Cl) - E(molecule), electronic, no ZPE/thermal (expected uncertainty vs 298 K enthalpy about 0.1 eV).
pure-PBE = total energy minus the D3 term printed by pw.x.

## U=0_purePBE  (lowest-spin M: V:5, Cl:1, VCl:4, VCl2:3, VCl3:2, VCl4:1)

| bond | DFT, eV | exp 298 K, eV | DFT-exp, eV |
|---|---|---|---|
| D(V-Cl) | 4.636 | 4.462 | +0.174 |
| D(ClV-Cl) | 4.966 | 4.922 | +0.045 |
| D(Cl2V-Cl) | 3.993 | 3.460 | +0.533 |
| D(Cl3V-Cl) | 3.720 | 3.014 | +0.706 |
| sum (atomization of VCl4) | 17.315 | 15.858 | +1.457 |

## U=0_withD3  (lowest-spin M: V:5, Cl:1, VCl:4, VCl2:3, VCl3:2, VCl4:1)

| bond | DFT, eV | exp 298 K, eV | DFT-exp, eV |
|---|---|---|---|
| D(V-Cl) | 4.637 | 4.462 | +0.174 |
| D(ClV-Cl) | 4.975 | 4.922 | +0.053 |
| D(Cl2V-Cl) | 4.021 | 3.460 | +0.561 |
| D(Cl3V-Cl) | 3.759 | 3.014 | +0.746 |
| sum (atomization of VCl4) | 17.392 | 15.858 | +1.534 |

## U=2_purePBE  (lowest-spin M: V:5, Cl:1, VCl:4, VCl2:3, VCl3:2, VCl4:1)

| bond | DFT, eV | exp 298 K, eV | DFT-exp, eV |
|---|---|---|---|
| D(V-Cl) | 4.360 | 4.462 | -0.103 |
| D(ClV-Cl) | 5.005 | 4.922 | +0.083 |
| D(Cl2V-Cl) | 3.482 | 3.460 | +0.021 |
| D(Cl3V-Cl) | 3.023 | 3.014 | +0.009 |
| sum (atomization of VCl4) | 15.870 | 15.858 | +0.011 |

## U=2_withD3  (lowest-spin M: V:5, Cl:1, VCl:4, VCl2:3, VCl3:2, VCl4:1)

| bond | DFT, eV | exp 298 K, eV | DFT-exp, eV |
|---|---|---|---|
| D(V-Cl) | 4.360 | 4.462 | -0.102 |
| D(ClV-Cl) | 5.013 | 4.922 | +0.092 |
| D(Cl2V-Cl) | 3.509 | 3.460 | +0.049 |
| D(Cl3V-Cl) | 3.064 | 3.014 | +0.050 |
| sum (atomization of VCl4) | 15.946 | 15.858 | +0.088 |

## U=3.25_purePBE  (lowest-spin M: V:5, Cl:1, VCl:4, VCl2:3, VCl3:2, VCl4:1)

| bond | DFT, eV | exp 298 K, eV | DFT-exp, eV |
|---|---|---|---|
| D(V-Cl) | 4.232 | 4.462 | -0.231 |
| D(ClV-Cl) | 5.046 | 4.922 | +0.125 |
| D(Cl2V-Cl) | 3.104 | 3.460 | -0.357 |
| D(Cl3V-Cl) | 2.624 | 3.014 | -0.390 |
| sum (atomization of VCl4) | 15.006 | 15.858 | -0.853 |

## U=3.25_withD3  (lowest-spin M: V:5, Cl:1, VCl:4, VCl2:3, VCl3:2, VCl4:1)

| bond | DFT, eV | exp 298 K, eV | DFT-exp, eV |
|---|---|---|---|
| D(V-Cl) | 4.232 | 4.462 | -0.230 |
| D(ClV-Cl) | 5.054 | 4.922 | +0.132 |
| D(Cl2V-Cl) | 3.131 | 3.460 | -0.330 |
| D(Cl3V-Cl) | 2.665 | 3.014 | -0.349 |
| sum (atomization of VCl4) | 15.082 | 15.858 | -0.776 |

## total energies (Ry) per spin state

| species | M | U | E (Ry) | D3 (Ry) | converged |
|---|---|---|---|---|---|
| Cl | 1 | 0 | -79.21694535 | -5.93e-06 | True |
| Cl2 | 0 | 0 | -158.65393465 | -4.662e-05 | True |
| H2 | 0 | 0 | -2.3329923 | -8.2e-07 | True |
| H2O | 0 | 0 | -44.03763946 | -1.098e-05 | True |
| HCl | 0 | 0 | -80.56109941 | -1.059e-05 | True |
| N2 | 0 | 0 | -56.43342444 | -6.12e-06 | True |
| NH3 | 0 | 0 | -31.79519246 | -4.262e-05 | True |
| O2 | 2 | 0 | -83.0376498 | -4.38e-06 | True |
| V | 3 | 0 | -213.58539083 | -7.705e-05 | True |
| V | 3 | 2 | -213.51598596 | -7.705e-05 | True |
| V | 3 | 3.25 | -213.48199383 | -7.705e-05 | True |
| V | 5 | 0 | -213.63409038 | -7.705e-05 | True |
| V | 5 | 2 | -213.58254782 | -7.705e-05 | True |
| V | 5 | 3.25 | -213.55044586 | -7.705e-05 | True |
| VCl | 2 | 0 | -293.12512781 | -9.8e-05 | True |
| VCl | 2 | 2 | -293.07058049 | -0.00010163 | True |
| VCl | 2 | 3.25 | -293.04299424 | -0.00011924 | True |
| VCl | 4 | 0 | -293.19181316 | -0.00010168 | True |
| VCl | 4 | 2 | -293.11993624 | -0.00010444 | True |
| VCl | 4 | 3.25 | -293.07844697 | -0.00011981 | True |
| VCl | 6 | 0 | -292.86498495 | -0.00031302 | True |
| VCl | 6 | 2 | -292.85175317 | -0.00105931 | False |
| VCl | 6 | 3.25 | -292.85016352 | -0.00191426 | True |
| VCl2 | 1 | 0 | -372.73469366 | -0.00073913 | True |
| VCl2 | 1 | 2 | -372.65718122 | -0.00071922 | True |
| VCl2 | 1 | 3.25 | -372.55333016 | -0.00072103 | True |
| VCl2 | 3 | 0 | -372.7744075 | -0.00072826 | True |
| VCl2 | 3 | 2 | -372.70535887 | -0.00070944 | True |
| VCl2 | 3 | 3.25 | -372.66686562 | -0.00069593 | True |
| VCl2 | 5 | 0 | -372.4988928 | -0.00062107 | True |
| VCl2 | 5 | 2 | -372.46121366 | -0.00060242 | True |
| VCl2 | 5 | 3.25 | -372.44193529 | -0.00059485 | True |
| VCl3 | 0 | 0 | -452.23425854 | -0.00284573 | True |
| VCl3 | 0 | 2 | -452.11020972 | -0.00280817 | True |
| VCl3 | 0 | 3.25 | -452.037572 | -0.00277997 | True |
| VCl3 | 2 | 0 | -452.28689665 | -0.00278294 | True |
| VCl3 | 2 | 2 | -452.18022845 | -0.00274479 | True |
| VCl3 | 2 | 3.25 | -452.1139307 | -0.0027145 | True |
| VCl3 | 4 | 0 | -452.06240851 | -0.00249872 | True |
| VCl3 | 4 | 2 | -451.99199152 | -0.00242657 | True |
| VCl3 | 4 | 3.25 | -451.95243972 | -0.00236904 | True |
| VCl4 | 1 | 0 | -531.78015359 | -0.00570426 | True |
| VCl4 | 1 | 2 | -531.62234445 | -0.00573046 | True |
| VCl4 | 1 | 3.25 | -531.52674934 | -0.00572735 | True |
| VCl4 | 3 | 0 | -531.58606442 | -0.00575522 | False |
| VCl4 | 3 | 2 | -531.47804594 | -0.00559127 | False |
| VCl4 | 3 | 3.25 | -531.410457 | -0.0052574 | False |

