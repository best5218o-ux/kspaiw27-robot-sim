"""지휘팀이 로봇을 자기 소방서 관할에서만 쓰는 경우. 관할이 겹치지 않아 소방서마다 따로 세면 정확한 최적이다. → out9b.json"""
exec(open('base9.py').read()); W=json.load(open('out9.json')); PZ=np.load('plans9.npz'); N,s40=PZ['새'],PZ['특수40']
Gt=G[G.yr<=2024]; p25=pack(D); d=p25['d']; pc=lambda h,p=p25:r1(100*h/p['den']); al_=np.arange(ns); ok=d.ok.values; o=d.out.values; cr=np.maximum(d.crew.values,d.dep.values)
own=np.zeros_like(TA,bool); own[:ns]=(S['소방서'].values.astype(object)[:,None]==C.st.values.astype(object)[None,:])&(S['본부'].values.astype(object)[:,None]==C.hq.values.astype(object)[None,:])
say('관할 있는 소방서',int(own[:ns].any(1).sum())); say('관할이 지정된 화재 몫(2025)',r1(100*own.any(0)[d.c.values[ok]].mean())); print('소방서 없는 센터',C[~own.any(0)][['hq','st','cen','n']].head(30).to_string())
for c in np.where(~own.any(0))[0]: own[np.where(hj==C.hq.values[c])[0][TA[np.where(hj==C.hq.values[c])[0],c].argmin()],c]=True   # 이름이 맞지 않는 센터 24곳은 본부 안 가장 가까운 소방서 관할로
assert own.any(0).all()
TA0=TA.copy()
def lim(on):
    global TA; TA=np.where(own,TA0,9e5) if on else TA0
def best(G_,n,**k):
    p=pack(G_); h=sim(p,al_,full=True,**k); en,wh=h[1],h[2]; v=np.bincount(wh[(wh>=0)&p['d'].ok.values&(en<p['d'].out.values)],minlength=ns); od=np.argsort(-v,kind='stable'); sel=[next(j for j in od if hj[j]==x) for x in HQ]; return np.array(sorted(sel+[j for j in od if j not in sel][:n-len(sel)]))
def op(x,**k):
    h,en,wh,st,a=sim(p25,x,full=True,**k); u=ok&(wh>=0); hit=ok&(en<o); rdy=hit&(a+k.get('q',5)<=cr+k.get('dec',10)); return dict(투입=pc(h),도착늦음=r1(np.median((a-cr)[u])),투입화재도착늦음=r1(np.median((a-cr)[hit])),결정때준비=r1(100*rdy.sum()/ok.sum()),투입중준비=r1(100*rdy.sum()/hit.sum()),하루=round(int(st[0])/len(x)/365,2),맡은화재=r1(100*u.sum()/ok.sum()),맡은것중투입=r1(100*hit.sum()/u.sum()))

mk=lambda G_,c:alloc(table(cover(G_[G_.ok],c)))[0]; P24=pack(G[G.yr==2024]); hc=ch[d.c.values]; PL9=PZ; cb=[k for k in W['2025 세팅 0,3,5,10,15'] if k.startswith('기존')][0]
g_=G[G.yr<=2023]; r3=search(g_,9); x3,a3,_=alloc(r3); s3=spec(g_)[0]; q4=P24['d'].reset_index(drop=True); q4['i']=q4.index; j=q4.merge(J4[['t','c','out','ctl','casualty']].drop_duplicates(['t','c','out']),on=['t','c','out'],how='left'); j=j[j.ok&(j.ctl>=0)]
def m24(x,**k):
    a=sim(P24,x,full=True,**k)[1][j.i.values]; cs=(j.casualty>0).values; return [r1(100*v.mean()) for v in (a<j.out,a<j.ctl,(a<j.out)[cs],(a<j.ctl)[cs])]

lim(1); O=best(Gt,40); O3=best(g_,40); say('관할만 곡선',{n:round(100*sim(p25,best(Gt,n))/p25['den'],2) for n in [*range(18,243)]})
lim(0); goal=sim(p25,N); lim(1); say('관할만으로 같아지는 대수',next(n for n in range(40,243) if sim(p25,best(Gt,n))>=goal))
A1=sim(p25,O,full=True)[1]<o
def row(x,on,x24):
    lim(on); u=op(x); return dict(기준=u['투입'],세팅0=pc(sim(p25,x,0)),세팅3=pc(sim(p25,x,3)),세팅10=pc(sim(p25,x,10)),세팅15=pc(sim(p25,x,15)),결정10=pc(sim(p25,x,dec=10)),인명=m24(x24)[2],초진=m24(x24)[1],인명초진=m24(x24)[3],하루=u['하루'],도착늦음=u['도착늦음'],투입화재도착늦음=u['투입화재도착늦음'],맡은화재=u['맡은화재'],맡은것중투입=u['맡은것중투입'],한시간반=pc(sim(p25,x,f=1.5)))
say('표',{'특수40':row(s40,0,s3),'많은순':row(PZ['많은순'],0,busiest(g_[g_.ok],a3)),'기존':row(PZ['기존'],0,mk(g_,int(cb[2:]))),'관할만':row(O,1,O3),'새':row(N,0,x3),'전체242':row(al_,0,al_),'전체242관할':row(al_,1,al_)}); say('기존기준',cb)
lim(0); A2=sim(p25,N,full=True)[1]<o; A3=sim(p25,s40,full=True)[1]<o
def ci(a,b,by):
    z=(a.astype(float)-b)[ok]; q=pd.DataFrame({'c':by[ok],'d':z}).groupby('c').d.agg(['sum','size']).values; rg=np.random.default_rng(8); v=[(lambda k:100*q[k,0].sum()/q[k,1].sum())(rg.integers(0,len(q),len(q))) for _ in range(4000)]; return [r1(100*z.mean())]+[r1(np.percentile(v,i)) for i in (2.5,97.5)]

lim(1); say('관할만 세팅 분별',[round(100*sim(p25,O,q)/p25['den'],2) for q in range(21)]); lim(0)
say('차이 구간 본부: 새-특수, 새-관할만, 특수-관할만',[ci(A2,A3,hc),ci(A2,A1,hc),ci(A3,A1,hc)])
yr={}
for y in range(2021,2026):
    p=pack(G[G.yr==y]); lim(1); yr[y]=pc(sim(p,best(G[G.yr!=y] if y<2025 else Gt,40)),p)
say('관할만 해마다',yr); lim(0); np.savez('plans9b.npz',관할=O); json.dump(OUT,open('out9b.json','w'),ensure_ascii=False,indent=1,default=str)
