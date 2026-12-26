import numpy as np,cv2,sys,os
R=256
def load(f): a=np.fromfile(f,np.float32); return a.reshape(-1,R,R,4)
os.makedirs('../assets',exist_ok=True)
def pack(fr,name,s,q):
    n=len(fr); G=8; A=np.zeros((G*s,2*G*s,3),np.uint8)
    for k,f in enumerate(fr):
        c=cv2.resize(f,(s,s),interpolation=cv2.INTER_AREA); y,x=k//G*s,k%G*s; A[y:y+s,x:x+s]=np.clip(np.sqrt(np.clip(c[...,2::-1],0,1))*255+.5,0,255); A[y:y+s,G*s+x:G*s+x+s]=np.clip(c[...,3:4]*255+.5,0,255)
    cv2.imwrite(f'../assets/{name}.webp',A,[cv2.IMWRITE_WEBP_QUALITY,q]); print(name,A.shape,os.path.getsize(f'../assets/{name}.webp')//1024,'KB')
if 'flame' in sys.argv:
    F=load('flame.bin')[:88]; print(F.shape,F[...,:3].max((0,1,2)),np.percentile(F[...,0],[50,90,99]),F[...,3].max()); L=64; O=[]
    for k in range(L):
        w=1. if k>=24 else k/24.; O.append(F[k]*w+(1-w)*F[k+64] if k<24 else F[k])
    O=np.array(O); m=np.percentile(O[...,0],99.7); O[...,:3]/=m; print('배율',m)
    yy,xx=np.mgrid[0:R,0:R]; e=np.clip(np.minimum(np.minimum(xx,R-1-xx),yy)/14.,0,1)[None,...,None]; O*=e
    pack(O,'flame',192,90)
for n in ('smokeA','smokeB'):
    if n in sys.argv:
        F=load(n+'.bin'); al=F[...,3:4]; F[...,:3]/=np.maximum(al,1e-3); yy,xx=np.mgrid[0:R,0:R]; d=np.clip((R/2-np.hypot(xx-R/2,yy-R/2))/20.,0,1)[None,...,None]; F[...,3:4]*=d; print(n,F.shape,al.max((1,2,3))[::8].round(2)); pack(F,n,192,88)
