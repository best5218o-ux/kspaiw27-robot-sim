"""주행시간·조건·해를 바꾼 비교(본부마다 주행시간을 같게 둠)"""
t0=time.time(); BG15={}; SV15={}
for mn in (5,10,15,20,25,30,35,40):
    tg=40.*mn*DAYS4; f=fit_rule(XJ,'fix',tg); run(f'_고{mn}',XJ,f); r={'고정':R[f'_고{mn}']}
    for nm,kd in (('표초진','tab2'),('AI','ai')): runH(f'_{nm}{mn}',XJ,fitH(XJ,kd,f)); r[nm]=R[f'_{nm}{mn}']
    if mn!=20: runH(f'_2단계{mn}',XJ,fitH(XJ,'two',f,grid=GRD))
    r['2단계']=R[f'_2단계{mn}'] if mn!=20 else R['H|2단계']; run(f'_전국{mn}',XJ,fit_rule(XJ,'ai',tg)); r['전국AI']=R[f'_전국{mn}']
    BG15[mn]=dict(r,CI=ciw(f'_AI{mn}',f'_고{mn}'),CI표=ciw(f'_AI{mn}',f'_표초진{mn}')); print(mn,{k:(round(float(v['주행'])),v['활동'],float(v['긴'])) for k,v in r.items()},[float(x) for x in BG15[mn]['CI']],[float(x) for x in BG15[mn]['CI표']],round(time.time()-t0),flush=True)
def sv15(nm,**c):
    f=fit_rule(XJ,'fix',TG,**c); a=run('S|고정|'+nm,XJ,f); b=runH('S|AI|'+nm,XJ,fitH(XJ,'ai',f,**c)); SV15[nm]=dict(고정=a,AI=b,CI=ciw('S|AI|'+nm,'S|고정|'+nm),긴=cir('S|AI|'+nm,'S|고정|'+nm,lgm),고정대기준=ciw('S|고정|'+nm,'제안|고정'),AI대기준=ciw('S|AI|'+nm,'제안|고정')); print(nm,'주행',a['주행'],round(b['주행']),'활동',a['활동'],b['활동'],[float(v) for v in SV15[nm]['CI']],'고정 대비',[float(v) for v in SV15[nm]['고정대기준']],[float(v) for v in SV15[nm]['AI대기준']],round(time.time()-t0),flush=True)
for nm,c in (('세팅3',dict(q=3)),('세팅10',dict(q=10)),('계단0.4',dict(v=.4)),('배터리60',dict(cap=60.)),('배터리180',dict(cap=180.)),('교체',dict(rest=0)),('주행1.5',dict(f=1.5)),('지연5',dict(lag=5)),('성능모두',dict(q=3,v=.4,cap=180.,rest=0))): sv15(nm,**c)
print('AI(본부별) - 배터리 2배(고정)',ciw('H|AI','S|고정|배터리180'))
# 공동주택 도달률을 지키는 가중
u5=L['장소중분류'].values[i5]; ap=okb&(u5=='공동주택'); apL=L['장소중분류'].values=='공동주택'; AP15={}
for w in (1.5,2.,3.):
    W_=np.where(apL,w,1.); ko={}
    for h in HQ:
        r=rowsH(XJ)[h]; tv=sumH(h,r,6,**kF); ko[h]=solve(lambda z:sum(S16(PKH[y,h],r,b=z/W_[PKH[y,h]['i']])[1][6] for y in ys4),tv,0.,1.2,it=19)
    runH(f'H|공동{w}',XJ,{h:dict(b=ko[h]/W_[PK5[h]['i']]) for h in HQ}); AP15[w]=dict(R[f'H|공동{w}'],공동=100*HT[f'H|공동{w}'][ap].mean()); print('공동주택 가중',w,sh(R[f'H|공동{w}']),round(AP15[w]['공동'],1),ciw(f'H|공동{w}','제안|고정'))
USE15={x:(int((okb&(u5==x)).sum()),round(AC['제안|고정'][okb&(u5==x)].sum()/60),round(AC['H|AI'][okb&(u5==x)].sum()/60),round(float(100*HT['제안|고정'][okb&(u5==x)].mean()),1),round(float(100*HT['H|AI'][okb&(u5==x)].mean()),1)) for x in pd.Series(u5[okb]).value_counts().head(10).index}; print(USE15)
