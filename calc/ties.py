"""덧붙인 계산: 목적값이 똑같은 최적 배치가 여럿일 때 동시·1대 임무 20분 도달률의 범위, 본부별 동시 맞춤안 도달률, 울산·충북에서 특수대응단과 소방서의 해별 비교"""
from robot import *
Z=np.load('robot_plans.npz'); d=dP; al={h:2 for h in HQ}; al['경기재난안전본부']=6; W=d.sum(); T_=TP.astype(np.float64)
@nb.njit
def tie(T,w,n,L,m):
    nj,ni=T.shape; c=np.zeros(n,np.int64); best=-1.; lo=hi=0.; k0=0
    while True:
        z=0.; v=0.
        for i in range(ni):
            a=1e9; b=1e9
            for k in range(n):
                t=T[c[k],i]
                if t<a: b=a; a=t
                elif t<b: b=t
            for q in (20.,30.):
                if a<=q and (L<0 or b<=max(q,a+L)): z+=w[i]
            if a<=20. and (m==1 or b<=20.): v+=w[i]
        if z>best+1e-7: best=z; lo=hi=v; k0=1
        elif z>best-1e-7: lo=min(lo,v); hi=max(hi,v); k0+=1
        k=n-1
        while k>=0 and c[k]==nj-1: k-=1
        if k<0: return best,lo,hi,k0
        c[k:]=c[k]+1
R_={}
for nm,L,m in (('1대 맞춤안의 동시 20분',-1.,0),('동시 맞춤안의 20분',0.,0),('교대 맞춤안의 동시 20분',24.,0)):
    lo=hi=0; N=1
    for h in HQ:
        ii=np.where((home==h)&(d>0))[0]; X=np.ascontiguousarray(T_[np.ix_(idx[h],ii)]); g=X.min(0)<=30; b,l,u,k=tie(np.ascontiguousarray(X[:,g]),d[ii][g].astype(float),al[h],L,m); lo+=l; hi+=u; N*=k
    R_[nm]={'동점 배치 수':int(N),'범위(%)':[round(100*lo/W,2),round(100*hi/W,2)]}
tP=first2(Z['P'],TP,hqo,home); hq={h:r1(100*d[(home==h)&(tP[0]<=20)].sum()/d[home==h].sum()) for h in HQ}; R_['동시 맞춤안의 본부별 20분(%)']=dict(sorted(hq.items(),key=lambda x:x[1])); R_['절반 미만 본부의 사건 비중(%)']=r1(100*sum(d[home==h].sum() for h in HQ if hq[h]<50)/W)
print(json.dumps(R_,ensure_ascii=False)); json.dump(R_,open('ties.json','w'),ensure_ascii=False,indent=1)
