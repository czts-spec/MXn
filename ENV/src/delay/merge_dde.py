#!/usr/bin/env python3
"""usage: merge_dde.py RAW_DIR OUT_DIR"""
import json, glob, os, sys
rd, od = sys.argv[1], sys.argv[2]; os.makedirs(od, exist_ok=True); T = {'cand': [0, 0, 0], 'ctrl': [0, 0, 0]}; seeds = []
for f in glob.glob(os.path.join(rd, '**', 'dde_validate_seed*.json'), recursive=True):
    d = json.load(open(f)); seeds.append(d['seed'])
    for k in T: s = d['summary'][k]; T[k][0] += s['n']; T[k][1] += s['integrated']; T[k][2] += s['sustained']
res = {'shards': sorted(seeds), 'candidates_no_stable_state': dict(zip(('n', 'integrated', 'sustained_oscillation'), T['cand'])), 'controls_stable': dict(zip(('n', 'integrated', 'sustained_oscillation'), T['ctrl']))}
json.dump(res, open(os.path.join(od, 'dde_validation.json'), 'w'), indent=1)
c, k = T['cand'], T['ctrl']
md = ['# Integration check of the linear delay criterion (method of steps, LSODA)', '',
      f"Candidates flagged 'no stable state' by the delay criterion: {c[2]} of {c[1]} integrated cases show sustained oscillation (amplitude > 0.02 and not decaying).",
      f"Controls (single stable fixed point predicted): {k[2]} of {k[1]} oscillate (false positives).", '',
      'Initial condition: fixed point with +0.05 on theta_t. Shards: ' + ', '.join(map(str, sorted(seeds))) + '. Code: ENV/src/delay/dde_validate.py']
open(os.path.join(od, 'dde_validation.md'), 'w').write('\n'.join(md) + '\n'); print('\n'.join(md))
