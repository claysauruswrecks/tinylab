/* cm_harness.c - falsification-suite copy of archive/scratch-grokbot-research/code/s13_cm.c
   (plan §4.3). Added: monotonic timing and a machine-readable RESULT {json} last line.
   Original s13_cm.c - variant of s12_cm.c for the section-13 checks (illustrative, not drop-in).
   Options: GROW 0=fixed 1=naive copy-on-miss (s12) 2=tag-checked copy 3=grow without inheritance 4=soft inherit (copy p, n=1)
            TAGS 8-bit check tags on orders>=2 (replace on mismatch), DOOR doorkeeper admission (TinyLFU-style),
            DUAL second fast-rate probability per slot as extra mixer inputs,
            EXTRA 0 none, 1 oscillator-phase context table (12 osc x 2 bits + last byte), 4: 6 fast osc x 2 bits + last byte, 5: 4 slow osc x 2 bits + last 2 bytes, 2 control: sparse skip context, 3 control: order-12 hash.
   Memory is held equal: slots per table are chosen from the byte budget using the real bytes per slot.
   env MATCH2=1: second long match model (20-byte hash, equal total match memory); env LLG_R=r: mixer weights kept inside a sphere of radius r.
   env DIFF=1: report how many table slots the held-out tail changed (size of a reversible patch).
   usage: s13_cm FILE NBYTES BUDGET GROW START TAGS DOOR DUAL EXTRA HOLDOUT [COSTDUMP] */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#include <complex.h>
#include <time.h>
#define NB 8
#define NTMAX 13
#define NIMAX (2*NTMAX+3)
static uint32_t H(uint32_t x){x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;x^=x>>16;return x;}
static float stretch(float p){return logf(p/(1.f-p));}
static float squash(float x){if(x>30)x=30;if(x<-30)x=-30;return 1.f/(1.f+expf(-x));}
static int NT, NI; static uint16_t*TP[NTMAX],*TQ[NTMAX]; static uint8_t*TN[NTMAX],*TG[NTMAX];
static uint32_t mask,mask0,maxmask; static long filled=0; static uint8_t*door; static uint32_t dbits; static long dset=0;
static uint32_t*MT; static uint32_t mmask; static float W[256][NIMAX]; static uint8_t*buf; static long pos=0;
static uint32_t h[NTMAX]; static long mptr=0; static int mlen=0; static float st[NIMAX]; static uint32_t idx[NTMAX]; static int upd[NTMAX];
static uint32_t wh=0,pwh=0;
static int grow=0,tags=0,useDoor=0,dual=0,extra=0; static long admitted=0,rejected=0,inherit=0,fresh=0;
static uint32_t*MT2; static long mptr2=0; static int mlen2=0, useM2=0; static float llgR=0;
static double complex osc[16]; static double om[16],ga[16]; static double th[256][16];
static int organs=0; static int bd=0,qp=0,lp=0,sp=0;
static void ctx_update(int c){
  buf[pos++]=(uint8_t)c;
  for(int i=NB-2;i>=1;i--){uint32_t x=0;for(int k=1;k<=i&&pos-k>=0;k++)x=H(x*0x01000193U+buf[pos-k]+(uint32_t)i*0x9E3779B1U);h[i]=x;}
  h[0]=0; int a=(c>='a'&&c<='z')||(c>='A'&&c<='Z');
  if(a)wh=H(wh*31+(c|32)); else if(wh){pwh=wh;wh=0;} h[NB-1]=H(wh+pwh*0x2545F491U+7);
  if(organs){ int ob=NB+(extra?1:0);
    if(c=='('||c=='['||c=='{')bd++; else if(c==')'||c==']'||c=='}')bd--; if(bd<0)bd=0; if(bd>15)bd=15;
    if(c==34)qp^=1;
    if(c==10)lp=0; else lp=(lp+1)&15;
    if(c=='.'||c=='!'||c=='?')sp=0; else sp=(sp+1)&7;
    h[ob+0]=H((uint32_t)bd*0x9E3779B1U+(uint32_t)c*0x85EBCA6BU+0x11U);
    h[ob+1]=H((uint32_t)qp*0x9E3779B1U+(uint32_t)c*0x85EBCA6BU+0x22U);
    h[ob+2]=H((uint32_t)lp*0x9E3779B1U+(uint32_t)c*0x85EBCA6BU+0x33U);
    h[ob+3]=H((uint32_t)sp*0x9E3779B1U+(uint32_t)c*0x85EBCA6BU+0x44U); }
  if(extra==1){ uint32_t q=0; for(int k=0;k<12;k++){ osc[k]=ga[k]*cexp(I*om[k])*osc[k]+cexp(I*th[c][k]);
        double ang=carg(osc[k]); int b=(int)floor((ang+M_PI)/(2*M_PI)*4); if(b>3)b=3; q=q*4+(uint32_t)b; }
      h[NB]=H(q*0x9E3779B1U+c+0x51ED27U); }
  if(extra>=4){ int K=(extra==4)?6:4; int k0=(extra==4)?0:8; uint32_t q=0; for(int k=k0;k<k0+K;k++){ osc[k]=ga[k]*cexp(I*om[k])*osc[k]+cexp(I*th[c][k]);
        double ang=carg(osc[k]); int b=(int)floor((ang+M_PI)/(2*M_PI)*4); if(b>3)b=3; q=q*4+(uint32_t)b; }
      if(extra==4) h[NB]=H(q*0x9E3779B1U+c+0x51ED27U);
      else h[NB]=H(q*0x9E3779B1U+((uint32_t)c<<8|(pos>=2?buf[pos-2]:0))+0x3C6EF372U); }
  if(extra==2){ h[NB]=H(((uint32_t)(pos>=3?buf[pos-2]:0)<<8|(pos>=4?buf[pos-3]:0))*0x2C1B3C6DU+(pos>=5?buf[pos-4]:0)+0x1234567U); }
  if(extra==3){ uint32_t x=0; for(int k=1;k<=12&&pos-k>=0;k++)x=H(x*0x01000193U+buf[pos-k]+0x77U); h[NB]=x; }
  if(mlen>0&&mptr<pos-1&&buf[mptr]==(uint8_t)c){mlen++;mptr++;if(mlen>63)mlen=63;}else mlen=0;
  if(pos>=6){uint32_t k=0;for(int j=1;j<=6;j++)k=H(k+buf[pos-j]);k&=mmask;
    if(mlen==0&&MT[k]>0){mptr=MT[k];int L=0;while(L<32&&mptr-1-L>=0&&buf[mptr-1-L]==buf[pos-1-L])L++;mlen=L>=6?L:0;} MT[k]=(uint32_t)pos;}
  if(useM2){ if(mlen2>0&&mptr2<pos-1&&buf[mptr2]==(uint8_t)c){mlen2++;mptr2++;if(mlen2>255)mlen2=255;}else mlen2=0;
    if(pos>=20){uint32_t k=0;for(int j=1;j<=20;j++)k=H(k*31+buf[pos-j]);k&=mmask;
      if(mlen2==0&&MT2[k]>0){mptr2=MT2[k];int L=0;while(L<64&&mptr2-1-L>=0&&buf[mptr2-1-L]==buf[pos-1-L])L++;mlen2=L>=20?L:0;} MT2[k]=(uint32_t)pos;} }
}
static void resetslot(int i,uint32_t s,uint8_t tg){TP[i][s]=32768;TN[i][s]=0;if(TQ[i])TQ[i][s]=32768;if(TG[i])TG[i][s]=tg;}
static uint32_t slot(int i,uint32_t hv){
  uint32_t full=hv&mask; upd[i]=1; uint8_t tg=(uint8_t)((hv>>24)|1);
  int tagged = tags && i>=2;
  if(tagged && TN[i][full] && TG[i][full]==tg) return full;
  if(!tagged && TN[i][full]) return full;
  /* slot empty, or occupied by another context (tag mismatch) */
  if(TN[i][full] && tagged){
    if(useDoor){ uint32_t b=H(hv*0x9E3779B1U+(uint32_t)i)%dbits; if(!(door[b>>3]&(1<<(b&7)))){ door[b>>3]|=1<<(b&7); dset++; rejected++; upd[i]=0; return full; } }
    admitted++; resetslot(i,full,tg); return full; }
  if(grow && grow!=3){ uint32_t m=mask; while(m>mask0){ m>>=1; uint32_t par=hv&m; if(TN[i][par] && (!(grow==2) || !TG[i] || TG[i][par]==tg)){
        TP[i][full]=TP[i][par]; TN[i][full]=(grow==4)?1:TN[i][par]; if(TQ[i])TQ[i][full]=TQ[i][par]; if(TG[i])TG[i][full]=tg; inherit++; if(i==NB-2)filled++; return full; } } }
  if(grow) fresh++;
  if(TG[i]) TG[i][full]=tg; return full;
}
static float predict(int c0,int b){
  int k=0;
  for(int i=0;i<NT;i++){idx[i]=slot(i,H(h[i]^(uint32_t)(c0*0x9E3779B1U+i)));
    st[k++]= upd[i]? stretch((TP[i][idx[i]]+0.5f)/65536.f):0.f;
    if(dual) st[k++]= upd[i]? stretch((TQ[i][idx[i]]+0.5f)/65536.f):0.f; }
  st[k]=0; if(mlen>0){int eb=(buf[mptr]>>(7-b))&1;int hi=(buf[mptr]+256)>>(8-b);if(hi==c0){float s=fminf((float)mlen,32.f)/4.f;st[k]=eb?s:-s;}}
  k++; if(useM2){ st[k]=0; if(mlen2>0){int eb=(buf[mptr2]>>(7-b))&1;int hi=(buf[mptr2]+256)>>(8-b);if(hi==c0){float s=fminf((float)mlen2,64.f)/6.f;st[k]=eb?s:-s;}} k++; }
  st[k++]=0.3f; NI=k; float d=0; for(int i=0;i<NI;i++)d+=W[c0][i]*st[i]; return d;
}
/* ---- K13 state dump/restore (plan §4.3: env flags DUMP= / LOAD=) ----
   Dumps ALL prediction-relevant state so LOAD + streaming new text is bit-exact:
   count tables, match model, mixer weights, AND the context engine (buf/pos,
   order-N hashes h[], word hashes wh/pwh, match state, counters). Plan pitfall
   honoured: match-model tables and mixer weights count as state, not just counts. */
static void dump_state(const char* path, uint32_t slots, uint32_t ms){
  FILE* fp=fopen(path,"wb"); if(!fp){fprintf(stderr,"DUMP: cannot open %s\n",path);return;}
  int32_t mg=0x434D4456; fwrite(&mg,4,1,fp);
  int32_t i32; uint32_t u32; int64_t i64;
  i32=NT;    fwrite(&i32,4,1,fp);
  u32=slots; fwrite(&u32,4,1,fp);
  u32=ms;    fwrite(&u32,4,1,fp);
  i64=pos;   fwrite(&i64,8,1,fp);
  i64=filled;fwrite(&i64,8,1,fp);
  u32=mask;  fwrite(&u32,4,1,fp);
  i64=dset;  fwrite(&i64,8,1,fp);
  i32=mlen;  fwrite(&i32,4,1,fp);
  i64=mptr;  fwrite(&i64,8,1,fp);
  i32=mlen2; fwrite(&i32,4,1,fp);
  i64=mptr2; fwrite(&i64,8,1,fp);
  u32=wh;    fwrite(&u32,4,1,fp);
  u32=pwh;   fwrite(&u32,4,1,fp);
  i32=bd; fwrite(&i32,4,1,fp); i32=qp; fwrite(&i32,4,1,fp);
  i32=lp; fwrite(&i32,4,1,fp); i32=sp; fwrite(&i32,4,1,fp);
  i32=grow;    fwrite(&i32,4,1,fp); i32=tags;    fwrite(&i32,4,1,fp);
  i32=useDoor; fwrite(&i32,4,1,fp); i32=dual;    fwrite(&i32,4,1,fp);
  i32=extra;   fwrite(&i32,4,1,fp); i32=useM2;   fwrite(&i32,4,1,fp);
  i32=organs;  fwrite(&i32,4,1,fp); u32=dbits;   fwrite(&u32,4,1,fp);
  if(pos>0) fwrite(buf,1,(size_t)pos,fp);
  fwrite(h,sizeof(uint32_t),(size_t)NT,fp);
  for(int i=0;i<NT;i++) fwrite(TP[i],sizeof(uint16_t),slots,fp);
  for(int i=0;i<NT;i++) fwrite(TN[i],sizeof(uint8_t),slots,fp);
  if(tags) for(int i=0;i<NT;i++) fwrite(TG[i],sizeof(uint8_t),slots,fp);
  if(dual) for(int i=0;i<NT;i++) fwrite(TQ[i],sizeof(uint16_t),slots,fp);
  fwrite(MT,sizeof(uint32_t),ms,fp);
  if(useM2) fwrite(MT2,sizeof(uint32_t),ms,fp);
  fwrite(&W[0][0],sizeof(float),(size_t)256*NIMAX,fp);
  for(int k=0;k<16;k++){double re=creal(osc[k]),im=cimag(osc[k]);fwrite(&re,sizeof(double),1,fp);fwrite(&im,sizeof(double),1,fp);}
  if(useDoor) fwrite(door,sizeof(uint8_t),dbits/8+1,fp);
  fclose(fp);
}
static void load_state(const char* path, long N, uint32_t slots, uint32_t ms){
  FILE* fp=fopen(path,"rb"); if(!fp){fprintf(stderr,"LOAD: cannot open %s\n",path);exit(1);}
  int32_t mg,i32,fg,ft,fd,fu,fe,fm,fo; uint32_t u32; int64_t i64; long dpos;
  if(fread(&mg,4,1,fp)!=1||mg!=(int32_t)0x434D4456){fprintf(stderr,"LOAD: bad magic\n");exit(1);}
  if(fread(&i32,4,1,fp)!=1){fprintf(stderr,"LOAD: short header\n");exit(1);} if(i32!=NT){fprintf(stderr,"LOAD: NT mismatch\n");exit(1);}
  if(fread(&u32,4,1,fp)!=1||u32!=slots){fprintf(stderr,"LOAD: slots mismatch\n");exit(1);}
  if(fread(&u32,4,1,fp)!=1||u32!=ms){fprintf(stderr,"LOAD: ms mismatch\n");exit(1);}
  if(fread(&i64,8,1,fp)!=1)exit(1); dpos=(long)i64;
  if(fread(&i64,8,1,fp)!=1)exit(1); filled=i64;
  if(fread(&u32,4,1,fp)!=1)exit(1); mask=u32;
  if(fread(&i64,8,1,fp)!=1)exit(1); dset=i64;
  if(fread(&i32,4,1,fp)!=1)exit(1); mlen=i32;
  if(fread(&i64,8,1,fp)!=1)exit(1); mptr=i64;
  if(fread(&i32,4,1,fp)!=1)exit(1); mlen2=i32;
  if(fread(&i64,8,1,fp)!=1)exit(1); mptr2=i64;
  if(fread(&u32,4,1,fp)!=1)exit(1); wh=u32;
  if(fread(&u32,4,1,fp)!=1)exit(1); pwh=u32;
  if(fread(&i32,4,1,fp)!=1)exit(1); bd=i32;
  if(fread(&i32,4,1,fp)!=1)exit(1); qp=i32;
  if(fread(&i32,4,1,fp)!=1)exit(1); lp=i32;
  if(fread(&i32,4,1,fp)!=1)exit(1); sp=i32;
  if(fread(&fg,4,1,fp)!=1||fread(&ft,4,1,fp)!=1||fread(&fd,4,1,fp)!=1)exit(1);
  if(fread(&fu,4,1,fp)!=1||fread(&fe,4,1,fp)!=1||fread(&fm,4,1,fp)!=1)exit(1);
  if(fread(&fo,4,1,fp)!=1)exit(1);
  if(fread(&u32,4,1,fp)!=1)exit(1); /* dbits, derived */
  if(fg!=grow||ft!=tags||fd!=useDoor||fu!=dual||fe!=extra||fm!=useM2||fo!=organs){fprintf(stderr,"LOAD: flag mismatch\n");exit(1);}
  if(dpos>0){uint8_t*nb=realloc(buf,(size_t)dpos+(size_t)N+16); if(!nb){fprintf(stderr,"LOAD: realloc failed\n");exit(1);} buf=nb;}
  if(dpos>0&&fread(buf,1,(size_t)dpos,fp)!=(size_t)dpos){fprintf(stderr,"LOAD: short buf\n");exit(1);}
  pos=dpos;
  if(fread(h,sizeof(uint32_t),(size_t)NT,fp)!=(size_t)NT)exit(1);
  for(int i=0;i<NT;i++) if(fread(TP[i],sizeof(uint16_t),slots,fp)!=slots)exit(1);
  for(int i=0;i<NT;i++) if(fread(TN[i],sizeof(uint8_t),slots,fp)!=slots)exit(1);
  if(tags) for(int i=0;i<NT;i++) if(fread(TG[i],sizeof(uint8_t),slots,fp)!=slots)exit(1);
  if(dual) for(int i=0;i<NT;i++) if(fread(TQ[i],sizeof(uint16_t),slots,fp)!=slots)exit(1);
  if(fread(MT,sizeof(uint32_t),ms,fp)!=ms)exit(1);
  if(useM2) if(fread(MT2,sizeof(uint32_t),ms,fp)!=ms)exit(1);
  if(fread(&W[0][0],sizeof(float),(size_t)256*NIMAX,fp)!=(size_t)256*NIMAX)exit(1);
  for(int k=0;k<16;k++){double re,im; if(fread(&re,sizeof(double),1,fp)!=1||fread(&im,sizeof(double),1,fp)!=1)exit(1); osc[k]=re+im*I;}
  if(useDoor) if(fread(door,sizeof(uint8_t),dbits/8+1,fp)!=dbits/8+1)exit(1);
  fclose(fp);
}
int main(int argc,char**argv){
  struct timespec _ts0; clock_gettime(CLOCK_MONOTONIC,&_ts0);
  if(argc<11){fprintf(stderr,"args\n");return 1;}
  FILE*f=fopen(argv[1],"rb"); long N=atol(argv[2]); double budget=atof(argv[3]); grow=atoi(argv[4]); double startb=atof(argv[5]);
  tags=atoi(argv[6]); useDoor=atoi(argv[7]); dual=atoi(argv[8]); extra=atoi(argv[9]); double hold=atof(argv[10]);
  organs = getenv("ORGANS")?atoi(getenv("ORGANS")):0; NT = NB + (extra?1:0) + (organs?4:0); useM2 = getenv("MATCH2")?atoi(getenv("MATCH2")):0; llgR = getenv("LLG_R")?atof(getenv("LLG_R")):0;
  int cap = getenv("CAP")?atoi(getenv("CAP")):60; float decay = getenv("DECAY")?atof(getenv("DECAY")):atof("1");
  const char* dpath=getenv("DUMP"); const char* lpath=getenv("LOAD");
  uint8_t*text=malloc(N); N=fread(text,1,N,f); fclose(f);
  srand(12345); for(int k=0;k<16;k++){ om[k]=0.05+0.25*k; ga[k]=1.0-pow(2.0,-(1+k*0.6)); osc[k]=0; } for(int c=0;c<256;c++)for(int k=0;k<16;k++)th[c][k]=2*M_PI*(rand()/(RAND_MAX+1.0));
  uint32_t ms=1; while((double)(ms*2)*4<=budget*0.2) ms*=2; MT=calloc(ms,4); mmask=ms-1; if(useM2){ ms/=2; mmask=ms-1; MT2=calloc(ms,4);} /* MATCH2 splits the match budget in two */
  double bps = 3.0 + (tags?1.0:0) + (dual?2.0:0) + (useDoor?0.25:0);  /* bytes per slot incl. doorkeeper share */
  uint32_t slots=1; while((double)(slots*2)*bps*NT<=budget*0.8) slots*=2; maxmask=slots-1;
  uint32_t s0=1; while((double)(s0*2)*bps*NT<=startb*0.8) s0*=2; mask0=(grow? s0:slots)-1; mask=mask0;
  for(int i=0;i<NT;i++){TP[i]=malloc(slots*2);TN[i]=calloc(slots,1);TG[i]=tags?calloc(slots,1):NULL;TQ[i]=dual?malloc(slots*2):NULL;
    for(uint32_t s=0;s<slots;s++){TP[i][s]=32768;if(TQ[i])TQ[i][s]=32768;}}
  if(useDoor){ dbits=(uint32_t)(slots*NT*2); door=calloc(dbits/8+1,1); }
  for(int a=0;a<256;a++)for(int i=0;i<NIMAX;i++)W[a][i]=0.3f/(dual?2:1);
  buf=malloc(N+16); long hs=(long)(N*(1-hold)); double cost=0,hc=0; int ngrow=0; long firstgrow=-1;
  FILE*dump = argc>11? fopen(argv[11],"wb"):NULL; int doDiff = getenv("DIFF")?1:0; uint16_t*snapP[NTMAX]; uint8_t*snapN[NTMAX];
  if(lpath) load_state(lpath, N, slots, ms);
  for(long t=0;t<N;t++){ int c=text[t],c0=1; double bcost=0;
    if(doDiff && t==hs){ for(int i=0;i<NT;i++){ snapP[i]=malloc(slots*2); snapN[i]=malloc(slots); memcpy(snapP[i],TP[i],slots*2); memcpy(snapN[i],TN[i],slots);} }
    for(int b=0;b<8;b++){int bit=(c>>(7-b))&1; float dot=predict(c0,b); float p=squash(dot);
      if(p<1e-4f)p=1e-4f; if(p>1-1e-4f)p=1-1e-4f; double l=-log2(bit?p:1-p); bcost+=l;
      float e=(float)bit-squash(dot); for(int i=0;i<NI;i++)W[c0][i]+=0.005f*e*st[i];
      if(llgR>0){float n2=0;for(int i=0;i<NI;i++)n2+=W[c0][i]*W[c0][i]; float nn=sqrtf(n2); if(nn>llgR){float s=llgR/nn;for(int i=0;i<NI;i++)W[c0][i]*=s;}}
      for(int i=0;i<NT;i++){ if(!upd[i])continue; uint8_t n=TN[i][idx[i]];float q=TP[i][idx[i]];q+=((bit?65535.f:0.f)-q)/(n+1.6f);TP[i][idx[i]]=(uint16_t)q;
        if(TQ[i]){int r=TQ[i][idx[i]]; r+=((bit?65535:0)-r)>>4; TQ[i][idx[i]]=(uint16_t)r;}
        int nc=n+1; if(n==0&&i==NB-2)filled++; if(cap>0&&nc>cap)nc=cap; if(decay<1)nc=(int)(nc*decay); if(nc<1)nc=1; TN[i][idx[i]]=nc;}
      c0=c0*2+bit; }
    cost+=bcost; if(t>=hs)hc+=bcost; if(dump){float fc=(float)bcost; fwrite(&fc,4,1,dump);} ctx_update(c);
    if(grow && mask<maxmask && filled>(long)((mask+1)*0.5)){ mask=mask*2+1; ngrow++; if(firstgrow<0)firstgrow=t; }
    if(useDoor && dset>(long)(dbits/4)){ memset(door,0,dbits/8+1); dset=0; }
  }
  if(dpath) dump_state(dpath, slots, ms);
  if(dump)fclose(dump);
  if(doDiff){ long ch=0,tot=0,big=0; for(int i=0;i<NT;i++)for(uint32_t s=0;s<slots;s++){ tot++; if(snapP[i][s]!=TP[i][s]||snapN[i][s]!=TN[i][s]){ch++; int dd=abs((int)snapP[i][s]-(int)TP[i][s]); if(dd>2048)big++;} }
    printf("DIFF: last %.0f%% of the stream (%ld bytes) changed %ld of %ld slots (%.2f%%); %ld slots (%.2f%%) moved p by more than 1/32; patch at ~6 bytes per changed slot = %.2f MiB vs %.2f MiB tables\n",
      hold*100,N-hs,ch,tot,100.0*ch/tot,big,100.0*big/tot,ch*6.0/1048576.0,tot*3.0/1048576.0); }
  printf("m2=%d llgR=%.1f grow=%d tags=%d door=%d dual=%d extra=%d slots/table=%u tables=%.2fMiB growths=%d bpb=%.4f last%.0f%%=%.4f inherit=%ld fresh=%ld admit=%ld reject=%ld\n",
    useM2,llgR,grow,tags,useDoor,dual,extra,slots,(slots*bps*NT+ms*4.0)/1048576.0,ngrow,cost/N,hold*100,hc/(N-hs),inherit,fresh,admitted,rejected);
  /* machine-readable last line (plan §4.3): one JSON object, parse from Python */
  { struct timespec _ts1; clock_gettime(CLOCK_MONOTONIC,&_ts1);
    double _el = (_ts1.tv_sec-_ts0.tv_sec) + 1e-9*(_ts1.tv_nsec-_ts0.tv_nsec);
    printf("RESULT {\"bpb_tail\": %.6f, \"bpb_all\": %.6f, \"bytes_scored\": %ld, \"table_bytes\": %.0f, \"elapsed_s\": %.3f, \"slots_per_table\": %u, \"flags\": {\"grow\": %d, \"tags\": %d, \"door\": %d, \"dual\": %d, \"extra\": %d, \"holdout\": %.3f, \"match2\": %d, \"llgR\": %.2f, \"startb\": %.0f, \"nbytes\": %ld, \"budget\": %.0f}}\n",
      hc/(N-hs), cost/N, N-hs, slots*bps*NT+ms*4.0, _el, slots, grow,tags,useDoor,dual,extra,hold,useM2,llgR,startb,N,budget); }
  if(getenv("GROWLOG")) printf("RESULT_GROW {\"ngrow\": %d, \"firstgrow\": %ld, \"fill_share\": %.6f, \"filled\": %ld, \"final_slots\": %ld, \"slots_cap\": %u}\n", ngrow, firstgrow, (double)(mask+1)/(double)slots, filled, (long)(mask+1), slots);
  return 0; }