def export(plans,p=None,extra=None):
    p=p or p25; q=L.iloc[p['i']]; XY=pd.read_csv(V10+'dong_xy.csv').set_index('i'); ug=np.unique(p['g']); gi={g:k for k,g in enumerate(ug)}; nb=nS+nP
    hqb=[np.where(src.hq.values[:nb]==h)[0].tolist() for h in HQ]; hi={h:k for k,h in enumerate(HQ)}
    short=lambda h:{'서울소방재난본부':'서울','경기재난안전본부':'경기남부','경기북부소방재난본부':'경기북부','경상소방본부':'경북'}.get(h,h[:4] if h.startswith('전남광주') else h[:2])
    Xd=[{} for _ in ug]; hv=q.hq.map(hi).values
    for g,h in set(zip(p['g'].tolist(),hv.tolist())): Xd[gi[g]][int(h)]=[int(round(v*1000)) if v<9e4 else -1 for v in X_[hqb[h],g]]
    nm=[re.sub('소방서$','',s)+'소방서' for s in stn]+[str(r[1]) for r in SP.itertuples(index=False)]
    pl=nz(q['장소중분류']).replace('','건물'); pls=sorted(pl.unique()); pi={s:k for k,s in enumerate(pls)}
    P=lambda g_:[[[round(x,3),round(y,3)] for x,y in r[0]] for r in g_]; poly=[]
    for f in json.load(open('/home/claude/kspaiw27/그림/prov.json'))['features']:
        g_=f['geometry']; poly+=P([g_['coordinates']] if g_['type']=='Polygon' else g_['coordinates'])
    I=lambda s,k=1,na=0:[int(round(v*k)) if np.isfinite(v) else na for v in np.asarray(s,float)]
    t=((q.t-pd.Timestamp('2025-01-01')).dt.total_seconds()/60); ff=num(q['발화층']); fu=num(q['건물층수(지상)']).clip(0,130); fd=num(q['건물층수(지하)']).clip(0,20); ar=num(q['바닥면적(제곱미터)']); ar=ar.where(ar<200000)
    ev=dict(t=I(t),g=[gi[g] for g in p['g']],h=hv.tolist(),own=q.own.tolist(),mu=I(p['mu'],1e6),ov=I(np.where(p['ov']>=0,p['ov'],-.0001),1e4),dep=I(p['dp']),crew=I(q.crew),ctl=I(num(q['ctl']).clip(-1,20000),1,-1),out=I(np.clip(EE[p['i']],0,2880)),ok=p['ok'].tolist(),fu=I(fu),fd=I(fd),ff=I(ff),ar=I(ar),pl=[pi[s] for s in pl],known=known[p['i']].astype(int).tolist())
    h,_,A,E,W=S10(p,plans['new'],full=True); hs_,_,As,Es,Ws=S10(p,plans['special'],full=True); o=EE[p['i']]; hit=p['ok'].astype(bool)&(E<o); hs2=p['ok'].astype(bool)&(Es<o); base=hit&known[p['i']]&ar.notna().values&(fu.values>=1)&(ff.values!=0)&(ff.values<=fu.values)
    pick=[]; cr=p['cr']
    for c in (base&~hs2&(fu.values>=15)&(ff.values>=5)&(o>=25)&(o<150),base&~hs2&(ff.values<0)&(o>=25)&(o<200),base&(fu.values<=3)&(o>=90)&(o<400)&(ar.values>1500),base&~hs2&(fu.values>=4)&(fu.values<=9)&(o>=25)&(o<90),base&(E<=cr+7)&(fu.values>=3)&(o>=30)&(o<120),base&~hs2&(fu.values>=20)&(ff.values>=8)&(o>=20)):
        j=[x for x in np.where(c)[0] if x not in pick]; j=sorted(j,key=lambda x:(int(o[x]<30),abs(o[x]-50)))[:1]; pick+=j
    day=(t//1440).astype(int).values; nd=np.bincount(day,minlength=365); act=[]; 
    b_t=I(t); bd=int(nd.argmax()); lo=int(np.argmax(np.where(p['ok']==1,np.where(o<2880,o,0),0)))
    # 동시에 나가 있는 로봇이 가장 많은 때
    ev_=[]; ii=np.where(W>=0)[0]; 
    for x in ii: ev_+=[(b_t[x]+p['dp'][x],1),(b_t[x]+max(o[x],p['dp'][x]),-1)]
    ev_.sort(); c=np.cumsum([a[1] for a in ev_]); k=int(np.argmax(c)); jt=int(ev_[k][0]); f=lambda m:(pd.Timestamp('2025-01-01')+pd.Timedelta(minutes=int(m))).strftime('%-m월 %-d일')
    dd=dict(hq=[short(h) for h in HQ],hqb=hqb,b=dict(n=nm,la=[round(float(v),4) for v in src.lat[:nb]],lo=[round(float(v),4) for v in src.lon[:nb]],h=[hi[h] for h in src.hq[:nb]]),g=dict(la=[round(float(XY.lat[g]),4) for g in ug],lo=[round(float(XY.lon[g]),4) for g in ug],n=[re.sub(r'^(\S+시)(\S+구)$',r'\1 \2',U.gk[g])+' '+U.dong[g] for g in ug]),X=Xd,ev=ev,pl=pls,plan={k:[int(x) for x in v] for k,v in plans.items()},poly=json.load(open(V10+'outline.json'))['edge'],land=json.load(open(V10+'outline.json'))['land'],feat=[int(x) for x in pick],jump=[dict(s=f'로봇이 가장 많이 나간 때, {f(jt)}',t=max(jt-60,0)),dict(s=f'화재가 가장 많은 날, {f(bd*1440)}',t=bd*1440+540),dict(s=f'가장 오래 탄 화재, {f(b_t[lo])}',t=b_t[lo])]+[dict(s=f'{m}월 1일',t=int((pd.Timestamp(2025,m,1)-pd.Timestamp(2025,1,1)).total_seconds()/60)+480) for m in (1,4,7,10)],start=max(jt-90,0)); dd.update(extra or {})
    open(APP+'data10.js','w').write('window.D='+json.dumps(dd,ensure_ascii=False,separators=(',',':'),default=lambda x:x.item())); print(os.path.getsize(APP+'data10.js')//1024,'KB',pick,dd['jump'][:3]); return ug
