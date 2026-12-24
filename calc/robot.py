"""소방 4족보행로봇 40대의 거점 비교 — 논문의 모든 수치.
도달: 첫째 로봇이 기준 시간 c(20분 또는 30분) 안에 닿고, 둘째가 c 안이나 첫째 도착 뒤 L분 안에 닿는다(둘째 ≤ max(c, 첫째+L)).
  L=0 동시 임무, L=24 교대 임무(LR), L=∞ 1대 임무(둘째를 보지 않음)
로봇은 자기 소방본부 안에서만 출동한다. 본부마다 2대 이상, 모두 40대.
배치: 도달 사건 수(20분 + 30분)가 가장 큰 거점을 본부 안 소방서의 모든 조합(같은 소방서에 여러 대 허용)에서 고른다. 값이 같으면 자료 순서.
  A 특수대응단안 / B 사건순안 / S·R·P 1대·교대·동시 맞춤안 / H 혼합안(본부마다 1대는 특수대응단, 나머지는 교대 임무에 맞춰 소방서)
  D 참고: 본부별 2대 조건을 1대로 푼 1대 임무의 최적"""
import itertools,json,time,numba as nb
from run5 import *
from core import hqmap
r1=lambda v:round(float(v),1); hqo=np.array(list(hq_of),dtype=object); idx={h:np.where(hqo==h)[0] for h in HQ}; t0=time.time(); O={}
LM=60; INF=LM+1; LR=24; NL=LM+2; KIND=('any','split','pair')   # 허용 지연은 0~60분 정수, 61번은 ∞
def save(k,v,show=True):
    O[k]=v
    if show: print(k,json.dumps(v,ensure_ascii=False)[:1400],round(time.time()-t0),flush=True)

# ── 도달률 ──
def first2(x,T,H,hm,own_=True):
    js=np.repeat(np.arange(len(x)),np.asarray(x)); R=np.asarray(T,dtype=np.float64)[js]
    if own_: R=np.where(np.asarray(H)[js][:,None]==hm[None,:],R,9e8)
    return np.partition(R,1,axis=0)[:2]
def reach(t,d,c,L):
    ok=t[0]<=c
    if L!=INF: ok=ok&(t[1]<=np.maximum(c,t[0]+L))
    return 100*d[ok].sum()/d.sum()

# ── 본부 안 전수 ──
@nb.njit(cache=True)
def enum(T,w,n,cs,oi,ow,NL,fx):
    """T: 소방서×지점(분). 모든 중복조합을 돌며 목적 o(= Σ ow·v[oi])마다 (전체, 모두 다른 곳, 두 대 이상 한 곳)의 최댓값과 조합을 돌려준다. fx: 이미 둔 로봇의 주행시간(없으면 1e9)"""
    nj,ni=T.shape; no=oi.shape[0]; best=np.full((3,no),-1.); arg=np.zeros((3,no,n),np.int64); c=np.zeros(n,np.int64); v=np.zeros(NL)
    while True:
        v[:]=0
        for i in range(ni):
            a=fx[i]; b=1e9
            for k in range(n):
                t=T[c[k],i]
                if t<a: b=a; a=t
                elif t<b: b=t
            for q_ in range(cs.shape[0]):
                if a<=cs[q_]:
                    v[NL-1]+=w[i]
                    if b<=cs[q_]: v[0]+=w[i]
                    else:
                        L=int(np.ceil(b-a-1e-9))
                        if L<NL-1: v[L]+=w[i]
        for L in range(1,NL-1): v[L]+=v[L-1]
        s=True
        for k in range(1,n):
            if c[k]==c[k-1]: s=False
        for o in range(no):
            z=0.
            for m in range(oi.shape[1]): z+=ow[o,m]*v[oi[o,m]]
            for g in (0,1 if s else 2):
                if z>best[g,o]+1e-7:
                    best[g,o]=z
                    for k in range(n): arg[g,o,k]=c[k]
        k=n-1
        while k>=0 and c[k]==nj-1: k-=1
        if k<0: return best,arg
        c[k:]=c[k]+1
OBJ={**{L:((L,1.),) for L in range(NL)}}; ON={k:i for i,k in enumerate(OBJ)}
oi=np.zeros((len(OBJ),1),np.int64); ow=np.zeros((len(OBJ),1))
for i,v in enumerate(OBJ.values()):
    for m,(L,w) in enumerate(v): oi[i,m]=L; ow[i,m]=w
class Best:
    def __init__(s,d,T=TP,hm=home,cs=(20,30),nmin=2,nmax=6,small=None):
        s.cs=cs; s.R={}; s.nmin=nmin
        for h in HQ:
            js=idx[h]; ii=np.where((hm==h)&(d>0))[0]; Z=np.asarray(T,dtype=np.float64)[np.ix_(js,ii)].copy(); ii_=Z.min(0)<=max(cs); Z=np.ascontiguousarray(Z[:,ii_]); w=d[ii][ii_].astype(np.float64)
            s.R[h]={n:enum(Z,w,n,np.array(cs,dtype=np.float64),oi,ow,NL,np.full(Z.shape[1],1e9)) for n in range(nmin,(nmax if small is None or h.startswith('경기') else small)+1)}
    def counts(s,k,kind='any',p=40):
        """본부마다 nmin대 이상, 모두 p대일 때 도달이 가장 큰 본부별 대수(동적계획)"""
        g=KIND.index(kind); o=ON[k]; st={0:(0.,{})}; ex=p-s.nmin*len(HQ)
        for h in HQ:
            ne={}
            for u,(v,pl) in st.items():
                for n in s.R[h]:
                    if u+n-s.nmin<=ex:
                        z=v+s.R[h][n][0][g,o]
                        if z>ne.get(u+n-s.nmin,(-1,))[0]+1e-7: ne[u+n-s.nmin]=(z,{**pl,h:n})
            st=ne
        return st[ex][1]
    def pick(s,k,al,kind='any'):
        g=KIND.index(kind); o=ON[k]; x=np.zeros(ns,int)
        for h in HQ:
            for z in s.R[h][al[h]][1][g,o]: x[idx[h][z]]+=1
        return x
TS=np.nan_to_num(np.load('tt_special_min.npy'),nan=999); hs=np.array(list(pd.read_csv('special_units.csv')['본부']),dtype=object)
def special(al):
    x=np.zeros(len(hs),int)
    for h in HQ:
        j=np.where(hs==h)[0]; n=al[h]
        if len(j)==1: x[j[0]]=n
        else: x[j[0]]=n//2; x[j[1]]=n-n//2
    return x
def busiest(d,al,T=TP,hm=home):
    """본부 안에서 가장 가까운 소방서에 사건을 붙여 세고, 많은 소방서부터 1대씩"""
    x=np.zeros(ns,int)
    for h in HQ:
        js=idx[h]; ii=np.where(hm==h)[0]; n=np.zeros(ns); np.add.at(n,js[np.argmin(T[np.ix_(js,ii)],axis=0)],d[ii]); js=js[np.argsort(-n[js],kind='stable')]
        for k in range(al[h]): x[js[k%len(js)]]+=1
    return x
TA=np.vstack([TP,TS]); HA=np.concatenate([hqo,hs]); LAT=np.concatenate([S.lat.values,pd.read_csv('special_units.csv').lat.values]); LON=np.concatenate([S.lon.values,pd.read_csv('special_units.csv').lon.values])
def hybrid(L,d,al,T=TA,hm=home,cs=(20,30)):
    """본부마다 1대는 특수대응단(두 곳인 본부는 더 나은 쪽), 나머지는 소방서의 모든 조합에서 지연 L에 맞춰 고른다. 앞 242칸 소방서, 뒤 21칸 특수대응단"""
    x=np.zeros(ns+len(hs),int); T=np.asarray(T,dtype=np.float64)
    for h in HQ:
        js=idx[h]; ii=np.where((hm==h)&(d>0))[0]; Z=np.ascontiguousarray(T[np.ix_(js,ii)]); best=(-1.,0,None)
        for s_ in ns+np.where(hs==h)[0]:
            v,g=enum(Z,d[ii].astype(np.float64),al[h]-1,np.array(cs,dtype=np.float64),oi,ow,NL,T[s_,ii].copy())
            if v[0,ON[L]]>best[0]+1e-7: best=(v[0,ON[L]],s_,g[0,ON[L]].copy())
        x[best[1]]+=1
        for z in best[2]: x[js[z]]+=1
    return x
def plans(d,B_,al,T=TP,hm=home,TSp=TS): return {'A':(special(al),TSp,hs),'B':(busiest(d,al,T,hm),T,hqo),'S':(B_.pick(INF,al),T,hqo),'R':(B_.pick(LR,al),T,hqo),'P':(B_.pick(0,al),T,hqo),'H':(hybrid(LR,d,al,np.vstack([T,TSp]),hm),np.vstack([T,TSp]),HA)}
MIS={'1대':INF,f'교대 {LR}분':LR,'교대 48분':48,'동시':0}
def score(PL,d,hm=home,own_=True,f=None,cs=(20,30)):
    o={}
    for k,(x,T,H) in PL.items():
        t=first2(x,T if f is None else f(T),H,hm,own_)
        for m,L in MIS.items():
            for c in cs: o.setdefault(f'{m} {c}',{})[k]=reach(t,d,c,L)
    return o
rd=lambda o:{a:{k:r1(v) for k,v in b.items()} for a,b in o.items()}
def km(a,b): p=np.pi/180; la1,lo1,la2,lo2=LAT[a]*p,LON[a]*p,LAT[b]*p,LON[b]*p; return 12742*np.arcsin(np.sqrt(np.sin((la2-la1)/2)**2+np.cos(la1)*np.cos(la2)*np.sin((lo2-lo1)/2)**2))
def gaps(x,sp=False):
    """본부 안 가장 가까운 두 로봇의 직선거리(km). x는 소방서 242칸, 혼합안은 263칸, 특수대응단안은 21칸(sp=True)"""
    x=np.concatenate([np.zeros(ns,int),x]) if sp else np.asarray(x); H=HA[:len(x)]; return {h:min(km(a,b) for a,b in itertools.combinations(np.repeat(np.where(H==h)[0],x[H==h]),2)) for h in HQ}
gap=lambda x,sp=False:float(np.median(list(gaps(x,sp).values())))
SP=json.load(open('speed.json')); corr=lambda T:np.where(np.asarray(T)>900,999,T*np.interp(T,SP['x'],SP['y']))

if __name__=='__main__':
    B0=Best(dP); print('전수',round(time.time()-t0)); MN=(('1대',INF),('교대',LR),('동시',0))
    AL={n:B0.counts(k) for n,k in MN}; save('도달이 가장 큰 본부별 대수(2대가 아닌 곳)',{n:{h:v for h,v in a.items() if v!=2} for n,a in AL.items()}); al=AL['교대']; assert all(a==al for a in AL.values())
    PL=plans(dP,B0,al); x1,g1=mex2(dP,q=0.,K=1,same=True,minhq=1,xmax=1); x2,g2=mex2(dP,q=0.,K=1,same=True,minhq=2,xmax=1); PL['D']=(x1,TP,hqo); tS=[first2(x,TP,hqo,home) for x in (PL['S'][0],x2)]; save('S를 정수계획으로 따로 풀어 견줌',[sum(reach(t,dP,c,INF) for c in (20,30)) for t in tS]+[g1,g2]); KS=list(PL); K6=KS[:6]
    save('D의 본부별 대수',{h:int(x1[idx[h]].sum()) for h in HQ}); save('D에서 1대뿐인 본부',[h for h in HQ if x1[idx[h]].sum()==1]); save('경기남부 사건 비중(%)',r1(100*dP[home=='경기재난안전본부'].sum()/dP.sum())); save('곳수',{k:int((np.asarray(v[0])>0).sum()) for k,v in PL.items()}); M0=score(PL,dP); save('표 1',rd(M0))
    save('간격 중앙값(km)',{k:r1(gap(PL[k][0],k=='A')) for k in KS if k!='D'}); wH=np.array([dP[home==h].sum() for h in HQ])
    def wmed(g): v=np.array(list(g.values())); o=np.argsort(v); return float(v[o][np.searchsorted(np.cumsum(wH[o]),wH.sum()/2)])
    save('간격의 본부별 흩어짐(km): 최소, 사분위, 최대, 사건으로 무게 준 중앙값',{k:[r1(z) for z in np.percentile(list(gaps(PL[k][0]).values()),(0,25,50,75,100))]+[r1(wmed(gaps(PL[k][0])))] for k in ('S','R','H')})
    save('본부별 간격(km)',{k:{h:r1(v) for h,v in gaps(PL[k][0],k=='A').items()} for k in K6},False); nmA=list(S['본부']+' '+S['소방서'])+list(pd.read_csv('special_units.csv')['조직']); save('거점',{k:[f"{nmA[j]}×{v}" for j,v in enumerate(np.concatenate([np.zeros(ns,int),PL[k][0]]) if k=='A' else PL[k][0]) if v] for k in KS},False)
    # ── 다른 해: 2023~2024년으로 고르고 2025년으로 채점 ──
    N=pd.read_csv('emd_new.csv',dtype={'emd':str,'gu':str}); N['emd']=N['emd'].fillna('').replace('nan',''); D_=np.nan_to_num(np.load('tt_new_min.npy'),nan=999); T2=np.hstack([TP,D_[:ns]]); TS2=np.hstack([TS,D_[ns:]]); good=(D_[:ns].min(0)<900)
    home2=np.concatenate([home,np.array([hqmap(str(a),str(b)) or '' for a,b in zip(N['sido'],N['gu'])],dtype=object)]); P2=len(home2)
    Q=pd.read_csv('events_2023_2025.csv.gz',dtype=str,keep_default_na=False); pid={**{f"{u}|{e}":i for i,(u,e) in enumerate(zip(E['unit'],E['emd'].fillna('').astype(str)))},**{f"{u}|{e}":P+i for i,(u,e) in enumerate(zip(N['unit'],N['emd']))}}; Q['pt']=(Q['unit']+'|'+Q['emd']).map(pid)
    def dy(y):
        z=Q[(Q.yr==y)&(Q.d=='narrow')]; v=np.zeros(P2); c=z[z.pt.notna()].groupby('pt').size(); v[c.index.astype(int)]=c.values; v[np.r_[np.zeros(P,bool),~good]]=0; return v
    ug=np.zeros(P2); ug[:P]=np.r_[np.zeros(A.P_r),dP[A.P_r:]]; V={y:dy(y)+ug for y in ('2023','2024','2025')}; d25=V['2025']; assert np.abs(d25[:P]-dP).sum()<1e-6; tr=V['2023']+V['2024']
    BF=Best(tr,T2,home2); save('2023~24로 고른 대수(2대가 아닌 곳)',{n:{h:v for h,v in BF.counts(k).items() if v!=2} for n,k in MN})
    PF=plans(tr,BF,al,T2,home2,TS2); P25={k:(x,TS2 if k=='A' else np.vstack([T2,TS2]) if k=='H' else T2,H) for k,(x,T,H) in PL.items() if k!='D'}
    save('2023~24로 고름 → 2025',rd(score(PF,d25,home2))); save('바뀐 거점',{k:[int(((P25[k][0]>0)&(PF[k][0]==0)).sum()),int((P25[k][0]>0).sum())] for k in ('B','S','R','P','H')}); O['2025로 고름 → 2023·2024']={y:rd(score(P25,V[y],home2)) for y in ('2023','2024')}
    # ── 허용 지연: 나눔(모두 다른 소방서)·묶음(본부마다 한 소방서에 2대 이상)의 최적과 간격 ──
    LL=np.arange(LM+1); CT=np.asarray(corr(TP)); BC=Best(dP,CT); BA=Best(dP,cs=(15,25)); BD=Best(dP,cs=(25,35))
    def curve(BB,al,d,hm,T,own_=True):
        y={}
        for o in ('split','pair'):
            t=[first2(BB.pick(int(L),al,o),T,hqo,hm,own_) for L in LL]
            for c in BB.cs: y[o,c]=np.array([reach(t[L],d,c,L) for L in LL])
        return y
    lead=lambda a,b:next((int(L) for L in LL if (a[L:]>b[L:]).all()),99)
    def start(y,cs): r={str(c):lead(y['split',c],y['pair',c]) for c in cs}; r['평균']=lead(sum(y['split',c] for c in cs),sum(y['pair',c] for c in cs)); r[f'{LR}분에서 차이(%p)']=[r1(y['split',c][LR]-y['pair',c][LR]) for c in cs]; return r
    a4={h:2+(h in sorted(HQ,key=lambda h:-dP[home==h].sum())[:4]) for h in HQ}
    G={'기본':(B0,al,dP,home,TP),'2023~24로 고름 → 2025':(BF,al,d25,home2,T2),'2025로 고름 → 2023':(B0,al,V['2023'],home2,T2),'2025로 고름 → 2024':(B0,al,V['2024'],home2,T2),'속도 보정, 다시 고름':(BC,al,dP,home,CT),'속도 보정, 배치 그대로':(B0,al,dP,home,CT),'기준 15·25분':(BA,al,dP,home,TP),'기준 25·35분':(BD,al,dP,home,TP),'남는 4대를 사건 많은 네 본부에':(B0,a4,dP,home,TP),'다른 본부 로봇까지':(B0,al,dP,home,TP,False)}
    CV={k:curve(*v) for k,v in G.items()}; save('나눔이 묶음을 앞서기 시작하는 지연(분)',{k:start(CV[k],G[k][0].cs) for k in G}); save('다시 고른 간격(km): 1대·교대·동시',{k:[r1(gap(G[k][0].pick(L,G[k][1]))) for L in (INF,LR,0)] for k in G if not k.startswith('2025') and k not in ('속도 보정, 배치 그대로','다른 본부 로봇까지')})
    GP={n:[gap(BB.pick(int(L),al)) for L in range(NL)] for n,BB in (('2025',B0),('2023~24',BF),('속도 보정',BC))}; save('지연별 최적 간격(km)',{n:{**{str(L):r1(v[L]) for L in (0,5,10,15,20,24,30,36,42,45,48,60)},'1대':r1(v[INF])} for n,v in GP.items()})
    tt={k:first2(*PL[k],home) for k in K6}; bL=[first2(B0.pick(int(L),al),TP,hqo,home) for L in LL]; yL={k:{c:np.array([reach(bL[L] if k=='최적' else tt[k],dP,c,int(L)) for L in LL]) for c in (20,30)} for k in ('최적',*K6)}
    save('실제 지연에 따른 도달률(배치 그대로)',{str(L):{k:[r1(v[c][L]) for c in (20,30)] for k,v in yL.items()} for L in (0,5,10,15,16,17,18,20,24,30,36,48,60)}); save('교대 맞춤안이 동시 맞춤안을 앞서기 시작하는 실제 지연(분)',{'20':lead(yL['R'][20],yL['P'][20]),'30':lead(yL['R'][30],yL['P'][30]),'평균':lead(yL['R'][20]+yL['R'][30],yL['P'][20]+yL['P'][30])})
    save('남는 4대를 사건 많은 네 본부에(3대씩)',rd(score(plans(dP,B0,a4),dP)))
    # ── 출동 범위와 조건 ──
    near=np.empty(P,int)
    for h in HQ: ii=np.where(home==h)[0]; near[ii]=idx[h][np.argmin(TP[np.ix_(idx[h],ii)],axis=0)]
    save('소방서 관할만, 1대 임무',{str(c):{'A(본부 안)':r1(M0[f'1대 {c}']['A']),**{k:r1(100*dP[(PL[k][0][near]>0)&(TP[near,np.arange(P)]<=c)].sum()/dP.sum()) for k in ('B','S','R','P')}} for c in (20,30)})
    exec(open('events.py',encoding='utf-8').read())
    CH={}; PX={k:PL[k] for k in K6}
    for c in (10,15,25,45): CH[f'기준 {c}분']=score(PX,dP,cs=(c,))
    CH['속도 보정']=score(PX,dP,f=corr); CH['다른 본부 로봇까지']=score(PX,dP,own_=False)
    for n,d in ED.items(): CH[n]=score(PX,d)
    CH['2023~24로 고름 → 2025']=score(PF,d25,home2); CH['남는 4대를 네 본부에']=score(plans(dP,B0,a4),dP)
    for y in ('2023','2024'): CH[f'{y}년으로 채점']=score(P25,V[y],home2)
    save('조건을 바꿀 때 A보다 낮은 경우',{k:[f"{n} {m}: {v[k]:.1f} < {v['A']:.1f}" for n,o in CH.items() for m,v in o.items() if v[k]<v['A']] for k in ('B','S','R','P','H')}); save('조건을 바꿀 때 임무별 맞춤안이 1위가 아닌 경우',[f"{n} {m}: {max(v,key=v.get)} {max(v.values()):.1f} > {v[w]:.1f}" for n,o in CH.items() for m,v in o.items() for w in [{'1대':'S',f'교대 {LR}분':'R','동시':'P'}.get(m.rsplit(' ',1)[0])] if w and max(v.values())-v[w]>.05]); O['조건별']={n:rd(o) for n,o in CH.items()}
    # ── 신고 순서 재현: 2대 임무는 두 대가 함께 비어 있어야 나간다 ──
    def rep(k,L,ch=120,runs=20,c=30,mult=1.0):
        x,T,H=PL[k]; js=np.repeat(np.arange(len(x)),np.asarray(x)); T=np.asarray(T); od={i:sorted((T[j,i],z) for z,j in enumerate(js) if H[j]==home[i]) for i in {p for _,p in EV}}; ok=n=0
        for s_ in range(runs):
            tau=Q100[np.random.default_rng(s_).integers(0,100,len(EV))]*mult; free=np.full(len(js),-1e9)
            for m,(t,i) in enumerate(EV):
                n+=1; q=[(v,z) for v,z in od[i] if free[z]<=t][:2]
                if not q or q[0][0]>c or L!=INF and (len(q)<2 or q[1][0]>max(c,q[0][0]+L)): continue
                ok+=1
                for v,z in q[:1 if L==INF else 2]: free[z]=t+tau[m]+ch
        return 100*ok/n
    save('신고 순서 재현(30분, 충전 2시간)',{n:{k:r1(rep(k,L)) for k in K6} for n,L in MN}); save('재현 1대 임무, 충전 0·1·2시간',{k:[r1(rep(k,INF,ch)) for ch in (0,60,120)] for k in ('A','P','S')})
    hv=lambda k,h,c,L:(lambda t,m:reach(t[:,m],dP[m],c,L))(first2(*PL[k],home),home==h)
    O['본부별']={h:{f'{m} {c}':{k:r1(hv(k,h,c,L)) for k in KS if not(k=='D' and L!=INF)} for m,L in MIS.items() for c in (20,30)} for h in HQ}
    save('P가 A보다 낮은 본부',{f'{m} {c}':[f"{h} {O['본부별'][h][f'{m} {c}']['P']}<{O['본부별'][h][f'{m} {c}']['A']}" for h in HQ if O['본부별'][h][f'{m} {c}']['P']<O['본부별'][h][f'{m} {c}']['A']] for m in ('1대',f'교대 {LR}분','동시') for c in (20,30)})
    # ── 반분 40회: 절반으로 고르고 나머지 절반으로 채점 ──
    rng=np.random.default_rng(11); W=dict.fromkeys(('P>A 1대','P>A 교대','P>A 동시','R>P 교대','S>P 1대','나눔>묶음 24분','묶음>나눔 0분','간격 1대>교대>동시'),0); HF=[]
    for _ in range(20):
        m=np.zeros(len(q),bool); m[rng.permutation(len(q))[:len(q)//2]]=True
        for u in (m,~m):
            a=A.dvec(q[u],.5); te=A.dvec(q[~u],.5); Bh=Best(a,small=4); ah=Bh.counts(LR); p_={'A':(special(ah),TS,hs),**{k:(Bh.pick(L,ah),TP,hqo) for k,L in (('S',INF),('R',LR),('P',0))}}; s_=score(p_,te); mm=lambda n,k:s_[f'{n} 20'][k]+s_[f'{n} 30'][k]; rl=f'교대 {LR}분'
            for n,l,a_,b_ in (('P>A 1대','1대','P','A'),('P>A 교대',rl,'P','A'),('P>A 동시','동시','P','A'),('R>P 교대',rl,'R','P'),('S>P 1대','1대','S','P')): W[n]+=int(mm(l,a_)>mm(l,b_))
            for L,n,sg in ((LR,'나눔>묶음 24분',1),(0,'묶음>나눔 0분',-1)):
                y=[sum(reach(first2(Bh.pick(L,ah,o),TP,hqo,home),te,c,L) for c in (20,30)) for o in ('split','pair')]; W[n]+=int((y[0]-y[1])*sg>0)
            g_=[gap(p_[k][0]) for k in 'SRP']; W['간격 1대>교대>동시']+=int(g_[0]>g_[1]>g_[2]); HF.append((ah['경기재난안전본부'],*g_))
        if _==1: print('반분 4회',round(time.time()-t0),flush=True)
    HF=np.array(HF); save('반분 40회 가운데',{**W,'교대 임무에 맞춘 경기남부 대수':[int(HF[:,0].min()),float(np.median(HF[:,0])),int(HF[:,0].max())],'교대 간격 범위(km)':[r1(HF[:,2].min()),r1(np.median(HF[:,2])),r1(HF[:,2].max())]})
    np.savez('robot_plans.npz',**{k:np.asarray(v[0]) for k,v in PL.items()}); json.dump({'split':{c:list(map(float,CV['기본']['split',c])) for c in (20,30)},'pair':{c:list(map(float,CV['기본']['pair',c])) for c in (20,30)},**{k:{c:list(map(float,v[c])) for c in (20,30)} for k,v in yL.items()},'gap':GP},open('robot_curve.json','w'))
    json.dump(O,open('robot.json','w'),ensure_ascii=False,indent=1); print('끝',round(time.time()-t0))
