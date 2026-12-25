"""강건성·운영: run7.py 다음에 돌린다 → ext7.json"""
from model7 import *
PL=dict(np.load('plans7.npz')); tr=F[F.yr<=2024]; te=F[F.yr==2025]; P=10; N=PL['새10']; sp1=np.arange(len(SP)); allj=np.arange(ns); B=PL['많은순']; M=PL['MCLP20']
def hit(js,G,P=P,special=False,f=None,own=True,end='out',extra=0): return arr(G,js,special,f,own)+G.dep.values+P+extra<G[end].values
def row(G,P=P,f=None,own=True,end='out',extra=0,new=N): k=dict(P=P,f=f,own=own,end=end,extra=extra); return {'특수':r1(100*hit(sp1,G,special=True,**k).mean()),'많은순':r1(100*hit(B,G,**k).mean()),'MCLP20':r1(100*hit(M,G,**k).mean()),'새':r1(100*hit(new,G,**k).mean()),'전체':r1(100*hit(allj,G,**k).mean()),'n':len(G)}
# 1 준비 시간과 대수의 맞바꿈
cv={}
A10=table(gain(tr,10),nmax=60)
for p in list(range(40,243,10))+[242]:
    x,_,_=alloc(A10,p=p); cv[p]=round(100*hit(x,te).mean(),2)
say('준비 10분 대수별',cv)
pr={q:round(100*hit(N,te,P=q).mean(),2) for q in range(0,21)}; say('40대(새10) 준비 분별',pr)
say('특수대응단 준비 분별',{q:round(100*hit(sp1,te,P=q,special=True).mean(),2) for q in range(0,21)})
for q in (5,7,8): say(f'준비 {q}분과 같아지는 대수(준비 10분)',next((p for p in cv if cv[p]>=pr[q]),None))
say('준비 5분 짧을 때 이득의 95% 구간과 거점 이득',(lambda r:{k:[r1(100*np.percentile([v[i].mean() for i in r],z)) for z in (2.5,50,97.5)] for k,v in {'준비10→5':hit(N,te,P=5).astype(float)-hit(N,te),'특수→새':hit(N,te).astype(float)-hit(sp1,te,special=True)}.items()})([np.random.default_rng(i).integers(0,len(te),len(te)) for i in range(1000)]))
# 2 대원보다 먼저
c=te.crew.values
say('대원보다 먼저/같이/5분 안/10분 안(준비 0·5·10)',{f'{nm} P{q}':[r1(100*(a+q<=c+e+1e-6).mean()) for e in (-1e-3,0,5,10)] for nm,js,s in (('새',N,False),('전체',allj,False)) for a in [arr(te,js,s)+te.dep.values] for q in (0,5,10)})
# 3 조건별
say('도로시간 보정',row(te,f=corr)); say('관할 본부 밖도',row(te,own=False)); say('도착 뒤 10분 이상 남음',row(te,extra=10)); say('도착 뒤 5분 이상',row(te,extra=5))
for y in range(2021,2026):
    o=F[(F.yr!=y)]; x,_,_=alloc(table(gain(o,P))); say(f'{y}년 평가(나머지로 고름)',row(F[F.yr==y],new=x)); 
lg=te[te.out>=30]; say('30분 이상 탄 화재',row(lg)); say('60분 이상',row(te[te.out>=60]))
A=table(gain(tr,P)); x2,_,_=alloc(A,nmin=2); say('본부 2대 이상',row(te,new=x2)|{'겹침':len(set(x2)&set(N))})
xa,_,_=alloc(table(gain(tr[tr.out>=30],P))); say('30분 이상 화재로 고름',row(lg,new=xa)|{'전체':r1(100*hit(xa,te).mean())})
for nm,k in (('지하층',te.fl<0),('공장·창고',te.place.str.contains('공장|창고|작업장|동식물',na=False)),('공동주택',te.place.str.contains('공동주택',na=False)),('단독주택',te.place.str.contains('단독주택',na=False))): say(nm,row(te[k]))
say('수도권 밖',row(te[~np.isin(C.hq.values[te.c.values],[h for h in HQ if h[:2] in ('서울','인천','경기')])]))
say('본부별',{h:[row(te[C.hq.values[te.c.values]==h])[k] for k in ('특수','새','전체','n')] for h in HQ})
# 위치 근사
for nm,fn in (('반대 방향(T+w)',lambda T,w:T+w),('센터 위치만(max)',np.maximum)):
    o={}
    for k,js,s in (('특수',sp1,True),('많은순',B,False),('MCLP20',M,False),('새',N,False),('전체',allj,False)):
        T=TT[ns:][js] if s else TT[:ns][js]; H=hs[js] if s else hj[js]; m=np.where(H[:,None]==C.hq.values.astype(object)[None,:],T,9e5).min(0)[te.c.values]; o[k]=r1(100*(fn(m,te.w.values)+te.dep.values+P<te.out.values).mean())
    say(nm,o)
okc=C.how.str.startswith('센터').values[te.c.values]; say('센터 주소로 찾은 화재만',row(te[okc]))
# 4 어떤 화재에 보낼 것인가(접수 때 아는 것: 장소·지하 여부)
g=te.assign(h=hit(N,te),l=te.out>=30,long=te.out>=30); g['pl']=g.place.fillna('미상'); q=g.groupby('pl').agg(n=('h','size'),h=('h','mean'),l=('l','mean')).sort_values('n',ascending=False).head(25); say('장소별 닿는 비율',{k:[int(v.n),r1(100*v.h),r1(100*v.l)] for k,v in q.iterrows()})
trl=tr.assign(l=(arr(tr,N)+tr.dep.values+P<tr.out.values)); pm=trl.groupby('place').l.agg(['mean','size']); pm=pm[pm['size']>=100]['mean'].sort_values(ascending=False); H=g.h.values; out={}
for z in (1,2,3,5,8,12,20,40):
    s=set(pm.index[:z]); k=g.place.isin(s).values; out[z]=[list(pm.index[:z])[-3:],r1(100*k.mean()),r1(100*H[k].mean()),r1(100*H[k].sum()/H.sum())]
say('장소 순서로 보낼 때 [장소, 출동 %, 닿는 %, 놓치지 않는 %]',out)
say('대원 도착 뒤 요청(요청 뒤 준비)',{q:r1(100*((arr(te,N)+te.crew.values+q)<te.out.values).mean()) for q in (0,5,10)})
# 5 겹침: 실제 접수 시각 순서로 40대를 굴린다. 닿으면 완진까지, 못 닿으면 완진 시각에 돌아선다. 돌아온 뒤 충전 2시간
def replay(js,rest=120,G=te,P=P):
    G=G.sort_values('t'); t=(G.t-G.t.min()).dt.total_seconds().values/60; free=np.zeros(len(js)); H=hj[js]; ch=C.hq.values.astype(object); n=0; none=0
    for i,(c_,w,d,o) in enumerate(zip(G.c.values,G.w.values,G.dep.values,G.out.values)):
        ok=np.where((H==ch[c_])&(free<=t[i]+d))[0]
        if not len(ok): none+=1; continue
        a=np.sqrt(TT[js[ok],c_]**2+w*w); b=a.argmin(); a=a[b]+d+P
        if a<o: n+=1; free[ok[b]]=t[i]+o+(a-d-P)+rest
        else: free[ok[b]]=t[i]+max(o,d)+max(0,o-d-P)+ (30 if o-d-P>0 else 0)
    return [r1(100*n/len(G)),r1(100*none/len(G))]
say('겹침 반영(닿음%, 보낼 로봇 없음%)',{k:replay(PL[k]) for k in ('새10','많은순','MCLP20')}|{'새10 충전 60분':replay(N,60)})
# 6 초진 기준
def rd(p):
    for e in ('utf-8-sig','cp949'):
        try: return pd.read_csv(p,encoding=e,dtype=str,low_memory=False)
        except UnicodeDecodeError: pass
f=pd.concat([rd('../raw_v6/f2123.csv'),rd('../raw_v6/f2024.csv')]); f=f[f['화재유형']=='건축,구조물']; T=lambda c:pd.to_datetime(f[c].str[:16],format='%Y-%m-%d %H:%M',errors='coerce')
Z=pd.DataFrame({'t':T('접수일시'),'cen':f['119안전센터'],'out':(T('완진일시')-T('접수일시')).dt.total_seconds()/60,'ctl':(T('초진일시')-T('접수일시')).dt.total_seconds()/60,'home':(T('귀소일시')-T('접수일시')).dt.total_seconds()/60,'casualty':pd.to_numeric(f['인명피해(명)소계'],errors='coerce')}).dropna(subset=['t','cen','ctl']).drop_duplicates(['t','cen','out'])
J=tr.assign(cen=C.cen.values[tr.c.values]).merge(Z,on=['t','cen','out'],how='inner'); say('초진 결합',{'결합률':r1(100*len(J)/len(tr)),'초진 중앙':float(J.ctl.median()),'완진 중앙':float(J.out.median()),'귀소 중앙':float(J.home.median())})
x,_,_=alloc(table(gain(tr[tr.yr<=2023],P))); J4=J[(J.yr==2024)&(J.ctl>=0)]
say('2024 완진 전',row(J4,new=x)); say('2024 초진 전',row(J4,new=x,end='ctl')); xc,_,_=alloc(table(gain(J[(J.yr<=2023)&(J.ctl>=0)],P,end='ctl'))); say('2024 초진 전(초진으로 고름)',row(J4,new=xc,end='ctl')); say('인명피해 난 화재(완진 전)',row(J4[J4.casualty>0],new=x))
rem=(te.out.values-(arr(te,N)+te.dep.values+P)); k=rem>0; say('도착 뒤 48분 넘게 탄 비율',r1(100*(rem[k]>48).mean()))
# 7 맞바꿈의 안정성: 준비 5분을 줄인 40대와 같아지는 대수
def eq(G,sel=tr,a=10,b=5,f=None,own=True,w=None):
    R=table(gain(sel,a,f=f),nmax=60); x,_,_=alloc(R,p=40); g=hit(x,G,P=b,f=f).mean(); lo,hi=40,242
    if hit(allj,G,P=a,f=f).mean()<g: return '242 초과'
    while hi-lo>2:
        m=(lo+hi)//2; m=(lo+hi)//2; lo,hi=(lo,m) if hit(alloc(R,p=m)[0],G,P=a,f=f).mean()>=g else (m,hi)
    return hi
say('5분 단축과 같아지는 대수',{'기준 10→5':eq(te),'15→10':eq(te,a=15,b=10),'20→15':eq(te,a=20,b=15),'10→7':eq(te,b=7),'10→8':eq(te,b=8),'10→9':eq(te,b=9),'보정 시간':eq(te,f=corr),'30분 이상 화재':eq(lg),'지하층':eq(te[te.fl<0]),'공장창고':eq(te[te.place.str.contains('공장|창고|작업장|동식물',na=False)])}|{f'{y}년':eq(F[F.yr==y],sel=F[F.yr!=y]) for y in range(2021,2025)})
json.dump(OUT,open('ext7.json','w'),ensure_ascii=False,indent=1)
