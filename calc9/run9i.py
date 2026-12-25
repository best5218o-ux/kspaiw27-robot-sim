"""v43 표와 그림(c): 2단계 출동의 초진·구간, 편도 상한별 전체/1시간 넘게 탄 화재, 관할 화재 몫 → out9i.json"""
src=open('run9h.py').read(); exec(src.split("a=two(p25,N,1e5,1e9)")[0]); src2=open('run9e.py').read()
g_=G[G.yr<=2023]; P24=pack(G[G.yr==2024]); lim(0); x3=alloc(search(g_,9))[0]
q4=P24['d'].reset_index(drop=True); q4['i']=q4.index; j=q4.merge(J4[['t','c','out','ctl','casualty']].drop_duplicates(['t','c','out']),on=['t','c','out'],how='left'); j=j[j.ok&(j.ctl>=0)]
say('2단계 초진 2024',r1(100*(two(P24,x3,40,20)[1][j.i.values]<j.ctl).mean())); say('확인: 본부 전체 초진 2024',r1(100*(two(P24,x3,1e5,1e9)[1][j.i.values]<j.ctl).mean()))
big=ok&(o>=60)
def cv(m):
    if m==0: lim(1)
    else: globals().__setitem__('TA',np.where((TA0<=m)|own,TA0,9e5))
    e=sim(p25,N,full=True)[1]; lim(0); h=e<o; return [round(100*h[ok].mean(),2),round(100*h[big].mean(),2)]
say('상한별 [전체, 1시간 넘게]',{m:cv(m) for m in range(0,125,5)})
S_=sim(p25,s40,full=True)[1]<o; Tw_=two(p25,N,40,20)[1]<o; F_=sim(p25,N,full=True)[1]<o; lim(40); C40=sim(p25,N,full=True)[1]<o; lim(0)
def ci(a,b,k=ok):
    z=pd.DataFrame({'c':hc[k],'d':(a.astype(float)-b)[k]}).groupby('c').d.agg(['sum','size']).values; rg=np.random.default_rng(8); v=[(lambda q:100*z[q,0].sum()/z[q,1].sum())(rg.integers(0,len(z),len(z))) for _ in range(4000)]; return [r1(100*(a.astype(float)-b)[k].mean()),r1(np.percentile(v,2.5)),r1(np.percentile(v,97.5))]
say('구간 [2단계-특수, 1시간 넘게: 40분-특수, 2단계-특수, 본부전체-특수]',[ci(Tw_,S_),ci(C40,S_,big),ci(Tw_,S_,big),ci(F_,S_,big)])
say('관할 화재 몫 [관할용 40곳, 새 40곳]',[r1(100*own[x].any(0)[d.c.values[ok]].mean()) for x in (O,N)]); say('본부별 [2단계, 특수]',{x:[r1(100*Tw_[ok&(hc==x)].mean()),r1(100*S_[ok&(hc==x)].mean())] for x in HQ}); say('도착 뒤 호출 [새, 특수]',[pc(sim(p25,x,req=1)) for x in (N,s40)])
say('2단계 세팅10·3',[pc(two(p25,N,40,20,q=q)[0]) for q in (10,3)])
json.dump(OUT,open('out9i.json','w'),ensure_ascii=False,indent=1,default=str)
