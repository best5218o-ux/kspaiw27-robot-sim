"""먼 주행만 느린 경우: 편도 20분을 넘는 주행만 1.3배, 1.5배 걸린다고 두고 기준을 다시 맞춘다."""
FAR={}
for z_ in (1.3,1.5):
    Xf=np.where((X_>20)&(X_<9e5),X_*z_,X_); f=fit_rule(XJ,'fix',TG,Xm=Xf); run('S|고정|먼',XJ,f); runH('S|AI|먼',XJ,fitH(XJ,'ai',f,Xm=Xf)); FAR[str(z_)]=dict(고정=R['S|고정|먼']['활동'],AI=R['S|AI|먼']['활동'],CI=[float(x) for x in ciw('S|AI|먼','S|고정|먼')]); print(z_,FAR[str(z_)],round(R['S|고정|먼']['주행']),round(R['S|AI|먼']['주행']),flush=True)
