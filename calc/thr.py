"""갈림길(둘째 로봇이 늦어도 되는 시간)의 흔들림: 반분 200회와 속도 보정"""
import json,sys
src=open('final.py',encoding='utf-8').read().split("# 무작위 배치")[0].replace("open('final.json','w')","open('/tmp/_x.json','w')").replace("np.savez('final_plans.npz'","np.savez('/tmp/_x.npz'"); exec(src)
q=A.qn
def curve(x,T,d,c,Ls):
    js=np.repeat(np.arange(len(x)),x); s_=np.sort(T[js],axis=0)[:2]; return np.array([d[(s_[0]<=c)&(s_[1]<=np.maximum(c,s_[0]+L))].sum() for L in Ls])
Ls=np.arange(0,60.5,.5); O={}
for nm,f in (('기본',lambda T:T),('속도 보정',corr)):
    for c in (20,30):
        a,b,c_=[curve(np.asarray(x),f(TP),dP,c,Ls) for x in (xp,xb,xr)]; O[f'{nm} {c}분']={'C>A+':float(Ls[np.argmax(c_>a)]),'B>A+':float(Ls[np.argmax(b>a)]),'C>B':float(Ls[np.argmax(c_>b)])}
rng=np.random.default_rng(11); W={20:[],30:[]}
for _ in range(200):
    m=np.zeros(len(q),bool); m[rng.permutation(len(q))[:len(q)//2]]=True; tr=A.dvec(q[m],.5); te=A.dvec(q[~m],.5); _,a_=b1rule(tr); cc=rule(tr,a_)[0]; pp=pooled(tr,a_)
    for c in (20,30):
        d_=curve(cc,TP,te,c,Ls)-curve(pp,TP,te,c,Ls); W[c].append(Ls[np.argmax(d_>0)] if (d_>0).any() else 99); 
for c in (20,30): v=np.array(W[c]); O[f'반분 200회 {c}분']={'중앙':float(np.median(v)),'2.5~97.5%':[float(np.percentile(v,2.5)),float(np.percentile(v,97.5))],'48분에서 C가 A+보다 높은 비율':float((v<=48).mean())}
for k,v in O.items(): print(k,v)
json.dump(O,open('thr.json','w'),ensure_ascii=False,indent=1)
print('A+−A, C−A+, C−B', [round(s('P',c=c)-s('A',c=c),2) for c in (20,30)],[round(s('C',c=c)-s('P',c=c),2) for c in (20,30)],[round(s('C',c=c)-s('B',c=c),2) for c in (20,30)])
