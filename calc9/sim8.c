#include <math.h>
/* 사건을 신고 순서대로 처리. 로봇은 차에 실린 채 소방대와 같은 때 떠난다.
   도착 = 출동 + 주행 d. 투입 = max(도착 + 세팅 q, 소방대 도착 + 투입 결정 dec). 완진 전에 투입되면 1.
   꺼지면 되돌린다. 투입된 로봇만 rest분 충전한다(chg=1이면 투입되지 않아도 충전).
   T: 로봇r×센터 주행분, ride: 그 센터 첫 출동차에 실려 대원과 함께 가면 1 */
int sim(int n,const double*t,const int*c,const double*w,const double*dp,const double*cr,const double*e,const unsigned char*ok,int m,int nc,const double*T,double q,double dec,const unsigned char*ride,double rest,int chg,int req,int add,double*arr,double*ent,int*who,int*stat){
  double fr[512]; for(int r=0;r<m;r++)fr[r]=-1e18; int hit=0,go=0,no=0;
  for(int i=0;i<n;i++){ if(arr){arr[i]=1e9;ent[i]=1e9;who[i]=-1;} if(req&&!ok[i])continue;
    double s=req&&cr[i]>dp[i]?cr[i]:dp[i],E=e[i]<0?0:(e[i]>2880?2880:e[i]),bd=1e18;int b=-1;
    for(int r=0;r<m;r++){ if(fr[r]>t[i]+s)continue; double x=T[(long)r*nc+c[i]]; if(x>=9e5)continue;
      double d=(ride[(long)r*nc+c[i]]&&!req)?w[i]:(add?x+w[i]:sqrt(x*x+w[i]*w[i])); if(d<bd){bd=d;b=r;} }
    if(b<0){no++;continue;} go++; double a=s+bd,in=a+q,g=cr[i]+dec,rem=E-s; if(g>in)in=g;
    if(arr){arr[i]=a;ent[i]=in;who[i]=b;}
    if(ok[i]&&in<E){hit++;fr[b]=t[i]+E+bd+rest;}
    else fr[b]=t[i]+(E>s?E:s)+(rem>0?(rem<bd?rem:bd)+(chg?rest:0):0); }
  if(stat){stat[0]=go;stat[1]=no;} return hit; }
