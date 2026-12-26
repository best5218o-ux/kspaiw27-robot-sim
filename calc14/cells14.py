"""논문의 활동시간 기준 출동 판단과 거점 탐색을 계산한 코드. 실행한 순서대로 칸을 모은 기록이다.
자료를 읽고 예측 모형을 학습하는 앞부분은 ../calc10/ 과 ../calc13/cells13.py 에 있다. 결과만 다시 확인하려면 verify14.py 를 쓴다."""


# %% 활동시간 기준 출동 판단의 대기열 계산기(sim16.c) 연결
t0=time.time(); import subprocess
V10='/home/claude/kspaiw27/데이터/v10/'
c=open(V10+'sim15b.c').read()
c=c.replace('double al,int ui,double*arr','double al,int ui,double cap,double*arr')
c=c.replace('for(int u=0;u<(al<1?10:1);u++){ double hh=h0+10.*u,p;','int NU=(int)(cap/10+.5)+1; for(int u=0;u<(al<1?NU:1);u++){ double hh=h0+10.*u,p;').replace('(p+pr)*.5*10./90.','(p+pr)*.5*10./cap')
c=c.replace('act+=(E-in>90?90:E-in);','double le=E-in>cap?in+cap:E; act+=le-in;').replace('fr[b]=t[i]+E+d+rest; busy+=E+d-s;','fr[b]=t[i]+le+d+rest; busy+=le+d-s;')
c=c.replace('기대 활동시간/90. 기대 활동시간은 도달 뒤 90분(배터리)까지','기대 활동시간/cap. 기대 활동시간은 도달 뒤 cap분(배터리 운용시간)까지')
assert c.count('cap')>=7
open(V10+'sim16.c','w').write(c); print(subprocess.run(['gcc','-O3','-march=native','-shared','-fPIC','-o',V10+'sim16.so',V10+'sim16.c','-lm'],capture_output=True,text=True).stderr[:300])
SM16=ctypes.CDLL(V10+'sim16.so').sim; SM16.restype=ctypes.c_int
def S16(p,rows,mode=1,a=0.,b=0.,a1=0.,kb=1.,lim=20.,w=45.,own0=0,Pa=None,lmq=True,q=5,lag=0,rest=120,ind='st',v=.1,tmaxd=180,f=1.,once=False,full=False,Xm=None,LQm=None,al=0.,ui=1,cap=90.):
    rows=np.asarray(rows); n=p['n']
    if 'gx' not in p: p['gx']=_gx(p)
    key=('ev14',tmaxd,lag,once)
    if key not in p:
        e_=events(p,5,-1 if once else tmaxd,lag); r=np.where(e_[1]>0,LG[p['i'][e_[0]],np.minimum(e_[1],39)],0); assert (r>=0).all(); p[key]=(*e_,r)
    ei,ek,et,rw=p[key]; kq=('Q',key,id(LQm))
    if kq not in p: p[kq]=db((LQ if LQm is None else LQm)[rw])
    if 'IND' not in p: p['IND']=db(SFA[p['i']]*PL_/60)
    X0=X_ if Xm is None else Xm; X=db(_ext(np.where(X0[rows]>=9e5,9e5,X0[rows]*f),rows)); st=np.zeros(7); A_,E_,Wt=np.zeros(n),np.zeros(n),np.zeros(n); W=np.zeros(n,np.int32); ov=p['ov'] if f==1 else db(np.where(p['ov']>=0,p['ov']*f,-1)); cd=ctypes.c_double
    kp=id(P0 if Pa is None else Pa)
    if p.get('PK4')!=kp or Pa is not None: p['PK4']=kp; p['P04']=db((P0 if Pa is None else Pa)[p['i']]); p['P14']=db((PA if Pa is None else Pa)[p['i']])
    aa=db(np.broadcast_to(a,n)); bb=db(np.broadcast_to(b,n)); I=db(p['IND']/v) if v else np.zeros(n); GG=db(G_)
    h=SM16(len(ei),ptr(ei),ptr(ek),ptr(et),n,ptr(p['t']),ptr(p['gx']),ptr(p['mu']),ptr(ov),ptr(p['own']),ptr(p['dp']),ptr(p['cr']),ptr(p['e']),ptr(p['ok']),ptr(I),ptr(p['P04']),ptr(p['P14']),ptr(p[kq]),ptr(LHZ),len(HZ) if lmq else 0,24,ptr(GG),mode,int(own0),cd(lim),cd(w),ptr(aa),ptr(bb),cd(a1),cd(kb),len(rows),ptr(i4(rows)),X.shape[1],ptr(X),cd(q),cd(lag),cd(rest),cd(al),int(ui),cd(cap),ptr(A_),ptr(E_),ptr(W),ptr(Wt),ptr(st))
    return (h,st,A_,E_,W,Wt) if full else (h,st)
for y in BY: BY[y].pop('PK4',None)
FX=dict(mode=0,once=True,own0=1); TB=dict(Pa=PP,lmq=False)
Hx=lambda rows,**k: sum(S16(BY[y],rows,**k)[1][6] for y in ys4); Ax=lambda rows,**k: sum(S16(BY[y],rows,**k)[1][4] for y in ys4)/60; Nx=lambda rows,**k: sum(S16(BY[y],rows,**k)[0] for y in ys4)
def met(p,res,cap=90.):
    h,s,A,E,W,Wt=res; o_=p['ok'].astype(bool); out_=L.out.values[p['i']]; oc=np.clip(EE[p['i']],0,2880); hit=o_&(E<oc); g=lambda m:round(100*hit[m].mean(),1); ct=ctl[p['i']]; ac=np.where(hit,np.minimum(oc-E,cap),0)
    assert hit.sum()==h and abs(ac.sum()-s[4])<1
    return dict(출동=int(s[0]),재판단=int(s[1]),주행=round(s[6]/60),전체=g(o_),긴=g(o_&(out_>=60)),짧은=g(o_&(out_<60)),활동=round(float(ac.sum()/60)),조기=round(100*s[2]/o_.sum(),1),초진전=round(100*float((E[o_]<ct[o_]).mean()),1),헛=round(100*(1-hit.sum()/s[0]),1),긴3=g(o_&(out_>=180)),늦음=round(float(np.median((E-p['cr'])[hit])),1)),hit,ac
R={}; HT={}; AC={}
def go2(nm,rows=x2,p=None,**k): R[nm],HT[nm],AC[nm]=met(p25 if p is None else p,S16(p25 if p is None else p,rows,full=True,**k),k.get('cap',90.))
def lam_(rows=x2,tg=None,hi=.4,it=18,**k): return solve(lambda c_:Hx(rows,b=c_,**k),TG if tg is None else tg,0.,hi,it=it)
TG=Hx(x2,**FX); go2('고정20',**FX)
bA=lam_(); go2(f'AI λ{bA*90:.3f}',b=bA); b1=lam_(once=True); go2(f'AI 한번 λ{b1*90:.3f}',b=b1,once=True); bT=lam_(**TB); go2(f'표 λ{bT*90:.3f}',b=bT,**TB)
b3=lam_(al=1.); go2(f'AI 도달확률 {b3:.4f}',b=b3,al=1.)
for w,L2 in ((20.,30.),(20.,40.),(20.,50.)):
    l1=solve(lambda c_:Hx(x2,mode=3,own0=1,lim=c_,w=w,a1=L2),TG,0.,20.,dec=False,it=14); go2(f'2단계 {l1:.1f}/{w:.0f}/{L2:.0f}',mode=3,own0=1,lim=l1,w=w,a1=L2)
go2('모두',mode=0,once=True,own0=1,lim=1e9); print(pd.DataFrame(R).T.to_string(),round(time.time()-t0))


# %% 본부별 거점 교환 탐색
import multiprocessing as mp
t0=time.time()
for (y,h),p in PKH.items(): p.pop('PK4',None)
nx2={h:int(np.isin(x2,ST[h]).sum()) for h in HQ}; print(nx2, sum(nx2.values()), {h:len(ST[h]) for h in HQ})
def obj(h,rows,b,mu,**k):
    a=d=0.
    for y in ys4: st=S16(PKH[y,h],rows,b=b,**k)[1]; a+=st[4]; d+=st[6]
    return a-mu*d
def search(arg):
    h,b,mu,nm,k=arg; C=np.asarray(ST[h]); f=lambda r: obj(h,np.sort(np.asarray(r)),b,mu,**k); out={}; cur=[]; memo={}
    def F(r):
        z=tuple(sorted(int(v) for v in r))
        if z not in memo: memo[z]=f(z)
        return memo[z]
    for n in range(1,nm+1):
        best=max(((F(cur+[c]),c) for c in C if c not in cur)); cur=cur+[best[1]]; v=best[0]
        while True:
            cand_=[(F(cur[:i]+cur[i+1:]+[c]),i,c) for i in range(n) for c in C if c not in cur]
            if not cand_: break
            z=max(cand_)
            if z[0]<=v+1e-6: break
            v=z[0]; cur=cur[:z[1]]+cur[z[1]+1:]+[z[2]]
        out[n]=(np.sort(np.array(cur)),v)
    return h,out,len(memo)
def joint(b,mu,extra=2,k={}):
    args=sorted([(h,b,mu,min(nx2[h]+extra,len(ST[h])),k) for h in HQ],key=lambda a:-len(ST[a[0]])*a[3])
    with mp.get_context('fork').Pool(2) as P: r=P.map(search,args,chunksize=1)
    return {h:o for h,o,_ in r}, sum(m for *_,m in r)
t1=time.time(); r=search(('제주',bA,bA*90/2,2,{})) if '제주' in ST else None; print('시험',time.time()-t1,r and r[2])
RJ,cnt_=joint(bA,bA*90/2); xj,nj=alloc10({h:RJ[h] for h in HQ}); print('평가',cnt_,round(time.time()-t0)); print(nj)
bJ=lam_(xj); go2('함께 AI',xj,b=bJ); go2('함께 고정',xj,**FX); print(bJ*90, len(set(xj)&set(x2)), '과거 활동',round(Ax(x2,b=bA)),round(Ax(xj,b=bJ)))
print(pd.DataFrame(R).T.to_string(),round(time.time()-t0))


# %% 거점과 배분을 정하는 탐색(나눠 계산)
import tempfile
def pmap(fn,args,tag='pm'):
    """fork로 두 프로세스에 나눠 계산하고 JSON으로 돌려받는다"""
    pid=[]; fs=[f"{tempfile.gettempdir()}/{tag}_{k}.json" for k in range(2)]
    for k in range(2):
        q_=os.fork()
        if q_==0:
            code=1
            try:
                json.dump([(i,fn(a)) for i,a in enumerate(args) if i%2==k],open(fs[k],'w')); code=0
            except BaseException as e: open(fs[k]+'.err','w').write(repr(e))
            finally: os._exit(code)
        pid.append(q_)
    for q_ in pid:
        _,s=os.waitpid(q_,0); assert s==0,(s,[open(f+'.err').read() for f in fs if os.path.exists(f+'.err')])
    r={}; [r.update({i:v for i,v in json.load(open(f))}) for f in fs]; return [r[i] for i in range(len(args))]
def sj(a): h,o,m=search(a); return [h,{str(n):[r.tolist(),v] for n,(r,v) in o.items()},m]
def joint(b,mu,extra=2,k={},nm=None):
    args=sorted([(h,b,mu,min((nx2[h] if nm is None else nm[h])+extra,len(ST[h])),k) for h in HQ],key=lambda a:-len(ST[a[0]])*a[3]**2)
    r=pmap(sj,args); return {h:{int(n):(np.array(v[0]),v[1]) for n,v in o.items()} for h,o,_ in r}, sum(m for *_,m in r)
t0=time.time()
RJ,cnt_=joint(bA,bA*90/2); xj,nj=alloc10({h:RJ[h] for h in HQ}); print('평가',cnt_,round(time.time()-t0)); print(nj)
bJ=lam_(xj); go2('함께 AI',xj,b=bJ); go2('함께 고정',xj,**FX); print(bJ*90, len(set(xj)&set(x2)), '과거 활동',round(Ax(x2,b=bA)),round(Ax(xj,b=bJ)))
print(pd.DataFrame(R).T.to_string(),round(time.time()-t0))


# %% 목적별 거점 탐색과 겹침
t0=time.time()
def obj(h,rows,b,mu,wh=0.,**k):
    a=d=0.
    for y in ys4:
        h_,st=S16(PKH[y,h],rows,b=b,**k); a+=wh*h_+(1-(wh>0))*st[4]; d+=st[6]
    return a-mu*d
def JO(b,mu,k={},extra=6):
    RR,c_=joint(b,mu,k=k,extra=extra); x,n=alloc10({h:RR[h] for h in HQ}); return x,n,RR
SITES={}
xr,nr,Rr=JO(0.,0.,{**FX,'wh':1.}); xa,na,Ra=JO(0.,0.,dict(FX)); xj,nj,RJ=JO(bA,bA*90/2,{})
print('겹침 xr-x2',len(set(xr)&set(x2)),'xa-x2',len(set(xa)&set(x2)),'xa-xr',len(set(xa)&set(xr)),'xj-xa',len(set(xj)&set(xa)),round(time.time()-t0))
print(pd.DataFrame({'x2':nx2,'도달':nr,'활동':na,'함께':nj}).T.to_string())
R={};HT={};AC={}
print([k for k in globals() if k.startswith('x') and isinstance(globals()[k],np.ndarray) and globals()[k].shape==(40,)])


# %% 배치별 비교
t0=time.time(); xs=np.array(PL13['special']); xm=np.array(PL13['mclp']); R={};HT={};AC={}
TG=Hx(xr,**FX); print('예산(4년, 시간)',TG/60, {k:round(Hx(v,**FX)/60) for k,v in dict(x2=x2,xa=xa,xj=xj,xm=xm,xs=xs).items()})
def l3(rows,w=20.,L2=40.): return solve(lambda c_:Hx(rows,mode=3,own0=1,lim=c_,w=w,a1=L2),TG,0.,60.,dec=False,it=16)
def lf(rows): return solve(lambda c_:Hx(rows,**{**FX,'lim':c_}),TG,0.,80.,dec=False,it=16)
LAM={}
for nm,x in dict(특수=xs,기존=xm,도달=xr,활동=xa,함께=xj).items():
    go2(f'{nm} 고정20',x,**FX); L_=lf(x); go2(f'{nm} 고정{L_:.1f}',x,**{**FX,'lim':L_}); l_=l3(x); go2(f'{nm} 2단계{l_:.1f}/20/40',x,mode=3,own0=1,lim=l_,w=20.,a1=40.); bt_=lam_(x,**TB); go2(f'{nm} 표{bt_*90:.2f}',x,b=bt_,**TB); b_=lam_(x); go2(f'{nm} AI{b_*90:.2f}',x,b=b_); LAM[nm]=(L_,l_,bt_,b_)
print(pd.DataFrame(R).T.to_string(),round(time.time()-t0))


# %% λ와 거점을 번갈아 정하기, 총 주행시간 예산(로봇 1대당 하루 20분)
t0=time.time(); DAYS4=sum(366 if y==2024 else 365 for y in ys4); TG=40*20.*DAYS4; print('예산',TG/60,'시간(4년), 2025년',40*20*365/60)
b_=bA; hist=[]
for it_ in range(4):
    x_,n_,RJ=JO(b_,b_*90/2,{}); bn=lam_(x_); act_=Ax(x_,b=bn); hist.append((x_.tolist(),b_*90,bn*90,act_)); print(it_,round(b_*90,3),round(bn*90,3),round(act_),len(set(x_)&set(xj)),round(time.time()-t0))
    if abs(bn-b_)*90<.004: break
    b_=bn
hist.sort(key=lambda z:-z[3]); XJ=np.array(hist[0][0]); print('같은 거점 수', len(set(XJ)&set(xj)), pd.Series(pd.DataFrame({'h':[next(h for h in HQ if j in ST[h]) for j in XJ]}).h.value_counts()).to_dict())
json.dump(dict(XJ=XJ.tolist(),hist=hist),open(V10+'plans14.json','w'))


# %% 방법별 기준 맞춤과 2025년 시험
t0=time.time(); OUT={}; R={};HT={};AC={}
okb=p25['ok'].astype(bool); o5_=L.out.values[p25['i']]; lgm=okb&(o5_>=60); shm=okb&(o5_<60); hq25=hqL[p25['i']]
RL={}   # 규칙별 인자
def fit_rule(rows,kind,tg,**c):
    if kind=='fix': l=solve(lambda z:Hx(rows,**{**FX,'lim':z},**c),tg,0.,150.,dec=False,it=17); return {**FX,'lim':l,**c}
    if kind=='tab': b=lam_(rows,tg,**TB,**c); return {**TB,'b':b,**c}
    if kind=='ai': b=lam_(rows,tg,**c); return {'b':b,**c}
    if kind=='once': b=lam_(rows,tg,once=True,**c); return {'b':b,'once':True,**c}
    if isinstance(kind,tuple): w,L2=kind; l=solve(lambda z:Hx(rows,mode=3,own0=1,lim=z,w=w,a1=L2,**c),tg,0.,60.,dec=False,it=15); return dict(mode=3,own0=1,lim=l,w=w,a1=L2,**c)
def best2(rows,tg,grid,**c):
    z=[]
    for g in grid:
        k=fit_rule(rows,g,tg,**c); 
        if abs(Hx(rows,**k)/tg-1)<.01: z.append((Ax(rows,**k),g,k))
    return max(z,key=lambda q:q[0])
GRD=[(w,L2) for w in (10.,15.,20.,25.,30.,40.) for L2 in (25.,30.,35.,40.,50.,60.,80.)]
def run(nm,rows,k,p=None): go2(nm,rows,p,**k); RL[nm]=k; return R[nm]
XF,nf,_=JO(0.,0.,dict(FX)); print('고정에 맞춘 거점',len(set(XF)&set(XJ)),round(time.time()-t0))
for nm,x in dict(특수=xs,기존=xm,고정거점=XF,제안=XJ).items():
    run(nm+'|고정',x,fit_rule(x,'fix',TG)); run(nm+'|AI',x,fit_rule(x,'ai',TG)); run(nm+'|표',x,fit_rule(x,'tab',TG))
a_,g_,k_=best2(XJ,TG,GRD); print('2단계 가장 좋은 값',g_,k_['lim'],round(a_)); run('제안|2단계',XJ,k_); a2,g2,k2=best2(xm,TG,GRD); run('기존|2단계',xm,k2); print(g2)
run('제안|한번',XJ,fit_rule(XJ,'once',TG)); run('제안|모두',XJ,{**FX,'lim':1e9}); run('제안|고정20',XJ,FX); run('기존|고정20',xm,FX); run('특수|고정20',xs,FX)
print(pd.DataFrame(R).T.to_string(),round(time.time()-t0)); print({k:round(v['b']*90,3) if 'b' in v else round(v['lim'],1) for k,v in RL.items()})


# %% 본부 단위 재표집 신뢰구간과 예산별 비교
t0=time.time(); rgB=np.random.default_rng(8); HB_=np.array(HQ); BI=rgB.integers(0,len(HB_),(6000,len(HB_)))
def sums(v,m=None): 
    v=np.asarray(v,float)*(1 if m is None else m); return np.array([v[hq25==h].sum() for h in HB_])
def cir(a,b,m):   # 도달률 차이(%p), 본부 재표집
    d=sums(HT[a].astype(float)-HT[b],m); n=sums(m); z=100*d[BI].sum(1)/n[BI].sum(1); return [round(100*d.sum()/n.sum(),1),*[round(float(x),1) for x in np.percentile(z,[2.5,97.5])]]
def ciw(a,b):    # 활동시간 비(증가율 %), 본부 재표집
    x,y=sums(AC[a]),sums(AC[b]); z=100*(x[BI].sum(1)/y[BI].sum(1)-1); return [round(100*(x.sum()/y.sum()-1),1),*[round(float(v),1) for v in np.percentile(z,[2.5,97.5])]]
CI={}
for a,b in (('제안|AI','제안|고정'),('제안|AI','제안|2단계'),('제안|AI','제안|표'),('제안|AI','제안|한번'),('제안|AI','기존|고정'),('제안|고정','기존|고정'),('제안|AI','기존|AI'),('기존|AI','기존|고정'),('기존|AI','기존|표'),('제안|고정','특수|고정'),('기존|고정','특수|고정'),('고정거점|AI','제안|AI'),('제안|표','제안|고정'),('제안|2단계','제안|고정'),('제안|AI','고정거점|고정')):
    CI[a+' - '+b]=dict(활동=ciw(a,b),전체=cir(a,b,okb),긴=cir(a,b,lgm),짧은=cir(a,b,shm)); print(a,'-',b,CI[a+' - '+b])
# 본부별
HQE={}
for b in ('제안|고정','기존|고정'):
    HQE[b]=pd.DataFrame({'활동AI':sums(AC['제안|AI'])/60,'활동'+b[:2]:sums(AC[b])/60,'전체차':100*(sums(HT['제안|AI'],okb)-sums(HT[b],okb))/sums(okb),'긴차':100*(sums(HT['제안|AI'],lgm)-sums(HT[b],lgm))/sums(lgm)},index=HB_).round(1); print(b,HQE[b].to_string())
use=L['장소중분류'].values[p25['i']]; USE={}
for u in pd.Series(use[okb]).value_counts().head(9).index:
    m=okb&(use==u); USE[u]=(int(m.sum()),round(AC['제안|고정'][m].sum()/60),round(AC['제안|AI'][m].sum()/60),round(100*HT['제안|고정'][m].mean(),1),round(100*HT['제안|AI'][m].mean(),1))
print(USE); print(round(time.time()-t0))
# 예산 곡선
BG={}; b2=(15.,35.) if False else (20.,50.)
for mn in (5,10,15,20,25,30,35,40):
    tg=40.*mn*DAYS4; r={}
    for kind,nm in (('fix','고정'),(b2,'2단계'),('tab','표'),('once','한번'),('ai','AI')): k=fit_rule(XJ,kind,tg); run(f'_{nm}{mn}',XJ,k); r[nm]=dict(R[f'_{nm}{mn}'],기준=float(k['b']*90 if 'b' in k else k['lim']))
    BG[mn]=r; print(mn,{k:(v['주행'],v['활동'],v['전체'],v['긴'],round(v['기준'],2)) for k,v in r.items()},round(time.time()-t0),flush=True)


# %% 2단계 규칙의 예산별 결과, 로봇 성능과 조건 변화
t0=time.time()
for mn in (5,10,15,20,25,30,35,40):
    tg=40.*mn*DAYS4; z=best2(XJ,tg,GRD); 
    if mn==20: z=(None,(20.,50.),RL['제안|2단계'])
    run(f'_2단계{mn}',XJ,z[2]); BG[mn]['2단계']=dict(R[f'_2단계{mn}'],기준=float(z[2]['lim']),w=z[1][0],l2=z[1][1]); print(mn,z[1],round(z[2]['lim'],1),{k:BG[mn]['2단계'][k] for k in('주행','활동','전체','긴')},round(time.time()-t0),flush=True)
SV={}
def sv2(nm,**c):
    a=run('S|고정|'+nm,XJ,fit_rule(XJ,'fix',TG,**c)); b=run('S|AI|'+nm,XJ,fit_rule(XJ,'ai',TG,**c)); SV[nm]=dict(고정=a,AI=b,CI=ciw('S|AI|'+nm,'S|고정|'+nm),CI긴=cir('S|AI|'+nm,'S|고정|'+nm,lgm)); print(nm,'|',a['주행'],b['주행'],'|',a['활동'],b['활동'],SV[nm]['CI'],'|',a['긴'],b['긴'],'|',a['전체'],b['전체'],round(time.time()-t0),flush=True)
for nm,c in (('기준',{}),('세팅3',dict(q=3)),('세팅10',dict(q=10)),('계단0.2',dict(v=.2)),('계단0.4',dict(v=.4)),('배터리60',dict(cap=60.)),('배터리120',dict(cap=120.)),('배터리180',dict(cap=180.)),('교체',dict(rest=0)),('주행1.5',dict(f=1.5)),('지연5',dict(lag=5)),('성능모두',dict(q=3,v=.4,cap=180.,rest=0))): sv2(nm,**c)


# %% 2단계 규칙을 예산마다 다시 고르기
t0=time.time(); GR2=[(w,L2) for w in (20.,30.,45.,60.,90.) for L2 in (15.,20.,25.,30.,40.,50.,60.,80.)]
for mn in (5,10,15,20,25,30,35,40):
    tg=40.*mn*DAYS4
    if mn==20: z=(None,(20.,50.),RL['제안|2단계'])
    else:
        try: z=best2(XJ,tg,GR2)
        except ValueError: BG[mn]['2단계']=None; print(mn,'맞출 수 없음'); continue
    run(f'_2단계{mn}',XJ,z[2]); BG[mn]['2단계']=dict(R[f'_2단계{mn}'],기준=float(z[2]['lim']),w=z[1][0],l2=z[1][1]); print(mn,z[1],round(z[2]['lim'],1),{k:float(BG[mn]['2단계'][k]) for k in('주행','활동','전체','긴')},round(time.time()-t0),flush=True)
SV={}
def sv2(nm,**c):
    a=run('S|고정|'+nm,XJ,fit_rule(XJ,'fix',TG,**c)); b=run('S|AI|'+nm,XJ,fit_rule(XJ,'ai',TG,**c)); SV[nm]=dict(고정=a,AI=b,CI=ciw('S|AI|'+nm,'S|고정|'+nm),CI긴=cir('S|AI|'+nm,'S|고정|'+nm,lgm)); print(nm,'|',a['주행'],b['주행'],'|',a['활동'],b['활동'],[float(v) for v in SV[nm]['CI']],'|',float(a['긴']),float(b['긴']),'|',float(a['전체']),float(b['전체']),round(time.time()-t0),flush=True)
for nm,c in (('기준',{}),('세팅3',dict(q=3)),('세팅10',dict(q=10)),('계단0.2',dict(v=.2)),('계단0.4',dict(v=.4)),('배터리60',dict(cap=60.)),('배터리120',dict(cap=120.)),('배터리180',dict(cap=180.)),('교체',dict(rest=0)),('주행1.5',dict(f=1.5)),('지연5',dict(lag=5)),('성능모두',dict(q=3,v=.4,cap=180.,rest=0))): sv2(nm,**c)


# %% 용도별 가중(공동주택 기준 조정)
t0=time.time(); use_all=L['장소중분류'].values; apt=use_all=='공동주택'; res=np.isin(use_all,['공동주택','단독주택'])
def wt(mask,w): return np.where(mask,w,1.)
WTR={}
def lamw(rows,W,tg,**k):
    f=lambda c_: sum(S16(BY[y],rows,b=c_/W[BY[y]['i']],**k)[1][6] for y in ys4); return solve(f,tg,0.,.4,it=17)
for nm,mask in (('공동주택',apt),('주택 전체',res)):
    for w in (1.5,2.,3.,4.):
        W_=wt(mask,w); c_=lamw(XJ,W_,TG); run(f'W|{nm}|{w}',XJ,{'b':c_/W_[p25['i']]}); m=okb&mask[p25['i']]; a_=okb&apt[p25['i']]
        WTR[f'{nm}|{w}']=dict(R[f'W|{nm}|{w}'],lam=c_*90,대상=100*HT[f'W|{nm}|{w}'][m].mean(),공동=100*HT[f'W|{nm}|{w}'][a_].mean(),대상고정=100*HT['제안|고정'][m].mean(),대상활동=AC[f'W|{nm}|{w}'][m].sum()/60,대상활동고정=AC['제안|고정'][m].sum()/60); z=WTR[f'{nm}|{w}']; print(nm,w,round(c_*90,3),{k:round(float(z[k]),1) for k in('주행','활동','전체','긴','짧은','대상','대상고정','공동','대상활동','대상활동고정')},round(time.time()-t0),flush=True)


# %% 다른 해 시험
t0=time.time()
for f_n in ('clr','setLQ'):
    j=[s for s in _src if f'def {f_n}' in s or f'{f_n}=lambda' in s]; k=j[-1].index(f_n+'=lambda') if f'{f_n}=lambda' in j[-1] else j[-1].index('def '+f_n); print(j[-1][k:k+420],'\n--')
if 'YC' not in globals(): YC=pickle.load(open(CK+'YC.pkl','rb'))
def wipe():
    clr()
    for p in list(BY.values())+list(PKH.values()):
        for k in [k for k in p if k in('PK4','P04','P14') or (isinstance(k,tuple) and k and k[0]=='Q')]: p.pop(k,None)
P0s,LMs,TGs,ys0=P0,dict(LM),TG,list(ys4); YR14={}
for y in ys0:
    oth=[k for k in ys0 if k!=y]; Pn=P0s.copy(); ix=np.isin(yrs,oth); Pn[ix]=YC[y][0]; lm=dict(LMs)
    for k in oth: lm[k]=(LMs[k][0],LMs[k][1],YC[y][1][k])
    P0=Pn; setLQ(lm); wipe(); ys4=oth; DD=sum(366 if v==2024 else 365 for v in oth); TG=40*20.*DD; b_=.76/90; xo=None
    for _ in range(4):
        xn,nn,_r=JO(b_,b_*90/2,{}); b_=lam_(xn); 
        if xo is not None and set(xo)==set(xn): break
        xo=xn
    kF,kA=fit_rule(xn,'fix',TG),fit_rule(xn,'ai',TG); p=BY[y]; a=met(p,S16(p,xn,full=True,**kF))[0]; b=met(p,S16(p,xn,full=True,**kA))[0]; k2_=fit_rule(xn,'tab',TG); c=met(p,S16(p,xn,full=True,**k2_))[0]
    YR14[y]=dict(고정=a,AI=b,표=c,lam=b_*90); print(y,round(b_*90,3),len(set(xn)&set(XJ)),{n:(m['주행'],m['활동'],float(m['전체']),float(m['긴']),float(m['짧은'])) for n,m in (('고정',a),('표',c),('AI',b))},round(100*(b['활동']/a['활동']-1),1),round(time.time()-t0),flush=True)
P0=P0s; LM=LMs; setLQ(LM); wipe(); ys4=ys0; TG=TGs; print('복구',met(p25,S16(p25,XJ,full=True,**RL['제안|AI']))[0])


# %% 시뮬레이터 자료 내보내기
t0=time.time(); A14='/home/claude/kspaiw27/앱v13/'; APP=A14; nw=XJ
qz=lambda P:np.clip(np.round(P*8000),0,8000)/8000; P0q=P0.copy(); P0q[i5]=qz(P0[i5]); LQq=qz(LQ)
PX=dict(new=XJ,mclp=xm,special=xs,all=ALL); LAM={k:{} for k in('ai','once','fix','two')}; f5=lambda v:float('%.6g'%v); BUD_=(5,10,15,20,25,30,35,40)
for k,x in PX.items():
    for md in LAM: LAM[md][k]={}
    for mn in BUD_:
        tg=40.*mn*DAYS4; z=BG[mn]['2단계']; w,l2=((90.,15.) if z is None else (z['w'],z['l2'])); a,o,fx_=fit_rule(x,'ai',tg),fit_rule(x,'once',tg),fit_rule(x,'fix',tg); tw=fit_rule(x,(w,l2),tg)
        LAM['ai'][k][str(mn)]=f5(a['b']*90); LAM['once'][k][str(mn)]=f5(o['b']*90); LAM['fix'][k][str(mn)]=f5(fx_['lim']); LAM['two'][k][str(mn)]=[f5(tw['lim']),int(w),int(l2)]
    print(k,round(time.time()-t0),{m:LAM[m][k]['20'] for m in LAM},flush=True)
# 대표 화재
rA=S16(p25,XJ,full=True,**RL['제안|AI']); rF=S16(p25,XJ,full=True,**RL['제안|고정']); hu,hf=HT['제안|AI'],HT['제안|고정']; wA,wF=rA[4]>=0,rF[4]>=0; WtA=rA[5]; dA=rA[2]-WtA; dF=rF[2]-rF[5]; re_=wA&(WtA>p25['dp']+.01)
okc=np.isfinite(ctl[i5])&(ctl[i5]>0)&(ctl[i5]<o_all[i5]); fuv=num(q5['건물층수(지상)']).fillna(0).values; ffv=num(q5['발화층']).fillna(0).values; o5=o_all[i5]; base=okb&known[i5]&np.isfinite(num(q5['바닥면적(제곱미터)']).values)&(fuv>=1)&(ffv!=0)&(ffv<=fuv)
print('이전 대표 화재',[(f,bool(hf[f]),bool(hu[f]),bool(re_[f]),round(float(dA[f]),1) if wA[f] else None,int(o5[f]),round(AC['제안|AI'][f])) for f in (6153,4011,22582,82,13788,5504)])
sel=[(base&hu&~hf&~re_&(dA>25)&(o5>=90)&(o5<240)&okc,120),(base&hu&re_&~wF&(o5>=80)&(o5<240)&(rA[3]-p25['cr']>=9)&okc&(ctl[i5]>rA[3]),110),(base&~wA&wF&~hf&(o5>=20)&(o5<45)&okc,28),(base&hu&(fuv>=15)&(ffv>=5)&(o5>=40)&(o5<150),60),(base&hu&(ffv<0)&(o5>=40)&(o5<200),70),(base&hf&~hu&(o5>=30)&(o5<100),45)]
fe=[]
for m_,c in sel:
    j=np.where(m_)[0]; j=sorted([x for x in j if x not in fe],key=lambda x:abs(o5[x]-c)); print(len(j),[(int(x),int(o5[x]),use[x],round(float(dA[x]),1) if wA[x] else None) for x in j[:4]]); fe+=[int(j[0])] if j else []
print(fe)


# %% 결과 표 저장(out14.json)
t0=time.time(); sh_=lambda h:{'서울소방재난본부':'서울','경기재난안전본부':'경기남부','경기북부소방재난본부':'경기북부','경상소방본부':'경북'}.get(h,h[:4] if h.startswith('전남광주') else h[:2])
def sk3(v):
    if isinstance(v,dict): return {str(k):sk3(x) for k,x in v.items()}
    if isinstance(v,(list,tuple,np.ndarray)): return [sk3(x) for x in v]
    if isinstance(v,(np.floating,float)): return round(float(v),4)
    if isinstance(v,(np.integer,np.bool_)): return int(v)
    return v
cnt=lambda x:{sh_(h):int(np.isin(x,ST[h]).sum()) for h in HQ}; cF,cJ=cnt(XF),cnt(XJ); a4=WTR['공동주택|4.0']
O14=dict(표={k:v for k,v in R.items() if k[0] not in '_SW'},CI=CI,조건=SV,해별=YR14,용도별=USE,예산=BG,거점=dict(다름=40-len(set(XF)&set(XJ)),고정맞춤=cF,제안=cJ,서울=[cF['서울'],cJ['서울']],경북=[cF['경북'],cJ['경북']]),공동주택=dict(w=4,**{k:a4[k] for k in('공동','활동','전체','긴','짧은','주행','lam','대상고정')}),
 본부별=dict(활동={sh_(h):[HQE['제안|고정'].iloc[i,1],HQE['제안|고정'].iloc[i,0]] for i,h in enumerate(HB_)},전체={sh_(h):HQE['제안|고정'].iloc[i,2] for i,h in enumerate(HB_)},긴={sh_(h):HQE['제안|고정'].iloc[i,3] for i,h in enumerate(HB_)}),
 기준=dict(특수=RL['특수|고정']['lim'],기존=RL['기존|고정']['lim'],제안=RL['제안|고정']['lim'],w=int(RL['제안|2단계']['w']),l2=int(RL['제안|2단계']['a1']),lim2=RL['제안|2단계']['lim']),AUC=dict(신고=.735,현장=.803),lam=LAM,주거가중={k:{q:v[q] for q in('활동','전체','긴','대상','대상고정','공동')} for k,v in WTR.items()},고정거점CI=ciw('제안|AI','고정거점|AI'))
O14['조건최소']=int(np.floor(min(100*(SV[k]['AI']['활동']/SV[k]['고정']['활동']-1) for k in('세팅10','주행1.5','지연5')))); O14=sk3(O14)
for k in ('해별','예산'): print(k,{q:({m:(v[m]['활동'],v[m]['긴']) for m in v if isinstance(v[m],dict)}) for q,v in O14[k].items()})
json.dump(O14,open(V10+'out14.json','w'),ensure_ascii=False,indent=0); json.dump({k:[int(x) for x in v] for k,v in dict(new=XJ,mclp=xm,special=xs,fixopt=XF).items()},open(V10+'plans14.json','w')); print(O14['거점'],O14['기준'],O14['조건최소'],O14['고정거점CI'])
d_=json.loads(open('/home/claude/kspaiw27/앱v12/data10.js').read()[len('window.D='):]); d_['plan']={k:[int(x) for x in v] for k,v in PX.items()}; d_['lam']=LAM; d_['feat']=fe; assert d_['b']['h'][:len(ALL)]==[list(HQ).index(next(h for h in HQ if j in ST[h])) for j in range(len(ALL))]
W_,A_t,E_t=rA[4],rA[2],rA[3]; tt=np.asarray(d_['ev']['t'],float); ev_=[]; oc=np.clip(o5,0,2880)
for x in np.where(W_>=0)[0]: s_=tt[x]+rA[5][x]; ev_+=[(s_,1),(s_+(max(min(oc[x],E_t[x]+90)-rA[5][x],1)),-1)]
ev_.sort(); cc=np.cumsum([a[1] for a in ev_]); k_=int(np.argmax(cc)); jt=int(ev_[k_][0]); dt_=pd.Timestamp('2025-01-01')+pd.Timedelta(minutes=jt); d_['jump'][0]=dict(s=f'로봇이 가장 많이 나간 때, {dt_.month}월 {dt_.day}일',t=jt); d_['start']=jt-30; print('동시에 나간 로봇',int(cc.max()),d_['jump'][0])
open(A14+'data10.js','w').write('window.D='+json.dumps(d_,ensure_ascii=False,separators=(',',':')))
chk={}
def cq(k,r,**kw): h,s=S16(p25,r,Pa=None,LQm=LQq,**kw); chk[k]=[int(h),int(s[2]),int(s[0]),int(s[1]),round(s[6]/60,1),round(s[4]/60,1)]
P0b=P0; P0=P0q; p25.pop('PK4',None); FX0=dict(mode=0,once=True,own0=1)
for k,x in PX.items():
    L_=lambda m,b='20':LAM[m][k][b]; cq(k+'|ai|20',x,b=L_('ai')/90); cq(k+'|once|20',x,b=L_('once')/90,once=True); cq(k+'|fix|20',x,**{**FX0,'lim':L_('fix')}); z=L_('two'); cq(k+'|two|20',x,mode=3,own0=1,lim=z[0],w=float(z[1]),a1=float(z[2])); cq(k+'|all|0',x,**{**FX0,'lim':1e9})
k='new'
for l in ('5','10','30','40'): cq(f'new|ai|{l}',XJ,b=LAM['ai'][k][l]/90); cq(f'new|fix|{l}',XJ,**{**FX0,'lim':LAM['fix'][k][l]}); z=LAM['two'][k][l]; cq(f'new|two|{l}',XJ,mode=3,own0=1,lim=z[0],w=float(z[1]),a1=float(z[2]))
b2=LAM['ai'][k]['20']/90; cq('new|ai|20|v1',XJ,b=b2,q=3,lag=4,rest=0,f=1.2); cq('new|ai|20|v2',XJ,b=b2*60/90,v=.4,cap=60.); cq('new|ai|20|v3',XJ,b=b2/2,cap=180.); P0=P0b; p25.pop('PK4',None)
json.dump(chk,open(A14+'check.json','w')); print(chk)
need=set()
for k,x in PX.items():
    if k=='all': continue
    for r_ in (S16(p25,x,b=LAM['ai'][k]['20']/90,full=True),S16(p25,x,b=LAM['once'][k]['20']/90,once=True,full=True),S16(p25,x,full=True,**{**FX0,'lim':LAM['fix'][k]['20']}),S16(p25,x,full=True,mode=3,own0=1,lim=LAM['two'][k]['20'][0],w=float(LAM['two'][k]['20'][1]),a1=float(LAM['two'][k]['20'][2]))):
        j=np.where(r_[4]>=0)[0]; need|={(int(x[r_[4][q]]),int(p25['g'][q])) for q in j}
json.dump(sorted(need),open(V10+'pairs14.json','w')); rt=json.load(open(V10+'routes.json')); print('경로 쌍',len(need),'새로 필요한 쌍',sum(f'{b}_{g}' not in rt for b,g in need),round(time.time()-t0))


# %% 도로 경로 저장
rt=json.load(open(V10+'routes.json')); gi_={int(g):k for k,g in enumerate(np.unique(p25['g']))}; pr_=json.load(open(V10+'pairs14.json'))
RO={f'{b}_{gi_[g]}':rt[f'{b}_{g}'] for b,g in pr_ if f'{b}_{g}' in rt}; print(len(pr_),len(RO))
old=json.loads(open('/home/claude/kspaiw27/앱v12/routes10.js').read()[len('window.ROUTES='):].rstrip().rstrip(';')); sm=[k for k in old if k in RO]; print('겹치는 키',len(sm),'같은 모양',sum(old[k]==RO[k] for k in sm))
open(A14+'routes10.js','w').write('window.ROUTES='+json.dumps(RO,ensure_ascii=False,separators=(',',':'))); print(os.path.getsize(A14+'routes10.js')//1024,'KB')
O14['AUC']=dict(신고=.7352,현장=.8031); O14['공동주택']['공동']=round(O14['공동주택']['공동'],1); O14['예시']=''; json.dump(O14,open(V10+'out14.json','w'),ensure_ascii=False,indent=0)
j=[s for s in _src if 'def draw56' in s]; print(len(j)); 
try: print(inspect.getsource(draw56))
except Exception as e: print(e)


# %% 논문 그림의 예시 화재
# 예시 화재의 예상 활동시간: 공개 스크립트(calc14/auc14.py)의 값과 같은 식
i_=8884; D_=json.loads(open(A14+'data10.js').read()[len('window.D='):]); wA_,tA_=float(rA[2][i_]-rA[5][i_]),float(rA[5][i_]); up=wA_+5+float(p25['IND'][i_])/.1; need_=LAM['ai']['new']['20']*wA_
kmax=int((LG[i5[i_]]>=0).sum()); T_=[float(p25['dp'][i_])]; E_=[]
g_h=lambda f:sum(5*(f(up+10*u)+f(up+10*(u+1))) for u in range(9))
E_.append(g_h(lambda h:float(np.interp(np.log(max(T_[0]+h,7)),np.log(G_),P0[i5[i_]]))))
for k in range(1,16):
    r_=LG[i5[i_],k]
    if r_<0: break
    T_.append(float(p25['cr'][i_])+5*k); E_.append(g_h(lambda h:float(np.interp(np.log(h),LHZ,LQ[r_]))))
T_,E_=np.array(T_),np.array(E_); print('편도',round(wA_,1),'필요',round(need_,1),'출동',tA_,'도달',round(rA[3][i_],1),'활동',round(AC['제안|AI'][i_],1),'완진',o5[i_]); print(np.round(T_).tolist(),np.round(E_,1).tolist())
print({m:[round(BG[m][k]['활동']) if BG[m][k] else None for k in('고정','2단계','AI')] for m in BG}); gain={k:100*(SV[k]['고정']['활동']/SV['기준']['고정']['활동']-1) for k in('세팅3','계단0.4','교체','배터리180')}; gain['AI']=100*(SV['기준']['AI']['활동']/SV['기준']['고정']['활동']-1); print({k:round(v,1) for k,v in gain.items()}); print(FW,FH,pw,h1,hh,bt,ht,m1.size if hasattr(m1,'size') else m1.shape)


# %% 배터리 2배와 AI 출동 판단의 차이
k_=fit_rule(XJ,'fix',TG,cap=180.); r_=run('_B180고정',XJ,k_); print(k_['lim'],r_['활동'],r_['주행']); z_=ciw('제안|AI','_B180고정'); print('AI 대 배터리2배',z_)
k4=fit_rule(XJ,'fix',TG,cap=180.,ui=0,v=.4,rest=20) if False else None
b_=[100*(BG[x]['AI']['활동']/BG[x]['고정']['활동']-1) for x in xb if x>=10]; print([round(x,1) for x in b_])
O14['AI대배터리2배']=z_; O14['예시']=dict(편도=round(wA_,1),필요=round(need_,1),첫=round(float(E_[0]),1),출동=int(T_[4]),예상=round(float(E_[4]),1),도달=round(float(rA[3][i_]),1),활동=round(float(AC['제안|AI'][i_]),1),완진=float(o5[i_]))
O14['성능모두']=dict(고정=round(g_of('성능모두','고정'),1),AI=round(g_of('성능모두','AI'),1)); json.dump(O14,open(V10+'/out14.json','w') if os.path.isdir(V10) else open('/home/claude/kspaiw27/데이터/v10/out14.json','w'),ensure_ascii=False,indent=1); print(O14['예시'],O14['성능모두'],V10)


# %% 논문 그림 1
def draw57(out):
    fig=plt.figure(figsize=(FW,FH),dpi=400); pw_=1.74
    mp=Image.open('/tmp/s_map14.png').convert('RGB').crop((640,212,2000,986)); a1=fig.add_axes([0,.075+.72/FH,pw_/FW,h1/FH]); a1.imshow(mp,aspect='auto'); a1.axis('off')
    sc=Image.open('/tmp/t_8884_7_50_auto.png').convert('RGB').crop((0,289,1280,804)); a2=fig.add_axes([0,.075,pw_/FW,.70/FH]); a2.imshow(sc,aspect='auto'); a2.axis('off')
    tt=lambda x,s:fig.text(x,.99,s,ha='left',va='top',fontsize=8)
    tt(.0,'(a) 4D simulator'); tt(.292,'(b) One factory fire'); tt(.545,'(c) Same driving time'); tt(.785,'(d) Gain over fixed')
    b=fig.add_axes([.332,bt,.178,ht]); b.axhline(need_,color='#111',lw=.8,ls=(0,(1,1.4))); m_=T_<=79
    b.plot(T_[m_],E_[m_],'-',color=Bl,lw=1.6); b.plot(T_[m_][:4],E_[m_][:4],'o',ms=2.8,color='white',mec=Bl,mew=.8,zorder=4); b.plot([T_[4]],[E_[4]],'o',ms=5,color=Bl,mec='white',mew=.6,zorder=5)
    b.set_xlim(-2,82); b.set_ylim(0,66); b.set_xticks([0,20,40,60,80]); b.set_yticks([0,20,40,60]); b.set_xlabel('Minutes after call',fontsize=7.5,labelpad=1.5); b.set_ylabel('Working time (min)',fontsize=7.5,labelpad=1); deco(b)
    b.text(21,38.5,'sent',fontsize=7,color=Bl,ha='right'); b.text(81,need_-1.8,'needed for\nthis drive',fontsize=7,color='#111',ha='right',va='top',linespacing=1.05); b.text(81,46.5,'expected',fontsize=7,color=Bl,ha='right',va='top')
    c=fig.add_axes([.588,bt,.160,ht]); xs_=[x for x in xb if x>=10]
    c.plot(xs_,[BG[x]['고정']['활동']/1000 for x in xs_],'s--',ms=2.8,color='#444',lw=1.2); c.plot(xs_,[BG[x]['2단계']['활동']/1000 for x in xs_],'^:',ms=3,color='#8a8f94',lw=1.2); c.plot(xs_,[BG[x]['AI']['활동']/1000 for x in xs_],'o-',ms=3,color=Bl,lw=1.6)
    c.set_xlim(8,42); c.set_ylim(1.5,4.7); c.set_xticks([10,20,30,40]); c.set_yticks([2,3,4]); c.set_xlabel('Driving (min/robot/day)',fontsize=7.5,labelpad=1.5); c.set_ylabel('Working (1,000 h/yr)',fontsize=7.5,labelpad=2); deco(c)
    c.text(10.5,3.42,'AI',fontsize=7,color=Bl,ha='left',va='bottom')
    for y0,mk,ls,cl_,nm in ((2.25,'^',':','#6b7075','two-step'),(1.80,'s','--','#444','fixed range')): c.plot([19.6,23.8],[y0]*2,ls=ls,marker=mk,ms=2.8,color=cl_ if mk=='s' else '#8a8f94',lw=1.2); c.text(25,y0,nm,fontsize=7,va='center',color=cl_)
    d=fig.add_axes([.868,bt,.090,ht])
    for r,(nm,v) in enumerate(bars):
        ai=nm.startswith('AI'); d.barh(r,v,height=.62,color=Bl if ai else '#c3c9cd'); d.text(v+1.2,r,f'{v:.1f}',fontsize=7,va='center',color=Bl if ai else '#333')
    d.set_yticks(range(len(bars)),[n_ for n_,_ in bars]); d.set_ylim(-.6,5.6); d.set_xlim(0,48); d.set_xticks([0,20,40]); d.set_xlabel('Working hours (%)',fontsize=7.5,labelpad=1.5); deco(d); d.tick_params(axis='y',length=0,labelsize=7)
    for f in out: fig.savefig(f)
    return fig
# Shows: Dispatch decision and gain: simulator images and three charts; expected working time against minutes after call, working hours against driving minutes per robot, and gain over the fixed range. AI dispatch gains 29.5%.
# Changed: the second rule is named two-step, as in the table.
# Methods:
# 1. Fires of 2021-2024 train the models, choose the 40 bases and set the thresholds; fires of 2025 test them.
# 2. Panel a shows the simulator's map with the 40 bases and a drawn scene of the example fire.
# 3. Panel b gives the working time expected if the robot left at each decision, with the time this drive requires.
# 4. Panel c compares three dispatch rules, each held to the same driving time.
# 5. Panel d changes one robot property at a time under the fixed range, then all four, beside AI dispatch alone.
fig=draw57(['fig1_v57.png',O57]); check_figure(fig,'fig1_v57.png',6.7,6.9); plt.close(fig)
