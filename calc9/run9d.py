"""소방대 도착 뒤 m분 안에 세팅까지 마치는 화재, 본부별 대수의 몫, 거점과 범위를 나란히 → out9d.json"""
src=open('run9b.py').read(); exec(src.split("lim(1); O=best(Gt,40); O3")[0]); OUT.clear(); O=np.load('plans9b.npz')['관할']; lim(0)
def early(x,on):
    lim(on); en=sim(p25,x,full=True)[1]; return {m:r1(100*(ok&(en<o)&(en<=cr+m)).sum()/ok.sum()) for m in (5,10,15,20,25,30,45,60)}
say('소방대 도착 뒤 m분 안',{'새':early(N,0),'특수40':early(s40,0),'관할만':early(O,1),'242곳':early(al_,0)}); lim(0)
v=np.bincount([int(j) for j in np.array([np.where(own[:,c])[0][0] for c in Gt[Gt.ok].c.values])],minlength=ns); od=np.argsort(-v,kind='stable')
f40=np.sort(od[:40]); say('전국에서 화재 많은 소방서 40곳(대수 배분 없음)',pc(sim(p25,f40)))
sel=[next(j for j in od if hj[j]==x) for x in HQ]; f1=np.array(sorted(sel+[j for j in od if j not in sel][:22])); say('본부마다 1곳 보장 뒤 화재 많은 순',pc(sim(p25,f1)))
# 본부별 대수는 새 안대로 두고 거점만 아무렇게나(200번)
rg=np.random.default_rng(1); al={x:int((hj[N]==x).sum()) for x in HQ}; R=[pc(sim(p25,np.sort(np.concatenate([rg.choice(np.where(hj==x)[0],k,replace=False) for x,k in al.items()])))) for _ in range(200)]; say('대수는 새 안, 거점은 무작위 200번 [5%,중앙,95%]',[r1(np.percentile(R,q)) for q in (5,50,95)])
json.dump(OUT,open('out9d.json','w'),ensure_ascii=False,indent=1,default=str)
