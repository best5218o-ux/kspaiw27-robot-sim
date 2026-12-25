"""가동률 80%: 14일 단위로 로봇마다 무작위로 쉰다(20번 평균) → out9g.json"""
src=open('run9e.py').read(); exec(src.split("st_of=np.array")[0]); per=(p25['t']-p25['t'][0])//20160; per=per.astype(int); K=per.max()+1
def run(x,on,up,seed):
    lim(on); T=TA[x].copy(); lim(0); rg=np.random.default_rng(seed); on_=rg.random((K,len(x)))<up; fr=np.full(len(x),-1e18); h=0
    for t,c,w,dp,cr_,e,k,z in zip(p25['t'],p25['c'],p25['w'],p25['dp'],p25['cr'],p25['e'],p25['ok'],per):
        e=min(max(e,0),2880); d_=np.where((fr<=t+dp)&(T[:,c]<9e5)&on_[z],np.hypot(T[:,c],w),np.inf); b=d_.argmin(); v=d_[b]
        if v==np.inf: continue
        if k and max(dp+v+5,cr_)<e: h+=1; fr[b]=t+e+v+120
        else: fr[b]=t+max(e,dp)+max(0,min(e-dp,v))
    return 100*h/p25['den']
A={'새':(N,0),'새40분':(N,40),'특수40':(s40,0),'관할만':(O,1)}; say('가동률 100% 확인',{k:r1(run(x,on,2,0)) for k,(x,on) in A.items()})
R={k:[run(x,on,.8,s) for s in range(20)] for k,(x,on) in A.items()}; say('가동률 80% [평균, 최소, 최대]',{k:[r1(np.mean(v)),r1(min(v)),r1(max(v))] for k,v in R.items()})
json.dump(OUT,open('out9g.json','w'),ensure_ascii=False,indent=1,default=str)
