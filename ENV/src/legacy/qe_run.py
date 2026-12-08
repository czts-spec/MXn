import os, subprocess, time, re, numpy as np
from ase.io import write, read
PSP = '/home/claude/psp'
UPF = {'V':'V.pbe-spnl-kjpaw_psl.1.0.0.UPF','N':'N.pbe-n-kjpaw_psl.1.0.0.UPF',
       'Cl':'Cl.pbe-nl-kjpaw_psl.1.0.0.UPF','Ti':'Ti.pbe-spn-kjpaw_psl.1.0.0.UPF'}
def run_pw(atoms, label, calc='scf', kpts=(6,6,6), magmom=None, ecutwfc=45, ecutrho=360,
           max_seconds=250, nstep=60, vdw=None, cell_dofree=None, degauss=0.02, extra=None):
    syms = sorted(set(atoms.get_chemical_symbols()))
    inp = {'control':{'calculation':calc,'prefix':label,'outdir':f'./tmp_{label}','pseudo_dir':PSP,
                      'max_seconds':max_seconds,'nstep':nstep,'tprnfor':True,'tstress':True,
                      'forc_conv_thr':1e-3,'etot_conv_thr':1e-5},
           'system':{'ecutwfc':ecutwfc,'ecutrho':ecutrho,'occupations':'smearing','smearing':'mv','degauss':degauss},
           'electrons':{'conv_thr':1e-7,'mixing_beta':0.3,'electron_maxstep':200},
           'ions':{}, 'cell':{'press_conv_thr':0.5}}
    if cell_dofree: inp['cell']['cell_dofree']=cell_dofree
    if vdw: inp['system']['vdw_corr']=vdw
    if magmom:
        inp['system']['nspin']=2
        atoms = atoms.copy(); atoms.set_initial_magnetic_moments([magmom.get(s,0.0) for s in atoms.get_chemical_symbols()])
    if extra:
        for sec,d in extra.items(): inp.setdefault(sec,{}).update(d)
    with open(f'{label}.in','w') as f:
        write(f, atoms, format='espresso-in', input_data=inp, pseudopotentials={s:UPF[s] for s in syms}, kpts=kpts)
    t=time.time()
    with open(f'{label}.out','w') as o:
        subprocess.run(['/home/claude/mamba/envs/qe/bin/pw.x','-in',f'{label}.in'], stdout=o, stderr=subprocess.STDOUT)
    dt=time.time()-t
    txt=open(f'{label}.out').read()
    E=[float(x) for x in re.findall(r'!\s+total energy\s+=\s+(-?\d+\.\d+)\s+Ry',txt)]
    done = 'JOB DONE' in txt; conv = ('End of BFGS Geometry Optimization' in txt) or calc=='scf'
    try: last=read(f'{label}.out',format='espresso-out',index=-1)
    except Exception: last=None
    mag = re.findall(r'total magnetization\s+=\s+(-?\d+\.\d+)',txt)
    return dict(E=E[-1] if E else None, nE=len(E), done=done, converged=conv, time=dt, atoms=last,
                mag=float(mag[-1]) if mag else None)
