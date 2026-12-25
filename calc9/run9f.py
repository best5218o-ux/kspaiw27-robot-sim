"""편도 상한을 늘릴 때 늘어난 출동의 실속, 40분 상한에서 본부별 손해와 늦는 시간 → out9f.json"""
src=open('run9e.py').read(); exec(src.split("st_of=np.array")[0]); al=np.arange(ns); C_={}
def full(x,on,**k): lim(on); z=sim(p25,x,full=True,**k); lim(0); return z
S_=full(s40,0); hs_=ok&(S_[1]<o)
for m in (1,10,20,30,40,60,0): z=full(N,m); C_[m]=(z[0],int(z[3][0]))
ks=[1,10,20,30,40,60,0]; say('넓힐 때 늘어난 출동 중 닿은 비율(%)',{f'{a}→{b}':[C_[b][1]-C_[a][1],r1(100*(C_[b][0]-C_[a][0])/(C_[b][1]-C_[a][1]))] for a,b in zip(ks,ks[1:])}); say('40 너머 전체',r1(100*(C_[0][0]-C_[40][0])/(C_[0][1]-C_[40][1])))
z=full(N,40); hit=ok&(z[1]<o); say('40분: 닿은 화재에서 세팅까지 마친 때가 소방대보다 늦은 중앙값(분)',r1(np.median((z[1]-cr)[hit]))); say('40분: 최소',r1((z[1]-cr)[hit].min()))
say('40분 본부별 [새40분, 특수]',{x:[r1(100*hit[ok&(hc==x)].mean()),r1(100*hs_[ok&(hc==x)].mean())] for x in HQ}); say('40분 상한, 도착 뒤 호출 [새, 특수, 관할만]',[pc(full(N,40,req=1)[0]),pc(full(s40,0,req=1)[0]),pc(full(O,1,req=1)[0])])
def ci(a,b):
    z=pd.DataFrame({'c':hc[ok],'d':(a.astype(float)-b)[ok]}).groupby('c').d.agg(['sum','size']).values; rg=np.random.default_rng(8); v=[(lambda k:100*z[k,0].sum()/z[k,1].sum())(rg.integers(0,len(z),len(z))) for _ in range(4000)]; return [r1(100*(a.astype(float)-b)[ok].mean()),r1(np.percentile(v,2.5)),r1(np.percentile(v,97.5))]
say('구간 새40분-특수',ci(hit,hs_)); say('구간 새-기존',ci(full(N,0)[1]<o,full(PZ['기존'],0)[1]<o))
yr={}
for y in range(2021,2025):
    p=pack(G[G.yr==y]); g_=G[G.yr!=y]; lim(0); x=alloc(search(g_,9))[0]; s_=spec(g_)[0]; lim(40); a=sim(p,x); lim(0); yr[y]=[pc(a,p),pc(sim(p,s_),p)]
say('해마다 [새40분, 특수]',yr)
rg=np.random.default_rng(3)
json.dump(OUT,open('out9f.json','w'),ensure_ascii=False,indent=1,default=str)
