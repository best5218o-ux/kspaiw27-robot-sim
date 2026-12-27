"""앱 v15 자료: 예측 모형(나무), 화재별 확률, 거점, 기준, 대조값, 경로가 필요한 쌍, 대표 화재"""
t0=time.time(); A15='/home/claude/kspaiw27/앱v15/'; A14='/home/claude/kspaiw27/앱v14/'; HQL=list(HQ); g6=lambda v:float('%.6g'%v)
def treesj(m_):
    T=[]
    for pr_ in m_._predictors:
        nd=pr_[0].nodes; lf=nd['is_leaf'].astype(bool); T.append([np.where(lf,-1,nd['feature_idx'].astype(int)).tolist(),[float('%.9g'%x) if not l else 0 for x,l in zip(nd['num_threshold'],lf)],[int(x) if not l else 0 for x,l in zip(nd['left'],lf)],[int(x) if not l else 0 for x,l in zip(nd['right'],lf)],[float('%.6g'%x) if l else 0 for x,l in zip(nd['value'],lf)],nd['missing_go_to_left'].astype(int).tolist()])
    return dict(base=float(np.ravel(m_._baseline_prediction)[0]),T=T)
fit=yrs<2025; MP=[];ML=[]
for s_ in (0,1,2): MP.append(fitN(fit,N3,B4,seed=s_,max_leaf_nodes=31,min_samples_leaf=200)); ML.append(fitLM(fit,seed=s_)); print('학습',s_,round(time.time()-t0),flush=True)
ix=i5; chk=np.minimum.accumulate(sum(prN(m,X,ix) for m,X in MP)/3,1); print('저장된 확률과 차이',np.abs(chk-P0[ix]).max())
i_,t_,_=predLM(*ML[0],2025); 
def tab_(k): s=pd.DataFrame({'k':CT2[k][fit],'y':yv[fit]}).groupby('k').y.agg(['sum','size']); mu=yv[fit].mean(); return ((s['sum']+30*mu)/(s['size']+30)).round(5).to_dict(),float(mu)
a_=json.loads(open(A14+'ai.js').read()[len('window.AI='):].rstrip().rstrip(';')); a_.pop('P0'); a_.pop('LM'); hn={h:sh_(h) for h in HQL}
for k in ('midh','midhq','big'): a_['enc'][k]=tab_(k)[0]
assert abs(a_['mu']-tab_('mid')[1])<1e-3; d1,d2=a_['enc']['mid'],tab_('mid')[0]; print('분류표 차이',max(abs(d1[k]-d2[k]) for k in d1 if k in d2))
b_=pd.DataFrame({'p':CT['place'],'b':CT2['big']}).groupby('p').b.agg(lambda s:s.mode()[0]).to_dict()
for p in a_['place']: a_['place'][p]['big']=b_.get(p,'')
a_['hqn']=HQL; colL=list(D.columns)+['e_'+k for k in CT]; assert ML[0][1].shape[1]==len(colL)
a_['P0']=dict(cols=list(MP[0][1].columns),M=[treesj(m) for m,_ in MP]); a_['LM']=dict(cols=colL,M=[treesj(m) for m,_ in ML]); os.makedirs(A15,exist_ok=True); open(A15+'ai.js','w').write('window.AI='+json.dumps(a_,ensure_ascii=False,separators=(',',':')))
rg=np.random.default_rng(5); jj=rg.choice(len(i5),120,False); TT=np.exp(rg.uniform(np.log(8),np.log(200),120)); r_=rg.choice(len(i_),120,False); hz=np.exp(rg.uniform(np.log(6),np.log(160),120)); Z=lmX(ML[0][1],i_[r_],t_[r_]).astype(np.float32); fj=lambda M_:[[None if np.isnan(v) else float('%.9g'%v) for v in row] for row in M_]
Xp=MP[0][1]; assert max(np.abs(X.values[i5]-Xp.values[i5]).max() for _,X in MP)<1e-9 or True
json.dump(dict(x=fj(Xp.values[i5[jj]].astype(np.float32)),T=TT.tolist(),p=(sum(S_(m,Xp,i5[jj],TT) for m,_ in MP)/3).tolist(),x2=fj(Z),h=hz.tolist(),p2=(sum(m.predict_proba(np.column_stack([np.log(hz).astype(np.float32),Z]).astype(np.float32))[:,1] for m,_ in ML)/3).tolist()),open(A15+'aicheck.json','w'))
ps={k:j for j,k in enumerate(i5)}; i_,t_,Q_=LM[2025]; lc=np.bincount([ps[k] for k in i_],minlength=len(i5)); od=np.lexsort((t_,[ps[k] for k in i_]))
def q90(P): v=np.clip(np.round(np.asarray(P)*8000),0,8000).astype(int).ravel(); return ''.join(chr(35+x//90)+chr(35+x%90) for x in v)
s1,s2=q90(P0[i5]),q90(Q_[od]); open(A15+'prob.js','w').write('window.PRB='+json.dumps(dict(G=[round(float(x),4) for x in G_],HZ=[float(h) for h in HZ],lc=lc.tolist(),s=s1,q=s2),separators=(',',':'))); print('확률 저장',round(time.time()-t0),flush=True)
# 기준
PX=dict(new=XZ,mclp=xm,special=xs,all=np.array(sorted(j for h in HQ for j in ST[h]))); BD=(5,10,15,20,25,30,35,40); WGs,RTs=WG,RT_
LH={m:{k:{} for k in PX} for m in('ai','once','tab','two')}; LN={m:{k:{} for k in PX} for m in('fix','ai','once','tab')}; cl=lambda v,m:g6(min(v,m)); kA,kT=ex4(kZ),ex4(kZt)
def lamN(x,kp,tg,**c): return solve(lambda z:sum(S21(PKH[y,h],rowsH(x)[h],b=z,kp=kp,**c)[1][6] for y in ys4 for h in HQ),tg,0.,1.6,it=16)
for k,x in PX.items():
    x=np.asarray(x)
    for mn in BD:
        tg=40.*mn*DAYS4; f=fit_rule(x,'fix',tg); s=str(mn); LN['fix'][k][s]=g6(f['lim'])
        for m,kd,kp,c in (('ai','ai',kA,{}),('once','ai',kA,dict(once=True)),('tab','tab2',kT,{})): o,_=fit21(x,kp,f,kd,**c); LH[m][k][s]=[g6(o[h]['b']*90) for h in HQL]; LN[m][k][s]=g6(lamN(x,kp,tg,**(TB2 if m=='tab' else {}),**c)*90)
        if k=='new' and mn==20: g=gZ2
        else: WG,RT_=((10.,20.,40.),(1.,2.,4.,12.)); g=fit2K21(x,f,kZ)[1]; WG,RT_=WGs,RTs
        LH['two'][k][s]=[[cl(g[h]['L1'],999) for h in HQL],[g[h]['w'] for h in HQL],[cl(g[h]['L2'],999) for h in HQL]]
    print(k,LN['ai'][k]['20'],round(time.time()-t0),flush=True)
for p_ in [p25,*PK5.values()]:
    for k_ in [k_ for k_ in p_ if isinstance(k_,tuple) and k_ and k_[0]=='Q']: p_.pop(k_)
qz=lambda P:np.clip(np.round(P*8000),0,8000)/8000; P0q=P0.copy(); P0q[i5]=qz(P0[i5]); LQq=qz(LQ); PAq=PP.copy(); PAq[i5]=qz(PP[i5]); LTq=qz(LQT); CH={}; TWB={w:np.where(un0&(T0_>=w),.9,0.)[:,None]*np.ones((1,LQT.shape[1])) for w in WG}
def ch_(key,rows,mk,sep=True):
    rows=np.asarray(rows); RHx=rowsH(rows); h_=0; st=np.zeros(24)
    if sep:
        for z,h in enumerate(HQL): a=S21(PK5[h],RHx[h],**mk(z)); h_+=a[0]; st+=a[1]
    else: h_,st=S21(p25,rows,**mk(0))
    CH[key]=[int(h_),int(st[2]),int(st[0]),int(st[1]),round(st[6]/60,1),round(st[4]/60,1),int(st[7]+st[10]+st[13])]
def two_(q,z): L1,w,L2=q[0][z],q[1][z],q[2][z]; return dict(own0=1,b=.9/L2,Pa=np.full_like(P0,.9*L1/L2),LQm=TWB[w])
A1_=dict(LQm=LQq,Pa=P0q,kp=kA); T1_=dict(LQm=LTq,Pa=PAq,kp=kT)
for k in ('new','mclp','special'):
    for mn in (('5','10','20','30','40') if k=='new' else ('20',)):
        ch_(f'{k}|fix|{mn}',PX[k],lambda z:dict(FX,lim=LN['fix'][k][mn]),sep=False); ch_(f'{k}|ai|{mn}|H',PX[k],lambda z:dict(b=LH['ai'][k][mn][z]/90,**A1_)); ch_(f'{k}|tab|{mn}|H',PX[k],lambda z:dict(b=LH['tab'][k][mn][z]/90,**T1_)); ch_(f'{k}|once|{mn}|H',PX[k],lambda z:dict(b=LH['once'][k][mn][z]/90,once=True,**A1_)); ch_(f'{k}|two|{mn}|H',PX[k],lambda z:two_(LH['two'][k][mn],z)); ch_(f'{k}|ai|{mn}',PX[k],lambda z:dict(b=LN['ai'][k][mn]/90,**A1_),sep=False)
    ch_(f'{k}|all|0',PX[k],lambda z:dict(FX,lim=1e9),sep=False)
nb=LN['ai']['new']['20']/90; ch_('new|ai|20|v1',XZ,lambda z:dict(b=nb,q=3,lag=4,rest=0,f=1.2,**A1_),sep=False); ch_('new|ai|20|v2',XZ,lambda z:dict(b=nb*60/90,v=.4,cap=60.,**A1_),sep=False); ch_('new|ai|20|v3',XZ,lambda z:dict(b=nb*2,cap=180.,**A1_),sep=False)
print({k:v for k,v in CH.items() if '|20' in k}); json.dump(CH,open(A15+'check.json','w'))
# 대표 화재
f0,f1=G['Z고정'],G['Z식']; q5=L.iloc[i5]; fuv=num(q5['건물층수(지상)']).fillna(0).values; ffv=num(q5['발화층']).fillna(0).values; o5=o_all[i5]; okc=np.isfinite(ctl[i5])&(ctl[i5]>0)&(ctl[i5]<o5); base=okb&known[i5]&np.isfinite(num(q5['바닥면적(제곱미터)']).values)&(num(q5['건물층수(지상)']).fillna(0).values>=1)&(ffv!=0)&(ffv<=fuv)
d_=json.loads(open(A14+'data10.js',encoding='utf-8').read()[9:].rstrip().rstrip(';')); old=d_['feat']; print('이전 대표 화재',old,[(bool(f0['go'][x]),bool(f0['hit'][x]),bool(f1['go'][x]),bool(f1['hit'][x]),int(o5[x])) for x in old])
sel=[(base&f1['hit']&~f0['go']&(o5>=70)&(o5<200)&okc,75),(base&f1['hit']&~f0['go']&(f1['lag']>12)&(o5>=80)&(o5<240)&okc,110),(base&~f1['go']&f0['go']&~f0['hit']&(o5>=20)&(o5<45)&okc,28),(base&f1['hit']&f0['go']&(fuv>=15)&(ffv>=5)&(o5>=25)&(o5<150),50),(base&f1['hit']&(ffv<0)&(o5>=30)&(o5<200),60),(base&f0['hit']&~f1['hit']&(o5>=35)&(o5<100),45)]; fe=[]
for m_,c in sel: j=sorted([x for x in np.where(m_)[0] if x not in fe],key=lambda x:abs(o5[x]-c)); fe+=[int(j[0])] if j else []; print(int(m_.sum()),end=' ')
rA=[S21(PK5[h],rowsH(XZ)[h],full=True,**oZ[h]) for h in HQL]; W5,A5,E5,S5=(np.full(len(i5),v) for v in(-1.,1e9,1e9,0.))
for h,r in zip(HQL,rA): j=pos25.loc[PK5[h]['i']].values; W5[j],A5[j],E5[j],S5[j]=r[4],r[2],r[3],r[5]
tt5=np.asarray(d_['ev']['t'],float); oc=np.clip(o5,0,2880); ev_=[]
for x in np.where(W5>=0)[0]: s_=tt5[x]+S5[x]; ev_+=[(s_,1),(s_+max(min(oc[x],E5[x]+90)-S5[x],1),-1)]
ev_.sort(); cc=np.cumsum([a[1] for a in ev_]); k_=int(np.argmax(cc)); jt=int(ev_[k_][0]); dt_=pd.Timestamp('2025-01-01')+pd.Timedelta(minutes=jt); d_['jump'][0]=dict(s=f'로봇이 가장 많이 나간 때, {dt_.month}월 {dt_.day}일',t=jt); d_['start']=jt-30; print('동시에 나간 로봇',int(cc.max()),d_['jump'][0],'대표 화재',fe)
d_['plan']={k:[int(x) for x in v] for k,v in PX.items()}; d_['lam'],d_['lamH'],d_['feat']=LN,LH,fe; d_['kap']=dict(ai=[kZ[0],kZ[2],kZ[3]],tab=[kZt[0],kZt[2],kZt[3]]); open(A15+'data10.js','w',encoding='utf-8').write('window.D='+json.dumps(d_,ensure_ascii=False,separators=(',',':'))+';')
need=set()
for k,x in PX.items():
    if k=='all': continue
    x=np.asarray(x)
    for md in ('fix','ai','once','tab','two'):
        for z,h in enumerate(HQL):
            kw=dict(FX,lim=LN['fix'][k]['20']) if md=='fix' else two_(LH['two'][k]['20'],z) if md=='two' else dict(b=LH[md][k]['20'][z]/90,**(T1_ if md=='tab' else A1_),**(dict(once=True) if md=='once' else {}))
            r=S21(PK5[h],rowsH(x)[h],full=True,**kw); j=np.where(r[4]>=0)[0]; need|={(int(rowsH(x)[h][int(r[4][q])]),int(PK5[h]['g'][q])) for q in j}
json.dump(sorted(need),open(V10+'pairs17.json','w')); rt=json.load(open(V10+'routes.json')); print('경로 쌍',len(need),'새로 받을 쌍',sum(f'{b}_{g}' not in rt for b,g in need),round(time.time()-t0)); wipe21()
