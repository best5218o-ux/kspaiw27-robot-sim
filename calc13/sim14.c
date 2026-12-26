
#include <stdlib.h>
#include <math.h>
/* 갱신 판단. 사건(ev): 화재 i의 k번째 판단. k=0은 소방대가 출동할 때(신고 정보만), k>=1은 소방대 도착 뒤 step분마다(그때까지 불이 꺼지지 않은 화재만).
   보내는 조건: P(도달할 때 타고 있음 | 지금 타고 있음) >= a + b*편도주행분. own0=1이면 첫 판단에서 관할은 늘 보낸다. mode 0은 편도 한도 lim, mode 2는 첫 판단은 한도, w분 뒤에는 조건 없이 보냄 */
static double lg[64];
static double S(const double*P,int K,double T){double x=log(T<7?7:T); if(x>=lg[K-1])return P[K-1]; int k=1; while(lg[k]<x)k++; double u=(x-lg[k-1])/(lg[k]-lg[k-1]); return P[k-1]*(1-u)+P[k]*u;}
int sim(int ne,const int*ei,const int*ek,const double*et,int n,const double*t,const int*g,const double*mu,const double*ov,const int*own,const double*dp,const double*cr,const double*e,const unsigned char*ok,const double*ind,const double*P0,const double*P,const double*QE,const double*HZ,int NH,int K,const double*G,int mode,int own0,double lim,double w,const double*A,const double*B,double a1,double kb,int m,const int*base,int ng,const double*X,double q,double lag,double rest,double*arr,double*ent,int*who,double*wt,double*st){
 for(int k=0;k<K;k++)lg[k]=log(G[k]);
 double fr[2048]; for(int r=0;r<m;r++)fr[r]=-1e18; int hit=0; double go=0,early=0,use=0,trip=0,busy=0,late=0,re=0;
 for(int i=0;i<n;i++){who[i]=-1;arr[i]=ent[i]=1e9;wt[i]=0;}
 for(int j=0;j<ne;j++){ int i=ei[j]; if(who[i]>=0)continue; double now=et[j],s=now-t[i],E=e[i]<0?0:(e[i]>2880?2880:e[i]); if(ek[j]>0&&(!ok[i]||E<=s))continue;
  double bd=1e18;int b=-1,bo=0;
  for(int r=0;r<m;r++){ if(fr[r]>now)continue; double x=X[(long)r*ng+g[i]]; if(x>=9e5)continue; int o=base[r]==own[i]; x*=mu[i]; if(o&&ov[i]>=0)x=ov[i]; if(x<bd){bd=x;b=r;bo=o;} }
  if(b<0)continue;
  int send=0; double T=s+bd+q;
  if(ek[j]==0&&own0&&bo)send=1;
  else if(mode==0)send=ek[j]==0&&bd<=lim;
  else if(mode==2)send=ek[j]==0?bd<=lim:s>=w;
  else {double p=S((ek[j]>0?P:P0)+(long)i*K,K,T); if(ek[j]>0){ if(NH){const double*Q=QE+(long)j*NH; double x=log(bd+q); if(x<=HZ[0])p=Q[0]; else if(x>=HZ[NH-1])p=Q[NH-1]; else {int z=1; while(HZ[z]<x)z++; double u=(x-HZ[z-1])/(HZ[z]-HZ[z-1]); p=Q[z-1]*(1-u)+Q[z]*u;}} else {double c=S(P+(long)i*K,K,s); p=c>1e-9?p/c:1;} } send=ek[j]>0? p>=a1+kb*B[i]*bd : p>=A[i]+B[i]*bd;}
  if(!send)continue;
  go++; if(ek[j]>0)re++; double d=bd,a=s+d,in=a+q+ind[i],rem=E-s; arr[i]=a;ent[i]=in;who[i]=b;wt[i]=s;
  if(ok[i]&&in<E){hit++; use+=E-in; if(in<=cr[i]+10)early++; fr[b]=t[i]+E+d+rest; busy+=E+d-s; trip+=2*d;}
  else {double bk=(rem>0?(rem<d?rem:d):0); fr[b]=t[i]+(E>s?E:s)+bk; busy+=(E>s?E:s)+bk-s; trip+=2*bk;} }
 st[0]=go;st[1]=re;st[2]=early;st[3]=use;st[4]=0;st[5]=busy;st[6]=trip; return hit; }
