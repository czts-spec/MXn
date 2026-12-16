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
