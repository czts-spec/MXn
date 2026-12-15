# Periodic vanadium chlorides (PBE+D3, FM, 45/360 Ry)

Delta_f E = [E(cell) - nV E(V bcc) - nCl/2 E(Cl2)] / nV, eV per formula unit (0 K electronic). corrected = Delta_f E - (gas-phase DFT error of the same V oxidation state).

| phase | a,b,c, A | volume/f.u. A3 | M_tot | Delta_f E | corrected | converged |
|---|---|---|---|---|---|---|
| VCl2 | [3.6827, 3.6827, 6.5084, 90.0, 90.0, 120.0] | 76.44 | 3.0 | -3.589 | -4.212 | True |
| VCl3 | None | 0.0 | 4.0 | -5.413 | -5.715 | False |

VCl3 sublimation energy: DFT 2.003 eV; implied by verified gas dHf and SECONDARY solid dHf: 2.307 eV (cross-check only).
