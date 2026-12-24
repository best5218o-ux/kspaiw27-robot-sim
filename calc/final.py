"""최종 계산(2026-12-24, 좌표 정정판). 안 A·A+(P: C의 첫 소방서 한 곳에 모음)·B·C(차례로 고르기)·C3(3대 이동)·D(전국 재배분)·O(본부 안 최적해)
모든 배치는 관할 본부 로봇만 출동한다고 보고 고른다. 채점은 어느 본부 로봇이든 닿으면 도달(any), 관할만(own)을 함께 낸다."""
from run5 import *
t0=time.time(); r1=lambda v:round(float(v),1); O={}
def save(k,v): O[k]=v; print(k,json.dumps(v,ensure_ascii=False,default=str),round(time.time()-t0),flush=True); json.dump(O,open('final.json','w'),ensure_ascii=False,indent=1,default=str)
TS=np.nan_to_num(np.load('tt_special_min.npy'),nan=999); TN=np.nan_to_num(np.load('tt_national_min.npy'),nan=999); spc=pd.read_csv('special_units.csv'); hs=np.array(list(spc['본부']),dtype=object)
def rule(d,al,cuts=(20,30)):
    x=np.zeros(ns,int); order=[]
    for h in HQ:
        js=np.where(hq_of==h)[0]; L=[d*(home==h) for _ in cuts]
        for _ in range(al[h]):
            free=x[js]<2; g=sum(((TP[js]<=c)*l).sum(1) for c,l in zip(cuts,L)); g=np.where(free,g,-1); j=js[np.argmax(g)]; x[j]+=1; order.append((h,S['소방서'][j],round(float(g.max()),1)))
            L=[l*(TP[j]>c) for c,l in zip(cuts,L)]
    return x,order
def special(al):
    """본부 대수를 특수대응단에 둔다. 두 곳인 본부(강원·전남광주·제주)는 나눠 두고, 홀수면 둘째 곳에 한 대 더"""
    x=np.zeros(len(hs),int)
    for h in HQ:
        j=np.where(hs==h)[0]; n=al[h]
        if len(j)==1: x[j[0]]=n
        else: x[j[0]]=n//2; x[j[1]]=n-n//2
    return x
xb,al=b1rule(dP); xs=special(al); xr,od=rule(dP,al); save('alloc',al); save('rule_order',od)
def pooled(d,al):
    r_,o_=rule(d,al); f_={}; x=np.zeros(ns,int)
    for h,n_,g_ in o_: f_.setdefault(h,n_)
    for h in HQ: x[[j for j in np.where(hq_of==h)[0] if S['소방서'][j]==f_[h]][0]]=al[h]
    return x
xp=pooled(dP,al); np.save('xplus.npy',xp)
xo,g=mex2(dP,alloc=al,same=True); xd,g2=mex2(dP,same=True)
# C+ : 마지막 한 대가 새로 더하는 사건 수(20분+30분 합)가 가장 적은 세 본부에서 1대씩, 첫 배치에서 마지막 한 대의 몫이 가장 큰 본부로 옮긴다
last={}
for h,n_,g_ in od: last[h]=g_
low=sorted(HQ,key=lambda h:last[h])[:3]; top=max(HQ,key=lambda h:last[h]); cur3=dict(al)
for h in low: cur3[h]-=1; cur3[top]+=1
x3=rule(dP,cur3)[0]; save('C+',{'준 본부':[(h,last[h]) for h in low],'받은 본부':(top,last[top]),'대수':cur3})
def hqcov(x,h,c=30): m=home==h; return 100*(dP*m)[((TP[x>0]<=c).any(0))].sum()/(dP*m).sum()
PL={'A':(xs,TS,hs),'P':(xp,TP,None),'B':(xb,TP,None),'C':(xr,TP,None),'O':(xo,TP,None),'C3':(x3,TP,None),'D':(xd,TP,None)}
np.savez('final_plans.npz',A=xs,P=xp,B=xb,C=xr,O=xo,C3=x3,D=xd)
SP=json.load(open('speed.json')); corr=lambda T:np.where(np.asarray(T)>900,999,T*np.interp(T,SP['x'],SP['y']))  # corr.py 가 만든 실제/계산 시간 비율
def s(k,d=dP,c=30,own_=False,f=None): x,T,h=PL[k]; return static(x,d,T if f is None else f(T),own_,c,h)
main={}
for k in PL:
    x,T,h=PL[k]; main[k]={'20':r1(s(k,c=20)),'30':r1(s(k)),'own20':r1(s(k,c=20,own_=True)),'own30':r1(s(k,own_=True)),'corr20':r1(s(k,c=20,f=corr)),'corr30':r1(s(k,f=corr)),'miss20':int(round(dP.sum()*(1-s(k,c=20)/100))),'miss30':int(round(dP.sum()*(1-s(k)/100))),'sites':int((np.asarray(x)>0).sum()),**{f'r{c}':r1(replay(x,c,T,h)) for c in (0,60,120)}}
save('main',main); save('total',r1(dP.sum()))
save('sel',{k:[S['소방서'][j]+'/'+hq_of[j][:3]+(f'×{x[j]}' if x[j]>1 else '') for j in np.where(x>0)[0]] for k,x in (('P',xp),('B',xb),('C',xr),('O',xo),('C3',x3),('D',xd))})
save('hq30',{h[:4]:{k:r1(100*((dP*(home==h))[(PL[k][1][np.asarray(PL[k][0])>0]<=30).any(0)].sum())/(dP*(home==h)).sum()) for k in 'APBCD'}|{'C3':r1(hqcov(x3,h)),'n':[al[h],int(alloc_of(x3)[h]),int(alloc_of(xd)[h])],'사건':int((dP*(home==h)).sum())} for h in HQ})
# 무작위 배치
rng=np.random.default_rng(20261224); R1={20:[],30:[]}; R2={20:[],30:[]}
for _ in range(2000):
    x=np.zeros(ns,int); y=np.zeros(ns,int)
    for h,k in al.items(): js=np.where(hq_of==h)[0]; x[rng.choice(js,size=min(k,len(js)),replace=False)]+=1; y[rng.choice(js)]+=1
    for c in (20,30): R1[c].append(static(y,dP,None,False,c)); R2[c].append(static(x,dP,None,False,c))
save('random',{'한 곳':{c:[r1(np.mean(v)),r1(np.percentile(v,5)),r1(np.percentile(v,95))] for c,v in R1.items()},'나눔':{c:[r1(np.mean(v)),r1(np.percentile(v,5)),r1(np.percentile(v,95))] for c,v in R2.items()}})
save('hq20',{h[:4]:{k:r1(hqcov(np.asarray(PL[k][0]),h,20)) for k in ('P','B','C','C3','D')} for h in HQ})
save('A+국가 10',{c:r1(static(np.r_[xs,np.ones(10)],dP,np.vstack([TS,TN[:10]]),False,c)) for c in (20,30)}); save('A+국가 10·제주 2',{c:r1(static(np.r_[xs,np.ones(12)],dP,np.vstack([TS,TN[:10],TN[12:]]),False,c)) for c in (20,30)}); save('국가 10곳만',{c:r1(static(np.ones(10),dP,TN[:10],False,c)) for c in (20,30)})
# 고정 배치 조건 점검
q=A.qn; raw=pd.read_csv('raw/15062386.csv',encoding='cp949',dtype=str); K=['발생장소_시','발생장소_구','발생장소_동','신고년월일','신고시각']; raw['id']=raw.groupby(K,dropna=False).ngroup()
nt=q.merge(raw.groupby(K,dropna=False).size().rename('nt').reset_index(),on=K,how='left')['nt'].values
from geo import norm_unit
def ev_of(R):
    R=R.drop_duplicates('id').copy(); R['unit']=[norm_unit(a,b) for a,b in zip(R['발생장소_시'],R['발생장소_구'])]; R['emd']=R['발생장소_동'].fillna('').astype(str).str.strip(); R['pt']=(R['unit'].astype(str)+'|'+R['emd']).map(A.pid); return R
qr=pd.read_csv('q_rescue_2025.csv',dtype=str); used=set(raw[raw['접수번호'].isin(q['접수번호'])]['id']); fam=raw[raw['접수번호'].isin(qr['접수번호'])]; print('다섯 종류 줄',len(fam),'사건',fam['id'].nunique())
keep=raw.merge(q[K].drop_duplicates(),on=K)['id'].unique(); exc=ev_of(fam[~fam['id'].isin(keep)]); bf=ev_of(raw[(raw['사고원인']=='화재')&(raw['사고원인코드명_사고종별']=='건축·구조물')])
def dv(R): d=np.zeros(P); c=R[R.pt.notna()].groupby('pt').size(); d[c.index.astype(int)]=c.values; return d
save('검증 사건 수',{'다섯 종류 줄':len(fam),'다섯 종류 사건':int(fam['id'].nunique()),'뺀 줄':int((~fam['id'].isin(keep)).sum()),'뺀 사건':len(exc),'좌표 붙음':r1(100*exc.pt.notna().mean()),'건축화재 사건':len(bf),'건축화재 좌표':r1(100*bf.pt.notna().mean())})
ug={}
for t in open('ug_fire_sgg.txt',encoding='utf-8').read().replace('\n','').split(';'): k,v=t.rsplit(' ',1); ug[k]=int(v)
sk=lambda s_:{'강원특별자치도':'강원','전북특별자치도':'전북','제주특별자치도':'제주','세종특별자치시':'세종','경기도':'경기','경상남도':'경상남','경상북도':'경상북','충청남도':'충청남','충청북도':'충청북','전라남도':'전라남','전남광주통합특별시':'전라남'}.get(s_,s_.replace('광역시','').replace('특별시',''))
kk=np.array([sk(a)+str(b).replace(' ','') if str(b)!='nan' else sk(a)+sk(a) for a,b in zip(E['sido'],E['gu'])]); nE=E['n'].values.astype(float); dU=np.zeros(P)
for k,v in ug.items():
    m=np.where(kk==k)[0]
    if len(m)==0: m=np.where([z.startswith(k) or k.startswith(z) for z in kk])[0]
    if len(m): dU[m]+=v/5*nE[m]/nE[m].sum()
np.save('dU.npy',dU); dt=pd.to_datetime(q['신고년월일']); m719=((q['유형']=='붕괴')&(dt>='2025-07-16')&(dt<='2025-07-21')).values
CH={}
def add(n,**k): o={p:s(p,**k) for p in ('A','P','B','C','C3','D')}; CH[n]={**{p:r1(v) for p,v in o.items()},'P-A':r1(o['P']-o['A']),'B-A':r1(o['B']-o['A']),'C-B':r1(o['C']-o['B'])}
for c in (10,15,25,45): add(f'{c}분',c=c)
for c in (20,30): add(f'본부 안 {c}분',c=c,own_=True); add(f'속도 보정 {c}분',c=c,f=corr)
for n,d in (('뺀 사건만',dv(exc)),('건축·구조물 화재만',dv(bf)),('지하층 화재만',dU),('지하층 화재 추가',dP+dU),('출동대 3곳 이상',A.dvec(q[nt>=3])),('7월 호우 붕괴 제외',A.dvec(q[~m719]))):
    for c in (20,30): add(f'{n} {c}분',d=d,c=c)
def addr(n,ch,oc,cut=30):
    o={p:replay(PL[p][0],ch,PL[p][1],PL[p][2],occ=oc) for p in ('A','P','B','C','C3','D')}; CH[n]={**{p:r1(v) for p,v in o.items()},'P-A':r1(o['P']-o['A']),'B-A':r1(o['B']-o['A']),'C-B':r1(o['C']-o['B'])}
for n,ch,oc in (('재생',0,1),('재생+1h',60,1),('재생+2h',120,1),('재생+2h 점유1.5배',120,1.5)): addr(n,ch,oc)
save('checks',CH)
# 7월 호우를 빼고 다시 고르면
x7=rule(A.dvec(q[~m719]),al)[0]; save('호우 빼고 고른 규칙',{'바뀐 거점':[(S['소방서'][j],int(x7[j]-xr[j])) for j in np.where(x7!=xr)[0]],'20/30(전체 사건)':[r1(static(x7,dP,None,False,c)) for c in (20,30)]})
# 무작위 반분 200회: 절반으로 B·C를 다시 고르고 나머지 절반으로 채점
two_=lambda x,d,T,c:100*d[((T<=c)*np.asarray(x)[:,None]).sum(0)>=2].sum()/d.sum()
rng=np.random.default_rng(11); W=[]; W2=[]
for _ in range(200):
    m=np.zeros(len(q),bool); m[rng.permutation(len(q))[:len(q)//2]]=True; tr=A.dvec(q[m],.5); te=A.dvec(q[~m],.5); b,a_=b1rule(tr); c_=rule(tr,a_)[0]; sA=special(a_); p_=pooled(tr,a_); W2.append([two_(sA,te,TS,20),two_(p_,te,TP,20),two_(b,te,TP,20),two_(c_,te,TP,20),two_(sA,te,TS,30),two_(p_,te,TP,30),two_(b,te,TP,30),two_(c_,te,TP,30),static(sA,te,TS,False,20),static(p_,te,None,False,20),static(sA,te,TS),static(p_,te)])
    W.append([static(sA,te,TS,False,20),static(b,te,None,False,20),static(c_,te,None,False,20),static(sA,te,TS),static(b,te),static(c_,te)])
W2=np.array(W2); W=np.array(W); f=lambda v:[r1(v.mean()),r1(np.percentile(v,2.5)),r1(np.percentile(v,97.5))]
save('반분 200회',{'평균':[r1(v) for v in W.mean(0)],'20 B-A':f(W[:,1]-W[:,0]),'20 C-B':f(W[:,2]-W[:,1]),'30 B-A':f(W[:,4]-W[:,3]),'30 C-B':f(W[:,5]-W[:,4]),'C>B 비율 20·30':[r1(100*(W[:,2]>W[:,1]).mean()),r1(100*(W[:,5]>W[:,4]).mean())]})
g_=lambda a,b:f(W2[:,a]-W2[:,b]); save('반분 200회 A+',{'20 A+-A':g_(9,8),'30 A+-A':g_(11,10),'2대20 A+-A':g_(1,0),'2대20 A+-B':g_(1,2),'2대20 A+-C':g_(1,3),'2대30 A+-A':g_(5,4),'2대30 A+-B':g_(5,6),'2대30 A+-C':g_(5,7)})
# 2대 이상 30분 안
two=lambda k:r1(100*dP[((PL[k][1][np.asarray(PL[k][0])>0]<=30)*np.asarray(PL[k][0])[np.asarray(PL[k][0])>0][:,None]).sum(0)>=2].sum()/dP.sum()); save('2대 이상 30분',{k:two(k) for k in PL})
# ---- 추가 점검(2026-12-24 v11 심사 반영): 모으기와 나누기의 몫, 식 (1) 목적값, 2대 투입, 출동구역, 본부별 재생 ----
first=np.zeros(ns,int)
for h in HQ: first[[j for j in np.where(hq_of==h)[0] if S['소방서'][j]==[o[1] for o in od if o[0]==h][0]][0]]=al[h]
save('한 곳에 모은 C(첫 소방서)',{c:r1(static(first,dP,None,False,c)) for c in (20,30)}|{'속도 보정 20':r1(static(first,dP,corr(TP),False,20)),'곳':int((first>0).sum())})
def eq1(x,q_=.1):
    v=0
    for c in (20,30):
        n=((TP<=c)&own)[np.asarray(x)>0]; m=(n*np.asarray(x)[np.asarray(x)>0][:,None]).sum(0); v+=.5*(dP*(1-q_**m)).sum()
    return 100*v/dP.sum()
save('식1 목적값',{k:r1(eq1(PL[k][0])) for k in ('B','C','O','C3','D')}|{'C/O':r1(100*eq1(xr)/eq1(xo)),'B/O':r1(100*eq1(xb)/eq1(xo))})
def two(k,c,f=None,own_=False):
    x,T,h=PL[k]; x=np.asarray(x); T=T if f is None else f(T); R_=(T<=c)&((np.array(list(hq_of if h is None else h),dtype=object)[:,None]==home[None,:]) if own_ else True); n=(R_[x>0]*x[x>0][:,None]).sum(0); return 100*dP[n>=2].sum()/dP.sum()
save('2대 이상',{f'{c}':{k:r1(two(k,c)) for k in PL} for c in (20,30)}|{'20 속도 보정':{k:r1(two(k,20,corr)) for k in PL},'30 속도 보정':{k:r1(two(k,30,corr)) for k in PL},'본부 안 20':{k:r1(two(k,20,None,True)) for k in PL},'본부 안 30':{k:r1(two(k,30,None,True)) for k in PL}})
# 소방서 관할(본부 안에서 가장 가까운 소방서로 어림)만 맡기면
near=np.empty(P,int)
for h in HQ: js=np.where(hq_of==h)[0]; ii=np.where(home==h)[0]; near[ii]=js[np.argmin(TP[np.ix_(js,ii)],axis=0)]
ju=lambda x,c:100*dP[(np.asarray(x)[near]>0)&(TP[near,np.arange(P)]<=c)].sum()/dP.sum()
save('소방서 관할만',{f'{c}':{'A(본부 안)':main['A'][f'own{c}']}|{k:r1(ju(PL[k][0],c)) for k in ('B','C','C3','D')} for c in (20,30)})
def rep_hq(k,ch=120,runs=20):
    x,T,_=PL[k]; x=np.asarray(x); S_=np.where(x>0)[0]; N={i:sorted([j for j in S_ if T[j,i]<=30],key=lambda j:T[j,i]) for i in {p for _,p in EV}}; H={h:[0,0] for h in HQ}; use=0
    for s_ in range(runs):
        rng=np.random.default_rng(s_); tau=Q100[rng.integers(0,100,len(EV))]; busy={j:[-1e9]*int(x[j]) for j in S_}
        for n,(t,i) in enumerate(EV):
            H[home[i]][1]+=1
            for j in N[i]:
                b=busy[j]; k_=b.index(min(b))
                if b[k_]<=t: b[k_]=t+tau[n]+ch; H[home[i]][0]+=1; use+=tau[n]+ch; break
    return {h[:4]:r1(100*a/b) for h,(a,b) in H.items()},r1(100*use/runs/(x.sum()*525600))
rc,uc=rep_hq('C'); r3,u3=rep_hq('C3'); save('본부별 재생+2h',{h:[rc[h],r3[h]] for h in rc}); save('로봇이 묶인 시간 비율(재생+2h)',{'C':uc,'C3':u3,'P':rep_hq('P')[1]})
save('기타 폭발도 빼면',{str(c):{k:r1(s(k,d=A.dvec(q[~q['사고원인코드명_사고종별'].astype(str).str.contains('기타 폭발').values]),c=c)) for k in ('A','B','C')} for c in (20,30)})
save('누출·폭발·테러만',{str(c):{k:r1(s(k,d=A.dvec(q[q['유형'].isin([u for u in q['유형'].unique() if u!='붕괴' and '화재' not in u]).values]),c=c)) for k in ('A','B','C')} for c in (20,30)}|{'유형':list(map(str,q['유형'].unique()))})
