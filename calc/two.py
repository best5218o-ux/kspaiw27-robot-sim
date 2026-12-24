"""두 대가 함께 필요한 임무: 조건별 도달률, 재생(두 대를 한꺼번에 묶음), 두 안이 갈리는 비율"""
import json,sys
src=open('final.py',encoding='utf-8').read(); src=src.split("# 무작위 배치")[0].replace("open('final.json','w')","open('/tmp/_x.json','w')").replace("np.savez('final_plans.npz'","np.savez('/tmp/_x.npz'"); exec(src)
exec(open('final.py',encoding='utf-8').read().split("# 고정 배치 조건 점검")[1].split("CH={}")[0].replace("save('검증 사건 수'","(lambda *a:None)('검증'"))
from mex import *
W={}
def cov2(k,c,d=dP,f=None,own_=False,m=2):
    x,T,h=PL[k]; x=np.asarray(x); T=T if f is None else f(T); R=(T<=c)&((np.array(list(hq_of if h is None else h),dtype=object)[:,None]==home[None,:]) if own_ else True); n=(R*x[:,None]).sum(0); return 100*d[n>=m].sum()/d.sum()
KS=('A','P','B','C','C3','D')
add=lambda n,**k: W.__setitem__(n,{p:r1(cov2(p,**k)) for p in KS})
for c in (10,15,20,25,30,45): add(f'{c}분',c=c)
for c in (20,30):
    add(f'속도 보정 {c}분',c=c,f=corr); add(f'본부 안 {c}분',c=c,own_=True)
    for n,d in (('뺀 사건만',dv(exc)),('건축·구조물 화재만',dv(bf)),('지하층 화재만',dU),('출동대 3곳 이상',A.dvec(q[nt>=3])),('7월 호우 붕괴 제외',A.dvec(q[~m719]))): add(f'{n} {c}분',c=c,d=d)
for k,v in W.items(): print(k.ljust(22),v,'' if max(v,key=v.get)=='P' else '<< 최고 '+max(v,key=v.get),'' if max(('A','P','B','C'),key=v.get)=='P' else '<<<')
# 재생: 30분 안의 빈 로봇 두 대를 함께 보낸다
def rep2(k,ch=120,runs=20,cut=30,need=2):
    x,T,_=PL[k]; x=np.asarray(x); S_=np.where(x>0)[0]; N={i:sorted([j for j in S_ if T[j,i]<=cut],key=lambda j:T[j,i]) for i in {p for _,p in EV}}; ok=n=0
    for s_ in range(runs):
        rng=np.random.default_rng(s_); tau=Q100[rng.integers(0,100,len(EV))]; busy={j:[-1e9]*int(x[j]) for j in S_}
        for m,(t,i) in enumerate(EV):
            n+=1; fr=[(j,z) for j in N[i] for z,b in enumerate(busy[j]) if b<=t][:need]
            if len(fr)>=need:
                ok+=1
                for j,z in fr: busy[j][z]=t+tau[m]+ch
    return 100*ok/n
W['재생 2대+충전 2h']={p:r1(rep2(p)) for p in KS}; print('재생 2대',W['재생 2대+충전 2h'])
# 교대: 첫 로봇이 c분 안에 닿고, 둘째 로봇은 첫 로봇이 닿은 뒤 L분(배터리로 움직이는 시간) 안에 닿으면 된다. L=0 이면 둘 다 c분 안(동시)
def relay(k,c,L=48,d=dP,f=None,own_=False):
    x,T,h=PL[k]; x=np.asarray(x); T=np.asarray(T) if f is None else f(T); js=np.repeat(np.arange(len(x)),x); R=T[js]
    if own_: R=np.where(np.array(list(hq_of if h is None else h),dtype=object)[js][:,None]==home[None,:],R,9e9)
    s_=np.sort(R,axis=0)[:2]; ok=(s_[0]<=c)&(s_[1]<=np.maximum(c,s_[0]+L)); return 100*d[ok].sum()/d.sum()
Y={}
for c in (10,15,20,25,30,45): Y[f'{c}분']={p:r1(relay(p,c)) for p in KS}
for c in (20,30):
    Y[f'속도 보정 {c}분']={p:r1(relay(p,c,f=corr)) for p in KS}; Y[f'본부 안 {c}분']={p:r1(relay(p,c,own_=True)) for p in KS}
    for n,d in (('뺀 사건만',dv(exc)),('건축·구조물 화재만',dv(bf)),('지하층 화재만',dU)): Y[f'{n} {c}분']={p:r1(relay(p,c,d=d)) for p in KS}
    for L in (0,10,20,30,40,60,90): Y[f'{c}분, 한도 {L}분']={p:r1(relay(p,c,L)) for p in KS}
    lo=next(L for L in np.arange(0,49,.5) if relay('C',c,L)>relay('P',c,L)); Y[f'{c}분에서 C가 A+를 넘는 한도(분)']=float(lo); Y[f'{c}분에서 B가 A+를 넘는 한도(분)']=float(next(L for L in np.arange(0,49,.5) if relay('B',c,L)>relay('P',c,L)))
for k,v in Y.items(): print('교대',k,v)
W['교대 48분']=Y
# 소방서 관할만(모두 소방서 소속) 30분: A+ 도 같은 조건
near=np.empty(P,int)
for h in HQ: js=np.where(hq_of==h)[0]; ii=np.where(home==h)[0]; near[ii]=js[np.argmin(TP[np.ix_(js,ii)],axis=0)]
W['소방서 관할만 30분']={p:r1(100*dP[(np.asarray(PL[p][0])[near]>0)&(TP[near,np.arange(P)]<=30)].sum()/dP.sum()) for p in ('P','B','C','D')}; print(W['소방서 관할만 30분'])
# 표 1과 같은 잣대(어느 본부 로봇이든, 20·30분 평균)로 본부별 대수를 고정한 최적해
xo2,g2=mex2(dP,alloc=al,same=False,q=0.0,K=1,tl=300); m2=lambda x:(static(x,dP,None,False,20)+static(x,dP,None,False,30))/2
W['표 1 잣대 최적해']={'최적 20/30':[r1(static(xo2,dP,None,False,c)) for c in (20,30)],'C/최적':r1(100*m2(xr)/m2(xo2)),'B/최적':r1(100*m2(xb)/m2(xo2)),'gap':g2}; print(W['표 1 잣대 최적해'])
# 두 대가 필요한 사건 비율 s 에서 기대 도달률 (1-s)·1대 + s·2대
B={}
for c in (20,30):
    v={p:(cov2(p,c,m=1),cov2(p,c)) for p in KS}; be=lambda a,b:round(100*(v[a][0]-v[b][0])/((v[a][0]-v[b][0])+(v[b][1]-v[a][1])),1)
    B[c]={'C=A+':be('C','P'),'C=B':be('C','B'),'B=A+':be('B','P'),'C=A':be('C','A')}; 
    B[c]['s=53.8']={p:r1((1-.538)*v[p][0]+.538*v[p][1]) for p in KS}
W['분기점']=B; print(B); json.dump(W,open('two.json','w'),ensure_ascii=False,indent=1)
