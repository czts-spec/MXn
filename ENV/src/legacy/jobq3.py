# Tier-1 substrate screen: for each metal M: metal, rock-salt MN (N affinity), B2 V-M (alloying tendency)
import sys, os, json, time
sys.path.insert(0,'/home/claude/calc')
os.environ.update(OMPI_ALLOW_RUN_AS_ROOT='1',OMPI_ALLOW_RUN_AS_ROOT_CONFIRM='1',OMP_NUM_THREADS='1')
import numpy as np
from ase import Atoms
from ase.build import bulk
from ase.io import read, write
import qe_run
from qe_run import run_pw
for el in ['Al','Zr','Ni','Cu','Fe','Mo','Ru']:
    qe_run.UPF[el]=f'{el}.pbe-'+{'Al':'n','Zr':'spn','Ni':'n','Cu':'dn','Fe':'n','Mo':'spn','Ru':'spn'}[el]+'-kjpaw_psl.1.0.0.UPF'
STRUCT={'Al':'fcc','Zr':'hcp','Ni':'fcc','Cu':'fcc','Fe':'bcc','Mo':'bcc','Ru':'hcp'}
A_RS={'Al':4.2,'Zr':4.6,'Ni':4.2,'Cu':4.2,'Fe':4.0,'Mo':4.2,'Ru':4.3}
MAGM={'Fe':2.0,'Ni':0.6}
def build(name):
    M,kind=name.split('_')
    if kind=='metal': return bulk(M)
    if kind=='RS': return bulk(f'{M}N','rocksalt',a=A_RS[M])
    if kind=='B2V': return bulk(f'V{M}','cesiumchloride',a=3.0)
def kpts(name):
    M,kind=name.split('_')
    if kind=='metal': return (12,12,8) if STRUCT[M]=='hcp' else (12,12,12)
    return (10,10,10)
def mag(name):
    M,kind=name.split('_')
    return {M:MAGM[M]} if M in MAGM else None
def load(): return json.load(open('state3.json')) if os.path.exists('state3.json') else {}
def chunk(name,deadline):
    st=load(); js=st.setdefault(name,{'done':False,'chunks':0})
    if js['done']: return
    left=deadline-time.time()-15
    if left<40: return 'stop'
    f=f'{name}.cur.xyz'; at=read(f) if os.path.exists(f) else build(name)
    res=run_pw(at,name,calc='vc-relax',kpts=kpts(name),magmom=mag(name),max_seconds=int(min(250,left)),nstep=40,vdw='dft-d3',
               extra={'electrons':{'conv_thr':1e-6,'mixing_beta':0.4},'cell':{'press_conv_thr':1.0}})
    js['chunks']+=1; js['E_Ry']=res['E']; js['mag']=res['mag']; js['time']=js.get('time',0)+res['time']
    if res['atoms'] is not None: write(f,res['atoms']); js['cell']=[round(float(x),3) for x in res['atoms'].cell.cellpar()]
    if res['converged'] and res['done']: js['done']=True
    st[name]=js; json.dump(st,open('state3.json','w'),indent=1)
    print(name,{k:res[k] for k in ('E','converged','done')},'mag',res['mag'],'t=%.0fs'%res['time'],flush=True)
if __name__=='__main__':
    deadline=time.time()+float(sys.argv[1]); names=sys.argv[2:]
    for name in names:
        while not load().get(name,{}).get('done',False):
            if chunk(name,deadline)=='stop' or time.time()>deadline-40: print('time budget reached'); sys.exit(0)
