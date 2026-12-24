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
# 두 대가 필요한 사건 비율 s 에서 기대 도달률 (1-s)·1대 + s·2대
B={}
for c in (20,30):
    v={p:(cov2(p,c,m=1),cov2(p,c)) for p in KS}; be=lambda a,b:round(100*(v[a][0]-v[b][0])/((v[a][0]-v[b][0])+(v[b][1]-v[a][1])),1)
    B[c]={'C=A+':be('C','P'),'C=B':be('C','B'),'B=A+':be('B','P'),'C=A':be('C','A')}; 
    B[c]['s=53.8']={p:r1((1-.538)*v[p][0]+.538*v[p][1]) for p in KS}
W['분기점']=B; print(B); json.dump(W,open('two.json','w'),ensure_ascii=False,indent=1)
