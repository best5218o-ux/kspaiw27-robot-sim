"""도달 조건을 함께 지키는 출동 기준.
예상 활동시간 + P(도달할 때 타고 있음) x [k20(소방대 도착 20분 안) + k30(30분 안)] >= lam x 편도.
k20, k30은 화재의 무리(공동주택, 그 밖의 주거, 비주거)마다 두고, 2021~2024년 화재에서 무리마다 20분·30분 안 도달 수가 고정 범위 이상이 되게 정한다."""
t0=time.time(); SO21=V10+'sim21_%d.so'%int(time.time())
c=open(V10+'sim20.c').read()
c=c.replace('double*wt,double*st){','double*wt,double*st,const double*K2,const double*K3,const int*cl,const double*fl){',1)
c=c.replace('double fr[2048];','for(int z=0;z<24;z++)st[z]=0; double fr[2048];',1)
c=c.replace('if(u==0)v+=(ek[j]==0?T<=36.:T<=cr[i]+30.)?al*p:0; else','if(u==0)v+=((ek[j]==0?T<=26.:T<=cr[i]+20.)?K2[i]*p/cap:0)+((ek[j]==0?T<=36.:T<=cr[i]+30.)?K3[i]*p/cap:0); else',1)
c=c.replace('if(in<=cr[i]+30)early++;','if(in<=cr[i]+30){early++; st[7+3*cl[i]+1]++;} if(in<=cr[i]+20)st[7+3*cl[i]]++; st[7+3*cl[i]+2]++;',1)
c=c.replace('  if(!send)continue;','  if(ek[j]==0&&bd<=fl[i])send=1;\n  if(!send)continue;',1)
assert 'bd<=fl[i]' in c and 'K2[i]*p' in c and 'cl[i]+1]++' in c and 'st[z]=0' in c
open(V10+'sim21.c','w').write(c); print(subprocess.run(['gcc','-O3','-march=native','-shared','-fPIC','-o',SO21,V10+'sim21.c','-lm'],capture_output=True,text=True).stderr[:400])
SM21=ctypes.CDLL(SO21).sim; SM21.restype=ctypes.c_int
mid_=L['장소중분류'].values; big_=L['장소대분류'].values
CLS=np.where(mid_=='공동주택',0,np.where(big_=='주거',1,2)).astype(np.int32); CN=['공동주택','그 밖의 주거','비주거']
print('무리',{CN[z]:int((okb&(CLS[i5]==z)).sum()) for z in range(3)},pd.Series(mid_[big_=='주거']).value_counts().to_dict())
def S21(p,rows,kp=None,fl=None,full=False,**k):
    """S16과 같은 인자. kp=(k20 3개, k30 3개)"""
    ex={}
    if kp is not None: K2=np.asarray(kp[:3],float)[CLS[p['i']]]; K3=np.asarray(kp[3:],float)[CLS[p['i']]]
    else: K2=K3=np.zeros(p['n'])
    K2=db(K2); K3=db(K3); cl=np.ascontiguousarray(CLS[p['i']],np.int32); s24=np.zeros(24); FL=db(np.asarray(fl if fl is not None else [-1.]*3,float)[CLS[p['i']]])
    def call(*a):
        a=list(a); a[-1]=ptr(s24); return SM21(*a,ptr(K2),ptr(K3),ptr(cl),ptr(FL))
    old=globals()['SM16']; g=S16.__globals__
    # S16의 준비 과정을 그대로 쓰되 계산기만 바꾼다(스레드마다 따로 부르지 않는다)
    g['SM16']=call
    try: r=S16(p,rows,full=full,**k)
    finally: g['SM16']=old
    return (r[0],s24[:7].copy(),*r[2:],s24) if full else (r[0],s24)
def sum21(h,r,PKx=None,ys=None,**k): return sum(S21((PKx or PKH)[y,h],r,**k)[1] for y in(ys or ys4))
def fit21(rows,kp,ref,kind='ai',ys=None,PKx=None,it=17,TV=None,**c):
    RH=rowsH(rows); o={}; T=np.zeros(24); base=TB2 if kind=='tab2' else {}
    for h in HQ:
        r=RH[h]; tv=TV[h] if TV else sum21(h,r,PKx,ys,**ref)[6]; f=lambda z:sum21(h,r,PKx,ys,b=z,kp=kp,**base,**c)[6]
        b=solve(f,tv,0.,1.6,it=it); o[h]=dict(base,b=b,kp=kp,**c); T+=sum21(h,r,PKx,ys,**o[h])
    return o,T
def train_kp(rows,ref,kind='ai',ys=None,PKx=None,n=14,kp0=None,log=True,hold=(),tol=.997,**c):
    """무리마다 20분·30분 안 도달 수가 고정 범위와 같거나 많아지는 가장 작은 가산값"""
    RH=rowsH(rows); FT={h:sum21(h,RH[h],PKx,ys,**ref) for h in HQ}; F_=sum(FT.values()); TV={h:v[6] for h,v in FT.items()}
    kp=np.array(kp0 if kp0 is not None else [20.]*3+[25.]*3,float)
    for q in range(n):
        o,T=fit21(rows,kp,ref,kind,ys,PKx,TV=TV,it=13,**c); r=np.array([T[7+3*z+m]/F_[7+3*z+m] for m in(0,1) for z in range(3)])
        if log: print(q,'가산',kp.round(1),'20분·30분 비',r.round(3),'활동',round(T[4]/F_[4],4),round(time.time()-t0),flush=True)
        r[list(hold)]=1.
        if q==n-1 or (np.all(r>=tol) and np.all((r<=1.006)|(kp<1))): break
        kp=np.clip(kp+np.clip((1.002-r)*(900. if q<6 else 600. if q<25 else 900.),-25,40),0,600)
    return kp,o,T,F_
# 검산: 가산을 0으로 둔 값이 앞의 계산기와 같은지
a=S16(p25,XJ,**{**dict(b=.02)})[1]; b=S21(p25,XJ,b=.02)[1]; print('검산',a[:2],b[:2],a[4],b[4])
tt=time.time(); o,T=fit21(XJ,[20.]*3+[20.]*3,kF); print('한 번',round(time.time()-tt,1),'초',T.round(0))

def full21(rows,ko,PK=None,p=None):
    """2025년(또는 p) 화재별 결과: 도달 여부, 도달 시각(소방대 도착 뒤 분), 활동 분, 출동 여부"""
    RH=rowsH(rows); P=p25 if p is None else p; PK=PK or PK5; ps=pd.Series(np.arange(P['n']),index=P['i']); n=P['n']; hit=np.zeros(n,bool); lag_=np.full(n,1e9); act=np.zeros(n); go=np.zeros(n,bool); st=np.zeros(24)
    for h in HQ:
        q_=PK[h]; r=S21(q_,RH[h],full=True,**ko[h]); j=ps.loc[q_['i']].values; cap=ko[h].get('cap',90.); e=np.clip(q_['e'],0,2880); ok=q_['ok'].astype(bool); A_,E_=r[2],r[3]; h_=ok&(E_<e)&(r[4]>=0); hit[j]=h_; lag_[j]=np.where(h_,E_-q_['cr'],1e9); act[j]=np.where(h_,np.minimum(e-E_,cap),0); go[j]=r[4]>=0; st+=r[-1]
    return dict(hit=hit,lag=lag_,act=act,go=go,st=st)
LMT=(10,15,20,25,30,45,60)
def table21(F_,sets,names):
    d={}
    for k,m in sets.items():
        d[k]={f'{t}분':[round(float(100*(F_[n]['lag'][m]<=t).mean()),2) for n in names] for t in LMT}; d[k]['완진 전']=[round(float(100*F_[n]['hit'][m].mean()),2) for n in names]; d[k]['활동']=[round(float(F_[n]['act'][m].sum()/60)) for n in names]
    return d
