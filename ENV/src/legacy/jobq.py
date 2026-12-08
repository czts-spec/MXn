import sys, os, json, time, math
sys.path.insert(0,'/home/claude/calc')
os.environ.update(OMPI_ALLOW_RUN_AS_ROOT='1',OMPI_ALLOW_RUN_AS_ROOT_CONFIRM='1',OMP_NUM_THREADS='1')
from ase import Atoms
from ase.build import bulk
from ase.io import read, write
from qe_run import run_pw
S3 = math.sqrt(3)
def hexcell(a,c): return [[a,0,0],[-a/2,a*S3/2,0],[0,0,c]]
def build(kind, el):
    a_rs = {'V':4.14,'Ti':4.24,'X':0}[el]
    if kind=='MN':  return bulk(f'{el}N','rocksalt',a=a_rs)
    if kind=='M':   return bulk('V','bcc',a=3.00) if el=='V' else bulk('Ti','hcp',a=2.95,c=4.68)
    if kind=='Cl2': return Atoms('Cl2',positions=[[6,6,5.0],[6,6,7.0]],cell=[12,12,12],pbc=True)
    if kind=='MCl2':
        a,c = {'V':(3.60,5.84),'Ti':(3.56,5.88)}[el]
        return Atoms([el,'Cl','Cl'], scaled_positions=[(0,0,0),(1/3,2/3,0.25),(2/3,1/3,-0.25)], cell=hexcell(a,c), pbc=True)
    if kind in ('M2NCl2_A','M2NCl2_B'):
        a,c = {'V':(3.00,8.40),'Ti':(3.20,8.80)}[el]
        z1 = 1.05/c; w = 2.55/c
        top = (0,0,w) if kind.endswith('A') else (2/3,1/3,w)
        bot = (-top[0],-top[1],-w)
        return Atoms(['N',el,el,'Cl','Cl'], scaled_positions=[(0,0,0),(1/3,2/3,z1),(2/3,1/3,-z1),top,bot], cell=hexcell(a,c), pbc=True)
KPR = {'M':(6,6,6),'Cl2':(1,1,1),'MN':(6,6,6),'MCl2':(4,4,3),'M2NCl2_A':(5,5,2),'M2NCl2_B':(5,5,2)}
KPF = {'M':(10,10,10),'Cl2':(1,1,1),'MN':(10,10,10),'MCl2':(6,6,4),'M2NCl2_A':(8,8,3),'M2NCl2_B':(8,8,3)}
MAG = {'X':{'Cl2':None},'V':{'M':None,'MN':None,'MCl2':{'V':1.5},'M2NCl2_A':None,'M2NCl2_B':None},
       'Ti':{'M':None,'MN':None,'MCl2':{'Ti':0.5},'M2NCl2_A':None,'M2NCl2_B':None}}
def load(): return json.load(open('state.json')) if os.path.exists('state.json') else {}
def save(s): json.dump(s,open('state.json','w'),indent=1)
def chunk(el, kind, deadline):
    label=f'{el}_{kind}'; st=load(); js=st.setdefault(label,{'stage':'relax','done':False,'chunks':0})
    if js['done']: return
    f=f'{label}.cur.xyz'
    atoms = read(f) if os.path.exists(f) else build(kind,el)
    left = deadline-time.time()-15
    if left<40: return 'stop'
    ex={'cell':{'cell_dofree':'all','press_conv_thr':1.0},'electrons':{'conv_thr':1e-6,'mixing_beta':0.5}}
    if js['stage']=='relax':
        res = run_pw(atoms,label,calc=('relax' if kind=='Cl2' else 'vc-relax'),kpts=KPR[kind],magmom=MAG[el][kind],max_seconds=int(min(250,left)),
                     nstep=80,vdw='dft-d3',extra=ex)
        js['chunks']+=1; js['time']=js.get('time',0)+res['time']
        if res['atoms'] is not None: write(f,res['atoms']); js['cell']=[round(float(x),4) for x in res['atoms'].cell.cellpar()]
        if res['converged'] and res['done']: js['stage']='final'
        print(label,'relax',{k:res[k] for k in ('E','mag','converged','done')},'cell',js.get('cell'),flush=True)
    else:
        lab=label+'_final'
        ex['electrons']['conv_thr']=1e-8
        res = run_pw(atoms,lab,calc='scf',kpts=KPF[kind],magmom=MAG[el][kind],max_seconds=int(min(250,left)),vdw='dft-d3',extra=ex)
        js['time']=js.get('time',0)+res['time']
        if res['done'] and res['E'] is not None:
            js['E_Ry']=res['E']; js['mag']=res['mag']; js['done']=True
        print(label,'final',{k:res[k] for k in ('E','mag','done')},flush=True)
    save(st)
if __name__=='__main__':
    t0=time.time(); deadline=t0+float(sys.argv[1]); order=sys.argv[2:]
    for item in order:
        el,kind=item.split(':')
        while not load().get(f'{el}_{kind}',{}).get('done',False):
            if chunk(el,kind,deadline)=='stop': print('time budget reached'); sys.exit(0)
            if time.time()>deadline-40: print('time budget reached'); sys.exit(0)
