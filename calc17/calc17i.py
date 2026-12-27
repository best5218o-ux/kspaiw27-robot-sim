"""논문 그림에 쓰는 값: 해마다 거점·출동 기준·AI의 몫(시간), 용도별 출동 범위(비율표, 초진 전, 1층)"""
if 'Q_' not in globals() or 'PA_' not in globals():
    s=open(V10+'calc15f.py').read(); exec(s[:s.index('# 기준: 본부마다')],globals())
O17=json.load(open(V10+'out17.json'))
O17['해별시간']={y:{n:round(float(PF[y,n]['act'].sum()/60),1) for n in('기존고정','고정','2단계','표','식','기존식')} for y in YA}
MID=np.array([UN[u] for u in U_]); lG_,lH_=np.log(G_),np.log(HZ)
def rng17(use,lam,x=None,dep=1.):
    ap=0 if use=='공동주택' else 1; a,b=kZt[0],kZt[2] if ap==0 else kZt[3]
    if x is None: row=np.array([PA_[v] for v in V_[MID==use]]).mean(0); P=lambda h:np.interp(np.log(max(dep+h,7)),lG_,row); el=dep-6
    else: t=max(EB[x],10); row=Q_[UN.index(use),x,0]; P=lambda h:np.interp(np.log(h),lH_,row); el=t-6
    def good(d): h=d+5; p=np.array([P(h+10*u) for u in range(10)]); e=el+h; return 10*(p.sum()-(p[0]+p[-1])/2)+((a if e<=20 else 0)+(b if e<=30 else 0))*p[0]>=lam*d
    best=0.
    for d in np.arange(.5,250,.5): best=d if good(d) else best
    return float(best)
LT={sh_(h):oZt[h]['b']*90 for h in HQ}; O17['범위']=dict(경과=['신고',0,15,25,40,60,90],값={h:{u:[rng17(u,LT[h])]+[rng17(u,LT[h],x) for x in range(6)] for u in('공장시설','단독주택','음식점','공동주택')} for h in LT}); O17['lam표']=LT
print({h:O17['범위']['값'][h] for h in('경기남부','서울','충남','대전')}); print('lam',{k:round(v,2) for k,v in O17['lam'].items()}); print(O17['해별시간'])
json.dump(O17,open(V10+'out17.json','w'),ensure_ascii=False,indent=0)
