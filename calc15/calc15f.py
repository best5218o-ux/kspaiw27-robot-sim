"""앱과 검산 코드에 넣을 비율표와 그 기준. 용도별 신고 뒤 지속 비율(PP)과, 용도·신고 뒤 경과·초진 뒤 경과별 비율(L3)을 2021~2024년 화재로 만든다."""
t0=time.time(); HQL=list(HQ); g6=lambda v:float('%.6g'%v); us=CT['mid']; EB=[0,15,25,40,60,90,1e9]; CB=[-1,0,5,10,20,40,80,1e9]
def rate_table(yt):
    eb,cb=np.array(EB),np.array(CB)
    I_=np.concatenate([LM[y][0] for y in yt]); T_=np.concatenate([LM[y][1] for y in yt]); un=~((ctl[I_]<=T_)&(ctl[I_]>0)); a,b=np.digitize(T_,eb)-1,np.where(un,0,np.digitize(np.where(un,0,T_-ctl[I_]),cb)); wt=1/pd.Series(I_).map(pd.Series(I_).value_counts()).values**.5
    Y=pd.DataFrame(((o_all[I_]-T_)[:,None]>HZ[None])*wt[:,None]); Y['w']=wt; A2=Y.groupby([a,b]).sum(); A3=Y.groupby([us[I_],a,b]).sum(); nh=len(HZ); L2={k:r[:nh]/r[nh] for k,r in zip(A2.index,A2.values)}; L3={k:(r[:nh]+30*L2[k[1:]])/(r[nh]+30) for k,r in zip(A3.index,A3.values)}
    return L2,L3
L2_,L3_=rate_table(ys4); UN=sorted(set(us[i5])); U_=np.array([UN.index(u) for u in us[i5]]); nh=len(HZ)
Q_=np.zeros((len(UN),6,8,nh))
for a,u in enumerate(UN):
    for x in range(6):
        for z in range(8): Q_[a,x,z]=np.minimum.accumulate(L3_.get((u,x,z),L2_.get((x,z),np.full(nh,.5))))
PA_,V_=np.unique(PP[i5],axis=0,return_inverse=True); V_=V_.ravel(); assert np.abs(PA_[V_]-PP[i5]).max()==0   # 신고 때는 세분류 용도
# 다시 만든 표가 본계산의 표와 같은지
i_,t_=LM[2025][:2]; un=~((ctl[i_]<=t_)&(ctl[i_]>0)); x_,z_=np.digitize(t_,np.array(EB))-1,np.where(un,0,np.digitize(np.where(un,0,t_-ctl[i_]),np.array(CB))); u_=np.array([UN.index(u) for u in us[i_]]); q25=Q_[u_,x_,z_]; print('표 차이',np.abs(q25-LQT[-len(i_):]).max(),'용도',len(UN),UN[:4],PA_.shape)
# 기준: 본부마다, 전국 합계
def fit2n(rows,tg): return lam_(rows,tg,**TB2)*90
RT={'lamH':{},'lam':{}}
for k,x in dict(new=XJ,mclp=xm,special=xs,all=np.array(sorted(j for h in HQ for j in ST[h]))).items():
    x=np.asarray(x); RT['lamH'][k]={}; RT['lam'][k]={}
    for mn in (5,10,15,20,25,30,35,40):
        f=fit_rule(x,'fix',40.*mn*DAYS4); o=fitH(x,'tab2',f); RT['lamH'][k][str(mn)]=[g6(o[h]['b']*90) for h in HQL]; RT['lam'][k][str(mn)]=g6(fit2n(x,40.*mn*DAYS4))
    print(k,RT['lam'][k]['20'],round(time.time()-t0),flush=True)
# 표를 8000등분으로 반올림해 저장하고, 그 값으로 대조값을 만든다
rq=lambda P:np.clip(np.round(P*8000),0,8000).astype(int); PAq=np.zeros_like(PP); PAq[i5]=rq(PA_)[V_]/8000; LQTq=LQT.copy(); LQTq[-len(i_):]=rq(Q_)[u_,x_,z_]/8000; CH2={}
def cq2(key,rows,mk):
    RH=rowsH(rows); h_=0; st=np.zeros(7)
    for z,h in enumerate(HQL): a=S16(PK5[h],RH[h],Pa=PAq,LQm=LQTq,**mk(z)); h_+=a[0]; st+=a[1]
    CH2[key]=[int(h_),int(st[2]),int(st[0]),int(st[1]),round(st[6]/60,1),round(st[4]/60,1)]
for k,x in dict(new=XJ,mclp=xm,special=xs).items():
    for mn in (('10','20','30','40') if k=='new' else ('20',)): cq2(f'{k}|tab|{mn}|H',np.asarray(x),lambda z:dict(b=RT['lamH'][k][mn][z]/90)); cq2(f'{k}|tab|{mn}',np.asarray(x),lambda z:dict(b=RT['lam'][k][mn]/90))
print(CH2); V8=json.loads(open('/home/claude/kspaiw27/앱v13/data10.js').read()[len('window.D='):].rstrip().rstrip(';'))
print('앱 용도와 같은가',[V8['pl'][V8['ev']['pl'][j]]+'/'+UN[U_[j]] for j in (0,5,99,18274)])
json.dump(dict(rt=dict(u=U_.tolist(),u0=V_.tolist(),eb=EB[:-1],cb=CB[:-1],pa=rq(PA_).ravel().tolist(),q=rq(Q_).ravel().tolist()),**{k:RT[k] for k in RT},chk=CH2),open(V10+'app15b.json','w'),ensure_ascii=False,separators=(',',':'))
