"""여러 해 검증. ① 2025년 사건으로 고른 배치를 2023·2024년 사건으로 채점 ② 2023·2024년 사건으로 고른 배치를 2025년 사건으로 채점(시간 앞당김)
지점 = 2025년 지점 2,138 + 새 지점(emd_new.csv). 새 지점 주행시간은 tt_new_min.npy(소방서 242 + 특수대응단 19)."""
import json
src=open('pooled.py',encoding='utf-8').read().split("PL={'A'")[0]; exec(src)
from core import hqmap
N=pd.read_csv('emd_new.csv',dtype={'emd':str,'gu':str}); N['emd']=N['emd'].fillna('').replace('nan',''); D=np.nan_to_num(np.load('tt_new_min.npy'),nan=999); T2=np.hstack([TP,D[:ns]]); TS2=np.hstack([TS,D[ns:]]); good=(D[:ns].min(0)<900)
hn=np.array([hqmap(str(s),str(g)) or '' for s,g in zip(N['sido'],N['gu'])],dtype=object); home2=np.concatenate([home,hn]); P2=len(home2); print('새 지점',len(N),'주행시간 있음',good.sum(),'본부 모름',(hn=='').sum())
Q=pd.read_csv('events_2023_2025.csv.gz',dtype=str,keep_default_na=False); pid={**{f"{u}|{e}":i for i,(u,e) in enumerate(zip(E['unit'],E['emd'].fillna('').astype(str)))},**{f"{u}|{e}":P+i for i,(u,e) in enumerate(zip(N['unit'],N['emd']))}}
Q['pt']=(Q['unit']+'|'+Q['emd']).map(pid)
def dv(y,d='narrow'):
    q=Q[(Q.yr==y)&(Q.d==d)]; v=np.zeros(P2); c=q[q.pt.notna()].groupby('pt').size(); v[c.index.astype(int)]=c.values; bad=np.r_[np.zeros(P,bool),~good]; m=v[bad].sum(); v[bad]=0; return v,len(q),int(q.pt.isna().sum()+m)
ug=np.zeros(P2); ug[:P]=np.r_[np.zeros(A.P_r),dP[A.P_r:]]
def rule2(d,al,cuts=(20,30)):
    x=np.zeros(ns,int); f={}
    for h in HQ:
        js=np.where(hqo==h)[0]; L=[d*(home2==h) for _ in cuts]
        for _ in range(al[h]):
            g=sum(((T2[js]<=c)*l).sum(1) for c,l in zip(cuts,L)); g=np.where(x[js]<2,g,-1); j=js[np.argmax(g)]; x[j]+=1; f.setdefault(h,j); L=[l*(T2[j]>c) for c,l in zip(cuts,L)]
    p=np.zeros(ns,int)
    for h in HQ: p[f[h]]=al[h]
    return x,p
def busiest(d,al):
    x=np.zeros(ns,int)
    for h in HQ:
        js=np.where(hqo==h)[0]; ii=np.where(home2==h)[0]; n=np.zeros(ns); np.add.at(n,js[np.argmin(T2[np.ix_(js,ii)],axis=0)],d[ii]); js=js[np.argsort(-n[js],kind='stable')]
        for k in range(al[h]): x[js[k%len(js)]]+=1
    return x
def alloc(d):
    c={h:d[home2==h].sum() for h in HQ}; a={h:2 for h in HQ}
    for h in sorted(HQ,key=lambda h:-c[h])[:4]: a[h]+=1
    return a
def cov(x,d,T,c,m=1): return 100*d[((T<=c)*np.asarray(x)[:,None]).sum(0)>=m].sum()/d.sum()

def relay(x,d,T,c,L=48):
    js=np.repeat(np.arange(len(x)),np.asarray(x)); s_=np.sort(T[js],axis=0)[:2]; return 100*d[(s_[0]<=c)&(s_[1]<=np.maximum(c,s_[0]+L))].sum()/d.sum()
def score(PL,d):
    o={}
    for c in (20,30): o[f'교대 {c}분']={k:r1(relay(x,d,T,c)) for k,(x,T) in PL.items()}
    for m in (1,2):
        for c in (20,30): o[f'{m}대 {c}분']={k:r1(cov(x,d,T,c,m)) for k,(x,T) in PL.items()}
    return o
O={}; V={}
for y in ('2023','2024','2025'):
    for w in ('narrow','wide'):
        v,n,miss=dv(y,w); V[y,w]=v+(ug if w=='narrow' else 0); O[f'{y} {w} 사건']=[n,n-miss]; print(y,w,n,'좌표 없음',miss)
d25=np.r_[dP,np.zeros(len(N))]; print('2025 원본과 일치',np.abs(V['2025','narrow']-d25).sum())
P25={'A':(xs,TS2),'A+':(xp,T2),'B':(xb,T2),'C':(xr,T2)}
c_,p_=rule2(d25,al); assert (c_==xr).all() and (p_==xp).all() and (busiest(d25,al)==xb).all()
for y in ('2023','2024'):
    for w in ('narrow','wide'): O[f'2025로 고름 → {y} {w}']=score(P25,V[y,w])
    d=V['2023','narrow']+V['2024','narrow']
a34=alloc(V['2023','narrow']+V['2024','narrow']); print('2023~24 대수 3대 본부',[h for h in HQ if a34[h]==3],'| 2025',[h for h in HQ if al[h]==3])
tr=V['2023','narrow']+V['2024','narrow']; c2,p2=rule2(tr,a34); PF={'A':(special(a34),TS2),'A+':(p2,T2),'B':(busiest(tr,a34),T2),'C':(c2,T2)}
O['2023~24로 고름 → 2025']=score(PF,V['2025','narrow']); O['2023~24로 고름 → 2025 wide']=score(PF,V['2025','wide'])
O['바뀐 거점(C)']={'2025만':[S['소방서'][j] for j in np.where((xr>0)&(c2==0))[0]],'2023~24만':[S['소방서'][j] for j in np.where((c2>0)&(xr==0))[0]]}; O['바뀐 거점(A+)']={'2025만':[S['소방서'][j] for j in np.where((xp>0)&(p2==0))[0]],'2023~24만':[S['소방서'][j] for j in np.where((p2>0)&(xp==0))[0]]}
al3=alloc(tr+V['2025','narrow']); c3,p3=rule2(tr+V['2025','narrow'],al3); O['3년 합으로 고름 → 3년 합']=score({'A':(special(al3),TS2),'A+':(p3,T2),'B':(busiest(tr+V['2025','narrow'],al3),T2),'C':(c3,T2)},tr+V['2025','narrow'])
O['2025로 고름 → 3년 합']=score(P25,tr+V['2025','narrow'])
for k,v in O.items(): print(k,v)
json.dump(O,open('years.json','w'),ensure_ascii=False,indent=1)
