// 3차원 연기·불꽃 유체 계산(안정 유체법 + 와도 보강)과 스프라이트 렌더링. mode 0: 계속 타는 불꽃(반복), mode 1: 연기 덩어리(생겨서 흩어짐)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <omp.h>
#define NX 96
#define NZ 96
static int NY=144;
#define I(x,y,z) ((x)+NX*((y)+(size_t)NY*(z)))
typedef float F; static size_t N; static F *u,*v,*w,*T,*S,*u0,*v0,*w0,*T0,*S0,*p,*dv,*cx,*cy,*cz,*cm;
static F* al(){F*a=calloc(N,4);return a;}
static inline F cl(F x,F a,F b){return x<a?a:(x>b?b:x);}
static F smp(const F*f,F x,F y,F z){x=cl(x,0.5f,NX-1.5f);y=cl(y,0.5f,NY-1.5f);z=cl(z,0.5f,NZ-1.5f);int i=x,j=y,k=z;F a=x-i,b=y-j,c=z-k;size_t q=I(i,j,k);
 F c00=f[q]*(1-a)+f[q+1]*a,c10=f[q+NX]*(1-a)+f[q+NX+1]*a,c01=f[q+(size_t)NX*NY]*(1-a)+f[q+(size_t)NX*NY+1]*a,c11=f[q+(size_t)NX*NY+NX]*(1-a)+f[q+(size_t)NX*NY+NX+1]*a;return (c00*(1-b)+c10*b)*(1-c)+(c01*(1-b)+c11*b)*c;}
static void adv(F*d,const F*s,F dt,F dis){
#pragma omp parallel for
 for(int k=1;k<NZ-1;k++)for(int j=1;j<NY-1;j++)for(int i=1;i<NX-1;i++){size_t q=I(i,j,k);
  F x=i-.5f*dt*u0[q],y=j-.5f*dt*v0[q],z=k-.5f*dt*w0[q];F a=smp(u0,x,y,z),b=smp(v0,x,y,z),c=smp(w0,x,y,z);x=i-dt*a;y=j-dt*b;z=k-dt*c;F f1=smp(s,x,y,z);
  // 맥코맥 보정
  F bx=x+dt*a,by=y+dt*b,bz=z+dt*c;F f0=smp(s,bx,by,bz);F r=f1+.45f*(s[q]-f0);int ii=cl(x,0,NX-2),jj=cl(y,0,NY-2),kk=cl(z,0,NZ-2);size_t m=I(ii,jj,kk);F lo=1e9,hi=-1e9;for(int h=0;h<8;h++){F t=s[m+(h&1)+((h>>1)&1)*NX+((h>>2)&1)*(size_t)NX*NY];if(t<lo)lo=t;if(t>hi)hi=t;}
  d[q]=cl(r,lo,hi)*dis;}}
static void proj(int it){
#pragma omp parallel for
 for(int k=1;k<NZ-1;k++)for(int j=1;j<NY-1;j++)for(int i=1;i<NX-1;i++){size_t q=I(i,j,k);dv[q]=-.5f*(u[q+1]-u[q-1]+v[q+NX]-v[q-NX]+w[q+(size_t)NX*NY]-w[q-(size_t)NX*NY]);}
 F om=1.8f;for(int n=0;n<it;n++)for(int c=0;c<2;c++){
#pragma omp parallel for
  for(int k=1;k<NZ-1;k++)for(int j=1;j<NY-1;j++)for(int i=1+((j+k+c)&1);i<NX-1;i+=2){size_t q=I(i,j,k);F s=dv[q]+p[q-1]+p[q+1]+(j>1?p[q-NX]:p[q])+p[q+NX]+p[q-(size_t)NX*NY]+p[q+(size_t)NX*NY];p[q]+=om*(s/6-p[q]);}}
#pragma omp parallel for
 for(int k=1;k<NZ-1;k++)for(int j=1;j<NY-1;j++)for(int i=1;i<NX-1;i++){size_t q=I(i,j,k);u[q]-=.5f*(p[q+1]-p[q-1]);v[q]-=.5f*(p[q+NX]-p[q-NX]);w[q]-=.5f*(p[q+(size_t)NX*NY]-p[q-(size_t)NX*NY]);}}
static void vort(F e,F dt){size_t Y=NX,Z=(size_t)NX*NY;
#pragma omp parallel for
 for(int k=1;k<NZ-1;k++)for(int j=1;j<NY-1;j++)for(int i=1;i<NX-1;i++){size_t q=I(i,j,k);cx[q]=.5f*(w[q+Y]-w[q-Y]-v[q+Z]+v[q-Z]);cy[q]=.5f*(u[q+Z]-u[q-Z]-w[q+1]+w[q-1]);cz[q]=.5f*(v[q+1]-v[q-1]-u[q+Y]+u[q-Y]);cm[q]=sqrtf(cx[q]*cx[q]+cy[q]*cy[q]+cz[q]*cz[q]);}
#pragma omp parallel for
 for(int k=2;k<NZ-2;k++)for(int j=2;j<NY-2;j++)for(int i=2;i<NX-2;i++){size_t q=I(i,j,k);F a=cm[q+1]-cm[q-1],b=cm[q+Y]-cm[q-Y],c=cm[q+Z]-cm[q-Z],l=1.f/(sqrtf(a*a+b*b+c*c)+1e-4f);a*=l;b*=l;c*=l;u[q]+=dt*e*(b*cz[q]-c*cy[q]);v[q]+=dt*e*(c*cx[q]-a*cz[q]);w[q]+=dt*e*(a*cy[q]-b*cx[q]);}}
static unsigned sd=7;static F rn(){sd=sd*1664525u+1013904223u;return (sd>>8)/16777216.f;}
static F hsh(int x,int y,int z){unsigned h=x*374761393u+y*668265263u+z*2147483647u;h=(h^(h>>13))*1274126177u;return ((h^(h>>16))&0xffff)/65535.f;}
static F nz(F x,F y,F z){int i=floorf(x),j=floorf(y),k=floorf(z);F a=x-i,b=y-j,c=z-k;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);F r=0;for(int h=0;h<8;h++){int q=h&1,s=(h>>1)&1,t=(h>>2)&1;r+=hsh(i+q,j+s,k+t)*(q?a:1-a)*(s?b:1-b)*(t?c:1-c);}return r;}
static F fbm(F x,F y,F z){return .5f*nz(x,y,z)+.28f*nz(2.1f*x,2.1f*y,2.1f*z)+.22f*nz(4.3f*x,4.3f*y,4.3f*z);}
#define R 256
static void bb(F t,F*c){ // 온도(0~1)를 불꽃 색으로
 c[0]=powf(cl(t*1.9f,0,4),1.35f)*1.9f;c[1]=powf(cl(t*1.75f-.22f,0,4),2.1f)*1.15f;c[2]=powf(cl(t*1.7f-.62f,0,4),2.6f)*.7f;}
static F *tl,*tt,*tr;
static void render(FILE*o,int mode,F yc,F span){ static F im[R*R*4];F px=span/R;
 if(mode){F K=.085f; // 빛의 투과: 오른쪽, 위, 왼쪽
#pragma omp parallel for
  for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++){F a=0;for(int i=NX-1;i>=0;i--){size_t q=I(i,j,k);a+=S[q];tr[q]=expf(-K*a);}a=0;for(int i=0;i<NX;i++){size_t q=I(i,j,k);a+=S[q];tl[q]=expf(-K*a);}}
#pragma omp parallel for
  for(int k=0;k<NZ;k++)for(int i=0;i<NX;i++){F a=0;for(int j=NY-1;j>=0;j--){size_t q=I(i,j,k);a+=S[q];tt[q]=expf(-K*a);}}}
#pragma omp parallel for
 for(int y=0;y<R;y++)for(int x=0;x<R;x++){F X=NX/2.f+(x+.5f-R/2)*px,Y=yc+(R/2-y-.5f)*px;F tr_=1,c[3]={0,0,0};if(X>1&&X<NX-2&&Y>1&&Y<NY-2)for(F z=NZ-2;z>1;z-=.75f){F s=smp(S,X,Y,z);if(mode){if(s<.002f)continue;F a=1-expf(-s*.26f*.75f);c[0]+=tr_*a*smp(tr,X,Y,z);c[1]+=tr_*a*smp(tt,X,Y,z);c[2]+=tr_*a*smp(tl,X,Y,z);tr_*=1-a;}
   else{F t=smp(T,X,Y,z);F e[3]={0,0,0};if(t>.12f)bb(t,e);F a=1-expf(-(s*.05f+cl(t-.15f,0,1)*.05f)*.75f);for(int h=0;h<3;h++)c[h]+=tr_*e[h]*.05f;tr_*=1-a;}if(tr_<.004f)break;}
  F*q=im+4*(y*R+x);q[0]=c[0];q[1]=c[1];q[2]=c[2];q[3]=1-tr_;}
 fwrite(im,4,R*R*4,o);}
int main(int c,char**a){int mode=atoi(a[1]);int frames=atoi(a[3]);sd=c>4?atoi(a[4]):7;NY=mode?128:144;N=(size_t)NX*NY*NZ;F**al_[]={&u,&v,&w,&T,&S,&u0,&v0,&w0,&T0,&S0,&p,&dv,&cx,&cy,&cz,&cm,&tl,&tt,&tr};for(int i=0;i<19;i++)*al_[i]=al();FILE*o=fopen(a[2],"wb");F dt=1.f;int warm=mode?0:150,sub=mode?3:2,n=0;F off=rn()*50;F yc=NY/2.f;
 for(int s=0;n<frames;s++){F tm=s*.035f+off;
  if(!mode){F r=17;
#pragma omp parallel for
   for(int k=1;k<NZ-1;k++)for(int j=2;j<9;j++)for(int i=1;i<NX-1;i++){F x=i-NX/2.f,z=k-NZ/2.f,d=sqrtf(x*x+z*z);if(d<r+4){F f=cl((r+3-d)/6,0,1)*cl(fbm(i*.09f,j*.12f-tm*3.2f,k*.09f+tm*1.4f)*2.6f-.62f,0,1);size_t q=I(i,j,k);if(f>T[q])T[q]=T[q]*.45f+f*.55f*1.25f;S[q]+=f*.08f;u[q]+=(nz(i*.1f,tm*4,k*.1f)-.5f)*.35f-x*.004f;w[q]+=(nz(i*.1f+40,tm*4,k*.1f)-.5f)*.35f-z*.004f;}}}
  else{
   if(s<10){
#pragma omp parallel for
   for(int k=1;k<NZ-1;k++)for(int j=1;j<NY-1;j++)for(int i=1;i<NX-1;i++){F x=i-NX/2.f,y=j-52,z=k-NZ/2.f,d=sqrtf(x*x+y*y+z*z)+(fbm(i*.075f+off,j*.075f,k*.075f)-.5f)*34+(fbm(i*.2f+off,j*.2f,k*.2f)-.5f)*12;F r=15;if(d<r){size_t q=I(i,j,k);F f=cl((r-d)/3.5f,0,1);S[q]=fmaxf(S[q],f);T[q]=fmaxf(T[q],f*.6f);}}}
   F am=.085f*expf(-s*.012f);
#pragma omp parallel for
   for(int k=1;k<NZ-1;k++)for(int j=1;j<NY-1;j++)for(int i=1;i<NX-1;i++){size_t q=I(i,j,k);if(S[q]<.01f)continue;F a=i*.085f+off,b=j*.085f-s*.01f,c=k*.085f+s*.02f;u[q]+=am*(nz(a,b,c)-.5f)*2;v[q]+=am*(nz(a+31,b,c)-.5f)*2;w[q]+=am*(nz(a,b+57,c)-.5f)*2;F x=i-NX/2.f,y=j-yc,z=k-NZ/2.f;F e=.0009f;u[q]+=x*e;v[q]+=y*e;w[q]+=z*e;}}
#pragma omp parallel for
  for(size_t q=0;q<N;q++){v[q]+=dt*(mode?.03f:.105f)*T[q]-dt*.004f*S[q];}
  vort(mode?.24f:.26f,dt);proj(mode?26:22);
  F*x;x=u;u=u0;u0=x;x=v;v=v0;v0=x;x=w;w=w0;w0=x;x=T;T=T0;T0=x;x=S;S=S0;S0=x;adv(u,u0,dt,.998f);adv(v,v0,dt,.998f);adv(w,w0,dt,.998f);adv(T,T0,dt,1);adv(S,S0,dt,mode?.9935f:.985f);
#pragma omp parallel for
  for(size_t q=0;q<N;q++){F t=T[q];T[q]=mode?t*.988f:cl(t-(.006f+.030f*t*t*t*t+.009f*(1-t)),0,3);if(T[q]<0)T[q]=0;}
  if(mode){double m=0,my=0;for(size_t q=0;q<N;q++){m+=S[q];my+=S[q]*((q/NX)%NY);}F y=my/(m+1e-6);yc=yc==NY/2.f&&s==0?y:yc*.8f+y*.2f;}
  if(s>=warm&&(s-warm)%sub==0){F pr=(F)n/frames;render(o,mode,mode?yc:66,mode?(62+30*sqrtf(pr)):132);n++;if(n%16==0){fprintf(stderr,"%d ",n);}}}
 fclose(o);return 0;}
