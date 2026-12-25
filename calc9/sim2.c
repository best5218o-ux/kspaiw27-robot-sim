#include <math.h>
/* 2단계 출동: 신고 때 near=1(관할 또는 편도 m분 안)인 로봇 가운데 가장 가까운 것을 보낸다.
   없으면 소방대 도착 뒤 L분에도 타고 있을 때 본부 전체에서 가장 가까운 것을 부른다. 신고 순서대로 처리하되
   늦게 부르는 것은 그 시각에 비어 있어야 한다. 사건표를 시각순으로 훑도록 미리 (신고, 늦은 호출) 두 줄로 펼쳐 받는다. */
int sim2(int ne,const int*id,const int*late,const double*tt,const double*t,const int*c,const double*w,const double*dp,const double*cr,const double*e,const unsigned char*ok,int m,int nc,const double*T,const unsigned char*near,double q,double rest,double*ent,int*who,int*stat){
  double fr[512]; for(int r=0;r<m;r++)fr[r]=-1e18; int hit=0,go=0,g2=0;
  for(int k=0;k<ne;k++){ int i=id[k]; double E=e[i]<0?0:(e[i]>2880?2880:e[i]),s=tt[k]-t[i],bd=1e18; int b=-1;
    if(late[k]&&(who[i]>=0||s>=E))continue;
    for(int r=0;r<m;r++){ if(fr[r]>tt[k])continue; double x=T[(long)r*nc+c[i]]; if(x>=9e5||(!late[k]&&!near[(long)r*nc+c[i]]))continue; double d=sqrt(x*x+w[i]*w[i]); if(d<bd){bd=d;b=r;} }
    if(b<0)continue; go++; g2+=late[k]; double in=s+bd+q,rem=E-s; if(cr[i]>in)in=cr[i]; who[i]=b; ent[i]=in;
    if(ok[i]&&in<E){hit++;fr[b]=t[i]+E+bd+rest;} else fr[b]=t[i]+(E>s?E:s)+(rem>0?(rem<bd?rem:bd):0); }
  stat[0]=go;stat[1]=g2; return hit; }
