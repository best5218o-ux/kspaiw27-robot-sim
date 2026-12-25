"""소방 4족보행로봇 40대: 불이 꺼지기 전에 닿는가 — 논문의 모든 수치
화재: 소방청 화재현황 15163122(2021~2025) 가운데 소방대가 도착했을 때 아직 꺼지지 않은 건축물 화재(자체진화 제외)
도착: 로봇이 소방대와 같은 시각에 거점을 떠나 +준비 시간 P분. 거점 j에서 화재 i까지 t = sqrt(T_jc^2 + w_i^2)
      T_jc 거점→관할 119안전센터 도로 주행시간(OSRM), w_i 소방대의 실제 출동→도착 시간(센터에서 현장까지). 센터를 중심으로 화재가 어느 방향에나 날 수 있다고 본 평균 거리의 근사
성공: 도착 시각 < 완진 시각. 배치는 2021~2024년으로 고르고 2025년으로 평가한다.
최적: 본부별 p-중앙값형 정수계획을 대수 n마다 풀고(HiGHS) 본부 간 대수는 동적계획으로 나눈다. 본부마다 1대 이상, 소방서마다 1대 이하."""
import numpy as np,pandas as pd,json,re,sys,time
from scipy.optimize import milp,LinearConstraint,Bounds
from scipy.sparse import coo_matrix
S=pd.read_csv('../v6/stations.csv'); SP=pd.read_csv('../v6/special_units.csv'); HQ=list(dict.fromkeys(S['본부'])); hj=np.array(list(S['본부']),dtype=object); hs=np.array(list(SP['본부']),dtype=object); ns=len(S)
F=pd.read_pickle('fires.pkl'); TT=np.nan_to_num(np.load('tt_centers.npy'),nan=999.); C=pd.read_csv('centers.csv')
OUT={}; t0=time.time(); r1=lambda v:round(float(v),1)
def say(k,v): OUT[k]=v; print(k,json.dumps(v,ensure_ascii=False)[:1500],round(time.time()-t0),flush=True)
sp=json.load(open('../v6/speed.json')); corr=lambda T:T*np.interp(T,sp['x'],sp['y'])
def arr(G,js,special=False,f=None,own=True):
    """거점 js 가운데 가장 빠른 도착(소방대 출발 뒤 분)"""
    T=TT[ns:][js] if special else TT[:ns][js]; H=hs[js] if special else hj[js]
    if f is not None: T=f(T)
    Tc=np.where(H[:,None]==C.hq.values.astype(object)[None,:],T,9e5) if own else T
    m=Tc.min(0)[G.c.values]; return np.sqrt(m**2+G.w.values**2)
def gain(G,P,end='out',f=None):
    """소방서×센터: 그 거점에서 가면 끝나기 전에 닿는 화재 수"""
    T=TT[:ns] if f is None else f(TT[:ns]); A=np.zeros((ns,len(C))); lim=(G[end]-G.dep-P).values; w=G.w.values; c=G.c.values
    for j in range(ns):
        ok=np.sqrt(T[j,c]**2+w**2)<lim; A[j]=np.bincount(c[ok],minlength=len(C))
    A[hj[:,None]!=C.hq.values.astype(object)[None,:]]=0
    return A
def pmed(A,n):
    """소방서 n곳을 골라 센터별 최댓값의 합을 최대로"""
    nj,ni=A.shape; pj,pi=np.where(A>0); m=len(pj)
    if n>=nj: return np.arange(nj),A.max(0).sum()
    r=[np.arange(m),np.arange(m),m+pi,np.full(nj,m+ni)]; c=[nj+np.arange(m),pj,nj+np.arange(m),np.arange(nj)]; v=[np.ones(m),-np.ones(m),np.ones(m),np.ones(nj)]
    M=coo_matrix((np.concatenate(v),(np.concatenate(r),np.concatenate(c))),shape=(m+ni+1,nj+m)).tocsr()
    res=milp(np.concatenate([np.zeros(nj),-A[pj,pi]]),constraints=LinearConstraint(M,np.r_[np.full(m+ni,-np.inf),n],np.r_[np.zeros(m),np.ones(ni),n]),integrality=np.r_[np.ones(nj),np.zeros(m)],bounds=Bounds(0,1),options={'time_limit':120,'mip_rel_gap':0})
    assert res.status==0,res.message
    x=np.where(res.x[:nj]>.5)[0]; return x,A[x].max(0).sum()
def table(A,nmax=9):
    R={}
    for h in HQ:
        J=np.where(hj==h)[0]; K=np.where(C.hq==h)[0]; B=A[np.ix_(J,K)]; R[h]={n:(lambda x,z:(J[x],z))(*pmed(B,n)) for n in range(1,min(nmax,len(J))+1)}
    return R
def alloc(R,p=40,nmin=1):
    st={0:(0.,{})}
    for h in HQ:
        ne={}
        for u,(v,pl) in st.items():
            for n in R[h]:
                if n>=min(nmin,max(R[h])) and u+n<=p:
                    z=v+R[h][n][1]
                    if z>ne.get(u+n,(-1,))[0]+1e-9: ne[u+n]=(z,{**pl,h:n})
        st=ne
    return np.sort(np.concatenate([R[h][n][0] for h,n in st[p][1].items()])),st[p][1],{k:v[0] for k,v in st.items()}
def cover(G,c):
    """흔히 쓰는 최대커버리지: c분 안에 닿는 화재 수가 최대"""
    A=np.zeros((ns,len(C))); w=G.w.values; k=G.c.values
    for j in range(ns): ok=np.sqrt(TT[j,k]**2+w**2)<=c; A[j]=np.bincount(k[ok],minlength=len(C))
    A[hj[:,None]!=C.hq.values.astype(object)[None,:]]=0; return A
def busiest(G,al):
    n=np.zeros(ns); near=np.where(hj[:,None]==C.hq.values.astype(object)[None,:],TT[:ns],9e5).argmin(0); np.add.at(n,near[G.c.values],1)
    return np.sort(np.concatenate([(lambda J:J[np.argsort(-n[J],kind='stable')][:al[h]])(np.where(hj==h)[0]) for h in HQ]))
