"""논문 v17 계산. 로봇은 자기 소방본부 안에서만 출동한다(own). 다른 본부까지 보낸 값(any)은 비교용.
배치안: A 특수대응단, P(A+) 본부마다 C의 첫 소방서에 2대·3대째는 C의 둘째 소방서, B 사건 많은 소방서, C 식 (1), D 대수까지 재배분, P0 본부 로봇을 모두 C의 첫 소방서에(참고)
임무: 1대 / 교대(첫째 c분 안, 둘째는 첫째 도착 뒤 L분 안) / 동시(둘 다 c분 안)"""
import json,itertools
src=open('final.py',encoding='utf-8').read().split("# 무작위 배치")[0].replace("open('final.json','w')","open('/tmp/_x.json','w')").replace("np.savez('final_plans.npz'","np.savez('/tmp/_x.npz'").replace("**{f'r{c}':r1(replay(x,c,T,h)) for c in (0,60,120)}",""); exec(src)
exec(open('final.py',encoding='utf-8').read().split("# 고정 배치 조건 점검")[1].split("CH={}")[0].replace("save('검증 사건 수'","(lambda *a:None)('검증'"))
from mex import *
hqo=np.array(list(hq_of),dtype=object); idx={h:np.where(hqo==h)[0] for h in HQ}
def pair(order):
    """order: 규칙 C가 고른 순서 [(본부, 소방서번호)...] → 본부마다 첫 소방서 2대, 3대째는 둘째 소방서"""
    x=np.zeros(ns,int); b={}
    for h,j in order: b.setdefault(h,[]).append(j)
    for h,js in b.items(): x[js[0]]+=2 if len(js)>1 else 1; x[js[1]]+=max(0,len(js)-2) if len(js)>2 else 0
    return x
def ruleC(d,al,T=None,hm=None):
    T=TP if T is None else T; hm=home if hm is None else hm; x=np.zeros(ns,int); od=[]
    for h in HQ:
        js=idx[h]; L=[d*(hm==h) for _ in (20,30)]
        for _ in range(al[h]):
            g=sum(((T[js]<=c)*l).sum(1) for c,l in zip((20,30),L)); j=js[np.argmax(np.where(x[js]<2,g,-1))]; x[j]+=1; od.append((h,int(j))); L=[l*(T[j]>c) for c,l in zip((20,30),L)]
    return x,od
xC,oC=ruleC(dP,al); assert (xC==xr).all(); xP=pair(oC); xP0=xp
PLN={'A':(xs,'S'),'P':(xP,'F'),'B':(xb,'F'),'C':(xr,'F'),'C3':(x3,'F'),'D':(xd,'F'),'P0':(xP0,'F')}; TT={'F':TP,'S':TS}; HH={'F':hqo,'S':hs}; KS=('A','P','B','C','C3','D','P0'); K4=('A','P','B','C')
def two_(x,T,H,hm,own_=True):
    js=np.repeat(np.arange(len(x)),np.asarray(x)); R=np.asarray(T)[js]
    if own_: R=np.where(H[js][:,None]==hm[None,:],R,9e8)
    if len(js)<2: R=np.vstack([R,np.full(R.shape[1],9e8)])
    return np.partition(R,1,axis=0)[:2]
def reach(t,d,c,m,L=48):
    if m==1: ok=t[0]<=c
    elif m=='동시': ok=t[1]<=c
    else: ok=(t[0]<=c)&(t[1]<=np.maximum(c,t[0]+L))
    return 100*d[ok].sum()/d.sum()
MS=(1,'교대','동시'); nm={1:'1대','교대':'교대','동시':'동시'}
def allk(d=dP,f=None,own_=True,cs=(20,30),plans=None,L=48):
    o={}
    for k,(x,w) in (plans or PLN).items():
        t=two_(x,TT[w] if f is None else f(TT[w]),HH[w],home,own_)
        for m in MS:
            for c in cs: o.setdefault(f'{nm[m]} {c}분',{})[k]=reach(t,d,c,m,L)
    return o
rd=lambda o:{a:{k:r1(v) for k,v in b.items()} for a,b in o.items()}
O={'배치 곳수':{k:int((np.asarray(x)>0).sum()) for k,(x,_) in PLN.items()},'대수':{k:int(np.sum(x)) for k,(x,_) in PLN.items()},'A+ 거점':[f"{h[:4]} {S['소방서'][j]}×{xP[j]}" for h in HQ for j in idx[h] if xP[j]]}
M0=allk(); O['표 1(본부 안)']=rd(M0); O['어느 본부든']=rd(allk(own_=False)); O['속도 보정(본부 안)']=rd(allk(f=corr))
# 재생: 본부 안의 빈 로봇 가운데 가장 가까운 것
def replay_own(x,w,ch=120,runs=20,cut=30,mult=1.0,own_=True):
    x=np.asarray(x); T=TT[w]; H=HH[w]; S_=np.where(x>0)[0]; N={i:sorted([j for j in S_ if T[j,i]<=cut and (not own_ or H[j]==home[i])],key=lambda j:T[j,i]) for i in {p for _,p in EV}}; ok=n=0
    for s_ in range(runs):
        rng=np.random.default_rng(s_); tau=Q100[rng.integers(0,100,len(EV))]*mult; busy={j:[-1e9]*int(x[j]) for j in S_}
        for m,(t,i) in enumerate(EV):
            n+=1
            for j in N[i]:
                b=busy[j]; k_=b.index(min(b))
                if b[k_]<=t: b[k_]=t+tau[m]+ch; ok+=1; break
    return 100*ok/n
O['재생 30분+충전 2시간']={k:r1(replay_own(*PLN[k])) for k in KS}; O['재생 30분, 어느 본부든']={k:r1(replay_own(*PLN[k],own_=False)) for k in KS}
# 본부별 대수를 고정하고 본부 안에서 전수 계산한 최적해(임무별, 20분·30분 평균)
def best(d,al,m,L=48):
    tot=np.zeros(2)
    x=np.zeros(ns,int)
    for h in HQ:
        js=idx[h]; ii=np.where((home==h)&(d>0))[0]; T=TP[np.ix_(js,ii)]; w=d[ii]; b=(-1,None)
        for cb in itertools.combinations_with_replacement(range(len(js)),al[h]):
            if max(cb.count(z) for z in set(cb))>3: continue
            R=np.partition(T[list(cb)],1,axis=0)[:2]; v=0
            for c in (20,30):
                ok=R[0]<=c if m==1 else (R[1]<=c if m=='동시' else (R[0]<=c)&(R[1]<=np.maximum(c,R[0]+L))); v+=w[ok].sum()
            if v>b[0]: b=(v,cb)
        for z in b[1]: x[js[z]]+=1
    return x
OP={}
for m in MS:
    x=best(dP,al,m); t=two_(x,TP,hqo,home); v=[reach(t,dP,c,m) for c in (20,30)]; OP[nm[m]]={'최적 20/30':[r1(z) for z in v],'거점 수':int((x>0).sum()),**{f'{k}/최적':r1(100*(M0[f'{nm[m]} 20분'][k]+M0[f'{nm[m]} 30분'][k])/sum(v)) for k in ('A','P','B','C','P0')},'이 배치의 다른 임무':{f'{nm[m2]} {c}분':r1(reach(t,dP,c,m2)) for m2 in MS for c in (20,30)}}
O['본부 안 최적해(전수)']=OP; print(json.dumps(OP,ensure_ascii=False))
# 갈림길: 둘째 로봇의 허용 지연
Ls=np.arange(0,90.5,.5); CV={}
def cross(own_,f=None,c=20,pl=None,d=dP):
    y={k:np.array([reach(two_cache[k],d,c,'교대',L) for L in Ls]) for k in ('A','P','B','C','D')}; g=lambda a,b:(float(Ls[np.argmax(y[a]>y[b])]) if (y[a]>y[b]).any() else None); return y,{'C>A+':g('C','P'),'B>A+':g('B','P'),'C>B':g('C','B'),'24분':{k:r1(v[48]) for k,v in y.items()},'36분':{k:r1(v[72]) for k,v in y.items()}}
for own_ in (True,False):
    for nf,f in (('',None),(' 보정',corr)):
        two_cache={k:two_(PLN[k][0],TT[PLN[k][1]] if f is None else f(TT[PLN[k][1]]),HH[PLN[k][1]],home,own_) for k in ('A','P','B','C','D')}
        for c in (20,30):
            y,r=cross(own_,f,c); O.setdefault('갈림길',{})[('본부 안' if own_ else '어느 본부든')+nf+f' {c}분']=r
            if own_ and not nf: CV[f'{c}']={k:v.tolist() for k,v in y.items()}
for k,v in O['갈림길'].items(): print(k,v)
# 1대(또는 교대)와 동시 임무가 섞일 때 갈리는 비율
def brk(a,b,m0,c): v=lambda k,m:M0[f'{m} {c}분'][k]; p=v(a,m0)-v(b,m0); q_=v(b,'동시')-v(a,'동시'); return r1(100*p/(p+q_))
O['섞임']={f'{m0}+동시 {c}분':{'C=A+':brk('C','P',m0,c),'B=A+':brk('B','P',m0,c),'C=B':brk('C','B',m0,c)} for m0 in ('1대','교대') for c in (20,30)}; print(O['섞임'])
# 소방서 관할(본부 안에서 가장 가까운 소방서로 어림)
near=np.empty(P,int)
for h in HQ: ii=np.where(home==h)[0]; near[ii]=idx[h][np.argmin(TP[np.ix_(idx[h],ii)],axis=0)]
O['소방서 관할만 1대']={f'{c}분':{'A(본부 안)':r1(M0[f'1대 {c}분']['A'])}|{k:r1(100*dP[(np.asarray(PLN[k][0])[near]>0)&(TP[near,np.arange(P)]<=c)].sum()/dP.sum()) for k in ('P','B','C','D')} for c in (20,30)}; print(O['소방서 관할만 1대'])
# 조건을 하나씩 바꾸기
CH={}
for c in (10,15,25,45): CH[f'기준 {c}분']={k.split()[0]:v for k,v in allk(cs=(c,)).items()}
for n,kw in (('속도 보정',{'f':corr}),('어느 본부든',{'own_':False}),('제외한 사건',{'d':dv(exc)}),('건축물 화재',{'d':dv(bf)}),('지하층 화재',{'d':dU}),('출동대 3곳 이상',{'d':A.dvec(q[nt>=3])}),('7월 호우 붕괴 제외',{'d':A.dvec(q[~m719])})):
    a=allk(**kw)
    for c in (20,30): CH[f'{n} {c}분']={m:a[f'{m} {c}분'] for m in ('1대','교대','동시')}
bad=[]
for n,v in CH.items():
    for m in ('1대','교대'):
        z=v[m]; o_=sorted(K4,key=lambda k:z[k])
        if o_!=list(K4): bad.append(f"{n} {m}: "+'<'.join(f'{k}{z[k]:.1f}' for k in o_))
    z=v['동시']; 
    if max(K4,key=lambda k:z[k])!='P': bad.append(f"{n} 동시: 최고 {max(K4,key=lambda k:z[k])} "+str({k:round(z[k],1) for k in K4}))
O['조건별']={n:{m:{k:r1(x) for k,x in z.items()} for m,z in v.items()} for n,v in CH.items()}; O['순서가 바뀌는 조건']=bad; print('바뀌는 조건',bad)
O['교대 허용 지연별(본부 안)']={f'{c}분, {L}분':{k:r1(v) for k,v in allk(L=L,cs=(c,))[f'교대 {c}분'].items()} for c in (20,30) for L in (0,10,20,30,40,60,90)}
O['지하층 화재 추가']=rd(allk(d=dP+dU)); O['미도달 건수']={f'{c}분':{k:int(round(dP.sum()*(1-M0[f'1대 {c}분'][k]/100))) for k in KS} for c in (20,30)}; O['재생 C 충전별']={str(ch):r1(replay_own(*PLN['C'],ch=ch)) for ch in (0,60,120)}
O['재생 점유 1.5배']={k:r1(replay_own(*PLN[k],mult=1.5)) for k in K4+('D',)}
# 본부별
hv=lambda k,h,c:100*(dP*(home==h))[two_(PLN[k][0],TT[PLN[k][1]],HH[PLN[k][1]],home)[0]<=c].sum()/(dP*(home==h)).sum()
O['본부별 1대']={h[:4]:{f'{c}분':{k:r1(hv(k,h,c)) for k in ('A','P','B','C','D')} for c in (20,30)} for h in HQ}
O['A+가 A보다 낮은 본부']={c:[h for h in O['본부별 1대'] if O['본부별 1대'][h][f'{c}분']['P']<O['본부별 1대'][h][f'{c}분']['A']] for c in (20,30)}; O['C가 A보다 낮은 본부']={c:[h for h in O['본부별 1대'] if O['본부별 1대'][h][f'{c}분']['C']<O['본부별 1대'][h][f'{c}분']['A']] for c in (20,30)}; O['D-C 30분']={h:r1(v['30분']['D']-v['30분']['C']) for h,v in O['본부별 1대'].items() if abs(v['30분']['D']-v['30분']['C'])>5}
print(O['A+가 A보다 낮은 본부'],O['C가 A보다 낮은 본부'],O['D-C 30분'])
# 반분 200회
rng=np.random.default_rng(11); W=[]
for _ in range(200):
    m=np.zeros(len(q),bool); m[rng.permutation(len(q))[:len(q)//2]]=True; tr=A.dvec(q[m],.5); te=A.dvec(q[~m],.5); b,a_=b1rule(tr); c_,o_=ruleC(tr,a_); pl={'A':(special(a_),'S'),'P':(pair(o_),'F'),'B':(b,'F'),'C':(c_,'F')}
    ts={k:two_(x,TT[w],HH[w],home) for k,(x,w) in pl.items()}; W.append([reach(ts[k],te,c,m_,L) for c in (20,30) for m_,L in ((1,48),('교대',48),('교대',24),('동시',48)) for k in K4])
W=np.array(W).reshape(200,2,4,4); H={}
for ci,c in enumerate((20,30)):
    for mi,m_ in enumerate(('1대','교대','교대 24분','동시')):
        for a,b in ((3,2),(3,1),(1,2),(2,1),(1,0)):
            z=W[:,ci,mi,a]-W[:,ci,mi,b]; H[f'{c}분 {m_} {K4[a]}-{K4[b]}']=[r1(z.mean()),r1(np.percentile(z,2.5)),r1(np.percentile(z,97.5)),int((z>0).sum())]
O['반분 200회']=H
for k,v in H.items(): print(k,v)
np.savez('paper_plans.npz',**{k:np.asarray(x) for k,(x,_) in PLN.items()}); json.dump(O,open('paper.json','w'),ensure_ascii=False,indent=1); json.dump({'L':Ls.tolist(),**CV},open('paper_curve.json','w'))
print(json.dumps({k:O[k] for k in ('배치 곳수','대수','A+ 거점','표 1(본부 안)','어느 본부든','속도 보정(본부 안)','재생 30분+충전 2시간')},ensure_ascii=False,indent=0))
