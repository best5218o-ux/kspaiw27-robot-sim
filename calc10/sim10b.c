/* 신고 순서대로 처리. 로봇은 차에 실려 소방대와 함께 떠난다.
 X: 로봇 r × 읍면동 g 주행분(보정, 못 가면 9e5) · mu: 화재별 배율(본부·시각) · ov: 관할 소방서에서 갈 때의 주행분(기록 거리, 없으면 -1) · base: 로봇의 소방서 번호
 배정은 예상 주행분(X*mu)으로, 도착은 여기에 화재별 흔들림 z를 곱해 정한다. lim: 편도 한도(관할 안은 늘 간다), only: 관할만 */
#include <math.h>
int sim(int n,const double*t,const int*g,const double*mu,const double*ov,const double*z,const int*own,const double*dp,const double*cr,const double*e,const unsigned char*ok,int m,const int*base,int ng,const double*X,double q,double lag,double lim,double rest,int ns,const double*sx,const double*sy,double*arr,double*ent,int*who,int*stat){
 double fr[512]; for(int r=0;r<m;r++)fr[r]=-1e18; int hit=0,go=0,no=0,early=0;
 for(int i=0;i<n;i++){ if(arr){arr[i]=1e9;ent[i]=1e9;who[i]=-1;}
  double s=dp[i]+lag,E=e[i]<0?0:(e[i]>2880?2880:e[i]),bd=1e18;int b=-1;
  for(int r=0;r<m;r++){ if(fr[r]>t[i]+s)continue; double x=X[(long)r*ng+g[i]]; if(x>=9e5)continue; int o=base[r]==own[i]; x*=mu[i]; if(o&&ov[i]>=0)x=ov[i]; if(!o&&x>lim)continue; if(x<bd){bd=x;b=r;} }
  if(b<0){no++;continue;} go++; double d=bd; if(ns){double y=sy[ns-1]; if(bd<=sx[0])y=sy[0]; else for(int k=1;k<ns;k++)if(bd<=sx[k]){y=sy[k-1]+(sy[k]-sy[k-1])*(bd-sx[k-1])/(sx[k]-sx[k-1]);break;} d=bd*exp(y*z[i]-y*y/2);} double a=s+d,in=a+q,rem=E-s;
  if(arr){arr[i]=a;ent[i]=in;who[i]=b;}
  if(ok[i]&&in<E){hit++; if(in<=cr[i]+10)early++; fr[b]=t[i]+E+d+rest;}
  else fr[b]=t[i]+(E>s?E:s)+(rem>0?(rem<d?rem:d):0); }
 stat[0]=go;stat[1]=no;stat[2]=early; return hit; }
