#include "al_rhythm_min.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

/* local copies of acq/session APIs */
typedef struct a2d_sample_view {
    const int16_t *ch0; const int16_t *ch1;
    uint32_t channels, frames, rate, start, end;
} a2d_sample_view;
typedef struct a2d_reader {
    a2d_sample_view view; uint32_t pos, generation, expect_generation; volatile int cancel;
} a2d_reader;
int a2d_reader_init(a2d_reader *r, const a2d_sample_view *v);
int a2d_reader_read(a2d_reader *r, int16_t *interleaved, uint32_t *nframes);
size_t a2d_session_bytes(void);
int a2d_session_init(void *s, const alr_config *cfg);
int a2d_session_begin(void *s);
int a2d_session_step(void *s, const int16_t *pcm, uint32_t nframes, alr_event *out, uint32_t out_cap, uint32_t *out_count);
int a2d_session_finish(void *s);
void a2d_session_cancel(void *s);

static int fail;
#define CHECK(c) do{ if(!(c)){ fprintf(stderr,"FAIL %s:%d %s\n",__FILE__,__LINE__,#c); fail=1;} }while(0)

static int16_t *load(const char *p, uint32_t *n){
  FILE *f=fopen(p,"rb"); long sz; int16_t *x; if(!f) return NULL;
  fseek(f,0,SEEK_END); sz=ftell(f); fseek(f,0,SEEK_SET); *n=sz/2; x=malloc(sz); fread(x,1,sz,f); fclose(f); return x;
}
static uint32_t load_ons(const char *p, uint32_t *o, uint32_t cap){
  FILE *f=fopen(p,"r"); uint32_t n=0,v; if(!f) return 0;
  while(n<cap && fscanf(f,"%u",&v)==1) o[n++]=v; fclose(f); return n;
}
static float f1(const uint32_t *ref,uint32_t nr,const alr_event *h,uint32_t nh,uint32_t tol){
  uint32_t i,j,tp=0; uint8_t *u=calloc(nh?nh:1,1); float p,r;
  for(i=0;i<nr;i++) for(j=0;j<nh;j++){ uint32_t d; if(u[j]) continue;
    d=ref[i]>h[j].onset_frame?ref[i]-h[j].onset_frame:h[j].onset_frame-ref[i];
    if(d<=tol){u[j]=1;tp++;break;}}
  free(u); p=nh?(float)tp/nh:0; r=nr?(float)tp/nr:0; return (p+r)<1e-9f?0:2*p*r/(p+r);
}

static void run_direct(const int16_t *x,uint32_t n,alr_event *out,uint32_t *nh){
  alr_config c; alr_state st; uint32_t pos=0,*got=nh; *got=0;
  alr_config_defaults(&c,44100,1); alr_init(&st,&c);
  while(pos<n){ uint32_t take=n-pos>256?256:n-pos, g=0;
    alr_process(&st,x+pos,take,out+*got,256-*got,&g); *got+=g; pos+=take; }
}
static void run_session(const int16_t *x,uint32_t n,alr_event *out,uint32_t *nh){
  unsigned char sess[512]; a2d_sample_view v; a2d_reader r; alr_config c; uint32_t pos=0;
  *nh=0; alr_config_defaults(&c,44100,1);
  CHECK(a2d_session_bytes()<=sizeof sess);
  CHECK(a2d_session_init(sess,&c)==0);
  CHECK(a2d_session_begin(sess)==0);
  memset(&v,0,sizeof v); v.ch0=x; v.channels=1; v.frames=n; v.rate=44100;
  CHECK(a2d_reader_init(&r,&v)==0);
  while(1){ int16_t buf[256]; uint32_t nf=256,g=0; int st=a2d_reader_read(&r,buf,&nf);
    CHECK(st==0); if(!nf) break;
    CHECK(a2d_session_step(sess,buf,nf,out+*nh,256-*nh,&g)==0); *nh+=g; if(++pos>100000) break; }
  CHECK(a2d_session_finish(sess)==0);
  /* reuse */
  CHECK(a2d_session_begin(sess)==0);
  a2d_session_cancel(sess);
  CHECK(a2d_session_finish(sess)==0);
}

int main(void){
  uint32_t n=0,nr,nh1=0,nh2=0,tol=(uint32_t)(0.02f*44100+0.5f);
  uint32_t ref[64]; alr_event e1[256],e2[256];
  int16_t *x=load("research/audio_lab_a2c/fixtures/rhythm_clean.raw",&n);
  CHECK(x); nr=load_ons("research/audio_lab_a2c/fixtures/rhythm_clean_onsets.txt",ref,64);
  run_direct(x,n,e1,&nh1); run_session(x,n,e2,&nh2);
  printf("direct F1=%.4f hyp=%u\n", f1(ref,nr,e1,nh1,tol), nh1);
  printf("session F1=%.4f hyp=%u\n", f1(ref,nr,e2,nh2,tol), nh2);
  CHECK(nh1==nh2);
  for(uint32_t i=0;i<nh1;i++){ CHECK(e1[i].onset_frame==e2[i].onset_frame); CHECK(e1[i].velocity==e2[i].velocity); }
  printf("session_bytes=%zu\n", a2d_session_bytes());
  /* hard fixture */
  free(x); x=load("research/audio_lab_a2c/fixtures/rhythm_hard.raw",&n);
  nr=load_ons("research/audio_lab_a2c/fixtures/rhythm_hard_onsets.txt",ref,64);
  nh1=nh2=0; run_direct(x,n,e1,&nh1); run_session(x,n,e2,&nh2);
  printf("hard direct F1=%.4f session F1=%.4f\n", f1(ref,nr,e1,nh1,tol), f1(ref,nr,e2,nh2,tol));
  free(x);
  if(fail){fprintf(stderr,"e2e FAIL\n"); return 1;}
  printf("a2d e2e OK (host synthetic/mock reader — not firmware-backed)\n");
  return 0;
}
