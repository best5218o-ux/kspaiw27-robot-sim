"""이른 도달을 함께 보는 출동 기준. 예상 활동시간 + kap x (소방대 도착 30분 안에 도달할 때 불이 타고 있을 확률) >= lam x 편도 주행시간.
kap는 이른 도달 1건을 활동 몇 분으로 치는지이며, 2021~2024년 이른 도달 수가 고정 범위와 같아지는 값으로 정한다. lam은 calc15처럼 본부마다 주행시간을 고정 범위와 같게 정한다."""
t0=time.time(); import subprocess
c=open('/home/claude/kspaiw27-robot-sim/calc14/sim16.c').read()
c=c.replace('if(u==0)v+=al*p; else','if(u==0)v+=(ek[j]==0?T<=36.:T<=cr[i]+30.)?al*p:0; else').replace('if(in<=cr[i]+10)early++;','if(in<=cr[i]+30)early++;')   # 신고 때는 소방대가 언제 도착할지 모르므로 도착 중앙값 6분을 더한 신고 뒤 36분으로 본다
assert c.count('30.')>=1 and '36.' in c and 'cr[i]+30)' in c; open(V10+'sim20.c','w').write(c); print(subprocess.run(['gcc','-O3','-march=native','-shared','-fPIC','-o',V10+'sim20.so',V10+'sim20.c','-lm'],capture_output=True,text=True).stderr[:300])
SM16=ctypes.CDLL(V10+'sim20.so').sim; SM16.restype=ctypes.c_int
KAP=40.; ALK=lambda cap=90.,k=None:(KAP if k is None else k)/((KAP if k is None else k)+cap); LAMK=lambda o:o['b']/(1-o.get('al',0.))*o.get('cap',90.)
fitH0=fitH if 'fitH0' not in globals() else fitH0
def fitK(rows,kind,ref,k=None,**c):
    if kind not in('two','two3'): c['al']=ALK(c.get('cap',90.),k)
    return fit2K(rows,ref,k=k,**c) if kind=='two3' else fitH0(rows,kind,ref,**c)
un0=~((ctl[np.concatenate([LM[y][0] for y in ys4]+[LM[2025][0]])]<=np.concatenate([LM[y][1] for y in ys4]+[LM[2025][1]]))&(ctl[np.concatenate([LM[y][0] for y in ys4]+[LM[2025][0]])]>0)); T0_=np.concatenate([LM[y][1] for y in ys4]+[LM[2025][1]])
RT_=(1.,1.5,2.,3.,4.,6.,8.,12.); WG=(10.,15.,20.,25.,30.,40.)
def dropQ(o):
    for p in [*PKH.values(),*PK5.values()]:
        for q in [q for q in p if isinstance(q,tuple) and q and q[0]=='Q' and q[2]==id(o)]: p.pop(q)
from concurrent.futures import ThreadPoolExecutor
def fit2K(rows,ref,k=None,ys=None,PKx=None,wg=None,rg_=None,**c):
    """2단계 규칙(초진 정보를 씀): 신고 때 관할이거나 편도 L1분 이내, 신고 w분 뒤에도 초진되지 않았으면 편도 L2분까지. 본부마다 48가지 중 활동시간 + kap x 이른 도달 수가 가장 큰 것"""
    kk=KAP if k is None else k; RHx=rowsH(rows); best={h:((False,-1e9),None) for h in HQ}; TV={h:sumH(h,RHx[h],6,PKx,ys,**ref) for h in HQ}; EX2=globals().setdefault('EX2_',ThreadPoolExecutor(2))
    for w in (wg or WG):
        base=np.where(un0&(T0_>=w),.9,0.)[:,None]*np.ones((1,LQT.shape[1]))
        for r in (rg_ or RT_):
            K0=dict(own0=1,Pa=np.full_like(P0,.9/r),LQm=base,**c)
            def one(h):
                rr=RHx[h]; tv=TV[h]; f=lambda z:sumH(h,rr,6,PKx,ys,b=z,**K0); b=solve(f,tv,0.,3.,it=16); s=sum(S16((PKx or PKH)[y,h],rr,b=b,**K0)[1] for y in(ys or ys4)); return h,abs(s[6]-tv)/max(tv,1.),s[4]+kk*s[2],b
            for h,e,a,b in EX2.map(one,HQ):
                z=(e<=.02,a if e<=.02 else -e)
                if z>best[h][0]: best[h]=(z,dict(w=w,r=r,b=b,L1=.9/r/b if b else 1e9,L2=.9/b if b else 1e9))
        dropQ(base)
    return {h:dict(own0=1,b=g['b'],Pa=np.full_like(P0,.9/g['r']),LQm=np.where(un0&(T0_>=g['w']),.9,0.)[:,None]*np.ones((1,LQT.shape[1])),**c) for h,(_,g) in best.items()},{h:g for h,(_,g) in best.items()}
def erl(ko,rows,pf=None): RHx=rowsH(rows); return sum(S16(PKH[y,h],RHx[h],**ko[h])[1][2] for y in ys4 for h in HQ)
fxE=sum(S16(PKH[y,h],rowsH(XJ)[h],**kF)[1][2] for y in ys4 for h in HQ); CV=[]
def ent16(rows,ko,PK=None,p=None):
    RHx=rowsH(rows); P=p25 if p is None else p; ps=pos25 if p is None else pd.Series(np.arange(P['n']),index=P['i']); E_=np.full(P['n'],1e9)
    for h in HQ: r=S16((PK or PK5)[h],RHx[h],full=True,**ko[h]); E_[ps.loc[(PK or PK5)[h]['i']].values]=r[3]
    return E_
ENT={'제안|고정':S16(p25,XJ,full=True,**kF)[3]}
def rk(nm,rows,ko): runH(nm,rows,ko); ENT[nm]=ent16(rows,ko); HT['30'+nm]=HT[nm]&(ENT[nm]-p25['cr']<=30); R[nm]['이른']=round(float(100*HT['30'+nm][okb].mean()),1); return R[nm]
HT['30제안|고정']=HT['제안|고정']&(ENT['제안|고정']-p25['cr']<=30); R['제안|고정']['이른']=round(float(100*HT['30제안|고정'][okb].mean()),1)
KC={}
for kk in (0.,5.,10.,20.,30.,40.,50.,60.,90.,150.):
    ko=fitK(XJ,'ai',kF,k=kk); KC[kk]=ko; nm=f'K|{kk:g}'; rk(nm,XJ,ko); CV.append(dict(kap=kk,훈련이른비=float(erl(ko,XJ)/fxE),활동=float(R[nm]['활동']),이른=R[nm]['이른'],CI활동=[float(x) for x in ciw(nm,'제안|고정')],CI이른=[float(x) for x in cir('30'+nm,'30제안|고정',okb)],긴=float(R[nm]['긴']),전체=float(R[nm]['전체']),헛=float(R[nm]['헛']))); print(CV[-1],round(time.time()-t0),flush=True)
