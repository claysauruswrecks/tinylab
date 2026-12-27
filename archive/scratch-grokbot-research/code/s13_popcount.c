/* s13_popcount.c - XNOR/popcount vs float dot products, single thread. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <time.h>
#define D 1024
#define NV 16384
static double now(){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec+t.tv_nsec*1e-9;}
int main(){
  uint64_t *B=malloc(sizeof(uint64_t)*NV*(D/64)); float *F=malloc(sizeof(float)*NV*D); uint64_t q[D/64]; float qf[D];
  srand(1); for(long i=0;i<(long)NV*(D/64);i++)B[i]=((uint64_t)rand()<<33)^((uint64_t)rand()<<11)^rand();
  for(long i=0;i<(long)NV*D;i++)F[i]=(rand()/(float)RAND_MAX)-0.5f; for(int i=0;i<D/64;i++)q[i]=((uint64_t)rand()<<33)^rand(); for(int i=0;i<D;i++)qf[i]=rand()/(float)RAND_MAX-0.5f;
  int REP=40; volatile long sink=0; double t0=now();
  for(int r=0;r<REP;r++){ q[0]^=r; for(int v=0;v<NV;v++){ int s=0; const uint64_t*b=B+(long)v*(D/64); for(int i=0;i<D/64;i++) s+=__builtin_popcountll(~(b[i]^q[i])); sink+=s; } }
  double tb=now()-t0; volatile float fs=0; t0=now();
  for(int r=0;r<REP;r++){ qf[0]+=r; for(int v=0;v<NV;v++){ float s=0; const float*f=F+(long)v*D; for(int i=0;i<D;i++) s+=f[i]*qf[i]; fs+=s; } }
  double tf=now()-t0; double n=(double)REP*NV;
  printf("C7 %d-dim dot products, %d stored vectors, single thread: binary XNOR-popcount %.1f ns/dot (%.0f M dots/s, %.2f MB table); float32 %.1f ns/dot (%.0f M dots/s, %.1f MB table); speedup %.1fx, memory %.0fx smaller\n",
    D,NV,tb/n*1e9,n/tb/1e6,NV*D/8/1e6, tf/n*1e9,n/tf/1e6,NV*D*4/1e6, tf/tb, 32.0);
  return (int)(sink&1)+(int)fs*0; }