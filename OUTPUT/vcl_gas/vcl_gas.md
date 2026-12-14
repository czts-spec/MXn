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
| O2 | 2 | 0 | -83.0376498 | -4.38e-06 | True |
| V | 3 | 0 | -213.58539083 | -7.705e-05 | True |
| V | 3 | 3.25 | -213.48199383 | -7.705e-05 | True |
| V | 5 | 0 | -213.63409038 | -7.705e-05 | True |
| V | 5 | 3.25 | -213.55044586 | -7.705e-05 | True |
| VCl | 2 | 0 | -293.12512781 | -9.8e-05 | True |
| VCl | 2 | 3.25 | -293.04299424 | -0.00011924 | True |
| VCl | 4 | 0 | -293.19181316 | -0.00010168 | True |
| VCl | 4 | 3.25 | -293.07844697 | -0.00011981 | True |
| VCl | 6 | 0 | -292.86498495 | -0.00031302 | True |
| VCl | 6 | 3.25 | -292.85016352 | -0.00191426 | True |
| VCl2 | 1 | 0 | -372.73469366 | -0.00073913 | True |
| VCl2 | 1 | 3.25 | -372.55333016 | -0.00072103 | True |
| VCl2 | 3 | 0 | -372.7744075 | -0.00072826 | True |
| VCl2 | 3 | 3.25 | -372.66686562 | -0.00069593 | True |
| VCl2 | 5 | 0 | -372.4988928 | -0.00062107 | True |
| VCl2 | 5 | 3.25 | -372.44193529 | -0.00059485 | True |
| VCl3 | 0 | 0 | -452.23425854 | -0.00284573 | True |
| VCl3 | 0 | 3.25 | -452.037572 | -0.00277997 | True |
| VCl3 | 2 | 0 | -452.28689665 | -0.00278294 | True |
| VCl3 | 2 | 3.25 | -452.1139307 | -0.0027145 | True |
| VCl3 | 4 | 0 | -452.06240851 | -0.00249872 | True |
| VCl3 | 4 | 3.25 | -451.95243972 | -0.00236904 | True |
| VCl4 | 1 | 0 | -531.78015359 | -0.00570426 | True |
| VCl4 | 1 | 3.25 | -531.52674934 | -0.00572735 | True |
| VCl4 | 3 | 0 | -531.58606442 | -0.00575522 | False |
| VCl4 | 3 | 3.25 | -531.410457 | -0.0052574 | False |
