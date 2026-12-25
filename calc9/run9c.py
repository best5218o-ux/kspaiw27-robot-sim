"""출동 범위의 중간값(편도 주행 상한), 초진 기준 구간, 헛걸음, 정비 휴무 → out9c.json"""
src=open('run9b.py').read(); exec(src.split("lim(1); O=best(Gt,40); O3")[0].replace("open('out9b.json','w')","open('/dev/null','w')")); OUT.clear()
PO=np.load('plans9b.npz'); O=PO['관할']; hc=ch[d.c.values]; exec([l for l in open('run9.py').read().split('\n') if l.startswith('def ci(')][0]+'\n'+[l for l in open('run9.py').read().split('\n') if l.startswith('    z=(a.astype')][0])
def cap(m):
    global TA; TA=np.where((TA0<=m)|own,TA0,9e5)
def trip(x):
    h,en,wh,st,a=sim(p25,x,full=True); go=wh>=0; s_=np.maximum(p25['dp'],0); td=(a-s_)[go]; o_=o[go]; hit=(ok&(en<o))[go]
    return dict(닿음=pc(h),하루=round(int(st[0])/len(x)/365,2),헛걸음=r1(100*(1-h/st[0])),도착전꺼짐=r1(100*(a[go]>=o_).mean()),관할밖출동=r1(100*(~own[x][wh[go],d.c.values[go]]).mean()) if x.max()<ns else None,편도중앙=r1(np.median(td)),편도95=r1(np.percentile(td,95)),맡은화재=r1(100*(ok&go).sum()/ok.sum()))
lim(0); say('본부 안',{'새':trip(N),'특수40':trip(s40)}); lim(1); say('관할만',trip(O)); 
say('편도 상한: 새 40곳',{m:(cap(m),trip(N))[1] for m in (10,15,20,25,30,40,60,90)}); say('편도 상한: 특수',{m:(cap(m),pc(sim(p25,s40)))[1] for m in (20,30,40,60,90)})
J=d.reset_index(drop=True); J['i']=J.index
g_=G[G.yr<=2023]; P24=pack(G[G.yr==2024]); s3=spec(g_)[0] if (lim(0) is None) else None; r3=search(g_,9); x3=alloc(r3)[0]; lim(1); O3=best(g_,40)
q4=P24['d'].reset_index(drop=True); q4['i']=q4.index; j=q4.merge(J4[['t','c','out','ctl','casualty']].drop_duplicates(['t','c','out']),on=['t','c','out'],how='left'); j=j[j.ok&(j.ctl>=0)]; h24=ch[j.c.values]
def pre(x,on): lim(on); return sim(P24,x,full=True)[1][j.i.values]<j.ctl.values
def ci2(a,b):
    z=pd.DataFrame({'c':h24,'d':a.astype(float)-b}).groupby('c').d.agg(['sum','size']).values; rg=np.random.default_rng(8); v=[(lambda k:100*z[k,0].sum()/z[k,1].sum())(rg.integers(0,len(z),len(z))) for _ in range(4000)]; return [r1(100*(a.astype(float)-b).mean()),r1(np.percentile(v,2.5)),r1(np.percentile(v,97.5))]
A,B,C_=pre(x3,0),pre(s3,0),pre(O3,1); say('초진 전 2024 [새, 특수, 관할만]',[r1(100*z.mean()) for z in (A,B,C_)]); say('초진 전 차이 [새-특수, 특수-관할만]',[ci2(A,B),ci2(B,C_)])
lim(0); say('관할 이웃까지',None) if 0 else None
json.dump(OUT,open('out9c.json','w'),ensure_ascii=False,indent=1,default=str)
