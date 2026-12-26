"""논문과 화면에 쓰는 값을 out16.json 하나로 모은다. 출동 범위(분)는 비율표로 계산한다(초진 전, 1층)."""
def sk6(v):
    if isinstance(v,dict): return {str(k):sk6(x) for k,x in v.items()}
    if isinstance(v,(list,tuple,np.ndarray)): return [sk6(x) for x in v]
    if isinstance(v,(np.floating,float)): return round(float(v),4)
    if isinstance(v,(np.integer,np.bool_)): return int(v)
    return v
NM={'특수|고정':'특수|고정','기존|고정':'기존|고정','제안|고정':'제안|고정','고정거점|고정':'고정거점|고정','6|AI':'AI','6|표':'표','6|표만':'표만','6|한번':'한번','6|2단계':'2단계','6|전국':'전국','6|모두':'모두','6|기존AI':'기존AI','6|고정거점AI':'고정거점AI','K|0':'가산없음'}
nmS=lambda s:NM.get(s,s)
# 용도별 출동 범위: 신고 때는 그 용도 화재의 확률을 화재 수로 평균, 재판단 때는 용도 x 경과 x 초진 전 표
MID=np.array([UN[u] for u in U_]); TI=lambda T,row:np.interp(np.log(np.maximum(T,7)),np.log(G_),row); HI=lambda h,row:np.interp(np.log(h),np.log(HZ),row)
def rng16(use,lam,x=None,kap=40.,dep=1.):
    """x가 None이면 신고 때(소방대가 출동하는 신고 dep분 뒤), 아니면 경과 구간 x(시작 시각을 씀). 식이 성립하는 가장 먼 편도 분"""
    if x is None: row=np.array([PA_[v] for v in V_[MID==use]]).mean(0); P=lambda h:TI(dep+h,row); lim=36-dep
    else: t=max(EB[x],10); row=Q_[UN.index(use),x,0]; P=lambda h:HI(h,row); lim=30-(t-6)
    best=0.
    def good(d): h=d+5; p=np.array([P(h+10*u) for u in range(10)]); return 10*(p.sum()-(p[0]+p[-1])/2)+(kap*p[0] if h<=lim else 0)>=lam*d
    for d in np.arange(.5,250,.5): best=d if good(d) else best
    for d in np.arange(best+.1,best+.5,.1): best=d if good(d) else best
    return best
USES=['공장시설','단독주택','음식점','공동주택']; USES=[u for u in USES if u in UN]; LAM6={sh_(h):LAMK(K6['AI'][h]) for h in HQ}
RG16={h:{u:[rng16(u,LAM6[h])]+[rng16(u,LAM6[h],x) for x in range(6)] for u in USES} for h in LAM6}; print(UN); print({h:RG16[h] for h in ('서울','경기남부','충남','경남','대전')})
cnt={sh_(h):len(rowsH(XJ)[h]) for h in HQ}; print('대수',cnt)
O16=dict(표={NM[k]:R[k] for k in NM if k in R},CI={nmS(a.split(' - ')[0])+' - '+nmS(a.split(' - ')[1]):v for a,v in CI16.items()},본부별=dict(증가=seH6('6|AI','제안|고정'),전국=seH6('6|전국','제안|고정'),활동={sh_(h):[round(float(a),1),round(float(b),1)] for h,a,b in zip(HB_,sums(AC['제안|고정'])/60,sums(AC['6|AI'])/60)},대수=cnt,하루주행={sh_(h):sumH(h,rowsH(XJ)[h],6,**kF)/DAYS4/len(rowsH(XJ)[h]) for h in HQ}),조건=SV16,예산=BG16,해별=YR16,다섯해=C516,인명피해=CAS16,용도별=USE16,가산=dict(값=KAP,훈련=float(np.interp(1.,[q['훈련이른비'] for q in CV],[q['kap'] for q in CV])),곡선=CV),lam=LAM6,전국lam=LAMK(dict(b=aN,al=ALK())),거점lam=.76,범위=dict(용도=USES,경과=['신고',0,15,25,40,60,90],값=RG16),기준=dict(특수=RL['특수|고정']['lim'] if '특수|고정' in RL else kS['lim'],기존=RL['기존|고정']['lim'] if '기존|고정' in RL else kC['lim'],제안=kF['lim']),AUC=dict(신고=.7352,현장=.8031),배터리2배=[float(x) for x in ciw('6|AI','V|고정|배터리180')],도착중앙값=6)
O16=sk6(O16); json.dump(O16,open(V10+'out16.json','w'),ensure_ascii=False,indent=0); print('본부별',O16['본부별']['증가']); print('기준',O16['기준']); print(len(json.dumps(O16,ensure_ascii=False)))
