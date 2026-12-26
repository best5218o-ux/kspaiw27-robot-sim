"""초진 전 활동, 인명피해 화재, 로봇이 매이는 시간, 앱에 넣을 본부별 기준, 결과 파일"""
t0=time.time()
def pre2(nm):
    k=nm; Ex=ENT[k]; hit=HT[k]; c_=np.where(np.isfinite(ct5)&(ct5>0),ct5,-1.); a=np.where(hit,np.clip(np.minimum(np.minimum(e5c,c_),Ex+90)-Ex,0,None),0); AC['전'+k]=a; HT['전'+k]=hit&(Ex<c_); HT['30'+k]=hit&(Ex-p25['cr']<=30); return dict(초진전활동=round(float(a.sum()/60)),초진전비중=round(float(100*a.sum()/AC[k].sum()),1),초진전도달=round(float(100*HT['전'+k][okb].mean()),1),삼십분=round(float(100*HT['30'+k][okb].mean()),1),늦음=round(float(np.median((Ex-p25['cr'])[hit])),1),늦음긴=round(float(np.median((Ex-p25['cr'])[hit&lgm])),1))
ct5=ctl[i5]; e5c=np.clip(EE[i5],0,2880); ENT={}
def entH(rows,ko):
    RH=rowsH(rows); E_=np.full(p25['n'],1e9)
    for h in HQ: r=S16(PK5[h],RH[h],full=True,**ko[h]); E_[pos25.loc[PK5[h]['i']].values]=r[3]
    return E_
ENT['제안|고정']=S16(p25,XJ,full=True,**RL['제안|고정'])[3]; ENT['제안|AI']=S16(p25,XJ,full=True,**RL['제안|AI'])[3]
for nm in ('AI','표초진','2단계','표','한번'): ENT['H|'+nm]=entH(XJ,KH[nm])
PRE={k:pre2(k) for k in ENT}; [print(k,v) for k,v in PRE.items()]
CIP={'초진전활동':ciw('전H|AI','전제안|고정'),'초진전도달':cir('전H|AI','전제안|고정',okb),'삼십분':cir('30H|AI','30제안|고정',okb),'초진전활동2단계':ciw('전H|AI','전H|2단계')}; print({k:[float(x) for x in v] for k,v in CIP.items()})
# 인명피해가 난 화재
Fx2=F.rename(columns={'접수일시':'t'}).copy(); Fx2['n']=Fx2.groupby(K_).cumcount(); L2_=L.reset_index(drop=True).merge(Fx2[K_+['n','사망','부상']],on=K_+['n'],how='left'); cas=(num(L2_['사망']).fillna(0)+num(L2_['부상']).fillna(0)).values[i5]>0; dead=num(L2_['사망']).fillna(0).values[i5]>0; cz=okb&cas; dz=okb&dead
CAS=dict(건=int(cz.sum()),고정=round(float(100*HT['제안|고정'][cz].mean()),1),AI=round(float(100*HT['H|AI'][cz].mean()),1),CI=cir('H|AI','제안|고정',cz),사망건=int(dz.sum()),사망고정=round(float(100*HT['제안|고정'][dz].mean()),1),사망AI=round(float(100*HT['H|AI'][dz].mean()),1),활동=[round(float(AC[k][cz].sum()/60)) for k in('제안|고정','H|AI')]); print('인명피해 화재',CAS)
# 로봇이 매이는 시간(출동부터 복귀까지)까지 본부마다 같게
kb={}
for h in HQ: r=rowsH(XJ)[h]; tv=sumH(h,r,5,**kF); kb[h]=dict(b=solve(lambda z:sumH(h,r,5,b=z),tv,0.,.8,it=19))
runH('H|매임',XJ,kb); BUSY=dict(활동=R['H|매임']['활동'],주행=R['H|매임']['주행'],CI=ciw('H|매임','제안|고정'),긴=cir('H|매임','제안|고정',lgm),본부=int((sums(AC['H|매임'])>sums(AC['제안|고정'])).sum())); print('매임 같게',BUSY)
# 앱: 본부별 기준
LAMH={m:{k:{} for k in('new','mclp','special','all')} for m in('ai','once','two')}; PX=dict(new=XJ,mclp=xm,special=xs,all=np.array(sorted(j for h in HQ for j in ST[h])))
g6=lambda v:float('%.6g'%v); HQL=list(HQ)
for k,x in PX.items():
    x=np.asarray(x)
    for mn in (5,10,15,20,25,30,35,40):
        f=fit_rule(x,'fix',40.*mn*DAYS4); a=fitH(x,'ai',f); o=fitH(x,'once',f); LAMH['ai'][k][str(mn)]=[g6(a[h]['b']*90) for h in HQL]; LAMH['once'][k][str(mn)]=[g6(o[h]['b']*90) for h in HQL]
        if k=='new': z=fitH(x,'two',f,grid=GRD); LAMH['two'][k][str(mn)]=[[g6(z[h]['lim']) for h in HQL],[z[h]['w'] for h in HQL],[z[h]['a1'] for h in HQL]]
    print(k,round(time.time()-t0),flush=True)
P0q=P0.copy(); qz=lambda P:np.clip(np.round(P*8000),0,8000)/8000; P0q[i5]=qz(P0[i5]); LQq=qz(LQ); CHK={}
def cqH(key,rows,mk):
    RH=rowsH(rows); h_=0; st=np.zeros(7)
    for z,h in enumerate(HQL): a=S16(PK5[h],RH[h],LQm=LQq,**mk(z)); h_+=a[0]; st+=a[1]
    CHK[key]=[int(h_),int(st[2]),int(st[0]),int(st[1]),round(st[6]/60,1),round(st[4]/60,1)]
P0b=P0; P0=P0q
for mn in ('10','20','30','40'):
    cqH(f'new|ai|{mn}|H',XJ,lambda z:dict(b=LAMH['ai']['new'][mn][z]/90)); cqH(f'new|once|{mn}|H',XJ,lambda z:dict(b=LAMH['once']['new'][mn][z]/90,once=True)); q=LAMH['two']['new'][mn]; cqH(f'new|two|{mn}|H',XJ,lambda z:dict(mode=3,own0=1,lim=q[0][z],w=q[1][z],a1=q[2][z]))
cqH('mclp|ai|20|H',xm,lambda z:dict(b=LAMH['ai']['mclp']['20'][z]/90)); cqH('special|ai|20|H',xs,lambda z:dict(b=LAMH['ai']['special']['20'][z]/90)); P0=P0b
for p_ in PK5.values(): p_.pop('PK4',None)
print(CHK); json.dump(dict(lamH=LAMH,chk=CHK),open(V10+'app15.json','w'),ensure_ascii=False)
