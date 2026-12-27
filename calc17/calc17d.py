"""한 해씩 빼고(2021~2024년) 나머지 세 해로 예측 모형, 거점, 승수, 기준을 모두 다시 정해 그 해에 시험한다. 2025년은 네 해로 정한 값이다."""
t0=time.time(); PF={}; YI={}; ysS,TGs_,LQTs_,TB2s_=list(range(2021,2025)),40*20.*DAYS4,LQT,TB2
def keep(y,nm,F_):  PF[y,nm]={k:F_[k].astype(np.float32) if k in('lag','act') else F_[k] for k in('hit','lag','act','go')}
def meta(y,P): 
    i=P['i']; d=(L.t.values[i].astype('datetime64[D]')-np.datetime64(f'{y}-01-01')).astype(int); hi={h:z for z,h in enumerate(HB_)}
    YI[y]=dict(hq=np.array([hi[h] for h in np.array(hqL)[i]]),wk=d//7,ok=P['ok'].astype(bool),cl=CLS[i],out=o_all[i],ctl=ctl[i],cas=CASA[i])
LX=L.reset_index(drop=True).copy(); Fx2=F.rename(columns={'접수일시':'t'}).copy(); Fx2['n']=Fx2.groupby(K_).cumcount(); M2=LX.merge(Fx2[K_+['n','사망','부상']],on=K_+['n'],how='left'); CASA=(num(M2['사망']).fillna(0)+num(M2['부상']).fillna(0)).values>0; assert len(CASA)==len(L)
META17={}
for y in ysS:
    ys4=[k for k in ysS if k!=y]; useP(y); DD=sum(366 if v==2024 else 365 for v in ys4); TG=40*20.*DD
    LQT=np.concatenate([tabQ([q for q in ys4 if q!=yo],yo) if yo in ys4 else tabQ(ys4,yo) if yo==y else np.ones((len(LM[yo][0]),len(HZ))) for yo in range(2021,2026)]).astype(float); TB2=dict(Pa=PP,LQm=LQT)
    bz=bases17(XZ,log=False); xY=bz[0]; P=BY[y]; PKy={h:PKH[y,h] for h in HQ}; meta(y,P); ref=fit_rule(xY,'fix',TG)
    fy=lambda x,o:full21(x,o,PK=PKy,p=P)
    keep(y,'고정',fy(xY,{h:dict(ref) for h in HQ})); k,o,T,F_,r=grid4(xY,ref); keep(y,'식',fy(xY,o)); kt,ot,_,_,rt_x=grid4(xY,ref,kind="tab2"); keep(y,'표',fy(xY,ot))
    o2,_g=fit2K21(xY,ref,k); keep(y,'2단계',fy(xY,o2)); rm=fit_rule(xm,'fix',TG); keep(y,'기존고정',fy(xm,{h:dict(rm) for h in HQ})); om,_=fit21(xm,ex4(k),rm); keep(y,'기존식',fy(xm,om))
    META17[y]=dict(거점=[int(v) for v in xY],승수=list(k),표승수=list(kt),비=r,한도=ref['lim']); print(y,'겹침',len(set(xY)&set(XZ)),k,r,{n:(round(float(v['act'].sum()/60)),round(float(100*v['hit'][YI[y]['ok']].mean()),1),round(float(100*(v['lag'][YI[y]['ok']]<=20).mean()),1),round(float(100*(v['lag'][YI[y]['ok']]<=30).mean()),1)) for (yy,n),v in PF.items() if yy==y},round(time.time()-t0),flush=True); pickle.dump((PF,YI,META17),open(CK+'PF17.pkl','wb'))
ys4=ysS; TG=TGs_; LQT,TB2=LQTs_,TB2s_; useP(); meta(2025,p25)
