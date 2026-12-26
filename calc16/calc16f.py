"""앱과 검산 코드에 넣을 기준과 대조값(kap=40). 2단계는 제안 거점은 본부마다 48가지, 다른 거점은 12가지 가운데 고른다."""
t0=time.time(); HQL=list(HQ); g6=lambda v:float('%.6g'%v); PX=dict(new=XJ,mclp=xm,special=xs,all=np.array(sorted(j for h in HQ for j in ST[h]))); al_=ALK(); BD=(5,10,15,20,25,30,35,40)
LH={m:{k:{} for k in PX} for m in('ai','once','tab','two')}; LN={m:{k:{} for k in PX} for m in('fix','ai','once','tab')}; cl=lambda v,m:g6(min(v,m))
for k,x in PX.items():
    x=np.asarray(x)
    for mn in BD:
        tg=40.*mn*DAYS4; f=fit_rule(x,'fix',tg); s=str(mn); LN['fix'][k][s]=g6(f['lim'])
        for m,kd in (('ai','ai'),('once','once'),('tab','tab2')): o=fitK(x,kd,f); LH[m][k][s]=[g6(LAMK(o[h])) for h in HQL]
        LN['ai'][k][s]=g6(lam_(x,tg,al=al_)/(1-al_)*90); LN['once'][k][s]=g6(lam_(x,tg,al=al_,once=True)/(1-al_)*90); LN['tab'][k][s]=g6(lam_(x,tg,al=al_,**TB2)/(1-al_)*90)
        G=G2 if (k=='new' and mn==20) else G2B[mn] if k=='new' else fit2K(x,f,wg=(10.,20.,40.),rg_=(1.,2.,4.,12.))[1]
        LH['two'][k][s]=[[cl(G[h]['L1'],999) for h in HQL],[G[h]['w'] for h in HQL],[cl(G[h]['L2'],999) for h in HQL]]
    print(k,LN['ai'][k]['20'],round(time.time()-t0),flush=True)
for p_ in [p25,*PK5.values()]:   # 지워진 배열의 번호가 다시 쓰여 옛 표가 붙는 일을 막는다
    for k_ in [k_ for k_ in p_ if isinstance(k_,tuple) and k_ and k_[0]=='Q']: p_.pop(k_)
qz=lambda P:np.clip(np.round(P*8000),0,8000)/8000; P0q=P0.copy(); P0q[i5]=qz(P0[i5]); LQq=qz(LQ); PAq=PP.copy(); PAq[i5]=qz(PP[i5]); LTq=qz(LQT); CH={}
bl=lambda v,cap=90.:v*(1-ALK(cap))/cap
def ch_(key,rows,mk,sep=True,ref=None):
    rows=np.asarray(rows); RHx=rowsH(rows); h_=0; st=np.zeros(7)
    if sep:
        for z,h in enumerate(HQL): a=S16(PK5[h],RHx[h],**mk(z)); h_+=a[0]; st+=a[1]
    else: h_,st=S16(p25,rows,**mk(0))
    CH[key]=[int(h_),int(st[2]),int(st[0]),int(st[1]),round(st[6]/60,1),round(st[4]/60,1)]
def two_(q,z): L1,w,L2=q[0][z],q[1][z],q[2][z]; return dict(own0=1,b=.9/L2,Pa=np.full_like(P0,.9*L1/L2),LQm=TWB[w])
TWB={w:np.where(un0&(T0_>=w),.9,0.)[:,None]*np.ones((1,LQT.shape[1])) for w in WG}
A1=lambda **k:dict(al=ALK(k.get('cap',90.)),LQm=LQq,Pa=P0q,**k)
for k in ('new','mclp','special'):
    for mn in (('5','10','20','30','40') if k=='new' else ('20',)):
        ch_(f'{k}|fix|{mn}',PX[k],lambda z:dict(FX,lim=LN['fix'][k][mn]),sep=False); ch_(f'{k}|ai|{mn}|H',PX[k],lambda z:dict(b=bl(LH['ai'][k][mn][z]),**A1())); ch_(f'{k}|tab|{mn}|H',PX[k],lambda z:dict(b=bl(LH['tab'][k][mn][z]),al=al_,Pa=PAq,LQm=LTq)); ch_(f'{k}|once|{mn}|H',PX[k],lambda z:dict(b=bl(LH['once'][k][mn][z]),once=True,**A1())); ch_(f'{k}|two|{mn}|H',PX[k],lambda z:two_(LH['two'][k][mn],z)); ch_(f'{k}|ai|{mn}',PX[k],lambda z:dict(b=bl(LN['ai'][k][mn]),**A1()),sep=False)
    ch_(f'{k}|all|0',PX[k],lambda z:dict(FX,lim=1e9),sep=False)
ch_('new|ai|20|v1',XJ,lambda z:dict(b=bl(LN['ai']['new']['20']),q=3,lag=4,rest=0,f=1.2,**A1()),sep=False); ch_('new|ai|20|v2',XJ,lambda z:dict(b=bl(LN['ai']['new']['20'],60.),v=.4,**A1(cap=60.)),sep=False); ch_('new|ai|20|v3',XJ,lambda z:dict(b=bl(LN['ai']['new']['20'],180.),**A1(cap=180.)),sep=False)
print({k:v for k,v in CH.items() if '|20' in k}); json.dump(dict(lamH=LH,lam=LN,chk=CH),open(V10+'app16.json','w'),ensure_ascii=False,separators=(',',':')); print(round(time.time()-t0))
for p_ in [p25,*PK5.values()]: p_.pop('PK4',None)
