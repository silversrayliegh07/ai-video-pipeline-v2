/* Draws textured rectangles in 3D space, with depth, soft edges and burn holes. Used by engine.py. */
#include <math.h>
#include <stdint.h>
typedef struct{float A[9];float gain[3];float alpha;float fog[3];float fogd,fog0;int add;int np;float poly[24];float hx,hy,hr,hasp;int x0,y0,x1,y1;float edge;float lodb;}Q;
static inline float cl(float v,float a,float b){return v<a?a:v>b?b:v;}
void clearfb(uint8_t*fb,float*zb,int n){for(int i=0;i<n;i++){zb[i]=1e9f;fb[i*3]=fb[i*3+1]=fb[i*3+2]=0;}}
static inline void samp(const uint8_t*t,int w,int h,float u,float v,float*o){
 float x=u*w-.5f,y=v*h-.5f;x=cl(x,0,w-1.001f);y=cl(y,0,h-1.001f);int xi=(int)x,yi=(int)y;float fx=x-xi,fy=y-yi;
 int xj=xi+1<w?xi+1:xi,yj=yi+1<h?yi+1:yi;const uint8_t*a=t+4*(yi*w+xi),*b=t+4*(yi*w+xj),*c=t+4*(yj*w+xi),*d=t+4*(yj*w+xj);
 float wa=(1-fx)*(1-fy),wb=fx*(1-fy),wc=(1-fx)*fy,wd=fx*fy;for(int k=0;k<4;k++)o[k]=a[k]*wa+b[k]*wb+c[k]*wc+d[k]*wd;}
void quad(uint8_t*fb,float*zb,int W,const Q*q,const uint8_t**mip,const int*mw,const int*mh,int nm){
 const float*A=q->A;
 for(int y=q->y0;y<q->y1;y++){
  float a0=A[0]*q->x0+A[1]*y+A[2],a1=A[3]*q->x0+A[4]*y+A[5],a2=A[6]*q->x0+A[7]*y+A[8];
  uint8_t*f=fb+3*(y*W+q->x0);float*z=zb+y*W+q->x0;
  for(int x=q->x0;x<q->x1;x++,f+=3,z++,a0+=A[0],a1+=A[3],a2+=A[6]){
   if(a2<=1e-6f)continue;float t=1.f/a2;if(t<.05f||t>=*z)continue;
   float u=a0*t,v=a1*t;if(u<0||u>1||v<0||v>1)continue;
   float ux=(A[0]-u*A[6])*t,uy=(A[1]-u*A[7])*t,vx=(A[3]-v*A[6])*t,vy=(A[4]-v*A[7])*t;
   float al=q->alpha;
   if(q->edge>0){float gu=fabsf(ux)+fabsf(uy)+1e-9f,gv=fabsf(vx)+fabsf(vy)+1e-9f;
     float e=fminf(fminf(u,1-u)/gu,fminf(v,1-v)/gv);al*=cl(e+.15f,0,1);}
   if(q->np){int in=1;float md=1e9f;for(int k=0;k<q->np;k++){const float*p=q->poly+3*k;float d=p[0]*u+p[1]*v+p[2];if(d<0){in=0;break;}float g=fabsf(p[0]*ux+p[1]*vx)+fabsf(p[0]*uy+p[1]*vy)+1e-9f;if(d/g<md)md=d/g;}
     if(!in)continue;al*=cl(md+.15f,0,1);}
   float s[4],glow=0,dark=1;
   if(q->hr>0){float dx=(u-q->hx)*q->hasp,dy=v-q->hy;float r=sqrtf(dx*dx+dy*dy),th=atan2f(dy,dx);
     float R=q->hr*(1+.10f*sinf(5*th+1.3f)+.07f*sinf(9*th+.4f)+.05f*sinf(17*th)+.03f*sinf(31*th+2));
     if(r<R)continue;float e=(r-R)/.012f;if(e<1){glow=1-e;}if(e<5)dark=.12f+.88f*cl((e-1)/4,0,1);}
   float fw=mw[0],fh=mh[0];float fp=fmaxf(hypotf(ux*fw,vx*fh),hypotf(uy*fw,vy*fh));
   float lod=fp>1?log2f(fp)+q->lodb:0;lod=cl(lod,0,nm-1);int l=(int)lod;float lf=lod-l;
   samp(mip[l],mw[l],mh[l],u,v,s);if(lf>.05f&&l+1<nm){float s2[4];samp(mip[l+1],mw[l+1],mh[l+1],u,v,s2);for(int k=0;k<4;k++)s[k]+=(s2[k]-s[k])*lf;}
   if(s[3]<1)continue;
   float ta=s[3]/255.f*al;float fo=q->fogd>0?1-expf(-q->fogd*fmaxf(0,t-q->fog0)):0;
   for(int k=0;k<3;k++){float c=s[k]*q->gain[k]*al*dark;if(glow>0){static const float gc[3]={60,150,255};c+=(gc[k]*1.2f-c)*glow;}
     if(q->add){c*=1-fo;c+=f[k];}else{c=c*(1-fo)+q->fog[k]*fo*ta;c+=f[k]*(1-ta);}
     f[k]=c>255?255:(uint8_t)(c+.5f);}
   if(!q->add&&ta>.97f)*z=t;
  }}}
void accum(uint16_t*a,const uint8_t*f,int n){for(int i=0;i<n;i++)a[i]+=f[i];}
