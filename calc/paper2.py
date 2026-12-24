"""논문 v17 검증: ① 다른 해(2023~2024)로 고른 배치를 2025년에 적용 ② 갈림길(허용 지연)의 반분 200회 범위. 모두 본부 안 출동"""
import json
src=open('paper.py',encoding='utf-8').read(); exec(src.split("O={'배치 곳수'")[0]); O={}
from core import hqmap
N=pd.read_csv('emd_new.csv',dtype={'emd':str,'gu':str}); N['emd']=N['emd'].fillna('').replace('nan',''); D=np.nan_to_num(np.load('tt_new_min.npy'),nan=999); T2=np.hstack([TP,D[:ns]]); TS2=np.hstack([TS,D[ns:]]); good=(D[:ns].min(0)<900)
hn=np.array([hqmap(str(s_),str(g)) or '' for s_,g in zip(N['sido'],N['gu'])],dtype=object); home2=np.concatenate([home,hn]); P2=len(home2)
Q=pd.read_csv('events_2023_2025.csv.gz',dtype=str,keep_default_na=False); pid={**{f"{u}|{e}":i for i,(u,e) in enumerate(zip(E['unit'],E['emd'].fillna('').astype(str)))},**{f"{u}|{e}":P+i for i,(u,e) in enumerate(zip(N['unit'],N['emd']))}}; Q['pt']=(Q['unit']+'|'+Q['emd']).map(pid)
def dy(y,w='narrow'):
    z=Q[(Q.yr==y)&(Q.d==w)]; v=np.zeros(P2); c=z[z.pt.notna()].groupby('pt').size(); v[c.index.astype(int)]=c.values; v[np.r_[np.zeros(P,bool),~good]]=0; return v
ug=np.zeros(P2); ug[:P]=np.r_[np.zeros(A.P_r),dP[A.P_r:]]
def busiest(d,al):
    x=np.zeros(ns,int)
    for h in HQ:
        js=idx[h]; ii=np.where(home2==h)[0]; n=np.zeros(ns); np.add.at(n,js[np.argmin(T2[np.ix_(js,ii)],axis=0)],d[ii]); js=js[np.argsort(-n[js],kind='stable')]
        for k in range(al[h]): x[js[k%len(js)]]+=1
    return x
def alloc(d):
    c={h:d[home2==h].sum() for h in HQ}; a={h:2 for h in HQ}
    for h in sorted(HQ,key=lambda h:-c[h])[:4]: a[h]+=1
    return a
def plans(d): a=alloc(d); c,o=ruleC(d,a,T2,home2); return {'A':(special(a),TS2,hs),'P':(pair(o),T2,hqo),'B':(busiest(d,a),T2,hqo),'C':(c,T2,hqo)}
def sc(pl,d): return {f'{nm[m]} {c}분':{k:r1(reach(two_(x,T,H,home2),d,c,m)) for k,(x,T,H) in pl.items()} for m in MS for c in (20,30)}
V={y:dy(y)+ug for y in ('2023','2024','2025')}; W_={y:dy(y,'wide') for y in V}; d25=V['2025']; print('2025 일치',np.abs(d25-np.r_[dP,np.zeros(len(N))]).sum(),{y:int(v.sum()-ug.sum()) for y,v in V.items()})
P25=plans(d25); assert all((P25[k][0]==PLN[k][0]).all() for k in K4); tr=V['2023']+V['2024']; PF=plans(tr); P3=plans(tr+d25)
O['2025로 고름 → 2025']=sc(P25,d25); O['2023~24로 고름 → 2025']=sc(PF,d25); O['2023~24로 고름 → 2025 다섯 종류 전체']=sc(PF,W_['2025']); O['2025로 고름 → 2023']=sc(P25,V['2023']); O['2025로 고름 → 2024']=sc(P25,V['2024']); O['3년 합으로 고름 → 3년 합']=sc(P3,tr+d25)
O['바뀐 거점']={k:{'달라진 곳':int(((P25[k][0]>0)&(PF[k][0]==0)).sum()),'전체':int((P25[k][0]>0).sum())} for k in ('P','B','C')}
Ls=np.arange(0,90.5,.5)
def cr(pl,d,c,H2,a='C',b='P'):
    ts={k:two_(pl[k][0],pl[k][1],pl[k][2],H2) for k in (a,b)}; y={k:np.array([reach(ts[k],d,c,'교대',L) for L in Ls]) for k in ts}; z=y[a]>y[b]; return float(Ls[np.argmax(z)]) if z.any() else 99.
O['갈림길 다른 해']={f'{n} {c}분':cr(pl,d,c,home2) for n,pl,d in (('2025→2025',P25,d25),('2023~24→2025',PF,d25),('2025→2023',P25,V['2023']),('2025→2024',P25,V['2024']),('3년→3년',P3,tr+d25)) for c in (20,30)}
rng=np.random.default_rng(11); G={20:[],30:[]}
for _ in range(200):
    m=np.zeros(len(q),bool); m[rng.permutation(len(q))[:len(q)//2]]=True; a=A.dvec(q[m],.5); te=A.dvec(q[~m],.5); _,al_=b1rule(a); c_,o_=ruleC(a,al_); pl={'P':(pair(o_),TP,hqo),'C':(c_,TP,hqo)}
    for c in (20,30): G[c].append(cr(pl,te,c,home))
O['갈림길 반분 200회']={f'{c}분':[float(np.median(v)),float(np.percentile(v,2.5)),float(np.percentile(v,97.5)),int((np.array(v)<=48).sum())] for c,v in G.items()}
for k,v in O.items(): print(k,v)
json.dump(O,open('paper2.json','w'),ensure_ascii=False,indent=1)
