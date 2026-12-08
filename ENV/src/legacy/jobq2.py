import sys, os, json, time, math
sys.path.insert(0,'/home/claude/calc')
os.environ.update(OMPI_ALLOW_RUN_AS_ROOT='1',OMPI_ALLOW_RUN_AS_ROOT_CONFIRM='1',OMP_NUM_THREADS='1')
import numpy as np
from ase import Atoms
from ase.io import read, write
import qe_run
from qe_run import run_pw
qe_run.UPF.update({'F':'F.pbe-n-kjpaw_psl.1.0.0.UPF','O':'O.pbe-n-kjpaw_psl.1.0.0.UPF','Br':'Br.pbe-n-kjpaw_psl.1.0.0.UPF',
                   'I':'I.pbe-n-kjpaw_psl.1.0.0.UPF','S':'S.pbe-n-kjpaw_psl.1.0.0.UPF','H':'H.pbe-kjpaw_psl.1.0.0.UPF'})
DZ = {'Cl':0.0,'F':-0.50,'Br':0.15,'I':0.40,'O':-0.60,'S':-0.10}
BOND = {'N2':1.10,'F2':1.41,'Br2':2.28,'I2':2.67,'O2':1.21,'S2':1.89}
def build(name):
    if name=='ATOM_N': return Atoms('N',positions=[[6,6,6]],cell=[12,12,12],pbc=True)
    if name.startswith('MOL_'):
        m=name[4:]; el=m[:-1]; d=BOND[m]
        L=9.0 if m=='I2' else 12.0
        return Atoms(el+'2',positions=[[L/2,L/2,L/2-d/2],[L/2,L/2,L/2+d/2]],cell=[L,L,L],pbc=True)
    at=read('/home/claude/calc/V_M2NCl2_B.cur.xyz'); z=at.positions[:,2]; zN=z[[i for i,s in enumerate(at.get_chemical_symbols()) if s=='N'][0]]
    pos=at.positions.copy(); pos[:,2]=z-zN+8.0; pos[:,:2]*=3.10/at.cell.cellpar()[0]
    cell=at.cell.array.copy()*1.0; cell[:2]*=3.10/at.cell.cellpar()[0]; cell[2]=[0,0,16.0]
    sym=at.get_chemical_symbols()
    if name=='ML0': keep=[i for i,s in enumerate(sym) if s!='Cl']; return Atoms([sym[i] for i in keep],positions=pos[keep],cell=cell,pbc=True)
    T=name[3:]
    for i,s in enumerate(sym):
        if s=='Cl': pos[i,2]+= np.sign(pos[i,2]-8.0)*DZ[T]; sym[i]=T
    return Atoms(sym,positions=pos,cell=cell,pbc=True)
SPIN={'MOL_O2':{'O':1.0},'MOL_S2':{'S':1.0},'ATOM_N':{'N':3.0}}
TOTMAG={'MOL_O2':2,'MOL_S2':2,'ATOM_N':3}
def load(): return json.load(open('state2.json')) if os.path.exists('state2.json') else {}
def chunk(name,deadline):
    st=load(); js=st.setdefault(name,{'done':False,'chunks':0}); 
    if js['done']: return
    left=deadline-time.time()-15
    if left<40: return 'stop'
    f=f'{name}.cur.xyz'; at=read(f) if os.path.exists(f) else build(name)
    mol=name.startswith('MOL_') or name=='ATOM_N'
    ex={'electrons':{'conv_thr':1e-6,'mixing_beta':0.4}}
    if name in SPIN: ex.setdefault('system',{})['tot_magnetization']=TOTMAG[name]
    res=run_pw(at,name,calc='relax',kpts=((1,1,1) if mol else (6,6,1)),magmom=SPIN.get(name),
               max_seconds=int(min(250,left)),nstep=60,vdw='dft-d3',extra=ex)
    js['chunks']+=1; js['E_Ry']=res['E']; js['time']=js.get('time',0)+res['time']
    if res['atoms'] is not None: write(f,res['atoms'])
    if res['converged'] and res['done']: js['done']=True
    st[name]=js; json.dump(st,open('state2.json','w'),indent=1)
    print(name,{k:res[k] for k in ('E','converged','done')},'t=%.0fs'%res['time'],flush=True)
if __name__=='__main__':
    deadline=time.time()+float(sys.argv[1])
    for name in sys.argv[2:]:
        while not load().get(name,{}).get('done',False):
            if chunk(name,deadline)=='stop' or time.time()>deadline-40: print('time budget reached'); sys.exit(0)
