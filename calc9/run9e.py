"""v40 표와 그림: 이른 준비, 초진, 편도 상한, 화재 많은 순(실제 관할로 센 전국 순위, 본부마다 1곳 이상) → out9e.json, fig9e.npz"""
src=open('run9b.py').read(); exec(src.split("lim(1); O=best(Gt,40); O3")[0]); OUT.clear(); O=np.load('plans9b.npz')['관할']; hc=ch[d.c.values]
base_lim=lim
def lim(on):   # 0 본부 안, 1 관할만, 'm' 관할 또는 센터까지 m분
    global TA
    if on in (0,1): base_lim(on)
    else: TA=np.where((TA0<=on)|own,TA0,9e5)
st_of=np.array([np.where(own[:,c])[0][0] for c in range(nc)])
def busy(G_):
    v=np.bincount(st_of[G_[G_.ok].c.values],minlength=ns); od=np.argsort(-v,kind='stable'); sel=[next(j for j in od if hj[j]==x) for x in HQ]; return np.array(sorted(sel+[j for j in od if j not in sel][:40-len(sel)]))
g_=G[G.yr<=2023]; P24=pack(G[G.yr==2024]); lim(0); s3=spec(g_)[0]; x3=alloc(search(g_,9))[0]; k3=alloc(table(cover(g_[g_.ok],int(cb[2:])) if False else cover(g_[g_.ok],12)))[0]; lim(1); O3=best(g_,40); lim(0)
q4=P24['d'].reset_index(drop=True); q4['i']=q4.index; j=q4.merge(J4[['t','c','out','ctl','casualty']].drop_duplicates(['t','c','out']),on=['t','c','out'],how='left'); j=j[j.ok&(j.ctl>=0)]; cs=(j.casualty>0).values
def row(x,on,x24):
    lim(on); e_=lambda q:sim(p25,x,q,full=True); h,en,wh,st,a=e_(5); hit=ok&(en<o); a4=sim(P24,x24,full=True)[1][j.i.values]; o_={'10분안':r1(100*(hit&(en<=cr+10)).sum()/ok.sum()),'세팅3':pc(e_(3)[0]),'기준':pc(h),'세팅10':pc(e_(10)[0]),'초진':r1(100*(a4<j.ctl).mean()),'인명완진':r1(100*(a4<j.out)[cs].mean()),'인명초진':r1(100*(a4<j.ctl)[cs].mean()),'하루':round(int(st[0])/len(x)/365,2),'헛걸음':r1(100*(1-h/st[0]))}; lim(0); return o_
B40=busy(Gt); say('표',{'특수40':row(s40,0,s3),'많은순':row(B40,0,busy(g_)),'기존':row(PZ['기존'],0,k3),'관할만':row(O,1,O3),'새30분':row(N,30,x3),'새40분':row(N,40,x3),'새':row(N,0,x3),'전체242':row(al_,0,al_)})
say('상한 곡선 새',{m:(lim(m),pc(sim(p25,N)))[1] for m in range(0,125,5)}); lim(0); TA_=TA0.copy()
def spc(m):
    global TA; TA=np.where(TA0<=m,TA0,9e5); return pc(sim(p25,s40))
say('상한 곡선 특수',{m:spc(m) for m in range(5,125,5)}); lim(0)
def ci(a,b): 
    z=pd.DataFrame({'c':hc[ok],'d':(a.astype(float)-b)[ok]}).groupby('c').d.agg(['sum','size']).values; rg=np.random.default_rng(8); v=[(lambda k:100*z[k,0].sum()/z[k,1].sum())(rg.integers(0,len(z),len(z))) for _ in range(4000)]; return [r1(100*(a.astype(float)-b)[ok].mean()),r1(np.percentile(v,2.5)),r1(np.percentile(v,97.5))]
f_=lambda x,on:(lim(on),sim(p25,x,full=True)[1]<o)[1]; A,B_,C1,E1=f_(N,0),f_(s40,0),f_(O,1),f_(N,30); lim(0); say('구간 새30-특수',ci(E1,B_)); say('구간 새-관할만',ci(A,C1))
say('본부별 관할만>특수',{x:[r1(100*C1[ok&(hc==x)].mean()),r1(100*B_[ok&(hc==x)].mean())] for x in HQ if C1[ok&(hc==x)].mean()>B_[ok&(hc==x)].mean()}); say('그 본부 화재 몫',r1(100*np.isin(hc[ok],[x for x in HQ if C1[ok&(hc==x)].mean()>B_[ok&(hc==x)].mean()]).mean()))
say('해마다 관할만',W.get('x')); np.savez('plans9e.npz',많은순=B40); json.dump(OUT,open('out9e.json','w'),ensure_ascii=False,indent=1,default=str)
