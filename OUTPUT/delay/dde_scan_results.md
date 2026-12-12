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
