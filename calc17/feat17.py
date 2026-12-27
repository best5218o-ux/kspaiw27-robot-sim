"""신고 때 쓰는 입력을 넓힌다: 소분류 용도, 읍면동, 용도x시간대, 용도x본부, 같은 본부에서 앞서 난 화재 수(1·3·24시간), 앞선 90일 평균 지속."""
tt=L.t.values.astype('datetime64[m]').astype(np.int64).astype(float); NF=pd.DataFrame(index=LL.index); hqc=pd.Categorical(L.hq.astype(str)).codes; lt=np.log1p(end); md=np.full(len(L),np.nan)
JS={h:(lambda j:j[np.argsort(tt[j],kind='stable')])(np.where(hqc==h)[0]) for h in set(hqc)}
for w,nm in ((60,'n1'),(180,'n3'),(1440,'n24')):
    o=np.zeros(len(L))
    for h,j in JS.items(): q=tt[j]; o[j]=np.searchsorted(q,q,'left')-np.searchsorted(q,q-w,'left')
    NF[nm]=o
for h,j in JS.items():
    q=tt[j]; c=np.r_[0,np.cumsum(lt[j])]; a=np.searchsorted(q,q-90*1440,'left'); b=np.searchsorted(q,q-1440,'left'); n=b-a; md[j]=np.where(n>20,(c[b]-c[a])/np.maximum(n,1),np.nan)
NF['r90']=md; NF['yr']=yrs.astype(float)
CT2=dict(CT); CT2['dong']=(nz(L.sd)+nz(L.gk)+nz(L.dong)).values; CT2['midh']=(pd.Series(CT['mid']).astype(str)+'|'+(L.t.dt.hour//4).astype(str)).values; CT2['midhq']=(pd.Series(CT['mid']).astype(str)+'|'+L.hq.astype(str)).values; CT2['big']=nz(LL['장소대분류']).values
A1=['mid','hq','gk','cen','wd','ws']; num1=['fu','temp','hum','hour','mon','dow','dist']
def frame(numc,catc,fit,seed):
    global CT; sv=CT; CT={k:CT2[k] for k in catc}
    try: return pd.concat([D[[c for c in numc if c in D]],NF[[c for c in numc if c in NF]],tenc(fit,~fit,seed=seed)],axis=1)
    finally: CT=sv
def fitN(fit,numc,catc,seed=0,nr=6,**kw):
    X=frame(numc,catc,fit,seed); rg=np.random.default_rng(seed); ii=np.repeat(np.where(fit)[0],nr); TT=np.exp(rg.uniform(np.log(7),np.log(240),len(ii))); Z=np.column_stack([np.log(TT),X.values[ii]]).astype(np.float32); mc=np.zeros(Z.shape[1]); mc[0]=-1
    p=dict(max_iter=300,learning_rate=.05,max_leaf_nodes=15,min_samples_leaf=300,l2_regularization=5,monotonic_cst=mc,random_state=seed); p.update(kw); return HGB(**p).fit(Z,(end[ii]>TT).astype(int)),X
def prN(m,X,ix): return np.minimum.accumulate(np.column_stack([S_(m,X,ix,T) for T in G_]),1)
