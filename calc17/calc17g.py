"""다섯 해를 합친 비교와 논문·화면에 쓰는 값(out17.json)"""
t0=time.time()
for nm,k in (('고정','Z고정'),('식','Z식'),('표','Z표'),('2단계','Z2단계'),('기존고정','C고정'),('기존식','C식')): keep(2025,nm,G[k])
YA=sorted(YI); cat=lambda f:np.concatenate([f(y) for y in YA]); WKA=np.concatenate([YI[y]['wk']+100*k for k,y in enumerate(YA)]); uw,WX=np.unique(WKA,return_inverse=True); HXA=cat(lambda y:YI[y]['hq']); OKA=cat(lambda y:YI[y]['ok']); CLA=cat(lambda y:YI[y]['cl']); CSA=cat(lambda y:YI[y]['cas']); BWA=np.random.default_rng(9).integers(0,len(uw),(3000,len(uw)))
def twoA(v,w,m=None,ratio=True):
    m=OKA if m is None else m; out=[]
    for ix,n_,B in ((HXA,len(HB_),BI),(WX,len(uw),BWA)):
        a,b,c=(np.bincount(ix[m],x[m].astype(float),n_) for x in(v,w,np.ones(len(v)))); s=lambda x:x[B].sum(1); q=100*(s(a)/s(b)-1) if ratio else 100*(s(a)-s(b))/s(c); p=100*(a.sum()/b.sum()-1) if ratio else 100*(a.sum()-b.sum())/c.sum(); out.append([round(float(x),2) for x in np.percentile(q,[2.5,97.5])])
    return [round(float(p),2),*out]
FA5={(n,k):cat(lambda y:PF[y,n][k]) for n in('고정','식','표','2단계','기존고정','기존식') for k in('act','hit','lag')}; P5={}
aptc=OKA&(CLA==0)&CSA; print('다섯 해 공동주택 인명피해 화재',int(aptc.sum()),'계산 화재',int(OKA.sum()))
for a,b in (('식','고정'),('식','표'),('식','2단계'),('고정','기존고정'),('식','기존고정'),('식','기존식')):
    P5[f'{a} - {b}']=dict(활동=twoA(FA5[a,'act'],FA5[b,'act']),d20=twoA(FA5[a,'lag']<=20,FA5[b,'lag']<=20,None,False),d30=twoA(FA5[a,'lag']<=30,FA5[b,'lag']<=30,None,False),완진전=twoA(FA5[a,'hit'],FA5[b,'hit'],None,False),공동=twoA(FA5[a,'hit'],FA5[b,'hit'],OKA&(CLA==0),False),공동인명30=twoA(FA5[a,'lag']<=30,FA5[b,'lag']<=30,aptc,False),공동인명=twoA(FA5[a,'hit'],FA5[b,'hit'],aptc,False)); print(a,'-',b,P5[f'{a} - {b}'],flush=True)
YY={y:{f'{a} - {b}':[round(float(100*(PF[y,a]['act'].sum()/PF[y,b]['act'].sum()-1)),1),round(float(100*((PF[y,a]['lag']<=20)[YI[y]['ok']].mean()-(PF[y,b]['lag']<=20)[YI[y]['ok']].mean())),2),round(float(100*((PF[y,a]['lag']<=30)[YI[y]['ok']].mean()-(PF[y,b]['lag']<=30)[YI[y]['ok']].mean())),2)] for a,b in (('식','고정'),('식','표'),('식','2단계'),('고정','기존고정'),('식','기존고정'))} for y in YA}; print(YY)
hs=lambda f:np.bincount(HX,f['act'],len(HB_)); inc=100*(hs(G['Z식'])/hs(G['Z고정'])-1); print('본부별 증가',{sh_(h):round(float(v),1) for h,v in zip(HB_,inc)},int((inc>0).sum()))
SA={k:{n:dict(d20=float(100*(G[n]['lag'][m]<=20).mean()),d30=float(100*(G[n]['lag'][m]<=30).mean()),완진전=float(100*G[n]['hit'][m].mean())) for n in('C고정','Z고정','Z식','Z2단계','Z표')} for k,m in SETS.items()}
CMP={f'{a} - {b}':cmp21(G[a],G[b]) for a,b in (('Z식','Z고정'),('Z식','C고정'),('Z고정','C고정'),('Z식','C식'),('Z식','Z2단계'),('Z2단계','Z고정'),('Z식','Z표'),('Z표','Z고정'),('Z식','Z한번'),('Z고정','S고정'),('Z식','S고정'))}; CMPS={k:{f'{a} - {b}':cmp21(G[a],G[b],m) for a,b in (('Z식','Z고정'),('Z식','C고정'))} for k,m in SETS.items()}; CMPS['긴']={'Z식 - Z고정':cmp21(G['Z식'],G['Z고정'],lgm),'Z식 - C고정':cmp21(G['Z식'],G['C고정'],lgm)}
# 초진 전 활동
xc=np.where(np.isfinite(ctl[i5])&(ctl[i5]>0),ctl[i5],-1.); 
def pre(f): e=np.clip(o_all[i5],0,2880); en=f['lag']+p25['cr']; return np.where(f['hit'],np.clip(np.minimum(np.minimum(e,xc),en+90)-en,0,None),0)
PRE={f'{a} - {b}':two(pre(G[a]),pre(G[b])) for a,b in(('Z식','Z고정'),('Z식','C고정'))}; print('초진 전 활동',PRE)
LAMZ={sh_(h):oZ[h]['b']*90 for h in HQ}; MID=np.array([UN[u] for u in U_]) if 'U_' in globals() else None
O17=dict(표={n:rowT(G[n]) for n in('S고정','C고정','C식','Z고정','Z2단계','Z한번','Z표','Z식')},비교=CMP,부분비교=CMPS,부분=SA,초진전=PRE,조건=S17['조건'],예산=S17['예산'],완전정보=S17['완전정보'],늦은출동=S17['늦은출동'],다섯해=P5,해별=YY,곡선=FR17,본부별={sh_(h):round(float(v),1) for h,v in zip(HB_,inc)},승수=dict(식=kZ,표=kZt,훈련=gZ),lam=LAMZ,거점lam=lZ/2,한도=dict(Z=rZ['lim'],C=rC['lim'],S=rS['lim']),대수={sh_(h):int(np.isin(XZ,ST[h]).sum()) for h in HQ},겹침=dict(covering=len(set(XZ)&set(xm))),건수={k:int(m.sum()) for k,m in SETS.items()},다섯해건=dict(전체=int(OKA.sum()),공동인명=int(aptc.sum())),메타={str(y):v for y,v in META17.items()},기대=None)
def sk(v):
    if isinstance(v,dict): return {str(a):sk(b) for a,b in v.items()}
    if isinstance(v,(list,tuple,np.ndarray)): return [sk(a) for a in v]
    if isinstance(v,(np.bool_,bool)): return bool(v)
    if isinstance(v,(np.integer,int)): return int(v)
    if isinstance(v,(np.floating,float)): return round(float(v),4)
    return v
json.dump(sk(O17),open(V10+'out17.json','w'),ensure_ascii=False,indent=0); print('저장',round(time.time()-t0))
