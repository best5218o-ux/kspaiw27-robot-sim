"""논문에 쓰는 값을 out15.json 하나로 모은다"""
sh_=lambda h:{'서울소방재난본부':'서울','경기재난안전본부':'경기남부','경기북부소방재난본부':'경기북부','경상소방본부':'경북'}.get(h,h[:4] if h.startswith('전남광주') else h[:2])
def sk5(v):
    if isinstance(v,dict): return {str(k):sk5(x) for k,x in v.items()}
    if isinstance(v,(list,tuple,np.ndarray)): return [sk5(x) for x in v]
    if isinstance(v,(np.floating,float)): return round(float(v),4)
    if isinstance(v,(np.integer,np.bool_)): return int(v)
    return v
seH=lambda a,b:{sh_(h):round(float(100*(x/y-1)),1) for h,x,y in zip(HB_,sums(AC[a]),sums(AC[b]))}
KEEP=['특수|고정','기존|고정','기존|AI','고정거점|고정','고정거점|AI','제안|고정','제안|AI','제안|표','제안|표초진','제안|2단계','제안|한번','제안|모두','H|표','H|표초진','H|AI','H|한번','H|2단계','H|상한','H|기존AI','H|고정거점AI','H|매임','상한']
O15=dict(표={k:R[k] for k in KEEP if k in R},CI=CI15,본부별=dict(활동={sh_(h):list(v[:2]) for h,v in HQ15.items()},증가=seH('H|AI','제안|고정'),전국={sh_(h):round(float(100*(x/y-1)),1) for h,x,y in zip(HB_,sums(AC['제안|AI']),sums(AC['제안|고정']))}),예산=BG15,조건=SV15,해별=YR15,다섯해=C5,공동주택=AP15,용도별=USE15,초진=dict(값=PRE,CI=CIP),인명피해=CAS,매임=BUSY,배터리2배=ciw('H|AI','S|고정|배터리180'),lam={sh_(h):KH['AI'][h]['b']*90 for h in HQ},전국lam=RL['제안|AI']['b']*90,기준=dict(특수=RL['특수|고정']['lim'],기존=RL['기존|고정']['lim'],제안=RL['제안|고정']['lim']),AUC=dict(신고=.7352,현장=.8031),남은배터리=dict(활동=3755,대비=3713))
O15=sk5(O15); json.dump(O15,open(V10+'out15.json','w'),ensure_ascii=False,indent=0); print('본부별 증가',O15['본부별']['증가']); print('전국 합계만 같게',O15['본부별']['전국']); print({k:round(v,2) for k,v in O15['lam'].items()}); print(len(json.dumps(O15,ensure_ascii=False)))
np.save(CK+'KH_AI.npy',np.array([KH['AI'][h]['b'] for h in HQ]))
