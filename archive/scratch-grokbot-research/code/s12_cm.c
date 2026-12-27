/* s12_cm.c - variant of cm_tiny.c for the section-12 checks (illustrative, not drop-in).
   Adds: (1) hash tables that GROW by doubling with copy-on-miss (function-preserving at the growth instant),
         (2) an optional APM / secondary-estimation stage, (3) per-byte cost statistics ("easy bytes").
   usage: s12_cm FILE NBYTES MAX_BUDGET GROW START_BUDGET APM HOLDOUT */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#define NT 8
#define NI (NT+2)
static uint32_t H(uint32_t x){x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;x^=x>>16;return x;}
static float stretch(float p){return logf(p/(1.f-p));}
static float squash(float x){if(x>30)x=30;if(x<-30)x=-30;return 1.f/(1.f+expf(-x));}
static uint16_t*TP[NT]; static uint8_t*TN[NT]; static uint32_t mask, mask0, maxmask; static long filled=0;
static uint32_t*MT; static uint32_t mmask; static float W[256][NI]; static uint8_t*buf; static long pos=0;
static uint32_t h[NT]; static long mptr=0; static int mlen=0; static float st[NI]; static uint32_t idx[NT];
static int grow=0; static uint16_t apm[256][33]; static int use_apm=0;
static void ctx_update(int c){
  buf[pos++]=(uint8_t)c;
  for(int i=NT-2;i>=1;i--){uint32_t x=0;for(int k=1;k<=i&&pos-k>=0;k++)x=H(x*0x01000193U+buf[pos-k]+(uint32_t)i*0x9E3779B1U);h[i]=x;}
  h[0]=0; static uint32_t wh=0,pwh=0; int a=(c>='a'&&c<='z')||(c>='A'&&c<='Z');
  if(a)wh=H(wh*31+(c|32)); else if(wh){pwh=wh;wh=0;} h[NT-1]=H(wh+pwh*0x2545F491U+7);
  if(mlen>0&&mptr<pos-1&&buf[mptr]==(uint8_t)c){mlen++;mptr++;if(mlen>63)mlen=63;}else mlen=0;
  if(pos>=6){uint32_t k=0;for(int j=1;j<=6;j++)k=H(k+buf[pos-j]);k&=mmask;
    if(mlen==0&&MT[k]>0){mptr=MT[k];int L=0;while(L<32&&mptr-1-L>=0&&buf[mptr-1-L]==buf[pos-1-L])L++;mlen=L>=6?L:0;} MT[k]=(uint32_t)pos;}
}
static uint32_t slot(int i,uint32_t hv){
  uint32_t full=hv&mask;
  if(grow && TN[i][full]==0){ uint32_t m=mask; while(m>mask0){ m>>=1; uint32_t par=hv&m; if(TN[i][par]){TP[i][full]=TP[i][par];TN[i][full]=TN[i][par];if(i==NT-2)filled++;break;} } }
  return full;
}
static float predict(int c0,int b){
  for(int i=0;i<NT;i++){idx[i]=slot(i,H(h[i]^(uint32_t)(c0*0x9E3779B1U+i)));st[i]=stretch((TP[i][idx[i]]+0.5f)/65536.f);}
  st[NT]=0; if(mlen>0){int eb=(buf[mptr]>>(7-b))&1;int hi=(buf[mptr]+256)>>(8-b);if(hi==c0){float s=fminf((float)mlen,32.f)/4.f;st[NT]=eb?s:-s;}}
  st[NT+1]=0.3f; float d=0; for(int i=0;i<NI;i++)d+=W[c0][i]*st[i]; return d;
}
int main(int argc,char**argv){
  if(argc<8){fprintf(stderr,"args\n");return 1;}
  FILE*f=fopen(argv[1],"rb"); long N=atol(argv[2]); double maxb=atof(argv[3]); grow=atoi(argv[4]); double startb=atof(argv[5]); use_apm=atoi(argv[6]); double hold=atof(argv[7]);
  uint8_t*text=malloc(N); N=fread(text,1,N,f); fclose(f);
  uint32_t ms=1; while((double)(ms*2)*4<=maxb*0.2) ms*=2; MT=calloc(ms,4); mmask=ms-1;
  uint32_t slots=1; while((double)(slots*2)*3*NT<=maxb*0.8) slots*=2; maxmask=slots-1;
  uint32_t s0=1; while((double)(s0*2)*3*NT<=startb*0.8) s0*=2; mask0=(grow? s0:slots)-1; mask=mask0;
  for(int i=0;i<NT;i++){TP[i]=malloc(slots*2);TN[i]=calloc(slots,1);for(uint32_t s=0;s<slots;s++)TP[i][s]=32768;}
  for(int a=0;a<256;a++)for(int i=0;i<NI;i++)W[a][i]=(i<NT)?0.3f:0.f;
  for(int a=0;a<256;a++)for(int j=0;j<33;j++)apm[a][j]=(uint16_t)(65535.f*squash((j-16)/2.f));
  buf=malloc(N+16); long hs=(long)(N*(1-hold)); double cost=0,hc=0, area=0; int ngrow=0;
  double *bc=malloc(sizeof(double)*N);
  for(long t=0;t<N;t++){ int c=text[t],c0=1; double bcost=0;
    for(int b=0;b<8;b++){int bit=(c>>(7-b))&1; float dot=predict(c0,b); float p=squash(dot);
      float pa=p; int lo=0; float wt=0;
      if(use_apm){ float s=fmaxf(-7.99f,fminf(7.99f,dot)); float pos_=(s+8.f)*2.f; lo=(int)pos_; wt=pos_-lo; pa=((1-wt)*apm[c0][lo]+wt*apm[c0][lo+1])/65536.f; p=(p+3*pa)/4.f; }
      if(p<1e-4f)p=1e-4f; if(p>1-1e-4f)p=1-1e-4f; double l=-log2(bit?p:1-p); bcost+=l;
      float e=(float)bit-squash(dot); for(int i=0;i<NI;i++)W[c0][i]+=0.005f*e*st[i];
      for(int i=0;i<NT;i++){uint8_t n=TN[i][idx[i]];float q=TP[i][idx[i]];q+=((bit?65535.f:0.f)-q)/(n+1.6f);TP[i][idx[i]]=(uint16_t)q;if(n==0&&i==NT-2)filled++;if(n<60)TN[i][idx[i]]=n+1;}
      if(use_apm){ int tgt=bit?65535:0; apm[c0][lo]+=(int)((tgt-apm[c0][lo])*(1-wt))>>6; apm[c0][lo+1]+=(int)((tgt-apm[c0][lo+1])*wt)>>6; }
      c0=c0*2+bit; }
    cost+=bcost; if(t>=hs)hc+=bcost; bc[t]=bcost; ctx_update(c);
    area+=(double)(mask+1)*3*NT+ms*4.0;
    if(grow && mask<maxmask && filled>(long)((mask+1)*0.5)){ mask=mask*2+1; ngrow++; }
  }
  /* easy-byte statistics */
  long e25=0,e50=0,e100=0; for(long t=0;t<N;t++){if(bc[t]<0.25)e25++; if(bc[t]<0.5)e50++; if(bc[t]<1.0)e100++;}
  double *srt=malloc(sizeof(double)*N); memcpy(srt,bc,sizeof(double)*N);
  int cmp(const void*a,const void*b){double x=*(double*)a,y=*(double*)b;return x<y?1:(x>y?-1:0);} qsort(srt,N,sizeof(double),cmp);
  double top=0; for(long t=0;t<N/5;t++)top+=srt[t];
  printf("grow=%d apm=%d final_tables=%.2fMiB avg_tables=%.2fMiB growths=%d bpb=%.4f last%.0f%%=%.4f | bytes<0.25bit %.1f%% <0.5bit %.1f%% <1bit %.1f%% | hardest 20%% of bytes carry %.1f%% of bits\n",
    grow,use_apm,((mask+1.0)*3*NT+ms*4.0)/1048576.0, area/N/1048576.0, ngrow, cost/N, hold*100, hc/(N-hs), 100.0*e25/N,100.0*e50/N,100.0*e100/N, 100.0*top/cost);
  return 0; }
