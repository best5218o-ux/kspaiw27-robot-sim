"""표의 편도 15분 줄, 헛걸음, 소방대 도착 뒤 10분 안 구간 → out9k.json"""
src=open('run9j.py').read(); exec(src.split("P=lambda h:")[0]); hc=ch[p25['d'].c.values]; c1_=np.maximum(p25['d'].crew.values,p25['d'].dep.values);
g_=G[G.yr<=2023]; P24=pack(G[G.yr==2024]); lim(0); x3=alloc(search(g_,9))[0]; q4=P24['d'].reset_index(drop=True); q4['i']=q4.index; j=q4.merge(J4[['t','c','out','ctl','casualty']].drop_duplicates(['t','c','out']),on=['t','c','out'],how='left'); j=j[j.ok&(j.ctl>=0)]
def cap(m):
    if m==0: lim(1)
    elif m>=900: lim(0)
    else: globals().__setitem__('TA',np.where((TA0<=m)|own,TA0,9e5))
def row(x,m,x4):
    cap(m); h,en,wh,st,_=sim(p25,x,full=True); e4=sim(P24,x4,full=True)[1]; lim(0); hit=k&(en<o_)
    return dict(닿음=r1(100*hit[k].mean()),하루=round(int(st[0])/len(x)/365,2),헛걸음=r1(100*(1-h/st[0])),초진=r1(100*(e4[j.i.values]<j.ctl).mean()),긴불=r1(100*hit[k&(o_>=60)].mean()),십분안=r1(100*(hit&(en<=c1_+10))[k].mean())),hit,hit&(en<=c1_+10)
R={}
for m in (10,15,20,40,999): R[m]=row(N,m,x3); say(f'새 40곳 편도 {m}',R[m][0])
lim(0); SP_=row(s40,999,s40); say('특수',SP_[0])
def ci(a,b):
    z=pd.DataFrame({'c':hc[k],'d':(a.astype(float)-b)[k]}).groupby('c').d.agg(['sum','size']).values; g=np.random.default_rng(8); v=[(lambda q:100*z[q,0].sum()/z[q,1].sum())(g.integers(0,len(z),len(z))) for _ in range(4000)]; return [r1(100*(a.astype(float)-b)[k].mean()),r1(np.percentile(v,2.5)),r1(np.percentile(v,97.5))]
say('10분 안 구간 [새15-특수, 새전체-특수, 새15-새전체]',[ci(R[15][2],SP_[2]),ci(R[999][2],SP_[2]),ci(R[15][2],R[999][2])]); say('완진 구간 [새15-특수]',ci(R[15][1],SP_[1]))
json.dump(OUT,open('out9k.json','w'),ensure_ascii=False,indent=1,default=str)
