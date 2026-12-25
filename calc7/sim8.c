#include <math.h>
/* 사건을 신고 순서대로 처리. T: 로봇r×센터 주행분, Q: 로봇r×센터 준비분, ride: 첫 출동차에 실려 대원과 함께 가면 1 */
int sim(int n,const double*t,const int*c,const double*w,const double*dp,const double*cr,const double*e,const unsigned char*ok,int m,int nc,const double*T,const double*Q,const unsigned char*ride,double rest,int req,int add,double*arr,int*who,int*stat){
  double fr[512]; for(int r=0;r<m;r++)fr[r]=-1e18; int hit=0,go=0,left=0,no=0;
  for(int i=0;i<n;i++){ if(arr)arr[i]=1e9; if(who)who[i]=-1; if(req&&!ok[i])continue;
    double s=req&&cr[i]>dp[i]?cr[i]:dp[i],E=e[i]<0?0:(e[i]>2880?2880:e[i]),best=1e18,bq=0,bd=0;int b=-1;
    for(int r=0;r<m;r++){ if(fr[r]>t[i]+s)continue; double x=T[(long)r*nc+c[i]]; if(x>=9e5)continue; double q=Q[(long)r*nc+c[i]],d;
      if(ride[(long)r*nc+c[i]]&&!req){d=w[i];q=0;} else d=add?x+w[i]:sqrt(x*x+w[i]*w[i]);
      if(q+d<best){best=q+d;b=r;bq=q;bd=d;} }
    if(b<0){no++;continue;} go++; double a=s+best,rem=E-s-bq; if(rem>0)left++;
    if(arr)arr[i]=a; if(who)who[i]=b;
    if(ok[i]&&a<E){hit++;fr[b]=t[i]+E+bd+rest;} else fr[b]=t[i]+(E>s?E:s)+(rem>0?rem+rest:0); }
  if(stat){stat[0]=go;stat[1]=left;stat[2]=no;} return hit; }
