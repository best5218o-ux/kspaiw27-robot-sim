from run5 import *
import re
exec(re.search(r"def rule\(.*?return x,order\n",open('final.py',encoding='utf-8').read(),re.S).group(0)); exec(re.search(r"def special\(.*?return x\n",open('final.py',encoding='utf-8').read(),re.S).group(0))
r1=lambda v:round(float(v),1); TS=np.nan_to_num(np.load('tt_special_min.npy'),nan=999); spc=pd.read_csv('special_units.csv'); hs=np.array(list(spc['본부']),dtype=object); hqo=np.array(list(hq_of),dtype=object)
def pooled(d,al):
    x=np.zeros(ns,int)
    for h in HQ:
        js=np.where(hqo==h)[0]; l=d*(home==h); g=((TP[js]<=20)*l).sum(1)+((TP[js]<=30)*l).sum(1); x[js[np.argmax(g)]]=al[h]
    return x
xb,al=b1rule(dP); xs=special(al); xr,_=rule(dP,al); xp=pooled(dP,al); assert (xp==np.load('xplus.npy')).all()
J=json.load(open('speed.json')); corr=lambda T:np.where(T>900,999,T*np.interp(T,J['x'],J['y']))
def cov(x,d,T,c,own_=False,h=None,m=1):
    x=np.asarray(x); R=T<=c
    if own_: R=R&(np.asarray(h)[:,None]==home[None,:])
    return 100*d[(R*x[:,None]).sum(0)>=m].sum()/d.sum()
PL={'A':(xs,TS,hs),'A+':(xp,TP,hqo),'B':(xb,TP,hqo),'C':(xr,TP,hqo)}
O={}
for m in (1,2):
    for c in (10,15,20,25,30,45): O[f'{m}대 {c}분']={k:r1(cov(x,dP,T,c,m=m)) for k,(x,T,h) in PL.items()}
    for f in (.8,1.3): 
        for c in (20,30): O[f'{m}대 {c}분 시간×{f}']={k:r1(cov(x,dP,T*f,c,m=m)) for k,(x,T,h) in PL.items()}
    for c in (20,30): O[f'{m}대 {c}분 본부안 보정']={k:r1(cov(x,dP,corr(T),c,True,h,m)) for k,(x,T,h) in PL.items()}
for k,v in O.items(): print(k,v)
q=A.qn; rng=np.random.default_rng(11); W=[]
for _ in range(200):
    m=np.zeros(len(q),bool); m[rng.permutation(len(q))[:len(q)//2]]=True; tr=A.dvec(q[m],.5); te=A.dvec(q[~m],.5); b,a_=b1rule(tr); c_=rule(tr,a_)[0]; p_=pooled(tr,a_); sA=special(a_)
    W.append([cov(sA,te,TS,20),cov(p_,te,TP,20),cov(b,te,TP,20),cov(c_,te,TP,20),cov(sA,te,TS,30),cov(p_,te,TP,30),cov(sA,te,TS,20,m=2),cov(p_,te,TP,20,m=2),cov(b,te,TP,20,m=2),cov(c_,te,TP,20,m=2),cov(sA,te,TS,30,m=2),cov(p_,te,TP,30,m=2),cov(b,te,TP,30,m=2),cov(c_,te,TP,30,m=2)])
W=np.array(W); f=lambda v:[r1(v.mean()),r1(np.percentile(v,2.5)),r1(np.percentile(v,97.5))]
H={'20 A+-A':f(W[:,1]-W[:,0]),'20 C-A+':f(W[:,3]-W[:,1]),'20 C-B':f(W[:,3]-W[:,2]),'30 A+-A':f(W[:,5]-W[:,4]),'2대20 A+-A':f(W[:,7]-W[:,6]),'2대20 A+-B':f(W[:,7]-W[:,8]),'2대20 A+-C':f(W[:,7]-W[:,9]),'2대30 A+-A':f(W[:,11]-W[:,10]),'2대30 A+-B':f(W[:,11]-W[:,12]),'2대30 A+-C':f(W[:,11]-W[:,13])}
for k,v in H.items(): print(k,v)
O['반분200']=H; json.dump(O,open('pooled.json','w'),ensure_ascii=False,indent=1)
# 본부별로 A+가 A보다 낮은 곳
for c in (20,30):
    print(c,{h[:4]:(r1(100*(dP*(home==h))[((TS[xs>0]<=c)).any(0)].sum()/(dP*(home==h)).sum()),r1(100*(dP*(home==h))[((TP[xp>0]<=c)).any(0)].sum()/(dP*(home==h)).sum())) for h in HQ})
