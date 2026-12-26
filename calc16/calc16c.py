"""kap=40일 때 조건, 주행시간, 해, 인명피해 화재를 바꾼 비교"""
t0=time.time(); SV16={}; BG16={}; G2B={}
def sv16(nm,**c):
    f=fit_rule(XJ,'fix',TG,**{k:v for k,v in c.items()}); rN('V|고정|'+nm,XJ,{**f}) if 'cap' not in c else (run('V|고정|'+nm,XJ,f),fin('V|고정|'+nm,S16(p25,XJ,full=True,**f)[3]))
    ko=fitK(XJ,'ai',f,**c); rk('V|AI|'+nm,XJ,ko); fin('V|AI|'+nm); r=cmp_('V|AI|'+nm,'V|고정|'+nm); SV16[nm]=dict(고정=dict(R['V|고정|'+nm]),AI=dict(R['V|AI|'+nm]),CI=r['활동'],이른=r['이른'],본부=r['본부'],고정대기준=[float(x) for x in ciw('V|고정|'+nm,'제안|고정')],AI대기준=[float(x) for x in ciw('V|AI|'+nm,'제안|고정')]); print(nm,round(R['V|고정|'+nm]['주행']),round(R['V|AI|'+nm]['주행']),R['V|고정|'+nm]['활동'],R['V|AI|'+nm]['활동'],r['활동'],'이른',r['이른'],'본부',r['본부'],'고정대기준',SV16[nm]['고정대기준'],SV16[nm]['AI대기준'],round(time.time()-t0),flush=True)
FAR16={}
for z_ in (1.3,1.5): Xf=np.where((X_>20)&(X_<9e5),X_*z_,X_); sv16(f'먼주행{z_}',Xm=Xf)
for nm,c in (('세팅3',dict(q=3)),('세팅10',dict(q=10)),('계단0.4',dict(v=.4)),('배터리60',dict(cap=60.)),('배터리180',dict(cap=180.)),('교체',dict(rest=0)),('주행1.5',dict(f=1.5)),('지연5',dict(lag=5)),('악조건',dict(q=10,cap=60.,f=1.5,lag=5))): sv16(nm,**c)
print('AI - 배터리 2배(고정)',ciw('6|AI','V|고정|배터리180'),cir('306|AI','30V|고정|배터리180',okb))
for mn in (5,10,15,20,25,30,35,40):
    tg=40.*mn*DAYS4; f=fit_rule(XJ,'fix',tg); rN(f'B|고{mn}',XJ,f); r={'고정':dict(R[f'B|고{mn}'])}
    for nm,kd in (('표','tab2'),('AI','ai')): rk(f'B|{nm}{mn}',XJ,fitK(XJ,kd,f)); fin(f'B|{nm}{mn}'); r[nm]=dict(R[f'B|{nm}{mn}'])
    k2,G2B[mn]=fitK(XJ,'two3',f); rk(f'B|2단계{mn}',XJ,k2); fin(f'B|2단계{mn}'); r['2단계']=dict(R[f'B|2단계{mn}'])
    a=cmp_(f'B|AI{mn}',f'B|고{mn}'); b=cmp_(f'B|AI{mn}',f'B|2단계{mn}'); BG16[mn]=dict(r,CI=a['활동'],이른=a['이른'],CI2=b['활동'],이른2=b['이른']); print(mn,{k:(round(float(v['주행'])),float(v['활동']),float(v['이른'])) for k,v in r.items()},a['활동'],a['이른'],b['활동'],b['이른'],round(time.time()-t0),flush=True)
Fx2=F.rename(columns={'접수일시':'t'}).copy(); Fx2['n']=Fx2.groupby(K_).cumcount(); L2_=L.reset_index(drop=True).merge(Fx2[K_+['n','사망','부상']],on=K_+['n'],how='left'); cas=(num(L2_['사망']).fillna(0)+num(L2_['부상']).fillna(0)).values[i5]>0; dead=num(L2_['사망']).fillna(0).values[i5]>0; cz=okb&cas; dz=okb&dead
rt_=lambda k,m:round(float(100*HT[k][m].mean()),1)
CAS16=dict(건=int(cz.sum()),사망건=int(dz.sum()),완진전={k:rt_(k,cz) for k in('제안|고정','6|AI','6|2단계','6|표')},이른={k:rt_('30'+k,cz) for k in('제안|고정','6|AI','6|2단계','6|표')},초진전={k:rt_('전'+k,cz) for k in('제안|고정','6|AI')},CI완진전=[float(x) for x in cir('6|AI','제안|고정',cz)],CI이른=[float(x) for x in cir('306|AI','30제안|고정',cz)],CI초진전=[float(x) for x in cir('전6|AI','전제안|고정',cz)],사망완진전=[rt_('제안|고정',dz),rt_('6|AI',dz)],사망이른=[rt_('30제안|고정',dz),rt_('306|AI',dz)],활동=[round(float(AC[k][cz].sum()/60)) for k in('제안|고정','6|AI')],활동CI=None); print('인명피해',CAS16)
u5=L['장소중분류'].values[i5]; USE16={x:(int((okb&(u5==x)).sum()),round(AC['제안|고정'][okb&(u5==x)].sum()/60),round(AC['6|AI'][okb&(u5==x)].sum()/60),rt_('제안|고정',okb&(u5==x)),rt_('6|AI',okb&(u5==x)),rt_('30제안|고정',okb&(u5==x)),rt_('306|AI',okb&(u5==x))) for x in pd.Series(u5[okb]).value_counts().head(10).index}; print(USE16,round(time.time()-t0))
