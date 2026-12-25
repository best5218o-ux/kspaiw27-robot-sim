"""출동이 늦을 때 순서가 뒤집히는 점, 거점을 고른 몫, 불이 탄 시간별 구간 → out9j.json"""
src=open('run9h.py').read(); exec(src.split("a=two(p25,N,1e5,1e9)")[0]); src2=open('run9e.py').read(); OUT.clear(); lim(0)
hc=ch[p25['d'].c.values]; k=p25['d'].ok.values; o_=p25['d'].out.values
C3='''#include <math.h>
int sim3(int n,const double*t,const int*c,const double*w,const double*dp,const double*cr,const double*e,const unsigned char*ok,int m,int nc,const double*T,const unsigned char*own,double all,double oth,double q,double rest,double*en,int*g){
 double fr[512];for(int r=0;r<m;r++)fr[r]=-1e18;int h=0;*g=0;for(int i=0;i<n;i++){en[i]=1e9;double E=e[i]<0?0:(e[i]>2880?2880:e[i]),bd=1e18;int b=-1;
 for(int r=0;r<m;r++){if(fr[r]>t[i]+dp[i])continue;double x=T[(long)r*nc+c[i]];if(x>=9e5)continue;double d=sqrt(x*x+w[i]*w[i])+all+(own[(long)r*nc+c[i]]?0:oth);if(d<bd){bd=d;b=r;}}
 if(b<0)continue;++*g;double in=dp[i]+bd+q,rem=E-dp[i];if(cr[i]>in)in=cr[i];en[i]=in;if(ok[i]&&in<E){h++;fr[b]=t[i]+E+bd+rest;}else fr[b]=t[i]+(E>dp[i]?E:dp[i])+(rem>0?(rem<bd?rem:bd):0);}return h;}'''
open('sim3.c','w').write(C3); import subprocess; subprocess.check_call(['gcc','-O3','-shared','-fPIC','sim3.c','-o','sim3.so','-lm']); L3=ctypes.CDLL('./sim3.so').sim3; cd=ctypes.c_double
def s3(x,al=0,oth=0):
    T=dbl(TA[x]); ow=np.ascontiguousarray(own[x],np.uint8); en=np.zeros(p25['n']); g=np.zeros(1,np.int32); h=L3(p25['n'],*[pt(p25[z]) for z in ('t','c','w','dp','cr','e','ok')],len(x),nc,pt(T),pt(ow),cd(al),cd(oth),cd(5),cd(120),pt(en),pt(g)); return h,en
assert s3(N)[0]==sim(p25,N) and s3(s40)[0]==sim(p25,s40)
P=lambda h:r1(100*h/k.sum()); D0=(0,3,5,8,9,10,12,15,18,19,20,22)
say('새 40곳 모두 늦게 떠날 때(분)',{m:P(s3(N,al=m)[0]) for m in D0}); say('관할 밖만 늦게 떠날 때(분)',{m:P(s3(N,oth=m)[0]) for m in D0}); say('특수',P(s3(s40)[0]))
rg=np.random.default_rng(3); cnt={x:int((hj[N]==x).sum()) for x in HQ}; rv=[P(sim(p25,np.concatenate([rg.choice(np.where(hj==x)[0],cnt[x],replace=False) for x in HQ]))) for _ in range(200)]; say('본부별 대수는 같고 소방서는 무작위 [중앙값, 2.5, 97.5, 최대]',[r1(np.median(rv)),r1(np.percentile(rv,2.5)),r1(np.percentile(rv,97.5)),max(rv)])
F_,S_=[s3(x)[1]<o_ for x in (N,s40)]
def ci(a,b,q):
    z=pd.DataFrame({'c':hc[q],'d':(a.astype(float)-b)[q]}).groupby('c').d.agg(['sum','size']).values; g=np.random.default_rng(8); v=[(lambda j:100*z[j,0].sum()/z[j,1].sum())(g.integers(0,len(z),len(z))) for _ in range(4000)]; return [r1(100*a[q].mean()),r1(100*b[q].mean()),r1(np.percentile(v,2.5)),r1(np.percentile(v,97.5)),int(q.sum())]
say('탄 시간별 [새, 특수, 차이 구간, 건수]',{nm:ci(F_,S_,k&(o_>=a)&(o_<b)) for nm,a,b in (('30분 전',0,30),('30~60분',30,60),('60분 이상',60,9e9),('90분 이상',90,9e9))})
c1_=np.maximum(p25['d'].crew.values,p25['d'].dep.values); say('10분 안 구간',ci(F_&(s3(N)[1]<=c1_+10),S_&(s3(s40)[1]<=c1_+10),k)); w_=F_&k; en=s3(N)[1]; say('닿은 화재 [소방대보다 늦은 중앙값, 완진까지 남은 중앙값, 5분 안 남음 %]',[r1(np.median((en-c1_)[w_])),r1(np.median((o_-en)[w_])),r1(100*((o_-en)[w_]<5).mean())])
def rng10(m):
    if m==0: lim(1)
    else: globals().__setitem__('TA',np.where((TA0<=m)|own,TA0,9e5))
    e=sim(p25,N,full=True)[1]; lim(0); return r1(100*((e<o_)&(e<=c1_+10)&k).sum()/k.sum())
say('편도 상한별 10분 안',{m:rng10(m) for m in (0,5,10,15,20,25,30,40,60,90)})
json.dump(OUT,open('out9j.json','w'),ensure_ascii=False,indent=1,default=str)
