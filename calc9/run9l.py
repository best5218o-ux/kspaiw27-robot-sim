"""대구·강원·제주에 2대 이상 두는 안, 늦게 떠날 때 10분 안 기준, 주행 1.5배의 10분 안 → out9l.json"""
src=open('run9j.py').read(); exec(src.split("P=lambda h:")[0]); c1_=np.maximum(p25['d'].crew.values,p25['d'].dep.values)
R=search(Gt,9); x1=alloc(R)[0]; assert sorted(x1)==sorted(N)
L3H=[x for x in HQ if x[:2] in ('대구','강원','제주')]; R2={x:({n:v for n,v in R[x].items() if n>=2} if x in L3H else R[x]) for x in HQ}; x2=np.array(sorted(alloc(R2)[0])); assert len(x2)==40
F1,F2,S_=[s3(x)[1]<o_ for x in (N,x2,s40)]; pc_=lambda a,m=slice(None):r1(100*a[k&m].mean()) if not isinstance(m,slice) else r1(100*a[k].mean())
say('2대 이상 안 전국 [완진, 10분 안]',[pc_(F2),pc_(F2&(s3(x2)[1]<=c1_+10))]); say('본부별 [새, 2대 안, 특수]',{x:[pc_(z,hc==x) for z in (F1,F2,S_)] for x in L3H}); say('2대 안에서 줄어든 본부',{x:[int((hj[N]==x).sum()),int((hj[x2]==x).sum())] for x in HQ if (hj[N]==x).sum()!=(hj[x2]==x).sum()})
say('특수보다 낮은 본부',[x for x in HQ if pc_(F2,hc==x)<pc_(S_,hc==x)])
say('늦게 떠날 때 10분 안',{m:pc_((lambda e:(e<o_)&(e<=c1_+10))(s3(N,al=m)[1])) for m in (0,1,2,3,4,5,8,10)})
en=[sim(p25,x,f=1.5,full=True)[1] for x in (N,s40)]; say('주행 1.5배 [완진, 10분 안] 새·특수',[[pc_(e<o_),pc_((e<o_)&(e<=c1_+10))] for e in en])
np.savez('plans9l.npz',둘=x2); json.dump(OUT,open('out9l.json','w'),ensure_ascii=False,indent=1,default=str)
