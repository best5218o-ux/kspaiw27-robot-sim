"""논문의 AI 출동 판단을 계산한 코드. 실행한 순서대로 칸을 모은 기록이다.
원자료(화재 기록, 구조활동 기록, 주행시간)를 읽는 앞부분은 ../calc10/ 에 있다. 결과만 다시 확인하려면 verify13.py 를 쓴다."""


# %% 신고 시점 정보만으로 「그 시각에 아직 타고 있을 확률」 학습(2021~24)과 2025 시험
CK=os.environ['CS_WORKDIR']+'/.cache/'
ex=['온도','습도','풍속','풍향','건물구조식','건물구조즙','건물상태','특정소방대상물','방화관리대상여부','다중이용업여부','화재보험의무가입대상','요일']
Fx=F.rename(columns={'접수일시':'t'}).copy(); Fx['n']=Fx.groupby(K_).cumcount()
LL=L.reset_index(drop=True).merge(Fx[K_+['n']+ex],on=K_+['n'],how='left'); assert len(LL)==len(L); print('연결',LL['온도'].notna().mean())
okL=L.ok.astype(bool).values; print('평가 여부', okL.mean(), L.groupby('ok').agg(out=('out','median'),self_=('self','mean'),n=('t','size')))
end=np.where(okL,L.out.values.astype(float),0.0)   # 로봇이 들어갈 일이 없는 화재(자체 진화 등)는 0
yrs=L.yr.values; tr=yrs<2025; te=yrs==2025
D=pd.DataFrame(index=LL.index)
for a,b in (('fu','건물층수(지상)'),('fd','건물층수(지하)'),('ar','바닥면적(제곱미터)'),('ta','연면적(제곱미터)'),('temp','온도'),('hum','습도')): D[a]=num(LL[b]).values
D['ar']=np.log1p(D.ar.clip(0,1e6)); D['ta']=np.log1p(D.ta.clip(0,1e7)); D['fu']=D.fu.clip(0,60); D['fd']=D.fd.clip(-10,10).abs()
wind={v:i for i,v in enumerate(sorted(nz(LL['풍속']).unique()))}; print('풍속 값',nz(LL['풍속']).value_counts().to_dict()); print(nz(LL['건물상태']).value_counts().to_dict(), nz(LL['방화관리대상여부']).value_counts().to_dict(), nz(LL['다중이용업여부']).value_counts().to_dict())
D['hour']=L.t.dt.hour.values+L.t.dt.minute.values/60; D['mon']=L.t.dt.month.values; D['dow']=L.t.dt.dayofweek.values
D['dist']=num(LL['소방서거리']).clip(0,60).values
for a,b in (('mg','방화관리대상여부'),('mu_','다중이용업여부'),('ins','화재보험의무가입대상')): D[a]=(nz(LL[b]).str[:1].isin(list('예Y1대해유O'))).astype(float).values; print(b,D[a].mean())
cats=dict(place='장소소분류',mid='장소중분류',st1='건물구조식',st2='건물구조조',st3='건물구조즙',state='건물상태',spec='특정소방대상물',wind='풍속')
CT={k:nz(LL[v]).values for k,v in cats.items()}; CT['hq']=L.hq.astype(str).values; CT['gk']=(nz(L.sd)+nz(L.gk)).values; CT['cen']=L.c.astype(str).values
print({k:len(set(v)) for k,v in CT.items()})


# %% AI 판단과 함께 거점 선택, 배치별 비교, 대수별 곡선(고정 20분·AI)
t0=time.time(); TA=TAU[(20,'AI')]; TMA=inv(G_,PA,TA)
def search11(mask,nmax,kwf,seeds=(),obj=0):
    hqv=L.hq.values
    def one(h):
        J=ST[h]; p=pk(mask&(hqv==h)); k=kwf(p); R={}; prev=[]; memo={}
        def v(s):
            s=tuple(sorted(s))
            if s not in memo: memo[s]=S11(p,s,**k)[0]
            return memo[s]
        for n in range(1,min(nmax,len(J))+1):
            c=[max(([*prev,j] for j in J if j not in prev),key=v)]+[list(z) for z in ([j for j in s if j in set(J)] for s in seeds) if len(z)==n and len(set(z))==n]; best=None
            for s in c:
                s=list(s); z=v(s); go=n<len(J)
                while go:
                    go=False; b=max(((v(s[:i]+s[i+1:]+[j]),i,j) for i in range(n) for j in J if j not in s),key=lambda q:q[0])
                    if b[0]>z: z=b[0]; s=s[:b[1]]+s[b[1]+1:]+[b[2]]; go=True
                if best is None or z>best[0]: best=(z,s)
            prev=best[1]; R[n]=(np.array(sorted(best[1])),best[0])
        return h,R
    with ThreadPoolExecutor(2) as ex: return dict(ex.map(one,HQ))
RAI=search11(trn,8,lambda p:dict(tm=TMA[p['i']]),seeds=(plans['new'],plans['mclp'])); xAI,alAI=alloc10(RAI,40); print('AI 거점',round(time.time()-t0),alAI,'제안과 겹침',len(set(xAI)&set(plans['new'])))
R20=search11(trn,8,lambda p:dict(lim=20.),seeds=(plans['new'],plans['mclp'])); x20,al20=alloc10(R20,40); print('20분 거점',round(time.time()-t0),'겹침',len(set(x20)&set(plans['new'])))
rr=[]
for nm,x in (('특수',plans['special']),('기존',plans['mclp']),('제안(v54)',plans['new']),('20분용',x20),('AI용',xAI)):
    for lab,k in (('고정20',dict(lim=20.)),('AI',dict(tm=TMA[p25['i']])),('전역',{})): rr.append(dict(배치=nm,방법=lab,**met(p25,x,**k)[0]))
print(pd.DataFrame(rr).to_string())


# %% 본부마다 주행시간을 늘리지 않게 맞춘 갱신 판단: 거점 선정과 2025년 시험
t0=time.time(); PKH={(y,h):pk((yrs==y)&(hqL==h)) for y in range(2021,2025) for h in HQ}
def lamH(rows,ref,refk=None,ys=range(2021,2025),hi=.4,which=6,var='b',lo0=0.,tg=None,**kw):
    """본부마다 앞 해들의 주행시간이 ref(고정 범위)와 같아지는 λ. var='lim'이면 편도 한도를 맞춘다"""
    o={}; rows=np.asarray(rows); ref=np.asarray(ref); refk=refk or dict(mode=0,once=True)
    for h in HQ:
        r=rows[np.isin(rows,np.r_[ST[h],SPx[h]])]; rf=ref[np.isin(ref,np.r_[ST[h],SPx[h]])]; tv=sum(S13(PKH[y,h],rf,**refk)[1][which] for y in ys)
        fn=lambda c:sum(S13(PKH[y,h],r,**{var:c},**kw)[1][which] for y in ys)
        o[h]=solve(fn,tv,lo0,hi if var=='b' else 200.,dec=var=='b',it=18)
    return o
VH=lambda o,idx: np.array([o[h] for h in hqL[idx]])
def hits4H(rows,o,ys=range(2021,2025),**k): return sum(S13(PKH[y,h],np.asarray(rows)[np.isin(rows,ST[h])],b=o[h],**k)[0] for y in ys for h in HQ)
def search13H(o,nm_,ys=range(2021,2025),seeds=(),**kw):
    X={}
    def one(h):
        J=ST[h]; p=pk(np.isin(yrs,list(ys))&(hqL==h)); prev=[]; memo={}; n1=nm_[h]
        def v(s):
            s=tuple(sorted(s))
            if s not in memo: memo[s]=S13(p,s,b=o[h],**kw)[0]
            return memo[s]
        for n in range(1,n1+1):
            c=[max(([*prev,j] for j in J if j not in prev),key=v)]+[list(z) for z in ([j for j in s if j in set(J)] for s in seeds) if len(z)==n and len(set(z))==n]; best=None
            for s in c:
                s=list(s); z=v(s); go=n<len(J)
                while go:
                    go=False; b=max(((v(s[:i]+s[i+1:]+[j]),i,j) for i in range(n) for j in J if j not in s),key=lambda q:q[0])
                    if b[0]>z: z=b[0]; s=s[:b[1]]+s[b[1]+1:]+[b[2]]; go=True
                if best is None or z>best[0]: best=(z,s)
            prev=best[1]
        return h,prev
    with ThreadPoolExecutor(2) as ex: r=dict(ex.map(one,HQ))
    return np.sort(np.concatenate([r[h] for h in HQ]))
def jointH(ref,nm_,ys=range(2021,2025),it=3,**kw):
    x=np.array(ref); best=None
    for k in range(it+1):
        o=lamH(x,ref,ys=ys,**kw); hs=hits4H(x,o,ys,**kw)
        if best is None or hs>best[0]: best=(hs,x.copy(),o)
        if k<it: x=search13H(o,nm_,ys,seeds=(ref,x),**kw)
    return best
hsH,xH,lH=jointH(x2,al2); print('도달',hsH,'겹침',len(set(xH)&set(x2)),round(time.time()-t0),flush=True); print({h[:4]:round(v,4) for h,v in lH.items()})
T8={}; T8['고정20']=f5('F',x2,mode=0,once=True); T8['갱신 H']=f5('H',xH,b=VH(lH,i5)); T8['갱신 H(고정거점)']=f5('H2',x2,b=VH(lamH(x2,x2),i5)); T8['한 번 H']=f5('HO',xH,b=VH(lamH(xH,x2,once=True),i5),once=True); T8['용도별 비율 H']=f5('HR',xH,b=VH(lamH(xH,x2,Pa=PP,Pb=PP),i5),Pa=PP,Pb=PP)
for kb_ in (.5,.7,1.5): T8[f'갱신 H x{kb_}']=f5(f'H{kb_}',xH,b=VH(lamH(xH,x2,kb=kb_),i5),kb=kb_)
print(pd.DataFrame(T8).T.to_string())
for a,b in (('H','F'),('H','HO'),('H','HR'),('H2','F'),('H0.5','F')): print(a,b,'전체',ci(a,b,okb5),'60+',ci(a,b,lg5),'미만',ci(a,b,sh5))
print(byhq('H','F').T.to_string(),round(time.time()-t0))


# %% 현장 보고(초진 여부)를 넣어 갱신하는 예측 모형 만들기
t0=time.time(); ctl=L.ctl.values.astype(float); crw_=np.maximum(L.crew.values.astype(float),dpA); o_all=L.out.values.astype(float); print('초진 기록',np.isfinite(ctl)[okA].mean(),(ctl<=0).mean(),np.nanpercentile(ctl[okA],[5,25,50,75,95]),'완진-초진',np.nanpercentile((o_all-ctl)[okA],[5,25,50,75,95]))
HZ=np.array([6,9,13,18,25,35,50,75,110,160.])
def lmrows(idx,step=5,tmaxd=180):
    I=[];TT_=[]; k=1
    while True:
        s=crw_[idx]+step*k; m_=okA[idx]&(s<np.minimum(o_all[idx],2880))&(s<=tmaxd)
        if not m_.any(): break
        I.append(idx[m_]); TT_.append(s[m_]); k+=1
    return np.concatenate(I),np.concatenate(TT_)
def lmX(Xs,i,t_): 
    c=np.where((ctl[i]<=t_)&(ctl[i]>0),t_-ctl[i],np.nan); return np.column_stack([np.log(t_),t_-crw_[i],crw_[i],c,(~np.isnan(c)).astype(float),Xs[i]])
def fitLM(fit,seed=0,cap=900000):
    Xs=pd.concat([D,tenc(fit,~fit,seed=seed)],axis=1).values; rg=np.random.default_rng(seed); i,t_=lmrows(np.where(fit)[0]); w=1/pd.Series(i).map(pd.Series(i).value_counts()).values**.5
    rp=3; ii=np.repeat(i,rp); tt_=np.repeat(t_,rp); ww=np.repeat(w,rp); hz=np.exp(rg.uniform(np.log(5),np.log(170),len(ii)))
    if len(ii)>cap: s=rg.choice(len(ii),cap,replace=False); ii,tt_,ww,hz=ii[s],tt_[s],ww[s],hz[s]
    Z=np.column_stack([np.log(hz),lmX(Xs,ii,tt_)]).astype(np.float32); y=(o_all[ii]>tt_+hz).astype(int); mc=np.zeros(Z.shape[1]); mc[0]=-1
    m=HGB(max_iter=300,learning_rate=.06,max_leaf_nodes=24,min_samples_leaf=300,l2_regularization=5,monotonic_cst=mc,random_state=seed).fit(Z,y,sample_weight=ww); return m,Xs
LM={}; 
for y_ in range(2021,2026):
    m_,Xs=fitLM((yrs<2025)&(yrs!=y_)); i,t_=lmrows(np.where(yrs==y_)[0]); B_=lmX(Xs,i,t_).astype(np.float32); Q=np.column_stack([m_.predict_proba(np.column_stack([np.full(len(i),np.log(h),np.float32),B_]))[:,1] for h in HZ]); LM[y_]=(i,t_,np.minimum.accumulate(Q,1).astype(np.float32))
    if y_ in (2024,2025):
        s1=np.array([1.]); r=[]
        for k,h in enumerate(HZ):
            y=(o_all[i]>t_+h); a=np.clip(np.log(np.maximum(t_,7)),None,None); 
            c0=np.array([np.interp(np.log(np.minimum(t_+h,240)),np.log(G_),np.zeros(24))]) if False else None
            r.append((int(h),round(roc_auc_score(y,Q[:,k]),3),round(Q[:,k].mean(),3),round(y.mean(),3)))
        print(y_,r)
    print(y_,len(i),round(time.time()-t0),flush=True)
import pickle; pickle.dump(LM,open(CK+'LM.pkl','wb')); mL,XLs=m_,Xs
# 같은 줄에서 기존 조건부 확률과 비교
i,t_,Q=LM[2025]; F_=fine(PA[i]); lf=np.log(Gf); gi=lambda T: np.clip(np.searchsorted(lf,np.log(np.clip(T,7,239))),0,159); S0=F_[np.arange(len(i)),gi(t_)]
for k,h in enumerate(HZ): y=(o_all[i]>t_+h); c=F_[np.arange(len(i)),gi(t_+h)]/np.maximum(S0,1e-6); print(int(h),'이전 조건부 AUC',round(roc_auc_score(y,c),3),'현장 보고 AUC',round(roc_auc_score(y,Q[:,k]),3))


# %% 현장 보고로 갱신하는 출동 판단을 같은 주행시간에서 비교(2021~2024년)
t0=time.time()
s=open(V10+'sim13.c').read()
s=s.replace('const double*P0,const double*P,','const double*P0,const double*P,const double*QE,const double*HZ,int NH,').replace('if(ek[j]>0){double c=S(P+(long)i*K,K,s); p=c>1e-9?p/c:1;}','if(ek[j]>0){ if(NH){const double*Q=QE+(long)j*NH; double x=log(bd+q); if(x<=HZ[0])p=Q[0]; else if(x>=HZ[NH-1])p=Q[NH-1]; else {int z=1; while(HZ[z]<x)z++; double u=(x-HZ[z-1])/(HZ[z]-HZ[z-1]); p=Q[z-1]*(1-u)+Q[z]*u;}} else {double c=S(P+(long)i*K,K,s); p=c>1e-9?p/c:1;} }')
s=s.replace('double ka,double kb,int m','double a1,double kb,int m').replace('p>=ka*A[i]+kb*B[i]*bd','p>=a1+kb*B[i]*bd'); assert 'NH' in s and 'a1+kb' in s
open(V10+'sim14.c','w').write(s); print(subprocess.run(['gcc','-O3','-march=native','-shared','-fPIC','-o',V10+'sim14.so',V10+'sim14.c','-lm'],capture_output=True,text=True).stderr); SM5=ctypes.CDLL(V10+'sim14.so').sim
LG=np.full((len(L),40),-1,np.int32); LQ=[]; off=0
for y_ in range(2021,2026):
    i,t_,Q=LM[y_]; k=np.round((t_-crw_[i])/5).astype(int); LG[i,k]=off+np.arange(len(i)); LQ.append(Q); off+=len(i)
LQ=np.concatenate(LQ).astype(float); LHZ=db(np.log(HZ))
def S14(p,rows,mode=1,a=0.,b=0.,a1=0.,kb=1.,lim=20.,w=45.,own0=1,Pa=None,lmq=True,q=5,lag=0,rest=120,ind=None,tmaxd=180,f=1.,once=False,full=False,Xm=None,LQm=None):
    rows=np.asarray(rows); n=p['n']; 
    if 'gx' not in p: p['gx']=_gx(p)
    key=('ev14',tmaxd,lag,once)
    if key not in p:
        e_=events(p,5,-1 if once else tmaxd,lag); r=np.where(e_[1]>0,LG[p['i'][e_[0]],np.minimum(e_[1],39)],0); assert (r>=0).all(); p[key]=(*e_,r)
    ei,ek,et,rw=p[key]; kq=('Q',key,id(LQm))
    if kq not in p: p[kq]=db((LQ if LQm is None else LQm)[rw])
    X0=X_ if Xm is None else Xm; X=db(_ext(np.where(X0[rows]>=9e5,9e5,X0[rows]*f),rows)); st=np.zeros(7); A_,E_,Wt=np.zeros(n),np.zeros(n),np.zeros(n); W=np.zeros(n,np.int32); ov=p['ov'] if f==1 else db(np.where(p['ov']>=0,p['ov']*f,-1)); cd=ctypes.c_double
    kp=id(P0 if Pa is None else Pa)
    if p.get('PK4')!=kp: p['PK4']=kp; p['P04']=db((P0 if Pa is None else Pa)[p['i']]); p['P14']=db(PA[p['i']])
    aa=db(np.broadcast_to(a,n)); bb=db(np.broadcast_to(b,n)); I=db(np.zeros(n) if ind is None else np.broadcast_to(ind,n)); GG=db(G_)
    h=SM5(len(ei),ptr(ei),ptr(ek),ptr(et),n,ptr(p['t']),ptr(p['gx']),ptr(p['mu']),ptr(ov),ptr(p['own']),ptr(p['dp']),ptr(p['cr']),ptr(p['e']),ptr(p['ok']),ptr(I),ptr(p['P04']),ptr(p['P14']),ptr(p[kq]),ptr(LHZ),len(HZ) if lmq else 0,24,ptr(GG),mode,own0,cd(lim),cd(w),ptr(aa),ptr(bb),cd(a1),cd(kb),len(rows),ptr(i4(rows)),X.shape[1],ptr(X),cd(q),cd(lag),cd(rest),ptr(A_),ptr(E_),ptr(W),ptr(Wt),ptr(st))
    return (h,st,A_,E_,W,Wt) if full else (h,st)
def m14(p,rows,**k):
    h,s,A,E,W,Wt=S14(p,rows,full=True,**k); o_=p['ok'].astype(bool); out_=L.out.values[p['i']]; oc=np.clip(EE[p['i']],0,2880); hit=o_&(E<oc); g=lambda m:round(100*hit[m].mean(),1); ct=ctl[p['i']]
    return dict(출동=int(s[0]),재판단=int(s[1]),주행=round(s[6]/60),전체=g(o_),긴=g(o_&(out_>=60)),짧은=g(o_&(out_<60)),조기=round(100*s[2]/o_.sum(),1),현장=round(s[3]/60),활동90=round(float(np.minimum(oc-E,90)[hit].sum()/60)),초진전=round(100*float((E[o_]<ct[o_]).mean()),1),늦음=round(float(np.median((E-p['cr'])[hit])),1)),hit
def M14(rows,**k): return pd.DataFrame([m14(BY[y],rows,**k)[0] for y in BY]).mean().round(1).to_dict()
Hr4=lambda rows,**k: sum(S14(BY[y],rows,**k)[1][6] for y in BY)/60/4
print('이전과 같은가',S14(BY[2023],x2,b=.02,lmq=False)[0],S13(BY[2023],x2,b=.02)[0])
T10={'고정20':M14(x2,mode=0,once=True)}; TG=Hr4(x2,mode=0,once=True)
for lab,kw in (('한 번',dict(once=True)),('갱신(조건부)',dict(lmq=False)),('갱신(현장보고) x.5',dict(kb=.5)),('x.7',dict(kb=.7)),('x1',dict(kb=1.)),('x1.4',dict(kb=1.4)),('x2',dict(kb=2.))): b_=solve(lambda c:Hr4(x2,b=c,**kw),TG,0,.3); T10[f'{lab} {b_:.4f}']=M14(x2,b=b_,**kw)
for a0,a1 in ((.1,0.),(.2,0.),(.1,.1),(.2,.2),(0.,.1)): b_=solve(lambda c:Hr4(x2,b=c,a=a0,a1=a1),TG,0,.3); T10[f'a0 {a0} a1 {a1} {b_:.4f}']=M14(x2,b=b_,a=a0,a1=a1)
print(pd.DataFrame(T10).T.to_string(),round(time.time()-t0))


# %% 현장 보고 모형을 가중치 없이 다시 학습하고, 본부별 λ·거점을 정해 2025년 시험
t0=time.time()
def fitLM(fit,seed=0,cap=900000):
    Xs=pd.concat([D,tenc(fit,~fit,seed=seed)],axis=1).values; rg=np.random.default_rng(seed); i,t_=lmrows(np.where(fit)[0]); rp=3; ii=np.repeat(i,rp); tt_=np.repeat(t_,rp); hz=np.exp(rg.uniform(np.log(5),np.log(170),len(ii)))
    if len(ii)>cap: s=rg.choice(len(ii),cap,replace=False); ii,tt_,hz=ii[s],tt_[s],hz[s]
    Z=np.column_stack([np.log(hz),lmX(Xs,ii,tt_)]).astype(np.float32); y=(o_all[ii]>tt_+hz).astype(int); mc=np.zeros(Z.shape[1]); mc[0]=-1
    return HGB(max_iter=300,learning_rate=.06,max_leaf_nodes=15,min_samples_leaf=500,l2_regularization=5,monotonic_cst=mc,random_state=seed).fit(Z,y),Xs
def predLM(m_,Xs,y_):
    i,t_=lmrows(np.where(yrs==y_)[0]); B_=lmX(Xs,i,t_).astype(np.float32); return i,t_,np.minimum.accumulate(np.column_stack([m_.predict_proba(np.column_stack([np.full(len(i),np.log(h),np.float32),B_]))[:,1] for h in HZ]),1)
LM={}
for y_ in range(2021,2026):
    mL,XLs=fitLM((yrs<2025)&(yrs!=y_)); LM[y_]=predLM(mL,XLs,y_)
i,t_,Q=LM[2025]; print('2025 현장 보고 모형',[(int(h),round(roc_auc_score(o_all[i]>t_+h,Q[:,k]),3),round(float(Q[:,k].mean()),3),round(float((o_all[i]>t_+h).mean()),3)) for k,h in enumerate(HZ)],round(time.time()-t0),flush=True)
pickle.dump(LM,open(CK+'LM.pkl','wb'))
def setLQ(LMd):
    global LQ,LG; LG=np.full((len(L),40),-1,np.int32); q_=[]; off=0
    for y_ in sorted(LMd):
        i,t_,Q=LMd[y_]; LG[i,np.round((t_-crw_[i])/5).astype(int)]=off+np.arange(len(i)); q_.append(Q); off+=len(i)
    LQ=np.concatenate(q_).astype(float)
def clr():
    for p in [p25,*BY.values(),*PKH.values()]:
        for k in [k for k in p if isinstance(k,tuple)]: del p[k]
        p.pop('PK4',None)
setLQ(LM); clr()
def lam14(rows,ref,ys=range(2021,2025),lim=20.,which=6,PKx=None,**kw):
    o={}; rows=np.asarray(rows); ref=np.asarray(ref); PKx=PKx or PKH
    for h in HQ:
        r=rows[np.isin(rows,np.r_[ST[h],SPx[h]])]; rf=ref[np.isin(ref,np.r_[ST[h],SPx[h]])]; ik={k:v for k,v in kw.items() if k in('q','lag','rest','ind','f')}
        tv=sum(S14(PKx[y,h],rf,mode=0,once=True,lim=lim,**ik)[1][which] for y in ys); o[h]=solve(lambda c:sum(S14(PKx[y,h],r,b=c,**kw)[1][which] for y in ys),tv,0.,.4,it=17)
    return o
def hits14(rows,o,ys=range(2021,2025),**k): return sum(S14(PKH[y,h],np.asarray(rows)[np.isin(rows,ST[h])],b=o[h],**k)[0] for y in ys for h in HQ)
def search14(o,nm_,ys=range(2021,2025),seeds=(),**kw):
    def one(h):
        J=ST[h]; ps=[PKH[y,h] for y in ys]; prev=[]; memo={}
        def v(s):
            s=tuple(sorted(s))
            if s not in memo: memo[s]=sum(S14(p,s,b=o[h],**kw)[0] for p in ps)
            return memo[s]
        for n in range(1,nm_[h]+1):
            c=[max(([*prev,j] for j in J if j not in prev),key=v)]+[list(z) for z in ([j for j in s if j in set(J)] for s in seeds) if len(z)==n and len(set(z))==n]; best=None
            for s in c:
                s=list(s); z=v(s); go=n<len(J)
                while go:
                    go=False; b=max(((v(s[:i]+s[i+1:]+[j]),i,j) for i in range(n) for j in J if j not in s),key=lambda q:q[0])
                    if b[0]>z: z=b[0]; s=s[:b[1]]+s[b[1]+1:]+[b[2]]; go=True
                if best is None or z>best[0]: best=(z,s)
            prev=best[1]
        return h,prev
    with ThreadPoolExecutor(2) as ex: r=dict(ex.map(one,HQ))
    return np.sort(np.concatenate([r[h] for h in HQ]))
def joint14(ref,nm_,ys=range(2021,2025),it=3,**kw):
    x=np.array(ref); best=None
    for k in range(it+1):
        o=lam14(x,ref,ys=ys,**kw); hs=hits14(x,o,ys,**kw)
        if best is None or hs>best[0]: best=(hs,x.copy(),o)
        if k<it: x=search14(o,nm_,ys,seeds=(ref,x),**kw)
    return best
hU,xU,lU=joint14(x2,al2); print('갱신 거점',hU,'겹침',len(set(xU)&set(x2)),round(time.time()-t0),flush=True); print({h[:4]:round(v,4) for h,v in lU.items()})
def f14(nm,rows,**k): m,hit=m14(p25,rows,**k); HIT[nm]=hit; return m
V=lambda o:VH(o,i5); T11={}
T11['고정20']=f14('F',x2,mode=0,once=True); T11['갱신']=f14('U',xU,b=V(lU)); T11['한 번']=f14('U1',xU,b=V(lam14(xU,x2,once=True)),once=True); T11['조건부 갱신']=f14('Uc',xU,b=V(lam14(xU,x2,lmq=False)),lmq=False); T11['용도표 갱신']=f14('Ur',xU,b=V(lamH(xU,x2,Pa=PP,Pb=PP)),lmq=False,Pa=PP) if False else None; T11={k:v for k,v in T11.items() if v}
for kb_ in (.5,.7,1.5): T11[f'갱신 x{kb_}']=f14(f'U{kb_}',xU,b=V(lam14(xU,x2,kb=kb_)),kb=kb_)
print(pd.DataFrame(T11).T.to_string())
for a,b in (('U','F'),('U','U1'),('U','Uc'),('U','HR'),('U0.5','F'),('U0.7','F')): print(a,b,'전체',ci(a,b,okb5),'60+',ci(a,b,lg5),'미만',ci(a,b,sh5))
print(byhq('U','F').T.to_string(),round(time.time()-t0))


# %% 최종 계산 1: 표, 신뢰구간, 예산별 곡선, 로봇 대수 환산, 민감도
t0=time.time(); O13={}; TB3={}; V=lambda o:VH(o,i5); fx=dict(mode=0,once=True); SPE,MCL=np.asarray(plans['special']),np.asarray(plans['mclp']); ALL=np.arange(nS)
def rec(nm,rows,**k):
    m=f14(nm,rows,**k); m['미도달']=round(100*(1-HIT[nm].sum()/m['출동']),1); m['대당하루']=round(m['출동']/365/len(rows),2); TB3[nm]={a:(float(b) if not isinstance(b,int) else b) for a,b in m.items()}; return m
L14={'ai':lU}
rec('특수|20',SPE,**fx); L14['special']=lam14(SPE,SPE); rec('특수|AI',SPE,b=V(L14['special'])); rec('기존|20',MCL,**fx); L14['mclp']=lam14(MCL,MCL); rec('기존|AI',MCL,b=V(L14['mclp']))
rec('제안|20',x2,**fx); rec('제안|AI',xU,b=V(lU)); L14['once']=lam14(xU,x2,once=True); rec('제안|한번',xU,b=V(L14['once']),once=True); rec('제안|AI 거점그대로',x2,b=V(lam14(x2,x2))); rec('제안|모두',xU,lim=1e9,**fx); L14['all']=lam14(ALL,ALL); rec('242|AI',ALL,b=V(L14['all'])); rec('242|20',ALL,**fx)
l45={h:solve(lambda c:sum(S14(PKH[y,h],x2[np.isin(x2,ST[h])],mode=2,lim=c,w=45.)[1][6] for y in range(2021,2025)),sum(S14(PKH[y,h],x2[np.isin(x2,ST[h])],**fx)[1][6] for y in range(2021,2025)),0.,200.,dec=False) for h in HQ}
print(pd.DataFrame(TB3).T[['출동','재판단','주행','대당하루','미도달','조기','전체','짧은','긴','활동90','초진전','늦음']].to_string(),flush=True)
prs=[('제안|AI','제안|20'),('제안|AI','제안|한번'),('제안|AI','기존|AI'),('제안|AI','특수|AI'),('제안|20','특수|20'),('제안|20','기존|20'),('제안|AI 거점그대로','제안|20'),('기존|AI','기존|20'),('특수|AI','특수|20')]
O13['CI']={a+' - '+b:{k:[float(x) for x in ci(a,b,m_)] for k,m_ in (('전체',okb5),('긴',lg5),('짧은',sh5))} for a,b in prs}
for k,v in O13['CI'].items(): print(k,v)
O13['본부별']=byhq('제안|AI','제안|20').set_index('본부').to_dict()
# 다시 판단해 보낸 출동의 성적
h,s,A,E,W,Wt=S14(p25,xU,b=V(lU),full=True); re_=(W>=0)&(Wt>np.asarray(p25['dp'])+1e-6); hu=HIT['제안|AI']; O13['재판단']=dict(n=int(re_.sum()),도달=round(100*float(hu[re_].mean()),1),도달수=int(hu[re_].sum()),첫판단도달=round(100*float(hu[(W>=0)&~re_&okb5].mean()),1),중앙시각=float(np.median(Wt[re_])),소방대먼저=round(100*float(((E<=p25['cr'])&hu)[okb5].mean()),2)); print(O13['재판단'])
use=L['장소중분류'].values[i5]; g_=pd.Series(use[okb5]).value_counts().head(8).index; O13['용도별']={u:(int((okb5&(use==u)).sum()),round(100*float(HIT['제안|20'][okb5&(use==u)].mean()),1),round(100*float(hu[okb5&(use==u)].mean()),1)) for u in g_}; print(O13['용도별'])
# 주행시간을 달리했을 때
BG={}; 
for lim in (5.,10.,15.,20.,25.,30.,40.,60.):
    rf=f14('_f',x2,lim=lim,**fx); o1=lam14(xU,x2,lim=lim); ru=f14('_u',xU,b=V(o1)); r1=f14('_1',xU,b=V(lam14(xU,x2,lim=lim,once=True)),once=True); BG[lim]=dict(고정=rf,AI=ru,한번=r1,CI=[[float(x) for x in ci('_u','_f',m_)] for m_ in (okb5,lg5)]); print(lim,rf['주행'],ru['주행'],'|',rf['전체'],r1['전체'],ru['전체'],'|',rf['긴'],r1['긴'],ru['긴'],'| 출동',rf['출동'],ru['출동'],BG[lim]['CI'],flush=True)
O13['예산']=BG
for b_ in (.002,.004,.006,.008): m=f14(f'n{b_}',xU,b=b_); print('전국 λ',b_,m['출동'],m['주행'],m['전체'],m['긴'],m['조기'])
print(round(time.time()-t0))


# %% 최종 계산 2: 같은 주행시간에서 로봇 대수 환산, 민감도, 해를 바꾼 시험
t0=time.time(); NN2=[24,28,32,36,40,44,48,52,56,60,65,70,80,90,100,120,140,160]; TGT=sum(S14(PKH[y,h],x2[np.isin(x2,ST[h])],**fx)[1][6] for y in range(2021,2025) for h in HQ); HC={}
for n in NN2:
    r=alloc10(R20,n)[0] if n!=40 else x2; l=solve(lambda c:sum(S14(BY[y],r,lim=c,**fx)[1][6] for y in BY),TGT,0.,60.,dec=False,it=16); m=f14(f'N{n}',r,lim=l,**fx); HC[n]=(round(l,1),m['주행'],m['전체'],m['긴'],m['짧은'],m['활동90']); print(n,HC[n],flush=True)
hc5=hqL[i5]; hi5=np.array([HQ.index(h) if isinstance(HQ,list) else list(HQ).index(h) for h in hc5])
def eqN(nm,mask,B=2000,seed=0):
    c=np.array([[np.bincount(hi5[mask],HIT[f'N{n}'][mask],18)] for n in NN2])[:,0]; a=np.bincount(hi5[mask],HIT[nm][mask],18); d=np.bincount(hi5[mask],minlength=18); rg=np.random.default_rng(seed)
    def one(w): y=np.maximum.accumulate((c*w).sum(1)/(d*w).sum()); v=(a*w).sum()/(d*w).sum(); return np.interp(v,y+np.arange(len(y))*1e-9,NN2) if v<=y[-1] else 999.
    w=np.array([np.bincount(rg.integers(0,18,18),minlength=18) for _ in range(B)]); e=[one(x) for x in w]; return [round(float(one(np.ones(18))),1),*[round(float(x),1) for x in np.percentile(e,[2.5,97.5])]]
xU=np.asarray(xU); SV={}
def sv(nm,r,**k): m=f14(nm,r,**k); SV[nm]=dict(출동=m['출동'],주행=m['주행'],전체=float(m['전체']),긴=float(m['긴']),짧은=float(m['짧은']),조기=float(m['조기']),N전체=eqN(nm,okb5),N긴=eqN(nm,lg5)); print(nm,SV[nm],flush=True)
sv('기준',x2,**fx); sv('AI',xU,b=V(lU)); sv('세팅3',x2,q=3,**fx); sv('세팅10',x2,q=10,**fx); sv('AI+세팅3',xU,q=3,b=V(lam14(xU,x2,q=3))); sv('AI+세팅10',xU,q=10,b=V(lam14(xU,x2,q=10))); sv('충전0',x2,rest=0,**fx)
sc=st_(.1); sv('계단0.1',x2,ind=sc,**fx); sv('AI+계단0.1',xU,ind=sc,b=V(lU)); sv('계단0.4',x2,ind=st_(.4),**fx); sv('AI+계단0.4',xU,ind=st_(.4),b=V(lU))
sv('주행1.5',x2,f=1.5,**fx); sv('AI+주행1.5',xU,f=1.5,b=V(lU)); sv('지연4',x2,lag=4,**fx); sv('AI+지연4',xU,lag=4,b=V(lU))
for a,b in (('AI+계단0.1','계단0.1'),('AI+주행1.5','주행1.5'),('AI+지연4','지연4'),('AI+세팅3','세팅3'),('AI+세팅10','세팅10')): SV[a]['CI']=[[float(x) for x in ci(a,b,m_)] for m_ in (okb5,lg5)]; print(a,SV[a]['CI'])
O13['대수곡선']={str(n):v for n,v in HC.items()}; O13['민감도']=SV
# 용도별 비율표로 같은 규칙
lR=lamH(xU,x2,Pa=PP,Pb=PP); m,h_=m13(p25,xU,b=V(lR),Pa=PP,Pb=PP); HIT['표']=h_; O13['용도표']=dict(전체=float(m['전체']),긴=float(m['긴']),주행=m['주행'],CI=[[float(x) for x in ci('제안|AI','표',m_)] for m_ in (okb5,lg5)]); print('용도표',O13['용도표'],round(time.time()-t0))


# %% 거점을 하나(제안 40곳)로 고정한 최종 수치: 표, 구간, 예산별 비교, 민감도, 재판단 내용
t0=time.time(); F13={}; TB={}; HIT0=dict(HIT); fx=dict(mode=0,once=True); nw=np.asarray(x2)
def rc(nm,rows,**k):
    m=f14(nm,rows,**k); m['미도달']=round(100*(1-HIT[nm].sum()/m['출동']),1); m['대당하루']=round(m['출동']/365/len(rows),2); m['도달수']=int(HIT[nm].sum()); TB[nm]={a:float(b) for a,b in m.items()}; return m
lA=lam14(nw,nw); lO=lam14(nw,nw,once=True); lC=lam14(nw,nw,lmq=False); lR=lam14(nw,nw,Pa=PP,lmq=False)
rc('제안|20',nw,**fx); rc('제안|한번',nw,b=V(lO),once=True); rc('제안|AI',nw,b=V(lA)); rc('제안|보고없이',nw,b=V(lC),lmq=False)
rc('특수|20',SPE,**fx); rc('특수|AI',SPE,b=V(L14['special'])); rc('기존|20',MCL,**fx); rc('기존|AI',MCL,b=V(L14['mclp'])); rc('맞춘거점|AI',xU,b=V(lU)); rc('제안|모두',nw,lim=1e9,**fx)
# 용도별 비율표(신고 때)로 같은 규칙: 재판단은 조건부 비율
lR=lamH(nw,nw,Pa=PP,Pb=PP); m_,h_=m13(p25,nw,b=V(lR),Pa=PP,Pb=PP); HIT['표']=h_; TB['제안|표']={k:float(v) for k,v in m_.items()}
lW={h:solve(lambda c:sum(S14(PKH[y,h],nw[np.isin(nw,ST[h])],mode=2,lim=c,w=45.)[1][6] for y in range(2021,2025)),sum(S14(PKH[y,h],nw[np.isin(nw,ST[h])],**fx)[1][6] for y in range(2021,2025)),0.,200.,dec=False) for h in HQ}
print(pd.DataFrame(TB).T.to_string()); print('λ',{h[:4]:round(v,4) for h,v in lA.items()})
CI3={a+' - '+b:{k:[float(x) for x in ci(a,b,m)] for k,m in (('전체',okb5),('긴',lg5),('짧은',sh5))} for a,b in (('제안|AI','제안|20'),('제안|AI','제안|한번'),('제안|한번','제안|20'),('제안|AI','제안|보고없이'),('제안|AI','표'),('제안|20','특수|20'),('제안|AI','특수|AI'),('제안|20','기존|20'),('제안|AI','기존|AI'),('맞춘거점|AI','제안|20'),('특수|AI','특수|20'),('기존|AI','기존|20'))}
for k,v in CI3.items(): print(k,v)
print(byhq('제안|AI','제안|20').T.to_string()); F13['본부별']=byhq('제안|AI','제안|20').set_index('본부').to_dict()
hF=S14(p25,nw,full=True,**fx); hA=S14(p25,nw,b=V(lA),full=True); hu=HIT['제안|AI']; hf=HIT['제안|20']; dF=hF[2]-hF[5]; dA=hA[2]-hA[5]; re_=(hA[4]>=0)&(hA[5]>np.asarray(p25['dp'])+1e-6); first=(hA[4]>=0)&~re_
F13['내용']=dict(재판단=int(re_.sum()),재판단평가=int((re_&okb5).sum()),재판단도달=int(hu[re_].sum()),재판단도달률=round(100*float(hu[re_&okb5].mean()),1),첫도달률=round(100*float(hu[first&okb5].mean()),1),재판단중앙=float(np.median(hA[5][re_])),재판단중앙_도착뒤=float(np.median((hA[5]-p25['cr'])[re_])),AI초과20분=int(((hA[4]>=0)&(dA>20)).sum()),AI초과20분도달=int((hu&(dA>20)).sum()),고정은보내고AI는안보냄=int(((hF[4]>=0)&(hA[4]<0)).sum()),그중고정도달=int((hf&(hA[4]<0)).sum()),AI만도달=int((hu&~hf).sum()),고정만도달=int((hf&~hu).sum()),AI만도달긴=int((hu&~hf&lg5).sum()),고정만도달긴=int((hf&~hu&lg5).sum()),소방대먼저=round(100*float(((hA[3]<=p25['cr'])&hu)[okb5].mean()),2),재판단긴도달=int((hu&re_&lg5).sum()),긴=int(lg5.sum()),짧은=int(sh5.sum()),전체=int(okb5.sum()),편도중앙_AI=round(float(np.median(dA[hA[4]>=0])),1),편도중앙_고정=round(float(np.median(dF[hF[4]>=0])),1)); print(F13['내용'])
use=L['장소중분류'].values[i5]; g_=pd.Series(use[okb5]).value_counts().head(8).index; F13['용도별']={u:(int((okb5&(use==u)).sum()),round(100*float(hf[okb5&(use==u)].mean()),1),round(100*float(hu[okb5&(use==u)].mean()),1)) for u in g_}; print(F13['용도별'])
BG={}; LB={}
for lim in (5.,10.,15.,20.,25.,30.,40.,60.):
    rf=f14('_f',nw,lim=lim,**fx); o1=lam14(nw,nw,lim=lim); o2_=lam14(nw,nw,lim=lim,once=True); LB[lim]=(o1,o2_); ru=f14('_u',nw,b=V(o1)); r1=f14('_1',nw,b=V(o2_),once=True); BG[lim]=dict(고정=rf,AI=ru,한번=r1,CI=[[float(x) for x in ci('_u','_f',m)] for m in (okb5,lg5,sh5)]); print(lim,rf['주행'],ru['주행'],'|',rf['전체'],r1['전체'],ru['전체'],'|',rf['긴'],r1['긴'],ru['긴'],BG[lim]['CI'],flush=True)
F13['예산']=BG; SV={}
sv('기준',nw,**fx); sv('AI',nw,b=V(lA)); sv('세팅3',nw,q=3,**fx); sv('AI+세팅3',nw,q=3,b=V(lam14(nw,nw,q=3))); sv('세팅10',nw,q=10,**fx); sv('AI+세팅10',nw,q=10,b=V(lam14(nw,nw,q=10))); sv('충전0',nw,rest=0,**fx); sv('AI+충전0',nw,rest=0,b=V(lA))
for v_ in (.1,.4): sv(f'계단{v_}',nw,ind=st_(v_),**fx); sv(f'AI+계단{v_}',nw,ind=st_(v_),b=V(lA))
sv('주행1.5',nw,f=1.5,**fx); sv('AI+주행1.5',nw,f=1.5,b=V(lA)); sv('지연4',nw,lag=4,**fx); sv('AI+지연4',nw,lag=4,b=V(lA))
for a in ('세팅3','세팅10','계단0.1','계단0.4','주행1.5','지연4','충전0'): SV['AI+'+a]['CI']=[[float(x) for x in ci('AI+'+a,a,m)] for m in (okb5,lg5)]; print(a,SV['AI+'+a]['CI'])
F13.update(TB=TB,CI=CI3,민감도=SV,대수곡선={str(n):v for n,v in HC.items()},lam={h:float(v) for h,v in lA.items()})
y60=o_all[i5]>60; g60=int(np.argmin(abs(G_-60))); i,t_,Q=LM[2025]; ev_=okA[i]
F13['AUC']=dict(신고60_전체=round(roc_auc_score(end[i5]>60,P0[i5][:,g60]),3),신고60_평가=round(roc_auc_score((end[i5]>60)[okb5],P0[i5][okb5][:,g60]),3),신고30_평가=round(roc_auc_score((end[i5]>30)[okb5],P0[i5][okb5][:,int(np.argmin(abs(G_-30)))]),3),현장={int(h):round(roc_auc_score(o_all[i]>t_+h,Q[:,k]),3) for k,h in enumerate(HZ)},현장줄=len(i),표60=round(roc_auc_score((end[i5]>60)[okb5],PP[i5][okb5][:,g60]),3)); print(F13['AUC'],round(time.time()-t0))
sk2=lambda v: {str(k):sk2(x) for k,x in v.items()} if isinstance(v,dict) else ([sk2(x) for x in v] if isinstance(v,(list,tuple)) else v)
json.dump(json.loads(json.dumps(sk2(F13),default=jd,ensure_ascii=False)),open(V10+'out13.json','w'),ensure_ascii=False,indent=0); json.dump({k:[int(x) for x in v] for k,v in dict(new=nw,opt=xU,special=SPE,mclp=MCL).items()},open(V10+'plans13.json','w'))


# %% 4D 화면 자료 내보내기: 첫 판단·재판단 모형, 확률, 본부별 λ, 점검값, 대표 화재
t0=time.time(); A12='/home/claude/kspaiw27/앱v12/'; APP=A12; assert len(fl_)==len(i5)
# 1) 첫 판단 모형(신고 정보만)과 재판단 모형
def treesj(m_):
    T=[]
    for pr_ in m_._predictors:
        nd=pr_[0].nodes; lf=nd['is_leaf'].astype(bool); T.append([np.where(lf,-1,nd['feature_idx'].astype(int)).tolist(),[float('%.9g'%x) if not l else 0 for x,l in zip(nd['num_threshold'],lf)],[int(x) if not l else 0 for x,l in zip(nd['left'],lf)],[int(x) if not l else 0 for x,l in zip(nd['right'],lf)],[float('%.6g'%x) if l else 0 for x,l in zip(nd['value'],lf)],nd['missing_go_to_left'].astype(int).tolist()])
    return dict(base=float(np.ravel(m_._baseline_prediction)[0]),T=T)
Ds=D; svC=dict(CT); D=D[FSR[0]]; [CT.pop(k) for k in list(CT) if k not in FSR[1]]
mP0,XP0=fitS(yrs<2025,**KW); D=Ds; CT.clear(); CT.update(svC)
chkP=np.minimum.accumulate(np.column_stack([S_(mP0,XP0,i5,T_) for T_ in G_]),1); print('첫 판단 모형이 저장된 확률과 같은가',np.abs(chkP-P0[i5]).max())
colL=list(D.columns)+['e_'+k for k in CT]; mL,XLs=fitLM(yrs<2025); i_,t_,Q_=predLM(mL,XLs,2025); print('재판단 모형 같은가',np.abs(Q_-LM[2025][2]).max(), len(colL),XLs.shape)
a_=json.loads(open('/home/claude/kspaiw27/앱v11/ai.js').read()[len('window.AI='):]); a_.pop('T'); a_.pop('base'); a_['P0']=dict(cols=list(XP0.columns),**treesj(mP0)); a_['LM']=dict(cols=colL,**treesj(mL)); crm=float(np.median(crw_[i5][okb5])); a_['crew']=round(crm,1)
open(A12+'ai.js','w').write('window.AI='+json.dumps(a_,ensure_ascii=False,separators=(',',':')))
rg=np.random.default_rng(5); jj=rg.choice(len(i5),150,False); TT=np.exp(rg.uniform(np.log(8),np.log(200),150)); r_=rg.choice(len(i_),150,False); hz=np.exp(rg.uniform(np.log(6),np.log(160),150)); Z=lmX(XLs,i_[r_],t_[r_]).astype(np.float32); fj=lambda M_:[[None if np.isnan(v) else float('%.9g'%v) for v in row] for row in M_]
json.dump(dict(x=fj(XP0.values[i5[jj]].astype(np.float32)),T=TT.tolist(),p=S_(mP0,XP0,i5[jj],TT).tolist(),x2=fj(Z),h=hz.tolist(),p2=mL.predict_proba(np.column_stack([np.log(hz).astype(np.float32),Z]).astype(np.float32))[:,1].tolist()),open(A12+'aicheck.json','w'))
# 2) 화재마다의 확률
ps={k:j for j,k in enumerate(i5)}; lc=np.bincount([ps[k] for k in i_],minlength=len(i5)); od=np.lexsort((t_,[ps[k] for k in i_])); s1,s2=q90(P0[i5]),q90(Q_[od]); assert max(map(ord,s1+s2))<127
open(A12+'prob.js','w').write('window.PRB='+json.dumps(dict(G=[round(float(x),4) for x in G_],HZ=[float(h) for h in HZ],lc=lc.tolist(),s=s1,q=s2),separators=(',',':')))
qz=lambda P:np.clip(np.round(P*8000),0,8000)/8000; P0q=P0.copy(); P0q[i5]=qz(P0[i5]); LQq=qz(LQ)
# 3) 배치와 본부별 λ: 고정 범위 5~60분과 주행시간이 같아지는 값
PX=dict(new=nw,opt=xU,special=SPE,mclp=MCL,all=ALL); r5=lambda o:[float('%.4g'%o[h]) for h in HQ]; LAM={'ai':{},'once':{}}; LIMS=(5.,10.,15.,20.,25.,30.,40.,60.)
for k,x in PX.items():
    rf_=nw if k=='opt' else x
    for md in ('ai','once'): LAM[md][k]={str(int(l)):r5(lam14(x,rf_,lim=l,once=md=='once')) for l in LIMS}
    print(k,round(time.time()-t0),flush=True)
# 4) 대표 화재: 새 규칙이 먼 화재를 잡은 것, 다시 판단해 보낸 것, 안 보내도 되었던 것, 고층·지하, 새 규칙이 놓친 것
okc=np.isfinite(ctl[i5])&(ctl[i5]>0)&(ctl[i5]<o_all[i5]); base=okb5&known[i5]&np.isfinite(num(q5['바닥면적(제곱미터)']).values)&(num(q5['건물층수(지상)']).fillna(0).values>=1); fuv=num(q5['건물층수(지상)']).fillna(0).values; ffv=num(q5['발화층']).fillna(0).values; o5=o_all[i5]; wF=hF[4]>=0; wA=hA[4]>=0; base&=(ffv!=0)&(ffv<=fuv)
sel=[(base&hu&~wF&~re_&(dA>22)&(o5>=70)&(o5<200)&okc,75),(base&hu&re_&~wF&(o5>=80)&(o5<240)&(hA[5]-p25['cr']>=9)&okc&(ctl[i5]>hA[5]),110),(base&~wA&wF&~hf&(o5>=20)&(o5<45)&okc,28),(base&hu&wF&(fuv>=15)&(ffv>=5)&(o5>=25)&(o5<150),50),(base&hu&(ffv<0)&(o5>=30)&(o5<200),60),(base&hf&~hu&(o5>=35)&(o5<100),45)]
fe=[]
for m_,c in sel:
    j=np.where(m_)[0]; print(len(j),end=' '); j=sorted([x for x in j if x not in fe],key=lambda x:abs(o5[x]-c)); fe+=[int(j[0])] if j else []
print(fe,[(int(o5[x]),round(float(dA[x]),1) if wA[x] else None,round(float(dF[x]),1) if wF[x] else None) for x in fe])
ug3=export(PX,extra=dict(lam=LAM,feat=fe))
d_=json.loads(open(A12+'data10.js').read()[len('window.D='):]); d_['ev']['sf']=[int(v) for v in fl_]; open(A12+'data10.js','w').write('window.D='+json.dumps(d_,ensure_ascii=False,separators=(',',':')))
# 5) 점검값
chk={}; lv=lambda md,k,l:np.array(LAM[md][k][str(l)])[np.array([list(HQ).index(h) for h in hqL[i5]])]
def cq(k,r,**kw): h,s=S14(p25,r,Pa=P0q,LQm=LQq,**kw); chk[k]=[int(h),int(s[2]),int(s[0]),int(s[1]),round(s[6]/60,1)]
for k,x in PX.items(): cq(k+'|ai|20',x,b=lv('ai',k,20)); cq(k+'|once|20',x,b=lv('once',k,20),once=True); cq(k+'|fix|20',x,mode=0,once=True,lim=20.); cq(k+'|all|0',x,mode=0,once=True,lim=1e9)
for l in (5,10,40,60): cq(f'new|ai|{l}',nw,b=lv('ai','new',l)); cq(f'new|fix|{l}',nw,mode=0,once=True,lim=float(l))
cq('new|ai|20|v1',nw,b=lv('ai','new',20),q=3,lag=4,rest=0,f=1.2); cq('new|ai|20|v2',nw,b=lv('ai','new',20),ind=st_(.1))
json.dump(chk,open(A12+'check.json','w')); print(chk)
print({f:os.path.getsize(A12+f)//1024 for f in ('prob.js','ai.js','data10.js','aicheck.json')},len(i_),'소방대 도착 중앙',crm)
need=set()
for md in ('ai','once'):
    for k in ('new','opt','special','mclp'):
        r=S14(p25,PX[k],b=lv(md,k,20),once=md=='once',full=True); w=r[4]; j=np.where(w>=0)[0]; need|={(int(PX[k][w[x]]),int(p25['g'][x])) for x in j}
for k in ('new','special','mclp'):
    r=S14(p25,PX[k],full=True,**fx); w=r[4]; j=np.where(w>=0)[0]; need|={(int(PX[k][w[x]]),int(p25['g'][x])) for x in j}
json.dump(sorted(need),open(V10+'pairs13.json','w')); print('경로 쌍',len(need),round(time.time()-t0))


# %% 시험 해를 바꾼 시험(2021~2024년): 거점 하나로 고정과 AI를 비교, 예측은 저장
t0=time.time(); YR2={}; P0s,LMs=P0.copy(),dict(LM); YC={}
for y in (2021,2022,2023,2024):
    oth=[k for k in (2021,2022,2023,2024) if k!=y]; P0=P0s.copy(); lm=dict(LMs)
    for k in oth:
        fm=np.isin(yrs,[o for o in oth if o!=k]); ix,Pn=p0fit(fm,k); P0[ix]=Pn; mm_,Xm_=fitLM(fm); lm[k]=predLM(mm_,Xm_,k)
    YC[y]=(P0[np.isin(yrs,oth)].astype(np.float32),{k:lm[k][2].astype(np.float32) for k in oth}); setLQ(lm); clr()
    Ry=search11(np.isin(yrs,oth),8,lambda p:dict(lim=20.),seeds=()); xf,nm_=alloc10(Ry,40); p=BY[y]; ls=lam14(xf,xf,ys=oth); l1=lam14(xf,xf,ys=oth,once=True); a,ha=m14(p,xf,**fx); b,hb=m14(p,xf,b=VH(ls,p['i'])); c,hc_=m14(p,xf,b=VH(l1,p['i']),once=True)
    YR2[y]={n_:(m['출동'],m['주행'],float(m['전체']),float(m['긴']),float(m['짧은']),float(m['조기'])) for n_,m in (('고정',a),('한번',c),('AI',b))}; print(y,YR2[y],round(time.time()-t0),flush=True)
P0=P0s; LM=LMs; setLQ(LM); clr(); pickle.dump(YC,open(CK+'YC.pkl','wb')); F13['해별']={str(k):v for k,v in YR2.items()}
json.dump(json.loads(json.dumps(sk2(F13),default=jd,ensure_ascii=False)),open(V10+'out13.json','w'),ensure_ascii=False,indent=0); print('복구 확인',m14(p25,nw,b=V(lA))[0])


# %% 화면 자료에 풍향·풍속 칸 추가, 다른 해 결과 저장
import json, numpy as np, pandas as pd
_v10='/home/claude/kspaiw27/데이터/v10/'; _app='/home/claude/kspaiw27/앱v12/data10.js'
_D=json.loads(open(_app).read()[len('window.D='):].rstrip().rstrip(';'))
_q=LL.iloc[i5]; _t=((_q.t-pd.Timestamp('2025-01-01')).dt.total_seconds()/60).round().astype(int).values
_vt=np.array(_D['ev']['t']); print('순서 일치', len(_vt)==len(_t) and int((_vt!=_t).sum()))
_wd={k:i for i,k in enumerate(['북','북동','동','남동','남','남서','서','북서'])}; _ws={k:i for i,k in enumerate(['0~4 m/s','5~8 m/s','9~12 m/s','13~17 m/s','18 m/s 이상'])}
_D['ev']['wd']=[_wd.get(x,-1) if isinstance(x,str) else -1 for x in _q['풍속']]; _D['ev']['ws']=[_ws.get(x,-1) if isinstance(x,str) else -1 for x in _q['풍향']]
print({k:_D['ev'][k][:10] for k in ('wd','ws')}, np.mean(np.array(_D['ev']['wd'])>=0))
_s='window.D='+json.dumps(_D,ensure_ascii=False,separators=(',',':')); open(_app,'w').write(_s); print(len(_s))
_o=json.load(open(_v10+'out13.json')); _o['해별']=F13['해별']; json.dump(_o,open(_v10+'out13.json','w'),ensure_ascii=False); print(list(_o))
# 실감 장면용 후보: 강풍, 해 질 녘
_h=np.array(_D['ev']['ws']); _ok=np.array(_D['ev']['ok']); _out=np.array(_D['ev']['out']); print([int(x) for x in np.where((_h>=2)&(_ok==1)&(_out>=40)&(_out<200))[0]][:20])
