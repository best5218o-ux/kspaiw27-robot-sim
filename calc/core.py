"""v3 분석 공통부 — 소방서 좌표 정정 뒤 재계산. 규칙(B1 등)은 이전 정의 그대로, 풀이만 일반화(본부 경계 제한, 임의 거점 집합)."""
import sys,json,time,numpy as np,pandas as pd
sys.argv=['x']
import analysis_emd as A, model as M, cap as C, v2 as V
from scipy.optimize import milp,LinearConstraint,Bounds
from scipy.sparse import coo_matrix
S,HQ,hq_of,ns,W0=A.S,A.HQ,A.hq_of,A.ns,A.W0
TP=A.TP; dP=A.dP; P=A.P; P_r=A.P_r; E=A.E
north={'고양시','남양주시','파주시','의정부시','양주시','구리시','포천시','동두천시','가평군','연천군'}
def hqmap(s,g):
    g=str(g)
    for k,v in {'서울':'서울소방재난본부','부산':'부산소방재난본부','대구':'대구소방안전본부','인천':'인천소방본부','광주':'전남광주통합특별시소방본부','전라남':'전남광주통합특별시소방본부','전남':'전남광주통합특별시소방본부','대전':'대전소방본부','울산':'울산소방본부','세종':'세종소방본부','강원':'강원소방본부','충청북':'충북소방본부','충청남':'충남소방본부','전북':'전북소방본부','전라북':'전북소방본부','경상북':'경상소방본부','제주':'제주소방본부'}.items():
        if s.startswith(k): return v
    if s.startswith('경기'): return '경기북부소방재난본부' if any(g.startswith(n) for n in north) else '경기재난안전본부'
    if s.startswith('경상남'): return '창원소방본부' if g.startswith('창원') else '경남소방본부'
U=M.U
home=np.array([hqmap(s,g) for s,g in zip(E['sido'],E['gu'])]+[hqmap(U['sido'][i],U['sgg'][i]) for i in A.fu_idx],dtype=object)
assert all(h in HQ for h in home),set(home)-set(HQ)

def solve(d,p=40,W=W0,tcut=30,min_per_hq=1,xmax=2,fixed=None,alloc=None,same=False,T=None,hqs=None,time_limit=150,gap=5e-4):
    T=TP if T is None else T; hqs=np.array(list(hq_of if hqs is None else hqs),dtype=object); n=len(T)
    ii=np.where(d>0)[0]; R=(T[:,ii]<=tcut)
    if same: R=R&(hqs[:,None]==home[ii][None,:])
    if fixed is not None: R=R&(np.asarray(fixed)>0)[:,None]
    pj,pk=np.where(R); pi=ii[pk]; m=len(pi); nv=n+m
    c=np.concatenate([np.zeros(n),-d[pi]])
    rows=[pk,len(ii)+pj,len(ii)+np.arange(n)]; cols=[n+np.arange(m),n+np.arange(m),np.arange(n)]; vals=[np.ones(m),d[pi],np.full(n,-float(W))]
    lb=[-np.inf]*(len(ii)+n); ub=[1]*len(ii)+[0]*n; r=len(ii)+n
    integ=np.concatenate([np.ones(n),np.zeros(m)]); lo=np.zeros(nv); hi=np.concatenate([np.full(n,xmax),np.ones(m)])
    if fixed is not None: lo[:n]=hi[:n]=fixed; integ[:]=0
    else:
        rows.append(np.full(n,r)); cols.append(np.arange(n)); vals.append(np.ones(n)); lb.append(p); ub.append(p); r+=1
        for h in HQ:
            js=np.where(hqs==h)[0]; rows.append(np.full(len(js),r)); cols.append(js); vals.append(np.ones(len(js)))
            if alloc is not None: v=int(alloc.get(h,0)); lb.append(v); ub.append(v)
            else: lb.append(min_per_hq); ub.append(np.inf)
            r+=1
        # 유효부등식: Σ_j z_ij ≤ Σ_{j∈N(i)} x_j (정수해는 그대로, 완화만 조임)
        rows+=[r+pk,r+pk]; cols+=[n+np.arange(m),pj]; vals+=[np.ones(m),-np.ones(m)]; lb+=[-np.inf]*len(ii); ub+=[0]*len(ii); r+=len(ii)
    Amat=coo_matrix((np.concatenate(vals),(np.concatenate(rows),np.concatenate(cols))),shape=(r,nv)).tocsr()
    res=milp(c,constraints=LinearConstraint(Amat,lb,ub),integrality=integ,bounds=Bounds(lo,hi),options={'time_limit':time_limit,'mip_rel_gap':gap})
    x=np.round(res.x[:n]).astype(int)
    return x,100*(-res.fun)/d.sum(),np.bincount(pj,weights=d[pi]*res.x[n:],minlength=n),getattr(res,'mip_gap',None)
cov=lambda x,d,**k: round(solve(d,fixed=x,**k)[1],1)
def mean_t(x,d,T=None):
    T=TP if T is None else T; t=T[np.asarray(x)>0].min(0); return round(float((d*t).sum()/d.sum()),1)
def b1(dS): return C.counts_from_sel(M.baseline_equal(dS))
alloc_of=A.alloc_of
dS0=V.cnt(V.qn)+V.fire_under
