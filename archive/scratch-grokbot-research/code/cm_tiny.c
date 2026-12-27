/* cm_tiny.c - a tiny PAQ-style context-mixing byte model (illustrative, not drop-in).
   usage: cm_tiny FILE NBYTES BUDGET_BYTES USE_MATCH GEN_LEN TEMP SEED [LR] [HOLDOUT_FRACTION]
   Prints online (prequential) bits per byte, then optionally a sample generated with frozen weights. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#define NT 8            /* order0..order6 + word context */
#define NI (NT + 2)     /* + match input + bias */
static uint32_t H(uint32_t x){x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;x^=x>>16;return x;}
static float stretch(float p){return logf(p/(1.f-p));}
static float squash(float x){if(x>30)x=30;if(x<-30)x=-30;return 1.f/(1.f+expf(-x));}
typedef struct{uint16_t*p;uint8_t*n;uint32_t mask;}Tab;
static Tab T[NT]; static uint32_t *MT; static uint32_t mmask; static float W[256][NI];
static uint8_t *buf; static long pos=0; static uint32_t h[NT]; static long mptr=0; static int mlen=0; static int use_match=1;
static float st[NI]; static float LR=0.02f; static uint32_t idx[NT];
static void ctx_update(int c, int insert){
  buf[pos++]=(uint8_t)c;
  for(int i=NT-2;i>=1;i--){ uint32_t x=0; for(int k=1;k<=i && pos-k>=0;k++) x=H(x*0x01000193U+buf[pos-k]+(uint32_t)i*0x9E3779B1U); h[i]=x; }
  h[0]=0;
  static uint32_t wh=0, pwh=0; int a=(c>='a'&&c<='z')||(c>='A'&&c<='Z');
  if(a){ wh=H(wh*31+(c|32)); } else if(wh){ pwh=wh; wh=0; }
  h[NT-1]=H(wh+pwh*0x2545F491U+7);
  if(use_match){
    if(mlen>0 && mptr<pos-1 && buf[mptr]==(uint8_t)c){ mlen++; mptr++; if(mlen>63)mlen=63; } else mlen=0;
    if(pos>=6){ uint32_t k=0; for(int j=1;j<=6;j++) k=H(k+buf[pos-j]); k&=mmask;
      if(mlen==0 && MT[k]>0){ mptr=MT[k]; int L=0; while(L<32 && mptr-1-L>=0 && pos-1-L>=0 && buf[mptr-1-L]==buf[pos-1-L]) L++; mlen=L>=6?L:0; }
      if(insert) MT[k]=(uint32_t)pos; }
  }
}
static float predict(int c0, int bitpos){
  for(int i=0;i<NT;i++){ idx[i]=H(h[i]^(uint32_t)(c0*0x9E3779B1U+i))&T[i].mask; float p=(T[i].p[idx[i]]+0.5f)/65536.f; st[i]=stretch(p); }
  st[NT]=0.f;
  if(use_match && mlen>0){ int eb=(buf[mptr]>>(7-bitpos))&1; int exp_hi=(buf[mptr]+256)>>(8-bitpos); if(exp_hi==c0){ float s=fminf((float)mlen,32.f)/4.f; st[NT]=eb?s:-s; } }
  st[NT+1]=0.3f; float d=0; for(int i=0;i<NI;i++) d+=W[c0][i]*st[i]; return d;
}
static void update(int c0,int bit,float p){
  float e=(float)bit-p; for(int i=0;i<NI;i++) W[c0][i]+=LR*e*st[i];
  for(int i=0;i<NT;i++){ uint8_t n=T[i].n[idx[i]]; float q=T[i].p[idx[i]]; q+=((bit?65535.f:0.f)-q)/(n+1.6f); T[i].p[idx[i]]=(uint16_t)q; if(n<60)T[i].n[idx[i]]=n+1; }
}
int main(int argc,char**argv){
  if(argc<8){fprintf(stderr,"args\n");return 1;}
  FILE*f=fopen(argv[1],"rb"); long N=atol(argv[2]); double budget=atof(argv[3]); use_match=atoi(argv[4]); int G=atoi(argv[5]); float temp=atof(argv[6]); srand(atoi(argv[7])); if(argc>8) LR=atof(argv[8]); double hold=(argc>9)?atof(argv[9]):1.0;
  uint8_t*text=malloc(N); N=fread(text,1,N,f); fclose(f);
  double tb=budget*(use_match?0.8:1.0); uint32_t slots=1; while((double)(slots*2)*3*NT<=tb) slots*=2;
  for(int i=0;i<NT;i++){T[i].p=malloc(slots*2);T[i].n=calloc(slots,1);T[i].mask=slots-1;for(uint32_t s=0;s<slots;s++)T[i].p[s]=32768;}
  uint32_t ms=1; if(use_match){ while((double)(ms*2)*4<=budget*0.2) ms*=2; } MT=calloc(ms,4); mmask=ms-1;
  for(int a=0;a<256;a++)for(int i=0;i<NI;i++)W[a][i]=(i<NT)?0.3f:0.f;
  buf=malloc(N+G+16);
  double model_bytes=(double)slots*3*NT+(use_match?ms*4.0:0)+256.0*NI*4;
  double cost=0, hcost=0; long hstart=(long)(N*(1.0-hold)); for(long t=0;t<N;t++){ int c=text[t], c0=1;
    for(int b=0;b<8;b++){ int bit=(c>>(7-b))&1; float p=squash(predict(c0,b)); if(p<1e-4f)p=1e-4f; if(p>1-1e-4f)p=1-1e-4f; {double l=-log2(bit?p:1-p); cost+=l; if(t>=hstart) hcost+=l;} update(c0,bit,p); c0=c0*2+bit; }
    ctx_update(c,1); }
  printf("bytes=%ld model_bytes=%.0f (%.2f MiB; tables %u slots x %d, match %u) match=%d online_bpb=%.4f last_%.0f%%_bpb=%.4f\n",N,model_bytes,model_bytes/1048576.0,slots,NT,use_match?ms:0,use_match,cost/N,hold*100,hcost/(N-hstart));
  if(G>0){ const char*pr="\n\nThe "; for(const char*q=pr;*q;q++) ctx_update(*q,0); printf("SAMPLE (frozen, T=%.2f): The ",temp);
    for(int g=0;g<G;g++){ int c0=1; for(int b=0;b<8;b++){ float p=squash(predict(c0,b)/temp); int bit=((float)rand()/RAND_MAX)<p; c0=c0*2+bit; } int c=c0&255; putchar(c=='\n'?' ':c); ctx_update(c,0);} printf("\n"); }
  return 0; }
