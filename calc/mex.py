"""v4 — MEXCLP(기대 커버리지, 바쁠 확률 q)로 위치를 고르고, 같은 배치를 네 잣대로 채점한다.
잣대: ① 정적 30분 도달률(로봇이 비어 있을 때) ② 관할 본부 로봇만 ③ 신고 순서 재생 ④ 재생 + 완충 2시간.
B1의 '관할 사건'은 같은 본부 소방서 가운데 가장 가까운 곳에 붙인 사건 수(본문 설명 그대로, 2026-12-24 정정)."""
from core import *
T30=TP<=30; own=hq_of.astype(object)[:,None]==home[None,:]
def mex(d,q=.1,p=40,alloc=None,same=False,tcut=30,T=None,xmax=2,K=4,minhq=1,gap=1e-4,tl=120,single=None):
    """max Σ d_i Σ_k (1-q)q^(k-1) y_ik, Σ_k y_ik ≤ Σ_{j∈N(i)} x_j. single: 본부마다 한 곳에 alloc 전부"""
    T=TP if T is None else T; R=T<=tcut
    if same: R=R&own
    ii=np.where((d>0)&R.any(0))[0]; m=len(ii); pj,pk=np.where(R[:,ii]); nv=ns+m*K
    w=(1-q)*q**np.arange(K); c=np.concatenate([np.zeros(ns),-(d[ii][:,None]*w[None,:]).ravel()])
    mult=np.ones(ns)
    if single: mult=np.array([single[h] for h in hq_of],float)
    rows=[np.repeat(np.arange(m),K),pk]; cols=[ns+np.arange(m*K),pj]; vals=[np.ones(m*K),-mult[pj]]; lb=[-np.inf]*m; ub=[0]*m; r=m
    if not single: rows.append(np.full(ns,r)); cols.append(np.arange(ns)); vals.append(np.ones(ns)); lb.append(p); ub.append(p); r+=1
    for h in HQ:
        js=np.where(hq_of==h)[0]; rows.append(np.full(len(js),r)); cols.append(js); vals.append(np.ones(len(js)))
        v=1 if single else (alloc[h] if alloc is not None else None)
        lb.append(minhq if v is None else v); ub.append(np.inf if v is None else v); r+=1
    A_=coo_matrix((np.concatenate(vals),(np.concatenate(rows),np.concatenate(cols))),shape=(r,nv)).tocsr()
    res=milp(c,constraints=LinearConstraint(A_,lb,ub),integrality=np.concatenate([np.ones(ns),np.zeros(m*K)]),bounds=Bounds(0,np.concatenate([np.full(ns,1 if single else xmax),np.ones(m*K)])),options={'time_limit':tl,'mip_rel_gap':gap})
    x=np.round(res.x[:ns]).astype(int)
    return (x*mult.astype(int) if single else x),getattr(res,'mip_gap',None)
def static(x,d,T=None,same=False,tcut=30,hqs=None):
    T=TP if T is None else T; x=np.asarray(x); R=T[x>0]<=tcut
    if same: hh=np.array(list(hq_of if hqs is None else hqs),dtype=object)[x>0]; R=R&(hh[:,None]==home[None,:])
    return 100*d[R.any(0)].sum()/d.sum()
def b1rule(d,alloc=None):
    """본부마다 2대(사건 많은 4개 본부 3대), 본부 안에서는 관할 사건이 많은 소방서부터 한 대씩"""
    own_n=np.zeros(ns); hd={}
    for h in HQ:
        js=np.where(hq_of==h)[0]; ii=np.where(home==h)[0]; a=js[np.argmin(TP[np.ix_(js,ii)],axis=0)]; np.add.at(own_n,a,d[ii]); hd[h]=d[ii].sum()
    if alloc is None:
        alloc={h:2 for h in HQ}
        for h in sorted(HQ,key=lambda h:-hd[h])[:4]: alloc[h]+=1
    x=np.zeros(ns,int)
    for h in HQ:
        js=np.where(hq_of==h)[0]; js=js[np.argsort(-own_n[js],kind='stable')]
        for k in range(alloc[h]): x[js[k%len(js)]]+=1
    return x,alloc
# 지하층 화재 6,251건의 출동~귀소 시간을 100등분한 구간 평균(분). 평균 91.7분이 그대로 보존된다.
Q100=np.array([8.4,13.1,15.3,16.9,18.3,19.5,21.1,22.3,23.5,24.6,25.9,26.8,27.8,28.7,29.5,30.5,31.4,32.2,33.2,34.0,34.9,35.4,36.3,37.0,37.9,38.6,39.6,40.4,41.3,42.2,43.1,44.0,45.0,45.8,46.6,47.7,48.7,49.6,50.4,51.2,52.3,53.1,54.1,55.2,56.2,57.1,58.3,59.3,60.5,61.6,62.9,64.2,65.3,66.5,67.6,69.0,70.3,71.6,73.1,74.4,76.0,77.6,79.1,80.5,82.0,83.5,85.2,86.4,88.2,90.1,92.3,93.8,95.4,97.0,99.2,101.5,103.5,105.5,107.7,109.9,112.6,115.8,119.1,123.1,127.2,131.2,135.7,139.9,144.4,149.2,155.9,164.1,172.7,183.1,196.3,211.4,238.8,290.7,381.7,1441.7],float)
ev_t=((pd.to_datetime(A.qn['신고년월일']+' '+A.qn['신고시각'])-pd.Timestamp('2025-01-01')).dt.total_seconds()/60).values; ev_p=A.qn['pt'].astype(int).values; _o=np.argsort(ev_t,kind='stable'); EV=list(zip(ev_t[_o],ev_p[_o]))
def replay(x,charge=0,T=None,hqs=None,same=False,runs=20,evs=None,occ=1.0):
    T=TP if T is None else T; x=np.asarray(x); S_=np.where(x>0)[0]; evs=EV if evs is None else evs
    hh=np.array(list(hq_of if hqs is None else hqs),dtype=object)
    N={}
    for i in {p for _,p in evs}:
        c=[j for j in S_ if T[j,i]<=30 and (not same or hh[j]==home[i])]; N[i]=sorted(c,key=lambda j:T[j,i])
    H=[]
    for s in range(runs):
        rng=np.random.default_rng(s); tau=Q100[rng.integers(0,100,len(evs))]*occ
        busy={j:[-1e9]*int(x[j]) for j in S_}; hit=0
        for n,(t,i) in enumerate(evs):
            for j in N[i]:
                b=busy[j]; k=b.index(min(b))
                if b[k]<=t: b[k]=t+tau[n]+charge; hit+=1; break
        H.append(100*hit/len(evs))
    return float(np.mean(H))
