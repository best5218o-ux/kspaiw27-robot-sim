from model7 import *
tr=F[F.yr<=2024]; te=F[F.yr==2025]; PS=(0,5,10,15,20)
def ev(js,G,P=0,special=False,f=None,own=True):
    a=arr(G,js,special,f,own)+G.dep.values+P; e=G.out.values; k=e>=30
    return {'도착':r1(100*(a<e).mean()),'30분이상':r1(100*(a<e)[k].mean()),'30분미만':r1(100*(a<e)[~k].mean()),'소방대보다먼저':r1(100*(a<G.crew.values-1e-6).mean()),'같이':r1(100*(a<=G.crew.values+1e-6).mean()),'남은분중앙':r1(np.median((e-a)[a<e]))}
say('화재 수',{'학습':len(tr),'평가':len(te),'평가 30분 이상 %':r1(100*(te.out>=30).mean()),'완진 중앙':float(te.out.median()),'소방대 도착 중앙':float(te.crew.median())})
# ── 배치안 ──
PL={}; R={}; AL={}
for P in PS:
    A=gain(tr,P); R[P]=table(A); PL[f'새{P}'],AL[P],_=alloc(R[P])
for c in (20,30): PL[f'MCLP{c}'],AL[f'c{c}'],_=alloc(table(cover(tr,c)))
PL['많은순']=busiest(tr,AL[10])
sp1=np.arange(len(SP)); allj=np.arange(ns)
sc={}
for P in PS:
    sc[P]={'특수대응단':ev(sp1,te,P,True),**{k:ev(PL[k],te,P) for k in ('많은순','MCLP20','MCLP30','새0','새10')},f'새(그 준비시간)':ev(PL[f'새{P}'],te,P),'모든 소방서':ev(allj,te,P)}
    say(f'준비 {P}분',{k:(v['도착'],v['30분이상'],v['소방대보다먼저'],v['같이'],v['남은분중앙']) for k,v in sc[P].items()})
OUT['표']=sc
say('겹치는 거점(새0·새10·MCLP20)',{'새0∩새10':len(set(PL['새0'])&set(PL['새10'])),'새10∩MCLP20':len(set(PL['새10'])&set(PL['MCLP20']))})
say('본부별 대수(새10)',AL[10])
# ── 대수별 곡선 ──
for P in (0,10):
    A=gain(tr,P); T=table(A,nmax=60); _,_,st=alloc(T,p=242); q={}
    for p in (18,20,30,40,50,60,80,100,120,160,200,242):
        x,_,_=alloc(T,p=p); q[p]=ev(x,te,P)['도착']
    say(f'대수별 도착% 준비 {P}분',q)
# ── 표본 오차 ──
rng=np.random.default_rng(7); P=10; hit=lambda js,s=False:(arr(te,js,s)+te.dep.values+P<te.out.values).astype(float); h0,hs_,hm_=hit(PL['새10']),hit(sp1,True),hit(PL['MCLP20'])
ii=[rng.integers(0,len(te),len(te)) for _ in range(2000)]; ci=lambda v:[r1(100*np.percentile([v[i].mean() for i in ii],q)) for q in (2.5,97.5)]
say('95% 구간 준비10',{'새':ci(h0),'새-특수':ci(h0-hs_),'새-MCLP20':ci(h0-hm_)})
np.savez('plans7.npz',**PL); json.dump(OUT,open('out7.json','w'),ensure_ascii=False,indent=1)
